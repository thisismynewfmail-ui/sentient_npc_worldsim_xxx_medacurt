#!/bin/bash
# tour.sh <out name> <tour args...> : the repository's tour in the trial tree, with textures, geometries and the JS heap in each shot's numbers
F=/tmp/claude-0/s/700943689241/scratchpad/factory; L=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/live
n=$1; shift; cd $L || exit 2
sed -e 's/size: 2048, party/size: 4096, party/' -e "s/return { draws: info.render.calls,/if (window.gc) window.gc(); return { textures: info.memory.textures, geometries: info.memory.geometries, heapMB: performance.memory ? +(performance.memory.usedJSHeapSize \/ 1e6).toFixed(1) : null, entities: g.entities.map.size, devicesListed: L.length, draws: info.render.calls,/" \
 -e "s/'--disable-gpu-watchdog',/'--disable-gpu-watchdog', '--enable-precise-memory-info', '--js-flags=--expose-gc',/" tools/hollow_tour.mjs > tools/zz_kitm_tour.mjs
mkdir -p $F/out/kitm/$n; $F/plan/bin/hrun kitm browser 3600 node tools/zz_kitm_tour.mjs --data $F/out/kitm/$n/world --out $F/out/kitm/$n/shots --port 8861 "$@"
