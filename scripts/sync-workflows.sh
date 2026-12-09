#!/usr/bin/env bash
# The two workflows are copies. `agents-market/github-workflows` is the source
# of truth; this repository is what a stranger copies, and a copy without a way
# to re-sync is how the same workflow ends up in three versions.
set -euo pipefail
base=${1:-https://raw.githubusercontent.com/agents-market/github-workflows/main/workflows}
for f in lazy-review-daily.yml ai-issue-fix.yml; do
  curl -fsSL "$base/$f" -o ".github/workflows/$f"
  echo "synced $f"
done
