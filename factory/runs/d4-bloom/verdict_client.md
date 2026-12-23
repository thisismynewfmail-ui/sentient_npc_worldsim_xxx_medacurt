# d4-bloom, browser and pictures: FAIL

The structure is sound (budgets, pose envelope, no garbage, light rule), but five faults show on screen: her head through the pad, further cuts through body and skirt, lines that contradict the release steps, a stopped machine that stays lit, a withered coral that is not grey. Look: the arched silhouette with hanging flasks is its own and reads as one body at 3 m; it is not yet stunning, mainly for the bulb-like flasks, the bare hose of the arch and the prow. The prow is filed as a look fault, not as a proven boundary breach. Not covered: the Machine, Hive, Tamper and Looks tabs were not opened (the gallery shows the Held tab, and its sequence picture does not show the sequence); the machine was not seen in a real hall; broken, growing and preset colours were not rendered; the sound was not heard, only its nodes checked. fx.png has no Bloom cell. The grey anchor slab is shared code (kitc). Probe: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-bloom/verify/server.py. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bloom/v_client/

## Findings

1. **bug** Her head lies through the bed: the pad and headrest pass through the head at every height and outfit and in every mode, and the head shows again under the pad.
   Evidence: check_fit.py: chitin 22.8 to 23.3 cm inside the head (1.67 m), bone 17.8 to 18.3 cm (1.50 m), in endure, watch, despair, struggle, plead and panic. Visible in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bloom/v_client/head.png and in cells 1, 2 and 11 of /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bloom/v_client/big/bloom.png. The builder's report does not mention the fit check.
   Fix: End the body pad at her shoulders and drop the small headrest sac: leave an open cradle between two rib tips for the head, its floor at or under the head's own back (about 0.3 m up at 1.67 m, lower at 1.92 m), no keel or strap there. Run check_fit.py on every mode and height until head is 2 cm or less, and put the output in the report.

2. **bug** The trough also cuts her arms, back, foot and long skirt, and her soles rest on nothing.
   Evidence: check_fit.py: bone in the torso 6.0 cm (1.92 m), upper arm 3.7 cm chitin and 3.6 cm bone, shin and foot 2.9 cm; long skirt cut by about 397 cm2 of chitin and 117 cm2 of bone at the back and 50 cm2 at the side; soles 7 to 13 cm from any support at 1.50 and 1.67 m, 5 cm inside the pad at 1.92 m.
   Fix: Lower the straps to at most the pad's top (now SEAT_Y-0.008 plus an 11 mm radius), sink the pad 2 to 3 cm under SEAT_Y, spread the inner ribs past x 0.6 at arm height, and add a ribbed foot bar that covers the soles of all three heights. The same fit check decides.

3. **bug** The two blood lines do not show their true state: they stay in her elbows after 'Withdraw the lines', and vanish while her blood is still running home after 'Cancel the cycle' or a finished or barred collection.
   Evidence: tubes() draws them on s.mob > 0.02. Probe verify/server.py: after ret and withdraw, lines False but st.mob 1.00, so they are drawn; 3 s after cancel, 229 ml still in the circuit but st.mob 0.00, so they ease away. The panel answers 'The lines slide out.'
   Fix: Publish a small st key of its own (for example `ln`: 0 out, 1 in, 2 running home; row, st0, show, TELL, reads, demo, doc_delta) from s.lines and s.ml, and draw the lines by it.

4. **bug** A stopped or chilled Bloom keeps its feed seam and neck rings fully lit.
   Evidence: Rendered with on 0, chill 1 (/tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bloom/v_client/var/bloom.png, cells 1 to 4; /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bloom/v_client/cropV.png right): the seam is as bright as when running. KIND has no ownGlow, so the manager holds v.gdv.uI at 0.8 glowK whatever st.on says. LESSONS 60 names this fault.
   Fix: Set ownGlow: true and drive v.gdv.uI through glowStep: about 0.8 glowK while running and collecting, 0.45 idle, 0.08 stopped or chilled.

5. **bug** The withered coral never turns grey, although the file's header, the page's design and the answer line all say it does.
   Evidence: grown() only moves vertices; one v.coralC colours all five. DONE wither: 'The white branches grey and droop.' Header: 'the one grey coral'. Rendered with wth 3 at half growth (/tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bloom/v_client/cropV.png left) no coral is grey. The mark also goes at the first new growth: a ripe flask withers to 0.5 and set_cells clears wth at >= 0.5 (probe: wth -1 after 0.001 of growth).
   Fix: Draw the withered flask's coral as its own mesh with a grey cryst colour (one draw is free: 8 of 9), or change header and line. Clear wth only after the flask has regrown, for example 0.3 above the value it withered to.

6. **minor** On 'Return the circuit' the text says the bulb turns the other way; it turns the same way. Both lines also flow toward the separator, though one is meant to carry blood home.
   Evidence: spins(): s.turn += 4*s.sep*dt, always positive. DONE ret: 'The bulb turns the other way. Her blood comes home.' tubes() lays both lines elbow to port with one shared uFlow; LINES say 'Out at one arm, home at the other'.
   Fix: Turn the rotor backward while the state key above says 'running home', and lay line 1 from port to elbow (swap its end points; both reversed or both homeward while returning).

7. **minor** The frame reads st.on ? ... : 0 where the binding client rule is st.on !== false, and demo.st carries on: 1, which hides it.
   Evidence: run.py --kind bloom: FAIL 'a tile without st.on runs like on: true' (1 failed). A new Bloom does publish on: True from st0, so the harm is limited to tiles or saves without the key.
   Fix: Use st.on !== false && st.on !== 0 in frame and eases, take `on` out of demo.st and demo.st2, rerun run.py until ALL OK.

8. **minor** The flasks look like household light bulbs, and the machine's centrepiece is weak: smooth clear pear glass, empty of fluid, coral as a few thin twigs, a flat lit bar at each neck.
   Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bloom/v_client/cropC.png and cropE.png. The design asks for living glass veined red and green, 'swollen', with branching coral filling it; the fluid meshes are disposed in shapes(). At 30 m neither coral nor glass can be made out, and the glass is near-only (gone past 48 m).
   Fix: Give the glass lobes, a pinched waist and raised red-green veins, a low cloudy `bloom` fluid at the foot and a thicker, wider coral (r about 0.02, filling 80 % of the belly when ripe) that lights the glass from inside; replace the neck ring by a gripping collar of bone. Give the glass a cheap far shape.

9. **minor** The keel's prow at her head is a smooth upright horn with a blunt cut end on a round boss: the crudest shape of the machine, in the front view, and too easily misread beside a person's head.
   Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bloom/v_client/head.png: a faceted knob, a thick smooth shaft bending up to a square-cut tip. The trough's near ribs end in the same blunt cuts. LESSONS 38a and 62 forbid blunt or smooth free ends; the content gate wants no form that can be misread.
   Fix: Replace it by a flat split fan: two or three keeled ribBand claws (tip 0.15) spreading sideways from the keel under the head cradle, no upright shaft and no boss. Give the cage's ribs pointed tips.

10. **minor** The arch does not read as fused vertebrae: it is a smooth black hose with sparse bone bits on it, and the back view is mostly two plain hoses.
   Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bloom/v_client/cropB.png left and cropE.png right: 30 cm of bare lacquer between vertebrae (pitch 0.36, q 0.42) and gaps you can see through between the bits.
   Fix: Spend triangles here: pitch about 0.2 with wider bodies that touch, or overlapping pointed scutes (ribBand pairs) along the cord; pay for it with fewer coral branches at the far flasks and a cheaper ribCage. The model is 3 triangles under its budget, so something must give.

11. **minor** Texts name parts the model does not have.
   Evidence: The page and code give the tonic by 'the bed's own thorn' / 'the bed itself' at her upper arm: no thorn or arm exists. DONE free: 'The ribs let go'; the ribs are static. DONE flask: 'The flask comes off its hook'; the glass never leaves, only the coral shrinks. LESSONS 72.
   Fix: Add a small thorn on the rim beside the upper arm that rises while a tonic is due, hide the cut flask's glass until it regrows, and reword the ribs line; or change all three texts.

## Checked and right

- Owncheck clean, 7 files; all 8 commits after factory-next signed
- Content: clothed adults, neutral supine pose, legs together, blood only in lines and separator; nobody enclosed; no hand of a unit on her; lines only at the inner elbows
- Pose: check_pose.py 0 failures, 1,252,440 targets inside the envelope at 1.50, 1.67 and 1.92 m; crowd figure within 0.2 mm
- Budgets: near 13,997 triangles (14,000), 8 draws alone (9); far 4,475 triangles, 4 draws; static vertices 8,301 and 2,741
- No THREE object, no typed array and 0 bytes a frame of its own; frame 0.0035 ms; light step 0.200 (bound 0.25)
- Junk state and every effect without an error; every sound node let go
- Chill frosts the glass visibly; empty, power failing and stand-in cells hold together
- Panel pictures (held tab only: occupied, empty, eased, sequence cell) legible

## Runs

- client run.py --kind bloom: RED 1: tile without st.on
- check_pose.py, 3 heights: PASS
- check_fit.py, six modes: RED 3: body, skirt, soles, in every mode
- test_hollow_factory_client: RED 1: HOLD_KINDS, the known fault of the suite; not rerun on the base
- test_hollow_devices: PASS
- test_hollow_words: PASS
- test_hollow_shaders (browser): PASS
- hollow_devices_gallery --kinds bloom --sheets all: All numeric gates PASS, no browser error
- hollow_people_gallery holds, standins: PASS, console clean; Bloom rows read
- device sheet with st on 0 / chill 1 and st2 wth 3 (temporary edit of demo, reverted): shows the lit seam and the coral that is not grey
- verify/server.py: shows lines drawn after withdraw and gone during the return after cancel
