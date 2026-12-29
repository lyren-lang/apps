#!/usr/bin/env bash
set -euo pipefail

: "${RUNNER_TEMP:?}" "${GITHUB_SHA:?}"
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"

# Build a separate root tree so the checkout, staging area and source history
# stay independent of the generated files.
export GIT_INDEX_FILE="$RUNNER_TEMP/benchmarks.index"
git read-tree --empty
git --work-tree="$RUNNER_TEMP/verified" add -- {linux-x86_64,darwin-arm64}.{json,md,svg}
tree=$(git write-tree)

branch=refs/heads/benchmarks
parent=()
published=$(git ls-remote --heads origin "$branch")
if [[ -n $published ]]; then
  git fetch --no-tags --depth=1 origin "$branch"
  previous=$(git rev-parse FETCH_HEAD)
  if [[ $(git rev-parse "$previous^{tree}") == "$tree" ]]; then
    echo "The published reports are unchanged."
    exit 0
  fi
  parent=(-p "$previous")
fi

git fetch --no-tags --depth=1 origin refs/heads/main
if [[ $(git rev-parse FETCH_HEAD) != "$GITHUB_SHA" ]]; then
  echo "A newer revision is on main. Keeping its results."
  exit 0
fi

commit=$(git commit-tree "$tree" "${parent[@]}" -m "bench: publish verified CLI timings for $GITHUB_SHA")
git push origin "$commit:$branch"
