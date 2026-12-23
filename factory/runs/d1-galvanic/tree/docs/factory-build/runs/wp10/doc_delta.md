# WP-10 doc delta (plan 4.6) - for the I-B closer

Two shared docs: `docs/client.md` (the Hollow's machines) and `docs/testing.md` (the suite table). Nothing else.

---------------------------------------------------------------------------------------------------------------------

## 1. `docs/client.md`, section "The Hollow's people and machines (`web/js/hollow/`)"

### 1a. Insert after the bullet that begins `* **Devices** (`hollow/devices.js` `DeviceVisuals`, ...` (before `* **Ships, ropes, effects**`)

Old text: (none - a new bullet)

New text:

```
* **The part library** (`hollow/biomech.js`, CLIENT 1): one vocabulary every kind's model is made of, pure generators
  in metres in the kind's own frame (origin the anchor cell's floor centre, `-z` its facing), uv in metres, and the
  attributes the animated shaders read - `aT` (along the part, 0..1 or metres), `aW` (how far a vertex moves: 1 free,
  0 at a seam or root), `aR` (across a tube's section), `aK` (a rib's, vertebra's, plate's or strand's index). `sweep`
  (rotation-minimising frames, profiles `FLAT`/`RIBBED`, twist, knots, caps, closed rings) under `ribTube`, `vertebra`,
  `vertebralArch` (vertebrae spaced by their own size), `ribCage` (ribs sloping down and forward; `axis: 'z'` lays it
  open-side-up as a trough), `sac` (lobes, pinches, a squareness, seeded veins), `piston`, `bellowsGeo`, `vessel`,
  `ringTube`, `gland`, `tendril(Bundle)`, `plates`, `spar`, `cable` (strands with gaps a core shows through, an optional
  sheath), `glyphBand`, `lamp`, `capsule` (the Throatways' transit car - audit A4: a round, opaque, ribbed chitin
  carrier with two sealing rings and sled runners, a hatch that slides round the hull over the roof - `hatch.rotation.z`
  0 to `dims.slide` about `dims.axis` - and a low padded seat where she sits upright with her knees up; sized from
  person.js's own figures so every captive of 1.50 - 1.85 m keeps 3 cm from the hull; `dims` gives the seat frame, the
  floor, the opening and `passR`, the farthest any part reaches from the axis), `iris`, `seatGeo` (CLIENT 5.2's seats
  with their surface where the pose puts her - `SEAT_DEFS`, the car's seat 0.11 m over its floor; the couch's hinged back
  as `back` (bone) and `backPad` (cushion) on one hinge; no membrane sling - audit A3), `filaments`, `coral`, `horn`;
  `mergeX` (keeps the attributes), `frames`,
  `latheX`, paths (`pathArc`, `pathHelix`, `pathCatenary`, `ringPoints`, `around`). Moving pieces without allocation:
  `flexTubes(n, seg, radial)` and `ribbonStrips(n, seg)` own their buffers and rewrite them in place (`set`, `hide`,
  `commit`; the hub wraps each in one mesh a device), `spanMatrix` lays a unit part between two points, `ik2` bends a
  two-bone limb toward a target; `armChain`, `seatRow`, `ribArch` are ready-made assemblies.
* **Materials v2** (`hollow/bmat.js`, CLIENT 2): every lit material (chitin, bone, flesh, metal, sinew, throat, resin,
  cartilage `cart`) samples one texture array of the walls' own painters (`textures.js` `bioLayers()`: 20 layers of 32 x
  32 - the hive's chitin, bone, flesh, resin, vein and conduit, and membrane veins, sinew, cartilage rings, scales, coral,
  the glyph script as distance fields, the stand-ins' four faces, a noise), with a derivative-bump relief, light wrapping
  round soft tissue, a thin-film sheen on chitin, the hive's green on every edge, and the six nearest Vigils' lamps
  (`uLamps`/`uLampC`, written by `stepLamp`: a lamp is a watched glow, moved at most 0.2 a frame, a slot fading out
  before it moves; junk from a tile - NaN, strings, a place that is not finite - counts as dark, never as a value) with
  their glints, shining through membranes from behind. `VERT2` takes defines - `BREATHE` (a
  membrane's breath or a wave along `aT`: `uPh`, `uAmp`, `uK`), `PERI` (a bulge travelling along a tube: `uBT`, `uBT2`,
  `uBA`, `uBW`), `SWAY` (`uSw`), `SKIN` (`uBones[24]` by `aK`), `BATCH` (instance columns `iA`, `iC`), `GROW` (only `aT <
  uGrow` drawn) - and `S.m.mv(name, 'BREATHE')` makes a material's variant once (a new program, never a new material a
  device). New programs: `fluid` (a level and meniscus, two bands parting as `uSep` rises, a swirl, flow and bubbles; the
  `FLUIDS` palette), `vein` (beads and a travelling front along a core in metres - the front's strength is `uInner`, a
  watched name, CLIENT 2.4's `uFrontI`; a conduit's core takes its type's colour and beads from `CONDUITS` by `aK` with
  `uTyped`; the light rule clamped in the shader: beads and the front at most 0.4 m wide, the front's strength at most
  1, beads passing a point at most twice a second), `glyph` (CONTROLS 2.13's
  script round a `glyphBand` - a device's word through `setWord(dv, tokens)`, else a seeded run - or on instanced
  plaques, a token in each instance colour's red), `crowd`; `glow` also draws soft discs, coronas, filaments and haze
  puffs (`glowSoft`, `corona`, `filament`, `haze`). Glass, membrane and resin draw both passes with one program each
  (`uSide`). `PROGRAM_FORMS` lists every program the device materials make - 31, the budget is 32 - and
  `warmScene(S.m)` holds one tiny object of each, for `renderer.compileAsync` at the hub's start. A conduit's sheath
  that should show its glowing core is a membrane (`membB`/`membF` with the cartilage tint), not the opaque `cart`.
```

### 1b. Replace the bullet `* **Checks**: ...` of the same section

Old text:

```
* **Checks**: `tests/test_hollow_people.py`, `tests/test_hollow_devices.py`, `tests/test_hollow_ufo_client.py` (Node, with
  shader compiles in headless Chromium where it is there); galleries `tools/hollow_people_gallery.mjs`,
```

New text:

```
* **Checks**: `tests/test_hollow_people.py`, `tests/test_hollow_devices.py`, `tests/test_hollow_ufo_client.py`,
  `tests/test_hollow_biomech.py` (Node, with shader compiles in headless Chromium where it is there) and
  `tests/test_hollow_shaders.py` (every device program compiled and drawn in Chromium); galleries `tools/hollow_people_gallery.mjs`,
```

---------------------------------------------------------------------------------------------------------------------

## 2. `docs/testing.md`, section "The suite" - two rows after the row of `python tests/test_hollow_ufo_client.py`

Old text: (none - two new rows)

New text:

```
| `python tests/test_hollow_biomech.py` | ~1 s | (Node) the Hollow devices' part library (web/js/hollow/biomech.js), materials (bmat.js) and bio texture layers (textures.js `bioLayers`): every generator at full and far quality - finite, unit normals, attributes in range (`aT`, `aW`, `aR`), indices in range, every triangle wound with its normals, vertex counts within 25 % of the amended table (printed, both qualities) and fewer far, seeded; odd inputs finite (a sac of size 0, a neck deeper than its vessel, a ribbon with no camera, SKIN's bone index clamped); the sweep's frames never flip and a ring meets itself; `mergeX` keeps every attribute; the transit car (audit A4): opaque and round, its hatch over the opening and clear of it slid open, an opening she can step out of, nothing past `dims.passR`, and person.js's own figures of 1.50 - 1.85 m (a top bun, two buns, a braid) seated upright, knees up, every vertex 3 cm inside the hull and her feet on the floor; CLIENT 5.2's seats pinned as literals and measured (cushion height, back angle, arm rests), the couch's back cushion apart from its bone, no membrane sling a seat (A3); 600 frames of flex tubes, ribbons, spans, reaches and lamps make no THREE object and no typed array (a counting three); the 20 bio layers in order, deterministic, the glyph fields clean at their edges; the materials, their variants, the program forms (at most 32), the lamps' light rule and junk lamp values never breaking them |
| `python tests/test_hollow_shaders.py` | ~5 s (+ the browser) | (headless Chromium, SwiftShader; holds `browser.lock` through hrun) every device program compiled and drawn: the 14 kinds through `DeviceVisuals` on materials v2 - each covering pixels near (its group shown against hidden), its draws and triangles printed - the warm-up scene of every program form through `renderer.compileAsync`, 47 parts of the library each with its material; no shader fails to compile or link, `gl.getError()` stays 0, every material and variant makes at most 32 programs (31), each part covers pixels; a glyph plaque draws its own token, a vessel's fluid nothing above its level, a coral only what has grown, a stand-in's face darkens her head, a vein's front asked 50 strong and 10 m wide draws as the clamped one. The terrain's living-hall uniforms are WP-25's (skipped by name) |
```

---------------------------------------------------------------------------------------------------------------------

## 3. `docs/client.md`, same section - after the part library bullet (1a), a vertex-count table (repair round, finding 7)

Old text: (none - a new paragraph and table)

New text:

```
  The parts' vertex counts at full quality (`q` 1) and at the far quality (`q` 0.45) - they amend CLIENT 1.2's
  estimates, which the kinds' budgets (CLIENT 0.4) should not use; `tests/test_hollow_biomech.py` prints them and fails
  on a drift of more than 25 %:

  | part | full / far | part | full / far | part | full / far |
  |---|---|---|---|---|---|
  | `sweep` (5 pts, capped) | 386 / 94 | `ribTube` | 712 / 180 | `vertebra` | 301 / 136 |
  | `vertebralArch` (2.4 m) | 4816 / 2176 | `ribCage` | 5526 / 2336 | `sac` | 315 / 70 |
  | `sac` veins (6) | 387 / 188 | `piston` body / rod / gasket | 471 / 160, 57 / 32, 119 / 36 | `bellowsGeo` | 759 / 286 |
  | `vessel` glass / fluid / cap | 147 / 70, 189 / 90, 85 / 40 | `ringTube` | 539 / 138 | `gland` bulb / duct | 391 / 88, 175 / 52 |
  | `tendril` | 68 / 30 | `tendrilBundle` (3) | 354 / 134 | `plates` (36) | 2016 / 1224 |
  | `spar` | 152 / 56 | `cable` (2.2 m) / sheath | 2864 / 984, 198 / 54 | `glyphBand` | 130 / 60 |
  | `lamp` bulb / core / cage | 133 / 63, 117 / 42, 476 / 264 | `iris` blade / ring | 54 / 30, 637 / 184 | `filaments` (2) | 76 / 40 |
  | `capsule` shell / hatch / pad / frame | 1092 / 296, 350 / 116, 374 / 96, 1809 / 654 | `coral` | 1952 / 1144 | `horn` | 345 / 77 |
  | `armChain` segment | 152 / 56 | `ribArch` | 5599 / 2102 | `seatGeo` chair frame / pad | 2008 / 778, 374 / 96 |
  | `seatGeo` throne frame | 9140 / 5194 | `seatGeo` seatN frame | 5280 / 2842 | `seatGeo` couch frame / back / backPad | 1472 / 576, 568 / 202, 187 / 48 |
  | `seatGeo` deep frame | 2140 / 808 | `seatGeo` bed (board) frame | 1072 / 382 | `seatGeo` trough frame | 7187 / 3184 |
  | `seatGeo` stool / bench frame | 766 / 322, 1236 / 468 | `seatGeo` capsule frame | 576 / 214 | `seatRow` stool x4 | 3064 / 1288 |
```

## 4. For the I-B closer to pass on (not doc text): what the repaired car means for later packages

* **D1.6 (throatway) and WP-18:** the transit car is `biomech.capsule()` (audit A4). It is round (R 0.85 m, 2.3 m long,
  `dims.passR` 0.925 m), so CLIENT 6.31's iris R 0.75 - sized for the old curled capsule (r 0.48) - must open to at
  least `passR` + 0.03 (the trachea conduit is r 1.0 and the station's last metre r 0.95: the car passes both). No car
  that fits the tallest captive seated upright fits a 0.75 m iris: the smallest circle round her seated silhouette alone
  is R 0.76. Seat frame: her origin at `dims.seat` in the car's frame, facing -z; the station's seat frame (CLIENT 6.0,
  `[0, 0.42, 0.25, 0]`) puts the car's belly line `0.42 - dims.seat[1]` (0.23 m) over the platform. The hatch opens by
  turning `hatch.rotation.z` from 0 to `dims.slide` (2.08 rad) with the hatch mesh at `dims.axis`. The car in transit
  (CLIENT 3.9's capsule instancer) should be this car, hatch shut (it is opaque: no curled figure inside it to draw).
* **WP-19 (poses) / D1.6:** the throatway pose is seated upright, knees up (errata 5.3): her origin on the seat 0.11 m
  over the car's floor; hips about 2.0 rad and knees about -2.05 rad put a 1.85 m woman's feet on the floor (a 1.50 m
  woman's 2.6 cm above it: bend less). `SEAT_DEFS` (biomech) and `poses.SEATS` (WP-19) are two tables of one thing:
  compare them in the people suite when SEATS lands.
* **WP-26 (person.js) / WP-19:** a long skirt drapes its hem the skirt's length below the knee ring whatever is under
  it (person.js `Skirt.update`), so on the car's low seat its hem would pass about 18 cm through the floor and out of the
  belly; on a chair (0.46 m) it clears. The pose or the skirt must keep the hem over `dims.floor`. Measured: clothed 1.85
  m women from the registry with every hair and hat keep at least 1.8 cm from the hull (3.9 cm without a hood); only
  the skirt's hem leaves it.
