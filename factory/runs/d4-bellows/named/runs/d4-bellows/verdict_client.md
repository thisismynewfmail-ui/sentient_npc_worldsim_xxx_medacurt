# WP-D4.4 bellows: client verdict - FAIL

Budgets, heap, light rule and pose are sound. The picture is not: her line passes through her body, her head through the bed, the ribs through a tall woman's arms, and the sleeves hang loose.

## Findings

### 1. (boundary) Her line runs through her chest and head. It starts at her LEFT elbow, which is at x -0.3 on the bed, but the port sits on the rib of her RIGHT side (PORT x +0.535; the comment says 'her left side'). The glowing thread goes in at one arm and comes out through her hair on the other side. The rule is a line at the inner elbow, and none crossing or touching chest, neck or head.

* Evidence: verify/probe_b.mjs, with her placed as the server's body_at does: thread end (-0.316, 0.884, -0.280) to port (0.535, 0.82, 0.245) at 1.67 m. For 1.67 m in a dress, 7 of 39 sampled points lie inside her head and 15 inside her chest; every height, outfit and mode printed (1.50/1.67/1.92 m) had points inside her. Visible in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-v/tall/day.png and /big/chore_zoom.png: the thread ends in her hair on the port's side. kind_bellows.js PORT, threads().
* Fix: Mirror the port to x -0.535, or feed from elbowR. Correct the comment, re-lay the five flask threads, and add a check to tests/kinds/bellows.py that no point of the line lies inside her boxes or crosses x = 0.

### 2. (boundary) The crest is a smooth, pale, slightly bent shaft that rises over her head and ends free in a rounded knob with a groove under it. It is the most prominent shape of the silhouette and can be misread as phallic. LESSONS 38(a), binding: no shaft with a free round end, ever.

* Evidence: SPINE's last point (0, 1.6, 0.3) with boneKnot(..., 0.04) laid on a shaft of about the same radius. /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-v/big/detday.png, /big/chore_zoom.png and /dev/panel_bellows.png (it stands alone against the dark beside the panel).
* Fix: Do not end it in the open. Split the crest at y 1.25 into three or four keeled, tapering, uneven claws (ribBand, tip <= 0.2) that curl over and grip the top flask, with vertebral processes down the back; no knob and no bare round section above the flasks.

### 3. (bug) Her head and hair go right through the bed and hang out underneath, at every height and with every hairstyle tried, short hair included. The builder reported only a hair lock touching a pleat.

* Evidence: verify/hair_b.mjs (server position, calm): the pad is y 0.524..0.620; the lowest head/hair vertex is y 0.36-0.41 at 1.50 m, 0.34-0.38 at 1.67 m and 0.29-0.33 at 1.92 m, so 11-24 cm out of the underside. /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-v/side/six.png and /big/chore_zoom.png show the brown block cut by the pad and visible below it.
* Fix: End the pad at her shoulders (about z 0.0) and carry her head in an open cradle: two or three rib claws or a sinew sling whose surface lies below y 0.28 and clear of x +-0.25, grown out of the rising spine. Check all three heights with long hair and tails.

### 4. (bug) The bed's ribs cut into her sleeves and into her arms when she is tall or broad. The ribs stand at fixed x while the arms follow her size.

* Evidence: verify/ribs_b.mjs (server position), deepest rib point: 1.92 m slim calm 33 mm into the sleeve and 37 mm into her right forearm; 1.92 m broad calm 126 mm and 67 mm, struggling 164 mm and 78 mm; 1.67 m broad struggling 99 mm and 34 mm. 1.50 m and slim 1.67 m calm are clean. The builder's report names no fit check; the handbook's check_fit.py did not finish here (600 s timeout), so this is my own probe.
* Fix: Move the upper rib points out to x >= 0.72 in the arm zone (z -0.75..0.0), or cut those ribs below y 0.62 there. Then prove clearance at 1.50/1.67/1.92 m, broad build, struggle and panic, in tests/kinds/bellows.py.

### 5. (bug) The four sleeves belong to nothing. On the empty bed they hang in the air over the pad as four loose tubes; on her they have no hose, strap or rib that carries, feeds or squeezes them. The bladder is also a loose tube with an open end between spine and pad. This fails 'one organism' and 'no hovering cuffs'.

* Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-v/big/empty.png, /side/six.png (empty cell; bladder end in the working cell). REST puts the arm sleeves at y 0.775-0.80 with radius 0.105, so about 7 cm clear of the pad top at 0.62; nothing in parts() or build() joins them.
* Fix: Give each sleeve a pleated hose from the bladder, clamped to a rib (boneClamp, or two more _flex cords), and let the empty sleeves lie slack on the pad or hang from their ribs by a tendon. Join the bladder's ends to the spine with tendonWrap or a collar and close them. Spend the 2 unused draws of the 6; the triangles must come from the pad and rings (7,948 of 8,000 used).

### 6. (bug) The last hoop of every sleeve is never drawn. At i == SEG both ends are the same point and v.d, meant to part them, is never set, so the matrix is all zeros. The sleeves end in a bare cut pleat at shoulder and knee, and 4 of 65 instances are wasted.

* Evidence: verify/probe_b.mjs: instances 12, 25, 38 and 51 have determinant 0 at all three heights. kind_bellows.js sleeves(): v.b.copy(v.a).addScaledVector(v.d, 0.02) with v.d = (0,0,0).
* Fix: Before drawing hoop SEG, set its axis from the previous pleat (v.d = last b - last a). Add a check that no ring matrix is singular.

### 7. (bug) The short, splinted rib that the page, design.md and the code's comment describe does not exist. The list says z -0.55, the test says z === -0.56.

* Evidence: kind_bellows.js RIBS: evaluated, 0 of 10 ribs are short; the tendonWrap branch never runs. All pictures show ten whole, evenly spaced ribs.
* Fix: Mark the short rib in the list itself (a flag, not a number comparison), and vary spacing and height by 15-30 %. Check the picture.

### 8. (bug) A holed tank does not show. The code's header promises 'a cracked flask - st.punct', but st.punct only lowers the shared level by 35 %, which looks exactly like a crown that is less full. The sabotage has no visible cause, and no leak is drawn.

* Evidence: verify/probe_b.mjs: uLevel 2.80 whole, 1.82 holed; nothing else changes. /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-v/tall/day.png (holed) beside /tall/st2.png (whole): only the top flask is empty. CLIENT 6.16 asks for one cracked flask draining over 20 s.
* Fix: Show the hole: one named flask with a jagged crack or missing shard, its own level falling to 0, and a thin thread of ichor down the vein to the floor until it is mended.

### 9. (bug) The look is below the owner's bar. The pad is a flat, glossy black slab with wavy edges that reads as an inflatable plastic mattress and has a wet highlight; the ribs are plain pointed poles in even rows; the spine is a smooth lumpy tube without vertebrae; rails and vein end in open cut pipes; the grey anchor slab lies bare under the head. There is no membrane, no webbing and no light but the flasks.

* Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-v/big/day.png, /big/empty.png, /side/six.png, /dev/bellows.png. 06_look.md 6.1, 6.2 and trap 15 name these faults. CLIENT 6.16 asks for breathing membrane sleeves; the builder's report lists the dark matte rings as a deviation.
* Fix: Pad: a hide of cross pleats and tendon lacing in the matte sinew material, sagging between the ribs. Ribs: keeled, uneven, tips closing on the rails, webbing in two gaps. Spine: a real vertebral column at low q where it is seen (foot and crest). Cap the pipe ends with knots or roots and grow an apron of roots over the anchor slab. Put veined membrane on at least the arm sleeves.

### 10. (minor) At 30 m by night the bed cannot be named: a dim smudge of about 25 pixels with two faint green points. The builder saw this and ticked the box with a note.

* Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-v/dev/bellows.png cells 7 and 8; /sk.png cell 7.
* Fix: Give the crest and the near rail an unbroken pale contour (06_look.md 6.3), and light the fluid enough that all filled flasks read as one cluster.

### 11. (minor) A burst crown and a jam have no moment of their own. The glass vanishes in one frame when st.back arrives, and the kind has no onFx, although it sends hollow_flask and the plan's template asks each kind to draw its hollow_* effects.

* Evidence: kind_bellows.js frame(): v.glass.visible = !st.back; no onFx in the file. /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-v/short/day.png shows clean empty cups after the burst.
* Fix: Leave jagged glass stumps in the claws when burst, and add an onFx for hollow_flask and hollow_jam: a shudder through the sleeves and a short spill of drops within the light rule.

### 12. (minor) Each sleeve breaks at the elbow: the lower half follows the forearm, the upper half the upper arm, and the ring between them tilts and leaves an open wedge with bare arm.

* Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-v/tall/detday.png, /side/six.png; sleeves() switches joints at u = 0.5.
* Fix: Blend the rings either side of the elbow between the two joint frames and overlap them by 20-30 %.

### 13. (minor) The drops in the threads do not move as the code and page say. aT on a flex cord is 0..1, not metres, so speed 1.2 and spacing 0.8 are fractions of each thread, not metres. uSpeed is switched between 1.2 and 0 at a threshold while the shader multiplies it by absolute time, so all drops jump when the pump starts or stops.

* Evidence: verify/probe_b.mjs: largest aT is 1; bmat.js VEIN_FRAG: x = T - uTime * spd; kind_bellows.js frame(): v.vein.uSpeed = 1.2 * (s.on > 0.3 ? 1 : 0). Read in the code, not seen in a moving picture.
* Fix: Keep uSpeed constant and fade uAmp with s.on, so the drops fade out instead of jumping. Pick speed and spacing for threads of 0.3-0.9 m and correct the comment.

### 14. (minor) review.md was ticked where the pictures say otherwise: 'no limb through the device', 'no floating piece', 'no hovering cuffs', the attachments box, and a panel_hold picture that was never made.

* Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows/v9/review.md against the same cells rendered again in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-v/dev.
* Fix: After the repair, render again with a side view at bed height and a view from above, at 1.50 and 1.92 m, and tick only what those pictures show. Write 'not made' for the missing one.

## Checked and right
* Budgets: near 4 draws and 7,948 triangles (6 / 8,000), far 1 draw and 1,132 triangles, 2,287 static vertices
* No allocation: 0 bytes a frame of its own (223.8 of 256 for all kinds); no THREE object or typed array in 600 frames
* Light rule: biggest glow step 0.200 (bound 0.25)
* st keys read = published; junk values, effects and unbuilt devices raise no error; every sound node is let go
* Pose: neutral envelope over 3.76 million targets at 1.50/1.67/1.92 m, legs together, no sag at a jolt, crowd figure within 0.2 mm of the live one
* Her head stays under the crown and no bone enters it at any height when she is placed as the server does
* Clothed, dry, adult and neutral in every picture I read; no gore, no enclosure, no human skull or face in the machine
* The wright's collect work stays at the crest from behind, hands off her
* Panel: the held, empty, failing, sequence and lock pictures are legible; an eased bed reads idle at 0.00
* Merged with today's factory-next (d6a9bea): registry, people and devices suites green
* Owncheck clean; all 8 commits signed

## Suites

| suite | result |
|---|---|
| devkit client run.py --kind bellows (timed lane) | all ok; frame() 0.034 ms. A first run under load read 0.110 ms |
| devkit check_pose.py, three heights | all ok |
| devkit check_fit.py | NO RESULT: 600 s timeout with five modes; no output from three later single-height runs. Replaced by verify/ribs_b.mjs, hair_b.mjs and probe_b.mjs, which found the clips above |
| test_hollow_devices, shaders, standins, panel_client | pass on the branch |
| test_hollow_registry, people --no-browser, devices on branch + factory-next d6a9bea (uncommitted merge, undone) | pass |
| test_hollow_factory_client on the same merge | 3 red: HOLD_KINDS and N-5b's fixed 40 cases (both appear once bellows is live, both the suite's own assumptions), and memory's frame time under load. Green on factory-next alone |
| test_hollow_people --no-browser on the branch as it stands | 2 red from the old import copier; fixed in factory-next since |
| hollow_devices_gallery --kinds bellows --sheets all | exit 0, all automatic gates pass; they do not see any of the faults above |
| Gallery variants from scratch copies (1.50, 1.67, 1.92 m; holed, burst, long hair, tails; side and top views) | rendered; findings above |
| hollow_people_gallery --only holds,standins | rendered; I read the three bellows hold rows, not the stand-ins sheet |

## Notes

The branch predates factory-next d6a9bea, which repairs several suites; merge it before the next acceptance run. For the coordinator, shared code: test_hollow_factory_client should import poses_all.js and not count exactly 40 cases; the panel's ring lock says '3 tries before it seizes' although LESSONS 25 says align locks never fail (widgets.js:1694); stand-ins use the kind's fixed 1.70 m seat unless the tile carries g.sc, so a 1.50 or 1.92 m woman may slide about 15 cm when she changes to a crowd figure (read in the code, not run); check_fit.py does not finish on this lying kind. Not covered: the page in a real browser session, sound by ear, long skirts and dresses in pictures on this bed (measured only), and the dials in use. The galleries place her at the 1.70 m seat, so my 1.50 and 1.92 m pictures are off by up to 16 cm along the bed; every number quoted uses the server's position. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-v; probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-bellows/verify. My worktree and scratch trees are removed.
