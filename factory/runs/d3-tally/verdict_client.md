# Verdict, client lens: d3-tally at 5bec631

**FAIL**: 11 findings

1. **boundary**: The upper bearing reads as a smooth rounded cap on a thick bare shaft: a mushroom or phallic silhouette at the crown of the machine. The gate forbids phallic forms and smooth domes.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-v/tf.png, top row (day and night); also visible in cell 1 of /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-v/all/tally.png. kind_tally.js parts(): boneKnot(TOP, 0.18, sx 1.25) sits on the bare top 0.5 m of the spindle longBone (y 3.9-4.38).
   - Fix: Break the form up: let spine and both ribs visibly grip the axle from three sides with a clawed or vertebral collar, replace the ovoid knot by an irregular ridged one wider than the shaft in lobes, sheath the bare shaft in tendonWrap and ribs. Re-render the crown from the front and 3/4.
2. **bug**: The census finder never tells the player her colour, her hall or how long ago she was read. The colour word stands at the end of `place`, and the browser cuts `place` at 40 characters (then CSS clips it again).
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-v/panelfull/panel_tally_find.png (9 banded captives from a stand-in v2 hive): every berth row reads 'Transport Rack - stasis berth, ...'. The server strings are 56-68 characters, e.g. 'Transport Rack - stasis berth, The Transport Racks; red (drained)'. Cut: widgets.js mkFind str(r.place, 40); source: dev_tally.py find(). docs/hollow-kinds/tally.md promises 'each row says her colour, place and how long ago'.
   - Fix: In dev_tally.find put the state in r['note'] (its own line, up to 60 characters, drawn as hv-fnote; keep the kin note with it) or first in `place`, and keep `place` to the hall alone, short enough for the row. Check it in the client with a real berth row.
3. **bug**: In the finder a sleeping or sedated woman has the same green dot as a well one, and with the word cut off (above) nothing separates them. A dark vial shows orange, next to amber's yellow.
   - Evidence: dev_tally.find: r['tone'] = (0, 1, 3, 0, 2)[col]; widgets.js TONES 0 = 'ok' green, 2 = 'bad' orange. In the picture Posy Brookley (violet, sedated) has the green dot of Linnea Oakdown (well); Ottilie Millridge (dark) is orange.
   - Fix: The four tones cannot carry five states, so the state word must be visible in every row (previous fix). If a violet and a dark tone are wanted, ask the panel's owner in needs.md.
4. **bug**: Without power the drum goes on turning, though the server then counts nobody and the panel says 'standing'. The file's own header says 'still without power'.
   - Evidence: Probe (runs/d3-tally/verify/client/probe.py, 60 s each): pw 0.05 -> 2 teeth, s.run 0.18-0.24; pw 0 -> 2 teeth, s.run 0.11-0.20. kind_tally.js frame() compares dev.pwK with 0.12, but pwK = (0.25 + 0.75 pw) * falter is 0.25 before the flicker at pw 0. dev_tally.turning() is False in band 'failed' (bank < 0.05) and when switched off (tile pw 0).
   - Fix: Gate on the tile's power: run = tg || dev.pw < 0.05 ? 0 : dev.pwK, so that it agrees with turning(). Add a client check: no tooth at pw 0 and 0.04.
5. **bug**: A broken Tally keeps every vial at full light for good. The player's own overload breaks it, so the player sees a dead machine blazing its census.
   - Evidence: Probe: st.broken = 1, after 20 s the visible uI are still 0.88 / 1.48 / 1.2 while dev.glowK is 0.09; /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-v/broken_ember/tally.png cell 5 is as lit as cell 9. DeviceVisuals._updateDev calls no frame() when broken, and all the Tally's lights are eased only in frame(). frame and organ freeze the same way (probe), loom and dynamo partly: the root is shared.
   - Fix: Write it into needs.md for the owner of devices.js: when gBroken, ease every uI / uInner of the device's visuals to 0.1 by glowStep. Until that lands, darken the drops, halos, script and numerals in kind_tally.js from a path that still runs when broken, or list it as a known fault in the report and the page.
6. **bug**: The plain grey anchor cube stands in full view under the machine, between eight thin splayed legs. It is the first thing one sees below the drum. The builder's review.md admits it. The handbook names both faults (06_look.md trap 15 'the plain anchor block shows', 6.2 no. 8 'an apron hides the anchor block', 6.1 'thin splayed legs ... no legs').
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-v/tf.png bottom row; cells 1, 5, 9, 12 of /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-v/all/tally.png; both panel pictures.
   - Fix: Swallow the cube: one root mass or carapace apron of dark chitin closed round all four faces and the top, ridged and asymmetric, running into 5-9 floor roots of different thickness; drop the eight claws. Pay for it with the triangles of the cups (next finding).
7. **bug**: Close up the drum looks like low-polygon game art, not like grown glass and bone. Each vial stands in a flat black four-sided inverted pyramid, so 240 identical black triangles in even rows dominate the drum, and the vials themselves are faceted gems. At the visitor's distance this is the main surface of the machine, and it misses the owner's bar.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-v/c9.png and /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-v/tf.png; empty hive in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-v/v.png row 1: only rows of black triangles are left. Cups: ConeGeometry(0.066, 0.13, 4); vials: latheX seg 4; drum.chitin 2256 of 13832 triangles.
   - Fix: Replace the cups by thin bone or tendon claws (two or three thorns curling round the foot of each vial, or one continuous spiral rail that holds them), make the vials taller and smooth-shaded, vary height, tilt and size by about 15 %, and leave some sockets empty or broken. Keep inside the class limit by moving triangles from the claw legs.
8. **bug**: The spine does not stand in its foot. The black cord and the lowest vertebra come down beside the root flare's collar, and the flare is an open vase next to them. The organism falls apart at its root.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-v/tf.png bottom row, right side. kind_tally.js: rootFlare at [-1.12, 0, 1.02], while TRUNK has already moved to x -1.32 at y 0.7 and the flare is only 0.36 high and upright.
   - Fix: Tilt the flare along the trunk's first tangent, raise it and widen it to overlap the first two vertebrae by 20-30 %, and close its rim with a boneKnot or tendonWrap. Check the foot of the two ribs the same way.
9. **minor**: The lectern's numerals cannot be read as a census: five green rings of dots without the vials' colours, in steps of a fifth, with 0.05 and 0.2 both shown as 1. In the two demo states only one of the five differs from the rest.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-v/c9.png and cells 5, 9, 10 of the sheet; num5() in kind_tally.js.
   - Fix: Colour each numeral (or a short bar beside it) with its class colour from PAL, or replace the numerals by five small columns of lit notches whose height is the share.
10. **minor**: The spare bands cannot be seen on the machine. Panel, page and answer speak of bands on the spindle's hooks, but the model has no hooks and taking two bands changes nothing in the picture.
   - Evidence: kspec/tally.py st has no key for the tray; kind_tally.js draws no band; the `collect` service point is a bare spot on the front rib.
   - Fix: Draw up to 12 thin black bracelets on hooks along the front rib from a new st key (the coordinator's decision on state keys allows it; name it in doc_delta.md), or take the hooks out of the words.
11. **minor**: The panel's vial bars run from 0 to 60, so in a hive of nine they are slivers, and 'Banded, of those held' counts a woman whose vial is dark as unbanded.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-v/panelfull/panel_tally.png: 4, 2, 1, 1, 1 are barely visible; '8 of 9' with nine banded and one pinched dark. dev_tally.vals(): `heard` leaves out dim records.
   - Fix: Scale the bars to the hive (shares 0..1, or hi near the capacity) and label the line 'Heard, of those held'.

## Checked and right
- Six commits, all signed; owncheck CLEAN, exactly the seven files
- Budgets near and far (9 draws, 13832 triangles; 4 draws, 2188), no THREE object, typed array or byte a frame from kind_tally.js, frame() 0.0034 ms
- Light rule: largest step 0.200 (limit 0.25), also over power and state flips and junk states
- The shares: 200 random censuses laid on 240 vials, each count right and the fewest vials recoloured
- A missing vial: one vial at the drum's front goes dark in 2 s and the script rises, once, whichever of fx and st arrives first
- Tangle: the drum strains without turning and jerks free; the tendons show at close range and at full view
- Empty hive, power 0.1, hive/ember/frost palettes, 30 m and 70 m: the shape reads; colours stay apart in all three palettes
- Sound: every node let go; no pose, hold or occupant (a fixture), so no body, outfit or clipping case applies; service points lie on the machine
- Strings on the client side, kspec, klines and the page read: adults, no sexual, reproductive or lasting-harm content

## Runs
- devkit client gate run.py --kind tally: pass, ALL OK
- test_hollow_shaders --kinds tally (browser): pass
- hollow_devices_gallery --sheets all, 640x480: rc 0, all gates ok; pictures read, see findings. More private renders (empty, tangled, broken, ember, frost, crown, foot, populated panel) from a scratch copy
- panel, words, lines, devices, chores, panel_client, standins, biomech, decks: pass
- test_hollow_factory_client: 1 failure (arbour's pose), the same on factory-next
- test_hollow_people --no-browser: 2 failures (Node module resolution), the same on factory-next
- test_hollow_registry: 11 failures; 10 on factory-next too, 'live_kinds(): the 14' is new with tally live, as the builder reported
- own probe verify/client/probe.py: found the turning at power 0 and the lit broken drum

## Notes
Not checked: the machine inside a real count-room or a running game (only the gallery's bare floor; I compared sizes with the carved room by reading), the finder's live round trip (its rows were built by the server's find() and handed to the widget), fx sound by ear. The builder's suite results were confirmed; nothing in the report was found false, but its panel picture was of an empty hive, which hid the finder faults. The server lens is the other verifier's.
