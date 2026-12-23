# Verdict (client): WP-D5.2 consoler - FAIL

## 1. [boundary] The Consoler's hand, wrist and forearm go through her left arm at rest. The design, page, panel and her own text all promise it is held over her hand and never touches her.

Evidence: kind_consoler.js arm(): only the palm centre is lifted over the wrist (y0 = at.y + half + 0.045); the palm, wrist (K.z + 0.8*PALM) and forearm lie level while her forearm rises toward the elbow. My settled probe (10+ s in the state, hand = 1, mode endure; runs/d5-consoler/verify/client/look2): fingers up to 7.3 cm into her forearm at 1.50 m and 12.6 cm at 1.92 m. Over the four modes probed with the hand down, the worst is 11.7 cm at 1.67 m. (resist with hand = 1 is only a brief state in play.) Visible in cu_167.png cells 1-3 and cu_192.png cells 1-3: the wrist knot and forearm run into her arm at the elbow and the fingers fan out in the air well above her real hand. During the lowering and lifting (first 1-2 s) the hand also passes through her arm.

Fix: Lay the hand along HER forearm: take elbow and wrist of m.j.elbowL, use that axis for the palm's direction and its upper face normal for UPV, put K over the back of her hand (grip end, not lowerArm-1.2) and offset wrist, palm and every finger joint by half her forearm + 3 cm along that normal. Bring the effigy's forearm in from her left and in front, elbow higher, never across her upper arm. Lower and lift along the normal. Add a check to tests/kinds or the pose's checks for clearance >= 1 cm at 1.50/1.67/1.92, four outfits, both states and the transition.

## 2. [bug] The hood arch cuts through the head and hair of tall women, and touches a 1.67 m one.

Evidence: check_fit.py: chitin | head 14-15 cm and bone | head 13-14 cm at 1.92 m (endure, resist); 3.0-4.6 cm at 1.67 m (endure, resist, struggle); chitin | upper arm up to 8.8 cm at 1.92 m. sk_tall.png cell 4 and cu_192.png cell 6 show the plates slicing the skull. The lip passes (0.24, 1.78, -0.06) and (0.4, 1.3, 0.12), directly over and beside the seat at x -0.1.

Fix: Raise her side of the lip to at least y 2.3 over x -0.6..0.4 (alcove is 3 m high) and move it behind her (z >= 0.3) or well outside x +-0.46 of the seat; re-run check_fit.py at three heights in all modes.

## 3. [bug] The 'loose cuff' passes through her thighs, torso and skirt.

Evidence: check_fit.py split by bone (EFFIGY-CUFF), settled: torso 3.3 / 6.5 / 8.8 cm and thigh 4.3 / 5.5 / 5.8+ cm at 1.50 / 1.67 / 1.92 m, broad build; long skirt front pierced over about 260-530 cm2 in endure and despair runs. Ring radius is 1.22 x half her arm + 0.35, set square to a forearm that lies in her lap.

Fix: Raise REST.r* so the wrist clears the lap by the ring's radius, or make the cuff a flat oval band that follows the forearm's section and sits 6-8 cm above the wrist, its lug on the outer side; give pose and cuff one clearance rule for skirts.

## 4. [bug] Her feet hang in the air at every height, although pose and page say they are on the bench's step; the stump's front cuts into her calves.

Evidence: pose_consoler.js line 8: 'her feet are on the bench's step'. Seat 0.64, soles 0.22/0.25/0.29 under it = y 0.42/0.39/0.35; the step's top is about y 0.17: a gap of 18-25 cm (check_fit prints 0.20 at 1.92 m; at 1.50/1.67 it finds only the stump, 5 cm above her soles). Seen in consoler.png cell 1, panel_consoler.png, cu_167.png cell 5. Stump: chitin | shin+foot 5.7 cm at 1.50 m and 3.8 cm at 1.67 m.

Fix: Raise the step to a ribbed rail with its top at y about 0.36-0.38 and z -0.45..-0.65, x +-0.2 of the seat (06_look.md: 0.24 m under the seat), with slopes for three heights. The block under her reaches as far forward as her calves, so move the SEAT forward about 0.1-0.15 m (seats, body_at, SZ/HOME and the pose's numbers together) until the covered block clears them; do not pull the cover back.

## 5. [bug] A long skirt is pierced by the bench at every height.

Evidence: check_fit.py, long skirt: chitin | side 269 / 321 / 362 cm2 and chitin | back 154 / 174 / 193 cm2 at 1.50 / 1.67 / 1.92 m; bone | side 69-80 cm2. In sk_short.png and sk_turn.png cells 5 the skirt shows through under the back panel.

Fix: Narrow the stump under her to x +-0.26 of the seat with a drop behind the calves, and lower the seat slab's edge under the skirt's fall; check_fit.py must say 0.

## 6. [bug] The anchor's plain brown stool block shows through the bench.

Evidence: panel_consoler_empty.png (enlarged in crop2.png): a flat brown slab along the whole front edge under the bone rim, with a leg beside it; also from behind in consoler.png cell 3 and in the day cell. The builder ticked the box that nothing reads as ordinary furniture. The stump's webbing starts at y 0.58, the stool is 0.625 high.

Fix: Carry the stump's hide up into the seat slab (top at y >= 0.64, front at z <= -0.38 between the rim and the hide) or lay a carapace apron over the block on front, sides and back; look again with the empty panel sheet. Do it together with the seat's move in the finding about her feet: the cover must stay in front of the block and behind her calves.

## 7. [bug] While the vital floor eases her the panel still says the machine hums and works on her, with live rates.

Evidence: panel_consoler_failing.png: 'Failing: blood loss - the device has eased', state EASED, and under it 'It hums to her and keeps its hand over hers.' devices.py calls Kind.ease (a no-op here) instead of tick, so no comfort is given; vals() and _word() never look at ah['ease'], so by the code takes, down, hush_rate, left and the 'If she stays' curve keep the working numbers, and st.hand stays as it was (read, not probed numerically). LESSONS 58 names this fault.

Fix: One rule in dev_consoler.py: an eased woman has effort 0. Use it in vals, _word, _rate and exposure; override ease() to lift the hand and publish it; word: 'It has stopped for her and waits.'

## 8. [minor] The look is not at the owner's bar: a good idea in a weak frame.

Evidence: Read at full size: the arch is a ring of flat, square-cornered black slabs like cardboard tiles, with gaps; the backrest is one flat dark board with a straight cut edge; behind it a row of loose spikes stands clear of anything; under the bench a boxy cube with two spike legs and a bone knob at the wall end; the ribs in the resin are thin straight-sided hexagons of wire; the back's spine is a thin smooth wavy rod. The resin body, the reeds and the long hand are good. Overall it reads as parts on a bench, not one grown animal. Only 7,908 of the class's 14,000 triangles are used.

Fix: Spend 4-5k triangles on the frame: carapace() with keel, curl and tapered, overlapping plates in place of plates(); a real spineColumn along the back running into the effigy's own spine; webbing sagging between ribs instead of a flat board; rootFlare at every leg and the arch's feet; tendons from collar to arch; closed ends on the step; ribBand with more segments for the ribs inside. Raise the declared budget to about 12,500.

## 9. [minor] The spoken phrase's violet flush reads as white, and the reeds burn out.

Evidence: consoler.png 'working state, close' (demo.st2, crop1.png): the reeds are near-white bars with a trace of lilac on some; at night pinkish white. It is the only visible sign that somebody spoke through it, and the page says 'flush violet'. The stops then vanish against the reeds.

Fix: In reeds(): cap k at about 0.55 while say > 0 and mix fully to a deeper violet (about 0.42, 0.12, 1.0); keep the stops darker than the reeds, as bone beads.

## 10. [minor] Jammed or stopped, the arm does not hang still as the page says.

Evidence: docs/hollow-kinds/consoler.md: 'Its power gone, jammed or broken the reeds die, the resin dims, the arm hangs still.' On a jam the server sends hum 0 and hand 0, which is the same picture as a player's lift: arm() holds the hand in the air with moving fingers and body breath, all scaled by dev.pwK, which follows hive power only (devices.js 3362). The kind reads no jam state (read in code; no jam sheet exists).

Fix: Treat hum 0 with hand 0 and nobody silencing it as dead (publish a small st key such as run, or read the framework's jam flag if the tile carries it): let the arm sink to the bench, stop fingers, breath and veins; or change the page's sentence.

## 11. [minor] The report leaves out the handbook's own fit check, and review.md ticks boxes the pictures refute.

Evidence: 06_look.md and LESSONS 54 ask for check_fit.py before a model is called done. The builder's logs hold check_pose runs but none of check_fit or sketch, and neither the report nor notes.md mentions it. review.md ticks 'no limb through a rib, glass, cuff or seat' and 'one organism'. On the branch check_fit.py fails all 3 of its gates at every height.

Fix: Run check_fit.py at three heights, all modes, until it is green; paste its result in the report; redo review.md from new sheets.

## Checked, good

- owncheck CLEAN (7 files); all 11 first-parent commits signed
- Budgets: 5 draws and 7,908 triangles near, 2 draws and 1,562 far, vertices 2,796 / 940; beacon present and legible at 70 m
- 0 bytes a frame, no THREE object in 600 frames, no NaN, junk states and effects survive, sound lets go of its nodes
- Light rule: largest step 0.200
- Pose envelope at 1.50/1.67/1.92 m, jolt, crowd figure equal to the live woman; pose rows in the people gallery neutral, seated, clothed, knees together
- Content: no face or human skull, no sac round a person, nothing on throat, chest or hips, clothing dry and whole; the cuff is the only intended contact (but see the first and third findings)
- Service points are at the throat; the wright's cell shows it at the figure, not at her
- Night, power-failing (steady, dimmer), empty and stand-in cells legible

## Runs

- check_fit.py (3 heights, 4 outfits, 8 modes): FAIL 3 of 4 gates; the same 3 gates fail at each height alone
- check_fit split by effigy bone, settled and in motion (own probe): FAIL: hand, forearm, cuff and hood inside her
- check_pose.py (8 modes named, 35 swept): ok, 0 failures
- device kit run.py --kind consoler: ALL OK
- test_hollow_factory_client --kind consoler: 2 failed on the branch (HOLD_KINDS import, 40-case count); the whole suite passes on factory-next, so they appear with the live kind; suite assumptions as needs.md C says
- test_hollow_panel --kind consoler; test_hollow_shaders --kinds consoler: ok
- test_hollow_people --kind consoler --no-browser; test_hollow_standins --kind consoler: ok
- devices gallery, all sheets: rendered, no shader or device errors; consoler, rows, together and the five panel sheets read (lock and full panel in the builder's copies); fx.png not read, the kind sends no fx
- people gallery holds and standins: rendered; the 6 consoler rows read; its stand-in seen only in the device sheet
- test_hollow_kind, minds2, controls_fuzz, cantor2, economy, castes2: not run: the server verifier's

## Notes

Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d5-consoler/verify_client (dev/, people/, cu_167.png, cu_192.png, sk_*.png, crop1.png, crop2.png); probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d5-consoler/verify/client. To route, not the builder's: (a) 'Load on her 1.00 AT THE LIMIT' in red on a comforting machine at its own setting is the shared panel_math formula's doing; (b) needs.md G, consoler:4's mirrored alcove, is still open and I did not re-measure it; (c) the row's far count of 76 draws for 8 devices includes the women. The close-up sketches use plain light and block clothes, but the real geometry, pose and arm solver.
