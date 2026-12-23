#!/bin/bash
# vm.sh [great]: a copy of my web folder that a tool may judge: decks.js passes the plan's ways on (ways3 will do it for good); with "great" C's halls_great.js as it stands now
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; O=$F/out/halls-b/vm${1:+_$1}
rm -rf $O/web; mkdir -p $O; cp -r $W/art-h2/web $O/web; [ "$1" = great ] && cp $W/art-h3/web/js/hollow/halls_great.js $O/web/js/hollow/
python3 -B - $O/web/js/hollow/decks.js <<'P'
import sys
p=sys.argv[1]; s=open(p).read(); a="    runs: [], stations: [], tanks: [], buds: [], v: 0 };"
if 'ways' not in s: assert a in s; s=s.replace(a,"    runs: [], stations: [], tanks: [], buds: [], v: 0, ways: Array.isArray(m.ways) ? m.ways : [] };"); open(p,'w').write(s)
P
echo $O/web
