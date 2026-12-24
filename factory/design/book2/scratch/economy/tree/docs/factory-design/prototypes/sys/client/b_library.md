
---------------------------------------------------------------------------------------------------------------------

## 1. The biomechanical part library (`web/js/hollow/biomech.js`)

One kit, used by all 47 kinds, so the 33 new models share a vocabulary (and the GPU shares programs and textures). Every
generator is pure (no THREE scene objects, no randomness but `seeded(seed)`), returns one `THREE.BufferGeometry` (or a
small object of them for parts that move separately), in **metres**, in the kind's local frame (origin the anchor cell's
floor centre, `-z` the facing, `+x` its right), with **uv in metres** (the lit shaders draw ribs at `uRib` per metre
along `v`) and, where an animated shader needs them, four optional float attributes:

| attribute | meaning | used by |
|---|---|---|
| `aT` | the parameter along the part's main axis, 0..1 (or metres where noted: conduits) | peristalsis, travelling light, fill level, growth reveal, breathing waves |
| `aW` | the weight of the vertex in a deformation (1 on a free membrane, 0 at a seam, a pinch or a root) | `BREATHE`, `PERI` |
| `aR` | the signed position across a tube's section (-1 inner .. +1 outer) or the radial fraction of a sac | fluid separation bands, rims |
| `aK` | an integer-valued key (rib index, vertebra index, run id, conduit type) | per-rib phase, per-run params |

Every generator takes `o.q` (quality, 1 near; the `far` part calls it with 0.45): radial and segment counts are
`max(min, round(n * q))`. `mergeX(list)` replaces `merge` for every part that carries any custom attribute: it merges
position, normal, uv and each of `aT aW aR aK` present in any input (0 where an input lacks it), 16-bit indices under
65 536 vertices, disposes the inputs, computes the bounding sphere. A part with no custom attribute keeps today's `merge`
(the lit shader's non-animated program does not declare them).

### 1.1 The sweep (the one primitive under most parts)

`sweep(path, r, o) -> BufferGeometry`

* `path`: array of `[x,y,z]` (>= 2), smoothed by `CatmullRomCurve3(pts, o.closed, 'centripetal')`.
* `r`: a number, or `(t) => radius` with `t` in 0..1 along the arc length.
* frames by **parallel transport** (rotation-minimising: the first normal is the component of `o.up || [0,1,0]` normal
  to the first tangent, then carried along by the rotation between successive tangents) - never Frenet frames, which flip
  at inflections (today's `tube` uses `computeFrenetFrames`: keep `tube` for the 14 kinds, use `sweep` for the new ones).
* `o.segs` per metre (default 12, clamp 4..96 total), `o.radial` (7), `o.cap` (closes both ends), `o.twist` (rad per metre,
  for braids and the twisted trunk), `o.profile` (an array of `[cos, sin]`-like 2D points around the section instead of a
  circle: e.g. `FLAT(0.6)` flattens to an ellipse, `RIBBED(n, a)` adds n longitudinal ridges of amplitude a), `o.knot`
  (knuckles every n metres, as today's `tube`), `o.aT` ('frac' default | 'metres'), `o.aW` (`(t) => w`, default 1 on the
  side, 0 on caps).
* Vertices: `(segs+1) * (radial+1)` (+ caps). uv: `u = angle * meanRadius`, `v = arc length` (metres).

### 1.2 Generators

| generator | signature (defaults) | builds | vertices (q=1) |
|---|---|---|---|
| `ribTube` | `(path, r, {ribs: 6 /m, ribAmp: 0.14, ribSharp: 8, ...sweep})` | a trachea or hose: `r * (1 + ribAmp * pow(max(0, cos(2*PI*s*ribs)), ribSharp))` along the arc length `s`; `aT` along; `aW` 0 on the rings, 1 between | ~ 13 / m / r-segment |
| `vertebra` | `({r: 0.09, h: 0.07, proc: 0.12, trans: 0.1, q})` | one vertebra on +y: a body (short lathe, waisted), a spinous process (tapered sweep back and down), two transverse processes, the foramen ring; `aK` 0 | ~ 210 |
| `vertebralArch` | `(path, {pitch: 0.16, scale: (t) => 1, roll: 0, seed})` | vertebrae along a path, each turned to the path's frame, scaled by `scale(t)`; `aK` = index | n * 210 |
| `ribCage` | `({h: 1.8, w: 1.0, d: 0.8, n: 6, open: 0.9, r0: 0.045, r1: 0.014, axis: 'y', spine: true, sternum: false, flare: 0.25, seed})` | n ribs swept from a spine (a `vertebralArch` along `axis`) round an elliptical section `w x d`, each rib leaving a front gap of `open` rad, its tip flaring outward by `flare`; `axis: 'z'` lays the cage on its back (a trough or an arch over a bed) | n * ~ 400 + spine |
| `sac` | `({r: [rx, ry, rz], lobes: [[pol, az, amp, width]...], pinch: [[t, k]], seg: 20, ring: 14, veins: 0, seed})` | a membrane sac: an ellipsoid modulated by lobe bumps and pinches; `aT` = height fraction (0 bottom, 1 top), `aW` = 1 free, ->0 near pinches and the top stalk; with `veins > 0` also returns `veins`: thin `ribTube`s wandering over the surface (seeded walks) for a lit `sinew` or `flesh` overlay | 21 * 15 = 315 + veins |
| `piston` | `({r: 0.12, len: 0.6, stroke: 0.3, collar: true, gasket: true})` | `{body, rod, gasket}`: a ribbed cylinder, a rod (separate geometry for a moving group), a flesh gasket torus | ~ 500 |
| `bellowsGeo` | `({r0: 0.3, r1: 0.42, h: 0.6, folds: 7})` | an accordion of folds (radius alternating r0/r1); `aT` = height fraction (squash by scaling the group) | folds * 2 * 25 |
| `vessel` | `({profile: [[r,y]...], wall: 0.012, cap: 'chitin' (or null), neck: 0.0, seg: 20})` | `{glass, fluid, cap}`: the glass (a lathe of the profile), the fluid (the same profile inset by `wall`, `aT` = height fraction), a chitin cap ring | ~ 2 * profile * 21 |
| `ringTube` | `(R, r, {seg: 48, radial: 10, arc: 2*PI})` | a torus for the orrery's rings: `aT` = angle fraction, `aR` = cos of the section angle measured outward (-1 inner, +1 outer) | 49 * 11 = 539 |
| `gland` | `({r: 0.22, lobes: 5, duct: [[x,y,z]...], seed})` | a lumpy bulb (`sac` with `lobes` bumps) and its duct (`ribTube`); `aW` 1 on the bulb | ~ 450 |
| `tendril` | `({len: 1, r0: 0.03, r1: 0.006, seg: 8, radial: 5})` | one tapering unit tendril on +y (instanced and bent in JS by spans) | 45 |
| `tendrilBundle` | `(root, tips, {r0, r1, curl, seed})` | static tapering sweeps from one root to many tips, each curling (merged) | per tendril ~ 200 |
| `plates` | `(path, {n, w: 0.18, len: 0.24, overlap: 0.35, curl: 0.3, th: 0.018})` | overlapping chitin plates (scales) along a path, each a curved slab; `aK` = plate index | n * 40 |
| `spar` | `(a, b, {r: 0.035, ends: 1.7, knobs: 2, seed})` | a long bone: radius `r` with epiphyses swelling to `r*ends` at both ends, `knobs` small bumps | ~ 230 |
| `cable` | `(path, {r: 0.03, strands: 4, pitch: 0.18, sheath: 0})` | braided nerve cable: strands twisted round the path (helix offsets, `twist = 2*PI/pitch`); `aT` metres along; optional translucent sheath | strands * sweep |
| `glyphBand` | `(R, h, {seg: 64, flat: false, cells: 24})` | an open cylinder band (or, `flat`, a ring on the floor) with `u` in glyph cells round it and `v` 0..1 across | ~ 130 |
| `lamp` | `({r: 0.09, cage: 6, stalk: 0.0})` | a lumen lamp: glass bulb (lathe), inner core sphere (the glow part), cage ribs | ~ 380 |
| `capsule` | `({len: 1.9, r: 0.48, seam: true})` | `{shellL, shellR, pad, seam}`: two halves of a padded capsule split along the top seam (each swings open about the bottom hinge), the padding inside, the seam line (glow) | ~ 1100 |
| `iris` | `({R: 0.75, blades: 9, th: 0.03})` | one curved blade (instanced `blades` times and turned in JS to dilate) and the iris ring | blade 60 + ring 300 |
| `seatGeo` | `(type, o)` | the furniture of the holding kinds, shaped from `SEATS[type]` (5.2) so a seat's surface is exactly where the pose puts her origin: `throne` (tall ribbed back, armrests), `couch` (reclining back hinged at the hip line), `stool`, `bench`, `chair`, `bed` (open ribbed bed, head rest), `trough` (an opened ribcage on its back), `board` (a sloped board), `hammock` (a membrane sling between two ribs); returns `{frame, pad, back}` where `back` is a separate geometry when the back tilts (the orrery couch) | 600 - 2500 |
| `filaments` | `(paths, {w: 0.004})` | fine threads as camera-agnostic crossed ribbons (two quads per segment, 90 degrees apart) with `aT` along each | 8 / segment |
| `coral` | `({h: 0.3, depth: 4, branch: 3, r: 0.012, seed})` | a branching coral (recursive sweeps), `aT` = growth order 0..1 (the shader reveals `aT < uGrow`) | ~ 1500 |
| `horn` | `(path, {r0: 0.03, r1: 0.18, flare: 3})` | a flaring horn (radius growing exponentially toward the bell) | ~ 400 |

Small helpers: `pathArc(c, r, a0, a1, n, axis)`, `pathHelix(c, r, h, turns, n)`, `pathCatenary(a, b, sag, n)`,
`ringPoints(n, r, y)`, `FLAT(k)`, `RIBBED(n, a)`, `around(n, fn)` (n copies turned about y).

### 1.3 Animated vertices (in the shader, never in JS per vertex)

Three vertex programs (one `VERT2` source with defines; section 2.3):

* `BREATHE`: `pos += normal * aW * uAmp * (uK > 0 ? sin(uPh - aT * uK) : sin(uPh))` - a sac breathing (uniform) or a wave
  travelling along `aT` (the Bellows' sleeves, the Lung, the effigy's chest, the fruits). `uPh` is integrated per device in
  JS from its rate (never `uTime` directly: the rate follows `st`).
* `PERI`: `pos += normal * aW * uBA * exp(-pow((aT - uBT) / uBW, 2))` (+ a second bulge `uBT2`) - one or two travelling
  bulges along a tube (the Palate's gut, the Orchard's trunk, the Shelf Ward's feed tube).
* `SWAY`: `pos.x += aW * uSw * sin(uPh + aT * 3.0 + aK)` in the part's frame - leaves, tines, filaments in a draught.

JS moves only rigid groups (pivots, rings, oars, beams, arms, grilles) and instanced matrices; it never rewrites vertex
buffers per frame except the few **flex tubes** (1.4).

### 1.4 Flex tubes (lines, cords, hoses that follow a person)

`D._flex(n, seg = 10, radial = 6, mat, dv, parent) -> flex` makes ONE owned BufferGeometry holding `n` tubes of fixed
topology (positions/normals in `DynamicDrawUsage` Float32Arrays allocated once, `aT` fixed); `flex.set(i, a, b, sag, r,
up)` rewrites tube `i` as a catenary-like curve from `a` to `b` sagging `sag` metres along `-up` (default world down),
radius `r`; `flex.hide(i)` collapses it; `flex.commit()` sets `needsUpdate` once. Used for the needle lines into inner
elbows (orrery, spinneret, thorn's press, bellows, bloom, orchard), the Lung's hoses to the masks, the Drover's cords, the
Lavage's wrist cords, the Spinneret's thread. One draw per device for all its flex tubes (a fluid or sinew material).
`D._ribbons(n, seg, mat, dv, parent) -> rib` is the same for camera-facing ribbons (two vertices a point, widened toward
the camera in JS): `rib.set(i, pts, width, k)` with `pts` a reused `Float32Array` of `seg + 1` points and `k` its
strength (written into the colour attribute: an additive, watched channel): the Spark's bolt and fingertip sparks, the
Galvanic pile's crawling arcs, a Ganglion's scream along its cables. `_freeVis` disposes `v.own` geometries as well as
InstancedMesh/Points (extend `devices.js:2118`).

### 1.5 Ready-made assemblies (exported, used by several kinds)

* `armChain(nSeg, len)` - an instanced chain of `spar`-like bone segments placed by two-bone IK each frame (`D._ik`):
  station arms (carousel), claw branches (thorn), surgeon fingers (arbour), cup arm (palate), tendrils placing items
  (lexicon), the effigy's arm (consoler).
* `seatRow(type, n, pitch)` - n seats of one type merged (galvanic stools, somnarium beds, galley benches).
* `ribArch(span, rise, depth)` - the generic ribbed doorway/arch (lavage arches, the arbour, the galley hull, the
  somnarium canopy ribs): two `ribCage` halves meeting at a vertebral keystone.
