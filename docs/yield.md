# What the gate proves on other people's pull requests

The gate makes one small, testable claim: a patch is accepted only when the
test the patch adds **fails on the old code** and **passes on the patch**. This
page measures that claim on merged, AI-generated pull requests in public
repositories — pull requests this loop did not write.

The first row is one repository and one pull request, measured alone and
written to be reproducible rather than flattering. The next five rows are a
first batch from four more repositories, measured the same way on 2026-12-16.
They are a start, not a verdict: six rows in total is still far from the twenty
this page says it needs.

## Method

For one merged pull request:

1. **Which tests.** The unit test files the PR changed (`*.test.ts`,
   `*.test.tsx`, `*.test.mjs`); end-to-end and database-service integration
   tests are excluded, because they need a running application or service and
   are not what the gate runs.
2. **Head.** The PR head, all changed tests at once. This must be green;
   otherwise the environment is wrong and nothing below it means anything.
3. **Old.** The same tests, one at a time, with every non-test file reverted to
   the PR's base commit — the gate's own `revert()` rule. One at a time,
   because a new module's `build` red would otherwise hide the assertions of
   the other tests.
4. **Class.** The gate's own classifier (`scripts/loop-gate.py`,
   `classify_red`):
   - `assertion` — the test ran and failed on what it asserted;
   - `runtime` — the old code raised inside the test, so the test never
     asserted;
   - `build` — an import or compile error: the test never ran;
   - `green` — the test passed on the old code too.
5. **Runner.** The repository's own Node version and its CI steps (`npm ci`,
   `npm run build -w shared`, `node --experimental-vm-modules … jest`), in a
   throwaway container or a fresh clone. Nothing is written to the measured
   repository; the 2026-12-16 rows used Node 22.23.4 in fresh clones under a
   temp directory.

## 2026-12-11 — `steilerDev/cornerstone#2398`

`fix(grants): set cost categories again and count "No category" correctly` — a
76-file fix with a Claude co-author, merged 2026-12-07. Seven stars, a real
project, not a fixture.

| | |
|---|---:|
| test files changed | 28 (17 client, 11 server) |
| measured | 17 client tests |
| green on head | 17 / 17 |
| red on the old code | 15 / 17 |
| — `assertion` | 10 |
| — `runtime` | 4 |
| — `build` | 1 |
| green on the old code too | 2 |

Reading: 10 of the PR's client tests fail on the old code with an **assertion**
— they distinguish old from new, and the gate would accept them. Four fail by
crashing on a symbol the old code does not have (a new API; the gate calls that
`runtime` and refuses it as proof). One cannot import a new module (`build`).
The two green ones only add a required field to a fixture; they do not claim to
prove the change — a fixture update that passes on both sides is not a fake
test.

Not measured: the 11 server test files of the same PR (the server suite is a
separate measurement) and the PR's other 59 files. This row says nothing about
them.

Raw result, one line per test:

```json
{"repo":"steilerDev/cornerstone","pr":2398,"base":"a6160b5e4660bc0c52fa6f65349a14b169143d4a","head":"1bb7a96ae6ff50edcd833e6b77d97250c859cf0f","reverted":true,"green_on_head":true,"results":[
{"test":"client/src/components/Badge/GrantChips.test.tsx","red":true,"class":"assertion"},
{"test":"client/src/components/ConfirmDialog/DeleteConfirmDialog.test.tsx","red":true,"class":"assertion"},
{"test":"client/src/components/EntityPicker/EntityPicker.test.tsx","red":true,"class":"assertion"},
{"test":"client/src/components/EntityPicker/entityPickerKinds.test.ts","red":true,"class":"runtime"},
{"test":"client/src/hooks/useDeleteImpact.test.tsx","red":true,"class":"assertion"},
{"test":"client/src/lib/grantCountNote.test.ts","red":true,"class":"build"},
{"test":"client/src/objectForms/grantForm.test.tsx","red":true,"class":"assertion"},
{"test":"client/src/pages/BudgetOverviewPage/BudgetOverviewPage.test.tsx","red":true,"class":"assertion"},
{"test":"client/src/pages/BudgetSourcesPage/FinancingPage.test.tsx","red":true,"class":"runtime"},
{"test":"client/src/pages/HouseholdItemDetailPage/usePurchaseSummaryFacts.test.tsx","red":true,"class":"assertion"},
{"test":"client/src/pages/HouseholdItemsPage/usePurchaseRows.test.tsx","red":false,"class":"green"},
{"test":"client/src/pages/SubsidyProgramsPage/GrantDetailsSection.test.tsx","red":true,"class":"runtime"},
{"test":"client/src/pages/SubsidyProgramsPage/GrantEligibilitySection.picker.test.tsx","red":true,"class":"assertion"},
{"test":"client/src/pages/SubsidyProgramsPage/GrantEligibilitySection.test.tsx","red":true,"class":"assertion"},
{"test":"client/src/pages/SubsidyProgramsPage/GrantPage.test.tsx","red":true,"class":"runtime"},
{"test":"client/src/pages/WorkItemDetailPage/useTaskSummaryFacts.test.tsx","red":true,"class":"assertion"},
{"test":"client/src/pages/WorkItemsPage/useTaskRows.test.tsx","red":false,"class":"green"}
]}
```

## 2026-12-16 — `tphummel/junk#386`

`Monopoly asset manager: add nearest-$5 cash mode when starting a game` — a
3-file change with `Co-Authored-By: Claude Sonnet 5.5` in the commit and a
Claude session link, merged 2026-12-16.

Base `0036993dd3aea538710ce53a42663fa263c55543` · head
`d59b27832772ffe2afaf5aa00ee71b687fd8b133`.

| | |
|---|---:|
| test files changed | 1 |
| measured | 1 |
| green on head | 1 / 1 (56 tests) |
| red on the old code | 1 / 1 |
| — `assertion` | 0 |
| — `runtime` | 0 |
| — `build` | 1 |
| green on the old code too | 0 |

Reading: the changed test imports `cashRound`, a new export of `tracker.js`.
On the base tree that export does not exist, so Node fails while loading the
module and no test runs — the gate calls that `build` and refuses it. The
test command is the repo's own `node --experimental-strip-types --no-warnings
--test`, and it needs no install: `tracker.js` is pure logic.

Not measured: the two non-test files of the PR (`index.html` and `tracker.js`)
and the repository's other test files.

Raw result, one line per test:

```json
{"repo":"tphummel/junk","pr":386,"base":"0036993dd3aea538710ce53a42663fa263c55543","head":"d59b27832772ffe2afaf5aa00ee71b687fd8b133","reverted":true,"green_on_head":true,"results":[
{"test":"api/monopoly-asset-manager.test.mjs","red":true,"class":"build"}
]}
```

## 2026-12-16 — `lpmaximus/datapulse#30`

`Documento com dois códigos: nº do cliente e nº da projetista` — an 18-file
change whose body ends with `Generated by Claude Code` and `Co-Authored-By:
Claude <noreply@anthropic.com>`, merged 2026-12-16.

Base `c4071c2c0f203903c94acf7fbe8a8e63c8b33aee` · head
`af1eee192fd22051c7f37bc1577c87c73066d156`.

| | |
|---|---:|
| test files changed | 3 (2 unit, 1 Postgres integration) |
| measured | 2 unit tests |
| green on head | 2 / 2 (49 tests) |
| red on the old code | 2 / 2 |
| — `assertion` | 2 |
| — `runtime` | 0 |
| — `build` | 0 |
| green on the old code too | 0 |

Reading: both changed unit test files fail on the old code with assertions
that the new fields and parses are absent: in `documents.test.mjs` the search
filter and the highlighted client code fail (2 of 44 tests), and in
`parse-document-list.test.mjs` the two-code parse and the generic `Nº` column
fallback fail (2 of 5 tests). CI runs `npm ci`, `npm run typecheck`, `npm
test`, `npm run build`; the install needs a dummy `DATABASE_URL` only because
`postinstall` runs `prisma generate`.

Not measured: `test/isolation/lifecycle.test.mts` (the CI isolation job starts
a Postgres service) and the PR's other 15 files.

Raw result, one line per test:

```json
{"repo":"lpmaximus/datapulse","pr":30,"base":"c4071c2c0f203903c94acf7fbe8a8e63c8b33aee","head":"af1eee192fd22051c7f37bc1577c87c73066d156","reverted":true,"green_on_head":true,"results":[
{"test":"test/documents.test.mjs","red":true,"class":"assertion"},
{"test":"test/parse-document-list.test.mjs","red":true,"class":"assertion"}
]}
```

## 2026-12-16 — `celioNascimento/lev#336`

`feat(muse): avisos entre adultos pelo Muse de cada um (PR 4)` — a 19-file
change with `Co-Authored-By: Claude <noreply@anthropic.com>` in the commits
and `Generated by Claude Code` in the body, merged 2026-12-16.

Base `0e1ad03202d8e62544b4e7ce0c880f4e9d434d09` · head
`99942678a04f6500fc945fc6d0f5acf649cedecb`.

| | |
|---|---:|
| test files changed | 5 |
| measured | 5 |
| green on head | 5 / 5 (110 tests) |
| red on the old code | 5 / 5 |
| — `assertion` | 3 |
| — `runtime` | 2 |
| — `build` | 0 |
| green on the old code too | 0 |

Reading: `lista-branca`, `respostas` and `quadro-agenda` fail on the old code
with assertion mismatches (1, 1 and 8 failing tests). `openapi` also has
assertion failures, but one old-tree test throws `TypeError: Cannot read
properties of undefined (reading 'get')` on the missing route, so the
classifier reads the run as `runtime`. `muse-avisos.test.ts` imports a new
module `./muse-avisos` that the old tree does not have; vitest prints
`Error: Failed to resolve import`, which matches the classifier's `runtime`
marker rather than `build`, and the gate refuses it either way. Install used
`npm ci --ignore-scripts` (the package has no root postinstall; plain `npm ci`
hit an ENOTEMPTY extraction error in this environment) and `npx vitest run`.

Not measured: the PR's other 14 files (API routes, services and types).

Raw result, one line per test:

```json
{"repo":"celioNascimento/lev","pr":336,"base":"0e1ad03202d8e62544b4e7ce0c880f4e9d434d09","head":"99942678a04f6500fc945fc6d0f5acf649cedecb","reverted":true,"green_on_head":true,"results":[
{"test":"lib/muse/lista-branca.test.ts","red":true,"class":"assertion"},
{"test":"lib/muse/openapi.test.ts","red":true,"class":"runtime"},
{"test":"lib/muse/respostas.test.ts","red":true,"class":"assertion"},
{"test":"services/muse-avisos.test.ts","red":true,"class":"runtime"},
{"test":"services/quadro-agenda.test.ts","red":true,"class":"assertion"}
]}
```

## 2026-12-16 — `mrwskx/papyrus-ui#277`

`feat: size icons and avatars with size-* and add caption bold` — a change in
a small React UI kit, with `Co-Authored-By: Claude Opus 5.5
<noreply@anthropic.com>`, merged 2026-12-16. (29 files changed, 2 unit test
files.)

Base `ef84e04a8886d4bec108016caee872d8f0381fc2` · head
`895a316fb10895120e24bfd5ad9e9f317c1e34b8`.

| | |
|---|---:|
| test files changed | 2 |
| measured | 2 |
| green on head | 2 / 2 (29 tests) |
| red on the old code | 2 / 2 |
| — `assertion` | 1 |
| — `runtime` | 1 |
| — `build` | 0 |
| green on the old code too | 0 |

Reading: `theme.compile.test.ts` fails on an assertion — the old `theme.css`
does not compile the new `.text-caption-bold` utility. `avatar.test.tsx` has
three failing DOM queries (`getByRole('img', …)` and `getByText('P')`), thrown
as `TestingLibraryElementError`, which the classifier matches as `runtime`
because the error line comes before the assertion markers. Install and build
used the repo's CI steps (`corepack pnpm install --frozen-lockfile`,
`corepack pnpm build`, then `corepack pnpm vitest run`); pnpm 11.8.0 on Node
22.

Not measured: the other 27 files, mostly component sources, stories and docs.

Raw result, one line per test:

```json
{"repo":"mrwskx/papyrus-ui","pr":277,"base":"ef84e04a8886d4bec108016caee872d8f0381fc2","head":"895a316fb10895120e24bfd5ad9e9f317c1e34b8","reverted":true,"green_on_head":true,"results":[
{"test":"src/components/avatar/avatar.test.tsx","red":true,"class":"runtime"},
{"test":"src/theme.compile.test.ts","red":true,"class":"assertion"}
]}
```

## 2026-12-16 — `mrwskx/papyrus-ui#278`

`chore: check that design docs follow theme tokens` — the next PR in the same
repository, with the same `Co-Authored-By: Claude Opus 5.5
<noreply@anthropic.com>` marker, merged 2026-12-16. It adds a new test file
for the design-sync script (9 files changed).

Base `538fcc1f3eeea211aec9b21b029ef0b0ac5e69d3` (the merge of #277) · head
`6d0449146c2e95c7d1e831d2b53e355e862fa1f0`.

| | |
|---|---:|
| test files changed | 1 (added) |
| measured | 1 |
| green on head | 1 / 1 (22 tests) |
| red on the old code | 1 / 1 |
| — `assertion` | 0 |
| — `runtime` | 1 |
| — `build` | 0 |
| green on the old code too | 0 |

Reading: the test imports `./check-design-sync.utils`, a module the PR adds.
Reversing the non-test files leaves the import unresolved; vitest prints
`Error: Failed to resolve import`, which the classifier calls `runtime` (not
`build`, because that exact phrase is not in the gating marker list). The
test never ran, so the gate refuses it. All 22 tests pass on head with the
same installed dependencies as #277.

Not measured: the PR's other 8 files (scripts, skills, docs and workflow).

Raw result, one line per test:

```json
{"repo":"mrwskx/papyrus-ui","pr":278,"base":"538fcc1f3eeea211aec9b21b029ef0b0ac5e69d3","head":"6d0449146c2e95c7d1e831d2b53e355e862fa1f0","reverted":true,"green_on_head":true,"results":[
{"test":"scripts/check-design-sync/check-design-sync.utils.test.ts","red":true,"class":"runtime"}
]}
```

## What these rows do not say

- They do not say the patch is correct — only that the test distinguishes old
  from new.
- They do not say the test covers the finding; the gate checks that the test is
  red on the old code, not that it is about the issue.
- A `runtime` or `build` red is expected for a PR that adds a new API or a new
  module. The gate refuses those as proof; the row reports them rather than
  hiding them in the `assertion` count.
- Sample size: six PRs across five repositories is still one batch. The number
  that matters is the share over many repositories, and that number needs
  twenty rows before it is worth a sentence. The five new rows measured eleven
  test files: eleven green on head, eleven red on the old code — six
  `assertion`, four `runtime`, one `build`, and none passed on the old code.
