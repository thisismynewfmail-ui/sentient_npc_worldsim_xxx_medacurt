# WP-18 verdict (verifier round 2, after the owner's pause) - IN PROGRESS

Started 2026-12-19. Fresh worktree .claude/worktrees/v-wp18 (detached at fp/wp18).
Status: reading plan/design; nothing run yet.

## Before running anything: what would be wrong if the builder cut a corner (plan 4.1.3)
1. Heap protocol (deviation 1): special V8 flags, plain three in a second process, harness bytes subtracted - could hide
   real per-frame allocation. Probe: the design's protocol (120 warm frames, default V8) and the builder's, and look at
   what is subtracted.
2. Counting three: does it override every class 11.1 lists and every typed array; do the 600 frames really flip power,
   state (every 90 frames), move people, pose stand-ins?
3. Light rule: batch iA.w, impostor intensities, U.uLamps, Looks flips (cfg light intensity) all watched?
4. Tiers/hysteresis: 2 m each way; L1 frame every 3rd frame; beacons only in L2; free 3 s beyond free / 20 s deck-hidden.
5. Build budget: <= 6 and >= 1, nearest first, 3 ms, cold kind counts double (only as a frame's first build), warm-up.
6. Batches: one InstancedMesh per material per deck, swap-remove keeps rows, doubling; batched device builds no own static.
7. Budgets of the 14 kinds near/far vs 0.4 (far <= 40 % tris, <= 4 draws / <= 2 batched; static verts 20k/32k; far 6k).
8. Fallback LOD step: hero radii only, recovery, oscillation (popping) between slow/fast frames.
9. Seats/origins from tile.g.sc/g.ax (N-5b) - used for stand-ins/live placement or only declared?
10. Picking 3.12: does anything call pickDevice (player.js is not in the file list) - dead feature or reported seam?
11. onFx dispatch by pos; LOOKS_COMMON lk_* names match WP-11's panel.py.
12. Aggregators/kinds_common: names, imports, empty, stubKind; v1 kinds never replaced.
13. Cradle A3: open, nothing closes round her, whole figure visible, modes kept; pictures read.
14. Memory halo clears 1.50-1.92 m; no needles (decisions: filaments on the hair).
15. test_hollow_devices.py: coverage not weakened by the kindMeta change.
16. Strings: no sexual/reproductive words, no model names; pod/shell images of v1 berth/cocoon vs the A3 gate.
17. Signed commits, owncheck, clean merge into factory tip 5cd005b, no .pyc.

## Runs so far (hrun as wp18-v, worktree .claude/worktrees/v-wp18 at a58e6ee)
- test_hollow_factory_client.py: ALL OK 2.0 s (heap 224.1 B/frame, light max 0.2034, same numbers as builder)
- test_hollow_devices.py: ALL OK; test_hollow_shaders.py (browser): ALL OK 4 s, 31 programs
- words, biomech, people --no-browser, ufo_client, panel_client, hud --no-browser, registry: all rc 0
- signatures: 9/9 signed, trailers present; owncheck --base factory CLEAN (8 files); merges cleanly into factory 5cd005b

## P1 heap protocol (verify/p1_heap.mjs through verify/probe_harness.py, heap mode = plain three)
- builder's protocol (480 + 900 warm frames, tier-up flags, no concurrent recompilation): 224.1 B/frame (reproduced)
- design's protocol (120 warm frames, default V8): 50 554 B/frame (windows 110 KB -> 25 KB: unoptimised code boxing)
- builder's warm-up with default V8 flags: 8 963 B/frame (still falling)
- 3600 warm frames (a minute at 60 fps), default V8: windows 1.27 KB/frame, then 144 B/frame from ~65 s on
- builder's flags + Looks flips in the measured windows: 277 B/frame (Looks flips are not in 11.1 #4's list)
=> deviation 1 is real and disclosed; the optimised steady state does reach <= 256 B/frame (144 B) under default V8 too.

## P2 halo while she is put in (verify/p2_halo.mjs: harness skeleton seated; verify/p2b_halo_real.py: person.js HumanModel
## posed by poses.js, as test_hollow_people's device part) - FINDING
- settled: clear at every height (-0.62 px), as the test says
- put in after the loom was built (the usual case): the halo eases from its rest place (HALO_C 1.62 m, r 0.30) and passes
  INSIDE her head box for h >= 1.72 m: 1.72: 3-4 frames 0.35 px; 1.80: 5 frames 1.05 px; 1.85: 6-7 frames 1.48 px;
  1.92: 8 frames (0.27 s at 30 fps) 1.9 px (~11 cm) - beyond test_hollow_people's own 0.6 px graze tolerance for 2-4 frames
- the factory client test checks only the settled state (90 frames after build, occupant present from the start: snap)

## P3 KIND v2 contract (verify/p3_contract.mjs) - FINDING
- variant(dev): _bkey runs in _track before _fromTile sets dev.g, and never again (only on a deck change) -> devices with
  g.seg 0 and 2 all keyed 'batchy:0|0', one batch; and _mergeKind calls K.parts(q) with no variant: one geometry for
  every variant (parts called twice: q 1, q 0.45, no other argument). _kg/_static/_applyStatics/_batch all use the kind.
- atOf(dev, out): never called; dev.mid always from K.at (landmark: mid 300.5 while atOf says 340.5; dist 42 not 2).
## P4 junk (verify/p4_junk.mjs, p4b_nan.mjs): no throw, no error, no NaN from any junk tile/state/Looks/API input;
  update(NaN) makes D.time NaN forever (pre-existing v1 behaviour: this.time += dt unguarded; game.js passes finite dt).
## P5 vertices (verify/p5_verts.mjs): every kind's base and far part within 0.4 (largest dynamo 13 970 all / far 4 158).
## Also: pickDevice is called by nothing (no hub.pickDevice in index.js, nothing in player.js); the seam is not reported.

## P6 the v1 dynamo with WP-20's tile g (verify/p6_ax.mjs) - FINDING
- fp/wp13's Devices.geometry (run in its worktree) gives the v1 dynamo g = {sc: [[-0.9,-3,0,0],[0,-3,0,0],[0.9,-3,0,0]],
  ax: [0,-3,0]} (integration 3.8: the centroid of sc for a kind of many places)
- devices.js _place applies ax to the model origin: the dynamo is drawn 3 m lower (box y 43.65-51.35 instead of
  46.65-54.35 for an anchor at 50); its model seats at y 44 while the walkers stand at 47 (body_at, g.sc)

## P7 the cradle against real women (verify/p7_cradle_real.py, p7b_canopy.py: HumanModel + holdPlace, 1.50-1.92 m,
## drift/doze/struggle/wake, f 0/1, measured in the rocking frame's own coordinates)
- bed: >= 9.6 mm under every vertex of her, none below it (the test's frozen UNDER05 says >= 12 mm over its bins)
- canopy: nothing of her through the membrane, >= 0.16 m from the rim tube, >= 0.11 m from the posts; BUT her upper
  shoulder at the head end reaches -2.734 m (1.92 m), -2.847 (1.67), -2.924 (1.50): the rim (-2.772) is below the
  shoulder of the tallest women; canopyGeo's comment ("never below 0.2 m over her highest point") and the test's
  herTop = -2.95 are wrong for women over ~1.5 m (the over-bed check stops at -2.95)
## P2c release: halo at rest (1.62 m, r 0.3) is inside the head of a woman of >= 1.67 m STANDING at the seat; in play
##   _set_down puts her on a standable cell (stand / nearest to the anchor), so not counted as a finding
## P1r/P1s heap with a world.js-like lightAt (allocates an array per call; chunks with light arrays as in the game):
##   303 B/frame with 56 devices (224 with the test's constant lightAt): _lightAt -> world.lightAt for every neighbour
##   cell in another chunk, in _validate's per-frame slice (scales with tracked devices). Test world hides it.
## builds: _coldBuilt is set and never read; a cold build's merge and the warm-up merge can both happen in one frame
## P2d/P2e every solid part of the Memory Loom vs her head (people-test criterion, real HumanModel)
- settled, 1.92 m: the fixed bone stalk (over her head to the knuckle at 1.93-1.98 m) and the chitin knuckle/arms sit
  inside the top-back corner of her head box every frame: 0.67 px relive, 0.61 engaged, 0.38 despair (> the people
  test's 0.6 px graze tolerance in relive/engaged); 1.85 m: 0.26 px; <= 1.80 m clear. No test covers it (factory client:
  halo mesh only; people test: 1.50 and 1.67 m).
