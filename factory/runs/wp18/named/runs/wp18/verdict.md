# WP-18 Renderer manager v2 (CLIENT, I-C) - verdict: FAIL

Verifier round after the owner's pause (2026-12-19), fresh detached worktree .claude/worktrees/v-wp18 at fp/wp18
a58e6ee (base factory 5cd005b; builder's merge of factory at f0d08aa). Runs as wp18-v through hrun. Probes and their
scripts: runs/wp18/verify/ (probe_harness.py reuses the test's own Node tree; p2b/p2c/p2d/p2e/p7/p7b use person.js's
HumanModel posed by poses.js as test_hollow_people's device part does). Work log: verify/verdict_worklog.md.

The manager itself is solid: every acceptance suite passes and reproduces the builder's numbers exactly, junk never
throws or leaves a NaN, tiers/hysteresis/beacons/batches/builds/sounds/Looks behave as designed. It fails on the two
routed residues' edges, on the N-5b origin contract against WP-20's real tile, and on the KIND v2 contract's variant and
atOf, which later device packages cannot add without editing devices.js.

## Findings (most severe first)

1. BUG - Memory Loom: the halo still passes through tall women's heads, and the fixed stalk grazes the tallest.
   Evidence (verify/p2b_halo_real.py, p2_halo.mjs, p2d_memory_solids.py, p2e_memory_who.py; real HumanModel, the
   people test's head-box criterion): when she is put into a loom that is already built (the usual case in play) the
   halo eases from its rest place (HALO_C 1.62 m, r 0.30) into her head box: 1.72 m 3-4 frames 0.35 px; 1.80 m 5 frames
   1.05 px; 1.85 m 6-7 frames 1.48 px; 1.92 m 8 frames (0.27 s at 30 fps) 1.8-1.9 px (~11 cm) - beyond
   test_hollow_people's 0.6 px graze tolerance for 2-4 frames from 1.80 m. Settled, the halo clears every height, but
   the fixed bone stalk over her head and the chitin knuckle (1.93-1.98 m) sit inside the top-back corner of a 1.92 m
   woman's head every frame: 0.67 px relive, 0.61 engaged (0.26 px at 1.85 m). The factory client test checks only the
   halo mesh, settled, with the occupant present from the first frame (ea = 1 snaps it); the people test only 1.50/1.67 m.
   Fix: give the halo a rest place that clears every seated head (above the tallest hair top, r >= 0.42 m) or ease
   radius-first / from above so it never descends through her; raise or reroute the stalk and knuckle clear of a 1.92 m
   head (or place them from her head like the ring); add put-in-after-build and every-solid-part cases (1.50-1.92 m) to
   the test.

2. BUG - N-5b origins: the v1 dynamo is drawn 3 m too low as soon as WP-20's tile g arrives.
   Evidence (verify/p6_ax.mjs; fp/wp13's Devices.geometry run in its worktree): WP-20 sends the v1 dynamo
   g = {sc: [[-0.9,-3,0,0],[0,-3,0,0],[0.9,-3,0,0]], ax: [0,-3,0]} (integration 3.8: the centroid of sc for a kind of
   many places). devices.js _place applies ax to the model origin, but the dynamo's model is authored at the anchor:
   box y 43.65-51.35 instead of 46.65-54.35 (anchor 50); its model seats at y 44 while the walkers stand at 47
   (body_at, g.sc). No test feeds a tile g. Fix: author the dynamo about the walkers' centroid (parts, at, seats, pick,
   beacons moved by +3 m) or give the 14 kinds a declared origin the manager subtracts (or agree with WP-20 to omit ax
   for them); test every kind with the g WP-20's geometry() produces (sc from body_at, ax by 3.8's rule).

3. BUG - KIND v2 contract (CLIENT 3.1) incomplete: atOf and variant do not work.
   Evidence (verify/p3_contract.mjs): atOf(dev, out) is never called - dev.mid, the distance, tier, sound and onFx
   routing always use K.at (a landmark whose atOf says z+40.5 measured from z+0.5). variant(dev) is read by _bkey in
   _track, before _fromTile sets dev.g, and never again (only on a deck change): devices with g.seg 0 and 2 all keyed
   'batchy:0|0' in one batch; and _mergeKind calls K.parts(q) with no variant, so a variant kind can only ever have one
   geometry (_kg/_static/_applyStatics/_batch/_warm all key by kind). The palate (segments), censer, carillon and lung
   (middles from tile.g) need these, and device packages may not edit devices.js. (Also: D.sig, 3.3 step 1, is
   declared and never written.) Fix: call K.atOf in _place after _fromTile; re-run _bkey when g changes; merge per
   kind:variant (K.parts(q, variant)) and key geometry, statics, batches and warm-up by dev.kv; synthetic variant and
   atOf kinds in the test.

4. MINOR - the heap acceptance (<= 256 B/frame) holds only under deviation 1, and the test world hides a real
   per-frame allocation. Evidence (verify/p1_heap.mjs, p1r/p1s): design protocol (120 warm frames, default V8)
   50 554 B/frame; the builder's warm-up with default flags 8 963; default V8 settles only after ~65 s of frames (1.27
   KB/frame at 60 s, then 144 B/frame); Looks flipped in the windows 277 B. With a world.js-like lightAt (an array and
   a key per call; chunks with light arrays, as in the game) the builder's own protocol gives 303 B/frame for 56
   devices: _validate -> _lightAt calls world.lightAt for every neighbour cell in another chunk (scales with tracked
   devices); the test's lightAt returns one constant. Fix: coordinator's decision on deviation 1 with a doc delta
   amending CLIENT 11.1 #4; read neighbour chunks' light arrays directly in _lightAt; make the test world's chunks and
   lightAt behave like world.js.

5. MINOR - Hush Cradle: the canopy's rim is below the shoulder of the tallest women. Evidence (verify/p7b_canopy.py):
   rim -2.772 m; her upper shoulder at the head end -2.734 (1.92 m), -2.847 (1.67), -2.924 (1.50). Nothing touches her
   (membrane never crossed, rim tube >= 0.16 m away, posts >= 0.11 m) and her figure stays in view, but the hood comes
   down round the shoulder of tall women; canopyGeo's comment ("never below 0.2 m over her highest point") and the
   test's herTop = -2.95 are wrong for women over ~1.5 m, so the "nothing over the bed" check stops 0.2 m short.
   Fix: raise the canopy (rim >= 0.2 m over -2.73) or justify it, and take herTop from measured women.

6. MINOR - picking (CLIENT 3.12) is unreachable: DeviceVisuals.pickDevice is called by nothing (no hub.pickDevice in
   index.js, nothing in player.js's use path, which no package owns); the seam is not in report.md or doc_delta.md.
   Fix: add the seam (hub.pickDevice(ray, 7) forwarding; player.js's use path when the block raycast hits nothing
   interactive within 6 m) and route player.js to an owner.

7. MINOR - build budget: a cold build's merge and the warm-up merge can both run in one frame (CLIENT 0.4: one static
   merge a frame, on fast frames); this._coldBuilt is set and never read. Fix: skip the warm-up merge when
   _coldBuilt (or say so as a deviation).

8. MINOR - test fidelity: the cradle's bed-under-her check compares against a frozen table (UNDER05) from an
   uncommitted scratch probe - a poses.js/person.js change (WP-19 is rewriting poses.js) cannot turn it red (live it
   agrees today: >= 9.6 mm, verify/p7_cradle_real.py); the static-vertex check exempts hero far parts by operator
   precedence (`a or b and TIER != "hero"`) and loosens the far limit to max(6000, 0.45 x static) (all within 0.4
   today: verify/p5_verts.mjs). Fix: measure the underside live from HumanModel + poses.js; parenthesise and use 6k.

9. MINOR - doc_delta gaps: the decks hook omits deckSeen (called by _batchSeen); the contract changes are not written
   down (KIND.hx never called - kinds fill dev.hx in frame; sound.fn unsupported - SOUNDING keyed by kind); the cradle
   wording seams miss dev_basic.py's free_label "Cut her down" (a hanging image, cf. audit A8) and its touches comment
   "the wet membrane". Fix: add them to doc_delta.md.

## Checked and fine
- 9/9 commits signed, attribution trailers present; owncheck --base factory CLEAN (8 files); merges cleanly into the
  factory tip 5cd005b (WP-17 and docs since the builder's merge; web/ unchanged); no .pyc; WP-10b not in factory.
- Acceptance reproduced: test_hollow_factory_client.py ALL OK 2.0 s (heap 224.1 B/frame, light 0.2034, 188 in 36
  frames, 47 merges, the same numbers); test_hollow_devices.py ALL OK; test_hollow_shaders.py ALL OK (31 programs);
  test_hollow_people.py full (browser) 0 failures; test_hud.py full (the game page loads the whole client: 77 ok, no
  console or page errors, 414 s); words, biomech, ufo_client, panel_client, hud --no-browser, registry.
- Code read in full: tiers with 2 m hysteresis each way, beacons fading in over 18 m inside `any` (no pop at L1/L2),
  KindBatch O(1) swap-remove and doubling, BATCH_MIN, builds nearest first <= 6 / 3 ms / cold first, freeing 3 s / 20 s,
  sound 3 + 2 landmarks in fixed arrays, onFx to the nearest kind within 4 m, LOOKS_COMMON names and defaults equal to
  panel.py's, lodScale with a 17.6-22 ms band; aggregators list the 33 by deck; kinds_common's helpers and stubKind.
- Junk (tiles, states, Looks, API arguments, proto keys): no throw, no error, no NaN (verify/p4_junk.mjs, p4b_nan.mjs).
- Budgets: every kind's base and far part within 0.4; near/far draws and triangles within class.
- Audit A3 cradle: an open cradle - membrane only in the canopy over the head end, sides open, her whole figure seen
  (gallery2/cradle.png read), the bed under every woman 1.50-1.92 m (live: >= 9.6 mm), its modes kept (rock, 0.22 Hz
  swell, vapour).
- Berth seat deviation matches dev_basic body_at; WP-19's hub (fp/wp19) uses kindDef / dev.hx / D.standins as offered.
- Content: no sexual or reproductive words, no model names in added strings; the sheets read (cradle, memory, cocoon,
  berth, contact sheets) show clothed women in neutral poses.
