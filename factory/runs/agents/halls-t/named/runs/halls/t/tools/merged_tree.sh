#!/bin/bash
# merged_tree.sh <folder> <commit>...: the whole tree a merge of these commits gives (without docs/), unpacked in a scratch folder: conflicts of index.js joined (both_sides.py),
# decks.js cleanPlan passes the plan's `ways` on. For running tests and sheets on a merge that nobody has made yet.
set -e
T=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/tools; D=$1; shift
$T/merge_try.sh /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/_web "$@" | tee /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/_try.txt
C=$(sed -n 's/.*(commit \([0-9a-f]*\) in.*/\1/p' /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/_try.txt); export GIT_OBJECT_DIRECTORY=/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/objs GIT_ALTERNATE_OBJECT_DIRECTORIES=/home/user/sentient_npc_worldsim_xxx_medacurt/.git/objects
rm -rf "$D"; mkdir -p "$D"; git -C /home/user/sentient_npc_worldsim_xxx_medacurt archive "$C" -- . ':(exclude)docs' | tar -x -C "$D"
for f in $(grep -rl "^<<<<<<< " "$D/web" "$D/sentient" "$D/tests" "$D/tools" 2>/dev/null); do python3 -B $T/both_sides.py "$f"; done
python3 -B - "$D/web/js/hollow/decks.js" <<'P'
import sys
p = sys.argv[1]; s = open(p).read()
if "P.ways" not in s and "ways:" not in s:
    j = s.index("  return P;\n}\n", s.index("export function cleanPlan")); s = s[:j] + "  P.ways = Array.isArray(m.ways) ? m.ways : [];\n" + s[j:]; open(p, "w").write(s); print("decks.js: cleanPlan passes ways on")
P
rm -rf /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/_web; ls "$D" | tr '\n' ' '
