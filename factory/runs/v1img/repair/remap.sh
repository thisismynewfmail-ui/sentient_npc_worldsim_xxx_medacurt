#!/bin/bash
# every measured map again (their files went with out/ on Dec 23): remap.sh <part>
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-v1img; R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1img/repair; O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/v1img/repair
case $1 in
 look) python3 -B $R/envelope_look.py $W $O/env_look.json 1.92,1.67,1.5 | tail -2;;
 brim*) h=${1#brim}; python3 -B $R/wardrobe.py $W $O/brim_$h.json $h hat --fine --only=sou_wester,sun_hat,straw_hat,fedora,boater --states=none,pride,sunk,sad,hurt | tail -1;;
 hats*) h=${1#hats}; python3 -B $R/wardrobe.py $W $O/hats_$h.json $h hat --states=none,pride,sunk | tail -1;;
 hair*) h=${1#hair}; python3 -B $R/wardrobe.py $W $O/hair_$h.json $h --hair=long_straight,long_waves,hime,shoulder,layered,ponytail,high_ponytail,side_ponytail,braid,twin_braids,twin_tails,bun_sticks,long_loose,long_tied,warrior_braid --hairgaze --states=sunk,hurt | tail -1;;
 wardb*) h=${1#wardb}; python3 -B $R/wardrobe.py $W $O/wardb_$h.json $h jacket outer_top outer_bottom --builds | tail -1;;
 cloaks*) h=${1#cloaks}; python3 -B $R/wardrobe.py $W $O/cloaks_$h.json $h jacket outer_top outer_bottom --states=pride,sunk | tail -1;;
 modes*) h=${1#modes}; python3 -B $R/wardrobe.py $W $O/modes_$h.json $h hat --fine --up --modes --only=sou_wester,sun_hat,straw_hat,fedora,boater,top_hat --states=sunk | tail -1;;
 mhair*) h=${1#mhair}; python3 -B $R/wardrobe.py $W $O/mhair_$h.json $h --hair=long_straight,ponytail,high_ponytail,braid,twin_braids,twin_tails,bun_sticks,warrior_braid --modes --states=sunk | tail -1;;
 mhats*) h=${1#mhats}; python3 -B $R/wardrobe.py $W $O/mhats_$h.json $h hat --modes --states=sunk | tail -1;;
esac
