# WP-D2.5 arbour: client and pictures verdict: FAIL

The blockers are the spine through her head, the finger and ribs in the healer, the cage through the body, the invisible amber, the overall look and the hands that hold nothing. The mechanics of the client (tiers, stand-ins, light step) are sound and worth keeping; the model needs a rebuild around measured room, not a polish. The kind is live=False, which is right: do not set it live. Not the package's fault, for needs.md: the lock widget (web/js/hollow/widgets.js, LOCK_TRIES) prints '3 tries before it seizes' although this lock allows 99; the panel gallery holds unhurt women, so no picture shows the panel during a real mend and I did not see that state. fx.png and together.png show nothing of this kind (it draws no fx; together.png frames only its top edge). For the alternative states I edited kind_arbour.js in my own detached worktree and restored it; nothing was committed. My pictures are in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-arbour-v/ and the variants in runs/d2-arbour/verify/.

## Findings

1. **bug** The arbour's own spine runs through the patient's head, at every height and in the calm pose. SPINE rises out of the floor at z 0.36..0.42 while her head lies at z 0.2..0.5; the board ends at z 0.24, so her head hangs past it with a column of vertebrae in it (LESSONS 89-90).
   - Evidence: check_fit.py slot 0, endure: 1.50 m bone|head 10.7 cm, chitin|head 8.8 cm; 1.67 m 21.0 / 19.7 cm; 1.92 m 21.5 / 22.8 cm (panic 23.0). Visible in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-arbour-v/sk3.png cells 4 and 5 and sk4.png cells 4 and 5. The gallery's camera angles hide it; the builder's report does not mention it.
   - Fix: Move the spine's rise behind the tallest long-haired head (z >= about 0.75, or split it into two pillars left and right of her head that meet above y 1.6), or move LIE and the server's body_at down the board together with origin/seats. Carry the board or an open neck ring under her neck with a 0.24 m hollow for the head. Prove with check_fit.py at 1.50/1.67/1.92 and a picture from behind the head.

2. **bug** A folded finger hangs through the healer's head, and the fixed ribs stand in her arms.
   - Evidence: check_fit.py slot 1, mode work: finger (bone moving)|head 9.1 cm at 1.67 m, (0.69,1.60,-1.26), 11.4 cm at 1.92 m; with a right limb in the cage 17.0 cm. Static rib|upper arm 4.4 cm at 1.67 m broad, 9.9 cm at 1.92 m; sap vein|forearm 3.9 / 9.1 cm; bone through a long skirt's side about 23 cm2. 1.50 m is clear.
   - Fix: finger(): with a healer present fold fingers 1 and 3 (the +x ones) up under the spine (tip y >= 2.0, x <= 0.3) or to the -x side; path the working arc round her head. Widen the healer's gap: ribs 2 and 3 on the +x side at least 0.65 m from z -1 (now 0.42 and 0.50).

3. **bug** The cage is far too wide for a limb and passes through the rest of her: rings of radius 0.17 m (shin, snug) to 0.28 m (open) round the forearm cut the torso, thigh, other parts and a long skirt. Every loosening scales it further out.
   - Evidence: check_fit.py endure, bone (moving), not the amber: torso 7.4/8.3/8.7 cm, thigh 8.7/9.6/11.4 cm, shin 9.4/10.5/11.8 cm, forearm 3.5/5.3/7.8 cm at 1.50/1.67/1.92 m; about 41-45 cm2 through a long skirt's back. Scale is g = (1+0.75(1-cg)) x (1.2 or 1.42) x 0.118 and ignores her size. Picture: gal/arbour.png cell 5, galB cell 5 (a coil hanging beside the arm). (The tool's resinF figures in the setting state partly count amber that is hidden then; I did not rely on them.)
   - Fix: Size the rings from her own limb (m.B arm/leg box x scale) plus 2-3 cm; open the cage by swinging its two halves apart on the keels, away from her body, instead of scaling the whole; keep it lifted above the limb until 'set'. Hold the arm further from the torso in the pose for lim 1/2.

4. **bug** The signature of the machine cannot be seen: the amber splint. The sleeve lies inside the leg's own box, so only a sliver shows at the sole; at night (knit 0.45) the caged limb shows no glow; at knit 0.8, seen by day only, still only slivers.
   - Evidence: gal/arbour.png cells 'close look - day/night'; c2.png (3x brightened: still only a sliver); galA/arbour.png cell 5 (knit 0.8). Amber radius 0.104 x 1.42 = 0.148 m; the boot's corners stand outside it.
   - Fix: Make the amber a visible lobed shell outside the limb's box and between the rings, translucent (resinB+resinF), lit by knit (uI resting 0.3, 0.8 at knit 0.8), and let it be the brightest light of the machine.

5. **bug** The look is far under the bar (stunning Giger-grade horror, one organism). It reads as a wire garden frame round a plank: pipe-thin even hoops with bulb feet, large empty gaps, a flat board whose surface reads as varnished wood with four short black dashes (its cross ridges are buried except in the middle), a bare rectangular anchor slab in plain sight under her head, and a glossy black disc the healer stands beside. By night it is a black silhouette with thin lines; empty it is weaker still.
   - Evidence: gal/arbour.png all cells, c1.png, galA/arbour.png (empty, at rest), sk3.png cell 8 (value map: thin lines, no mass). 5 cm ribs over a 2.4 m span; board = one flat sweep.
   - Fix: Give it mass and hierarchy: ribs 2-3x as deep at the root tapering to the tip, bowed inward as a real thorax and joined by intercostal webbing/tendons and a costal arch; a heavy spine with discs and ligaments; replace the plank by a sternum with segments, a xiphoid foot and cartilage grown from the ribs, a quilted hide where she lies; root the whole over the anchor block with a carapace apron. Save triangles on the 8 rib feet and splints. Judge with sketch.py's value map before the next render.

6. **bug** The healer steadies nothing: her hands float in the air, at every height and for every limb. The set poses are fixed angles, not aimed at the limb, and in 'tend' the whole idea of the kind (one captive mending another) does not read.
   - Evidence: check_fit.py slot 1: left hand 'nothing within 0.3 m' at 1.67 and 1.92 m, 0.26 m at 1.50 m; right hand's nearest thing is a sap rib. The one contact measured is a finger touching her hand. gal/arbour.png cells 5, 9, 10; sk3.png cell 9.
   - Fix: Publish the cage's two ends and use the handbook's closed-form reach() so both palms lie on the cage (left at one keel, right at the other) for lim 1..4; at lim 0 rest them on the board's rim. Turn 'hide' into a visible difference (one palm over the ring, shoulder to the lamp).

7. **bug** Without power or switched off, the lights stay up: frame() uses run = dev.pwK, which never falls below 0.25, and ignores st.on (LESSONS 103, binding by from_coordinator.md).
   - Evidence: demo/client/run.py --kind arbour: FAIL 'switched off it is at rest and its lights are down' (dv.uI 0.75 of 0.75 and 0.84 of 0.84), three runs of three; the first also failed the pw 0 check. gal 'hive power failing' differs from night by little more than a dimmer rib.
   - Fix: const live = st.on !== false ? c01(dev.pw * 5) : 0; run = live * dev.pwK; lit = (0.25 + 0.75 * live) * dev.glowK; fingers by run, sap, amber, marks and uGlowI by lit; let the fingers hang slack when dark.

8. **bug** The kind's frame() allocates every frame (zero is the rule).
   - Evidence: demo/client/run.py: 32.0, 32.1 and 32.6 bytes a frame attributed to frame (kind_arbour.js:154) in three runs, two of them in the timed lane. The shared suite passes only because its bound is for the whole scene.
   - Fix: Find the boxed numbers (candidates: numbers handed to first(), smooth(), glowStep/pulseStep and v.*Dv fields that start as integers 0: start uI and uGrow as fractions) and write the arithmetic out or into v.T; aim for 0 in run.py.

9. **bug** Over its own triangle budget in its busiest state.
   - Evidence: run.py: demo.st 8 draws, 9,982 triangles; demo.st2 9 draws, 10,234 against budget.tris 10,000. The gallery gate measures only demo.st.
   - Fix: Cut about 500 triangles from the small static pieces, or declare a budget inside the class (standard: 14,000) with the new mass included, and measure st2.

10. **bug** The release steps are not shown truthfully. No bands exist in the model, yet step 1 is 'Loosen the bands' and answers 'The bands go slack and hang from the ribs'. Step 1 alone already opens the cage and folds the fingers; step 2 'Lift the fingers clear' then changes nothing on the machine.
   - Evidence: kind_arbour.js has no band part. dev_arbour._show: not works -> cg 0.1, fing 0.0 the moment bands is False; do_fingers sets lift and the published st is the same afterwards.
   - Fix: Draw two sinew bands over the board's edges at the limb (never over chest or hips) and let step 1 slacken only them (e.g. cg one step down, fingers still hovering), step 2 fold the fingers (fing 0), step 3 open the cage.

11. **boundary** The Wright's work point and the catch-all point lie in the healer's own space, and the catch-all is a wand prod. decisions.md: never a point inside the space she occupies; LESSONS 104: no catch-all 'probe' with a wand.
   - Evidence: service.resin at (0.80,1.55,-1.50), healer at (0.82,0.05,-1.00). check_pose.py's envelope for 1.92 m: upper arms +-0.56 along the board and up to y 1.55 above her standing height, so the point falls inside it. service._ = ['probe',[0.78,1.05,-1.62],'wand'] is 0.06 m from her forearm's envelope. Picture: chore.png, the Wright stands shoulder to shoulder in front of her.
   - Fix: Move resin to the far (-x) side or the foot (z <= -2.1, onto a drawn resin gland on a rib), at least 0.5 m from her face and 0.3 m from both women; carry onto the rack; _: ['tend', point on the foot of the spine].

12. **minor** Dressing a wound shows nothing: no clot-silk band is ever drawn, though phase 'dress' is a step of the procedure with its own words and client_arch 6.19 asks for a pale band.
   - Evidence: kind_arbour.js reads only lim, knit, cg, fing; no dress part; in the dress phase the picture is the same as 'feel'.
   - Fix: Draw a flat pale silk band round the limb when dressed. It needs an st value: use the free range of an existing key or ask for one in needs.md.

13. **minor** Light colours fight: mint-green seams along the board and spine beside amber ribs. The art direction gives this kind one amber light; no palette is declared, so the gallery does not judge the hue.
   - Evidence: gal night cells; report.json: measured hue 72, 'not judged: the kind declares no palette'. 06_look.md's row: 'an amber cage #ffb04a round one sleeve'.
   - Fix: Drop or dim the green seams, declare palette '#ffb04a', light her limb with the amber.

14. **minor** Her states have little body: the patient's pose reads only sg, so sag/despair, calm and plead differ by the engine's head movement alone; no gallery row shows fear or sadness.
   - Evidence: pose_arbour.js 'arbour': no C.sa, no C.md use; gallery rows only endure, sag(sg 0.5), watch.
   - Fix: Use C.sa (shoulders sink, free hand open, head turned away) and C.md.talk/plead (free hand lifted a little toward the healer); add rows for panic, despair, calm and for lim 2 and 4.

15. **minor** Words and model disagree: her lines and thoughts speak of 'that lamp' that leans in over the healer's hands, and of a stool; the model has no lamp and only a low disc. The page says live=True while the row says live=False.
   - Evidence: klines/arbour.py lines 56, 99, 127 (lamp), PERSONA 'a stool'; docs/hollow-kinds/arbour.md line 3 'Status: built (WP-D2.5), live=True'; kspec live=False.
   - Fix: Grow a small watching eye-lamp of resin on a stalk that leans toward the healer while the hive learns (it would show taken_note), or change the lines; say 'step' for stool; correct the page's status.

## Checked and in order
- owncheck CLEAN, exactly the seven files; all 9 commits signed
- content in pictures: both women clothed, adult, dry, neutral, unhurt; no sac or pod, no egg, no human skull or face in the machinery, nothing over chest or hips by design (the clipping findings apart)
- check_pose.py green for arbour and healer at 1.50/1.67/1.92 m (neutral envelope)
- gallery: near 8 draws, far 2 draws, far 1,654 triangles, static 5,704 vertices, no device or shader errors, light step 0.2 in demo.st
- stand-ins agree with the live figures for the patient; two figures drawn for two places
- panel pictures (occupied, empty, eased by the floor, sequence, lock) render and read; every string I read in the klines file and the page is inside the boundaries
- st.clue is written when a new break begins (panel.rekey), so the lit rings do not depend on the panel being opened
- sound lets go of its nodes; junk states and fx survive; no NaN geometry

## Runs
- test_hollow_devices.py: pass
- test_hollow_factory_client.py --kind arbour: 1 fail in the light lane ('memory' 0.0967 ms, another kind); 0 fails rerun as timed
- test_hollow_people.py --kind arbour --no-browser: pass (browser half not run)
- test_hollow_standins.py --kind arbour: pass
- test_hollow_panel_client.py, test_hollow_panel_math.py, test_hollow_biomech.py, test_hollow_words.py: pass
- test_hollow_panel.py --kind arbour, test_hollow_lines.py: pass
- test_hollow_shaders.py --kinds arbour: pass
- test_hollow_registry.py: 2 fails on the branch, 0 on factory-next (c838d9c7); I did not analyse them, the server side's verifier has them
- test_hollow_minds2.py: not run: I passed an option it does not take; server side
- devkit check_pose.py, both poses: 0 failures
- devkit check_fit.py slot 0 / slot 1 (also with lim 4 and 2): FAIL 3 / FAIL 2 checks each
- devkit client/run.py --kind arbour: FAIL: 4, then 3 and 3 checks (light, timed, timed)
- hollow_devices_gallery --sheets all; device sheet twice more with my own demo states (at rest; lim 4 knit 0.8; lim 2 setting): exit 0; read
- hollow_people_gallery --only holds,standins: exit 0; the arbour and healer rows read closely, other kinds' rows only at thumbnail size
