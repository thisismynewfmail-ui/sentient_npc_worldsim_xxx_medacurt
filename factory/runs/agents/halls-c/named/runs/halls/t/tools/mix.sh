#!/bin/bash
# B's and C's halls of this moment in one web folder of the new base, the plan's `ways` let through (decks.js): mix.sh <folder>
set -e
R=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; D=$1; rm -rf "$D"; cp -r $R/art-h2/web "$D"; cp $R/art-h3/web/js/hollow/halls_great.js "$D/js/hollow/"
python3 -B - "$D/js/hollow/decks.js" <<'P'
import sys
p = sys.argv[1]; s = open(p).read()
if "P.ways" not in s:
    j = s.index("  return P;\n}\n", s.index("export function cleanPlan")); s = s[:j] + "  P.ways = Array.isArray(m.ways) ? m.ways : [];\n" + s[j:]; open(p, "w").write(s)
P
echo "B $(git -C $R/art-h2 log --oneline -1 | cut -c1-9)$(git -C $R/art-h2 diff --quiet || echo '+'), C $(git -C $R/art-h3 log --oneline -1 | cut -c1-9)$(git -C $R/art-h3 diff --quiet || echo '+')"
