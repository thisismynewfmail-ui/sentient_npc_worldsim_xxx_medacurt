#!/bin/bash
# lays the drafts into the scratch tree (a stand-in for the stubs: scratch block id, one-kind aggregators)
F=/tmp/claude-0/s/700943689241/scratchpad/factory; D=$F/runs/d1-throatway/draft; X=$F/out/d1-throatway/tree
cp -r $D/. $X/
sed -i 's/"nexus")$/"nexus", "throatway")/' $X/sentient/hollow/kspec/__init__.py
sed -i 's/^KINDS = ()/KINDS = ("throatway",)/' $X/sentient/hollow/klines/__init__.py
sed -i 's/"id": 515/"id": 485/' $X/sentient/hollow/kspec/throatway.py
if [ -f $X/web/js/hollow/kind_throatway.js ]; then
sed -i "s#^const { KIND, SOUND } = collect({})#import * as throatway from './kind_throatway.js';\nconst { KIND, SOUND } = collect({ throatway })#" $X/web/js/hollow/kinds_every.js; fi
grep -q pose_throatway $X/web/js/hollow/poses_all.js || echo "import './pose_throatway.js';" >> $X/web/js/hollow/poses_all.js
