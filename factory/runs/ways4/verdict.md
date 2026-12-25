# WAYS4 verdict: FAIL

Checked at 0abaf934. One cause stands behind all three bugs: suite and gallery use a made-up empty hall, where only rack stations have machines. Real stations stand at walls and catwalks and on belts, throats and ropes. The real plans came from the earlier verifier's scratch merge with fp/ways1, 2 and 3; none of those three is in factory-next yet, so in the game these faults show once ways1 is merged. In my plan probes the devices' frames were rebuilt from the plan by the rule of devices.geometry, not read from a running server. Not checked: a running game with a live server, sound by ear, ways3's racks in the browser. Probes: runs/ways4/verify/ (walls.mjs and real_arms.mjs read plans from scratchpad ways4-v/plans; copies are in verify/). Pictures: out/ways4/verify3 (branch as it is) and out/ways4/verify3/h192 (scratch copy with H = 192 and the finished models).

## Findings
1. **bug**: The arms do not know the hall: they are planned only against the machine's pick boxes, its person and the racks, never against the world's solid cells. On the real plans every Loom's arm hangs inside the wall behind the loom, at rest and in every move, and the Orrery arms stand through the catwalk's deck and railing.
   - Evidence: verify/walls.mjs + walls.py (the branch's planArm/stepArm on the plans of the server's planner, fp/ways1 3ccfa730, small/medium/large). All 3/4/6 looms: about 6700 of 10800 sampled points in solid blocks. loom:1 medium: wall face z -19.0; elbow in the wall in 395 of 400 steps (up to 0.75 m deep), claw in it in 361; at rest elbow [13.36,-29.4,-19.52], claw [13.46,-31.23,-19.09]; the way to the tray (via z -2.05 of the model) lies 0.55 m inside the wall. Same with the finished models laid over. factory-next's own planner has the same wall two cells behind each loom tray. orrery:2-4 medium: about 3800 points in hollow_bars/hollow_deck of the catwalk at x 66; orrery:3 in 360 of 400 steps, also at rest. bellows:1 small 2778 points. The suite and the four film strips use an empty box hall with the rail in front of the loom; the plan has it behind (z +1), so neither can see this.
   - Fix: Give planSteps a test of solid cells (hub.game.world.get + reg.blocks[].solid, as _vault does; the machine's own cells and unloaded chunks excepted) and count links, hand and load in rock like a person's space: refuse, try other poles, via points, REST places and builds. The Loom needs a via over the tray's open side (z about -1.4, straight up) instead of -2.05; the Orrery a root on the machine's side of the catwalk, or a hook. Add a check with the real wall and catwalk cells of a loom and an orrery station.
2. **bug**: The arms hang and fetch everything 1.15 m under the line, whatever the way is. On raised belts and small throats that is empty air: the piece is let go there and appears in the same moment on the belt above, or inside the closed tube. On bucket ropes every flask or cell becomes two rough lumps of rubble.
   - Evidence: ways_arms.js HANG_Y = -1.15 for all; _armAt never passes W.m. verify/real_arms.mjs: on the medium plan spinneret:1-3 stand at belt d2.bobbins, palate:1-2 at small throats, thorn:1,3, bellows:1-5 and cocoon:1-5 at ropes, all 'hangs -1.15 under the line' (fixture_medium.json of 13:00 Dec 23 already had them). verify/belt_hang.mjs in the running part: let go at y 8.15, the goods then drawn at y 9.65 on a belt (1.53 m away) and at 9.30 in a throat (1.20 m). _offer takes supplies from the same empty place. Ropes: _riders draws _lump(res) twice for each piece, whatever it is; d2.combs carries serum, d2.lower lumen and ichor.
   - Fix: Give planArm the way's mode and take the hanging point from it: over the belt (line +0.35, reached from above), at a throat's mouth (a port or collar drawn at the station, the canister entering it), at the bucket's rim on a rope (with its sag). Draw flasks and cases as themselves in buckets; lumps only for salt, resin and geodes. Test one station of each mode: let-go point and drawn goods within 0.15 m.
3. **bug**: The bucket ropes with a machine's crown station run empty and pour rubble at the machine. The Coil Hall's rope, the one the brief names, never shows any salt in medium and large hives; every bucket tips over at the dynamo's station all the same, and at the Stepmill crowns and tools rain down as lumps.
   - Evidence: _tip treats every 'drop' station as the place where all buckets are emptied, whatever its res and dev, and F[8] stays 0 until a 'load' station; these ropes have none. verify/empty_rope.mjs at full stock: d3.coil.rope 0 of 29 loaded buckets drawn with goods, d3.mill 1 of 9 (without their stations 29 of 29 and 9 of 9). verify/tip.mjs: lumps falling under dynamo:1 in 384 of 1800 frames and under stepmill:1 in 305, down to y 36.45. Both stations drop only 'crowns', and ways_arms.js NONE says a crown is set by a Wright and that no limb ever brings one near a head.
   - Fix: Tip and empty only at a drop station without dev (a gullet or bin) whose res is empty or holds what this bucket carries; a machine's drop station changes nothing on a rope but what an arm takes. With no such station the buckets stay loaded by the slot rule. What falls has the bucket's own goods, not W.res[0]. Test with the stations of d3.coil.rope and d3.mill.
4. **minor**: tools/ways_scenes_movers.mjs still writes its stand-in chunks 128 high, against the binding note 'the world is 192 high, never write 128'. On this tip the gallery shows no machines, Loom and Palate have no arm, and it exits 0. Not met in the game, but the repairer needs it for the final pictures: fix it first.
   - Evidence: Browser run at 0abaf934: report.json setup.kinds [false x4], arms 2 and 4 {none: true}. With H = 192 in a scratch copy: kinds [true x4], four arms.
   - Fix: Take WORLD_H from /js/shapes.js; exit 1 when a machine of the scene or its arm is missing. Put the loom's rail and wall as the plan has them.
5. **minor**: Over the triangle budget on the real plans: a deck's fixed work is one mesh, so all of deck 3 is drawn from everywhere.
   - Evidence: verify/tris.mjs, without arms and pumps: deck 3 medium 65 098, large 68 334 in the fullest view (48 000 and 50 300 of them fixed); budget 60 000 with everything.
   - Fix: Merge the fixed work per hall instead of per deck and show a hall's mesh by box and distance, within the 8 draws; or thin the far detail.
6. **minor**: Two machines' stations on small throats get no arm: mindseye:1 in every size and inmost:1 in all three. The report says every station has one.
   - Evidence: verify/why.mjs: the line is 8.4 m (mindseye) and 7.6-8.0 m (inmost) from the tray. Partly ways1's choice of place.
   - Fix: With the throat port of finding 2 a short feed tube from the tray to the station; else name both in the report and ask ways1 for nearer stations.
7. **minor**: The Drone's back-rack floats behind the back: no strap, yoke or hook holds it.
   - Evidence: out/ways4/verify3/h192/pack.png
   - Fix: Two straps over the shoulders from the limb pool.
8. **minor**: conduits.js: the new block stands between pathAt's comment and pathAt, so the comment now seems to describe pumpSites.
   - Evidence: git diff factory-next...fp/ways4 -- web/js/hollow/conduits.js
   - Fix: Move pumpSites above that comment.

## Tests
- test_hollow_movers_client.py (timed): PASS
- the movers' .mjs suite with the finished kinds and poses laid over (without the kindspec rows): PASS
- words, lines, devices, factory_client, registry, shaders, biomech, seams, decks: PASS
- test_hollow_chores.py: 2 FAIL, the same 2 on factory-next 3076f61c: not this package's
- ways_scenes_movers.mjs in the browser: exit 0, but no machines and 2 of 4 arms (minor 4); with H = 192 in a scratch copy: 4 machines, 4 arms, no errors
- probes on the server's real plans: walls, belt_hang, empty_rope, tip: FAIL: findings 1-3
- probe tris (budget on real plans): over budget on deck 3: minor 5

## Checked and right
- All 12 commits on factory-next..fp/ways4 carry a signature; owncheck CLEAN (9 files); no .pyc, no model names in the code
- An arm never enters the space of the person in its own machine (suite, stubs and the finished models laid over), nor that of anybody in a neighbouring machine on the three real plans
- Rides booked by a copy of ways2's slot rule: 96 of 96 on the named slot at 0.35 m/s, 93 of 96 at 1.2 m/s, the other three on a later rack; none lost
- Path, slot rule, resync, halt, sag without power, flinch at 1.2 m, junk, dispose, no allocation, script time
- The finished kinds' own out/in points win over the table; with 24 finished kinds and poses laid over, the suite passes
- Content rules v2: nothing found in names, texts or pictures; crowns have no arm; carried 'hands' and 'mimic' are closed cases
