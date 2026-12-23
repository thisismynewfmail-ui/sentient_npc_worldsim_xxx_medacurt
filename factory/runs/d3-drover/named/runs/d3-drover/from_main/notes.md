# WP-D3.6 drover - builder's checklist and findings (scratch)

HANDED OVER at 09:48 UTC, Dec 23: helper machine 8 builds this package (resume_note.md, plan/cloud/machines.json). The first builder stopped here.
State: nothing committed on fp/d3-drover (f43b66c, clean), nothing written in the repository, no suite run.
Everything marked [checked] was read in the code or computed at f43b66c; [design] is my decision, open to change.

## Checklist
- [x] coordinator notes, EARLY_START, plan 2.0 + WP-D3.6, decisions, integration rows, economy rows, CONTROLS 4.1.7, CLIENT 6.7/5.3/6.0
- [x] server read: kindspec, devices, panel + panel_text + panel_math, economy, captive_mind, captive_lines, social (grouping), alloc (gates, compile), dev_cradle helpers, hollowstand, the controls fuzz's oracles, wp31r/interface.md
- [x] client read: kinds_common, kinds_fold, devices.js (KIND v2 manager, v1 dynamo), biomech.js (all generators), bmat.js to the membrane program
- [ ] client left: rest of bmat.js (makeMaterials: the material names), standins.js, poses.js, chores.js, fx.js, decks.js, the two galleries' options
- [ ] server left: alloc wants for tone, ambient (sight), alarm; CONTROLS 2-3; ECONOMY 7
- [x] design.md (09:46)
- [ ] draft/: only sentient/hollow/kspec/drover.py, from the design files, no `mind` yet. kindspec._K at f43b66c says: live=False accepted; live=True refused: kindspec drover: a live row must declare mind
- [ ] everything after that

## Geometry [checked: hive2/deck1.py hub_and_paddock; tests/data/plan_meta_small.json devices[9]; devices.js _place]
- Dome centre (30.0, 50.0), r 8, floor -14. Track cells r 3.5..4.5 (dev["path"]). Rail 1 high at r 5.5..6.5, gates at x 29..30 north and south.
- Anchor (the console) (30,-14,43) f 2, stand cell (30,-14,42), hub [30,-7,50], fp x 26..33, y -9..-6, z 46..53: the arms sweep 5..8 m over the floor, r 4. The hub hangs 7 m up.
- There is no `sc` in the record: dev_drover must have `body_at`. The fuzz's stand device has neither `path` nor `hub`: fall back to a ring round the anchor.
- g.ax = [0, 7, 7] is the hub CELL's centre; the ring's true centre is (-0.5, -0.5) m from it in world x, z. `origin: [-0.5, 7, -0.5]` puts the model's origin on the ring's floor centre.
  Yaw is -PI, so local -z = world +z: the console is at local (-0.5, 0, +6.5), the north gate at local +z, the south gate at local -z.
- Server centre = mean of the path cells' centres (30.0, 50.0).
- CONFLICT: CLIENT 6.7 draws a ring r 2.0 under a hub at y 4; the generator builds r 3.5..4.5 under a hub at y 7. Integration N-5b lets LAYOUT win.
  [design] walkers at R = 4.0, sp = w * 4.0, so w tops out at 1.1 / 4 = 0.275 rad/s. The reserved box and the beacons of CLIENT row 7 need the same correction.

## Traps
- `a` (boom angle) must be exact: one 1200 s step has to equal 1200 steps of 1 s within 0.01 (U8), and the browser extrapolates from it by `w`. Integrate in closed form; push only when w, sup, sat, jam or slip change.
- body.* and mind.* clauses of the kindspec DSL are always False out of the world, so an entry gate "body.energy >= 0.4" means the Cantor never staffs the Ring in a hive nobody is near.
- F4: the pace lever (`pace-`) must lower end_t to now + (0.9 - tone) / 0.08 gh, never raise it; `exit_t` returns the same, or held_s rises and the MONOTONE count fails the panel suite.
- Lock and pin are device steps in a slot sequence: judged with slot None, so their predicates may not look at the focused woman.
- economy.sabotage(..., "jam") sets the flags and sends no fx. `hollow_jam` has to come from the kind (dev_cradle.fx); fx.js plays it already [checked: lines 296, 562, 612]. U5 wants every fx the module names sent and played.
- The panel's own reason for a trap verb hides the CONTROLS text "Someone is cuffed to an arm." unless the verb's `when` answers first.
- exposure["energy"] must equal what the tick itself takes over min(1 gh, horizon): U-EXP compares within 10 %.
- Klines: only keys starting `drover.` (or `sight.drover`), >= 4 unique (plain, strong) pairs a key, each line <= 110 characters.
- test_hollow_economy.py:963 pins drover as tier B, makes "" and eats "torque power": tone goes into the row's `med`, never into `makes`.
- test_hollow_controls_fuzz.py takes `--kinds drover`, not `--kind`.
- longBone, ribBand, conduit, collarAt, boneClamp, boneKnot, rootFlare, tendonWrap, webbing, spineColumn, carapace, knuckles are the art pass's forms; heads, spines and roots appear only at q >= 0.7.
- SKIN moves at most 24 rigid pieces a draw (aK past 23 goes with the last): six arms of two segments (12) and six bars (6) fit in one draw.

## Numbers in one place
tone +0.08 a gh (+0.1 up to 0.7 at the bar), hope +0.02 a gh by day, exertion 0.35, r_forearm pressure 0.1; session 4 gh or tone 0.9; entry tone < 0.55, energy >= 0.4;
torque >= 0.3, power 0.002; three sitting stop the round; pace <= 1.1 m/s; clutch slips over 15 kg; unjam wright w 1.6 dur 5 unseen 2 gh; restart wright + keeper w 1.25 dur 4 unseen 3 gh.

## Anchors (file:line at f43b66c)
- Generator record: sentient/hollow/hive2/deck1.py:227 (rail and track just above it). Registry model row: tests/data/registry47_model.json /kinds/drover.
- Framework: devices.py lower_end 674, stepped 513, yaw_of 713, hive_hand 734, body_parts 826, ache 832, geometry 1780 (g.sc, g.ax).
- dev_cradle.py: fx 256, shown 266, tell 285, every 294 (rate limit). economy.py: running 587, rate 1160, level 2858, sabotage 3613, resume 3799.
- kindspec.py: waive 434..441, context 506..541, med row 1074, will 1481. alloc.py: LIGHT 169, the entry gate's waiver 2427.
- Panel maths: panel_math.py inputs 432, load 534, projection 711; panel_math.js 286, 367, 433. Monitor: panel.py MONOTONE 125, 3827.
- Client: devices.js _place 2765..2773, carriedFrame 2992; index.js carriedFrame 265; standins.js _carried 996; bmat.js uBones[24] 166; fx.js hollow_jam 562, 612.
- Tests that name drover today: test_hollow_economy.py:963, test_hollow_decks.py:237 (seen through the light well), test_hollow_factory_client.py:133 (cube, fold, hero, 6), test_hollow_panel_math.py:71,77; the fuzz's device without a layout record: test_hollow_controls_fuzz.py:193.
- Vault over the ring: 10 m high out to r 2.6, 9 m at r 4 (grid.py dome, line 157: h_wall 6, h_dome 4). The hub hangs 7 m up, so 3 m of struts.
- Lap = 2 pi x 4.0 = 25.13 m; at 0.9 m/s one lap takes 28 s, w = 0.225 rad/s.
