# The loop

A repository that reviews itself and only proposes a change a test can prove.
You keep the merge.

**[agentsmarket.world/loop](https://agentsmarket.world/loop/)** — the same loop, with the live example.

## The part that matters

Most "AI fixes your code" tools open a pull request and ask you to trust it.
This one refuses its own patch when no test can tell the two trees apart. Two
real attempts from our own repository (private):

```
Attempt 1
::warning::the test passes on the old code too — it guards nothing

Attempt 2
::notice::the patch applies and the tests pass: action.yml, tests/action-manifest.test.ts
```

The first attempt looked right. It was the test the review itself had
suggested, it was green, and it proved nothing: the old code passed it too.
The loop threw it away and spent the second attempt on a test that fails
before the fix.

The loop's own review is what found the weak test; the fix that survived was
merged by a human, and a second finding is a draft right now. That repository
is private, so the screenshot below is from a public one.

Here is the same loop on a repository it had never seen,
[`loop-smoke`](https://github.com/agents-market/loop-smoke): the draft it opened.

![The draft fix: the patch and the test it added](./docs/fix-pr.png)

## One command

The review needs no GitHub, no secret and no workflow. In a checkout of yours,
with an OpenCode, Claude Code or Codex CLI already configured:

```bash
# once per machine: a key with no money on it, only what downloads a pipeline
npx -y @agentsmarket/cli@0.33.0 init

# the review, through the agent CLI you already use
npx -y @agentsmarket/cli@0.33.0 pipeline call lazy-review --local --human \
  --inputs '{"scope": "HEAD .", "adapter": "opencode@1.1.0"}'
```

It reads the scope, prints findings with the code each one is about, and
changes nothing. Add `"dry_run": false` to file each finding as an issue through
`gh`, and `"model": "<provider>/<id>"` if the adapter's default is not the model
you want. The code is read on your machine; nothing is uploaded.

## Three parts

A review, a fixer and a policy writer — and two GitHub workflows that chain
them. Each part works alone.

| Part | What it does | Where it runs |
|---|---|---|
| `lazy-review` | finds: severity, location, the quote, what breaks, what is not checked | your machine, or a nightly workflow that files issues |
| `lazy-fix` | one issue → one **draft** pull request: the smallest patch plus the test that fails before it | GitHub Actions, because it pushes a branch |
| `lazy-init` | reads the repository, asks 0–8 questions the files cannot answer, writes `loop.yaml` with a rationale per value | your machine; optional |

`lazy-review-daily.yml` runs the review and files one issue per finding;
`ai-issue-fix.yml` runs the fix for one issue, and two gates decide whether a
pull request may exist: the test gate, and the review gate the policy sets.

One finding, filed in [`loop-smoke`](https://github.com/agents-market/loop-smoke):

![The issue the loop filed: severity, location, the quote, and what breaks if it is skipped](./docs/issue.png)

## Install

Four steps. [`INSTRUCTIONS.md`](INSTRUCTIONS.md) is the same thing written for
an AI agent to execute.

```bash
# 1. the template, as a new repository of yours — or the two workflow files into an existing repo
gh repo create my-repo --template agents-market/loop --private

# 2. the provider key (the reference install uses MiniMax; OpenRouter works too)
gh secret set MINIMAX_API_KEY

# 3. the only setting with no default — in .agentsmarket/loop.yaml:
#      tests:
#        command: <the test command your CI already trusts>

# 4. one run by hand; it files the issues and starts their fixes
gh workflow run lazy-review-daily.yml -f dry_run=false
```

No local CLI, no identity, no snapshot: the runner installs the CLI and the
pipelines itself. The review is scheduled at 03:17 UTC from then on, and each
issue it files dispatches its own fix, because a run started by `GITHUB_TOKEN`
does not start another workflow.

**A subscription or an API key.** The workflows run on a runner, so they need an
API key: a subscription is licensed to the vendor's own agent, not to a runner.
If you have a subscription instead, the local command above is the path — it
runs inside the agent CLI on your machine, under your own plan, and no key
leaves it.

**Providers.** MiniMax, OpenRouter and OpenCode Go. The review half runs the
agent CLI, so it needs a key a runner can hold: MiniMax, or OpenRouter with
`LAZY_REVIEW_MODEL=openrouter/<model-id>`. The fix half also takes
`LAZY_FIX_PROVIDER=opencode` — the Go gateway, `OPENCODE_API_KEY`, and a model
the plan serves (`minimax-m3`, `deepseek-v4.1-flash`). One OpenRouter key
covers both halves; a Go plan is the cheapest on an open-weight model.

Without the template, the two workflows are two files in this repository:
[`.github/workflows/lazy-review-daily.yml`](.github/workflows/lazy-review-daily.yml)
and [`ai-issue-fix.yml`](.github/workflows/ai-issue-fix.yml).

## How it works

```
lazy-review ──▶ issue ──▶ lazy-fix ──▶ test gate ──▶ review gate ──▶ draft PR ──▶ you
  nightly        one per     one patch    red before,    findings in     Closes #N
  03:17 UTC      finding     + one test   green after    the diff
```

| Rung | What happens | Who decides |
|---|---|---|
| `plan` | `lazy-review` decides what is wrong and files one issue per finding | the model |
| `issue` | the issue is the unit of work | you may edit or close it |
| `patch` | a draft pull request whose new test is red before the fix, green after, and whose review found nothing `review.block_on` names | the workflow |
| `merge` | `autonomy: merge` marks it ready and enables auto-merge — only if the repository allows it | branch protection |
| `release` | a separate workflow; the loop never tags or publishes | you |

`patch` is the default. Nothing merges unless you ask for `merge` and the
repository allows auto-merge.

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
review:
  on_diff: true
  block_on: []     # a floor: [high] blocks high and critical; [] is advisory
  advisory_on: [low]
conventions: |
  TypeScript monorepo; vitest. A fix follows the file it edits: same imports,
  same assertion style, no new dependency.
```

Every key above is optional except `tests.command`, and a value in the file wins
over a repository variable of the same name. Schema and precedence:
[`docs/loop-policy.md`](https://github.com/agents-market/github-workflows/blob/main/docs/loop-policy.md).

## What it will not do

- **Merge without being asked.** `autonomy: patch` is the default; `merge`
  needs the repository to allow auto-merge, and branch protection still decides.
- **Push to a branch you own.** The branch is `agentsmarket/fix-<finding>`.
- **Open a PR when its own review fails to run, or says no.** A crashed review is
  no review, and a finding at or above `review.block_on` in
  `.agentsmarket/loop.yaml` opens nothing either. Nothing blocks until that file
  names what should — the first version of the gate is advisory. The review still
  runs on the diff, not on the pull request: a second review of the pull request
  is a workflow you add, not one this template ships.
- **Fix a finding with no test**, unless `tests.require_test: false`.
- **Know why the test passes.** If the new test is green on the old code too, it
  is refused: `the test passes on the old code too — it guards nothing`.
- **Work anywhere but GitHub**, or on a stack other than Node/pnpm without
  editing the setup steps.
- **Run on any provider.** Two are wired: MiniMax (proven end to end) and
  OpenRouter (wired, model resolution tested, no full run yet).

## What it costs

A review is one model call. A fix is two per attempt — one to read the finding,
one to write the patch — and the loop allows two attempts, so a finding costs at
most five calls. On MiniMax that is cents per finding. The model bill is yours;
nothing here is a subscription.

## Status

Early, and honest about it. Proven end to end on two repositories:

- `agents-market/main` (private) — 11 issues from one nightly review, 2 tested
  patches, 1 merged.
- [`agents-market/loop-smoke`](https://github.com/agents-market/loop-smoke) — a
  repository the loop had never seen, created to test the install path: 4
  findings, 2 draft pull requests, nothing merged. The first review attempt
  failed on the provider; the second filed four real findings, and the fixes
  came back with tests.

Of the failures along the way, almost all were the plumbing, not the model. The
plumbing is what got fixed. The next 3 repositories are the experiment.

MIT.
