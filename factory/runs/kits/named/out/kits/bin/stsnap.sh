#!/bin/bash
# stsnap.sh <name> <state>: HEAD's tree with one state's files laid on it, in out/kits/snap/<name>
set -eu
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/kits
$O/bin/snap.sh "$1" HEAD > /dev/null
while read -r f; do mkdir -p "$O/snap/$1/$(dirname "$f")"; cp -p "$O/states/$2/$f" "$O/snap/$1/$f"; done < "$O/states/$2/.files"
echo "HEAD + $2" > "$O/snap/$1/.snap"; echo "$O/snap/$1"
