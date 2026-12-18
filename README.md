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

Measurements on other people's merged pull requests → [`docs/yield.md`](docs/yield.md).

## One command

The review needs no GitHub, no secret and no workflow. In a checkout of yours,
with an OpenCode, Claude Code or Codex CLI already configured:

```bash
# one command: no key, no account, only the agent CLI already on your machine
curl -fsSL https://raw.githubusercontent.com/agents-market/loop/main/review/pipeline.yaml \
  -o /tmp/lazy-review.yaml && \
npx -y @agentsmarket/cli@0.36.0 pipeline call lazy-review --local --human \
  --file /tmp/lazy-review.yaml \
  --inputs '{"scope": "HEAD ."}'
```

No marketplace identity is needed: the spec is the copy in `review/pipeline.yaml`
and the run uses whatever agent CLI is already signed in on the machine.
`"adapter": "auto"` picks the first installed one (OpenCode, Claude Code or
Codex); name one explicitly with `"adapter": "opencode@1.1.0"` if you have
several.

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
| `lazy-init` | reads the repository with your own agent, asks 0–8 questions the code cannot answer, writes `loop.yaml` with a rationale per value | your machine; optional |

`lazy-review-daily.yml` runs the review and files one issue per finding;
`ai-issue-fix.yml` runs the fix for one issue, and the test gate decides
whether a pull request may exist.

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

Before step 3, ask the repository what its gate is:

```bash
curl -fsSL https://raw.githubusercontent.com/agents-market/loop/main/scripts/loop-doctor.py \
  | python3 - --repo . --run
```

`loop-doctor.py` reads the manifests, lockfiles, CI workflows and test files,
prints the `tests:` block it would write — Node, package manager, setup, test
command and the test glob that matches the files — and with `--run` executes
the setup and the command on HEAD. It names the usual monorepo reasons a red
run proves nothing: a missing workspace build or bundle, a native optional
binding, a Node or `packageManager` mismatch, co-located tests outside the
default glob. It writes nothing. [`docs/recipes.md`](docs/recipes.md) has the
recipes.

No local CLI, no identity, no snapshot: the runner installs the CLI and the
pipelines itself. The review is scheduled at 03:17 UTC from then on, and each
issue it files dispatches its own fix, because a run started by `GITHUB_TOKEN`
does not start another workflow. If the repository already has CI that should
run on the draft branch, set the `LAZY_FIX_CI_WORKFLOW` repository variable to
its workflow file (e.g. `ci.yml`); the publish job dispatches it by name.

**A subscription or an API key.** The workflows run on a runner, so they need an
API key: a subscription is licensed to the vendor's own agent, not to a runner.
If you have a subscription instead, the local command above is the path — it
runs inside the agent CLI on your machine, under your own plan, and no key
leaves it.

**Providers.** MiniMax, OpenRouter and OpenCode Go, and every half can run on
one key. The fix half takes `LAZY_FIX_PROVIDER=opencode` — the Go gateway,
`OPENCODE_API_KEY`, a model the plan serves (`minimax-m3`,
`deepseek-v4.1-flash`). The patch's own review is its own call and takes
`LAZY_FIX_REVIEW_PROVIDER=opencode` with `LAZY_FIX_REVIEW_MODEL`; the nightly
review runs the agent CLI and takes `LAZY_REVIEW_MODEL` in the form
`<provider>/<model>`, with `opencode-go` (not `opencode` — the CLI reserves
that name for its sign-in) reaching the same Go key. One OpenRouter key also
covers both halves; a Go plan is the cheapest on an open-weight model.

Without the template, the two workflows are two files in this repository:
[`.github/workflows/lazy-review-daily.yml`](.github/workflows/lazy-review-daily.yml)
and [`ai-issue-fix.yml`](.github/workflows/ai-issue-fix.yml).

Both pin the gate script by commit (`LOOP_GATE_REF`): a run executes the logic
the template was synced to, not whatever `latest` points at that day. One line
moves the pin — it fetches the current updater, resolves the source repository's
smoke-tested `latest` tag, and writes both workflows:

```bash
curl -fsSL https://raw.githubusercontent.com/agents-market/loop/main/scripts/sync-workflows.sh | bash
```

`bash -s -- --check` prints what a newer source changes and exits `1` while the
copy differs; `--dry-run` prints the same and exits `0`.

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
| `propose` | the policy marked this path as one where a human decides: the model writes the proposal — the problem, at least two options, the cost, the risk, the acceptance criteria and what would prove it wrong — and the loop files it as an issue | you, on the proposal |
| `patch` | a draft pull request whose new test is red before the fix, green after | the workflow |
| `manual` | a draft and nothing more: even `auto_merge: true` leaves this path a draft | the `paths:` rule that named it |
| `merge` | `autonomy: merge` marks it ready and enables auto-merge — only if the repository allows it | branch protection |
| `canary` | merge-class like `merge` on a path the policy calls low-risk, plus an automatic revert when a production signal fires | the monitor and the revert workflow |
| `release` | a separate workflow; the loop never tags or publishes | you |

`patch` is the default. Nothing merges unless you ask for `merge` and the
repository allows auto-merge.

## The policy is a file

`.agentsmarket/loop.yaml` — the gate, the ceiling, the conventions. It lives in
the repository, so a fork carries it and CI is not decided by a settings page
nobody can diff.

```yaml
version: 2
autonomy: patch
paths:
  - when: 'docs/**|*.md'      # shell globs, `|`-separated; `*` crosses directories
    autonomy: merge
  - when: '**/payments*'
    autonomy: manual          # a draft only, whatever else asks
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

Every key above is optional except `tests.command`, and a value in the file wins
over a repository variable of the same name. `paths:` needs `version: 2`: rules
are read top to bottom and the last match wins, and a path no rule matches
inherits `autonomy:`. `manual` is a floor — it outranks the global `merge`, the
`LAZY_FIX_AUTO_MERGE` variable and an `auto_merge: true` dispatch, and so is
`propose`: a path under it never merges. `canary` is merge-class like `merge`
on an explicitly low-risk path, plus an automatic revert when a production
signal fires; it is refused under `.git/`, `.github/` and `.agentsmarket/`, and
it needs the separate revert caller described in the policy doc before it can
do what it says. Do not enable it before ten patches on that path were read by
a human and its revert fired once on purpose. Schema and precedence:
[`docs/loop-policy.md`](https://github.com/agents-market/github-workflows/blob/main/docs/loop-policy.md).

## What it will not do

- **Merge without being asked.** `autonomy: patch` is the default; `merge`
  needs the repository to allow auto-merge, and branch protection still decides.
  A path under a `manual` rule stays a draft even when a dispatch sends
  `auto_merge: true`.
- **Open a pull request for a path the policy marked as decided by a human.**
  Under `propose` the model writes the proposal and the loop files it as an
  issue — the problem, at least two options, the cost, the risk, the
  acceptance criteria and what would prove it wrong — and opens no pull
  request. A human approves it; only then can a patch rung run.
- **Let `canary` override a floor or run without a revert caller.** `manual` and
  `propose` stay floors under `canary`, it is refused under `.git/`, `.github/`
  and `.agentsmarket/`, and the template ships the review and fix workflows
  only — the signal-driven revert caller is separate and described in the policy
  doc.
- **Push to a branch you own.** The branch is `agentsmarket/fix-<finding>`.
- **Open a PR when its own review fails to run, or finds what the policy
  blocks.** A crashed review is no review. The review's findings are written to
  the issue; by default they are advisory, and they veto the patch when
  `review.block_on` in `.agentsmarket/loop.yaml` names a severity. The **test
  gate** is still what proves it.
- **Fix a finding with no test**, unless `tests.require_test: false`.
- **Know why the test passes.** If the new test is green on the old code too, it
  is refused: `the test passes on the old code too — it guards nothing`.
- **Work anywhere but GitHub**, or on a stack other than Node/pnpm without
  editing the setup steps.
- **Run on any provider.** Three are wired: MiniMax (the review, proven end to
  end), OpenCode Go (the review, the fix and the proposal, proven end to end),
  and OpenRouter (wired, model resolution tested, no full run yet).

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
  repository the loop had never seen, created to test the install path:
  findings from two nightly reviews, draft pull requests, none merged.
  The first review attempt failed on the provider; the second filed four real
  findings, and the fixes came back with tests. The latest draft came from the
  one-key run: the fix, the gate and the review of the diff all on OpenCode Go.

On 10.12 the nightly review itself ran on `opencode-go/deepseek-v4.1-flash`: it
filed a real finding and closed three stale ones. The fix then refused to patch
a path the policy marks `propose` — it filed a proposal with four options, the
cost, the risk, the acceptance criteria and what would kill it, and opened no
pull request. That is the rung working, not a failure.

On 14.12 the canary rung fired end to end on `loop-smoke`: a `canary` path
auto-merged a tested patch (#63), a synthetic production signal dispatched
`loop-canary-signal`, and the revert workflow merged the revert pull request
(#65). The signal came from a test dispatch, not a live monitor, so `canary`
still waits for ten human-read patches and a real production signal before it
is trusted on a real path.

Of the failures along the way, almost all were the plumbing, not the model. The
plumbing is what got fixed. The next 3 repositories are the experiment.

MIT.
