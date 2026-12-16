# What the gate proves on other people's pull requests

The gate makes one small, testable claim: a patch is accepted only when the
test the patch adds **fails on the old code** and **passes on the patch**. This
page measures that claim on merged, AI-generated pull requests in public
repositories — pull requests this loop did not write.

The first row is one repository and one pull request, measured alone and
written to be reproducible rather than flattering. The next five rows are a
first batch from four more repositories, measured the same way on 2026-12-16.
The last fifteen rows are one batch from `steilerDev/cornerstone`, measured
with the harness in `agents-market/github-workflows`
(`scripts/loop-yield.py`). Twenty-one rows across five repositories is a sample,
not a verdict — and fifteen of them come from one repository, so the
per-repository share is not broad yet.

## Method

For one merged pull request:

1. **Which tests.** The unit test files the PR changed (`*.test.ts`,
   `*.test.tsx`, `*.test.mjs`); end-to-end and database-service integration
   tests are excluded, because they need a running application or service and
   are not what the gate runs.
2. **Head.** The PR head, all changed tests at once. This must be green;
   otherwise the environment is wrong and nothing below it means anything.
3. **Old.** The same tests, with every non-test file reverted to the PR's base
   commit — the gate's own `revert()` rule. The first six rows ran the changed
   test files one at a time. The cornerstone batch ran all changed test files
   in one Jest invocation per tree: Jest isolates test suites, so a failed
   import in one suite does not hide another suite's assertion, and `--json`
   reports each suite's own status and message. Re-running #2398 with the
   harness gave the same seventeen classes as the one-at-a-time result.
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
   disposable clones.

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

## What these rows do not say

- They do not say the patch is correct — only that the test distinguishes old
  from new.
- They do not say the test covers the finding; the gate checks that the test is
  red on the old code, not that it is about the issue.
- A `runtime` or `build` red is expected for a PR that adds a new API or a new
  module. The gate refuses those as proof; the row reports them rather than
  hiding them in the `assertion` count.
- Sample size and mix: twenty-one PRs across five repositories, but fifteen of
  them are from `steilerDev/cornerstone` (the first row, #2398, is one more
  measurement from that repository). The number that matters is the share over
  many repositories; the next batch should come from other repositories.
- Across all twenty-one rows, 238 changed test files were measured: 213 failed
  on the old code and 25 passed on both sides. The gate accepts only
  `assertion`, so 91 files (38%) would be accepted as proof; 35 failed with
  `runtime`, 78 with `build`, and 9 were `unknown` (refused). Nineteen of the
  21 PRs had at least one `assertion`; every row's head was green.
- The cornerstone batch measured only client unit test files; server tests were
  not measured. Five PRs whose changed client tests were not green on head in
  this environment (#2347, #2361, #2362, #2369, #2375) and two PRs with more
  than 24 changed client test files (#2340, #2371) are reported above and not
  counted in the totals.
