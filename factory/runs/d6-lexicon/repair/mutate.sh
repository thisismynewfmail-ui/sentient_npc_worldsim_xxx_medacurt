#!/bin/bash
# each guard of the server repair taken out in a scratch copy: the own checks must turn red
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon; T=/tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon/mut
mkdir -p $T; cd $W
m() { rm -rf $T/t; mkdir $T/t; cp -r sentient tests web tools docs $T/t/ 2>/dev/null; cd $T/t
 python3 -B - "$1" "$2" <<'P' || { echo "MUTATION NOT APPLIED: $1"; cd $W; return; }
import sys
p='sentient/hollow/dev_lexicon.py'; s=open(p).read(); a,b=sys.argv[1:3]
if s.count(a)<1: sys.exit(1)
open(p,'w').write(s.replace(a,b,1))
P
 echo "== $1  ->  $2"; PYTHONDONTWRITEBYTECODE=1 nice python3 -B tests/test_hollow_kind.py --kind lexicon --only OWN 2>&1 | grep "^FAIL OWN" | cut -c1-170 | head -4; cd $W; }
m ' and now - f_(pr.get("salted_t"), -1e9) >= GH' ''
m 'and not (n is not None and n.body.unconscious)' ''
m 'not (isinstance(ah, dict) and ah.get("ease")) and' ''
m 'or not awake(H.s.npcs.active.get(who["nid"]), who.get("ah"))' ''
m '        if n.body.unconscious:
            return NO_SWALLOW
' ''
m '"|mute") < f_(pr.get("mute"))' '"|mute") < -1'
m '"stores" if c == "product" else' ''
m 'return word if word in NO_ART else' 'return'
m 'who=self._who(' 'who=self._owner('
m 'd = eco[key] = {}' 'pass'
m 'clamp(f_(pr.get("acc")))
' 'f_(pr.get("acc"))
'
m "        _heal(pr, now)" ""
m 'if true >= BEST_SHARE * asked and true >= BEST_MIN:' 'if True:'
rm -rf $T/t
