#!/usr/bin/env bash
# The two workflows are copies. `agents-market/github-workflows` is the source
# of truth; this repository is what a stranger copies, and a copy without a way
# to re-sync is how the same workflow ends up in three versions.
#
# The sync pins `LOOP_GATE_REF` by commit. The source ships `latest` because it
# cannot name the commit that contains itself; a template can, and must — a ref
# that moves means the gate can change under a user between two runs of the
# same workflow. Default: the `latest` tag, which the source repo moves only
# after its consumer smoke test passes.
set -euo pipefail
repo=${1:-agents-market/github-workflows}
ref=${2:-$(git ls-remote "https://github.com/$repo.git" refs/tags/latest | cut -f1)}
case $ref in
  ''|*[!0-9a-f]*) echo "no commit for $repo latest; pass a sha: $0 $repo <sha>" >&2; exit 1 ;;
esac
base="https://raw.githubusercontent.com/$repo/$ref/workflows"
for f in lazy-review-daily.yml ai-issue-fix.yml; do
  curl -fsSL "$base/$f" -o ".github/workflows/$f"
  # macOS sed wants the backup suffix; the file is replaced either way.
  sed -i.bak "s|^  LOOP_GATE_REF: latest$|  LOOP_GATE_REF: $ref|" ".github/workflows/$f"
  rm -f ".github/workflows/$f.bak"
  grep -q "^  LOOP_GATE_REF: $ref$" ".github/workflows/$f" ||
    { echo "$f: LOOP_GATE_REF is not pinned to $ref" >&2; exit 1; }
  echo "synced $f at $ref"
done
