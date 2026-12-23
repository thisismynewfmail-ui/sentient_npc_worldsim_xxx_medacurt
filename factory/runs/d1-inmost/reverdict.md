# Re-verdict (round 2) of WP-D1.1 `inmost` at adbe25ba: FAIL

## Findings
1. **bug** First verdict's server finding 2 is only partly fixed. When the vital floor's hard mark takes her out while the Cantor's order for her stands, and a recovery device is free, the Heart still treats it as an arranged handover: no stop, no stumble, flow 0.25. ECONOMY 5.7 names 'the floor's hard mark' as a stop, the first verdict listed 'floor', and the page says 'Taken out by anyone or anything else, also while a Keeper is on the way to her: the heart stops'. This is a likely path, because the floor's own soft ask is one of the things that makes the Cantor order her out (cantor.py move_all's comment).
   - Evidence: verify2/pf2.py (blood loss held at 0.40, 0.42 and 0.44 through the normal tick, a cradle free): without an order fx ['stop'], stumble set, flow target 0.1; with the order flag set fx ['handover'], stumble None, flow target 0.25. She is in the cradle both times. I set the flag by hand, as cantor.move_all does. Cause: devices._let_out moves her with self.transfer(), so on_free gets how == 'transfer', the same word a Keeper's carrying uses. The kind's check passes because its way 'floor' lets her out through release(n, 'floor') with no recovery device in the bed.
   - Fix: In on_free take the handover branch only when it is not the floor's move: _let_out stamps n.hollow_floor = (now, kind, vital, lethal) just before transfer(), so refuse the branch when that stamp is this kind's and of this moment (a Keeper's transfer also carries by = its id, the floor's has by None; check the out-of-world path before relying on `by`). Add to the kind's check a bed with others=('cradle',), the order set and blood_loss 0.42, expecting ['stop'] and a stumble.
2. **minor** The repair changed the Heart's production rule away from the binding design to turn the generic runner green. The design gives lumen +0.125 x flow a game hour; the code now gives 0.125 x min(1, flow / 0.8), up to a quarter more, and the kind's own check was rewritten to the new rule. The first verdict had judged that runner red to be the runner's, not the kind's. report.md lists it as a deviation, but needs.md does not ask anyone to decide it.
   - Evidence: integration.md:745 'lumen (+0.125 x flow a gh)'; economy_minds.md:213 and :857 say the same. dev_inmost.py CELL_FLOW = 0.8, used in work() and eco_units(); commit 817ecd74. With CELL_FLOW set to 1.0 (the design's rule) the runner gives U-E 'lumen: 0.0988 a game hour ... off by -21.0 %' and the kind's two rewritten checks fail.
   - Fix: Either restore 0.125 x flow and its check, and put the runner's U-E expectation for a flow-scaled make into needs.md, or get the coordinator's written approval of the 0.8 knee and have the design rows amended. Do not leave code and design disagreeing.
3. **minor** The picture gate (definition of done 9; the first verdict's last client finding) is still open while live=True.
   - Evidence: out/d1-inmost/repair/review.md: every box is still '[ ]', and the repairer says so. Its notes also say that there is no picture of the Wright at the console in place: the gallery passes no g.ax, so its chore cell shows the Wright at the heart's apex on the floor. The panel's Machine, Hive and Looks tabs were not drawn again after the repair.
   - Fix: Render the chore cell with KIND.demo.g and the three tabs with live values, have an authorised reader tick or answer each box, or set live back to False until then. My own reading of the sheets found no content fault (checked_ok).

## Checked and right
- Boundary (coordinator_look 1): the red cavity and oval opening are gone. She sits on a couch on a bone bracket before an angular bone valve, whole body in front of the wall in the repairer's side, front and below views in hall cells; dark rigid wall and chordae behind; leaves folded back; words of panel, page, persona and lines follow
- Content of the sheets and panels I read: clothed adult, neutral reclined seat, two wrist cuffs, dry cloth, no gore, unit points on the console only
- Warm dial: lowers fear and stress, never raises them (0.05->0.020, 0.3->0.122, 0.8->0.325 in 300 feel() calls); twins 0.0864 against 0.1575 after 200 s
- Player, rescuer, dark, broken and bound with the order set: stop, stumble; the player's cut +0.65 alarm; mutation of the guard fails the check
- Eased woman: fear 0.85 and 131 beats read as they are, idle flow; worn out: flow 0.251, no cells; both proved by mutation
- Hold: 0 of 800 samples at alarm 0 and 0.2, 498 of 800 from alarm 0.4
- One long step against many: the old probe agrees; 60 random mixes of halt, bled or open main, keeper, wright, gel, empty and handover at 1, 3 and one-a-second steps: none off by more than 0.012
- Keep chore: castes2 --unit green at the branch head with fp/wp23 merged in scratch, seeds 5 and 77
- Damaged record: 0 crashes; false cause and signed facing: fixed, both proved by mutation; the two page sentences corrected
- Roots: every vessel, stay and bracket end has a solid cell above it and free space below in small, medium and large hives, choir and harvest
- Arteries, own ray test: 481 rings, 0 clear of the muscle, 43 under it (branch ends); at full squeeze 0 clear and 0 under
- One clock for sound and sight, scaled by cfg.beat (read, not heard); 0.0 bytes a frame, scene 194.8 of 256; temper shown by hackles, artery hue and lamp
- Keel, frame, bands, froth and clad console: seen in the pictures; labels short; every note at most 150 characters
- All commits on the branch over factory-next signed with the attribution lines; owncheck CLEAN, 7 files

## Tests
- test_hollow_kind --kind inmost, seeds 11 and 90210: PASS
- test_hollow_panel, minds2 --no-world, lines, words, captive_mind --no-world, chores, economy, saves, creative (one run): PASS
- test_hollow_registry: FAIL 1: purity, kindspec._event imports life.mind for a row with mind events; PASS on factory-next. Shared code (needs.md 1)
- test_hollow_cantor2 --kind inmost: FAIL: the same purity check; PASS on factory-next
- test_hollow_controls_fuzz --kind inmost: FAIL 1: S4 calls ECO._fail, which does not exist; the same error on factory-next. So I-CARE's S4 did not run
- test_hollow_safety: FAIL 3, the same 3 on factory-next
- test_hollow_castes2 --kind inmost --unit (fp/wp23 merged in scratch), seeds 5 and 77: PASS
- test_hollow_factory_client, people, devices, standins; shaders --kinds inmost: PASS
- devkit client/run.py --tree: ALL OK, 29,951 of 30,000 triangles
- devkit check_pose.py, check_mind.py: PASS
- devkit check_fit.py: 3 default runs: 2 PASS, 1 FAIL (bone 2.0 cm into the forearm against 20 mm, 1.50 m struggling); PASS at 1.55, 1.75 and 1.85 m in other modes
- device gallery, all sheets; people gallery: automatic gates PASS; the inmost sheet, four panel pictures and the inmost holds rows read
- mutations: ease, idle on easy, facing, flutter cause, damaged reading, handover guard: each makes the kind's own checks fail
- test_hollow_kind --world, test_hollow_floor2: NOT RUN

## Notes
Apart from the floor path and the unticked review.md, I found the first verdict's findings fixed at the root. Not findings: check_fit sits exactly on its 20 mm limit at the forearm, so it can fail by chance; the arteries are whole but kink at their joints when seen close; the console's block still shows flat red faces between the ribs; triangles are 49 under the limit. The hall sheet was read from the repairer's render (I did not re-render it; the roots were checked against plan cells independently). The beat was not listened to. In the full Cantor probe no order was seen while she lay there, so the order flag in my tests is set by hand. Probes: runs/d1-inmost/verify2/ (pf.py, pf2.py, geo2.py, art.py, mut.sh); pictures: out/d1-inmost-rv2/. Nothing was committed.
