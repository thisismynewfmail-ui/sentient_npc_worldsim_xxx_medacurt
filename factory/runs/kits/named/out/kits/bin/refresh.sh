#!/bin/bash
# refresh.sh <name> <state|-> : the snapshot <name> brought up to HEAD (+ a state's files) IN PLACE - for a run that still waits in the queue
set -eu
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/kits
if [ "$2" = - ]; then $O/bin/snap.sh "$1.new" HEAD > /dev/null; else $O/bin/stsnap.sh "$1.new" "$2" > /dev/null; fi
python3 -B - "$O/snap/$1.new" "$O/snap/$1" <<'PY'
import filecmp, os, shutil, sys
a, b = sys.argv[1:3]
new = {os.path.relpath(os.path.join(r, f), a) for r, _, fs in os.walk(a) for f in fs}
old = {os.path.relpath(os.path.join(r, f), b) for r, _, fs in os.walk(b) for f in fs}
n = 0
for f in sorted(new):
    x, y = os.path.join(a, f), os.path.join(b, f)
    if f in old and filecmp.cmp(x, y, shallow=False):
        continue
    os.makedirs(os.path.dirname(y), exist_ok=True)
    shutil.copy2(x, y + ".tmp~")
    os.replace(y + ".tmp~", y)
    n += 1
gone = [f for f in old - new if not f.endswith("~")]
for f in gone:
    os.remove(os.path.join(b, f))
print("%s: %d files replaced, %d removed" % (os.path.basename(b), n, len(gone)))
PY
rm -rf "$O/snap/$1.new"
