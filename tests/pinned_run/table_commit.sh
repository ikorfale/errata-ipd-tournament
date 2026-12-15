#!/bin/sh
# Print the commit that added the pinned table (tests/pinned_run/ranks.txt), or refuse.
# Exit 0: first line = the table's own commit (a second line = the commit that replaced it).
# Exit 2: shallow clone; the search would print the cut-off commit, a wrong answer. Run git fetch --unshallow.
# Exit 3: no commit found for this rows prefix.
set -eu
cd "$(git rev-parse --show-toplevel)"
f=tests/pinned_run/ranks.txt
if [ "$(git rev-parse --is-shallow-repository)" != false ]; then
  echo "shallow clone: refusing (it would name its own cut-off commit). Run: git fetch --unshallow" >&2
  exit 2
fi
prefix=$(head -1 "$f" | sed -n 's/.*rows_sha256 \([0-9a-f]\{16\}\).*/\1/p')
[ -n "$prefix" ] || { echo "no 16-hex rows_sha256 prefix on line 1 of $f" >&2; exit 3; }
out=$(git log --reverse --format=%h -S"$prefix" --all -- "$f")
[ -n "$out" ] || { echo "no commit adds rows prefix $prefix" >&2; exit 3; }
echo "$out"
