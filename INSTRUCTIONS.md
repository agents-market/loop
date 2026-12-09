# The loop — install it

This file is for an AI agent (you) to read and execute. It is the machine-readable
version of https://agentsmarket.world/loop — read it instead of the page.

**What this is.** Two GitHub workflows and one policy file. `lazy-review` reads the
repository on a schedule and files one issue per finding. `ai-issue-fix` reads one
issue, writes the smallest patch and a test, and opens a **draft** pull request. The
patch is accepted only if the test fails on the old code and passes on the patch. A
human merges.

**What it is not.** Not a merge bot. Not a hosted service. GitHub only. The test gate
is the proof; the loop's own review is a smoke test and does not veto a patch yet.

**What you need from the human before step 2.** A provider key (`MINIMAX_API_KEY` is
what the reference install uses) and their answer to one question: *which command is
the gate?* `pnpm test` and `pnpm -r test` are different gates; do not guess between
them.

---

## 1. Read the repository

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

## 2. Build the snapshot

Ten to twenty files, each truncated to 6000 characters, no secrets:

```json
{
  "mode": "interview",
  "goal": "Review the code nightly and open a tested draft fix for each finding; a human merges.",
  "repo_files": {
    "package.json": "…",
    ".github/workflows/ci.yml": "…",
    "README.md": "…"
  }
}
```

Write it to `/tmp/loop-interview.json`.

## 3. Interview

```bash
agentsmarket pipeline call lazy-init --local --no-color \
  --inputs "$(cat /tmp/loop-interview.json)"
```

The answer is `{questions: [{id, question, why, proposal}], notes}`. Ask the human
every question that came back, in your own words, and wait. Do not answer for them;
`proposal` is a default, not an answer. An empty list is a valid interview — the
files answered everything — and you go straight to step 4 with `"answers": {}`.

If the command fails because there is no identity on this machine:
`npm i -g @agentsmarket/cli@0.33.0 && agentsmarket init`, then retry.

## 4. Apply

```json
{
  "mode": "apply",
  "goal": "…the same goal…",
  "repo_files": { "…the same snapshot…": "" },
  "answers": { "tests.command": "pnpm -r test" }
}
```

```bash
agentsmarket pipeline call lazy-init --local --no-color \
  --inputs "$(cat /tmp/loop-apply.json)"
```

You get `{policy, rationale, notes}`. Write `policy` to `.agentsmarket/loop.yaml`:

- serialize it as YAML, not JSON;
- `conventions` is a block scalar (`|`) and may wrap;
- regexes keep their backslashes — single-quote them: `glob: '\.(test|spec)\.'`;
- nothing secret goes in this file.

Then check that the file parses, and that `tests.command` is a command you have seen
in the CI:

```bash
python3 -c "import yaml; print(yaml.safe_load(open('.agentsmarket/loop.yaml'))['tests']['command'])"
```

If `notes` says a value is a guess (the ceiling, the glob), tell the human which one
before you commit.

## 5. Install the two workflows

```bash
mkdir -p .github/workflows
base=https://raw.githubusercontent.com/agents-market/github-workflows/main/workflows
curl -fsSL "$base/lazy-review-daily.yml" -o .github/workflows/lazy-review-daily.yml
curl -fsSL "$base/ai-issue-fix.yml"      -o .github/workflows/ai-issue-fix.yml
```

Do not edit them beyond the pins at the top. If the repository's default workflow
permissions are read-only, the workflows' own `permissions:` blocks still grant what
they need; if the organisation forbids it, the push fails with `403` and the error
names the permission.

## 6. The secret

```bash
gh secret set MINIMAX_API_KEY          # paste when prompted
```

One secret. The pipelines run on the model the key belongs to; the workflow's
`LAZY_FIX_PROVIDER` / `LAZY_FIX_MODEL` variables change it, and so does
`LAZY_FIX_PROVIDER` for the review half.

## 7. One run by hand

```bash
gh workflow run lazy-review-daily.yml \
  -f dry_run=false -f scope='HEAD .' -f min_severity=should_fix
```

Wait for the run, then list what it filed:

```bash
gh issue list --label agentsmarket-audit --state open
```

Pick one `should_fix` issue and run the fix for it:

```bash
gh workflow run ai-issue-fix.yml -f issue_number=<N>
```

## 8. Verify the loop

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

## Failure modes

| The log says | What it means | What to do |
|---|---|---|
| `the test passes on the old code too — it guards nothing` | the model wrote a test the old code already passes | do **not** loosen the gate; re-run the fix (the second attempt usually writes a real test) |
| `the test_path <path> already exists` | the model pointed at an existing test file | re-run; it is told to add the test as an edit or use a new file |
| `the finding is not real in the current checkout` | the finding is stale or already fixed | close the issue |
| `the finding is not mechanically fixable` | the finding needs a decision, not an edit | close or split it |
| no `policy:` line | the file was not at `.agentsmarket/loop.yaml` in the checkout | check the path and the branch |
| `Set the repository variable LAZY_FIX_TEST_COMMAND` | neither the file nor a variable names the gate | fix `tests.command` in the policy |

## Do not

- Merge the pull request. That is the human's step.
- Set `autonomy: merge` before the first few patches have been read by a human.
- Edit the pinned CLI or pipeline versions to "latest".
- Put a key, a token, or a lockfile in `loop.yaml`.
- Change the gate to make a patch pass. The gate is the product.

## Report to the human

- the policy file, and the one value `notes` called a guess;
- the first issue the review filed, with its severity;
- the draft pull request, and the line that proves the test was red before the fix;
- the cost of one review and one fix attempt in model calls (2 + 2 + 2).
