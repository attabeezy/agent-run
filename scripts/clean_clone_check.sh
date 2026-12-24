#!/usr/bin/env bash
# Release gate: clone HEAD into a fresh temp dir, install from the lockfile, run the tests and
# lint. Repeat N times (default 1). Each clone gets its own pytest basetemp and no pytest cache,
# so runs do not share state with other pytest sessions on the machine. On failure the full
# log (with -rfE failure summary) is kept and its path printed.
set -euo pipefail
src=$(git -C "$(dirname "$0")/.." rev-parse --show-toplevel)
n=${1:-1}
fails=0
for i in $(seq 1 "$n"); do
  d=$(mktemp -d)
  log="$d/check.log"
  git clone -q "$src" "$d/c"
  if (cd "$d/c" && uv sync --locked -q && uv run pytest -q -rfE -p no:cacheprovider \
        --basetemp "$d/pytest-tmp" && uv run ruff check -q . && uv run ruff format --check -q .) \
        >"$log" 2>&1; then
    echo "clean clone $i of $n: $(grep -E 'passed|failed' "$log" | tail -1)"
    rm -rf "$d"
  else
    fails=$((fails + 1))
    echo "clean clone $i of $n: FAILED; log kept at $log"
    grep -E '^(FAILED|ERROR)|passed|failed' "$log" | tail -30
  fi
done
echo "clean clones passing: $((n - fails)) of $n"
[ "$fails" -eq 0 ]
