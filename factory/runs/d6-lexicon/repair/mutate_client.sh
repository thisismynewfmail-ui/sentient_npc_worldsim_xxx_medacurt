#!/bin/bash
# each guard of the client repair taken out in a scratch copy: the own checks must turn red
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon; T=/tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon/mut
mkdir -p $T; cd $W
m() { rm -rf $T/t; mkdir $T/t; cp -r sentient tests web tools docs $T/t/; cd $T/t
 python3 -B - "$1" "$2" <<'P' || { echo "MUTATION NOT APPLIED: $1"; cd $W; return; }
import sys
p='web/js/hollow/kind_lexicon.js'; s=open(p).read(); a,b=sys.argv[1:3]
if s.count(a)<1: sys.exit(1)
open(p,'w').write(s.replace(a,b,1))
P
 echo "== $1  ->  $2"; PYTHONDONTWRITEBYTECODE=1 nice python3 -B tests/test_hollow_kind.py --kind lexicon --only OWN 2>&1 | grep "^FAIL OWN" | cut -c1-170 | head -4; cd $W; }
m ' || (it && v.rt >= 0 && s.slide >= 1 && rt < 0)' ''
m 'h && h.ask === 0 ? 0 : 1' '1'
m 'aim[0] = 0.95 * (1 - s.ask) - nod' 'aim[0] = -nod'
m 'q - (it ? 1 : 0)' 'q'
m 'fall[i] = FALL * (i - v.next + 1)' 'fall[i] = 0'
m "s.tip += ((jam ? 0.5 :" "s.tip += ((jam ? 0 :"
m "told = clue[j] | 0" "told = j"
m "(i + sw) % GUL.length" "i"
m "aim[0] = 0.85 * run * dev.glowK" "aim[0] = 0.85 * dev.glowK"
m "s.hold = 1; }" "}"
rm -rf $T/t
