# WP-10b doc delta (plan 4.6) - for the phase closer

One shared doc: `docs/client.md`, section "The Hollow's people and machines (`web/js/hollow/`)". WP-10's doc delta
(`runs/wp10/doc_delta.md`) is not yet applied to it (factory 78fba66): apply WP-10's first, then this one, which
replaces WP-10's two bullets 1a ("The part library", "Materials v2") with the texts below and adds rows to WP-10's
vertex-count table (its section 3). Section 3 below amends WP-10's two `docs/testing.md` rows (its section 2) - the same
suites, their checks grown.

---------------------------------------------------------------------------------------------------------------------

## 1. `docs/client.md` - replace WP-10's bullet `* **The part library** (...)` with:

```
* **The part library** (`hollow/biomech.js`, CLIENT 1; the art pass WP-10b): one vocabulary every kind's model is made
  of, pure generators in metres in the kind's own frame (origin the anchor cell's floor centre, `-z` its facing), uv in
  metres (u round a part, v along it - the way the bio layers are painted), and the attributes the animated shaders
  read - `aT` (along the part, 0..1 or metres), `aW` (how far a vertex moves: 1 free, 0 at a seam or root), `aR` (across
  a tube's section), `aK` (a rib's, vertebra's, plate's or strand's index). `sweep` (rotation-minimising frames,
  profiles `FLAT`/`RIBBED`, twist, knots, caps, closed rings) and `tubeGrid` (a tube whose radius changes round its
  section as well as along it, normals from the surface itself: crests, flutes, condyles, pinches, keels) under the
  generators. Bone that reads as bone: `vertebra` (rims, a long bladed spinous process, tubercled transverse processes,
  articular processes near; WP-10's simpler shape is `vertebra({style: 'v1'})`), `vertebralArch`, `spineColumn`
  (vertebrae, cartilage discs, a ligament binding the spinous processes: pillars, masts, a piston's rod), `ribBand` (a
  broad, flat, keeled, twisting rib with a knobbed head) and `ribCage` built of them (WP-10's round ribs:
  `ribCage({style: 'tube'})`; `axis: 'z'` lays it open-side-up as a trough), `ribArch` (`style: 'band'`: band ribs on
  rooted feet), `longBone` (a bowed shaft of rounded-triangle section with a turning crest, condyles at both heads),
  `spar`. Conduits that breathe: `conduit` (cartilage rings, the soft wall swelling in segments between vertebral
  collars and pinched under them, flutes near, ends flared where it grows into what it meets; `{sheath, collars}`, aT in
  metres, aW for BREATHE/PERI) with `collarAt`, `ribTube`, `cable`, `cableBundle` (cords bound by tendons and clamped in
  bone). Junctions that grow one part into the next: `rootFlare` (a fillet widening into buttress roots on the
  surface), `tendonWrap`, `boneClamp` (band, lugs, pin, an optional strut), `boneKnot`, `knuckles` (a strip of bony
  knobs that thickens an edge or a rim). Machines: `spinePiston` (a cylinder of overlapping chitin bands held by bone
  clamps and gripped by ribs from a back spine, a rod of vertebrae, a gasket of scales, a ribbed feed hose grown from its
  foot - `{body, sleeve, rod, gasket, feed}`), `ribBellows` (flesh pleats quilted by sinew straps, a rib in each valley
  from a back spine, knuckled chitin plates - `{pleats, ribs, caps, straps}`), `piston`, `bellowsGeo`. Vessels: `flask`
  (ribbed, leaning, lobed glass gripped by knuckled claws from a rooted socket into a spined collar, a valve stem, feed
  tubes drooping to the floor; fluid aT its height fraction), `vessel`, `ringTube`, `lamp`. Skins and walls: `sac`,
  `gland`, `webbing` (membrane stretched between two paths, scalloped between ties), `carapace` (overlapping chitin
  bands with lips and a keel), `plates`, `plateX` (a bevelled, seamed chitin panel studded with knuckles), `iris`
  (`style: 'scale'`: domed keeled scales in a knuckled ring). And `tendril(Bundle)`, `glyphBand`, `capsule` (the
  Throatways' transit car - audit A4: a round, opaque, ribbed chitin carrier with two sealing rings and sled runners, a
  hatch that slides round the hull over the roof - `hatch.rotation.z` 0 to `dims.slide` about `dims.axis` - and a low
  padded seat where she sits upright with her knees up; sized from person.js's own figures so every captive of 1.50 -
  1.85 m keeps 3 cm from the hull; `dims` gives the seat frame, the floor, the opening and `passR`), `seatGeo` (CLIENT
  5.2's seats with their surface where the pose puts her - `SEAT_DEFS`, the car's seat 0.11 m over its floor; the
  couch's hinged back as `back` (bone) and `backPad` (cushion) on one hinge; no membrane sling - audit A3), `filaments`,
  `coral`, `horn`. Hero detail (processes, spines, studs, roots, flutes, knuckles, straps' plates) is built only at the
  near quality (`q` >= 0.7); the far quality (0.45) keeps the silhouette. `mergeX` (keeps the attributes), `frames`,
  `frameAt`, `pathLength`, `latheX`, paths (`pathArc`, `pathHelix`, `pathCatenary`, `ringPoints`, `around`). Moving
  pieces without allocation: `flexTubes(n, seg, radial)` and `ribbonStrips(n, seg)` own their buffers and rewrite them in
  place (`set`, `hide`, `commit`; the hub wraps each in one mesh a device), `spanMatrix` lays a unit part between two
  points, `ik2` bends a two-bone limb toward a target; `armChain`, `seatRow`, `ribArch` are ready-made assemblies.
```

## 2. `docs/client.md` - replace WP-10's bullet `* **Materials v2** (...)` with:

```
* **Materials v2** (`hollow/bmat.js`, CLIENT 2; wet surfaces since the art pass WP-10b): every lit material (chitin,
  bone, flesh, metal, sinew, throat, resin, cartilage `cart`) samples one texture array (`textures.js` `bioLayers()`: 21
  layers of 32 x 32 - the devices' own chitin (black lacquer in fine ribs, every fourth a deep seam), bone (ivory
  lamellae along the part, pores, tobacco staining in its pits - no bands), flesh (the wall's lobes and veins without
  painted glints), resin, vein and conduit, and membrane veins, sinew, cartilage (pearly, no rings of its own: the forms
  make them), scales, coral, the glyph script as distance fields, the stand-ins' four faces, a noise, and `bio_env` - a
  latitude-longitude picture of a hall painted from the hive's palette for glossy surfaces to mirror); each lit detail
  layer carries its height in alpha. The lit shader: a relief and crevices from that height, light wrapping round soft
  tissue, the hall mirrored by what is glossy (`GL_ENV` `envAt`/`envSky`: Schlick's fresnel, a whole mip level by
  roughness, the sky's gradient outdoors; per material F0, roughness, crease depth and translucency in `SURF`), a crisp
  wet core in each highlight, bone ivory to tobacco by its cavities, age blotches and grime runs and polished on its
  ridges, chitin's oily thin film, flesh glossy on its lobes, cartilage pearly with lamplight through it, the hive's
  veins in world space running on from part to part (faint on bone, dark grooves faintly lit by the device's glow in
  chitin), undersides less lit, and contact darkness within half a metre of a device's floor - off until the hub sets
  `dv.uFloorY` to the floor's world height. Two shared uniforms: `uTone` (0.4 by default - the factory's grade toward a
  cold, dark, nearly monochrome steel; glows, veins, glyphs, a device's glow on its seams and a fluid's own light are
  never graded, so the status colours stay whole; 0 is the full colour) and `uSheen` (1; 0 is the cheap level: no
  reflection read, no curvature, veins or bone age). Glass mirrors the hall and shows its thickness along the
  silhouette, with an opt-in etched scale (`dv.uEtch`); membranes glow with lamplight from behind, their veins dark on
  it. The six nearest Vigils' lamps (`uLamps`/`uLampC`, written by `stepLamp`: a lamp is a watched glow, moved at most
  0.2 a frame, a slot fading out before it moves; junk from a tile - NaN, strings, a place that is not finite - counts
  as dark, never as a value) light every surface with their glints (`lampLightT`: light, glints and light from behind in
  one loop). `VERT2` takes defines - `BREATHE` (a membrane's breath or a wave along `aT`: `uPh`, `uAmp`, `uK`), `PERI`
  (a bulge travelling along a tube: `uBT`, `uBT2`, `uBA`, `uBW`), `SWAY` (`uSw`), `SKIN` (`uBones[24]` by `aK`), `BATCH`
  (instance columns `iA`, `iC`), `GROW` (only `aT < uGrow` drawn) - and `S.m.mv(name, 'BREATHE')` makes a material's
  variant once (a new program, never a new material a device). New programs: `fluid` (a level and meniscus, two bands
  parting as `uSep` rises, a swirl, flow and bubbles; the `FLUIDS` palette), `vein` (beads and a travelling front along
  a core in metres - the front's strength is `uInner`, a watched name; a conduit's core takes its type's colour and
  beads from `CONDUITS` by `aK` with `uTyped`; the light rule clamped in the shader: beads and the front at most 0.4 m
  wide, the front's strength at most 1, beads passing a point at most twice a second), `glyph` (CONTROLS 2.13's script
  round a `glyphBand` - a device's word through `setWord(dv, tokens)`, else a seeded run - or on instanced plaques, a
  token in each instance colour's red), `crowd`; `glow` also draws soft discs (a hot core in a wide skirt), coronas,
  filaments and haze puffs (`glowSoft`, `corona`, `filament`, `haze`). Glass, membrane and resin draw both passes with
  one program each (`uSide`). `PROGRAM_FORMS` lists every program the device materials make - 31, the budget is 32 - and
  `warmScene(S.m)` holds one tiny object of each, for `renderer.compileAsync` at the hub's start. A conduit's sheath
  that should show its glowing core is a membrane (`membB`/`membF` with the cartilage tint), not the opaque `cart`.
```

## 3. `docs/client.md` - WP-10's vertex-count table (its section 3): amended and extended

Amend these cells of WP-10's table (the art pass changed their defaults; WP-10's shapes stay reachable as shown):

| part | full / far |
|---|---|
| `vertebra` | 366 / 148 (WP-10's `vertebra({style: 'v1'})`: 301 / 136) |
| `vertebralArch` (2.4 m) | 5856 / 2368 |
| `ribCage` | 7092 / 2908 (WP-10's `ribCage({style: 'tube'})`: 6436 / 2504) |
| `ribArch` | 6249 / 2222 (`style: 'band'`: 9279 / 2687) |
| `seatGeo` throne frame / seatN frame / trough frame | 11690 / 5534, 6480 / 3002, 9000 / 3748 |

and add these rows after it (the art pass's forms; `tests/test_hollow_biomech.py` prints and pins them):

| part | full / far | part | full / far | part | full / far |
|---|---|---|---|---|---|
| `tubeGrid` (sample) | 434 / 117 | `longBone` | 220 / 105 | `ribBand` | 182 / 79 |
| `conduit` sheath / collars (3.3 m) | 2200 / 469, 1792 / 308 | `rootFlare` | 640 / 50 | `tendonWrap` | 275 / 135 |
| `boneClamp` | 479 / 212 | `boneKnot` | 150 / 42 | `spineColumn` discs / ligament (2.4 m) | 975 / 450, 164 / 58 |
| `flask` glass / fluid / cap | 693 / 150, 611 / 142, 323 / 176 | `flask` claws / tubes | 1879 / 371, 480 / 216 | `knuckles` (3.3 m) | 4304 / 1855 |
| `spinePiston` body / sleeve / rod | 1165 / 337, 2832 / 1462, 925 / 240 | `spinePiston` gasket / feed | 504 / 306, 484 / 105 | `plateX` | 200 / 72 |
| `ribBellows` pleats / ribs | 2337 / 551, 3296 / 2060 | `ribBellows` caps / straps | 1642 / 144, 1095 / 605 | `webbing` | 119 / 32 |
| `cableBundle` strands / binds / clamps (3.3 m) | 1690 / 470, 1398 / 726, 518 / 214 | `carapace` (10 bands) | 1200 / 360 | `iris` `scale` blade / ring | 218 / 80, 2832 / 180 |

A flask is a hero part (~4k vertices near): a rack of them asks `q` 0.45 or `tubes: 0`; a conduit costs ~670 vertices a
metre near and ~140 far.

---------------------------------------------------------------------------------------------------------------------

## 4. `docs/testing.md` - WP-10's two rows (its section 2), amended

In the row of `python tests/test_hollow_biomech.py`:
* old: `the 20 bio layers in order, deterministic, the glyph fields clean at their edges;`
* new: `the 21 bio layers in order (bio_env, the hall the glossy surfaces mirror, the 21st), deterministic, every lit detail layer's height in alpha, the hall picture dark but for its lamps, the glyph fields clean at their edges; the art pass's surface defaults (every lit material's uSurf, contact darkness off until a device names its floor, etching off, the grade 0.4, the full surface);`
* and after `every generator at full and far quality` add: `(the art pass's forms among them: tubeGrid, longBone, ribBand, conduit, the junctions, spineColumn, flask, spinePiston, ribBellows, knuckles, cableBundle, webbing, carapace, plateX, the scale iris)`.

In the row of `python tests/test_hollow_shaders.py`:
* old: `47 parts of the library each with its material;`
* new: `67 parts of the library each with its material;`
