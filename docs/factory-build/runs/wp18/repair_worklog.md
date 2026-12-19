# WP-18 repair worklog (repair round after the post-pause verification)

Started 2026-12-19 ~03:10 UTC. Worktree .claude/worktrees/fp-wp18, branch fp/wp18 at a58e6ee (builder's last commit).
Probes: runs/wp18/repair/ (copies of the verifier's + memprobe.py, time_modes.py).

## Confirmation (all on a58e6ee, hrun wp18 light)
1. CONFIRMED. p2b: entering halo inside the head box for h >= 1.72 (1.92: 8 frames, 1.96 px). memprobe (84 cases, 12
   modes): 36 cases inside (> 0.6 px) entering or settled; settled 1.92 m: chitin knuckle/arms 0.65-0.91 px, bone 0.7 px
   (panic/break). Seated head box (hair incl.) in the device frame: 1.92 m x +-0.29, y 1.13-1.88, z -0.12..0.66;
   halo target centres cy 1.44-1.77, cz 0.32-0.48, r 0.32-0.41.
2. CONFIRMED. p6: with WP-20's g (sc at dy -3, ax [0,-3,0]) the v1 dynamo's box drops 3 m (43.65-51.35 vs 46.65-54.35);
   fp/wp13 Devices.geometry gives every multi-slot kind ax = centroid of sc (the dynamo the only v1 one).
3. CONFIRMED. p3: parts called (q) only; 4 batchy devices with g.seg 0/2 all keyed 'batchy:0|0'; atOf never called.
4. CONFIRMED (code + p1s): _lightAt calls world.lightAt for neighbour cells in another chunk (allocating).
5. CONFIRMED. p7b: rim -2.772; her highest point under the canopy -2.734 (1.92 m), -2.847 (1.67), -2.924 (1.50).
6. CONFIRMED (grep): nothing calls pickDevice; no package owns player.js / index.js hub.pickDevice.
7. CONFIRMED (code): _coldBuilt set, never read.
8. CONFIRMED (code): UNDER05 frozen; vertex check precedence `a or b and c`.
9. CONFIRMED (code): deckSeen missing from doc_delta; KIND.hx never called; sound.fn unsupported; dev_basic cradle strings.

## Status
(see below as work proceeds)
- 03:32 finding 1 FIXED, commit 90c3e0c (signed): halo rest above every head (HALO_REST [0,2.04,0.4], r 0.42), stalk
  behind/over the head to the knuckle MEM_KN [0,2.27,0.36], arms front + back-sides, cloud MEM_CLOUD [0,2.66,0.22].
  memprobe 84 cases (12 modes x 7 heights): 0 inside (before 36), nearest -0.49 px. New 'people' run in the test:
  fails on a58e6ee's devices.js (9/21, 2.26 px), passes now (0/21, -0.51 px). Heap 224.1 B (after writing kn/rest
  components one by one; boxed set() cost 32 B). TODO: gallery picture of memory (browser) with the cradle.
- 03:42 findings 2, 3, 7 FIXED, commit 09f2ea3 (signed): K.origin (dynamo [0,-3,0]) subtracted from g.ax; atOf in
  _place; variant keys geometry/warm-up/batch (kind:variant), re-key + rebuild on a new g; D.sig; KIND.hx per seat;
  sound.fn; warm-up merge after a cold build only if < 1.5 ms. Device light from chunk arrays by keys (dev.lck).
  Test: origins (40 cases, seats vs g.sc 0.0000 m), contract (variant, atOf, sig, hx, sound.fn), slow-merge run.
  On a58e6ee's devices.js 10 FAIL; now ALL OK 2.1-3.3 s, heap 224.1 B.
- 03:41 finding 4 test world, commit 0d3d5ca: chunks carry light, lightAt allocates like world.js; old devices.js
  334.6 B/frame (FAIL), new 224.1.
- 03:49 findings 5, 8 FIXED, commit 2b322dd: canopy CAN_C y -3.08 (rim -2.512, >= 0.2 m over her -2.737); rock blends
  own sway -> her turn by lie progress, 30/s once down; pad gives 4.5 cm during the tip (u 0.45-0.95). New live cradle
  checks (24 women): rest >= 11.7 mm, lie-down >= 6.0 mm, rim; UNDER05 removed; vertex check parenthesised.
  Mutations: old canopy -> 2 FAIL; old rock/no give -> lie-down -28.4 mm FAIL.
  NOTE: a lie-down transient (not in the verdict) found by the live test: up to 3.3 cm into the bed while she tips.
TODO: doc_delta (findings 6, 9, deviations), gallery pictures (memory, cradle) in the browser, suites, owncheck,
merge factory (moved: WP-17/docs), report.md, repair_report.json.
- 03:50 gallery (hrun browser, gallery18.mjs --kinds memory,cradle,dynamo -> out/wp18/repair/gallery, no browser
  errors): memory.png - the stalk climbs behind her head and arches high to the knuckle, three arms (front, two back)
  to the halo round her crown, the cloud above; empty, the halo hangs level at 2.04 m under the knuckle. cradle.png -
  open cradle, she lies curled on the padded bed in full view, the canopy high over the head end on two thin posts,
  sides open. dynamo.png - unchanged. All read.
- 03:51 merged factory (now incl. WP-15, WP-10b art pass, WP-17b, docs), commit 0bece4f (signed, message amended to
  name what came in). 03:52 trimmed the costly-merge run (one device a kind), commit 8577a03.
- Suites on the merged tree: factory_client ALL OK (one loaded run 7.7 s; a later loaded run FAILED frame() timing
  memory 0.068/organ 0.062 ms under load 4.4 - rerun when quiet), devices, words, biomech, people --no-browser,
  ufo_client, panel_client, hud --no-browser, registry: rc 0; shaders (browser) ALL OK 31 programs. owncheck CLEAN (8).
- Verifier's own probes on the repaired code: p2b 0 frames inside (worst -0.58 px), p2d 0, p6 withG == noG (box
  46.65-54.35), p3 (adapted to kind:variant keys) variants keyed/merged/batched apart + atOf mid z 340.5 dist 2,
  p1s (world.js-like light) 224.1 B/frame (was 303), p7b bed >= 11 mm (its rim constant is the old -2.772; the canopy
  rim is now -2.512 by cradleCanopy()).
- 04:01 factory moved again (WP-19 merged, 29d15fa): merged into fp/wp18, commit 3bf8f86 (signed). factory_client ALL
  OK on it (people run with poses v2: memory 0/21, nearest -0.51 px; cradle rest 11.7 mm, lie-down 7.0 mm). Light
  suites rc 0 except test_hollow_standins.py (WP-19's): 1 check (L 'tiles': hub.kindDef('frame') expected null) - fails
  identically with a58e6ee's devices.js: the kindDef export vs WP-19's pre-WP-18 assumption; doc_delta note 13.
- 04:15 on the final merged tree 3bf8f86: test_hollow_people.py full 0 failures, test_hollow_shaders.py ALL OK (31),
  owncheck CLEAN (8), every commit factory..HEAD signed, factory 29d15fa an ancestor. repair_report.json written.
  DONE.
