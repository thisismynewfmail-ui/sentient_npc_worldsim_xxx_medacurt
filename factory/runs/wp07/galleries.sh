#!/bin/bash
# WP-07: the devices gallery before (the base, 2ace123) and after (the split), stock and seeded; every run through hrun.
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
BASE=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp07/base_2ace123
WT=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp07
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp07/g2
SEEDED=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp07/gallery_seeded.mjs
mkdir -p $O
cd $BASE && $H wp07 browser 900 node tools/hollow_devices_gallery.mjs --out $O/stock_base
cd $WT && $H wp07 browser 900 node tools/hollow_devices_gallery.mjs --out $O/stock_split
cd $BASE && GALLERY_ROOT=$BASE $H wp07 browser 900 node $SEEDED --out $O/seed_base1
cd $WT && GALLERY_ROOT=$WT $H wp07 browser 900 node $SEEDED --out $O/seed_split1
cd $BASE && GALLERY_ROOT=$BASE $H wp07 browser 900 node $SEEDED --out $O/seed_base2
cd $WT && GALLERY_ROOT=$WT $H wp07 browser 900 node $SEEDED --out $O/seed_split2
echo GALLERIES_DONE
