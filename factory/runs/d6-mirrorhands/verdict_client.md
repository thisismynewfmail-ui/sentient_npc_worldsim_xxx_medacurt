# d6-mirrorhands, browser side and pictures: FAIL

1. **boundary.** The sleeves' bone and glass cut into her upper torso and her face on every trade except weaving. The builder's fit gate only ever ran trade 0 with true hands, so its 'nothing deeper than 2 cm' does not hold for the machine as it is used.
   - Evidence: check_fit with demo sk 1..5, fd 1 and 0.2 (runs/d6-mirrorhands/verify/fit_sk.sh, log runs/d6-mirrorhands-v/logs/114253_23758_bash.log): all 10 runs FAIL. Torso at chest height: 4.1 cm at (-0.09, 1.25, -0.25), 1.92 m broad, 'work', kneading, fd 0.2; 3.8 cm, 1.80 m broad, carving, struggle. Head: 3.5 cm, 1.67 m slim, 'work', stitching, fd 1; 4.0 cm, 1.92 m dress, slump, stitching. The gallery and check_fit only use demo.st sk 0 and st2 at rest.
   - Fix: In pose_mirrorhands.js keep her hands farther from her chest: add the trades' own z travel (rz up to +0.09 in carving, +0.05 in strings, lz +0.045 when false) to the margin taken from chestD, and carry her head less far forward and down in stitching, strings and slump. In kind_mirrorhands.js shorten the mouth (its ring stands 0.09 behind the grip) or open the ring on the side toward her. Then run check_fit for all six trades, fd 1 and 0.2, at 1.50, 1.67, 1.80 and 1.92 m, and put that loop in tests/kinds/mirrorhands.py.
2. **bug.** The two sleeves pass through each other. Her forearms converge, the sleeves run 0.5 m on past her grips, and bone, glass and threads interpenetrate in front of her in ordinary work.
   - Evidence: runs/d6-mirrorhands/verify/probe.py: in 'work' the neck of the left sleeve is often right of the right one (x 0.18/-0.19 at 1.80 m broad, kneading; 0.12/-0.09 at 1.67 m slim, stitching) and the two bones come within 0.1 to 0.6 cm. Seen in out/d6-mirrorhands-v/p4/mirrorhands.png cells 2 and 3: crossed like an X, one ferrule on top of the other.
   - Fix: Keep the necks apart: turn her elbows in so the forearms run parallel (HAND[3] from 0.16 toward 0, HOME.x wider), and in sleeves() let the glass beyond her fingertips bend outward or end sooner (NECK about 0.32), with a floor of 0.12 m between the two necks. Assert that floor over all trades, heights and modes in the kind's own checks.
3. **bug.** The sleeves go into her thighs when she is sad or tired.
   - Evidence: check_fit with the builder's own trade and modes at 1.50, 1.58, 1.67, 1.80 and 1.92 m: FAIL, bone 4.9 cm and glass 3.3 cm into the thigh, 1.80 m broad, despair (log 113532_18399_check_fit.log). Up to 6.5 cm when carving with fd 0.2. The builder tested only 1.50, 1.67 and 1.92 m.
   - Fix: Do not lower the hands with weariness when the thighs are thick: take `low` and the '- 0.02 * sa' from the clearance over her thigh (B's leg depth) instead of from C.S > 0.057, and tip the sleeve's far end up as she tires.
4. **bug.** The tendons that should carry the sleeves end in mid-air beside them, in work and at rest.
   - Evidence: Distance from each tendon's end to the nearest cuff bone (verify/probe.py): the mouth tendon 1.9 to 10.1 cm off, the waist tendon 2.0 to 7.8 cm off, in every trade, mode and height. Clearly visible as dark rods with free ends in p2 (1.80 broad, 1.92 panic), p4 cells 4 to 6 and out/d6-mirrorhands-v/crop2.png. LESSON 61: nothing ends in the open.
   - Fix: The end is computed with a world-up offset (kind_mirrorhands.js, frame step 4: a.x + SIDE*0.06, a.y + 0.15*fit). Compute it in the sleeve's own frame: put a point that lies on the mouth ring (after boxed()) and one on the waist ring through that sleeve's matrix, and grow a small tendonWrap or bone eye on the cuff there.
5. **bug.** Without power the drawn machine does not stop by its own rule. dev.pwK never falls under about 0.2, so the test `pw > 0.12` is always true: the sleeves stay on, the pose goes on working and the reel goes on turning. Near, the server's wk 0 hides it; a stand-in or anyone drawn without a hold keeps weaving.
   - Evidence: verify/probe.py at pw 0 without wk: pwK 0.203, busy true, hx.sk 0, the reel turns 0.27 rad in one second. Switched off: busy false, sk -1, 0 rad. The client gate's pw 0 check runs the machine empty, so it cannot see this. LESSON 103.
   - Fix: Use dev.pw: v.busy = on && some && !st.rest && !st.fault && dev.pw > 0.12 && !(h && h.wk === 0), and multiply s.spin's target by `run`. Add an occupied pw 0 check without wk.
6. **bug.** She floats over the stool: there is daylight between her and the cushion.
   - Evidence: The cushion's top is at y 0.61; the lowest point of her pelvis and thighs is at 0.634, 0.628 and 0.621 for 1.50, 1.67 and 1.92 m. Seen in out/d6-mirrorhands-v/p4 'seat gap' and p1 'stool and footrest'. The grey anchor block hides it only until the framework stops drawing that block.
   - Fix: Raise the cushion's top to 0.65 to 0.66 (seatGeo h 0.6 to about 0.645, the waist mantle with it) so that she presses into it, and check again that the soles and a long skirt still pass.
7. **bug.** The empty machine's head gauge reads Fidelity 0.00 BAD, as if somebody worked falsely.
   - Evidence: out/d6-mirrorhands-v/all/panel_mirrorhands_empty.png. dev_mirrorhands.vals: "fid": fid if occ else 0.0. The other gauges show a dash.
   - Fix: Give the gauge None with nobody held (keep a separate number for show_hairs, show_flow and _word) so that it shows a dash.
8. **minor.** The look is not yet at the owner's bar. The glass, the machine's signature, hardly reads: the sleeves look like bent bone cages. Six stool ribs are plain smooth sticks with hard knees and sawn-off tops stuck on the waist. The horns are bare smooth poles without joints or grain. The ferrules end in open sawn pipe mouths, which stand free and tipped up at rest. The turns on the reel are a few ribbons hovering around a thin black axle with air between.
   - Evidence: out/d6-mirrorhands-v/p1 cells 1, 2, 6 and 9; p2 'rest' cells; p4 cells 1 to 3 and 9; crop2.png.
   - Fix: Raise the glass's alpha to about 0.25 to 0.3 at the edges and add two or three thick ribbed glass rings so it reads as blown glass. Root the stool ribs in the mantle with boneKnot or rootFlare, give them more segments and a keel. Give the horns vertebral knuckles and a hooked tip. Close each ferrule with a claw collar the thread leaves through. Let a dark core swell with `rec` under the bright strands. About 450 triangles are free, so take the rest from the cuffs' and claw wheels' hidden sides.
9. **minor.** The panel says LOAD ON HER 1.00 AT THE LIMIT, in red, for a healthy woman in ordinary work with strain 0.00 to 0.05 of 0.40.
   - Evidence: out/d6-mirrorhands-v/all/panel_mirrorhands.png and tabs/all.png (Held). It comes from panel_math's formula for this kind (rate 1.0 = full scale), not from the builder's code, and needs.md does not mention it.
   - Fix: Write it into needs.md for the owner of panel_math: the load at rate 1.0 should sit in the middle of the scale (rate / 2, the input's own maximum) or follow strain over its stop.
10. **minor.** Small panel faults: the spool's line is cut off ('a Wright will crank it into the loo...'); Hive, Lines shows the raw key 'hands' with no level; Hands and forearms says 'knit 100%' four times, which is about bones and not about her ache.
   - Evidence: out/d6-mirrorhands-v/tabs/all.png, Machine, Hive and Held tabs, from a stand-in hive run for 2.5 game hours.
   - Fix: Shorten the spool's line ('for the looms'); feed the forearm drawing's caption with the ache, or use a widget that has one; ask for a label for the line 'hands' in needs.md.

## Checked, right
- Ownership: owncheck CLEAN, 7 files; all 13 commits signed
- Pose: seated, neutral, legs together, dressed, dry, adult; the four people-gallery rows read; check_pose passes for sk -1..5 with fd 0.2 and 1
- Nothing stands through a long skirt or dress; both soles within 4.5 cm at five heights
- Budgets: 7 draws and 13,546 triangles near, 2 draws and 3,118 triangles far, 0 bytes a frame, frame() 0.009 ms, largest light step 0.19
- Sleeve glow changes the threads and the reel (red and default compared); a scrambled reel greys and hangs loose; a full reel is thicker than a bare one
- Unit's hands: the Wright stands at the crank behind her, clear of her
- Content of the pictures: no gore, no wet look, no sac or pod, no skull or face in the machinery. From the front the harp reads as an open rib cage under the reel
- All five panel tabs read as pictures: release in two steps, care, sabotage and loot reachable

## Runs
- test_hollow_kind --kind mirrorhands: pass: 134 ok, 0 failed, 2 skipped
- test_hollow_panel_kind --kind mirrorhands: 1 FAIL under load (held tab 0.318 ms against a 0.3 ms limit); a second run in the same log folder passed
- test_hollow_people --no-browser, shaders, factory_client (timed): pass
- devkit check_pose: pass
- devkit client check: pass; its power check runs the machine empty
- devkit check_fit, trade 0, nine modes, five heights: FAIL: bone 4.9 cm into the thigh, 1.80 m broad, despair
- devkit check_fit, trades 1 to 5, fd 1 and 0.2, four modes, four heights: FAIL in all 10 runs
- devices gallery, all sheets; people gallery, holds and standins: ran clean, gates pass; mirrorhands sheets read, stand-in read in the device sheet only
- own probe pictures: 36 views without the anchor block, five panel tabs: read; they show the findings above

## Notes
The trade fit runs and the probe pictures used a scratch copy of the tree with only the demo state, her hold and the gallery changed; the kind's code was the branch's. Those pictures leave out the anchor block. No real game session was run, sound was judged from code only, and the stand-ins sheet was not read. The passing second panel run was not started by me; it is probably the other verifier's, in the same log folder. The spool's icon is a flat magenta blob in the panel gallery; sprites.js has a drawing for it, so this may be the gallery only, and I did not check it in the game. The builder's reports of passing fit are true for what was run, but that was one trade of six.
