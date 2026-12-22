#!/usr/bin/env python3
"""What `scripts/loop-doctor.py` reads and proposes, checked on throwaway repositories.

    python3 scripts/check-loop-doctor.py

No network, no real repository, no package manager: the fixtures are a few
manifests, lockfiles, workflow files and test files, and the run cases use
`node -e` to pass or fail on demand.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
DOCTOR = HERE / 'loop-doctor.py'
_spec = importlib.util.spec_from_file_location('loop_doctor', DOCTOR)
doctor = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(doctor)

failures = 0


def check(name: str, ok: bool, detail: str = '') -> None:
    global failures
    if ok:
        print(f'ok   {name}')
    else:
        failures += 1
        print(f'FAIL {name}{f" — {detail}" if detail else ""}')


def write(repo: Path, rel: str, text: str) -> None:
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def npm_fixture(tmp: Path) -> Path:
    repo = tmp / 'npm-app'
    write(repo, '.nvmrc', '24.5.0\n')
    write(repo, 'package-lock.json', '{}')
    write(repo, 'package.json', json.dumps({
        'name': 'app',
        'scripts': {'test': 'vitest run'},
        'devDependencies': {'vitest': '^2.0.0'},
    }))
    write(repo, 'src/discount.test.ts', '// test\n')
    write(repo, 'tests/legacy.spec.ts', '// test\n')
    write(repo, '.github/workflows/ci.yml',
          'jobs:\n  test:\n    steps:\n      - run: npm ci\n      - run: npm test\n')
    write(repo, '.agentsmarket/loop.yaml',
          'tests:\n  command: npx vitest run\n  setup: npm ci\n')
    return repo


def pnpm_monorepo(tmp: Path) -> Path:
    repo = tmp / 'pnpm-mono'
    write(repo, 'pnpm-workspace.yaml', "packages:\n  - 'packages/*'\n  - '!packages/ignored'\n")
    write(repo, 'pnpm-lock.yaml', 'lockfileVersion: 9\n')
    write(repo, 'package.json', json.dumps({
        'name': 'mono', 'private': True,
        'packageManager': 'pnpm@10.11.1',
        'scripts': {'test': 'vitest run'},
        'devDependencies': {'vitest': '^3.0.0'},
    }))
    write(repo, 'packages/api/package.json', json.dumps({
        'name': '@mono/api', 'scripts': {'test': 'vitest run', 'build': 'tsc -b'},
    }))
    write(repo, 'packages/api/src/api.test.ts', '// test\n')
    write(repo, 'packages/web/package.json', json.dumps({
        'name': '@mono/web', 'scripts': {'test': 'vitest run'},
    }))
    write(repo, 'packages/web/src/web.test.ts', '// test\n')
    write(repo, '.github/workflows/ci.yml', 'jobs:\n  test:\n    steps:\n      - run: pnpm -r test\n')
    return repo


def main() -> int:
    with tempfile.TemporaryDirectory() as tmpname:
        tmp = Path(tmpname)

        repo = npm_fixture(tmp)
        facts = doctor.collect(repo)
        proposal = doctor.propose(facts)
        hints = doctor.hints_for(facts)
        check('npm: lockfile, package manager and install command',
              facts['package_manager']['name'] == 'npm'
              and facts['package_manager']['lockfile'] == 'package-lock.json'
              and facts['package_manager']['setup'] == 'npm ci', json.dumps(facts['package_manager']))
        check('npm: policy tests block is read',
              facts['policy'].get('command') == 'npx vitest run'
              and facts['policy'].get('setup') == 'npm ci', json.dumps(facts['policy']))
        check('npm: co-located tests are counted, vitest is detected',
              facts['test_files']['count'] == 2 and facts['runners'] == ['vitest'],
              json.dumps({'tests': facts['test_files'], 'runners': facts['runners']}))
        check('npm: the default glob misses the co-located test',
              facts['glob_unmatched'] == 1
              and facts['suggested_glob'] == r'\.(test|spec)\.',
              json.dumps({'unmatched': facts['glob_unmatched'], 'glob': facts['suggested_glob']}))
        check('npm: the proposal keeps the policy command and adds the glob',
              proposal['command'] == 'npx vitest run'
              and proposal.get('glob') == r'\.(test|spec)\.'
              and proposal['setup'] == 'npm ci', json.dumps(proposal))
        check('npm: the glob hint names the suggestion',
              any('set tests.glob' in hint for hint in hints), json.dumps(hints))
        check('npm: the CI test command is found, not the install',
              [c['command'] for c in facts['ci_commands']] == ['npm test'],
              json.dumps(facts['ci_commands']))

        repo2 = pnpm_monorepo(tmp)
        facts2 = doctor.collect(repo2)
        proposal2 = doctor.propose(facts2)
        hints2 = doctor.hints_for(facts2)
        check('pnpm: workspace globs expand and ignore !patterns',
              facts2['workspaces']['packages'] == 2
              and facts2['workspaces']['with_test_script'] == 2
              and facts2['workspaces']['with_build_script'] == 1,
              json.dumps(facts2['workspaces']))
        check('pnpm: packageManager and lockfile give the frozen install',
              facts2['package_manager']['declared'] == 'pnpm@10.11.1'
              and facts2['package_manager']['setup'] == 'pnpm install --frozen-lockfile',
              json.dumps(facts2['package_manager']))
        check('pnpm: the root test script is preferred over a CI candidate',
              proposal2['command'] == 'pnpm test'
              and proposal2['command_source'] == 'root package.json test script',
              json.dumps(proposal2))
        check('pnpm: the CI test command is kept as a candidate',
              [c['command'] for c in facts2['ci_commands']] == ['pnpm -r test'],
              json.dumps(facts2['ci_commands']))
        check('pnpm: the monorepo build hint points at the recipes',
              any('docs/recipes.md' in hint for hint in hints2), json.dumps(hints2))

        # A repo without a policy file: the proposal is built from what CI and
        # the manifests say.
        bare = tmp / 'bare'
        write(bare, 'package.json', json.dumps({
            'name': 'bare', 'scripts': {'test': 'node --test'}, 'devDependencies': {},
        }))
        write(bare, 'src/app.test.js', '// test\n')
        facts3 = doctor.collect(bare)
        proposal3 = doctor.propose(facts3)
        check('bare: root test script and co-located glob are proposed without CI or policy',
              proposal3['command'] == 'npm test'
              and proposal3['command_source'] == 'root package.json test script'
              and proposal3['glob'] == r'\.(test|spec)\.', json.dumps(proposal3))

        # Policy parsing: quotes, comments and only the tests block.
        write(bare, '.agentsmarket/loop.yaml',
              'version: 2\nautonomy: patch\npaths:\n  - when: "src/**"\n    autonomy: merge\n'
              'tests:\n  # the gate command\n  command: "pnpm -r test"\n'
              "  working_directory: 'app'\n  glob: '\\.(test|spec)\\.'\n  failure: exit\n"
              'review:\n  on_diff: true\n')
        policy = doctor.read_policy_tests(bare)
        check('policy: only the tests block is read and quotes come off',
              policy == {'command': 'pnpm -r test', 'working_directory': 'app',
                         'glob': r'\.(test|spec)\.', 'failure': 'exit'}, json.dumps(policy))
        check('node: ranges are compared, not matched as strings',
              doctor.node_satisfies('>=20', '22.23.4')
              and not doctor.node_satisfies('>=24', '22.23.4')
              and doctor.node_satisfies('26', '26.15.1')
              and not doctor.node_satisfies('26', '22.23.4'))
        check('node: || ranges, caret and tilde are compared as versions',
              doctor.node_satisfies('^24.15.0 || >=26.15.1', '26.15.1')
              and doctor.node_satisfies('^24.15.0 || >=26.15.1', '24.22.1')
              and not doctor.node_satisfies('^24.15.0 || >=26.15.1', '24.4.0')
              and not doctor.node_satisfies('^24.15.0 || >=26.15.1', '22.23.4')
              and not doctor.node_satisfies('>=26.15.1', '26.15.0')
              and doctor.node_satisfies('~24.15.0', '24.15.9')
              and not doctor.node_satisfies('~24.15.0', '24.16.0'))
        check('glob: a python test script does not hide the JS glob suggestion',
              doctor.suggest_glob(['src/a.test.ts', 'src/test/fixtures.ts', 'scripts/x_test.py'],
                                  doctor.DEFAULT_TEST_GLOB)
              == r'\.(test|spec)\.|(^|/)tests?/|(^|/)__tests__/|_test\.py$|(?:^|/)test_[^/]+\.py$',
              repr(doctor.suggest_glob(['src/a.test.ts', 'src/test/fixtures.ts',
                                        'scripts/x_test.py'], doctor.DEFAULT_TEST_GLOB)))

        # --run: a green command, a failing setup, and a red suite with hints.
        run_repo = tmp / 'run'
        write(run_repo, 'package.json', json.dumps({
            'name': 'run', 'scripts': {'test': 'node -e "process.exit(0)"'},
        }))
        facts4 = doctor.collect(run_repo)
        proposal4 = doctor.propose(facts4)
        result = doctor.run_plan(run_repo, proposal4, timeout=30)
        check('run: a green head command is a pass with no error',
              result.get('error') is None and result['tests']['exit'] == 0
              and result['tests']['hints'] == [], json.dumps(result))

        proposal4['command'] = ("node -e \"console.error('Failed to resolve import "
                                "../src/x from tests/x.test.ts'); process.exit(1)\"")
        result = doctor.run_plan(run_repo, proposal4, timeout=30)
        check('run: a red head fails and names the build hint',
              result.get('error') == 'the tests are not green on HEAD'
              and any('tests.setup' in hint for hint in result['tests']['hints']),
              json.dumps(result))

        proposal4['setup'] = 'node -e "process.exit(1)"'
        result = doctor.run_plan(run_repo, proposal4, timeout=30)
        check('run: a red setup stops before the tests run',
              result.get('error') == 'the setup command failed'
              and result['tests'] is None, json.dumps(result))

        check('diagnose: a failed pnpm script is not a version mismatch',
              doctor.diagnose(' ELIFECYCLE  Test failed.\n'
                              ' ERR_PNPM_RECURSIVE_RUN_FIRST_FAIL  @pinchy/web@0.13.0-dev test')
              == [], json.dumps(doctor.diagnose('ERR_PNPM_RECURSIVE_RUN_FIRST_FAIL')))
        check('diagnose: an unsupported engine still names the version hint',
              any('version differs' in hint
                  for hint in doctor.diagnose('ERR_PNPM_UNSUPPORTED_ENGINE  Unsupported engine')),
              json.dumps(doctor.diagnose('ERR_PNPM_UNSUPPORTED_ENGINE')))

        run_repo2 = tmp / 'run2'
        write(run_repo2, 'package.json', json.dumps({'name': 'run2'}))
        result = doctor.run_plan(run_repo2, {'command': '', 'setup': '', 'working_directory': '.'}, 30)
        check('run: no test command is an error, not a pass',
              result.get('error', '').startswith('no test command found'), json.dumps(result))

        # The CLI prints JSON and exits 1 when --run sees a red head.
        proc = subprocess.run(
            [sys.executable, str(DOCTOR), '--repo', str(repo), '--json'],
            capture_output=True, text=True)
        data = json.loads(proc.stdout) if proc.returncode == 0 else {}
        check('cli: --json returns the facts and the proposal',
              proc.returncode == 0 and data.get('proposal', {}).get('command') == 'npx vitest run',
              proc.stdout[-300:] + proc.stderr[-300:])

        red_repo = tmp / 'red'
        write(red_repo, 'package.json', json.dumps({
            'name': 'red', 'scripts': {'test': 'node -e "process.exit(1)' + '"'},
        }))
        proc = subprocess.run(
            [sys.executable, str(DOCTOR), '--repo', str(red_repo), '--run', '--timeout', '30'],
            capture_output=True, text=True)
        check('cli: --run exits 1 when HEAD is red and prints the run block',
              proc.returncode == 1 and 'head tests:' in proc.stdout
              and 'FAILED' in proc.stdout, proc.stdout[-400:] + proc.stderr[-200:])

    print(f'\n{failures} failed' if failures else '\nall passed')
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
