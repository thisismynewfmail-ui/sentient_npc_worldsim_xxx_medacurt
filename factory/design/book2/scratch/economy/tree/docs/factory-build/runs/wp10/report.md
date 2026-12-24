# WP-10 Part library, materials, shaders (CLIENT, I-B) - builder report

Branch `fp/wp10` (worktree `.claude/worktrees/fp-wp10`), base `factory` @ `5444a31`. Seven signed commits:

| commit | what |
|---|---|
| `eaa501d` | textures.js: the bio layers (`bioLayers`, CLIENT 2.1/2.6) - 20 layers in one array |
| `1149fd4` | biomech.js: the part library (CLIENT 1) - the sweep, the generators, mergeX, flex tubes, ribbons, assemblies |
| `2af92ec` | bmat.js: materials v2 and the new shaders (CLIENT 2.2-2.7) - bio array, VERT2 defines, fluid, vein, glyph, crowd |
| `d5c2c99` | fixes from the first sheets read in Chromium (plaque tokens, rib section, vertebrae, cable gaps, seats, textures) |
| `7641139` | test_hollow_biomech (CLIENT 11.1 #2) + a clipped-layer gain fix + a banned word out of the shader text |
| `99cb142` | test_hollow_shaders (CLIENT 11.2) + a glyph program that failed to compile (a reserved word) fixed |
| `eb1bcd3` | second visual pass: hive-green edges, lamp sheen, lamps through membranes, sloping ribs, stacked spines |

Files (exactly the package's list; `owncheck.py` CLEAN, 5 files): `web/js/hollow/biomech.js` (+967), `web/js/hollow/bmat.js`
(+742 / -77), `web/js/textures.js` (+199), `tests/test_hollow_biomech.py` (new, 399), `tests/test_hollow_shaders.py` (new, 367).
`devices.js` is untouched (WP-09 -> WP-18 own it): everything is reachable from today's hub with no change there
(`deviceTextures()` now returns `bio`, `makeMaterials(U, tex)` puts it into `U.uBio`, `makeUniforms()` carries the lamps).

## What was built

**CLIENT 1, the part library (`biomech.js`)** - the existing kit (xf, box, cyl, tube, merge, ...) unchanged, plus:
* `sweep` with parallel-transport frames (a closed ring's leftover twist spread so it meets itself), profiles (`FLAT`,
  `RIBBED`, any function or point list), twist, knots, caps, explicit ring positions, normals leaning with the radius;
  `frames`, `latheX` (smooth normals from the profile, a repeated point for a crease), `mergeX` (keeps `aT aW aR aK`).
* Generators: `ribTube`, `vertebra`, `vertebralArch` (spaced by each vertebra's own size), `ribCage` (tall thin ribs
  rising out of the spine and sweeping down and forward; `axis: 'z'` a trough, open side up), `sac` (lobes, pinches,
  squareness, seeded veins - `{sac, veins}` with veins), `piston` (`{body, rod, gasket}`), `bellowsGeo`, `vessel`
  (`{glass, fluid, cap}`), `ringTube` (in the xz plane), `gland` (`{bulb, duct}`), `tendril`, `tendrilBundle`, `plates`,
  `spar`, `cable` (gaps between strands for a glowing core; `{strands, sheath}` with a sheath), `glyphBand`, `lamp`
  (`{bulb, core, cage}`), `capsule` (audit A4: `{shell, hatch, pad, rim}` - an opaque ribbed hull, a hatch that slides
  along its side, a padded upright seat), `iris` (`{blade, ring}`), `seatGeo` (CLIENT 5.2's eleven seats, `SEAT_DEFS`,
  `{frame, pad, back, hinge}`; knuckled legs curving to splayed feet, pillow cushions, a vertebral spine up the throne;
  no `hammock` - audit A3 - a request for one gets a couch), `filaments`, `coral`, `horn`.
* Paths: `pathArc`, `pathHelix`, `pathCatenary`, `ringPoints`, `around`, `withAttr`.
* CLIENT 1.4 / 1.5: `flexTubes(n, seg, radial)` and `ribbonStrips(n, seg)` own their buffers and rewrite them in place
  (`set/hide/commit`; no allocation after making); `spanMatrix`, `ik2` (two-bone reach, nothing allocated), `armChain`,
  `seatRow`, `ribArch`.

**CLIENT 2, materials and shaders (`bmat.js`)** - every existing export kept with its name and behaviour:
* `bioTexture()` / `deviceTextures().bio`: the bio layers as one `DataArrayTexture` (mipmapped, repeating, no colour
  space) that every lit material samples (`uBio`); `bioLayer(name)`.
* Lit v2 (`LIT`, the table of CLIENT 2.2 plus `cart`): the painting over the procedural base, derivative-bump relief,
  wrap and a red rim for soft tissue, a thin-film sheen on chitin, a cool rim on cartilage, the lamps' light and glints
  (a sharp glint and a broad sheen), the hive's green on every edge.
* `VERT2` with defines `BREATHE PERI SWAY SKIN BATCH GROW USE_T USE_R`; `materialVariant` / `S.m.mv(name, defines)` makes
  a variant from the material's recipe (never `clone()`, which would copy the shared uniforms) and keeps it in `S.m`
  (so `DeviceVisuals.dispose` disposes it). `VARIANTS` per family.
* New programs: `FLUID_FRAG` (CLIENT 2.4's, plus depth, two-octave flow grain, bubbles along a tube and across its
  section), `VEIN_FRAG` (beads and a front along metres; per-type `uTp/uTq` from `CONDUITS` by `aK`; the light rule
  clamped inside the shader: beads <= 0.4 m, <= 2 a second at a point, contrast <= 0.45), `GLYPH_FRAG`, `CROWD_VERT/FRAG`;
  `GLOW_FRAG` modes for corona, filaments and haze; `imp` on the points program (`uMinPx` 1.5).
* Lamps: `uLamps` (vec4[6]) and `uLampC` (vec3[6]) in `makeUniforms`; `stepLamp(U, slot, id, x, y, z, want, col)` moves a
  strength at most 0.2 a frame and fades a slot out before it moves to another lamp; `lampThrough` lights membranes from
  behind.
* `FLUIDS`, `CONDUITS`/`CONDUIT_TYPES`, `setWord(dv, tokens)`, `PROGRAM_FORMS`, `warmScene(m, {all})`.

**CLIENT 2.6 / integration P-6, the glyph script** - painted from WP-04's `panel_math.js` `GLYPHS` (CONTROLS 2.13), no
`lockGlyphs`: each of the 18 zone glyphs is a distance field in its own 32 x 16 half-layer and colour channel of
`bio_glyph0..2` (`GLYPH_TEX` documents the layout); the shader overlays a token's three zone fields, and draws the
numerals (ring and dots) and the minus from the same table's numbers. `bio_glyph3` is a carving of the script for bone
slabs. The dais's v1 glyph strip (a canvas) is now painted from the script too. `textures.js` takes the table as an
argument (`bioLayers({glyphs})`) and imports nothing of the Hollow - test_hud's Node harness copies `web/js/*.js` only.

## Commands and results (all through `hrun wp10 ...` from the worktree root; logs under `runs/wp10/logs/`)

Final runs on `eb1bcd3`:

| command | rc | time | result |
|---|---|---|---|
| `hrun wp10 light 120 tests/test_hollow_biomech.py` | 0 | 0.9 s | 24 ok, ALL OK (budget < 4 s) |
| `hrun wp10 browser 600 tests/test_hollow_shaders.py` | 0 | 4 s | 11 ok, ALL OK: no shader error, `gl.getError() == 0` in every phase, **31 programs** (<= 32) over the 14 kinds + the warm-up scene (119 objects) + 47 parts; every part covers pixels; plaques 37 vs 81 differ in 486 px, the same token 0 px; fluid level 990 -> 329 px at level 0.25; coral 255 -> 65 px at growth 0.3; a face darkens the head 654111 -> 623990 |
| `hrun wp10 light 300 tests/test_hollow_devices.py` | 0 | 1 s | 57 ok, ALL OK |
| `hrun wp10 light 300 tests/test_hud.py --no-browser` | 0 | 0 s | 29 ok, 0 failures |
| `hrun wp10 light 300 tests/test_hollow_words.py` | 0 | 4 s | 19 ok (my GLSL and layer names scanned as string literals) |
| `hrun wp10 light 300 tests/test_hollow_people.py --no-browser` | 0 | 1 s | 73 ok |
| `hrun wp10 light 300 tests/test_hollow_ufo_client.py` | 0 | 1 s | 46 ok |
| `owncheck.py --repo <wt> --base 5444a31 --head fp/wp10 --allow runs/wp10/allow.txt` | 0 | - | CLEAN (5 files) |
| `git merge-tree --write-tree factory fp/wp10` (factory @ `feec39f`, WP-08 and WP-09 in) | 0 | - | no conflict |
| the same six suites on that merged tree, exported to scratch with `git archive` | 0 | - | all green (devices, biomech, people, hud, words, shaders) |

Baselines before any change (`5444a31`): test_hollow_devices and test_hud --no-browser green.

What the suites caught on the way (each fixed in the commit named): every glyph plaque drew the same glyph (three defines
`USE_INSTANCING_COLOR` only in the vertex prefix; VERT2 now hands the fragment `vIC`) - `d5c2c99`; a detail layer whose
bright pixels clip lost its mean (0.36) - `7641139`; the word `strip` inside shader text (audit A2's scan reads template
literals) - `7641139`; `half` is reserved in GLSL ES, so the renamed glyph program failed to compile - `99cb142`;
winding and a NaN weight in the first draft of the generators (sac, ringTube, glyphBand, iris, plates, filaments; a
stalk-less sac) - before `1149fd4`.

## The pictures read (saved in `runs/wp10/sheets/`; tool `runs/wp10/tools/parts_gallery.mjs` + `parts_page.mjs`, output
outside the repository, 1200 x 600, SwiftShader)

* `bio_layers.png` - the 20 layers 8x and the glyph fields per channel: the zone glyphs read as CONTROLS 2.13's strokes
  (checked slot by slot against the table); the afraid face redrawn after the first sheet (it read as crosshairs).
* First pass (`first_pass_bones.png`, `first_pass_hall.png`) - judged not good enough: bone read as olive camouflage
  (the wall painter's bands tiled across thin parts, too much contrast), vertebrae floated apart like discs on a stick,
  ribs were flat bands lying flat (a coil), the keystone vertebrae crowded, the lung sacs white (a gallery bug), plaques
  all one glyph (a shader bug), conduit cores invisible in opaque sheaths, the hall flat.
* After two passes (`*_t0_6.png`, `*_t3_1.png`: two moments, so breathing, flow, growth and hatch movement show):
  `bones` - a stacked tapering spine, a ribcage whose ribs slant down and forward, the ribbed arch, an IK arm reaching,
  a chitin ratchet ring, a nine-blade iris; `soft` - translucent veined lungs breathing in a cage under a cartilage
  trachea, an amber gland lit from within on a peristaltic duct, a travelling-wave bellows beside a piston, broth pods
  under skin, coral growing (and a flask of bloom with coral inside), a nerve bundle with glowing filaments; `glass` -
  vessels whose fractions part (blood under amber serum, ichor lit of itself), orrery rings with a red outer and gold
  inner band, caged lumen lamps, a column of sap with rising bubbles, a rack of haem flasks, the v1 Lumen Gland and a
  resin shell; `light` - a braided cable, conduit cores (amber, green, red) glowing through cartilage sheaths with a
  travelling front, a glyph ring spelling the Orrery's name and a floor ring, a lintel of plaques reading a word and two
  numbers, a horn breathing haze before a corona, the crowd's four stand-ins (clothed; faces 0-3); `seats` - throne,
  couch with its tilted back, deep throne, spine seat, bench, bed, trough (a ribcage on its back, open upward) and the
  transit car with its hatch slid back; `hall` - a composed dark hall: bone arches, a flesh wall with a red corona
  behind the orrery over its couch, backlit lungs in their cage, caged lamps, a glyph ring on a glossy chitin floor,
  flasks, vertebral pillars, cables overhead. Content gate read on every sheet: nothing sexual or reproductive, no
  person in any picture but the clothed crowd boxes, no gore (blood only in glass and tubes), no sling, the car opaque.
* The 14 kinds of today on materials v2 (`v1_maw_on_materials_v2.png`, `v1_cradle_on_materials_v2.png`, from the repo's
  `tools/hollow_devices_gallery.mjs --kinds maw,organ,frame,cradle,cocoon,dynamo`, "no browser errors"): recognisable
  against WP-07's pictures - the same forms and palette, a little more gloss and grain.

## Deviations from the plan / design (with reasons)

1. **Glyph layers** (CLIENT 2.6's "12 glyphs, 3 a layer in 10-px columns" and `lockGlyphs`): replaced, as integration
   P-6 requires, by CONTROLS 2.13's 216 composites + numerals: 18 zone distance fields packed into the four glyph
   layers (layout in `GLYPH_TEX`), numerals and the minus drawn from the table's numbers in the shader. A plaque's token
   is its instance colour's red x 255 (not x 11); its strength the green.
2. **Programs**: all lit materials are drawn two-sided (the design's table has metal, throat and resin one-sided) and the
   glass, membrane and resin passes share one program each (each pass discards the other side by `uSide`), so the
   program count stays inside 32 with the instanced forms today's kinds use: 31 in all (`PROGRAM_FORMS`). The margin is
   one: a new form (a lit instanced mesh with colours, a new define) needs a program counted against it.
3. **`GROW` variant** added to the lit family (CLIENT 1.2 says "the shader reveals `aT < uGrow`" for coral but 2.7 lists
   no such program); `SWAY` forms (lit, glow) are in the budget.
4. **Vertex counts** are pinned to the implementation (+/- 25 %), not to CLIENT 1.2's estimates: the ribbed tube keeps
   four rings a rib (~2x the table: a rib needs its crest), the vertebra its processes (~300 vs ~210), bellows smooth
   folds (759 vs ~350), lamps a full cage (~726 vs ~380), the iris ring two sweeps (637 vs ~300).
5. **`capsule`** follows audit A4 (an opaque car with a sliding side hatch: `{shell, hatch, pad, rim}`) instead of CLIENT
   1.2's two shells splitting at a seam; **`seatGeo`** has no `hammock` (audit A3).
6. **`sac` with veins** returns `{sac, veins}` (as CLIENT 1.2 says); without veins a geometry. `ringTube` lies in the xz
   plane (round y).
7. **`D._flex` / `D._ribbons`** (CLIENT 1.4) are methods of `DeviceVisuals` (devices.js, WP-18's): the owned-buffer
   tubes and ribbons are here as `flexTubes` / `ribbonStrips` (pure, tested), for WP-18 to wrap in one mesh each.
   Likewise the hub's per-frame lamp writing and `compileAsync(warmScene(S.m).scene, camera)` are WP-18's calls; the
   pieces they need are here and tested.
8. **Lighting values**: bone's `uGloss` 0.15 -> 0.32 and `uTexK` 0.45 -> 0.40 (a polished sheen; the banding of the wall
   painting softened by a contrast factor in the layer); the hive-green rim slightly stronger for every lit material.
   The 14 kinds change accordingly (read: still recognisable).
9. **`test_hollow_shaders.py`**: the design's "every kind" means today's 14 (the 33 arrive with WP-18 and the waves);
   the world terrain shader with the living-hall uniforms is WP-25's and is skipped by name.

## Notes for the verifier and the coordinator

* Content observation outside this package: the v1 **Hush Cradle** (devices.js) draws its occupant inside a translucent
  membrane chrysalis; the picture gate's new line "no person enclosed in a fleshy sac or pod" (audit A3, WP-27) may
  apply to it. Not changed here (not my file); flagged for the coordinator.
* The program budget is 31 of 32 (`PROGRAM_FORMS`; the shader suite measures it with the real renderer): WP-18 and the
  kinds should reuse forms (e.g. avoid a new lit-instanced-with-colour form, or retire one).
* Conduit sheaths that should show their core: use `membB/membF` with the cartilage tint (the `cart` lit material is
  opaque). The light rule for beads and fronts is enforced inside `VEIN_FRAG`.
* `stepLamp` is the way to write the lamps (the light rule and the slot handover are in it and tested).
* Browser runs of mine held the browser lock through hrun; one run saw the kernel kill a process for memory while it
  waited (no effect on my results; the machine is shared).
* Scratch tools (never in the repository): `runs/wp10/tools/parts_gallery.mjs`, `parts_page.mjs` (sheets),
  `check_parts.mjs`, `bio_sheet.mjs`, `png.mjs`, `stage.sh`.


---------------------------------------------------------------------------------------------------------------------

## Repair round (after the verifier's FAIL: 1 MUST, 2 SHOULD, 4 NIT)

Seven more signed commits on `fp/wp10` (base still `factory` @ `5444a31`), each with the attribution lines; the same five
files (`owncheck.py --base 5444a31 --head fp/wp10`: CLEAN, 5 files); worktree clean; `git merge-tree --write-tree factory
fp/wp10` clean against `factory` @ `2fd10a5` (WP-05, WP-08, WP-09 in).

| commit | finding | what |
|---|---|---|
| `eb5e260` | 1 (MUST) | `capsule`: a transit car the upright seated captive fits in |
| `b21e15e` | 1 | test: the car measured against person.js's seated figures |
| `725575b` | 2 (SHOULD) | `stepLamp`: junk lamp values degrade, never break every lit surface |
| `5c49eee` | 3 (SHOULD) | `seatGeo`: the couch's hinged back keeps its cushion apart from its bone; `seatRow` |
| `9f56a8e` | 4, 6 (NIT) | VEIN's front clamped and watched (`uInner`); every kind checked for pixels, draws, triangles |
| `9daac97` | 5 (NIT) | test: CLIENT 5.2's seats pinned as literals and measured from the geometry |
| `1e677e1` | 7 (NIT) + notes | odd inputs finite (sac r 0, deep neck, camera-less ribbon, SKIN clamp); counts printed, table amended |

### Each finding: confirmed, fixed, proved

1. **MUST - the car could not hold her (confirmed).** The verifier's `probe_capsule_fit.py` rerun on `eb1bcd3`: crown
   0.49-0.74 m through the roof (roof 1.017 m, seat 0.42 m). Measured again with the real HumanModel seated upright (torso
   and head straight, arms hanging, knees up: hips 2.0, knees -2.05): a 1.85 m woman reaches 1.30 m over the seat, 1.46 m
   with a top bun, her arms 0.45 m to each side, her feet 0.11 m below the seat. **The verifier's suggested r 0.69 inside
   the 0.75 iris does not work** once the head's width, the feet's width on the floor and the rib crests count: the
   smallest circle round her seated silhouette alone is R 0.76. So the car is sized from the figures and its passing
   radius is exported for D1.6's iris (doc delta 4). New car: a round pneumatic carrier (cabin R 0.85, 2.3 m, blunt
   ends, two sealing rings, chitin bands, sled runners), a hatch that slides round the hull over the roof (its pivot the
   axis: `rotation.z` 0..`dims.slide` 2.08 rad), an opening 1.00 m long from a 7 cm sill to 1.48 m over the floor, a
   ribbed floor, and a low padded seat (`SEAT_DEFS.capsule` h 0.11, `low`) - upright, knees up (errata 5.3). Returns
   `{shell, hatch, pad, frame, dims}` (`dims`: R, len, axis, seat frame, floor, opening, slide, passR 0.925). Proof: the
   suite seats 1.50 / 1.67 / 1.85 m figures with a top bun, two buns and a braid - every vertex at least 3 cm inside the
   hull (closest 0.040 m, the 1.85 m woman's foot; crowns up to 1.647 m under a 1.70 m roof), feet on the slats; the
   hatch covers the opening at rest and clears it slid open; nothing past `passR` (inside the station's 0.95 m tube).
   Red before: the old car errors (no dims); mutations R 0.80 (head 6 cm through the roof), seat 0.42, no opening cut -
   each caught. Clothed women from the registry (24, every hair, hats including hoods) scaled to 1.85 m also fit (>= 1.8
   cm; 3.9 cm without a hood) - except a long skirt's hem, which person.js drapes straight down through any floor
   (WP-26/WP-19 note, doc delta 4). Pictures: `sheets/repair_car_t0_6.png`, `sheets/repair_car_big_t1_2.png`.
2. **SHOULD - one NaN lamp blacked out everything (confirmed):** `nan_lamp.mjs` on `eb1bcd3` printed NaN / NaN / NaN;
   after the fix `0 / 0 / 1` (recovers). `stepLamp` now counts a strength that is not a number in 0..1 as 0, fades a slot
   whose lamp has no finite place, ignores a colour that is not a finite THREE.Color, ignores junk slots and missing
   uniforms, and repairs a slot holding a bad value. Test: 120 frames of NaN, infinities, strings, null, objects, junk
   places, colours and slots - strengths in 0..1, at most 0.2 a frame, places and colours finite, junked and poisoned
   slots light again; still no allocation in the 600-frame loop.
3. **SHOULD - the couch's back cushion merged into bone (confirmed:** `seatRow('couch', 3, 0.8).frame` 6681 = 3 x 1472 +
   3 x 755**).** `seatGeo` returns `back` (bone) and `backPad` (cushion) on one hinge; `seatRow` puts each back's bone in
   `frame` and its cushion in `pad`. Test: the back has no sac in it (no `aR`), `backPad` is the sac, a row of three holds
   3 x (frame + back) and 3 x (pad + backPad) vertices (6120 / 1122); red on the old code. Picture:
   `sheets/repair_seats_t0_6.png` (the couch and a row of couches with red back cushions).
4. **NIT - VEIN's front unbounded and unwatched (confirmed in the source).** Width clamped 0.05..0.4 m and strength
   0..1 in the shader; the strength renamed `uInner` (watched by CLIENT 0.2 #2's names; CLIENT 2.4's `uFrontI`); default
   width 0.4. test_hollow_shaders draws a front asked 50 strong and 10 m wide: the same picture as 1 strong, 0.4 m (max
   pixel difference 0); with the clamps removed 236 values differ (FAIL).
5. **NIT - seat heights compared with themselves (confirmed: couch 0.65 stayed green).** The test pins CLIENT 5.2's table
   (heights, back angles, arm rests, the board's raised head; hammock gone per A3; the car's seat 0.11 per errata 5.3)
   and measures each seat's geometry: cushion top, the back's angle from its struts' slope, the arm rests' top and width.
   Mutations caught: couch 0.65, deep back 0.3, chair arms 0.76, a generator doubling every back's lean.
6. **NIT - kinds not checked for pixels (confirmed).** Each kind is drawn near with its group shown and hidden: >= 200
   changed pixels (least: cradle 641), draws and triangles printed per kind. A lit program outputting black fails it
   (loom 23 px, cradle 0, vine 0).
7. **NIT - counts pinned to the code (confirmed).** Kept the geometry (the extra vertices are the ribs' crests, the
   vertebra's processes, the bellows' smooth folds, the lamp's cage, the iris lip, and now the car's cabin); the measured
   counts at both qualities are printed by the suite and given to the kinds as CLIENT 1.2's amended table (doc delta 3),
   so the +/-25 % check now guards that table. The verifier's robustness notes, each red on the old code, are fixed: a sac
   of size 0 or junk is finite (no NaN `aR`), a vessel neck deeper than the vessel keeps its bottom (no throw), a ribbon
   with no camera or seen along its length keeps its width, VERT2's SKIN index is clamped to the 24 bones.

### Commands and results (all through hrun as wp10; logs under runs/wp10/logs/)

| command | rc | result |
|---|---|---|
| `hrun wp10 light 120 tests/test_hollow_biomech.py` | 0 | 33 ok, ALL OK in 0.9-1.9 s (budget < 4 s) |
| `hrun wp10 browser 600 tests/test_hollow_shaders.py` | 0 | 13 ok, ALL OK in 4 s: no shader error, `gl.getError()` 0, 31 programs, every kind's pixels |
| `hrun wp10 light 300 tests/test_hollow_devices.py` | 0 | 57 ok |
| `hrun wp10 light 300 tests/test_hud.py --no-browser` | 0 | 29 ok |
| `hrun wp10 light 300 tests/test_hollow_words.py` | 0 | 19 ok |
| `hrun wp10 light 300 tests/test_hollow_people.py --no-browser` | 0 | 73 ok |
| `hrun wp10 light 300 tests/test_hollow_ufo_client.py` | 0 | 46 ok |
| the same seven on the merged tree (`git merge-tree --write-tree factory fp/wp10`, factory @ `2fd10a5`, exported) | 0 | 33 / 13 / 57 / 29 / 19 / 101 / 46 ok |
| `owncheck.py --repo <wt> --base 5444a31 --head fp/wp10 --allow runs/wp10/allow.txt` | 0 | CLEAN (5 files) |
| mutations (scratch copies under out/wp10/repair/mut) | - | every one named above caught |

### Pictures read in this round (runs/wp10/sheets/, from runs/wp10/repair/gallery.mjs + car_page.mjs, SwiftShader)

* `repair_car_t0_6.png` - the car closed (an opaque ribbed carrier, hatch shut), open with a seated woman (1.67 m) and the
  tallest (1.85 m, top bun), and front cut-aways at 1.50, 1.67 and 1.85 m: every woman inside the round cabin with room
  over her head, knees up, feet on the floor. The first render had unclothed figures (an empty outfit): discarded and
  redrawn with the registry's own clothes (the people gallery's way); every woman in the saved sheets is dressed.
* `repair_car_big_t1_2.png` - the car large: closed (the hatch's edge, the rails, the seals, the green-edged chitin
  bands), and the hatch slid open round the roof with a woman seated upright, knees up.
* `repair_seats_t0_6.png` - couch (hinged back, bone and cushion), throne, deep, seatN, the car's low seat, a row of three
  couches with their cushions. Content gate on all three: clothed, neutral seated poses, no sac or pod round anyone (an
  opaque car with a sliding hatch, A4), nothing sexual or reproductive, no gore.

### Deviations added in this round

9. The car is larger than CLIENT 6.31 assumed (R 0.85, passR 0.925 m) and does not pass its 0.75 m iris: no car that
   holds the tallest captive seated upright can (smallest enclosing circle R 0.76). D1.6 sizes the iris from
   `dims.passR` (doc delta 4). The car's API changed: `{shell, hatch, pad, frame, dims}` (no `rim`: the opening's frame is
   in `frame`); its hatch slides round the hull about the axis instead of back along z (a hatch sliding along z would
   leave a tapering hull).
10. `SEAT_DEFS.capsule` is 0.11 m over the car's floor with a 0.10 back (CLIENT 5.2 had 0.42 and "curled": errata 5.3).
11. VEIN's front strength is `uInner` (CLIENT 2.4 `uFrontI`) so the light-rule watch sees it.

### Notes for the coordinator (new in this round)

* For D1.6 / WP-18: the car's placement, iris and transit drawing (doc delta 4).
* For WP-19 / WP-26: the throatway pose's angles; a long skirt's hem drapes through the car's floor (person.js `Skirt`
  ignores floors) - the pose or the skirt must keep it over `dims.floor`.
* `biomech.SEAT_DEFS` and WP-19's `poses.SEATS` remain two tables; the biomech test pins the design's values, so a
  drift in either shows when the people suite compares them.
* Repair scratch (never in the repository): `runs/wp10/repair/` (probes `envelope.mjs`, `carfit.mjs`,
  `carfit_clothed.mjs`, the gallery `gallery.mjs` + `car_page.mjs`, `stage_mjs.sh`); outputs `out/wp10/repair/`.
