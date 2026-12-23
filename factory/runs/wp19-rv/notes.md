# WP-19 post-merge re-verification - notes (tag wp19-rv)
Worktree: .claude/worktrees/rv-wp19 (detached at factory 3756b6c). Probes: runs/wp19-rv/probes. Out: out/wp19-rv.
## Checklist
- [ ] read plan section, decisions, designs (CLIENT 4, 5, 0.4, 6.1, 10.2; integration 3.5; audit A/E3), reports
- [ ] read every repair commit in full (3977148 ffa9019 5468432 f55d0d9 b6e4d04 c4db084 6042c6b 4b3a03f 4e133b3 db34ae7 5f7052f a452386)
- [ ] mechanical: signatures, attribution, allow list, merge commit diff (evil merge?), what changed since on factory in WP-19's files
- [ ] F1 garments  [ ] F2 echo face  [ ] F3 sling/beam  [ ] F4 broken pose  [ ] F5 dynamo seats  [ ] F6 carried
- [ ] F7 heap  [ ] F8 test gaps  [ ] F9 ropes  [ ] F10 live crown  [ ] F11 dock  [ ] F12 bubble
- [ ] focus 1: sheets re-rendered and read  [ ] focus 2: hand-over with WP-18 manager and WP-20 tiles at the dynamo  [ ] focus 3: heap
- [ ] acceptance suites (standins, people light+browser, ufo_client, devices, + touched)
- [ ] postverdict.md / postverdict.json; remove worktree
## Log
- worktree at 3756b6c. Merge 29d15fa = pure auto-merge (tree identical to merge-tree). After it only: 5af4673/5ae8ec6 (test_hollow_standins sections K, L), d978d2d/c17a569 (index.js deviceAt). All 20 package commits signed + attributed.
- light suites (hrun wp19-rv) all rc 0: standins, people --no-browser, ufo_client, devices, factory_client, motion_client, placement, client_state, biomech, words.
- browser: test_hollow_people.py full - started
- browser: test_hollow_people.py full rc 0, 0 fails (20 s)
- first verifier's probes on trunk (probes/v1/run_all.sh, log *run_all.sh.log): p1 garment every limb = torso/hips colour (d>=118); p2 dynamo 36 seats bad 0 worst 0; p4 echo faces 0 for 8 seeds; p5 throw/NaN: all bend 0, lie 0; p6 sling/beam model visible near, 40 m, near.
- hypotheses from reading devices.js v2: (A) tracked device never built (d > build radius, or queue) never gets hide(): drawsAt true, a live woman beyond R+4 is hidden and drawn by nobody; (B) broken/growing device returns before standins.device(): crossing R+4 (vanish) or back within R (double) while broken; (C) hide->show at far cadence: 1-2 frames nobody; (D) >256 occupied slots: live woman hidden, no figure.
- repairer's mutation proofs on trunk (probes/rep/run_muts.sh, log *run_muts.sh.log): 22 caught, 1 missed (the declared fin-only partial of F7).
- heap (F7): v1 probe 53 B/frame = the reading's own; heap_long.mjs 24 000 frames: ~0 B/frame from frame 2000 on (one re-opt spike at ~5000). OK
- INTEGRATED PROBES (probes/int/*, real hub+devices.js v2+entities+standins on real v1/v2 hives, runint.py):
  h1_approach: (A) live woman in a not-yet-built device: nobody draws her (64 m.. on a FIRST approach; server sends people only <= 72 m, npcs.py:5704 => the 64-72 m band; after it was built once hide() is known and her model draws her there); (C) hidden -> shown at the far tier: every woman 1-2 frames drawn by nobody (73 of 73 on the way back).
  h2_broken: st.broken + occ emptied in one push => the stand-in / crowd figure stays drawn in the broken device (900 frames), live + ghost = drawn twice. Trunk: economy.sabotage('break') refuses an occupied device, on_block_broken removes the block (device removed client side) => not reachable by hand on trunk; WP-16 growth.py _break: _rehome (all let go) + broken in one call => every breakdown shows a ghost. dormant/growing near: ok (dropped in the 3 frames before gr < .95).
