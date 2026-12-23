# WP-10b explorer B - FORM: the biomechanical language of the part library

Worktree `.claude/worktrees/art-b` (detached at factory `8214747`), not committed. Patch: `patch.diff` (3 files:
`web/js/hollow/biomech.js` +~600, `tests/test_hollow_biomech.py`, `tests/test_hollow_shaders.py`; no new files).
Only biomech.js changed in the library: no material, define or program form added (bmat.js and textures.js untouched).

Pictures (SwiftShader, 1200 x 600, my tool copy `tools/parts_gallery.mjs` + `tools/parts_page.mjs`, port 8873):
* `before/` - the six sheets from the untouched worktree, times 0.6 and 3.1 (the tool's only fix: the capsule cell reads the
  repaired car's `frame`/`dims`).
* `after/` - the same six sheet names and times. The hall is recomposed from the new parts (the old composition is kept
  as `hall_v1`, rendered with the new library in `after/extras/hall_v1_t1.png`); bones/soft/glass/light keep each cell's
  subject and camera and swap in the new form of it (the old sheets are kept in the tool as `*_v1`); seats is unchanged
  code (it shows only the changed defaults: the throne/seatN spines, the trough's ribs).
* `hall_before_after.png` - the hall, before | after (t 3.1). `compare/<sheet>_<t>.png` - every sheet before | after.
* `after/extras/forms1..4_t1.png` - the new generators side by side with what they replace (longBone vs spar, conduit vs
  ribTube, vertebra new vs v1, ribCage band vs tube, spinePiston vs piston, flask, ribBellows, cableBundle, carapace,
  webbing vault, junctions).

## The changes (what, why, cost at full / far quality, my verdict from the pictures)

Vertex counts are the suite's own measurements (`tests/test_hollow_biomech.py` prints and pins them, q 1 / q 0.45).
Hero detail (processes, spines, studs, roots, flutes, knots) is only built at q >= 0.7; the far quality keeps the silhouette.

| # | what | why (the weakness it answers) | cost (full / far) | verdict |
|---|---|---|---|---|
| 1 | `tubeGrid(path, rad(t, a, s), o)` - a tube whose radius varies round the section as well as along it; normals from the surface itself (central differences), caps, twist, `grain: 'along'` uv | the one primitive under every new form: crests, flutes, condyles, pinches, keels - none possible with `sweep`'s single radius | sample 434 / 117 | keep |
| 2 | `conduit(path, r, o)` -> `{sheath, collars}`: cartilage rings (9 /m, deep), the soft wall bulging in segments between vertebral collars and pinched under them, flutes along it (near), flared fusion ends; `collarAt` (a vertebra threaded on the hose: thick neural ring, spinous blade, transverse processes) | "conduits are smooth hoses" | 3.3 m: sheath 2200 / 469, collars 1792 / 308 (~670 /m near, ~140 /m far) | keep - the single biggest change in the hall (hose wall, floor trunk, trachea, ducts) |
| 3 | `rootFlare(at, n, r, o)` (a fillet widening into buttress roots gripping the surface), `tendonWrap`, `boneClamp` (band, lugs, pin, optional strut to a wall), `boneKnot` | "everything grown into everything": joints that fuse a part into the next | 640 / 50, 275 / 135, 479 / 212, 150 / 42 | keep |
| 4 | **vertebra default** -> rims, a long bladed spinous process raking down, tubercled transverse processes, articular processes (near); WP-10's via `vertebra({style: 'v1'})` | "vertebrae with processes"; spines read as stacks of discs | 301 -> 366 (+22 %, within the 25 % gate); vertebralArch 4816 -> 5856, ribArch 5900 -> 6249 | keep (seen best in columns) |
| 5 | `spineColumn(path, o)` -> `{bone, discs, ligament}` (vertebralArch's vertebrae + cartilage discs + a ligament binding the spinous processes) | "pistons/pillars as vertebral stacks" | bone as vertebralArch; discs 975 / 450, ligament 164 / 58 (2.4 m) | keep - the strongest single form (pillars, orrery mast, plates column) |
| 6 | `ribBand(path, w, o)` (broad flat section, knobbed head, broadest a third along, keel, twist, grain along) and **ribCage default** -> band ribs; WP-10's via `ribCage({style: 'tube'})`; `ribArch({style: 'band'})` option (band ribs + rooted feet) | "ribs and spars read as plain tubes" | ribCage 6436 -> 7092 (+10 %; tube 6436); ribArch band 9279 / 2687 (option only: +48 % over its default, so not made default) | keep (lung, trough, sap column cage read as ribs) |
| 7 | `longBone(a, b, o)` - bowed shaft, rounded-triangle section with a turning crest, paired condyles and notch at both heads, tuberosities, grain along | "bone reads as striped bamboo" (the form half: the stripes themselves are the bone material's, explorer A's) | 220 / 105 (spar 152 / 56) | keep as an option (spar stays the default: the seats' arm rests are measured from it) |
| 8 | `flask(o)` -> `{glass, fluid, cap, claws, tubes, dims}`: ribbed, leaning, lobed glass on a rooted bone socket, three knuckled claws climbing it and hooking into a spined vertebral collar at the neck, a mechanical valve stem with a cross-bar, ribbed feed tubes drooping to the floor; fluid inset by the wall, aT its height fraction (FLUID level works) | "flasks read as soda bottles" | glass 693 / 150, fluid 611 / 142, cap 323 / 176, claws 1879 / 371, tubes 480 / 216 (3986 / 1055 in all: a hero part; racks should ask q 0.45 or tubes 0) | keep |
| 9 | `spinePiston(o)` -> `{body, sleeve, rod, gasket}`: a chitin cylinder in a sleeve of band ribs from a spine down its back, the rod a stack of vertebral bodies with processes, a gasket of chitin scales | "pistons as vertebral stacks in a sleeve of ribs" | body 253 / 121, sleeve 2479 / 1623, rod 790 / 240, gasket 504 / 306 | optional - reads as a spine in ribs; the black cylinder is lost in the dark |
| 10 | `ribBellows(o)` -> `{pleats, ribs, caps}`: crisp accordion pleats (creased crests and valleys), a band rib in each valley curling from a back spine, chitin end plates | "bellows as flesh pleats bound by rib bands" | pleats 1950 / 600, ribs 4316 / 2396, caps 300 / 144 | optional - better than plain bellows, still reads as a stack of rings from the front |
| 11 | `knuckles(path, o)` - a greeble strip of bony knobs, large and small in turn, with raking processes (near) | "greeble strips to densify a surface" | 3.3 m: 4304 / 1855 | keep - the arch spines, the glyph ring's crown, the lintel and shelf edges |
| 12 | `cableBundle(path, o)` -> `{strands, binds, clamps}`: cords turning round each other, tendon binds, bone clamps braced to a wall | "braided cable bundles bound with tendons and bone clamps" | strands 1690 / 470, binds 1398 / 726, clamps 518 / 214 | keep |
| 13 | `webbing(a, b, o)` - membrane stretched between two paths, sagging, scalloped between ties, aW for BREATHE, faces up by default (`flip`) | "walls of grown bone and membrane": the hall's vault | 119 / 32 | keep |
| 14 | `carapace(path, r, o)` - overlapping chitin bands with lips and a keel (an armoured trunk or housing) | segmented chitin, the Giger tail | 1200 / 360 | keep |
| 15 | `iris({style: 'scale'})` - thick domed keeled scales riding over each other, a heavy lipped ring with knuckles (near) | "the iris as overlapping chitin scales" | blade 218 / 80, ring 2832 / 180 | optional (mechanical aperture, reads as blades; only closed does it read as scales) |
| 16 | `plateX(w, h, o)` -> `{plate, studs}` - bevelled, seamed, domed chitin panel with knotted corners and knuckled edges | "plates and panels with seams, pores and bone studs" | plate 200 / 72 (+ studs near) | rejected as a look (too subtle on the near-black chitin); kept in the library, harmless |
| 17 | helpers `pathLength`, `frameAt`; `ribBand` `width` profile; `rootFlare` `seg`/`nv`; `knuckles` `seg` | used by the above | - | keep |

Tool (my copy only): the hall recomposed - band arches (r 0.11) with knuckled spines along their backs, membrane webbing
in the vault, a wall of opaque ribbed hoses (some collared, some glowing faintly through membrane), a black collared
trunk across the floor rooted at both ends, the lung in band ribs with a collared trachea, the orrery on a spine column
braced by knotted long bones, flasks in claws on a knuckled shelf, a pump (rib-bound bellows beside a vertebral piston)
feeding a chitin conduit, spine columns flared into the floor, cord bundles bound and clamped overhead; a sixth lamp
rakes the hose wall. The same camera as WP-10's hall.

## Rejected on the way (from my own pictures)

* `grain: 'along'` as a default for every bone part: with today's banded `bio_bone` painting the stripes only turn into
  bark; the stripes are the material's (explorer A). Kept as an option, default only on the new longBone/ribBand.
* A claw of knuckled long bones with webbing between: four fingers read as a skeletal hand (no human bones in machinery)
  - dropped, not shipped.
* The flask's first valve (a dome with a stub over a round body) could read as a breast form - replaced by a stepped
  mechanical stem with a cross-bar.
* A hose wall of membrane sheaths over bright cores read as neon signage - the wall is now mostly opaque hoses, the few
  cores dimmed (uI 0.42).
* Membrane-sheathed floor conduits at alpha 0.36 (neon) -> 0.58.

## Content gate (read on every sheet I made)

Nothing sexual or reproductive in form or name; no phallic forms (pistons are vertebral stacks in ribs, tubes are ribbed
and collared, tips taper into processes); irises are scales/blades (mechanical); no dome-and-stub shapes (valve
replaced); no hand-like bone groups (claw dropped); no human skulls, faces or bones; no sac or pod round a person (no
person in my sheets but the crowd's clothed boxes); no gore. Glows stay within the shaders' light rule (no new glow).

## Budgets and API

* Programs: 31 of 32, measured by `tests/test_hollow_shaders.py` with the real renderer (no new material, define or form).
* API: additive only. New exports (tubeGrid, frameAt, pathLength, longBone, conduit, collarAt, rootFlare, tendonWrap,
  boneClamp, boneKnot, spineColumn, ribBand, flask, spinePiston, ribBellows, knuckles, plateX, cableBundle, webbing,
  carapace); new options (vertebra `style: 'v1'`, ribCage `style: 'tube'`, ribArch `style: 'band'`, iris
  `style: 'scale'`, ribBand `width`, webbing `flip`, rootFlare `seg`/`nv`, knuckles `seg`). No export removed or renamed,
  no signature changed. Two defaults changed for the look, the old geometry reachable: `vertebra` (WP-10's =
  `{style: 'v1'}`) and `ribCage` (WP-10's = `{style: 'tube'}`). devices.js (the 14 kinds) uses only the old kit, so
  today's kinds are pixel-identical.
* Costs to watch: the trough seat's frame 7187 -> 9000 vertices (new vertebrae + band ribs), throne 9140 -> 11690, seatN
  5280 -> 6480 (their vertebral spines); a flask is ~4k vertices near; a conduit ~670 /m near. All print in the suite.
* Zero THREE constructions / typed arrays a frame: nothing new runs per frame (all generators are build-time).

## Tests (all through hrun wp10b-b, in the worktree)

* `tests/test_hollow_biomech.py` (light) - green: 101 generators at both qualities (35 new), 76 counts pinned (re-pinned
  with reasons: vertebra 366, vertebralArch 5856, ribCage/ribCageZ 7092, ribArch 6249; new: the forms, vertebraV1 301,
  ribCageTube 6436), aT in metres for conduitSheath/bundleStrands, attributes the animated parts need (conduit aW, bellows
  pleats aW, flask fluid aT, webbing aW, bundle aT).
* `tests/test_hollow_devices.py` (light) - green, 57 ok (untouched).
* `tests/test_hollow_shaders.py` (browser) - green: 63 parts drawn (16 new parts with their materials: cart, membF,
  flesh+PERI, bone, glassF, fluid, sinew, membF+BREATHE, flesh+BREATHE, chitin inst), 31 programs, gl.getError 0.
* Also green: test_hollow_words, test_hud --no-browser, test_hollow_ufo_client, test_hollow_people --no-browser.
