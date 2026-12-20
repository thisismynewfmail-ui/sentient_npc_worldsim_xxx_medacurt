#!/bin/bash
# copy the worktree (no .git) into scratch, apply a patch there, run a test: the patch's effect on WP-26's suites
set -u
wt=$1; patch=$2; shift 2
dst=${TMPDIR:-/tmp}/wp26patch_$$
rm -rf "$dst"; mkdir -p "$dst"
(cd "$wt" && tar --exclude=.git --exclude='*.pyc' --exclude=__pycache__ -cf - .) | (cd "$dst" && tar -xf -)
(cd "$dst" && patch -p1 -s < "$patch") || { echo "PATCH FAILED"; rm -rf "$dst"; exit 3; }
cd "$dst" && PYTHONDONTWRITEBYTECODE=1 python3 -B "$@" | grep -E "^FAIL|all passed|checks failed|every kind that holds|within 0.3 m"
rc=${PIPESTATUS[0]}
rm -rf "$dst"
exit $rc
