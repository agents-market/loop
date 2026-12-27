# What the gate proves on other people's pull requests

The gate makes one small, testable claim: a patch is accepted only when the
test the patch adds **fails on the old code** and **passes on the patch**. This
page measures that claim on merged pull requests in public repositories — pull
requests this loop did not write.

The first twenty-one rows are the original small sample, from pull requests
with AI provenance markers (the author, co-author and body markers are noted in
the rows below). The first row is one repository and one pull request, measured
alone and written to be reproducible rather than flattering. The next five rows
are a first batch from four more repositories, measured the same way on
2026-12-16. The last fifteen rows of that sample are one batch from
`steilerDev/cornerstone`, measured with the harness in
`agents-market/github-workflows` (`scripts/loop-yield.py`). Those twenty-one
rows across five repositories are a narrow sample, not a verdict — sixteen of
them come from one repository, so the per-repository share is not broad.

From 2026-12-22 through 2026-12-27 a broader wave measured 190 more merged pull
requests across 33 repositories (494 changed unit test files). These are merged
public pull requests that changed unit tests, from repositories selected for an
active PR flow; AI authorship was **not** verified for each of them, so they
are not called AI-generated. Their per-repository table is in the
*The 2026-12-22 – 2026-12-27 waves* section below, with sanitized raw receipts
in [`docs/yield/`](yield/). With the original
twenty-one rows, the page now covers 211 pull requests across 38 repositories
and 732 changed test files — a broader sample, still not a representative
survey.

## Method

For one merged pull request:

1. **Which tests.** The unit test files the PR changed (`*.test.ts`,
   `*.test.tsx`, `*.test.mjs`); end-to-end and database-service integration
   tests are excluded, because they need a running application or service and
   are not what the gate runs. The 2026-12 waves kept that rule but also picked
   up `*.spec.ts(x)` and tests under `__tests__`, and measured a named suite
   slice in repositories with several test roots (for example only
   `apps/agor-daemon/src/` for `Preset-io/agor` and `packages/core/tests/` for
   `web-infra-dev/rstest`).
2. **Head.** The PR head, all changed tests at once. This must be green;
   otherwise the environment is wrong and nothing below it means anything.
   Entries whose head was not green are reported as head-fail and excluded from
   totals (9 in the 2026-12 waves).
3. **Old.** The same tests, with every non-test file reverted to the PR's base
   commit — the gate's own `revert()` rule. The first six rows ran the changed
   test files one at a time. The cornerstone batch ran all changed test files
   in one Jest invocation per tree: Jest isolates test suites, so a failed
   import in one suite does not hide another suite's assertion, and `--json`
   reports each suite's own status and message. Re-running #2398 with the
   harness gave the same seventeen classes as the one-at-a-time result. The
   2026-12 waves used the same revert rule; some repositories needed a small
   adapter to normalize bun `test`, `node:test` TAP, Rstest or multi-package
   workspace Vitest/Jest JSON into the same per-file result shape.
4. **Class.** The gate's own classifier (`scripts/loop-gate.py`,
   `classify_red`):
   - `assertion` — the test ran and failed on what it asserted;
   - `runtime` — the old code raised inside the test, so the test never
     asserted;
   - `build` — an import or compile error: the test never ran;
   - `unknown` — the classifier could not read the failure, or the runner's
     JSON did not name the file; the gate refuses it;
   - `green` — the test passed on the old code too.
5. **Runner.** The repository's own Node version and its CI steps (`npm ci`,
   `npm run build -w shared`, `node --experimental-vm-modules … jest`), in a
   throwaway container or a fresh clone. Nothing is written to the measured
   repository. The five small rows from 2026-12-16 used Node 22.23.4 in fresh
   clones under a temp directory; the cornerstone batch used Node 24.22.1, the
   repository's installed dependencies and `npm run build -w shared`, in
   disposable clones. The 2026-12-22 – 2026-12-27 waves ran in disposable
   clones with each repository's own Node/package-manager version and its own
   runner (Vitest, Jest, `bun test`, `node:test` or Rstest), following its CI
   steps; commands and suite slices vary by repository and are noted with the
   table below.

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

## 2026-12-16 — `steilerDev/cornerstone`, batch of merged AI pull requests

15 more merged pull requests from the same repository as the first row,
measured in one batch with the harness in
[`agents-market/github-workflows`](https://github.com/agents-market/github-workflows/blob/main/scripts/loop-yield.py)
(`scripts/loop-yield.py`, added in
[#159](https://github.com/agents-market/github-workflows/pull/159)). Only the
client unit test files the PR changed are measured; server tests are not
measured in this environment.

| PR | merged | test files changed | measured (client) | `assertion` | `runtime` | `build` | `unknown` | green on old |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [#2410](https://github.com/steilerDev/cornerstone/pull/2410) | 2026-12-10 | 41 | 13 | 4 | 1 | 8 | 0 | 0 |
| [#2402](https://github.com/steilerDev/cornerstone/pull/2402) | 2026-12-07 | 27 | 15 | 5 | 0 | 9 | 1 | 0 |
| [#2397](https://github.com/steilerDev/cornerstone/pull/2397) | 2026-12-06 | 10 | 10 | 7 | 1 | 0 | 0 | 2 |
| [#2396](https://github.com/steilerDev/cornerstone/pull/2396) | 2026-12-07 | 23 | 16 | 7 | 5 | 1 | 0 | 3 |
| [#2387](https://github.com/steilerDev/cornerstone/pull/2387) | 2026-12-01 | 7 | 7 | 7 | 0 | 0 | 0 | 0 |
| [#2377](https://github.com/steilerDev/cornerstone/pull/2377) | 2026-11-27 | 4 | 2 | 1 | 0 | 0 | 0 | 1 |
| [#2374](https://github.com/steilerDev/cornerstone/pull/2374) | 2026-11-25 | 4 | 4 | 2 | 0 | 0 | 0 | 2 |
| [#2370](https://github.com/steilerDev/cornerstone/pull/2370) | 2026-11-25 | 12 | 12 | 2 | 7 | 1 | 2 | 0 |
| [#2360](https://github.com/steilerDev/cornerstone/pull/2360) | 2026-11-16 | 17 | 17 | 6 | 2 | 9 | 0 | 0 |
| [#2357](https://github.com/steilerDev/cornerstone/pull/2357) | 2026-11-13 | 11 | 9 | 1 | 0 | 6 | 0 | 2 |
| [#2346](https://github.com/steilerDev/cornerstone/pull/2346) | 2026-10-28 | 30 | 21 | 4 | 1 | 12 | 1 | 3 |
| [#2341](https://github.com/steilerDev/cornerstone/pull/2341) | 2026-10-27 | 20 | 19 | 3 | 2 | 9 | 3 | 2 |
| [#2339](https://github.com/steilerDev/cornerstone/pull/2339) | 2026-10-26 | 33 | 24 | 11 | 4 | 5 | 2 | 2 |
| [#2335](https://github.com/steilerDev/cornerstone/pull/2335) | 2026-10-25 | 35 | 24 | 7 | 1 | 13 | 0 | 3 |
| [#2329](https://github.com/steilerDev/cornerstone/pull/2329) | 2026-10-22 | 23 | 17 | 8 | 3 | 3 | 0 | 3 |
| **15 PRs** | | **297** | **210** | **75** | **27** | **76** | **9** | **23** |

Reading: 210 changed client test files — 187 failed on the old code and 23
passed on both sides. The gate accepts only `assertion` as proof, so 75 files
(36%) would be accepted; 27 crashed on the old code, 76 failed to load or
compile, and 9 were `unknown` (refused).

Not counted: five PRs whose changed client tests were not green on head in
this environment (#2347, #2361, #2362, #2369, #2375) — a non-green head means
the environment is wrong, so the old-code result would mean nothing; and two
PRs with more than 24 changed client test files (#2340, #2371), not sampled.

Raw results, one line per PR (one entry per changed client test file in `results`):

```json
[
{"repo":"steilerDev/cornerstone","pr":2410,"base":"2d9e18547c02f172e5aa8484f4272e75dea03c53","head":"0ef7ae977db9c78a9d3bd926b194474c7d8b38c8","reverted":true,"green_on_head":true,"results":[{"test":"client/src/App.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/Badge/statusBadgeVariants.test.tsx","red":true,"class":"build"},{"test":"client/src/components/FileList/UploadStatus.test.tsx","red":true,"class":"build"},{"test":"client/src/hooks/useStatusBadgeVariants.test.tsx","red":true,"class":"assertion"},{"test":"client/src/i18n/unionKeys.test.ts","red":true,"class":"assertion"},{"test":"client/src/lib/backupsApi.test.ts","red":true,"class":"build"},{"test":"client/src/lib/errorTranslation.test.ts","red":true,"class":"runtime"},{"test":"client/src/lib/formatters.test.ts","red":true,"class":"assertion"},{"test":"client/src/lib/integrationStatus.test.ts","red":true,"class":"build"},{"test":"client/src/pages/BackupsPage/BackupsPage.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/BackupsPage/BackupsPage.upload.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/BackupsPage/useBackupUpload.test.tsx","red":true,"class":"build"},{"test":"client/src/styles/tokenContrast.test.ts","red":true,"class":"build"}]},
{"repo":"steilerDev/cornerstone","pr":2402,"base":"0627ba12dcf9a980c489350fa5ed8f77acd8f71d","head":"da1b6281b2b7affb109ad425af1b73cf3cdf3fc0","reverted":true,"green_on_head":true,"results":[{"test":"client/src/components/Badge/statusBadgeVariants.test.tsx","red":true,"class":"build"},{"test":"client/src/components/DavAccessCard/DavAccessCard.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/DavAccessCard/SecretReveal.test.tsx","red":true,"class":"unknown"},{"test":"client/src/components/ObjectForm/ObjectForm.test.tsx","red":true,"class":"assertion"},{"test":"client/src/hooks/useAnchorHeadingFocus.test.tsx","red":true,"class":"build"},{"test":"client/src/hooks/useStatusBadgeVariants.test.tsx","red":true,"class":"assertion"},{"test":"client/src/i18n/unionKeys.test.ts","red":true,"class":"assertion"},{"test":"client/src/lib/apiTokenExpiry.test.ts","red":true,"class":"build"},{"test":"client/src/lib/apiTokensApi.test.ts","red":true,"class":"build"},{"test":"client/src/navigation/searchDestinations.extras.test.ts","red":true,"class":"assertion"},{"test":"client/src/objectForms/ApiTokenCreateProvider.test.tsx","red":true,"class":"build"},{"test":"client/src/objectForms/apiTokenForm.test.tsx","red":true,"class":"build"},{"test":"client/src/objectForms/useApiTokenCreate.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/ProfilePage/ApiTokensCard.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/ProfilePage/ProfilePage.test.tsx","red":true,"class":"build"}]},
{"repo":"steilerDev/cornerstone","pr":2397,"base":"e6c8823422c4d16de1da4fea5c46a0a46e310f47","head":"ca3b44bd19091ac6af6ed02b1f7296e6c4d0f69d","reverted":true,"green_on_head":true,"results":[{"test":"client/src/components/FeedRow/DiaryEntryFeedRow.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/FeedRow/FeedRow.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/PageLayout/PageLayout.home.test.tsx","red":false,"class":"green"},{"test":"client/src/components/PageLayout/PageLayout.test.tsx","red":false,"class":"green"},{"test":"client/src/pages/HistoryPage/HistoryPage.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/HomePage/HomePage.test.tsx","red":true,"class":"runtime"},{"test":"client/src/pages/IntegrationsPage/IntegrationCard.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/IntegrationsPage/IntegrationsPage.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/ManagePage/ManagePage.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/ProfilePage/ProfilePage.test.tsx","red":true,"class":"assertion"}]},
{"repo":"steilerDev/cornerstone","pr":2396,"base":"8d361531aca4c33c0ad15a45d6c663c03f647212","head":"2a1e7e210ece21e076f6ae25eeab531f4c0f19a1","reverted":true,"green_on_head":true,"results":[{"test":"client/src/components/ObjectList/ObjectList.test.tsx","red":true,"class":"runtime"},{"test":"client/src/components/ObjectList/ObjectListRow.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/ObjectList/ObjectListToolbar.test.tsx","red":false,"class":"green"},{"test":"client/src/components/ObjectList/grouping.test.ts","red":false,"class":"green"},{"test":"client/src/components/ObjectList/objectListUrl.test.ts","red":true,"class":"build"},{"test":"client/src/components/ObjectList/useObjectList.test.tsx","red":true,"class":"assertion"},{"test":"client/src/lib/paperlessApi.test.ts","red":true,"class":"assertion"},{"test":"client/src/pages/DocumentsPage/DocumentsPage.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/DocumentsPage/documentRows.test.tsx","red":false,"class":"green"},{"test":"client/src/pages/DocumentsPage/useDocumentsList.test.tsx","red":true,"class":"runtime"},{"test":"client/src/pages/VendorDetailPage/VendorDetailPage.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/VendorsPage/VendorsPage.test.tsx","red":true,"class":"runtime"},{"test":"client/src/pages/VendorsPage/companiesListUrl.test.ts","red":true,"class":"assertion"},{"test":"client/src/pages/VendorsPage/companyColumnPreferences.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/VendorsPage/useCompaniesList.test.tsx","red":true,"class":"runtime"},{"test":"client/src/pages/VendorsPage/useCompanyRows.test.tsx","red":true,"class":"runtime"}]},
{"repo":"steilerDev/cornerstone","pr":2387,"base":"c55ef1e8ccb688ac963d53a0ae86173b76076511","head":"918130aa076947f295ce032728b4bd06a2141e38","reverted":true,"green_on_head":true,"results":[{"test":"client/src/components/ReferenceList/ReferenceList.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/TradesManager/TradesManager.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/TreeTable/TreeTable.test.tsx","red":true,"class":"assertion"},{"test":"client/src/hooks/useReferenceListData.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/AreasPage/AreasPage.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/AreasPage/useAreasIndex.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/ManagePage/ManagePage.test.tsx","red":true,"class":"assertion"}]},
{"repo":"steilerDev/cornerstone","pr":2377,"base":"33adc063752647f060301909c149348939bff57c","head":"1380607f5c410b2df10f15044905231c4519a6f4","reverted":true,"green_on_head":true,"results":[{"test":"client/src/App.lazyRoutes.test.tsx","red":false,"class":"green"},{"test":"client/src/navigation/RouteGate.test.tsx","red":true,"class":"assertion"}]},
{"repo":"steilerDev/cornerstone","pr":2374,"base":"f40ed582afbe1c9ef734c721b219f246725916ff","head":"3a53e17c9f9568925a0fe2ddf27f5b052f3401a2","reverted":true,"green_on_head":true,"results":[{"test":"client/src/components/photos/PhotoAnnotator/PhotoAnnotator.test.tsx","red":false,"class":"green"},{"test":"client/src/i18n/consolidatedKeys.test.ts","red":true,"class":"assertion"},{"test":"client/src/i18n/deadKeys.test.ts","red":true,"class":"assertion"},{"test":"client/src/pages/SetupPage/SetupPage.test.tsx","red":false,"class":"green"}]},
{"repo":"steilerDev/cornerstone","pr":2370,"base":"adf7edabdf1678a330b7a1ae9bfa8402775e08bb","head":"83384f6173bef5bcadfd236409892f6c10e3dbef","reverted":true,"green_on_head":true,"results":[{"test":"client/src/components/ObjectForm/ObjectFormField.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/ReferenceList/ReferenceList.test.tsx","red":true,"class":"runtime"},{"test":"client/src/components/TradesManager/TradesManager.test.tsx","red":true,"class":"assertion"},{"test":"client/src/objectForms/costCategoryForm.test.tsx","red":true,"class":"unknown"},{"test":"client/src/objectForms/orientationForm.test.tsx","red":true,"class":"runtime"},{"test":"client/src/objectForms/purchaseCategoryForm.test.tsx","red":true,"class":"runtime"},{"test":"client/src/objectForms/referenceForm.test.ts","red":true,"class":"build"},{"test":"client/src/objectForms/tradeForm.test.tsx","red":true,"class":"runtime"},{"test":"client/src/objectForms/userForm.test.tsx","red":true,"class":"unknown"},{"test":"client/src/pages/ManagePage/ManagePage.test.tsx","red":true,"class":"runtime"},{"test":"client/src/pages/ManagePage/referenceForms.test.tsx","red":true,"class":"runtime"},{"test":"client/src/pages/UserManagementPage/UserManagementPage.test.tsx","red":true,"class":"runtime"}]},
{"repo":"steilerDev/cornerstone","pr":2360,"base":"4d81b00a0e38f3ecc9f68c0329db18ca4504b1ba","head":"527e6a9ddf440560377b25eb4a230923d361b2b9","reverted":true,"green_on_head":true,"results":[{"test":"client/src/components/AppShell/AppShell.test.tsx","red":true,"class":"runtime"},{"test":"client/src/components/CommandSearch/CommandSearchContext.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/CreateMenu/CreateMenuContext.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/KeyboardShortcutsHelp/KeyboardShortcutsHelp.test.tsx","red":true,"class":"runtime"},{"test":"client/src/components/KeyboardShortcutsHelp/ShortcutsHelpProvider.test.tsx","red":true,"class":"build"},{"test":"client/src/components/KeyboardShortcutsHelp/keyCaps.test.ts","red":true,"class":"build"},{"test":"client/src/components/MoreSheet/MoreSheet.test.tsx","red":true,"class":"build"},{"test":"client/src/components/OverflowMenu/OverflowMenu.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/UserMenu/UserMenu.test.tsx","red":true,"class":"build"},{"test":"client/src/hooks/shortcutRegistry.test.tsx","red":true,"class":"build"},{"test":"client/src/hooks/useGoToShortcuts.test.tsx","red":true,"class":"build"},{"test":"client/src/hooks/useKeyboardShortcuts.test.ts","red":true,"class":"build"},{"test":"client/src/hooks/useUserMenuModel.test.tsx","red":true,"class":"build"},{"test":"client/src/lib/shortcutPreference.test.ts","red":true,"class":"build"},{"test":"client/src/pages/HouseholdItemDetailPage/HouseholdItemDetailPage.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/MilestoneDetailPage/MilestoneDetailPage.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/WorkItemDetailPage/WorkItemDetailPage.test.tsx","red":true,"class":"assertion"}]},
{"repo":"steilerDev/cornerstone","pr":2357,"base":"55db33b654b37f3a49ff9a76924ce8f2335a2296","head":"a6f3f18ebcc21e64df92c5524dc7d558195039e1","reverted":true,"green_on_head":true,"results":[{"test":"client/src/components/SectionCard/SectionCard.controller.test.tsx","red":true,"class":"assertion"},{"test":"client/src/lib/milestonesApi.test.ts","red":false,"class":"green"},{"test":"client/src/pages/MilestoneDetailPage/MilestoneCountsTowardList.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/MilestoneDetailPage/MilestoneDetailPage.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/MilestoneDetailPage/MilestoneOverviewPanel.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/MilestoneDetailPage/MilestoneWaitingForList.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/MilestoneDetailPage/MilestoneWorkPanel.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/MilestoneDetailPage/useMilestoneSummaryFacts.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/MilestonesPage/MilestonesPage.test.tsx","red":false,"class":"green"}]},
{"repo":"steilerDev/cornerstone","pr":2346,"base":"bccfa7d89015405c0a61ec836a54e2beb44720bd","head":"87657daf7cfaca1b285de06a27b2e05eb30a7b28","reverted":true,"green_on_head":true,"results":[{"test":"client/src/App.test.tsx","red":false,"class":"green"},{"test":"client/src/components/ObjectList/ObjectList.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/ObjectList/ObjectListGroup.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/ObjectList/ObjectListRangeFilters.test.tsx","red":true,"class":"build"},{"test":"client/src/components/ObjectList/grouping.test.ts","red":true,"class":"build"},{"test":"client/src/components/ObjectList/rangeParams.test.ts","red":true,"class":"build"},{"test":"client/src/components/ObjectList/useObjectList.test.tsx","red":true,"class":"runtime"},{"test":"client/src/hooks/useColumnPreferences.test.ts","red":true,"class":"assertion"},{"test":"client/src/i18n/unionKeys.test.ts","red":true,"class":"build"},{"test":"client/src/lib/workItemsApi.test.ts","red":true,"class":"build"},{"test":"client/src/pages/InvoicesPage/InvoiceListFilters.test.tsx","red":false,"class":"green"},{"test":"client/src/pages/InvoicesPage/invoicesListUrl.test.ts","red":false,"class":"green"},{"test":"client/src/pages/WorkItemsPage/TaskBulkActions.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/WorkItemsPage/TaskListFilters.test.tsx","red":true,"class":"unknown"},{"test":"client/src/pages/WorkItemsPage/TaskRowCommand.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/WorkItemsPage/WorkItemsPage.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/WorkItemsPage/tasksListUrl.test.ts","red":true,"class":"build"},{"test":"client/src/pages/WorkItemsPage/useTaskActions.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/WorkItemsPage/useTaskRows.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/WorkItemsPage/useTasksList.test.tsx","red":true,"class":"build"},{"test":"client/src/types/figureKind.test.ts","red":true,"class":"assertion"}]},
{"repo":"steilerDev/cornerstone","pr":2341,"base":"06d8cc69bad371ea6c931880d7f50aae6cc995db","head":"67a6510be0120ceeafa2fd1bba1ceba732a195cb","reverted":true,"green_on_head":true,"results":[{"test":"client/src/App.lazyRoutes.test.tsx","red":false,"class":"green"},{"test":"client/src/App.test.tsx","red":true,"class":"unknown"},{"test":"client/src/components/AttentionList/AttentionRowView.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/CostLineTable/ConvertLinesTable.test.tsx","red":true,"class":"build"},{"test":"client/src/components/CostLineTable/CostLineRowParts.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/CostLineTable/costLineRows.test.ts","red":true,"class":"build"},{"test":"client/src/components/CostLineTable/retiredComponents.test.ts","red":true,"class":"assertion"},{"test":"client/src/components/Toast/ToastContext.undo.test.tsx","red":true,"class":"runtime"},{"test":"client/src/i18n/i18n.parity.test.ts","red":true,"class":"runtime"},{"test":"client/src/pages/InvoiceDetailPage/ConvertDetailsCard.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/InvoiceDetailPage/ConvertDocumentCard.test.tsx","red":true,"class":"unknown"},{"test":"client/src/pages/InvoiceDetailPage/ConvertOfferForm.test.tsx","red":true,"class":"unknown"},{"test":"client/src/pages/InvoiceDetailPage/ConvertPaymentsCard.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/InvoiceDetailPage/InvoiceConvertPage.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/InvoiceDetailPage/InvoiceDetailPage.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/InvoiceDetailPage/convertLines.test.ts","red":true,"class":"build"},{"test":"client/src/pages/InvoiceDetailPage/useConvertDocument.test.ts","red":true,"class":"build"},{"test":"client/src/pages/InvoiceDetailPage/useConvertOffer.test.ts","red":true,"class":"build"},{"test":"client/src/pages/InvoiceDetailPage/useInvoiceRecord.test.ts","red":false,"class":"green"}]},
{"repo":"steilerDev/cornerstone","pr":2339,"base":"a5a86a902c821bc36a18a77c0b37e54acaee9445","head":"742a0687b9153b742666350ce8fd663c2203418b","reverted":true,"green_on_head":true,"results":[{"test":"client/src/App.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/CostLineForm/AutoItemizeLines.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/ObjectList/ObjectList.hidden.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/ObjectList/ObjectList.test.tsx","red":true,"class":"runtime"},{"test":"client/src/components/ObjectList/ObjectListRow.test.tsx","red":true,"class":"runtime"},{"test":"client/src/components/ObjectList/ObjectListToolbar.test.tsx","red":true,"class":"runtime"},{"test":"client/src/components/ObjectList/useObjectList.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/SelectionActionBar/SelectionActionBar.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/StatusMenu/StatusMenu.test.tsx","red":true,"class":"runtime"},{"test":"client/src/components/reports/ReportInvoiceList.test.tsx","red":true,"class":"assertion"},{"test":"client/src/hooks/useColumnPreferences.test.ts","red":true,"class":"assertion"},{"test":"client/src/i18n/statusWords.test.ts","red":true,"class":"assertion"},{"test":"client/src/lib/invoicesApi.test.ts","red":true,"class":"assertion"},{"test":"client/src/pages/BudgetOverviewPage/BudgetOverviewPage.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/HomePage/PulseSection.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/InvoicesPage/InvoiceListFilters.test.tsx","red":true,"class":"unknown"},{"test":"client/src/pages/InvoicesPage/InvoiceMarkPaid.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/InvoicesPage/InvoicesPage.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/InvoicesPage/invoicesListUrl.test.ts","red":true,"class":"build"},{"test":"client/src/pages/InvoicesPage/openItemsUtils.test.ts","red":false,"class":"green"},{"test":"client/src/pages/InvoicesPage/useInvoiceCreate.test.tsx","red":true,"class":"unknown"},{"test":"client/src/pages/InvoicesPage/useInvoiceRows.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/InvoicesPage/useInvoicesList.test.tsx","red":true,"class":"build"},{"test":"client/src/types/figureKind.test.ts","red":false,"class":"green"}]},
{"repo":"steilerDev/cornerstone","pr":2335,"base":"655e3ac3509050b4be2f7795677ae4938738ec79","head":"e6387cd94a84863fcb0c0ee71c3328321812462b","reverted":true,"green_on_head":true,"results":[{"test":"client/src/App.test.tsx","red":false,"class":"green"},{"test":"client/src/components/CostBreakdownTable/BreakdownDrillList.test.tsx","red":true,"class":"build"},{"test":"client/src/components/CostBreakdownTable/BreakdownTableView.test.tsx","red":true,"class":"build"},{"test":"client/src/components/CostBreakdownTable/BreakdownToolbar.guards.test.tsx","red":true,"class":"build"},{"test":"client/src/components/CostBreakdownTable/BreakdownToolbar.test.tsx","red":true,"class":"build"},{"test":"client/src/components/CostBreakdownTable/CostBreakdownTable.test.tsx","red":true,"class":"build"},{"test":"client/src/components/CostBreakdownTable/breakdownSettings.test.ts","red":true,"class":"build"},{"test":"client/src/components/CostBreakdownTable/breakdownTree.test.ts","red":true,"class":"build"},{"test":"client/src/components/MoneyFigure/MoneyFigure.test.tsx","red":true,"class":"build"},{"test":"client/src/components/ObjectList/ObjectListFiltersPanel.test.tsx","red":true,"class":"runtime"},{"test":"client/src/components/PageLayout/PageTitle.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/SummaryStrip/SummaryStrip.test.tsx","red":true,"class":"assertion"},{"test":"client/src/i18n/glossary.test.ts","red":true,"class":"assertion"},{"test":"client/src/i18n/unionKeys.test.ts","red":true,"class":"assertion"},{"test":"client/src/lib/budgetOverviewApi.test.ts","red":true,"class":"build"},{"test":"client/src/navigation/createEntries.test.ts","red":false,"class":"green"},{"test":"client/src/pages/BudgetOverviewPage/BudgetOverviewPage.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/BudgetOverviewPage/FundingSection.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/BudgetOverviewPage/useBreakdownSettings.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/ReportWizardPage/ReportWizardPage.branches.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/ReportWizardPage/ReportWizardPage.parts.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/ReportWizardPage/useReportTypePreset.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/SubsidyProgramsPage/SubsidyProgramsPage.test.tsx","red":false,"class":"green"},{"test":"client/src/types/figureKind.test.ts","red":true,"class":"assertion"}]},
{"repo":"steilerDev/cornerstone","pr":2329,"base":"3f7a23445d3bc94bd60eec0ea59afa47244d8b21","head":"9e11454ce7c9328e2f28649567902102353ad803","reverted":true,"green_on_head":true,"results":[{"test":"client/src/App.test.tsx","red":false,"class":"green"},{"test":"client/src/components/AttentionList/AttentionRowView.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/CostBreakdownTable/CostBreakdownTable.test.tsx","red":true,"class":"runtime"},{"test":"client/src/components/GanttChart/GanttChart.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/GanttChart/GanttTooltip.test.tsx","red":true,"class":"runtime"},{"test":"client/src/components/GanttChart/tooltipData.test.ts","red":true,"class":"assertion"},{"test":"client/src/components/StatTile/StatTile.test.tsx","red":true,"class":"assertion"},{"test":"client/src/components/calendar/CalendarView.test.tsx","red":true,"class":"runtime"},{"test":"client/src/components/calendar/CalendarView.unknownIds.test.tsx","red":false,"class":"green"},{"test":"client/src/lib/budgetOverviewApi.test.ts","red":true,"class":"build"},{"test":"client/src/pages/BudgetOverviewPage/BudgetOverviewPage.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/HomePage/PulseSection.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/InvoicesPage/InvoicesPage.openItems.test.tsx","red":false,"class":"green"},{"test":"client/src/pages/InvoicesPage/InvoicesPage.test.tsx","red":true,"class":"build"},{"test":"client/src/pages/TimelinePage/TimelinePage.test.tsx","red":true,"class":"assertion"},{"test":"client/src/pages/VendorDetailPage/VendorDetailPage.test.tsx","red":true,"class":"assertion"},{"test":"client/src/types/figureKind.test.ts","red":true,"class":"assertion"}]}
]
```

## The 2026-12-22 – 2026-12-27 waves

This section is a broader sample, separate from the twenty-one rows above: 190
unique valid merged pull requests across 33 public repositories, measured with
the same `loop-yield` method and classifier (`classify_red`). The rows are
merged public pull requests that changed unit tests, from repositories selected
because they had an active PR flow and a channel for a measurement post — not
because AI authorship was established. AI authorship was not verified for
these PRs, and a repository's rows are a slice of its merged PRs that changed
tests (usually recent ones), not all of its pull requests.

| Repository | Valid PRs | Tests | `assertion` | `runtime` | `build` | `unknown` | `green` | PRs with `assertion` | Head-fail excluded |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `agentconnect-md/agentconnect` | 4 | 11 | 6 | 1 | 4 | 0 | 0 | 4 | 0 |
| `agentes-chat/agentes-chat` | 6 | 34 | 24 | 6 | 4 | 0 | 0 | 6 | 0 |
| `alpic-ai/skybridge` | 11 | 12 | 8 | 0 | 3 | 0 | 1 | 8 | 0 |
| `apollographql/apollo-client-devtools` | 5 | 13 | 2 | 0 | 8 | 1 | 2 | 2 | 0 |
| `Bitterbot-AI/bitterbot-desktop` | 5 | 21 | 7 | 2 | 2 | 8 | 2 | 3 | 0 |
| `callstackincubator/rozenite` | 7 | 26 | 4 | 6 | 14 | 2 | 0 | 3 | 0 |
| `callstackincubator/simlock` | 5 | 9 | 5 | 2 | 1 | 0 | 1 | 3 | 0 |
| `capricorn86/happy-dom` | 5 | 12 | 9 | 1 | 2 | 0 | 0 | 5 | 0 |
| `Cawlumm/lyftr` | 6 | 8 | 6 | 1 | 0 | 0 | 1 | 5 | 0 |
| `cluesmith/codev` | 4 | 21 | 5 | 3 | 0 | 0 | 13 | 3 | 1 |
| `decionis/agentsafe` | 7 | 21 | 15 | 2 | 4 | 0 | 0 | 6 | 0 |
| `depwire/depwire` | 3 | 15 | 5 | 2 | 5 | 0 | 3 | 2 | 2 |
| `DiffoHQ/diffo` | 5 | 7 | 5 | 1 | 1 | 0 | 0 | 4 | 1 |
| `expressots/expressots` | 5 | 23 | 18 | 0 | 2 | 0 | 3 | 5 | 1 |
| `firefox-devtools/profiler` | 6 | 7 | 3 | 2 | 1 | 0 | 1 | 3 | 0 |
| `floci-io/floci-ui`‡ | 7 | 21 | 7 | 3 | 9 | 0 | 2 | 3 | 0 |
| `Get-Concord-AI/concord-mcp` | 8 | 11 | 6 | 1 | 2 | 0 | 2 | 6 | 0 |
| `happier-dev/happier` | 4 | 14 | 8 | 3 | 0 | 0 | 3 | 4 | 0 |
| `heypinchy/pinchy` | 6 | 8 | 7 | 1 | 0 | 0 | 0 | 5 | 0 |
| `intlify/vue-i18n`† | 3 | 6 | 4 | 2 | 0 | 0 | 0 | 2 | 2 |
| `made-in-common/node-modules-inspector` | 7 | 14 | 5 | 6 | 2 | 0 | 1 | 3 | 0 |
| `noodle-rest/noodle` | 8 | 26 | 13 | 6 | 2 | 0 | 5 | 7 | 0 |
| `open-mercato/cezar` | 5 | 14 | 7 | 6 | 0 | 0 | 1 | 4 | 1 |
| `OpenAEC-Foundation/open-calc-studio` | 4 | 18 | 2 | 1 | 15 | 0 | 0 | 2 | 0 |
| `openwong2kim/wmux` | 6 | 28 | 8 | 5 | 9 | 2 | 4 | 3 | 0 |
| `prapaa-ai/agav` | 7 | 14 | 11 | 1 | 1 | 0 | 1 | 6 | 1 |
| `Preset-io/agor` | 5 | 8 | 6 | 1 | 1 | 0 | 0 | 4 | 0 |
| `rajudandigam/agent-inspect` | 8 | 16 | 11 | 4 | 0 | 0 | 1 | 7 | 0 |
| `razzant/claudexor` | 5 | 22 | 12 | 4 | 4 | 0 | 2 | 4 | 0 |
| `samanhappy/mcphub` | 5 | 5 | 5 | 0 | 0 | 0 | 0 | 5 | 0 |
| `TanStack/devtools` | 5 | 5 | 2 | 1 | 0 | 0 | 2 | 2 | 0 |
| `web-infra-dev/rstest` | 6 | 9 | 5 | 2 | 0 | 0 | 2 | 4 | 0 |
| `zereight/gitlab-mcp` | 7 | 15 | 1 | 0 | 8 | 6 | 0 | 1 | 0 |
| **33 repositories** | **190** | **494** | **242** | **76** | **104** | **19** | **53** | **134** | **9** |

Reading: across the 33 repositories, 494 changed test files were measured on a
valid green head: 242 (49%) failed on the old code with an assertion and would
be accepted as proof; 76 crashed with `runtime`, 104 failed to load or compile
(`build`), 19 were `unknown` (refused), and 53 passed on both trees (`green`).
134 of the 190 valid PRs had at least one `assertion`; 9 additional PRs had a
non-green head in the local environment and are reported as excluded/not
measured rather than counted in the totals.

Footnotes and measurement slices:

- `†` `intlify/vue-i18n` is partial: 3 valid PRs / 6 tests; 2 more PRs (#3065,
  #3076) failed on head in `packages/vue-i18n-core/test/composer.test.ts`
  locally and are reported as not measured.
- `‡` `floci-io/floci-ui` was measured as two suites — `packages/api` with
  `bun test` and `packages/frontend` with Vitest. PR #497 appears in both
  files; the PR is counted once in the Valid PRs and PRs with assertion
  columns, while all test results are kept (7 unique PRs / 21 tests, matching
  the notes).
- `depwire/depwire`, `OpenAEC-Foundation/open-calc-studio`,
  `open-mercato/cezar` and `intlify/vue-i18n` were measured even though they
  did not receive a Discussion post in these waves (`cezar` was already in the
  earlier email list; `vue-i18n` was partial; `open-calc-studio` was not taken
  into a post batch).
- Suite selection is a slice, not a repository-wide claim: `Preset-io/agor`
  measured only `apps/agor-daemon/src/`; `TanStack/devtools` only
  `packages/devtools-a11y/tests/`; `web-infra-dev/rstest` only
  `packages/core/tests/` (through a Rstest-to-Jest JSON adapter);
  `noodle-rest/noodle` only the root `tests/` slice, not `gui/`;
  `cluesmith/codev` measured `packages/codev` with `CI=true` so integration
  tests were skipped; `open-mercato/cezar` ran with `--maxWorkers=1` and a
  clean `HOME`; `expressots/expressots` combined Jest and Vitest package
  runners (#1267 failed on head on 4 snapshot suites and is not counted);
  `Bitterbot-AI/bitterbot-desktop` and `callstackincubator/rozenite` used
  workspace/multi-config Vitest adapters, and several repositories needed
  JUnit/TAP/Rstest adapters to produce the same per-file JSON shape.
- All 9 head-fail entries (the last column): `DiffoHQ/diffo` #228;
  `cluesmith/codev` #2465; `depwire/depwire` #89 and #83; `open-mercato/cezar`
  #3103; `expressots/expressots` #1267; `intlify/vue-i18n` #3065 and #3076;
  `prapaa-ai/agav` #1513. A few other PRs were skipped before measurement
  because they needed a database, an e2e suite or a binary dependency, or
  touched only integration/e2e tests (for example `agentconnect` PRs that
  changed Postgres/Testcontainers tests and `alpic-ai/skybridge` #1182, an e2e
  spec); they are not in the 190 either.
- `unknown` clusters where a runner's output has no marker the classifier
  recognizes: 6 of 15 tests in `zereight/gitlab-mcp` (TAP/ENOENT output from
  refactor PRs), 8 of 21 in `Bitterbot-AI/bitterbot-desktop` (desktop renderer
  tests), 2 of 26 in `callstackincubator/rozenite`, 2 of 28 in
  `openwong2kim/wmux`. The gate refuses them, same as elsewhere.

Raw receipts, one JSON file per measured repository/suite (sanitized: any
machine-local clone or report paths were removed; fields are `repo`, `pr`,
`title`, `merged_at`, `base`, `head`, `reverted`, `green_on_head`, and either
`results` with `{test, red, class}` or `tests`/`head_failed` for excluded
head-fails), are in [`docs/yield/`](yield/). To recompute the table above and
the totals:

    python3 docs/yield/recompute.py

The script reads every `docs/yield/yield-*.json`, skips entries with
`green_on_head: false` as not measured, counts each `(repo, pr)` once across
files (so floci-ui #497 is one PR but all its test results count), prints the
per-repository table and the wave totals, and checks that every generated row
appears in this page. Adding the wave totals to the original twenty-one rows
(238 tests: 91 assertion, 35 runtime, 78 build, 9 unknown, 25 green) gives 211
pull requests across 38 repositories and 732 test files: 333 assertion, 111
runtime, 182 build, 28 unknown, 78 green; 153 of 211 PRs had at least one
assertion.

## What these rows do not say

- They do not say the patch is correct — only that the test distinguishes old
  from new.
- They do not say the test covers the finding; the gate checks that the test is
  red on the old code, not that it is about the issue.
- A `runtime` or `build` red is expected for a PR that adds a new API or a new
  module. The gate refuses those as proof; the row reports them rather than
  hiding them in the `assertion` count.
- Sample size and mix: the original twenty-one rows across five repositories
  are skewed to `steilerDev/cornerstone` (sixteen of the twenty-one: the
  fifteen-row batch plus the first row, #2398). The 2026-12 waves add 190
  unique valid PRs across 33 more repositories (494 changed test files, 9
  head-fail PRs excluded); those PRs were selected for active PR flow and their
  AI authorship was not verified. Combined, the page covers 211 PRs across 38
  repositories and 732 changed test files. This is a broader sample than the
  first twenty-one rows, but still not a representative survey.
- Across the original twenty-one rows, 238 changed test files were measured:
  213 failed on the old code and 25 passed on both sides. The gate accepts only
  `assertion`, so 91 files (38%) would be accepted as proof; 35 failed with
  `runtime`, 78 with `build`, and 9 were `unknown` (refused). Nineteen of the
  21 PRs had at least one `assertion`; every row's head was green.
- Across the 190 wave PRs, 494 test files were measured: 441 failed on the old
  code and 53 passed on both sides. 242 files (49%) would be accepted as proof;
  76 were `runtime`, 104 `build`, 19 `unknown`; 134 of the 190 PRs had at least
  one `assertion`, and 9 further PRs were excluded as head-fail (not measured).
- Across all 211 PRs in both samples, 732 test files were measured: 654 failed
  on the old code and 78 passed on both sides; 333 (45%) would be accepted as
  proof, 111 were `runtime`, 182 `build`, 28 `unknown`; 153 of the 211 PRs had
  at least one `assertion`.
- The cornerstone batch measured only client unit test files; server tests were
  not measured. Five PRs whose changed client tests were not green on head in
  this environment (#2347, #2361, #2362, #2369, #2375) and two PRs with more
  than 24 changed client test files (#2340, #2371) are reported above and not
  counted in the totals.
