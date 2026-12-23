# d2-orchard, client verdict: FAIL

## 1. [bug] No unit ever works at the Orchard in a real hive: every service point is about 3 m from where the unit stands, so the pour, the probe and all repairs are drawn as watching.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-orchard/verify/reach.py on small, medium and large plans: the stand is at (0, 4.00) in the model's frame, the cup at (0.05, 0.95) = 3.05 m away, the tap 3.25 m. chores.js drops a named point more than FAR_OUT = 0.4 m beyond the arm to 'watch' (chores.js:521-523; kitc READY.md 'Reach': measure from the stand; LESSONS 11). Read from the code, not photographed in a hive. The gallery hides it: it puts the wright at fwd 0.6 of the cup.

Fix: Bring a feed root out between the last couch and the first to a cup (and a tap beside it) about 0.6 to 0.8 m in front of the stand, near (0.05, 0.9, 3.2) in the model's frame, clear of both couches; move CUP, TAP and the service rows there, and test the distance from the generated stand in tests/kinds/orchard.py.

## 2. [bug] Both of the kind's own Looks do nothing: 'Fruit glow' and 'Trunk veins' (and so the presets Hive and Moon) are never read by the browser.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-orchard/verify/probe.py: with cfg fruit '#3060ff' and veins 1, fruit colour, light colour and vein colour are identical to the base after 600 frames. kind_orchard.js has no reference to dev.cfg; AMBER is a constant. The declared default #d8c890 is not the amber that is drawn either (LESSONS 69).

Fix: Read dev.cfg.fruit and dev.cfg.veins in frame() without allocating (parse on change), eased within the light rule, with the declared default equal to the drawn amber; drive the gullet and web veins from `veins`; keep red for a transfusion. Test that each field changes a drawn value.

## 3. [bug] The line stays in her arm after 'Ease the line out'. The panel says her line is out while the picture still shows it running into her forearm.

Evidence: lines() in kind_orchard.js always ends the line at the forearm when a model is present; `out` lives only in dev.proc.s and is not in the row's `st`, so the browser cannot know. The DONE text says 'The line comes away clean and closes behind itself.'

Fix: Publish a small bit mask (for example st.ln, bit k = drawn), add it to `reads`, document it in doc_delta.md, and ease that line's end to the couch's rest (v.rest) when it is out.

## 4. [bug] A transfusion is red only in the fruit and the glass: the line to her arm stays amber, against the panel's 'the red comes down the line' and her own lines.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-v/c/orchard.png, 'close look' (tx = 10): two dark red fruit, all lines amber. v.lines uses S.m.resin with the shared dev.u and no colour per line.

Fix: Give each line its own colour (instance or vertex colour, or a second flex set for red lines) eased with v.red[k], the red travelling down from the glass if affordable.

## 5. [bug] Six drip glasses float in the air under the fruit; nothing joins a glass to its fruit.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-v/close.png and all/orchard.png (close look): a clear gap under every fruit. In the code the glass cap tops out at fy - 0.45 while the fruit ends at about fy - 0.34 at fr 0.7, less when the fruit is small: 0.09 to 0.17 m of air. LESSONS 61: nothing hangs on nothing.

Fix: Hang the glass from the calyx: let two or three sepals run on as thin tendons round the fruit to the glass cap, or a short stem from the fruit's lower end that follows its height.

## 6. [bug] The buttress behind the first couch is a smooth, glossy black bolster with a blunt rounded end. It is the cheapest-looking part of the machine and faces the stand side; the comment promises 'a bone crest' that is not modelled.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-v/close.png, top left and bottom right; /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-v/a/orchard.png, cells 1, 5, 9. LESSONS 38a and 62: no blunt round ends, no smooth dark mass.

Fix: Rebuild it as three to five overlapping pointed chitin scutes (ribBand, tip 0.15) over a thin core, with a keel of bone vertebrae running into the root, tapered and hooked at both ends.

## 7. [bug] The burls under the couches read as polished black pedestals: six near-square, flat-topped, faceted blocks with mirror highlights, not one grown root.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-v/all/orchard.png cells 1 and 12; /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-v/close.png bottom right. The profile is a sixth-power superellipse with 8 sides and 4 segments. LESSONS 70 (the blocks under the factory kinds will no longer be drawn) removes the reason for the square shape.

Fix: Drop the square profile: a rootFlare or twisted buttress roots into the couch's underside, each different, furrowed like the trunk's base, matte except on the crests. Pay for it from the 180 spare near triangles plus the triangles of the burls and the buttress.

## 8. [bug] Bone and pad stand inside her arm and back beyond the 2 cm limit; the builder reported only the upper-arm line (as 3.8 cm).

Evidence: check_fit.py re-run (rest, refuse, struggle, panic, despair, doze): bone 4.0 cm in the upper arm (1.92 m, broad, refuse); sinew 2.3 cm in the torso (1.92 m, struggle); sinew 2.1 cm in the upper arm (1.67 m, refuse).

Fix: Move the side ribs and the armrests' rear roots about 4 cm outward behind the elbow (x 0.45 to 0.49 at z 0.2 to 0.42), and pull the pad's middle about 1 cm back; or lessen the elbow's draw in `refuse`.

## 9. [minor] A drop can stop in mid-air: when a drip stops, the falling drop freezes where it is and stays, faintly lit.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-orchard/verify/probe.py: 8 of 36 drops stood at phase > 0.7 fifteen seconds after all valves shut. The panel says 'The last drop hangs', which should mean at the cap.

Fix: In drops(), let a phase above 0.7 run on to 1 when d <= 0.02, then hold a new drop at the cap.

## 10. [minor] The trunk's swallow does not follow its causes: a pour starts none, and it goes on climbing when the panel says 'Nothing climbs' (gel owed).

Evidence: probe.py: gulp phase 0.3103 before and 0.3108 one frame after a pour (fr 0.2 to 0.6). frame() drives it from v.busy (any drip) and a 30 s clock alone, while both pour texts say 'A swell starts up the trunk' and the docs say nothing climbs with gel owed.

Fix: Start a swallow at the root when st.fr jumps up; publish whether the trunk lifts (server `up` > 0) and use that in place of v.busy.

## 11. [minor] Texts name parts that are not drawn: the flask 'rack' and the salt 'port'.

Evidence: klines/orchard.py DONE dripflask 'You unhook a flask from the rack.' and salt 'from the port'; dev_orchard.py 'The rack is empty.' No such geometry in kind_orchard.js. LESSONS 72.

Fix: Draw a small bone rack with flasks and a salt port on the root by the cup, or change the words to what is there.

## 12. [minor] The fruit read as pumpkins, not as swollen fruit of broth: evenly orange, six equal ribs, bright gloss, no sediment or level.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-v/close.png and b/orchard.png. The describe text says 'grey broth'; client_arch 6.18 asks for grey broth with amber sediment at the bottom.

Fix: Vary rib depth and lean per fruit, lengthen the lower end into a furrowed point, darken the resin toward the calyx and keep the glow in the lower third as sediment.

## 13. [minor] Her skirt goes through the couch's shell, ribs and pad.

Evidence: check_fit.py: chitin about 339 cm2, bone about 237 cm2 and sinew about 187 cm2 at a time (1.50 m, long skirt, rest). The builder reports the same class of fault in the shipped cradle (needs.md 8); I did not check that.

Fix: Cloth of person.js/poses.js is not the builder's; within this kind, narrow the shell's sides and lower the ribs beside the thighs to reduce it.

## 14. [minor] The package's own device sheet never shows a transfusion, though demo.st2 sets one.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-v/all/orchard.png cell 5: st2 has tx 8, but the `detail` camera frames a couch whose fruit stays amber.

Fix: Set the bit in st2 for the couch in the detail frame, and wait or frame so that the red has eased in.

## 15. [minor] Panel: 'Left forearm' is a bones gauge that always reads 'knit 100%', and in 'Her needs' the labels 'Red cells' and 'Clotting' run together.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-v/tabs/all.png, held 1 and held 2; vals() sets arm = {'l_forearm': {'knit': 1.0}} as a constant.

Fix: Remove the gauge or feed it something true of that arm (the line in, sealed, out); shorten the bar labels ('Red', 'Clot').

## Checked and right

- All 11 commits signed; owncheck clean (7 files).
- Client gate in Node: 10 draws, 29,820 of 30,000 triangles, far 2 draws and 25 %, 15,231 static vertices, 0 bytes a frame from this file, 0.041 ms a device, light rule 0.200 (limit 0.25), junk states and device not built survive, sound releases every node.
- Power failing dims the tree without blanking it; empty couches keep their lines over the rests; 30 m at night still shows canopy and fruit; six beacons at 70 m.
- Pose: check_pose green at 1.50, 1.67, 1.92 m; hands on the rests, soles within 4 cm of the rail or pad; neutral posture in rest, refuse, struggle, panic, despair, doze by the tools. Only the calm and fighting poses were seen in pictures.
- origin is [0, 0.68, 0], matching the server's seat height; ring and facing agree with the server's body_at.
- Boundaries in the pictures and client strings I read: clothed, dry, neutral, no hand on her, no egg, sac or human skull. The buttress's blunt end is reported as a look fault.
- The silhouette, the vertebral trunk, the membrane crown and the ember seams are strong and unlike other kinds.

## Tests

- demo/client/run.py --kind orchard: PASS
- check_pose.py, 3 heights: PASS
- check_fit.py, 6 modes: FAIL, 2 lines (body depth; skirt)
- panel gate.py --kind orchard: PASS (held 0.19 ms)
- test_hollow_people --no-browser, panel_client, standins, biomech, lines: PASS
- test_hollow_factory_client.py: FAIL, 2 lines, the two of needs.md 3 (registered poses not loaded; 44 cases against 40, none moved). Not re-run on the base
- device gallery, all sheets, plus three extra camera or state variants and seven panel tab shots: Rendered and read, no browser errors. Variants came from temporary edits in my own worktree, reverted
- people gallery holds, standins: Rendered, console clean; only the two orchard rows of `holds` were read closely, the standins sheet was not read
- verify/probe.py, verify/reach.py: Show findings 1, 2, 9 and 10

## Notes

Not done: the tree in a real hall or a live session; a chore photographed from the real stand; frame time in the timed lane; the builder's background and cantor2 timing question (server lens). My checkout is fp/d2-orchard at ac90f33, before factory-next took kitc and kits; merge those first, since kitc settles the service points' frame. The machine tab's readings are empty in the gallery's tab shots; I took that as the gallery sending values only for the first tab, and did not confirm it. By sketch.py the picture is lighter than the art direction asks (dark 42 %, middle 40 %, bone 13 %, light 3.8 %).
