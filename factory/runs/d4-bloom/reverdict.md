# d4-bloom: verdict of round 2: FAIL (branch head ea3f5572)

## Findings

1. **boundary** A player's loot or sabotage can make the bed take up to four times more out of her. Since the repair her visit ends when no glass is left, so any player act that makes room (Take a ripe flask, Wither, Chill followed by the Wright's restart) before that moment keeps the draw running to the full four hours. decisions.md 6: the player's controls never start or intensify harm. The page's 'taking a flask does not start it again' covers only the moment after the end.
   * Evidence: verify/rv2_q1.py section A, through the real panel, flasks 1,1,1,1,0.75: untouched, she loses plasma 0.0250 and hb 0.0050; after wither 0.0750 / 0.0150; after flask 0.1000 / 0.0200; after chill and a Wright's restart 0.0990 / 0.0198. With the last flask at 0.5: 0.0500 untouched, 0.1000 after either wither or flask. The invariant suites cannot see it: exposure() ignores the glass limit and reads 128.7 ml before and after the act, although the untouched visit takes about a quarter of that.
   * Fix: Fix in her record, when the collection begins, how much glass she is to fill, and bound step()'s `glass` hours by that minus what she has set, so that room made later by a player's act never lengthens her draw. Use the same limit in exposure(). Add checks with four ripe flasks and a part-grown one: plasma after wither, flask and chill + restart is not above the untouched twin's.

2. **bug** Client findings 1 and 2 are only half repaired: nothing solid is in her body now, but her head hangs in the air over the 'hollow' at every height, and a 1.50 m woman's feet do not reach the foot bar. Her body rests on the short pad under her torso alone. PERSONA tells her mind 'your head in a hollow at one end and your soles against a ridged bar at the other'. The first verdict asked for a cradle floor at the head's own back and a bar that serves all three heights.
   * Evidence: Side view /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bloom-rv2/side.png: clear air under the whole head. Measured with a copy of check_fit that also reports the head: nearest solid 10 to 16 cm away at 1.92 m (the hollow's bolsters); at 1.67 m 10 to 12 cm and at 1.50 m 4 to 5 cm, and there the nearest solid is the end of the pad at z 0.23, not the hollow. Shin and foot to the bar at 1.50 m: 8 cm; the kind's own comment says 'a small one's end 7 cm short'. check_fit does not judge the head's support, so its green body line does not show this.
   * Fix: Raise the head hollow to just under the head's back (or let it rise to her head while the place is occupied) without going deeper than 2 cm at 1.92 m, and let the bar, or the ridges on it, reach the soles at 1.50 m (body_at already shifts her by height). Measure head and soles at 1.50, 1.67 and 1.92 m.

3. **minor** The coordinator's order of 11:45 UTC (from_coordinator.md 5 and 6, LESSONS 137 and 138) is not done: the client KIND has no `out` and no `in`, and the bloom cut down into the tray is drawn nowhere. The order came after the repair's last commit; it is due in this next round.
   * Evidence: web/js/hollow/kind_bloom.js has no out/in and no use of dev.tray (grep: no 'tray'). The row's tray holds 3 bloom. A cut flask vanishes from its hook; the finished piece is seen nowhere until it is in the bank.
   * Fix: Add out and in in the model's frame, reachable from above without crossing her, and draw the tray's true number of cut flasks there, set down and lifted off one by one.

4. **minor** `wither` still takes the fullest flask instead of the one the player chooses, as a work-round for a panel fault that is repaired in the branch's own base.
   * Evidence: controls.md 4.2.5: wither has 'arg: a flask index from the offered set'. panel.py in this tree has the `chips` widget (CHIPS_MAX, W.chips) and LESSONS 129 names Bloom's wither as its user; from_coordinator.md 7 says to remove such work-rounds. dev_bloom.do_wither ignores arg; needs.md 1 still describes the old fault.
   * Fix: Give the verb ArgSpec.pick over the flasks that grow, show it as chips, wither that index, change the label and the page, and close needs.md 1.

## Checked and in order

* Ownership: owncheck CLEAN, 7 files; all 15 commits after factory-next carry a signature and the session line; branch head ea3f5572 contains factory-next edca05be
* Server 1: at 37.6 degrees and at 0.21 blood loss the draw stops, the circuit goes home, eco_units is 0, the visit ends; no verb of the panel starts it again; no tonic is given. In a normal session she never reaches 37.45
* Server 2: body + circuit is conserved across session_done for a rib ache and a chill (own checks from 0.15 loss, also out of the world). The ml still printed as vanished by the old p3.py are her body already at full volume
* Server 3: bank 0, 1, 3, 4, 5 unchanged by wither
* Server 4, 5: ichor 0: plasma 0.0005 and no cycle spent; five ripe flasks: nothing drawn; stock running out in mid-session: phase 'waiting: no ichor', her blood runs home
* Server 6, 7: the meter reads 0.35 = the flasks at any clamp; body_text true in nine states
* Server lines on the flask rewritten; none of the new texts read as a mother's feeling
* Growth starts because a Bloom is there (own check with a real plan); wth cleared by chill and take_down; damaged records heal
* One 250 s step out of the world = 250 steps of 1 s, plain, with a rib ache and with the glass running out
* All 16 mutations of the guards turn an own check red (rerun)
* Client: lines follow st.ln in the pictures (in, home, hanging dark on the rim); the seam is dark when stopped or frosted; withered coral grey; thorn drawn; prow gone; arch of close vertebrae; flasks lobed and veined
* Client budgets: 13,584 triangles of 14,000, 5 draws, far 3,532; light step 0.200; 0 bytes a frame; st.on missing runs
* Content in the pictures: clothed, supine, legs together, nobody enclosed, the unit's hand at a hook beyond her head

## Tests

| test | result |
|---|---|
| test_hollow_kind --kind bloom, FUZZ_SEED 11, 22, 33 | FAIL 2 each (173 ok, 1 skipped): U-E bloom 0 an hour; G4 breaks with a KeyError in Bed.woman. With runner_making.patch: 184 ok, 0 failed (seeds 11, 44), G4 refuses a pregnant woman by put and put_record. Both reds are the runner's |
| proof/mutations.py | PASS, every mutation caught |
| client run.py --kind bloom | PASS |
| check_fit.py, 7 modes, 3 heights | FAIL 1: soles (the tool measures downward, unfit for a lying woman). Body and skirt ok; with one mode alone it also reports about 1 cm2 of the pad in a dress at 1.50 m, too little to act on |
| check_pose.py | PASS |
| check_mind.py | PASS |
| device gallery, all sheets; variants off + frosted, withered, thorn up, lines home, lines out; side view | No browser errors; pictures read |
| test_hollow_registry | FAIL 1, base PASS: kindspec._event imports life.mind for a live row with mind events (shared code, needs 16) |
| test_hollow_growth | FAIL 10, base 9: 'a non-live kind is never grown' is new, plus one wall-clock line each |
| test_hollow_creative | FAIL 2, base PASS (needs 18: the suite finds no held woman with a sabotage on her panel). Cause not traced by me |
| test_hollow_chores | FAIL 2, base PASS: section K assumes no kind has service rows (needs 9) |
| test_hollow_safety | FAIL 4, base 3: 'each refusal is counted' is new; devices.REFUSED does stop at 500 words, the link is not traced |
| test_hollow_factory_client | FAIL 1, base PASS: HOLD_KINDS reads poses.js alone (needs 8) |
| test_hollow_cantor2 | FAIL 4, base 3: the purity line is new, same import as registry; the 3 timing lines are red on the base too; not rerun timed |
| test_hollow_controls_fuzz --kinds bloom | FAIL 4: three I-PREFIX lines with no harm found ([]), S4 (economy has no _fail) |
| test_hollow_panel_kind --kind bloom | FAIL 8 (the log counts 9 with the summary): five verbs never offered to a woman who comes for a tonic, three I-PREFIX lines. I did not rerun the repairer's panel_gate_donors.py |
| test_hollow_panel | one timing line red (tk_orrery 0.351 ms of 0.3), PASS on the rerun |
| test_hollow_lines, _words, _devices, _economy, _minds2 | PASS |
| own probes verify/rv2_q1.py, rv2_q2.py and the first verdict's p1, p2, p3, p5, p8, server | the findings above |

## Notes

21 of the first verdict's 23 findings hold as repaired or are settled as shared-suite faults; the body-fit pair does not, and the glass stop added by the repair opens a boundary fault. The reds that come with live=True sit in shared suites or shared code by their messages, needs.md 8, 9, 14-19 route them; I confirmed the runner's two by the patched run and the registry/cantor2 import by reading kindspec._event, the others only by comparing with the base.

Nits, no change asked: a record whose `mode` is an unknown word keeps the circuit in the lines until she leaves (then it is returned); after the rib ache the circuit is home in one step, not in 15 s.

Not covered: castes2, captive_mind, people gallery and shaders suites not rerun; the Machine, Hive, Tamper and Looks tabs have no picture (the gallery shows Held); a broken bed, a real hall and the sound were not seen or heard; --world is not an option of the runner here. My three throw-away worktrees are removed. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bloom-rv2/
