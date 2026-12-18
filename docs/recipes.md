# Monorepo recipes — making the gate's test command tell the truth

The gate runs `tests.setup` and then `tests.command` twice: once on the
patched tree (it has to pass), and once with the non-test edits reverted to
the old code (the new test has to fail there, by an assertion). A monorepo is
where that second run stops telling the truth: the test passes on the patch
only because the workspace was built, and the old tree crashes on an import
before the test asserts anything.

`tests.command` is the one setting with no default, because `pnpm test` and
`pnpm -r test` are different gates. Ask the repository first:

```bash
curl -fsSL https://raw.githubusercontent.com/agents-market/loop/main/scripts/loop-doctor.py \
  | python3 - --repo . --run
```

`loop-doctor.py` reads the manifests, lockfiles, CI workflows, test files and
`.agentsmarket/loop.yaml` (when it exists), proposes the `tests:` block, and
with `--run` executes the setup and the test command on HEAD so you can see
whether the baseline is green. It writes nothing; `--json` prints the same
facts for an agent to read.

## What the gate needs from the repository

1. **A green baseline at HEAD.** If the command is already red on HEAD, the
   gate refuses every patch at the first run ("the tests fail on the patch")
   and nothing reaches the red-run check. This is not theoretical: in a
   13-PR sample from four repositories, four PRs could not be measured at all
   because their tests were red on the PR head.
2. **Setup that runs on both trees.** `tests.setup` runs before the tests on
   the patch and again before the tests on the old tree; it must be
   repeatable and must not depend on files the patch changes.
3. **Test files the gate can see.** `tests.glob` defaults to
   `(^|/)tests?/|(^|/)__tests__/`. Co-located `*.test.ts` files do not match
   it, and the gate refuses the patch with "the fix has no test" before the
   test is ever read. Set e.g. `glob: '\.(test|spec)\.'`; the doctor suggests
   the glob that covers every test file it found.
4. **A red run that is an assertion.** On the old tree the new test has to
   run and fail on what it asserts. An import error (`Failed to resolve
   import`, `Cannot find module`, `SyntaxError`, `Test suite failed to run`)
   is class `build`; the old code raising its own exception before the test
   asserts is class `runtime`; a test that passes on both trees is `green`.
   The gate refuses all three by default. The refusal comment on the issue
   names the class, the test and what would prove the fix.

## Recipes

### `npm` workspaces with built or bundled packages

A test in one workspace imports another workspace's build output or a bundle
the package generates. `npm ci` does not build either.

Example: `MCPJam/inspector` (measured 18.12.2026) has an `@mcpjam/sdk`
workspace whose tests import its build, and `mcpjam-inspector` needs
`npm run bundle:all` before its tests can import the generated bundles:

```yaml
tests:
  setup: npm ci && npm run build -w @mcpjam/sdk && npm run bundle:all -w mcpjam-inspector
  command: npm test
  glob: '\.(test|spec)\.'
```

Or narrow both to the one workspace the review runs on:

```yaml
tests:
  working_directory: mcpjam-inspector
  setup: npm ci && npm run build -w @mcpjam/sdk && npm run bundle:all
  command: npx vitest run
  glob: '\.(test|spec)\.'
```

**Install pitfall.** On a slow connection `npm ci` fails with `ETIMEDOUT` /
`ECONNRESET`. Do not hide that by adding `--omit=optional` to `tests.setup`:
the lockfile's optional native packages (`@rolldown/binding-linux-x64-gnu`,
`@rollup/rollup-linux-x64-gnu`, `@esbuild/linux-x64`,
`@cloudflare/workerd-linux-64`, …) are what vitest, rollup and esbuild load
at runtime. If an install must drop them, add the platform packages back in
the same setup step. The doctor recognises the native-binding and network
failures and names them.

### `pnpm` workspace with a pinned package manager

Example: `KettuAI/Kettu` declares `packageManager: pnpm@10.11.1` and keeps
tests next to the source (`src/**/*.test.ts`):

```yaml
tests:
  setup: pnpm install --frozen-lockfile
  command: pnpm test
  glob: '\.(test|spec)\.'
```

- The verify job runs `corepack enable` before the gate, so a
  `packageManager` pin is honoured there; locally run it if `pnpm --version`
  does not match.
- `pnpm test` is the root script; `pnpm -r test` runs every workspace's test
  script. Pick what CI runs on pull requests, not a narrower filter job.
- `npx vitest run` inside a workspace also works; `working_directory` names
  the workspace.

### Node version pinned above the workflow's 22

`.nvmrc`, `.node-version`, `engines.node` and `volta.node` are read by the
doctor. The fix and verify jobs in `ai-issue-fix.yml` install Node 22. A
repository that pins another major (for example `Kody/.nvmrc` has `26`) has
to align `node-version` in `ai-issue-fix.yml` with the pin, or the tests run
on a Node the authors do not support and fail for reasons the patch cannot
fix. The same applies to `engines.node` ranges: `>=20` is green on 22,
`>=24` is not.

### A red or flaky suite at HEAD

Run the doctor with `--run`, or the command directly (`npm test`,
`pnpm -r test`, …), on a clean checkout. If it is red, fix the environment
before expecting any patch:

- build/bundle step missing → `build` class, add it to `tests.setup`;
- Node or package manager mismatch → align the version;
- a genuinely failing test at HEAD → the nightly review will file that as a
  separate finding, but the fix gate cannot run on a red baseline.

`loop-yield` counts a PR whose head is not green as **not measured** rather
than as a refusal; the same is true of the gate: a red head refuses everything.

### Choosing between the root script and a CI command

The doctor proposes the root `package.json` `test` script first, then a
workspace-wide command, then CI test lines as candidates. Read the list it
prints: CI often has narrow jobs (`npm test -- packages/foo`, `--workspace X`,
`--shard 1/2`) alongside the full suite. `tests.command` has to be the command
that covers the code the review writes findings about; a command that only
runs one package refuses or ignores findings elsewhere.

## Troubleshooting

| What the run says | Class | What to change |
|---|---|---|
| `the test passes on the old code too — it guards nothing` | `green` | the test has to fail on the old tree; add the assertion about the fixed behaviour |
| `the old code never ran … a build error` / `Failed to resolve import` | `build` | build/bundle the workspace in `tests.setup`, or stop importing the new module at test module load |
| `the test stopped at the error instead of asserting the fix` | `runtime` | the old code raised before the assertion; make the test assert the fixed result |
| `the tests fail on the patch: <test>` | — | the command is red on the patched tree; fix the setup or the test |
| `the fix has no test` | — | set `tests.glob` so co-located tests match, or add the test under `tests/` |
| `Cannot find native binding`, `@rolldown/binding…`, `@esbuild/…` | `build` | install the optional native packages for the runner's platform |
| `Engine … is incompatible` / `ERR_PNPM_…` | `build` | match Node and the `packageManager` pin (`corepack enable`) |

Every refusal is also written to the issue as a comment with its class, test
name and the run link.
