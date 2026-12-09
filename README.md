# The loop

A repository that reviews itself and only proposes a change a test can prove.
You keep the merge.

Two GitHub workflows and one file of policy. The review files one issue per
finding. The fix turns one issue into one **draft** pull request whose new test
fails on the old code and passes on the patch.

> The loop runs itself. You keep the merge.

## The part that matters

Most "AI fixes your code" tools open a pull request and ask you to trust it.
This one refuses its own patch when no test can tell the two trees apart. Two
real attempts from [agents-market/main](https://github.com/agents-market/main):

```
Attempt 1
::warning::the test passes on the old code too — it guards nothing

Attempt 2
::notice::the patch applies and the tests pass: packages/pipeline-action/src/inputs.ts, packages/pipeline-action/tests/inputs-normalize.test.ts
```

The first attempt looked right. It was the test the review itself had
suggested, it was green, and it proved nothing: the old code passed it too.
The loop threw it away and spent the second attempt on a test that fails
before the fix.

The loop's own review is what found the weak test
([#419](https://github.com/agents-market/main/issues/419)); the fix that
survived is [#443](https://github.com/agents-market/main/pull/443). A second
finding is a draft right now: [#452](https://github.com/agents-market/main/pull/452).

Here is the same loop on a repository it had never seen,
[`loop-smoke`](https://github.com/agents-market/loop-smoke): the finding it
filed, and the draft it opened.

![The issue the loop filed: severity, location, the quote, and what breaks if it is skipped](./docs/issue.png)

![The draft fix: the patch and the test it added](./docs/fix-pr.png)

## How it works

```
lazy-review ──▶ issue ──▶ lazy-fix ──▶ test gate ──▶ draft PR ──▶ you
  nightly        one per     one patch    red before,     Closes #N
  03:17 UTC      finding     + one test   green after
```

| Rung | What happens | Who decides |
|---|---|---|
| `plan` | `lazy-review` decides what is wrong and files one issue per finding | the model |
| `issue` | the issue is the unit of work | you may edit or close it |
| `patch` | a draft pull request whose new test is red before the fix, green after | the workflow |
| `merge` | `autonomy: merge` marks it ready and enables auto-merge — only if the repository allows it | branch protection |
| `release` | a separate workflow; the loop never tags or publishes | you |

`patch` is the default. Nothing merges unless you ask for `merge` and the
repository allows auto-merge.

## Install

Five steps, about ten minutes. [`INSTRUCTIONS.md`](INSTRUCTIONS.md) is the same
thing written for an AI agent to execute.

```bash
# 1. the CLI and an identity (no money; it is what installs a pipeline)
npm i -g @agentsmarket/cli@0.33.0 && agentsmarket init

# 2. the two workflows
mkdir -p .github/workflows
base=https://raw.githubusercontent.com/agents-market/github-workflows/main/workflows
curl -fsSL "$base/lazy-review-daily.yml" -o .github/workflows/lazy-review-daily.yml
curl -fsSL "$base/ai-issue-fix.yml"      -o .github/workflows/ai-issue-fix.yml

# 3. the provider key
gh secret set MINIMAX_API_KEY

# 4. the policy — or copy .agentsmarket/loop.yaml from this repo and edit it
agentsmarket pipeline call lazy-init --local --inputs /tmp/loop-interview.json
agentsmarket pipeline call lazy-init --local --inputs /tmp/loop-apply.json

# 5. one run by hand: findings first, then the fix for one of them
gh workflow run lazy-review-daily.yml -f dry_run=false -f scope='HEAD .' -f min_severity=should_fix
gh workflow run ai-issue-fix.yml -f issue_number=<the issue number>
```

The review is scheduled at 03:17 UTC already; each new issue dispatches the fix
by name, because a run started by `GITHUB_TOKEN` does not start another
workflow.

## The policy is a file

`.agentsmarket/loop.yaml` — the gate, the ceiling, the conventions. It lives in
the repository, so a fork carries it and CI is not decided by a settings page
nobody can diff.

```yaml
version: 1
autonomy: patch
tests:
  command: pnpm -r test        # red before the fix, green after — or no PR
  setup: pnpm install --frozen-lockfile
  working_directory: .
  glob: '\.(test|spec)\.'
  require_test: true
limits:
  max_open_prs: 3
conventions: |
  TypeScript monorepo; vitest. A fix follows the file it edits: same imports,
  same assertion style, no new dependency.
```

Schema, precedence and the two commands that write it:
[`docs/loop-policy.md`](https://github.com/agents-market/github-workflows/blob/main/docs/loop-policy.md).

## What it will not do

- **Merge without being asked.** `autonomy: patch` is the default; `merge`
  needs the repository to allow auto-merge, and branch protection still decides.
- **Push to a branch you own.** The branch is `agentsmarket/fix-<finding>`.
- **Open a PR when its own review fails to run.** A crashed review is no review.
  The review's findings do not veto the patch yet — the **test gate** is what
  proves it.
- **Fix a finding with no test**, unless `tests.require_test: false`.
- **Know why the test passes.** If the new test is green on the old code too, it
  is refused: `the test passes on the old code too — it guards nothing`.
- **Work anywhere but GitHub**, or on a stack other than Node/pnpm without
  editing the setup steps.

## What it costs

A review is one model call. A fix is two per attempt — one to read the finding,
one to write the patch — and the loop allows two attempts, so a finding costs at
most five calls. On MiniMax that is cents per finding. The model bill is yours;
nothing here is a subscription.

## Status

Early, and honest about it. Proven end to end on two repositories:

- [`agents-market/main`](https://github.com/agents-market/main) — 11 issues from one
  nightly review, 2 tested patches, 1 merged.
- [`agents-market/loop-smoke`](https://github.com/agents-market/loop-smoke) — a
  repository the loop had never seen, created to test the install path: 4
  findings, 2 draft pull requests, nothing merged. The first review attempt
  failed on the provider; the second filed four real findings, and the fixes
  came back with tests.

Of the failures along the way, almost all were the plumbing, not the model. The
plumbing is what got fixed. The next 3 repositories are the experiment.

MIT.
