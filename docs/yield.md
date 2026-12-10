# What the gate proves on other people's pull requests

The gate makes one small, testable claim: a patch is accepted only when the
test the patch adds **fails on the old code** and **passes on the patch**. This
page measures that claim on merged, AI-generated pull requests in public
repositories — pull requests this loop did not write.

The first row is one repository and one pull request. It is a measurement of
the method as much as of the PR, and it is written to be reproducible rather
than flattering.

## Method

For one merged pull request:

1. **Which tests.** The unit test files the PR changed (`*.test.ts`,
   `*.test.tsx`); end-to-end tests are excluded, because they need a running
   application and are not what the gate runs.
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
   throwaway container. Nothing is written to the measured repository.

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

## What these rows do not say

- They do not say the patch is correct — only that the test distinguishes old
  from new.
- They do not say the test covers the finding; the gate checks that the test is
  red on the old code, not that it is about the issue.
- A `runtime` or `build` red is expected for a PR that adds a new API or a new
  module. The gate refuses those as proof; the row reports them rather than
  hiding them in the `assertion` count.
- Sample size: one PR is one row. The number that matters is the share over
  many repositories, and that number needs twenty rows before it is worth a
  sentence.
