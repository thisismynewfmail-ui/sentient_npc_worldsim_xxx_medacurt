# WP-D5.1 censer, client and pictures: FAIL

## 1. (bug) While the haze lies, frame() allocates about 80 bytes a frame, and the whole scene goes over its heap bound. The gates miss it because demo.st has hz 0.
- Evidence: devkit demo/client/run.py --kind censer on a scratch copy whose only change is demo.st hz 0 -> 1, run twice: 'FAIL kind_censer.js makes 82.3 / 81.3 bytes a frame (0) [frame (kind_censer.js:275)]' and 'FAIL that scene: 303.8 bytes a frame (256)'. The same with g.h [2,6,4], [2,6,-8] and [-5,3,1] at hz 1. With hz 0 it is 0 bytes. The only extra code that runs is step 7, the puff loop.
- Fix: Make the puff loop allocation-free. Probable cause, not isolated: computed doubles passed to P.set / R.set / M.compose / toArray / lerp / glowStep are boxed. Write the billboard matrix (camera right/up/forward read once a frame, times size) and the tint straight into the instance arrays, with EXIT as a Float64Array. Set demo.st hz to 1, or run the check both ways, so the gate sees it.

## 2. (bug) The near budget is exceeded in both Shelf Ward galleries, and in every hall while it breathes. The reported 10 draws / 13966 triangles hold only for the demo's invented hang [2,5,1.5] with no haze.
- Evidence: The real g.h come from hive2/spots.py. shelf_s [2,6,4]: 14076 triangles with hz 0, 14128 and 11 draws with hz 1. shelf_n [2,6,-8]: 14146, and 14198 with 11 draws. pens [-5,3,1]: 12706 and 11 draws with hz 1. The demo hang with hz 1: 14018 and 11 draws. Limits: 10 draws, 14000 triangles. The gallery exits 2 with 'gates failed: near' on all three patched sheets (out/d5-censer-v/capcrack, pens, shelfn).
- Fix: Merge or drop one near draw (for example the cap into the near chitin when it is folded, or the veins and the seam into one glow) and free at least 400 triangles. Set H0 and demo.g to a real gallery hang ([2,6,4]) and measure all three halls with haze.

## 3. (bug) The haze is not breathed out of the gills. When a breath begins, 26 puffs fade in wherever the global clock puts them, most of them metres away, and at the end they fade in place. The machine's one act looks like fog switched on.
- Evidence: kind_censer.js step 7: p = D.time/LIFE + i/PUFFS, with no link to the breath's start. verify/haze_birth.mjs, with the frame's own path formula and a similar seeded spread, at three start times: 2-3 of 26 puffs within 1.2 m of the axis, 17-19 beyond 2.5 m, the farthest 6.1-6.5 m. Picture out/d5-censer-v/big/c6.png: separate smudges to the left and right, nothing leaving the slits. CLIENT 6.4 says 'born at the gills, drifting down and out over 120 s'.
- Fix: Keep an age per puff in a typed array. A puff is (re)born at its slit only while a breath is under way (from st.br / the fx until hz falls), leaves in a stream through the open slits during the two-second draw, then sinks and spreads. After the breath no puff is reborn; on a purge they are drawn upward and thin. A client that arrives mid-breath may start with spread ages.

## 4. (bug) The spine is a row of separate vertebrae with open air between them: the urn hangs on nothing. The first look rule (one organism, no floating piece) fails, yet the box is ticked in review.md.
- Evidence: out/d5-censer-v/big/spine.png (crop of the day cell) and out/d5-censer-v/shelfn/censer.png cells 5 and 9: six short drums with gaps nearly as tall as themselves. chainBone: vertebralArch pitch 0.22 with vert.h 0.115 times a scale of 1.3-0.55, and no cord through them. The far model does have a continuous sweep.
- Fix: Run a continuous sinew or cartilage cord through the centres, set the pitch close to the vertebra height so the bodies overlap or have discs between them, and bind the top two into the root and the last into the jaw with tendonWrap.

## 5. (bug) Touching any one look recolours the whole machine. A new tile has cfg {}, so the seams are drawn green (#5dff8a) and the haze #b48cff, while the panel says the light hue is #e6a861 and the haze tint #c9a8e8. The first slider moved writes every default, and the lectern turns amber and the haze pale. 'Light hue' also never reaches the ember, the machine's main light.
- Evidence: verify/looks.py: clean_cfg(C, {'ember':0.6}, {}) returns lk_hue '#e6a861' and haze '#c9a8e8' too. The picture out/d5-censer/tall2/panel_censer_t3.png shows 'Light hue #e6a861' beside green seams. In build(), v.coalC and BEAM are the constant AMBER.
- Fix: Use the panel's defaults when cfg lacks the key: haze '#c9a8e8' (or change the Cos default and the Hive preset to '#b48cff') and the lit glow '#e6a861'. Let the ember and veins follow lk_hue. If the untouched glow hue cannot be set from the kind file, drop looks={'lk_hue':...} so panel and drawing agree, and put the framework gap in needs.md.

## 6. (minor) The lectern reads as furniture: a square box on four splayed legs with two posts standing up behind it, that is, a chair or a stool. The design asks for a lectern grown of the same spine. It is what the player stands at.
- Evidence: out/d5-censer-v/big/c1.png, c12.png and far.png (at 30 m it is plainly a chair). statics(): BoxGeometry 1.07 x 1.02 x 1.07 with four mirrored corner sweeps, and only the back two rise. 06_look.md 6.1 rejects 'legs under a table top' and 'furniture kit'. The side plates are black on black and do not break up the box.
- Fix: Drop the four legs and the paired horns. Grow one off-centre vertebral trunk out of a flared root that swallows the block, with 3-5 unequal ribs gripping a small tilted reading slab, and carry the trunk's tip on as the guide of the cord. Break the four-fold symmetry.

## 7. (minor) The ember reads as the filament of a decorative bulb in a lantern: flat orange lines crossing in regular lozenges between two straight rails, with visible corners. 06_look.md gives the Censer 'not a lantern' and rejects 'neon tubes, lantern flasks'.
- Evidence: out/d5-censer-v/big/c9.png and c10.png. bodyGlow(): two mirrored 3-sided sweeps of 9 segments a slit crossing each other, plus two edge lines. Ribs and tines also show hard kinks in the same cells, and the smoked glass is a clean jar of flat purple.
- Fix: Hide the bright line: a soft coal deep behind the black column, seen only as rim light on the inner blades, with one branching, uneven vein instead of the mirrored pair. Let light catch the haze in the slit during a breath. Move the freed triangles to rib and tine segments.

## 8. (minor) At 30 m by night the machine nearly vanishes: dark bone and black chitin on a dark hall, with only two thin slits. The 30 m rule asks for a pale unbroken contour. The builder left this box open. Braked, capped or without power it is almost invisible.
- Evidence: out/d5-censer-v/all/censer.png cell 7; capcrack/censer.png cells 7 and 8. The coal's halo grows only beyond 20 m and is still faint at 30 m.
- Fix: Give the far read a pale continuous edge (the closed spine and two heavier ribs in lighter bone) and a small constant state light on the spine root or collar that stays when it is capped.

## 9. (minor) The haze disappears at once when the viewer passes 48 m, although it is the largest thing in the hall.
- Evidence: The puffs hang in v.att, and devices.js _updateDev sets dev.va.visible = (tier === 0). Fixture 'full' is 48 m. out/d5-censer-v/shelfn/censer.png: strong haze at 30 m, none at 70 m with the same hz 1.
- Fix: Fade the puffs' uI by distance inside the kind (for example 1 at 36 m down to 0 at 46 m, through glowStep) so nothing is cut at the tier edge.

## 10. (minor) The hands and the words have no motion behind them. A Keeper 'pulls the chain', but the lever and the cord are static geometry. Cracking says 'Amber runs down the roots and away through the grate', but nothing runs, and the resin is drawn violet. Purging says 'High vents grind open', and no vent is drawn.
- Evidence: The lever and cord are swept into statics() and frame() never moves them. klines/censer.py DONE crack / purge against build() / frame(). LESSONS, decisions: 'Words follow the machine'.
- Fix: Make the lever and its ring a small moving part (merged so no draw is added) that dips when a breath begins, and send a shiver up the cord. Either draw a thin run of resin while the cracked glass drains and match its colour name, or rewrite the two lines to what is seen.

## 11. (minor) In the deep pens the cord passes through rock: its knuckle and top length are inside the solid block over the console, because the lectern's own ceiling is a cell lower than the hang cell's.
- Evidence: verify/cord.py on a medium harvest hive (seed 1234): pens_d1 anchor [-11,-14,33], hang [-16,-11,34]: 21 of 60 points of the rise and 6 of the run lie in the solid cell (-11,-11,33). The two galleries are clear. A sampled ring of the foot also grazes solid cell (-16,-12,35), marginally.
- Fix: In the low variant put the knuckle under the console's own ceiling (3 cells above the anchor), lead the cord out from under it toward the hang and then up to the root, and check with verify/cord.py.

## Checked and right
- All six commits are signed; owncheck CLEAN (6 files). pose_censer.js is absent: the kind holds nobody, so there is no pose, outfit, hair or clipping case to judge.
- Content boundaries in the pictures I read and the client text: nothing sexual or reproductive, nobody enclosed, no egg, skull or face; the foot is three pointed hooks. The Wright's hands go only to the port and lever.
- Panel in the browser: tabs, the brake then cap sequence, crack, canister and looks are legible and laid out without overlap. No player verb starts a breath or thickens the haze.
- Capped (shutters over the gills, ember out), cracked (dark branching crack) and the small pens body draw and read correctly in patched sheets; power failing dims without vanishing at close range.
- Light rule: largest glow step 0.2. Junk states, a device not built and sound nodes all pass. The swing root and gill height match the server's haze origin in the galleries (6.1 m over the floor).
- Haze reaching about 6 m although the server's reaches 10 m: declared by the builder, not counted as a finding.

## Tests
- hollow_devices_gallery --kinds censer --sheets all (as committed): exit 0, no gate failed: 10 draws, 13966 triangles, far 4 / 1858; device, panel and sequence sheets read
- the same gallery, device sheet, scratch copy with real g.h and states (capped/cracked, pens, shelf_n): exit 2 on all three: near budget exceeded
- devkit demo/client/run.py --kind censer (as committed): ALL OK
- devkit demo/client/run.py, demo hz 1 / real g.h: FAIL: draws, triangles and heap, see findings 1 and 2
- test_hollow_shaders, panel_client, biomech, standins: PASS
- test_hollow_factory_client: RED, 1 line (arbour's pose), not the Censer's; the builder reports the same on factory-next, I did not rerun the base
- verify/haze_birth.mjs, verify/looks.py, verify/cord.py: show findings 3, 5 and 11

## Notes
Not done: no run in a real world session, so the hall's own light, the women under the haze and the sound by ear were not judged. The Hive, Machine (tall) and Looks views: I read the builder's own pictures of Machine and Looks, not Hive; fx.png, the empty-panel sheet and the people sheets were not read. Server-side suites were left to the other verifier. The state variants were rendered from a scratch copy with only H0, demo, view and detail changed. Pictures are in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d5-censer-v/ (big, capcrack, pens, shelfn, all).
