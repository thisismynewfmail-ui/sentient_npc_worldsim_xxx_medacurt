#!/bin/bash
# judge.sh [size] [more args]: the test author's judge over my halls (no picture), through hrun's light lane like everything else that takes more than a few seconds
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; s=${1:-medium}; shift; cd $W/art-h3; O=$F/out/halls-c/web_judge_$$; OUT=$O $F/runs/halls/c/mix.sh
H=${HALLS:-column_core,landing_d1,landing_d2,landing_d3,spoke1_e,spoke1_n,spoke1_s,spoke1_w,spoke_d2_e,spoke_d2_n,spoke_d2_s,spoke_d2_w,spoke_d3_e,spoke_d3_n,spoke_d3_s,spoke_d3_w,throat_d2,throat_d3,stair_d1d2_w,stair_d1d2_se,stair_d2d3_w,stair_d2d3_se,masks_stair,ramp,ramp_foot,vestibule,tower_w_d2,tower_w_d3,tower_se_d2,tower_se_d3,tower_se_link_d2,shelf_n,shelf_s,bell_well,choir_crown,paddock,light_shaft}
R=$($F/plan/bin/hrun halls-c light 240 node $W/fp-halls/tests/hollow_halls_judge.mjs --data $F/out/halls-t/data/$s --web $O --report $([ "$H" = all ] || echo --halls $H) "$@"); echo "$R" | cut -c1-120
L=$(echo "$R" | grep -o "log=[^ ]*" | tail -1 | cut -c5-); [ -n "$L" ] && grep -v "^#" "$L"; rm -rf $O
