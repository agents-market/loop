#!/usr/bin/env python3
"""What the loop needs from this repository before its tests can be a gate.

    python3 scripts/loop-doctor.py [--repo PATH] [--run] [--json]

The gate runs one test command on the checkout and refuses a patch when that
command cannot tell the old tree from the patched one. Monorepos make that
command hard to pick: a workspace has to be built before another package's
test can import it, a native optional dependency has to be present, Node or
the package manager can be a version the runner does not have, and a suite
that is already red at HEAD refuses everything before the model has done
anything wrong.

This reads the repository (manifests, lockfiles, CI workflows, test files
and `.agentsmarket/loop.yaml` when it exists), proposes the `tests:` block
for the policy, and with `--run` executes the setup and the test command on
HEAD. It writes nothing and changes nothing.

The recipes behind this check are in `docs/recipes.md`.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

DEFAULT_TEST_GLOB = r'(^|/)tests?/|(^|/)__tests__/'
SKIP_DIRS = {
    '.git', 'node_modules', 'dist', 'build', 'coverage', '.next', '.nuxt',
    '.turbo', '.cache', 'out', 'vendor', 'target', '.venv', 'venv', '__pycache__',
}
TEST_NAME = re.compile(
    r'\.(?:test|spec)\.[cm]?[jt]sx?$|(?:^|/)test_[^/]+\.py$|_test\.py$', re.I)
TEST_IN_TESTS = re.compile(r'(?:^|/)(?:tests?|__tests__)/[^/]+\.(?:[cm]?[jt]sx?|py)$', re.I)

# A command in a CI workflow that is a test command, not an install or a build.
CI_TEST_WORDS = re.compile(
    r'(^|[\s;&|])(?:npm|pnpm|yarn|bun|npx|node|vitest|jest|pytest|mocha|make)\b'
    r'[^\n]*\b(?:test|vitest|jest|pytest|mocha)\b')
CI_BUILD_WORDS = re.compile(r'(^|[\s;&|])(?:npm|pnpm|yarn|bun)\b[^\n]*\b(?:ci|install|build)\b')
RUNNER_DEPS = ('vitest', 'jest', 'mocha', 'ava', '@playwright/test')

# The failure shapes from the monorepo recipes. The gate only sees a red run;
# a reader who has to choose a setup command needs the cause named.
FAILURE_HINTS = (
    (re.compile(r'ETIMEDOUT|ECONNRESET|ENOTFOUND|EAI_AGAIN|socket hang up|network timeout', re.I),
     'the install lost the network: retry the setup, or point the registry at a mirror; '
     'do not drop required packages to get past it'),
    (re.compile(r'Failed to resolve import|Cannot find module|MODULE_NOT_FOUND|ERR_MODULE_NOT_FOUND'),
     'a test imports a module that is built, not committed: add the workspace build or '
     'bundle step to tests.setup (docs/recipes.md)'),
    (re.compile(r'Cannot find native binding|@rolldown/binding|@rollup/rollup-|@esbuild/|lightningcss-'),
     'a native optional dependency is missing: an install with --omit=optional or another '
     'platform leaves it out; install it and the platform package'),
    # A failed `pnpm test` ends with ERR_PNPM_RECURSIVE_RUN_FIRST_FAIL, which
    # is the script's failure, not a version mismatch; only the engine codes.
    (re.compile(r'ERR_PNPM_UNSUPPORTED_ENGINE|ERR_PNPM_BAD_PM_VERSION|Engine ".*" is incompatible|'
                r'Unsupported engine|Unsupported package manager|requires Node\.js v', re.I),
     'the Node or package manager version differs from what the repository declares: align '
     'node and the packageManager version before the gate can pass'),
    (re.compile(r'No test files found|No tests found|No test suite found', re.I),
     'the command reaches no test files: check tests.working_directory and the test command'),
)

RECIPES_URL = 'docs/recipes.md'


def read_text(path: Path) -> str:
    try:
        return path.read_text(errors='replace')
    except OSError:
        return ''


def read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def read_policy_tests(repo: Path) -> dict[str, str]:
    """The `tests:` block of `.agentsmarket/loop.yaml`, read without PyYAML.

    The doctor runs on whatever machine the reader has; a policy file is one
    of the inputs it checks and a missing dependency should not be the reason
    it cannot read one. Only the keys the gate reads are taken.
    """
    text = read_text(repo / '.agentsmarket' / 'loop.yaml')
    values: dict[str, str] = {}
    inside = False
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        if not line[0].isspace():
            inside = line.split(':', 1)[0].strip() == 'tests'
            continue
        if not inside or ':' not in line:
            continue
        key, _, value = line.strip().partition(':')
        key = key.strip()
        if key not in ('command', 'setup', 'working_directory', 'glob', 'require_test', 'failure'):
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in '\'"':
            value = value[1:-1]
        values[key] = value
    return values


def repository_files(repo: Path) -> list[str]:
    """Tracked files when git can list them, else a walk that skips build output."""
    done = subprocess.run(['git', '-C', str(repo), 'ls-files'],
                          capture_output=True, text=True)
    if done.returncode == 0 and done.stdout.strip():
        return [line for line in done.stdout.splitlines() if line.strip()]
    found = []
    for base, dirs, files in os.walk(repo):
        dirs[:] = [name for name in dirs if name not in SKIP_DIRS]
        for name in files:
            found.append((Path(base) / name).relative_to(repo).as_posix())
    return sorted(found)


def node_facts(repo: Path, root_pkg: dict) -> dict:
    active = ''
    exe = shutil.which('node')
    if exe:
        done = subprocess.run([exe, '--version'], capture_output=True, text=True)
        if done.returncode == 0:
            active = done.stdout.strip().lstrip('v')
    pinned, source = '', ''
    for name in ('.nvmrc', '.node-version'):
        lines = read_text(repo / name).strip().splitlines()
        if lines:
            pinned, source = lines[0].strip().lstrip('v'), name
            break
    engines = root_pkg.get('engines')
    if not pinned and isinstance(engines, dict) and engines.get('node'):
        pinned, source = str(engines['node']), 'package.json engines.node'
    volta = root_pkg.get('volta')
    if not pinned and isinstance(volta, dict) and volta.get('node'):
        pinned, source = str(volta['node']).lstrip('v'), 'package.json volta.node'
    return {'active': active, 'pinned': pinned, 'source': source}


def package_manager_facts(repo: Path, root_pkg: dict) -> dict:
    declared = str(root_pkg.get('packageManager') or '')
    name, version = '', ''
    if declared:
        name, _, version = declared.partition('@')
    lockfile = ''
    for filename, manager in (('pnpm-lock.yaml', 'pnpm'),
                              ('package-lock.json', 'npm'),
                              ('npm-shrinkwrap.json', 'npm'),
                              ('yarn.lock', 'yarn'),
                              ('bun.lock', 'bun'), ('bun.lockb', 'bun')):
        if (repo / filename).is_file():
            lockfile = filename
            name = name or manager
            break
    if not name and (repo / 'pnpm-workspace.yaml').is_file():
        name = 'pnpm'
    if not name and root_pkg:
        name = 'npm'
    if name == 'npm':
        setup = 'npm ci' if lockfile in ('package-lock.json', 'npm-shrinkwrap.json') else 'npm install'
    elif name == 'pnpm':
        setup = 'pnpm install --frozen-lockfile' if lockfile == 'pnpm-lock.yaml' else 'pnpm install'
    elif name == 'yarn':
        setup = 'yarn install --frozen-lockfile' if lockfile == 'yarn.lock' else 'yarn install'
    elif name == 'bun':
        setup = 'bun install --frozen-lockfile' if lockfile else 'bun install'
    else:
        setup = ''
    return {
        'name': name, 'declared': declared, 'version': version,
        'lockfile': lockfile, 'binary': bool(name and shutil.which(name)),
        'setup': setup,
    }


def workspace_patterns(repo: Path, root_pkg: dict) -> list[str]:
    patterns: list[str] = []
    raw = root_pkg.get('workspaces')
    if isinstance(raw, list):
        patterns = [str(item) for item in raw]
    elif isinstance(raw, dict) and isinstance(raw.get('packages'), list):
        patterns = [str(item) for item in raw['packages']]
    inside = False
    for raw_line in read_text(repo / 'pnpm-workspace.yaml').splitlines():
        if not raw_line.strip() or raw_line.lstrip().startswith('#'):
            continue
        if not raw_line[0].isspace():
            inside = raw_line.strip().startswith('packages:')
            continue
        if inside and raw_line.strip().startswith('-'):
            value = raw_line.strip()[1:].strip().strip('\'"')
            if value:
                patterns.append(value)
    return patterns


def workspace_packages(repo: Path, patterns: list[str]) -> list[dict]:
    seen: set[str] = set()
    packages = []
    for pattern in patterns:
        if pattern.startswith('!'):
            continue
        for match in sorted(repo.glob(f"{pattern.rstrip('/')}/package.json")):
            if not match.is_file():
                continue
            rel = match.parent.relative_to(repo).as_posix()
            if any(part in SKIP_DIRS for part in match.relative_to(repo).parts):
                continue
            if rel in seen:
                continue
            seen.add(rel)
            pkg = read_json(match)
            scripts = pkg.get('scripts') if isinstance(pkg.get('scripts'), dict) else {}
            packages.append({
                'path': rel,
                'name': str(pkg.get('name') or rel),
                'test': str(scripts.get('test') or ''),
                'build': str(scripts.get('build') or ''),
                'deps': sorted(set(pkg.get('dependencies') or {})),
                'dev_deps': sorted(set(pkg.get('devDependencies') or {})),
            })
    return packages


def test_runners(files: list[str], root_pkg: dict, workspaces: list[dict]) -> list[str]:
    found: list[str] = []

    def add(name: str) -> None:
        if name not in found:
            found.append(name)

    declared = set(root_pkg.get('dependencies') or {}) | set(root_pkg.get('devDependencies') or {})
    for workspace in workspaces:
        declared |= set(workspace['deps']) | set(workspace['dev_deps'])
    for name in RUNNER_DEPS:
        if name in declared:
            add(name.replace('@playwright/test', 'playwright'))
    for rel in files:
        base = rel.rsplit('/', 1)[-1]
        if base.startswith(('vitest.config.', 'vitest.workspace.')):
            add('vitest')
        elif base.startswith('jest.config.'):
            add('jest')
        elif base.startswith('playwright.config.'):
            add('playwright')
    scripts = root_pkg.get('scripts') if isinstance(root_pkg.get('scripts'), dict) else {}
    if re.search(r'\bnode\s+--test\b', str(scripts.get('test') or '')):
        add('node:test')
    return found


def test_files(files: list[str]) -> list[str]:
    return [rel for rel in files
            if not rel.endswith('.d.ts')
            and (TEST_NAME.search(rel) or TEST_IN_TESTS.search(rel))]


def glob_matches(pattern: str, rel: str) -> bool:
    try:
        return bool(re.search(pattern, rel))
    except re.error:
        return False


def suggest_glob(tests: list[str], current: str) -> str:
    """The test glob that covers every test file, or '' when current does.

    The gate's default glob is tests/ and __tests__/ only; a repository with
    co-located `*.test.ts` files needs `tests.glob` or the fix is refused for
    `the fix has no test` before its test was ever read.
    """
    if not tests or all(glob_matches(current, rel) for rel in tests):
        return ''
    for candidate in (r'\.(test|spec)\.',
                      r'\.(test|spec)\.|(^|/)tests?/|(^|/)__tests__/|_test\.py$|(?:^|/)test_[^/]+\.py$'):
        if all(glob_matches(candidate, rel) for rel in tests):
            return candidate
    return ''


def ci_test_commands(repo: Path, files: list[str]) -> list[dict]:
    hits: list[dict] = []
    seen: set[str] = set()
    for rel in files:
        if not (rel.startswith('.github/workflows/') and rel.endswith(('.yml', '.yaml'))):
            continue
        for raw in read_text(repo / rel).splitlines():
            match = re.match(r'^(?:-\s*)?run:\s*(.+)$', raw.strip())
            if not match:
                continue
            command = match.group(1).strip().strip('\'"')
            if command.startswith(('|', '>', '#')) or command in seen:
                continue
            if CI_TEST_WORDS.search(command) and not CI_BUILD_WORDS.search(command):
                seen.add(command)
                hits.append({'file': rel, 'command': command})
    return hits


def diagnose(output: str) -> list[str]:
    return [hint for pattern, hint in FAILURE_HINTS if pattern.search(output or '')]


def collect(repo: Path) -> dict:
    files = repository_files(repo)
    root_pkg = read_json(repo / 'package.json')
    policy = read_policy_tests(repo)
    patterns = workspace_patterns(repo, root_pkg)
    workspaces = workspace_packages(repo, patterns)
    tests = test_files(files)
    current_glob = policy.get('glob') or DEFAULT_TEST_GLOB
    missing_glob = [rel for rel in tests if not glob_matches(current_glob, rel)]
    runners = test_runners(files, root_pkg, workspaces)
    pm = package_manager_facts(repo, root_pkg)
    node = node_facts(repo, root_pkg)
    ci = ci_test_commands(repo, files)
    scripts = root_pkg.get('scripts') if isinstance(root_pkg.get('scripts'), dict) else {}

    facts = {
        'repo': str(repo),
        'files_counted': len(files),
        'package_json': bool(root_pkg),
        'root_scripts': {str(k): str(v) for k, v in scripts.items()},
        'node': node,
        'package_manager': pm,
        'workspaces': {
            'patterns': patterns,
            'packages': len(workspaces),
            'with_test_script': sum(1 for w in workspaces if w['test']),
            'with_build_script': sum(1 for w in workspaces if w['build']),
        },
        'test_files': {'count': len(tests), 'sample': tests[:5]},
        'runners': runners,
        'policy': policy,
        'policy_file': (repo / '.agentsmarket' / 'loop.yaml').is_file(),
        'default_glob': DEFAULT_TEST_GLOB,
        'glob_unmatched': len(missing_glob),
        'suggested_glob': suggest_glob(tests, current_glob),
        'ci_commands': ci,
    }
    return facts


def version_tuple(text: str) -> tuple[int, int, int] | None:
    match = re.match(r'v?(\d+)(?:\.(\d+))?(?:\.(\d+))?', text.strip())
    if not match:
        return None
    return tuple(int(part or 0) for part in match.groups())


def branch_satisfies(branch: str, active: tuple[int, int, int]) -> bool:
    match = re.match(r'^(>=|<=|>|<|\^|~)?\s*(.+)$', branch.strip())
    if not match:
        return True
    want = version_tuple(match.group(2))
    if want is None:
        return True
    op = match.group(1) or '='
    if op == '>=':
        return active >= want
    if op == '>':
        return active > want
    if op == '<=':
        return active <= want
    if op == '<':
        return active < want
    if op == '^':
        return active >= want and active[0] == want[0]
    if op == '~':
        return active >= want and active[:2] == want[:2]
    return active[0] == want[0]


def node_satisfies(pinned: str, active: str) -> bool:
    """Does the active Node version satisfy the pin, for the shapes people write?"""
    if not pinned or not active:
        return True
    active_version = version_tuple(active)
    if active_version is None:
        return True
    branches = [branch for branch in pinned.split('||') if branch.strip()]
    if not branches:
        return True
    return any(branch_satisfies(branch, active_version) for branch in branches)


def propose(facts: dict) -> dict:
    """The tests block to write, preferring what the repository already declared."""
    policy = facts['policy']
    pm = facts['package_manager']['name'] or 'npm'
    command, source = policy.get('command') or '', 'policy'
    root_test = facts['root_scripts'].get('test', '')
    if not command and root_test and 'no test specified' not in root_test:
        command, source = f'{pm} test', 'root package.json test script'
    if not command and facts['workspaces']['packages']:
        command, source = {
            'pnpm': 'pnpm -r --if-present test',
            'npm': 'npm test --workspaces --if-present',
            'yarn': 'yarn workspaces run test',
        }.get(pm, ''), f'workspaces ({pm})'
    if not command and facts['ci_commands']:
        command = facts['ci_commands'][0]['command']
        source = f"CI ({facts['ci_commands'][0]['file']})"
    if not command and facts['runners'] and facts['test_files']['count']:
        runner = facts['runners'][0]
        direct = {'vitest': 'npx vitest run', 'jest': 'npx jest', 'mocha': 'npx mocha'}.get(runner)
        if direct:
            command, source = direct, f'detected runner ({runner})'
    proposal = {
        'command': command,
        'command_source': source if command else '',
        'setup': policy.get('setup') or facts['package_manager']['setup'],
        'working_directory': policy.get('working_directory') or '.',
    }
    test_glob = policy.get('glob') or facts['suggested_glob']
    if test_glob:
        proposal['glob'] = test_glob
    if facts['policy'].get('failure'):
        proposal['failure'] = facts['policy']['failure']
    return proposal


def hints_for(facts: dict) -> list[str]:
    hints: list[str] = []
    node = facts['node']
    pinned, active = node['pinned'], node['active']
    if pinned and active and not node_satisfies(pinned, active):
        hints.append(f'Node: active v{active} does not satisfy {node["source"]} ({pinned}); '
                     'switch node before --run and make sure the runner has the same version')
    if pinned and not node_satisfies(pinned, '22'):
        hints.append(f'Node: {node["source"]} pins {pinned}, but ai-issue-fix.yml runs '
                     'actions/setup-node with node-version 22; align the workflow or pin in tests.setup')
    pm = facts['package_manager']
    if pm['declared'] and not pm['binary']:
        hints.append(f'package manager: package.json declares {pm["declared"]}, but {pm["name"]} '
                     'is not on PATH; run corepack enable (the verify job does)')
    if facts['glob_unmatched'] and facts['test_files']['count']:
        if facts['suggested_glob']:
            hints.append(f'test glob: {facts["glob_unmatched"]} of {facts["test_files"]["count"]} '
                         f'test files do not match {facts["policy"].get("glob") or "the default glob"}; '
                         f'set tests.glob: \'{facts["suggested_glob"]}\'')
        else:
            hints.append(f'test glob: {facts["glob_unmatched"]} of {facts["test_files"]["count"]} '
                         'test files do not match the gate test glob')
    if facts['workspaces']['with_build_script'] and facts['test_files']['count']:
        hints.append('monorepo: workspace packages declare build scripts; if a test imports a built '
                     f'workspace, add that build to tests.setup (see {RECIPES_URL})')
    if not facts['test_files']['count'] and not facts['root_scripts'].get('test'):
        hints.append('no test files or test script found: with require_test: true the gate refuses '
                     'every fix ("the fix has no test")')
    return hints


def tail(output: str, lines: int = 30) -> str:
    rows = (output or '').strip().splitlines()
    return '\n'.join(rows[-lines:])


def shell_run(command: str, cwd: Path, timeout: int) -> dict:
    started = time.monotonic()
    try:
        done = subprocess.run(command, cwd=cwd, shell=True, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=timeout)
        output = done.stdout or ''
        return {'command': command, 'exit': done.returncode,
                'seconds': round(time.monotonic() - started, 1),
                'output_tail': tail(output), 'hints': diagnose(output)}
    except subprocess.TimeoutExpired:
        return {'command': command, 'exit': 124,
                'seconds': round(time.monotonic() - started, 1),
                'output_tail': f'timed out after {timeout}s', 'hints': []}


def run_plan(repo: Path, proposal: dict, timeout: int) -> dict:
    result: dict = {'setup': None, 'tests': None}
    cwd = (repo / (proposal.get('working_directory') or '.')).resolve()
    if cwd != repo and repo not in cwd.parents:
        result['error'] = f"working_directory escapes the repository: {proposal.get('working_directory')}"
        return result
    if not cwd.is_dir():
        result['error'] = f'working_directory does not exist: {proposal.get("working_directory")}'
        return result
    if not proposal.get('command'):
        result['error'] = 'no test command found; set tests.command in .agentsmarket/loop.yaml'
        return result
    if proposal.get('setup'):
        result['setup'] = shell_run(proposal['setup'], cwd, timeout)
        if result['setup']['exit'] != 0:
            result['error'] = 'the setup command failed'
            return result
    result['tests'] = shell_run(proposal['command'], cwd, timeout)
    if result['tests']['exit'] != 0:
        result['error'] = 'the tests are not green on HEAD'
    return result


def yaml_quote(value: str) -> str:
    if re.search(r'^[\w./:=@+\- ]+$', value) and not value.startswith(('-', '?', ':')):
        return value
    return "'" + value.replace("'", "''") + "'"


def format_report(facts: dict, proposal: dict, hints: list[str], run: dict | None) -> str:
    node, pm = facts['node'], facts['package_manager']
    lines = [f"repo: {facts['repo']}"]
    node_line = f"node: active v{node['active']}" if node['active'] else 'node: not found on PATH'
    if node['pinned']:
        node_line += f" · {node['source']} asks {node['pinned']}"
    lines.append(node_line)
    pm_line = f"package manager: {pm['name'] or 'none'}"
    if pm['declared']:
        pm_line += f" ({pm['declared']})"
    if pm['lockfile']:
        pm_line += f" · lockfile {pm['lockfile']}"
    if pm['name']:
        pm_line += ' · binary on PATH' if pm['binary'] else ' · binary not on PATH'
    lines.append(pm_line)
    if facts['workspaces']['packages']:
        ws = facts['workspaces']
        lines.append(f"workspaces: {' '.join(ws['patterns'])} ({ws['packages']} packages, "
                     f"{ws['with_test_script']} with a test script, {ws['with_build_script']} with a build)")
    lines.append(f"tests: {facts['test_files']['count']} files · runners: "
                 f"{', '.join(facts['runners']) or 'none detected'}")
    if facts['policy_file']:
        lines.append('policy: .agentsmarket/loop.yaml tests block — '
                     f"command: {facts['policy'].get('command') or '(none)'}"
                     + (f", setup: {facts['policy']['setup']}" if facts['policy'].get('setup') else ''))
    else:
        lines.append('policy: .agentsmarket/loop.yaml not found — showing what would go in it')
    if facts['ci_commands']:
        lines.append('ci test commands (candidates; the policy command wins):')
        for item in facts['ci_commands'][:5]:
            lines.append(f"  {item['command']}  ({item['file']})")
    lines += ['', 'proposed policy:']
    order = ('command', 'setup', 'working_directory', 'glob', 'failure')
    lines.append('  tests:')
    for key in order:
        if proposal.get(key):
            lines.append(f"    {key}: {yaml_quote(str(proposal[key]))}")
    if proposal.get('command_source'):
        lines.append(f"  # command from {proposal['command_source']}")
    if hints:
        lines += ['', 'hints:']
        lines += [f'  - {hint}' for hint in hints]
    if run is not None:
        lines += ['', 'run:']
        for slot in ('setup', 'tests'):
            entry = run.get(slot)
            if not entry:
                continue
            label = 'setup' if slot == 'setup' else 'head tests'
            status = 'ok' if entry['exit'] == 0 else f"FAILED (exit {entry['exit']})"
            lines.append(f"  {label}: {entry['command']} — {status} in {entry['seconds']}s")
            if entry['exit'] != 0:
                if entry.get('output_tail'):
                    lines += ['    ' + row for row in entry['output_tail'].splitlines()[-15:]]
                for hint in entry.get('hints') or []:
                    lines.append(f'    hint: {hint}')
        if run.get('error'):
            lines.append(f"  doctor: {run['error']}")
        elif run.get('tests') and run['tests']['exit'] == 0:
            lines.append('  head tests are green — the gate has a baseline to refuse against')
    return '\n'.join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description='What the loop needs from this repository.')
    parser.add_argument('--repo', default='.', help='repository checkout (default: .)')
    parser.add_argument('--run', action='store_true', help='run the setup and the test command on HEAD')
    parser.add_argument('--json', action='store_true', help='print the findings as JSON')
    parser.add_argument('--timeout', type=int, default=1800, help='per-command timeout in seconds')
    args = parser.parse_args(argv)
    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        print(f'no such directory: {repo}', file=sys.stderr)
        return 2
    facts = collect(repo)
    proposal = propose(facts)
    hints = hints_for(facts)
    run = run_plan(repo, proposal, args.timeout) if args.run else None
    if args.json:
        print(json.dumps({'facts': facts, 'proposal': proposal, 'hints': hints, 'run': run},
                         indent=2, ensure_ascii=False))
    else:
        print(format_report(facts, proposal, hints, run))
    if run and run.get('error'):
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
