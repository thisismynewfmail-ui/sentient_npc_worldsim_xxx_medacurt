#!/bin/bash
# my rerun of the earlier probes on the trunk (light, one after another)
P=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13 || exit 2
: > $P/chain_probes.out
for x in p1_ghost_look p6_inworld_look pc_multislot pb_junk_unit p2_v1_parity p7_look_rng pd_walkers pe_tile_client mut_repair mut_v3 mut_fw2 mut_r11 mut_rv mut_band; do
  $H wp13-rv light 1200 $P/probes/$x.py >> $P/chain_probes.out 2>&1
done
echo done >> $P/chain_probes.out
