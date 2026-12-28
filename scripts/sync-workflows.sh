#!/usr/bin/env bash
# The workflows are copies. `agents-market/github-workflows` is the source
# of truth; this repository is what a stranger copies, and a copy without a way
# to re-sync is how the same workflow ends up in three versions.
#
# `--check` prints what a newer source changes and exits 1 when this checkout
# differs; `--dry-run` prints the same and exits 0; no flag installs the
# workflows when they are missing and updates them otherwise. All modes stage
# the download in a temp directory, so a dry run leaves the tree untouched.
#
# The script is fetched fresh for each run (`curl … | bash`), so there is no
# installed copy to keep in date; section 6 of INSTRUCTIONS.md is the one-liner.
#
# The sync pins `LOOP_GATE_REF` by commit and the canary revert script by
# SHA-256. The source ships `latest` because it cannot name the commit that
# contains itself; a template can, and must — a ref that moves means the gate
# can change under a user between two runs of the same workflow. Default: the
# `latest` tag, which the source repo moves only after its consumer smoke test
# passes.
set -euo pipefail
check=0
dry_run=0
while [ $# -gt 0 ]; do
  case $1 in
    --check) check=1; dry_run=1; shift ;;
    --dry-run) dry_run=1; shift ;;
    *) break ;;
  esac
done
repo=${1:-agents-market/github-workflows}
ref=${2:-$(git ls-remote "https://github.com/$repo.git" refs/tags/latest | cut -f1)}
case $ref in
  ''|*[!0-9a-f]*) echo "no commit for $repo latest; pass a sha: $0 $repo <sha>" >&2; exit 1 ;;
esac
base="https://raw.githubusercontent.com/$repo/$ref/workflows"
staged=$(mktemp -d)
trap 'rm -rf "$staged"' EXIT
stale=0
for f in lazy-review-daily.yml ai-issue-fix.yml lazy-proof.yml deterministic-review.yml loop-canary-revert.yml; do
  curl -fsSL "$base/$f" -o "$staged/$f"
  # macOS sed wants the backup suffix; the file is replaced either way.
  sed -i.bak "s|^  LOOP_GATE_REF: latest$|  LOOP_GATE_REF: $ref|" "$staged/$f"
  rm -f "$staged/$f.bak"
  grep -q "^  LOOP_GATE_REF: $ref$" "$staged/$f" ||
    { echo "$f: LOOP_GATE_REF is not pinned to $ref" >&2; exit 1; }
  if grep -q '^  LOOP_REVERT_SHA256: latest$' "$staged/$f"; then
    curl -fsSL "https://raw.githubusercontent.com/$repo/$ref/scripts/loop-revert.py" \
      -o "$staged/loop-revert.py"
    sha=$( (sha256sum "$staged/loop-revert.py" 2>/dev/null ||
      shasum -a 256 "$staged/loop-revert.py") | awk '{print $1}')
    sed -i.bak "s|^  LOOP_REVERT_SHA256: latest$|  LOOP_REVERT_SHA256: $sha|" "$staged/$f"
    rm -f "$staged/$f.bak" "$staged/loop-revert.py"
    grep -q "^  LOOP_REVERT_SHA256: $sha$" "$staged/$f" ||
      { echo "$f: LOOP_REVERT_SHA256 is not pinned to $sha" >&2; exit 1; }
  fi
  target=".github/workflows/$f"
  if [ -f "$target" ] && cmp -s "$target" "$staged/$f"; then
    if [ "$dry_run" = 1 ]; then echo "up to date: $f"; fi
    continue
  fi
  stale=1
  if [ "$dry_run" = 0 ]; then
    mkdir -p "$(dirname "$target")"
    cp "$staged/$f" "$target"
    echo "synced $f at $ref"
    continue
  fi
  echo "update: $f"
  if [ -f "$target" ]; then
    diff -u "$target" "$staged/$f" || true
  else
    echo "  (new file)"
  fi
done
if [ "$check" = 1 ] && [ "$stale" = 1 ]; then
  echo "workflows differ from $repo@$ref; run without --check to sync" >&2
  exit 1
fi
