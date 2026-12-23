#!/bin/bash
# a scratch copy of the worktree's files with a gallery that draws items' own pictures
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon; T=/tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon/tree
rm -rf $T; mkdir -p $T; for x in sentient web tests tools docs; do cp -r $W/$x $T/; done; cp $W/*.py $T/ 2>/dev/null
python3 - $T <<'P'
import sys
p=sys.argv[1]+'/tools/hollow_devices_gallery.mjs'; s=open(p).read()
i=s.index("  setReg({ clothes"); j=s.index("\n",i)
s=s[:j]+"\n  { const sp = await import('/js/sprites.js'); try { sp.initSprites({ clothes: data.clothes || {}, items: data.items || {}, blocks: data.blocks }, null); } catch (e) { console.warn('sprites', e); } }"+s[j:]; open(p,'w').write(s)
P
cd $W; for b in fp/wp31r; do for f in $(git diff --name-only $(git merge-base factory-next $b)..$b); do mkdir -p $T/$(dirname $f); git show $b:$f > $T/$f; done; done
if [ -n "$LIVE" ]; then sed -i 's/live=False/live=True/' $T/sentient/hollow/kspec/lexicon.py; fi
