#!/bin/sh
# Print the commit that added the pinned table (tests/pinned_run/ranks.txt), or refuse.
# Exit 0: first line = the table's own commit (a second line = the commit that replaced it).
# Exit 2: shallow clone; the search would print the cut-off commit, a wrong answer. Run git fetch --unshallow.
# Exit 3: not found IN THIS CLONE (nothing on stdout). A full clone can still lack the commit: made with
#         --single-branch, a fork behind upstream, or the file copied in without its history. This is never
#         "the commit does not exist"; fetch upstream (all branches) and rerun.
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
if [ -z "$out" ]; then
  nrefs=$(git for-each-ref | wc -l | tr -d ' ')
  echo "not found in this clone: no commit on its $nrefs refs adds rows prefix $prefix to $f." >&2
  echo "This clone may lack it (--single-branch, a fork behind upstream, file copied without history)." >&2
  echo "Run: git fetch https://github.com/ikorfale/errata-ipd-tournament '+refs/heads/*:refs/remotes/upstream/*' and rerun." >&2
  exit 3
fi
echo "$out"
