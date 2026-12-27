# The loop — install it

This file is for an AI agent (you) to read and execute. It is the machine-readable
version of https://agentsmarket.world/loop — read it instead of the page.

**What this is.** Three parts: `lazy-review` finds, `lazy-fix` turns one issue into
one **draft** pull request with a test, `lazy-init` writes the policy. Two GitHub
workflows chain them. The patch is accepted only if its new test fails on the old
code and passes on the patch. A human merges.

**What it is not.** Not a merge bot. Not a hosted service. GitHub only, and the
reference setup is Node. The test gate is the proof; the loop's own review is
advisory by default and vetoes a patch when `review.block_on` in
`.agentsmarket/loop.yaml` names a severity.

**Try the review without installing anything.** The review alone runs on a
checkout of yours through the agent CLI already configured on the machine
(OpenCode, Claude Code or Codex); no marketplace key or account is involved,
and nothing is uploaded:

```bash
curl -fsSL https://raw.githubusercontent.com/agents-market/loop/main/review/pipeline.yaml \
  -o /tmp/lazy-review.yaml && \
npx -y @agentsmarket/cli@0.37.0 pipeline call lazy-review --local --human \
  --file /tmp/lazy-review.yaml \
  --inputs '{"scope": "HEAD ."}'
```

Set `"adapter": "opencode@1.1.0"` (or another installed CLI) if more than one
is installed; add `"dry_run": false` to file findings as issues through `gh`.
The GitHub install below adds the scheduled review and the tested fixes.

**What you need from the human.** An API key — a runner cannot use their
subscription, because a subscription is licensed to the vendor's own agent
(`MINIMAX_API_KEY` is the reference; `OPENROUTER_API_KEY` and `OPENCODE_API_KEY`
work too) — and their
answer to one question:
*which command is the gate?* `pnpm test` and `pnpm -r test` are different gates; do
not guess between them.

---

## 1. Create the repository from the template

```bash
gh repo create <owner>/<name> --template agents-market/loop --private
```

For an existing repository, one command installs the workflows (the review,
the fix, and the optional proof gate and canary revert):

```bash
curl -fsSL https://raw.githubusercontent.com/agents-market/loop/main/scripts/sync-workflows.sh | bash
```

It downloads them at the source's smoke-tested `latest` and pins the gate to
that commit. The same command updates them (section 6); nothing is left in the
repository to refresh.

Do not edit the workflows beyond the pins at the top. If the organisation forbids
the permissions they ask for, the push fails with `403` and the error names the
permission.

## 2. The secret

```bash
gh secret set MINIMAX_API_KEY          # paste when prompted
```

One secret. The reference install runs MiniMax end to end. For OpenRouter:

```bash
gh secret set OPENROUTER_API_KEY
gh variable set LAZY_REVIEW_MODEL --body "openrouter/anthropic/claude-3.5-sonnet"
gh variable set LAZY_FIX_PROVIDER --body openrouter
gh variable set LAZY_FIX_MODEL    --body "anthropic/claude-3.5-sonnet"
```

For OpenCode Go, both halves, on one key:

```bash
gh secret set OPENCODE_API_KEY
# the fix
gh variable set LAZY_FIX_PROVIDER --body opencode
gh variable set LAZY_FIX_MODEL    --body deepseek-v4.1-flash
# the patch's own review (the runtime constructs the provider)
gh variable set LAZY_FIX_REVIEW_PROVIDER --body opencode
gh variable set LAZY_FIX_REVIEW_MODEL    --body deepseek-v4.1-flash
# the nightly review runs the agent CLI, whose config entry is opencode-go
gh variable set LAZY_REVIEW_MODEL --body opencode-go/deepseek-v4.1-flash
```

The fix's own review is a separate call: `LAZY_FIX_REVIEW_PROVIDER` names its
provider and key (`minimax` by default; `openrouter`; `opencode`). The daily
review reaches the same Go key through the agent CLI's config, where the entry
is `opencode-go` — the CLI reserves its own `opencode` name for a sign-in.

If the repository already has CI that should run on the draft branch (a pull
request opened by `GITHUB_TOKEN` does not trigger `pull_request`), set the
repository variable `LAZY_FIX_CI_WORKFLOW` to that workflow file, e.g.:

```bash
gh variable set LAZY_FIX_CI_WORKFLOW --body ci.yml
```

## 3. Read the repository and write the policy

You write `.agentsmarket/loop.yaml`; the template ships an example to edit.
Ask the repository first — it writes nothing:

```bash
curl -fsSL https://raw.githubusercontent.com/agents-market/loop/main/scripts/loop-doctor.py \
  | python3 - --repo . --json
```

It reads the manifests, lockfiles, CI `run:` lines, test files and any existing
policy, and prints a proposed `tests:` block plus the reasons a red run would
not prove the fix: Node or package-manager pins, a missing workspace build or
bundle, a co-located test glob the default misses. With `--run` it executes
the proposed setup and command on HEAD; a red HEAD refuses every patch, so
that baseline has to be green before the loop can do anything. The recipes it
reads are in [`docs/recipes.md`](docs/recipes.md).

Read these, and only these:

- `package.json` (root), and any workspace file (`pnpm-workspace.yaml`, `lerna.json`)
- the CI workflows: `.github/workflows/*.yml` — the `run:` lines are the truth about
  the gate, more than the manifest scripts
- test config (`vitest.config.*`, `jest.config.*`, `pytest.ini`, `Makefile`)
- `README.md` (the first 4000 characters)
- two or three test files, one of them a test for the code the review is likely to
  touch

Never read `.env`, key files, `secrets/`, or anything the human did not point at.
Never send a lockfile's contents: the manifest says `pnpm` or `npm`, which is all the
policy needs.

Write the file:

```yaml
version: 1
autonomy: patch
tests:
  command: pnpm -r test        # the gate; ask the human, do not guess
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
  Concrete rules a fix must follow: the package manager, where tests live, how a
  fix should look. Not adjectives.
```

Then check that it parses, and that `tests.command` is a command you have seen in the
CI:

```bash
python3 -c "import yaml; print(yaml.safe_load(open('.agentsmarket/loop.yaml'))['tests']['command'])"
```

Nothing secret goes in this file.

## 4. One run by hand

```bash
gh workflow run lazy-review-daily.yml \
  -f dry_run=false -f scope='HEAD .' -f min_severity=should_fix
```

Wait for the run, then list what it filed:

```bash
gh issue list --label agentsmarket-audit --state open
```

The review dispatches the fix for each issue it files. A second fix for one issue
can be started by number:

```bash
gh workflow run ai-issue-fix.yml -f issue_number=<N>
```

## 5. Verify the loop

Four things are true when it worked:

1. The fix job's log starts with the policy it obeyed:
   `policy: .agentsmarket/loop.yaml — autonomy patch; gate from loop.yaml`
2. The pull request is **draft**, body carries `Closes #<N>`, and it changes the
   source plus one test.
3. The new test fails on the old code — the log says
   `::notice::the patch applies and the tests pass: <files>` only after the red-on-old
   check passed.
4. Nothing merged.

If the run ends without a pull request, the issue has a comment with the reason. Read
it before changing anything.

## 6. Update

Updates are pulled, not pushed. The template is a one-shot copy — GitHub does not
keep it in sync — and nothing in the repository changes on its own. The gate
stays pinned to the commit you synced: a ref that moves under a run would make
"red before, green after" two different checks.

```bash
url=https://raw.githubusercontent.com/agents-market/loop/main/scripts/sync-workflows.sh

curl -fsSL "$url" | bash                  # install or update
curl -fsSL "$url" | bash -s -- --check    # what a newer source changes; exit 1 if this copy differs
curl -fsSL "$url" | bash -s -- --dry-run  # the same, exit 0
```

The line fetches the current updater each time, so there is no installed copy to
refresh. `--check` and `--dry-run` download the source's smoke-tested `latest`
into a temp directory and print a unified diff per changed file, so the moving
parts are lines you can read: `LOOP_GATE_REF`, `LAZY_FIX_VERSION`,
`LAZY_REVIEW_VERSION`, `AGENTSMARKET_CLI_VERSION`. Both write nothing;
`--check` exits `1` while the copy differs, which is what a reminder job needs.
Without a flag the same download replaces the two workflow files whole, or
creates them when the repository has none.

A template clone also has `scripts/sync-workflows.sh`; it is the same script and
does the same.

Your key, provider, model, test command and limits live in secrets, repository
variables and `.agentsmarket/loop.yaml`, so they survive an update. A hand edit
inside a workflow does not. The policy file is not touched at all: `lazy-init`
rewrites it, and only when you ask.

## 7. Optional: proof gate and canary

The sync also installs two workflows that need no secret.

`lazy-proof.yml` runs on every pull request: it takes the changed unit test
files, runs them on the pull request (must pass) and on the base tree with
only those test files restored from the pull request, and reports which tests
fail on the old code at an assertion. It posts one sticky comment and a step
summary. Verdicts: `proved`, `no-proof`, `no-tests`, `head-failed`, `error`.
Only `assertion` proves the change; `green-on-old`, `build`, `runtime` and
`unknown` do not. Blocking is off by default — set the repository variable
`LAZY_PROOF_BLOCK=true` to fail the check on `no-proof`. Jest and Vitest are
detected from `package.json`; for another runner set `LAZY_PROOF_TEST_COMMAND`
to a command template with `{tests}` and `{out}`.

`loop-canary-revert.yml` is the way back for `autonomy: canary`. A monitor
sends a `repository_dispatch` of type `loop-canary-signal`; a human can fire
`workflow_dispatch` with `pr`, `reason`, `source`, `signal_id` and optionally
`merged_sha`. It reverts only a merged loop pull request whose receipt says
`autonomy.rung == "canary"`, through a revert pull request with auto-merge
enabled. The repository must allow auto-merge. The payload contract is in
`docs/loop-policy.md` in
[`agents-market/github-workflows`](https://github.com/agents-market/github-workflows/blob/main/docs/loop-policy.md#canary-and-the-revert-path).

---

## Optional: let `lazy-init` write the policy

Use this when the repository is large or the human wants the policy justified. It
returns questions first, then the policy with a rationale per value.

`lazy-init` runs on the **human's own agent** — the one they already have and
already pay for — so the install costs their subscription, not a marketplace key.
The agent reads the repository itself: there is no snapshot to assemble.

```json
{
  "mode": "interview",
  "goal": "Review the code nightly and open a tested draft fix for each finding; a human merges."
}
```

Write it to `/tmp/loop-interview.json`, then:

```bash
npx -y @agentsmarket/cli@0.37.0 pipeline call lazy-init --local --no-color \
  --inputs "$(cat /tmp/loop-interview.json)"
```

The answer is `{questions: [{id, question, why, proposal}], notes}`. Ask the human
every question that came back, in your own words, and wait. Do not answer for them;
`proposal` is a default, not an answer. An empty list is a valid interview — the
repository answered everything — and you go straight to apply with `"answers": {}`.

```json
{
  "mode": "apply",
  "goal": "…the same goal…",
  "answers": { "tests.command": "pnpm -r test" }
}
```

Write `/tmp/loop-apply.json` and run the same command. You get
`{policy, rationale, notes}`. Write `policy` to `.agentsmarket/loop.yaml`:

- serialize it as YAML, not JSON;
- `conventions` is a block scalar (`|`) and may wrap;
- regexes keep their backslashes — single-quote them: `glob: '\.(test|spec)\.'`;
- nothing secret goes in this file.

If `notes` says a value is a guess (the ceiling, the glob), tell the human which one
before you commit.

If the agent CLI is not on the machine, the run fails with a sentence that says so
(`BINARY_MISSING`). Install the agent — `opencode`, Claude Code or Codex — and run
it again; the pipeline names the adapter it wants in `adapter`.

---

## Failure modes

| The log says | What it means | What to do |
|---|---|---|
| `the tests fail on the patch: <the names of the tests>` | the patch broke the suite — most often it changed a behaviour an existing test asserts and did not update that test | the loop asks for one more attempt, and that attempt is told the same; if it fails too, re-run the fix or update the test yourself — do **not** loosen the gate |
| `the test passes on the old code too — it guards nothing` | the model wrote a test the old code already passes | do **not** loosen the gate; this refusal is retryable, and the next attempt is told to write a test that fails before the fix |
| `the test_path <path> already exists` | the model pointed at an existing test file | re-run; it is told to add the test as an edit or use a new file |
| `the finding is not real in the current checkout` | the finding is stale or already fixed | close the issue |
| `the finding is not mechanically fixable` | the finding needs a decision, not an edit | close or split it |
| `the path is proposed, not patched` | the path is under `autonomy: propose`: the policy marked it as one where a human decides | read the proposal issue the loop filed — that is the work, and a human approves it |
| no `policy:` line | the file was not at `.agentsmarket/loop.yaml` in the checkout | check the path and the branch |
| `Set the repository variable LAZY_FIX_TEST_COMMAND` | neither the file nor a variable names the gate | fix `tests.command` in the policy |
| `LAZY_REVIEW_MODEL asks for openrouter; set the OPENROUTER_API_KEY secret` | the model names a provider whose key is missing | set the secret |
| `The provider's answer stopped in the middle of the JSON — a cut answer` | the review did not answer: the provider answered 200 and stopped, so there is no HTTP error to read — a plan's limit arrives like this, and so does an agent that read more than it could answer | give it less to read (`LAZY_REVIEW_SCOPE`) or ask another provider (`LAZY_REVIEW_MODEL`) |

## Do not

- Merge the pull request. That is the human's step.
- Set `autonomy: merge` before the first few patches have been read by a human.
- Answer a proposed finding with a patch. Under `autonomy: propose` the loop
  files the decision as an issue and opens no pull request; a human approves
  the proposal first, and only then may the path change to a patch rung.
- Edit the pinned CLI or pipeline versions to "latest".
- Put a key, a token, or a lockfile in `loop.yaml`.
- Change the gate to make a patch pass. The gate is the product.

## Report to the human

- the policy file, and the value you had to ask about;
- the first issue the review filed, with its severity;
- the draft pull request, and the line that proves the test was red before the fix;
- the cost of one cycle: one review call, up to four fix calls.
