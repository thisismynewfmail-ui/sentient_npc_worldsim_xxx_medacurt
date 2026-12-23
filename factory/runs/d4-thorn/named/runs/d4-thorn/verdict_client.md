# WP-D4.3 thorn, client verdict: FAIL

## 1. (bug) After the player skips her dose, latches the branch or drains the thorns while the boughs are coming down, the picture still lowers both thorns onto her arms, taps her and turns the glass clear, although the server gives no dose. A missed dose looks the same as a given one. The care answer says 'The boughs go still', and they do not.

Evidence: Server probe (kind runner, act 4 s into the descent, 12 s more): st is identical before and after for skip, latch, drain and miss ({dose:1, bind:0, line:1, ...}) and med.dose has no dose. kind_thorn.js boughs() turns back only on st.bind or run == 0; the client probe measures the untouched descent ending 0.7-0.9 cm from both upper arms at 11-13 s, glass clear at 12.9 s. Files: verify/client_probe2.mjs, runs/d4-thorn-vc/logs/115622_18630_test_hollow_kind.log.

Fix: Publish the boughs' true state on the tile, for example st.bough: 0 high, 1 coming down, 2 tapped, 3 missed or held (add it to the row's st, `reads` and doc_delta). Drive s.down from it: leaving 1 without 2 draws the boughs home by the existing -0.5*dt path. On a miss let the tip stop beside the arm and the drop fall on the chair.

## 2. (bug) The line runs through her upper arm at every height, build and mode: it comes from behind, enters the back of the arm and crosses it to reach the crook of the elbow.

Evidence: verify/client_probe.mjs, 27 cases (1.50/1.67/1.92 m, slim, dress, broad; endure, struggle, fever), sampled along the straight chord: 19.7-26.7 cm of the line lies inside the shoulderL box, 6.8-13.3 cm deep. check_fit also reports 'att:sinew | upper arm 14.1 cm' but only lists attachments, it does not judge them. Seen in client/mine/thorn.png cells 1, 2 and 4 (the tube vanishes into the back of the arm).

Fix: Route it outside the arm in two spans: from LINE_AT forward along the outer side of the left rest to a guide claw beside the forearm, then up and over to the crook from outside and above. Add one more T.set or a bowed `up` vector, and assert in `checks` that no sample is deeper than 1 cm in shoulderL or elbowL.

## 3. (bug) The back pad hangs in the air: it is joined to nothing and does not touch her. It reads as a loose black bolster behind her.

Evidence: verify/client_probe3.mjs: the pad (0.42 x 0.39 x 0.28, centre 0, 0.87, 0.38) is 27.1 cm from the nearest other chitin or bone part. check_fit: her back is 6.5, 7.0 and 8.2 cm from the nearest solid at 1.50, 1.67 and 1.92 m. Seen in client/mine/thorn.png cells 1 and 5 and client/gal/panel_thorn_empty.png.

Fix: Grow it out of the trunk: two or three rib struts or a webbing from the trunk's face (z about 0.9) into the pad's back, with a boneKnot at each end, and bring the pad's face forward to about 2 cm from her back. Replace the bolster shape with ridged scutes. The kind is at 13,968 of 14,000 triangles, so take them from the bone parts.

## 4. (bug) The third gall of ease floats clear of the tree, and further off when it is spent.

Evidence: verify/client_probe3.mjs: gall 3 at [0.39, 0.74, 0.96] is 3.7 cm from the nearest surface when full and 8.5 cm when spent; the other two touch. Seen in client/mine/thorn.png cell 6 ('galls spent') and cell 8 ('behind').

Fix: Seat GALLS[2] on the trunk or on the bole's limb with frameAt and the local radius, and scale each gall about its attachment point instead of its middle, so a shrunken one stays rooted.

## 5. (bug) The fluid in the bole jumps whenever the press starts, stops or changes: the shader draws at uTime * uFlow and the kind eases uFlow itself.

Evidence: devkit client/run.py on cd4132d4: 1 FAILED, 'its currents run on evenly whatever changes' (uFlow 8.83 a frame at press 1, 8.40 at demo.st2, 0.74 at power gone). bmat.js:684-688 multiplies uTime by uFlow; kind_thorn.js bole() sets v.col.uFlow = 0.05 + 0.5 * s.press. The builder reported this run as PASS.

Fix: Accumulate a phase: s.tide += (0.05 + 0.5 * s.press) * dt; v.col.uFlow = s.tide / Math.max(0.01, f.t % 3600), as the check says; rerun run.py --kind thorn.

## 6. (minor) The answers to Latch, Pin, Drain and Skip name movements the model does not make: 'It strains once', 'leaves flinch', 'Amber beads run down the glass ... The thorns are clear and empty'. Latched and pinned boughs look like free ones, and drained thorns stay amber.

Evidence: klines/thorn.py DONE against kind_thorn.js: the pin is driven by st.bind only, which the server sets at the third step (glyph); the tip colour depends only on s.down >= 12; the charge count ch is not on the tile. Server probe: st unchanged by latch and drain. LESSONS 72 and 125.

Fix: Let st.bind carry 0-3 (latched, pinned, bound) and show each step: a latch on the left bough with one strain, the pin home at 2, the glyph lit at 3. Publish the charge and draw the tips CLEAR at 0, refilled to amber by the Wright. Give the leaves one short flinch at the pin.

## 7. (minor) The look is not yet at the owner's bar. The canopy is four small flat kites on a pole, the trunk is a nearly featureless black column that disappears at night, and the side roots stand like bent table legs.

Evidence: client/gal/thorn.png: hive night, 30 m and 70 m cells (only the four fans and the ember lines read); client/mine/thorn.png cells 7 (crown from below: flat quadrilaterals with three spines), 8 (behind) and 11 (10 m at night). The design (client_arch.md 6.15) asks for 60 fanning leaves and four roots sinking into the floor.

Fix: Break each fan into 5-7 narrower overlapping leaves with torn, scalloped edges and cupped surfaces, and add small ones along the stalks so the crown closes over her. Give the trunk vertebral processes and lighter bone ridges on the sides and back. Let the two front roots drop into the floor through a rootFlare. Pay for it with GPU instances and by thinning the rib and claw bands.

## 8. (minor) The forearm rests start with a chopped flat end that a thin rib pokes into, on short black pegs; they look like separate sticks rather than growth.

Evidence: client/mine/thorn.png cells 1 and 2 and client/gal/thorn.png close cells: the square-cut inner end of each rest at about (0.52, 0.72, 0.22).

Fix: Carry the first path point back into the trunk or side root with a taper, or close it with a boneKnot that the lower rib grows out of, and flare the pegs into both parts.

## 9. (minor) Her hands hover over the rests, most of all on a tall woman.

Evidence: check_fit: hand to nearest bone 1.8-2.7 cm at 1.50 m, 3.3-3.6 cm at 1.67 m, 6.6-7.2 cm at 1.92 m (the handbook aims for under 2 cm).

Fix: Set elL/elR and shLX/shRX in pose_thorn.js from her height so the forearm's underside meets the rest, and keep the two sleeve hoops on the result.

## 10. (minor) The factory half is hard to see: nothing shows town dust coming in, the vials read as a small black flower with no amber in them, and the wheel stops at six while the tray holds twelve. The KIND has no `in` and `out` points for the loading arms.

Evidence: client/mine/thorn.png cell 5 (wheel, 6 vials). kind_thorn.js colours every vial BLACK, while its own comment says 'black with an amber heart' and DONE says 'with a thread of amber'. paint() caps vi at 6; the row's tray is serum 12. LESSONS 137 and 138.

Fix: Give each vial a flask body with an amber core and a bone collar, make room for the tray's true count, add a dust hopper on the trunk with a feed up to the boughs that empties with the charges, and add `in` and `out` to KIND.

## 11. (minor) Bound and broken look the same from a few metres, and both are close to stopped.

Evidence: out/d4-thorn/states/c.png (the builder's sheet): 'stopped', 'bound' and 'broken' differ only by the 24 cm glyph and slight dimming; client/mine/thorn.png cell 12 (bound). LESSONS 94.

Fix: Bound: draw the boughs visibly crossed or hauled up against the pin. Broken: hang the boughs slack and fold the fans, set once when dev.broken is seen.

## 12. (minor) The definition of done is not met while the row is live: the registry and per-kind panel suites are red. I did not rerun either on factory-next; the causes named here are the builder's, except where marked.

Evidence: My runs on cd4132d4: test_hollow_registry.py 1 FAIL (kindspec loads sentient.life.mind and others in a clean interpreter); test_hollow_panel_kind.py --kind thorn 9 FAILED (gall, vials, free, withdraw, flood never offered; I-PREFIX x3; glyph pressed when not offered). The builder reports 5, or more with other hash seeds.

Fix: Coordinator: route the needs.md items (kindspec import, widgets.js:1806 lock state, the panel suite's reach, Walker.advance) before merging the row live, or merge with live=False; then rerun both suites.

## Checked and right

- The boughs' stroke: tips stop 0.7-0.9 cm from the outer upper arm at all three heights, three builds, calm and fighting; tips never inside her; checked bough segments (elbow to wrist) never more than 1 cm inside her
- Boughs turn back when the power goes or the tree is bound mid-stroke; switched off, leaves, press and boughs stand still and glows sink
- Pose: check_pose 0 failures at 1.50/1.67/1.92 m (neutral envelope, recline 0.42 rad, legs together, stand-in within 2 cm); fever, struggle and despair stay inside it
- check_fit 0 failures: no judged part of the machine deeper than its limit, nothing through her skirt, soles within 4.5 cm of the rail (attachments are only listed, see the line)
- Budgets: near 6 draws and 13,968 triangles, far 1 draw and 3,402; frame allocates 0 bytes; largest light step 0.200
- Every published st key is read; service points are on the machine; beacons show at 70 m; sound releases its nodes; the kind survives junk values and effects
- Looks: leaf 0/1 and ember change the picture (the builder's states sheet)
- Panel sheets read (held, tamper, eased, empty): legible, no broken layout; the lock clue on the trunk matches its rings by code
- Content boundaries in the client files, words, page and pictures I read: clothed adults, neutral reclined pose, nothing wet, no enclosure, no skulls or faces, thorns over the outer upper arms, no unit's hand on her
- Ownership CLEAN (7 files); all 20 first-parent commits signed

## Runs

- test_hollow_factory_client.py --kind thorn: PASS rc 0
- test_hollow_people.py --no-browser: PASS rc 0
- test_hollow_devices.py: PASS rc 0
- test_hollow_shaders.py --kinds thorn: PASS rc 0
- test_hollow_words.py: PASS rc 0
- devkit check_pose.py: PASS, 0 failures
- devkit check_fit.py (5 modes): PASS, 0 failures
- devkit client/run.py --kind thorn: FAIL, 1 (uFlow jumps)
- hollow_devices_gallery --kinds thorn --sheets all: rc 0, no browser errors
- hollow_people_gallery --only holds,standins --kinds thorn: rc 0; my sheet came out as one strip of every kind, too small to judge; I judged the Thorn's rows from the builder's finalp/thorn_rows.png
- test_hollow_registry.py: FAIL, 1 (kindspec import); not rerun on factory-next
- test_hollow_panel_kind.py --kind thorn: FAIL, 9; not rerun on factory-next
- own probes: client_probe, client_probe2, client_probe3, tile probe in the kind runner: line inside the arm; boughs ignore skip/latch/drain; pad 27.1 cm and gall 3.7-8.5 cm off
- extra 12-cell browser sheet (temporary copy of the gallery): rendered and read: client/mine/thorn.png

## Notes

Not judged: the Machine, Hive and Looks tabs as pictures (the gallery does not render them), motion in a live browser, and the server side, which the other verifier has. The line depth uses a straight chord; the drawn line sags slightly (0.1). My '11 s tap' cells were taken about 7 s into the stroke, so the contact itself is judged from the probe, not from a picture. My worktree is removed; the probes are in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-thorn/verify/client_probe*.{py,mjs}, pictures and logs in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-thorn-v/client/ and /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-thorn-vc/logs.
