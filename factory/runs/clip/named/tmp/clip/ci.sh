#!/bin/bash
# ci.sh <msgfile> paths... : signed commit
m=$1; shift; git add -- "$@" && git commit -q -F "$m" -- "$@" || exit 1
for i in 1 2 3 4 5 6; do git cat-file -p HEAD | grep -q '^gpgsig' && { git log --oneline -1; echo signed; exit 0; }; sleep 5; git commit -q --amend --no-edit; done; echo UNSIGNED; exit 1
