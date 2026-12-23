# WP-D3.4 carillon: verdict, browser side and pictures

**FAIL**: 9 bugs, 4 minor, no boundary finding. Checked at 593e81e.

The skeleton is good: a silhouette of its own, a clear S-shaped spine, correct placement, clean frame code. It is not yet stunning: the bulb, the tubes, the striker and the loose joins need another modelling pass, and three of its states cannot be read from where a player stands. Not run by me: the kind runner, castes2, controls_fuzz, people, and anything on the server side (the other verifier's). I did not test the panel in a live session: the hive tab's values were blank in my pictures because the gallery sends no live values for that tab. In the hive pictures the rails are drawn as 25 cm posts, thicker than the game's bars, and the halls' architecture is not there. A new device's cfg is {}, so its tubes are drawn in the browser's #5dff8a while the panel names #a8ffd0; that is the shared fault of LESSONS 69 (kitd), not counted here. My scripts are in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/verify/, the pictures in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/verify/.

## Findings

### 1. (bug) The light that runs up the tendons breaks the light rule and arrives after the stroke it is meant to cause.

Evidence: web/js/hollow/kind_carillon.js frame(): every stroke sets s.front = 0.01 while v.pull.uInner stays up. Measured over a six-stroke peal (/tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/verify/v/log.json): front 4.41 -> 0.01 and 4.78 -> 0.01 in one frame with uInner 0.8, so the bead vanishes near the arm and appears at the drum at full strength. CLIENT 0.2 #2 allows a travelling light past a point at most 2 a second; one every 0.45 s is 2.22 a second. The automatic gate misses it because it watches uInner, not uFront. conduits.js fades the strength to 0 before it moves a front. The bead also starts at the moment of the stroke and is near the arm only 0.4 s later, after the tube has rung, while the header and docs say the drum's pull drives the arm. The collar's seam sits at aT 5.6 and the front never passes 4.8 between strokes, so it lights only after the last one.

Fix: Launch a bead at most every second stroke (or one long swell a peal), start it before the stroke so that it reaches the collar as the hammer falls, and restart it only once uInner has been stepped to 0 (as conduits.js does). Put the seam's aT at the end of the nerve. Add a check of uFront jumps to tests/kinds/carillon.py.

### 2. (bug) With chimes muffled the machine is over its triangle budget.

Evidence: Measured in the browser: 13,956 triangles plain, 17,028 with all sixteen bound (budget 14,000, the class maximum), 10 draws (/tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/verify/w/muffled.json). LESSONS 65: budgets hold in the busiest state. The builder states the overrun but does not fix it, and no gate shows it, because the gallery measures demo.st.

Fix: Make a wrap cheaper (about 192 triangles each now: fewer segments, one strand) and take the rest from the static parts, so that muf 0xFFFF stays at or under 14,000. Measure that state in the kind's own checks.

### 3. (bug) The wedge cannot be seen from any place a player can stand, and a peal already running plays on through it.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/verify/w/w2_wedge.png: from the balcony the wedged and unwedged cells look alike; at 1.1 m, in mid-air, the wedge is one more pale spur among the spine's processes. From the stand (/tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/verify/v/v4_states_day.png) it is hidden. A wedge set two strokes into an eight-stroke peal: the arm had gone on to stroke 6 two seconds later (w/midwedge.json [2,6,8]), because the stroke loop in frame() never reads `held`.

Fix: Show the jam where it is made and where it is seen: a large dark-stained wedge at the drum's axle or in the elbow, the arm stopped at a clearly wrong angle against a tube, the pull's light dammed below it. In frame() end the peal (v.k = v.n) as soon as st.wedge is set.

### 4. (bug) A caught spindle and the alarm's stillness are told in words but not shown.

Evidence: DONE says 'The catch drops. The drum strains against it.' and the panel 'The spindle is caught. The drum strains against it and will pull free', but no st key carries it (spin_t is only in dev.proc), so the drum goes on creeping: `live` tests only pwK, on and wedge. The panel's alarm line 'Not a tube moves until it is calm' is untrue too: tubes sway and the drum turns as ever. LESSONS 72: what a text says must be there.

Fix: Publish one small st key (LESSONS allows it; name it in doc_delta.md), for example `still`: 0 free, 1 spindle caught, 2 alarm. Caught: the drum rocks against a visible catch. Alarm: the drum stops, the sway dies down, the arm folds. Or change the sentences.

### 5. (bug) The root bulb, the largest thing at the player's eye level, looks like wet satin cloth, not a grown machine.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/verify/v/v1_parts_day.png, v/v5_place.png and w/w1_joins.png: a pleated skirt with blown white highlights by day and by night, its top a flat disc whose strands pinch to a point like a draped tablecloth. In the hive the decks hide the crown from the floor, so this bulb and the drum are most of what one sees there. LESSONS 38(c): sinew and flesh matte and dry. The far version is another object, a smooth black cone with a white glare (w/w4_far.png).

Fix: Rebuild it as a root mass: overlapping ridged chitin scutes or ribBand buttresses running from the spine's foot down into the roots, dark and matte, no lathe with radial strands, no flat top (vertebrae and tendons rise through it into the drum's cradle). Give the far version the same outline.

### 6. (bug) Several parts hang on nothing or end in the open: it does not hold together as one organism.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/verify/w/w1_joins.png: the striker's collar is a glossy black ring floating round the spine with open air inside it; the tendon wraps of crown ribs 1 and 4 are zigzag wires standing in the air beside the ribs (seen in every wide view at the ring's edge); the spine's foot is a round pot with a black hole in its top; the lower vertebrae's processes end as sawn-off pipes. The crown's three webs are flat sheets with straight cut edges.

Fix: Join the collar to the spine (webbing or three bone struts to a vertebra); wind the wraps on the rib's real curve or drop them; replace the root boneKnot by a rootFlare the first vertebra grows from; close the processes with hooked tips; scallop the webs and tie their lower edge to the ring.

### 7. (bug) The tubes and the striker, the parts that give the kind its identity, look cheap.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/verify/v/v1_parts_day.png and w/w3_hand.png: sixteen nearly identical flat-faced staves with pentagonal heads, like wooden fence slats; the fluting and the promised splinted and mended tubes cannot be seen (design.md point 2). The hammer is a pale pitted bean; the forearm ends in a flat cut face beside it with three small claws standing off it. CLIENT 6.5 asks for ribbed tubes and a knuckled chitin striker.

Fix: Spend triangles here: ribbed or segmented tubes with real two-condyle heads, distinct wear, one splinted and one mended tube one can point out; darker, stained bone. Give the forearm a wrist knot from which three or four jointed fingers close round a ridged striker.

### 8. (bug) In the far version the drum is gone and the tubes hang in the air.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/verify/w/w4_far.png (tier 1 through a long lens): two bone discs float with nothing between them, and the sixteen tubes start 0.3 m below the ring with no hangers. shapes() throws the far dark skin away (f[1].dispose()), and with it the drum's barrel and the striker's arm.

Fix: Put a static barrel and the hangers into parts(far).base.chitin, which is drawn already (no new draw), and the arm's bones into the far bone skin. 2,892 triangles leave room under the 40 % limit.

### 9. (bug) A scrambled drum looks like a right one.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/verify/v/v4_states_day.png, last two cells: the loose pins move 5 cm along the drum and turn 0.34 rad; without the two pictures side by side nobody would see it. CLIENT 6.5 asks for the pins shown scattered, and the docs page says a third stand out of their rows.

Fix: Tilt and lift the loose pins at random angles, leave empty sockets in their rows, let some lie in the trough; show the player's own three rows on the drum while it is scrambled.

### 10. (minor) At night the machine is hard to read and a struck tube hardly stands out.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/verify/gal/carillon.png: at 30 m and 70 m it is a faint dark shape with specks and 0 beacons. In /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/verify/v/v3_peal_night.png the glyphs of resting tubes already burn at 0.47 (log.json), so the struck one differs little; the bands are small and near the mouths.

Fix: Let resting signs fall to about 0.15 and let a stroke light more of the tube (a second band, or a glow up the bore). Add a dim vein along the spine and ring that the far version keeps.

### 11. (minor) Some panel readings say what is not so.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/verify/p/panel_carillon_tab_machine.png: the chimes strip prints '35%' and '100' in cells too narrow for them, figures that measure nothing, and shows no chime numbers although the player must pick 'Chime 1..16' by them. The strokes ring's tip says 'Brightest first', but widgets.js draws a ring cell only on or off, and its needle follows the count of peals ever rung (st.call % 16), not the arm. The lamp says 'Swinging' while the text says the striker 'hangs ready'. 'Calls to' and 'For the next call' are cut off.

Fix: Send 0 or 1 for the chimes and show each one's number and state on its muffle button; drop 'Brightest first' or list the strokes in order; leave out `angle` or make it the arm's; name the lamp 'Ready'; shorten the two columns.

### 12. (minor) The 'Peal volume (what you hear)' slider does not change the peal.

Evidence: fx.js sounds the strokes at the distance's loudness; the setting changes only the hum afterwards (sound() in web/js/hollow/kind_carillon.js). The builder asked the owner of fx.js for it (needs.md), but the label is wrong until then. In sound(), the gain node `hum` is made and connected to nothing.

Fix: Until fx.js reads cfg.peal, call it what it is ('Ring-on of the tubes'); remove the unused node.

### 13. (minor) The gallery's 'working state' cell shows none of the working states, yet the review ticks it.

Evidence: KIND.detail looks at the drum, while demo.st2 sets a wedge, muffled chimes and a stopped machine, all overhead: in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/verify/gal/carillon.png it is the same picture as the close look. review.md ticks 'the working motion legible' and 'one organism ... no floating piece'. demo.st also carries `on`, which the server never sends for a new machine.

Fix: Aim `detail` so that the drum, the arm and a bound tube are in view, take `on` out of demo.st, and read the sheets again after the repair.

## Checked and right

* owncheck CLEAN (6 files); all ten commits signed
* No pose module: right for a fixture without places, so pose, height, outfit and hair checks do not apply; nothing imports one
* Near 9 draws and 13,956 triangles in demo.st; far 4 draws, 2,892 triangles; 0 bytes a frame from kind_carillon.js, no object made in 600 frames; frame() 0.005 ms
* Largest step of the watched glow strengths 0.2 a frame; junk values, effects on an unbuilt device and a tile without st.on give no error
* Placement: the ring, tubes and crown miss the decks and the bars in small and large hives (vertices tested against the generated cells); the middle agrees with the server's peal point
* The hammer reaches every one of the sixteen tubes (nearest approach 0-2 cm) in time with fx.js's 0.45 s strokes
* Power out: the glyphs, the pull and the webs go dark; nothing stays lit
* Muffled tubes are dark and visibly bound
* Content boundaries: nothing sexual, no person enclosed, no skull or face, no egg form in any picture or panel string; no control rings it

## Tests

* tests/test_hollow_factory_client.py (light): 1 FAILED: frame time of `memory`, another kind, 0.0748 ms under load
* tests/test_hollow_factory_client.py (timed, rerun): PASS
* tests/test_hollow_devices.py: PASS
* tests/test_hollow_panel.py --kind carillon: PASS
* tests/test_hollow_lines.py: PASS
* tests/test_hollow_words.py: PASS
* tests/test_hollow_shaders.py: PASS
* devkit demo/client/run.py --kind carillon: ALL OK
* tools/hollow_devices_gallery.mjs --kinds carillon (device, panel, fx): rc 0; every picture for this kind read (device sheet, four panel pictures, fx sheet)
* own shots: parts, night, peal, states, real cells, joins, wedge, hand, far, four panel tabs: read; findings above
