#!/usr/bin/env bash
# The update path runs against a user's own copy, so it is tested against a
# fake source: no network, no GitHub. Red on the script that had no
# --check/--dry-run.
set -euo pipefail

script=$(cd "$(dirname "$0")" && pwd)/sync-workflows.sh
repo=$(cd "$(dirname "$0")/.." && pwd)
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
ref=1111111111111111111111111111111111111111

# The fake source, in the shape the script fetches:
# https://raw.githubusercontent.com/example/remote/<ref>/workflows/<file>
fixtures=$root/fixtures
mkdir -p "$fixtures/example/remote/$ref/workflows"
cat > "$fixtures/example/remote/$ref/workflows/ai-issue-fix.yml" <<'YAML'
env:
  AGENTSMARKET_CLI_VERSION: '0.35.0'
  LAZY_FIX_VERSION: '0.1.6'
  LOOP_GATE_REF: latest
YAML
cat > "$fixtures/example/remote/$ref/workflows/lazy-review-daily.yml" <<'YAML'
env:
  AGENTSMARKET_CLI_VERSION: '0.35.0'
  LAZY_REVIEW_VERSION: '1.6.0'
  LOOP_GATE_REF: latest
YAML
cat > "$fixtures/example/remote/$ref/workflows/lazy-proof.yml" <<'YAML'
env:
  LOOP_GATE_REF: latest
YAML
cat > "$fixtures/example/remote/$ref/workflows/deterministic-review.yml" <<'YAML'
env:
  LOOP_GATE_REF: latest
YAML
mkdir -p "$fixtures/example/remote/$ref/scripts"
printf 'print("revert")\n' > "$fixtures/example/remote/$ref/scripts/loop-revert.py"
cat > "$fixtures/example/remote/$ref/workflows/loop-canary-revert.yml" <<'YAML'
env:
  LOOP_GATE_REF: latest
  LOOP_REVERT_SHA256: latest
YAML
revert_sha=$( (sha256sum "$fixtures/example/remote/$ref/scripts/loop-revert.py" 2>/dev/null ||
  shasum -a 256 "$fixtures/example/remote/$ref/scripts/loop-revert.py") | awk '{print $1}')

bin=$root/bin
mkdir -p "$bin"
cat > "$bin/curl" <<'SH'
#!/usr/bin/env bash
while [ $# -gt 0 ]; do
  case $1 in
    -o) out=$2; shift 2 ;;
    -*) shift ;;
    *) url=$1; shift ;;
  esac
done
cp "$FIXTURES/${url#https://raw.githubusercontent.com/}" "$out"
SH
chmod +x "$bin/curl"
export PATH="$bin:$PATH" FIXTURES=$fixtures

checkout=$root/checkout
mkdir -p "$checkout/.github/workflows"
cat > "$checkout/.github/workflows/ai-issue-fix.yml" <<'YAML'
env:
  AGENTSMARKET_CLI_VERSION: '0.34.0'
  LAZY_FIX_VERSION: '0.1.5'
  LOOP_GATE_REF: e6679ee497d3c109673e166792a10d9649f1afaf
YAML
cat > "$checkout/.github/workflows/lazy-review-daily.yml" <<'YAML'
env:
  AGENTSMARKET_CLI_VERSION: '0.34.0'
  LAZY_REVIEW_VERSION: '1.5.0'
  LOOP_GATE_REF: e6679ee497d3c109673e166792a10d9649f1afaf
YAML
cat > "$checkout/.github/workflows/lazy-proof.yml" <<'YAML'
env:
  LOOP_GATE_REF: e6679ee497d3c109673e166792a10d9649f1afaf
YAML
cat > "$checkout/.github/workflows/deterministic-review.yml" <<'YAML'
env:
  LOOP_GATE_REF: e6679ee497d3c109673e166792a10d9649f1afaf
YAML
cat > "$checkout/.github/workflows/loop-canary-revert.yml" <<'YAML'
env:
  LOOP_GATE_REF: e6679ee497d3c109673e166792a10d9649f1afaf
  LOOP_REVERT_SHA256: 0000000000000000000000000000000000000000000000000000000000000000
YAML
cd "$checkout"
before=$(cksum .github/workflows/*.yml)

fail() { echo "FAIL: $1" >&2; exit 1; }

if out=$("$script" --check example/remote "$ref" 2>&1); then
  fail "--check exited 0 on a stale checkout"
fi
for pin in LOOP_GATE_REF LAZY_FIX_VERSION LAZY_REVIEW_VERSION AGENTSMARKET_CLI_VERSION; do
  grep -q "$pin" <<<"$out" || fail "--check did not name $pin"
done
[ "$(cksum .github/workflows/*.yml)" = "$before" ] || fail "--check wrote to the checkout"

if ! out=$("$script" --dry-run example/remote "$ref" 2>&1); then
  fail "--dry-run exited non-zero"
fi
grep -q '^update: ai-issue-fix.yml$' <<<"$out" || fail "--dry-run did not name the changed file"
grep -q "^+  LOOP_GATE_REF: $ref$" <<<"$out" || fail "--dry-run did not show the gate pin it would write"
[ "$(cksum .github/workflows/*.yml)" = "$before" ] || fail "--dry-run wrote to the checkout"

"$script" example/remote "$ref" >/dev/null || fail "apply failed"
grep -q "^  LOOP_GATE_REF: $ref$" .github/workflows/ai-issue-fix.yml || fail "apply did not pin the gate"
grep -q "LAZY_FIX_VERSION: '0.1.6'" .github/workflows/ai-issue-fix.yml || fail "apply did not take the source pins"
grep -q "LAZY_REVIEW_VERSION: '1.6.0'" .github/workflows/lazy-review-daily.yml || fail "apply skipped the review workflow"
grep -q "^  LOOP_GATE_REF: $ref$" .github/workflows/lazy-proof.yml || fail "apply skipped the proof workflow"
grep -q "^  LOOP_GATE_REF: $ref$" .github/workflows/deterministic-review.yml || fail "apply skipped the deterministic review workflow"
grep -q "^  LOOP_REVERT_SHA256: $revert_sha$" .github/workflows/loop-canary-revert.yml || fail "apply did not pin the revert script hash"

if ! out=$("$script" --check example/remote "$ref" 2>&1); then
  fail "--check exited non-zero after apply"
fi
[ "$(grep -c '^up to date: ' <<<"$out")" = 5 ] || fail "--check did not report all five files up to date"

# install: a repository that has no workflows yet
install=$root/install
mkdir -p "$install"
cd "$install"
"$script" example/remote "$ref" >/dev/null || fail "install failed in a repository without .github/workflows"
grep -q "^  LOOP_GATE_REF: $ref$" .github/workflows/ai-issue-fix.yml || fail "install did not create the fix workflow"
grep -q "^  LOOP_GATE_REF: $ref$" .github/workflows/lazy-review-daily.yml || fail "install did not create the review workflow"
grep -q "^  LOOP_GATE_REF: $ref$" .github/workflows/lazy-proof.yml || fail "install did not create the proof workflow"
grep -q "^  LOOP_GATE_REF: $ref$" .github/workflows/deterministic-review.yml || fail "install did not create the deterministic review workflow"
grep -q "^  LOOP_REVERT_SHA256: $revert_sha$" .github/workflows/loop-canary-revert.yml || fail "install did not pin the revert script hash"

# The local-review copy in review/pipeline.yaml is what the one-command README
# path runs; it must be the same lazy-review version the nightly workflow pins.
pinned=$(sed -n "s/^  LAZY_REVIEW_VERSION: '\\([^']*\\)'$/\\1/p" "$repo/.github/workflows/lazy-review-daily.yml")
vendored=$(sed -n 's/^version: //p' "$repo/review/pipeline.yaml" | head -1)
if [ -z "$pinned" ] || [ "$pinned" != "$vendored" ]; then
  echo "FAIL: review/pipeline.yaml is ${vendored:-missing}, workflow pins ${pinned:-missing}" >&2
  exit 1
fi

echo "ok: sync-workflows check/dry-run/apply/install; local review pipeline matches $pinned"
