# Verdict, browser and pictures: galvanic - FAIL

At 5 m and beyond this is a strong, legible machine; it fails on dead wiring (effect, looks), three false light states, loose ends and what one sees within 3 m. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/sheets/verify_client/ ; probes and patched gallery tools: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/verify/client/. Machine, Hive and Tamper values are blank in panel_tabs.png because the gallery sends live values for the opened tab only. Sound was read in the code, not heard. Not run: the String in a real generated hive, the game in a browser. The looms question (needs.md 20) is left to the server verifier and the coordinator.

## 1. [bug] The String's only effect never reaches the browser: hollow_arc is sent with the key "p", and the client reads "pos". Nobody flinches, the pile never cracks brighter, and the sound plays without distance.

Evidence: sentient/hollow/dev_galvanic.py:545 and :653 send {"kind":"hollow_arc","p":...}. Every other sender uses "pos". Running devices.js fxPlaces on such a message gives [], and with "pos" it gives the place. index.js _fxKicks requires okAt(m.pos); fx.js takes distance 0 when there is no place. So KIND.onFx (s.crack), both "jolt" flinches and the falloff are dead code in the game.

Fix: Send "pos" on both lines. Add a check in tests/kinds/galvanic.py that captures the broadcast for do_open and for a refusal, and asserts "pos" is three numbers in the anchor cell.

## 2. [bug] An empty string is drawn running: light beads stream along the whole cord although nobody sits there and the current is 0.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/sheets/verify_client/e.png cell 4. The server's own tile for an empty string (dev_galvanic.st0, and _show with nobody seated) is on 1, cells 0, br 255, open 0, cur 0. kind_galvanic.js frame() then finds no stop, sets whole = true and run = 0.32. The gallery's "empty" cell hides this because it uses demo.st with 8 cells.

Fix: whole also needs cells !== 0 (stop = -1 when cells is 0) and run should go to 0 when st.cur is 0. Make the gallery's empty state honest where the kind can, and add the empty tile to the kind's checks.

## 3. [bug] A broken String stays fully lit for ever.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/sheets/verify_client/e.png cell 2: st.broken = 1 set straight after running, 300 frames later the cord, shell edges, plates and column lights are as bright as before. A broken device gets no frame(); the lights' brightness sits in instance colours with a constant uI of 1, and the membranes and arcs keep their last values (LESSONS 60, 94). The builder's sheets have no broken state.

Fix: Drive the lights' shared strength from something the manager still eases when broken: e.g. give the instanced lights, web uInner and arc uI material values that read dev.glowK (getter), and take G out of lightsStep. Keep the 0.2 a frame bound and render broken straight after running.

## 4. [bug] Two of the player's Looks do nothing: "Cable glow", "Arc colour" and therefore the presets "Hive" and "Violet".

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/sheets/verify_client/g.png: default, preset Violet and cable/arc pure red are the same green; only the framework's lk_hue changes the lights, and even then the arcs stay green. kind_galvanic.js never reads dev.cfg.cable or dev.cfg.arc; arcDv.uColor is a constant. (LESSON 93)

Fix: Give the lights and web a colour of their own from dev.cfg.cable and arcDv.uColor from dev.cfg.arc, with the declared defaults, moved with the framework's tone step (stepTone) so nothing jumps. Decide which wins against lk_hue. Prove it with before/after pictures.

## 5. [bug] With the knife-switch open the first stretch of cord stays lit.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/sheets/verify_client/e.png cell 5 and b.png "switch open": 5 s after the switch opens the cord from the tail to the first shell still glows. frame() sets stop = 0, but the cord's lights start at u = -0.73, so u < stop holds there. The code's own comment says "nowhere with the switch up".

Fix: Use stop = -1 when the switch is open.

## 6. [bug] The forearm cushions, the binding element of audit B3, are barely there: two small grey lozenges that hang in the air, joined to nothing, with her forearm above them. The "bone tray" in the comments is not modelled.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/sheets/verify_client/d.png cell 3 and a.png cells 1-3; m.png cell 3 (empty) shows them loose behind the plates. gaps.mjs: nearest other part 10.5 cm from the cushion's middle. They also stand 2.6 cm inside the torso and 2.1 cm inside the upper arm of a broad woman (check_fit).

Fix: One continuous rest a side: a bone cradle growing out of the arm, carrying a quilted sealed cushion about 0.2 m long that ends at the plate, raised until the forearm lies on it and moved outward (x about 0.36-0.4) clear of a broad torso. Rerun check_fit.

## 7. [bug] Several large parts end in the open, so the machine is not one organism.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/sheets/verify_client/m.png cell 3 and a.png cell 3: all 16 bone arms are cut tubes ending in the air behind her (3.5 cm short of the shell, open end showing). d.png cell 6: the cord's tail end hangs free, 15 cm from the spine. d.png cell 4: the spine stops as a cut stub over the dish and one claw's butt is an open cut tube. d.png cell 5: daylight between the pile's lowest disc and its foot. d.png cell 6: the spine leaves its root through one side of a hollow open collar.

Fix: Run each arm into the shell's rib and cover it with a boneKnot; start the cord on the spine under a tendonWrap; end the spine in a hooked claw that touches the dish; root the three claws in one knot; lift the pile's foot into the lowest disc; centre and close the root on the spine.

## 8. [bug] Fit: check_fit still fails twice, and not with the remainder the report names.

Evidence: check_fit, modes endure, share, slump, open, panic, despair, talk: chitin 2.8 cm in a forearm (1.50 m, despair), cushion 2.6 cm in the torso (1.92 m broad, already in calm endure), 2.1 cm in the upper arm; pedestal through a long skirt about 112 cm2 at the back and 101 cm2 at the side (1.50 m). The report names only a hand 4.5 cm deep in panic and "skirt meets the pedestal". The gallery's anchor block is not a reason: LESSON 70 says it will not be drawn.

Fix: Narrow the pedestal to a waisted column under the seat (a bone stalk with roots), so the skirt hangs clear; move cushions as above; report the tool's numbers.

## 9. [minor] Close up, the parts beside the woman look cheap for a hero kind: armrests, struts and stems are smooth four-sided pipes with visible kinks, the seat is a plain dark drum with a small silver patch as its pad, and both root flares are smooth pale cones with no roots.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/sheets/verify_client/a.png cells 1-3, 7; d.png cells 3, 5, 6; m.png cells 1-3. At 5-13 m the row, spine, columns and wing-cases do work: a clear silhouette and one read. The weakness is within 3 m, where the player opens the panel.

Fix: Spend triangles where the player stands: ribBand or knotted arms with tendon wrap, a ribbed vertebral seat stalk with a fitted pad, real root toes. Pay for it from the wall side: backs of the wing-cases, dorsal spines and the spine's hidden processes, which the hall's wall hides.

## 10. [minor] Refusing and helping can hardly be seen on her. "open" lifts the palms 9 cm, "share" is the same as "endure".

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/sheets/verify_client/h.png: rows "open" and "share" against "endure"; e.png cell 6 (day, 3 m). pose_galvanic.js reads off and talk only, never the share mode (LESSON 91). The panel and the cord tell it, the woman does not. Panic, despair and slump do read.

Fix: open: hands drawn back off the plates onto her own forearms or lap, head up. share: a slight lean and head turn to the neighbour she helps (send the side in hx). Stay inside the neutral envelope of check_pose.

## 11. [minor] Click boxes and beacons exist at both ends whichever way the row faces, so empty floor 10 m from the row's middle can be picked as the device.

Evidence: kind_galvanic.js pick has boxes at x -10 and +10 for both variants. needs.md 12 calls this unsolved, but layoutOf(dev, at) is on this branch (devices.js:2886, LESSON 82).

Fix: Return pick and beacons for the device's own side from layoutOf.

## 12. [minor] The builder's picture "no power (pw 0)" does not show pw 0.

Evidence: shots9.json has "pw":0, but runs/d1-galvanic/_shots.mjs only applies c.st, never c.pw, so sheets/s9 was drawn at 0.85. My own render at pw 0 (/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/sheets/verify_client/b.png cells 2-3) is dark enough: the state itself is fine.

Fix: Apply pw in the tool and replace the sheet; add broken, empty and refused states to review.md.

## 13. [minor] Panel: under "What it asks, what she is" the third label runs into the second ("QUALITYCARRIES").

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/sheets/verify_client/panel_tabs.png, first panel.

Fix: Shorten "She carries" to "Carries".

## Checked and in order
- Seven files only: owncheck CLEAN; 14 commits, all signed
- Budgets near: 11 draws of 13, 29,920 triangles of 30,000
- Far model drawn at 45, 58 and 64 m; at 70 m two beacons
- Light steps capped at 0.12 a frame in code for the instanced lights (the gallery's light gate cannot see instance colours)
- Neutral pose envelope at 1.50, 1.67 and 1.92 m; palms within 1 cm of the plates
- Soles on the step at every height
- Panic, despair and slump read on her; long hair and long skirts looked at in the device
- Both variants (row to +x and -x) build
- A refusal stops the light at her seat
- Panel tabs Held, Machine, Hive, Tamper, Looks open and are legible
- Content boundaries in the pictures: women clothed, dry and upright; no current shown at her; no skull, face, sexual form, sac or egg
- Units' hands: the three service points are on the middle column, none at a woman

## Runs
- hollow_devices_gallery --kinds galvanic (device, fx, panel): exit 0, all gates ok; far draws not measured by it (it looked at 85 m, tier 2)
- own shots: states, close-ups, distances, modes, looks, panel tabs: read; findings above
- hollow_people_gallery holds, standins: ran without error; the four galvanic hold rows read, hollow_standins.png not opened
- check_pose: pass
- check_fit (default and seven modes): FAIL: 2
- test_hollow_factory_client: 1 failed: frame time of the v1 kinds memory and cradle on a loaded machine; not rerun, not compared with the base
- test_hollow_standins: pass
- test_hollow_people --no-browser: pass
- test_hollow_panel_client: pass
- test_hollow_shaders: pass
- test_hollow_kind --kind galvanic: FAIL: 6, the same six lines the builder reports (4 U-E, 2 U-C); server side, not judged here
- owncheck: CLEAN
