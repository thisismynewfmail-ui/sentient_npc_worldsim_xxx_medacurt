# WP-D2.1 yoke, client side: FAIL

A strong machine with a good skull, beam and panel, not yet at the owner's bar: the floor spine, cisterns and trough look cheap, and the cords neither touch the claw nor carry a load. Order of work: the thought line, the cords and the stroke, the water (fall, trough, Look), then the surfaces. Limits: a jam was only simulated with st.jam in the tile; sound was judged by the check's node count, not heard; no real hall or world was rendered; I compared no failure with the base. The gallery fills only the held tab's values, so dashes on the other tabs are the tool's. For the framework, not this package: Vein colour, Membrane translucency, Haze density and Spark density change nothing visible on this machine. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke-v-client/ (dev, ppl, c1-c5, tabs). Scripts: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-yoke/verify/. The verifier's worktree is removed; nothing was committed.

## Findings

1. **boundary** One of her thoughts puts the idea of a child under the bar: "Please be strong. Please don't be a child." (adults only, everywhere a hive touches).
   - Evidence: sentient/hollow/klines/yoke.py:117, THOUGHTS['yoke.joined'][0]. The word scan does not catch it. LESSONS 75 treated 'like children' in sight.lavage as a content boundary to change first.
   - Fix: Replace it with a line that raises no child, e.g. "Please be strong. Please be somebody stubborn."

2. **bug** The cords do not touch the beam: each hangs 2 cm under the tip of the claw that should hold it, with clear air between. The whole load path of the machine is visibly cut at the place the player sees beside her head.
   - Evidence: c3/yoke.png 'claw close', and c2/yoke.png front views at every height. Computed: claw tip centreline 2.276 / 2.132 / 1.988 m against cord top 2.256 / 2.112 / 1.968 m (end up / level / down). web/js/hollow/kind_yoke.js: cord P0.y = tip - 0.14, z 0.38; claw ribBand ends at dip - 0.12, z 0.39 and tapers to nothing.
   - Fix: Start the cord inside the claw: P0.y = tip - 0.10, z 0.385, and close the joint with a small boneKnot or a tendonWrap at the claw tip (as the lugs on the bar have). Look again at 1 m.

3. **bug** The cords change length by 23 cm at every stroke, so the beam does not move her and she does not move it. The end travels 29 cm, her shoulders about 6 cm; the 'cords' stretch and shrink as straight rods. This is the kind's central cause and effect.
   - Evidence: web/js/hollow/kind_yoke.js: THETA 0.024 x END 6 = +-14.4 cm; pose_yoke.js BEND.own 0.36 lowers her shoulders 0.76 x (1 - cos 0.41) = 6.3 cm. Cord length up / down: 1.03 / 0.80 m (1.50 m tall), 0.88 / 0.65 (1.67), 0.68 / 0.45 (1.92). Compare the 'up side' and 'down side' cells of c2/yoke.png.
   - Fix: Match the two travels: THETA about 0.014 (17 cm) and BEND.own about 0.6 (15 cm), carry and rest scaled with it, then rerun check_pose and check_fit; let the small rest of the difference be a slack cord that sags, not one that shortens.

4. **bug** The 'Cistern glow' look hardly works, and the preset 'Deep' cannot be told from 'Hive'. The colour reaches only the foam rim; the body of the water, the trough and the fall stay the same blue whatever the player picks. The default #80e0c0 (teal) is also drawn blue.
   - Evidence: c3/yoke.png 'water red' / 'water Deep' / 'water default'; c4/yoke.png by night: with #ff4040 the cisterns are blue with a pink edge. Mean difference Deep against default is within the noise of two equal runs (1.18 against 1.11 front, 0.43 against 0.30 back). web/js/hollow/kind_yoke.js: build() feeds v.tint to uC1 only; uC0 and uC2 stay FLUIDS.water.
   - Fix: Derive all three stops from the chosen colour (uC0 = tint x 0.35, uC1 = tint, uC2 = tint towards white), eased together, for v.water and v.fallDv; set 'Deep' far enough from the default to be seen. Prove it with one picture per end.

5. **bug** The water from the mouth hangs in the air. It appears and vanishes as a short flat blue shard whose lower end stops well above the trough, and it shrinks upward at the end. In a machine that breaks in mid-stroke the shard stays frozen in the air for as long as it is broken.
   - Evidence: c3/yoke.png 'spurt phase 0.1' and '1.6'; c5/yoke.png 'broken from running close' (on a scratch merge with factory-next edca05be). web/js/hollow/kind_yoke.js: fall.scale.y = 0.4 + 0.6 min(1, 1.8 spurt), so the low end is at y 0.47 with the water at 0.27; frame() is not called when st.broken (LESSONS 94, 127).
   - Fix: Let the fall run from the teeth down, reach the trough before it thins, and leave from the top (move the lower end first, or fade a full-length strand with uLevel/uAlpha); give it 3-4 strands between the teeth, not one sheet. Hide it at the break: v.fall.visible = false in an onFx for hollow_overload, plus the same for a machine first built broken.

6. **bug** check_fit is red: a bent shin goes 5.4 cm into the footplate (1.92 m, broad, despair). The builder reported it and left it; the limit is 2 cm.
   - Evidence: Re-run: 'chitin | shin+foot 5.4 cm at (-5.91, 0.05, 0.09)', 1 failure.
   - Fix: web/js/hollow/kind_yoke.js: the footplate latheX: flatten or hollow it behind the heel (z 0.02..0.2 in her frame), or keep her shins off it by limiting the ankle in the slumped pose. Rerun check_fit after the change to BEND.

7. **bug** The spine in the floor, the largest mass of the machine, is still the weakest part: ten smooth, glossy black swellings with a dashed seam, like an inflated hose. The coordinator's binding list names 'smooth black bellows segments' as still to repair. It fills most of every wide view and pulls the skull and the beam down with it.
   - Evidence: dev/yoke.png day, night and close cells; dev/panel_yoke*.png; c3/yoke.png 'floor spine close': one broad white highlight over a surface with no relief between two thin ribs.
   - Fix: web/js/hollow/kind_yoke.js: the VERTEBRA sweep: break the profile with a dorsal ridge and paired facets, lay overlapping ribBand scutes over each swelling, matte chitin (roughness .55-.7), tendons in the pinches, a cracked or sunken segment for asymmetry. Pay for it from the skull's hidden rear and the roots (29,586 of 30,000 triangles are used).

8. **bug** The cisterns still look like props: each lid is a glossy black dome with one round highlight, and the water is an opaque flat-blue cylinder standing in the open between the ribs with nothing to hold it. 'Glossy dome' and 'flat blue water' are both on the coordinator's list; the design asks for translucent bladders that glow as they fill.
   - Evidence: c1/yoke.png 'cisterns 0 / 1 from behind'; c3/yoke.png 'cistern close', 'from above', 'skull above behind'.
   - Fix: web/js/hollow/kind_yoke.js: CIS.forEach and shapes().column: give each cistern a thin veined membrane or horn wall between the ribs (ribbed and matte, no sac), depth in the water (darker below, sediment, uAlpha under .8), and replace the dome with ribs meeting over a sunken, ridged lid.

9. **bug** The trough is not hollow. Its section has a raised top, so the water is a flat blue ellipse lying on a black log, half buried where the log rises at the ends.
   - Evidence: c3/yoke.png 'trough near above' and 'salt/trough side'. web/js/hollow/kind_yoke.js: profile (a) => [1.05 cos a, sin a > 0 ? 0.25 sin a : 0.95 sin a]: the upper side is convex; the water is a disc at y 0.27 of half width 0.5.
   - Fix: Use a true half-pipe section (upper side concave, about -0.55 sin a, with a lip) and cut the water's outline from the same path.

10. **minor** What the player does to the machine cannot be seen on it. 'Take the light from a socket' leaves all four sockets lit (the answer line names the left one), 'Chip salt from the trough' has no salt to chip, and nothing in the model stands for the bar's latch or the stroke counter. No clue of the latch lock is drawn either, though the template asks for st.clue and the page calls it 'the skull's pattern lock'.
   - Evidence: frame() reads sr, lock, car, cis, vlv, bias only; no 'clue' in kind_yoke.js; dev_yoke.py do_lamp writes proc.cell_t, never st. LESSONS 72 and 125.
   - Fix: Darken the left socket while cell_t runs (one st key, agreed with the row's owner), a crust of scale on the trough's rim, a latch and a toothed counter wheel at the pivot, and the latch's sign by handbook 05_client 2.13; or change the words.

11. **minor** Her refusal and her work are the same picture. In 'defiant' she stands under the bar with both hands on the grips as in 'work'; only the face differs. Resting together has no body of its own either.
   - Evidence: ppl/hollow_holds.png rows 'yoke her end up' and 'yoke refusing'; c2/yoke.png '1.92 defiant sg1'. pose_yoke.js never reads C.hold.m; it uses C.sg for a small chest turn.
   - Fix: Read C.hold.m: refusing = knees locked, chin up, elbows drawn in and the bar pushed off the neck; resting = weight hung on the bar, head down. Keep both neutral and rerun check_pose and check_fit.

12. **minor** By hive night the beam does not read from the hall: the eight beads a side are thin dashes under it and the bone falls into the dark. The '12 m beam' is the kind's silhouette.
   - Evidence: c1/yoke.png 'gallery view 6 m up 12 m away night'; dev/yoke.png 30 m cell; c5/yoke.png 20 m and 45 m night.
   - Fix: web/js/hollow/kind_yoke.js: larger bead seams on the flanks (kept in the far model too, which drops them now) and a soft water light from the well under the skull, within the light rule.

13. **minor** frame() still allocates: 17.1 bytes a frame where the template says none.
   - Evidence: devkit client check on the scratch merge: 'kind_yoke.js makes 17.1 bytes a frame ... frame (kind_yoke.js:331) 17.1'. The shared suite passes (bound 256).
   - Fix: Find the boxed number in frame() (s.* fields or the B[] arithmetic that takes merged branches) and keep it in a Float64Array as the lay buffer does.

## Checked and right
- Ownership CLEAN (7 files); all 20 commits signed, merges included
- 14 of 14 draws, 29,586 of 30,000 triangles near; far 4 draws, 19 %; largest glow step 0.200; no shader or device error
- Pose: hands on the grips and soles on the plate at 1.50, 1.67 and 1.92 m; long skirt, coat, long and tied hair, broad build read in pictures: no cloth or hair fault found; neutral and clothed in every mode
- No sexual, reproductive, human-skull or enclosing form in any picture read; the skull reads as a beast from the front, side and above, and its sutures and crest answer the coordinator's point 2
- Mast and knob are gone: the fork holds the stays (coordinator's point 1)
- Switched off, no power, fouled and broken all go dark; the broken machine needs factory-next's newer fix and has it on the merge
- The beam moving at pw 0 follows the design (needs_power False; selection.md: the Yokes draw nothing). Not counted as a fault
- Light in the sockets and Light hue change the picture

## Tests
- test_hollow_factory_client --kind yoke: PASS on the branch and on a scratch merge with factory-next edca05be
- test_hollow_people --kind yoke: PASS, browser included
- test_hollow_devices: PASS
- test_hollow_shaders --kinds yoke: PASS
- test_hollow_words: PASS
- test_hollow_panel --kind yoke: PASS on the merge (9.2 s). On the branch it ended after 0.3 s without listing a check, so that pass proves nothing
- test_hollow_kind --kind yoke: RED on the branch and on the merge, the same three: U-E heat, U-E water, U6 miscount. Matches the builder's report; I did not judge the causes (server side)
- devkit client check: 2 FAIL: moves at pw 0 (by design); allocation, 4,042 bytes on the branch's kit and 17.1 on the merge
- check_pose: PASS, 0 failures
- check_fit: RED: shin 5.4 cm in the footplate
- devices gallery, all sheets: All sheets read. Two show nothing of the machine: 'together' is bare floor (its camera misses it) and 'fx' holds other kinds' effects only. The seq sheet is not scrolled to the sequence; the lock sheet shows it
- people gallery holds, standins: The five yoke rows of holds and the standins sheet read: the crowd figure stands in the live pose, dressed
- own galleries c1-c5: Read: states, three heights, modes, spurt phases, Looks, distances; the five panel tabs scrolled
