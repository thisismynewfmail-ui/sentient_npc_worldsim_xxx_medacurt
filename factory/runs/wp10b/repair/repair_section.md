## Repair after the verification (2026-12-19; verdict FAIL, 8 findings - every one confirmed and fixed)

Six more signed commits on `fp/wp10b` (each ending with the two attribution lines, `gpgsig` checked after each; owncheck
`--base 8214747` CLEAN, the same 5 files; no `.pyc`), head `0e1b6a8`:

| commit | finding | what |
|---|---|---|
| `5cdd520` | 1, 2 | WP-10's frames reachable exactly; the new vertebra and band ribs no heavier than WP-10's |
| `c8d52b3` | 8 | the art pass's forms fail soft: odd paths and sizes make finite geometry, never a throw |
| `19a2f83` | 7 | tubercled knuckles, the flask's neck in a bone ferrule, uneven conduits; old plain generators name their successors |
| `de6bc51` | 3, 4, 5, 6 | surfaces without blotches, flashes or sparkle, and bone that is bone |
| `2535af4` | 7 | flesh in long fibred bundles, not a pavement of round lobes |
| `0e1b6a8` | 3 | the mirrored hall read at one level a material: no blotches and no cost over the verified tree |

Probes, pictures and notes: `runs/wp10b/repair/` (`notes.md` is the running log; `cmp/` the before/after crops, `sheets/`
the final sheets, `tools/` my copy of the director's gallery with the hose wall reworked and an `@sheenX` option).

**1. WP-10's geometry reachable (bug) - confirmed** (`verify/api2.mjs` rerun: `ribCage({style: 'tube'})` 6436 vertices
against WP-10's 5526; ribArch and the throne/seatN/trough frames had no option at all). Fixed: `ribCage({style: 'tube'})`
(or `'v1'`) builds its spine with WP-10's vertebrae too, and takes `o.vert` for its spine; `vertebralArch(path, {style:
'v1'})`, `ribArch(..., {style: 'v1'})` and `seatGeo(type, {style: 'v1'})` (so `seatRow`) build WP-10's keystone, spined
backs and round-ribbed trough. Proof: `repair/fp.mjs` compares 48 cases made by WP-10's code (8214747) and by the branch's
v1 styles - every one equal to the last float (positions, normals, uv, every attribute, the index); the suite pins 15 of
those fingerprints (`WP10_FP`, "WP-10's shapes stay reachable exactly"). The old claim "ribCage tube = WP-10's" is now
true and the `ribCageTube` pin is WP-10's own 5526.

**2. Cage budgets (bug) - confirmed** (`verify/budget.mjs` rerun: the Choir Lung's cage 27,900 / 9,668 triangles against
WP-10's 18,780 / 4,848; its far vertices 6,416 over CLIENT 0.4's 6k far part). Fixed at the root, so every default is no
heavier than WP-10's at either quality: the new vertebra keeps its rims for the near quality and its articular processes
for `spineColumn` only (288 / 129 vertices against WP-10's 301 / 136; triangles 396 / 138 against 414 / 150), and a band
rib's rings follow its shape (at most 24 a rib, packed toward its knobbed head near, a four-sided section far). Measured
(`repair/budget_kinds.mjs` -> `budget_kinds.out`, triangles near / far, the parts CLIENT 6.x names for the kinds built of
the changed generators):

| kind (tier, L0 budget) | the parts this package changed, as the design names them | WP-10 | WP-10b as verified | repaired | repaired near / L0 |
|---|---|---|---|---|---|
| 6.12 lung (hero, 30k) | the cage (ribCage h 7.8, w 4.8, d 4, n 9) + 6 deep thrones | 41,232 / 11,592 | 50,352 / 16,412 | 33,612 / 9,564 | 112 % |
| 6.17 bloom (standard, 9k) | the trough (ribCage axis z) + the canopy (vertebralArch) | 15,708 / 5,580 | 18,028 / 6,740 | 15,224 / 5,204 | 169 % |
| 6.21 lattice (hero, 16k) | six thrones (seatGeo throne) | 75,348 / 34,896 | 86,772 / 38,160 | 75,348 / 34,896 | 471 % |
| 6.33 ganglion (standard, 9k) | the seat (seatGeo seatN) | 7,702 / 3,302 | 8,598 / 3,558 | 7,702 / 3,302 | 86 % |
| 6.6 lavage (hero, 20k) | eight ribArch (2.4, 3.0, 0.5) | 44,352 / 13,200 | 46,272 / 14,160 | 43,488 / 12,624 | 217 % |
| 6.19 arbour (standard, 10k) | the arbour (ribArch 1.8, 2.4, 2.2) + the board | 12,370 / 3,896 | 13,050 / 4,236 | 12,064 / 3,692 | 121 % |
| 6.25 galley (hero, 20k) | 7 hull ribs (ribArch 5.2, 4.2, 6) + 8 benches | 43,012 / 13,730 | 44,772 / 14,610 | 42,220 / 13,202 | 211 % |
| 6.28 somnarium (row, 8k) | 3 canopy arches (ribArch 4.6, 2.6) + 4 beds | 21,724 / 6,686 | 22,684 / 7,166 | 21,292 / 6,398 | 266 % |
| 6.1 carousel (hero, 28k) | the column (vertebralArch 5.2 m) | 7,038 / 2,550 | 7,718 / 2,890 | 6,732 / 2,346 | 24 % |
| 6.18 orchard (hero, 14k) | the trunk + 6 boughs (vertebralArch) + 6 couches | 44,244 / 14,664 | 46,404 / 15,744 | 43,272 / 14,016 | 309 % |

The lung's cage alone: 11,160 / 2,820 triangles, 7,290 / 2,406 vertices (WP-10's 18,780 / 4,848, 11,838 / 3,772). The
suite checks 11 parts against WP-10's measured counts (`WP10_COST`: "the art pass's defaults cost no more than WP-10's at
either quality"). **For the kinds' builders (not this package's to fix):** at the library's full quality most of these
kinds' named parts were over their L0 budget already with WP-10's library (six thrones are 75k against the Lattice's 16k);
the kinds must build them at a lower `q` (the far figures are `q` 0.45) or simpler - CLIENT 0.4 should be read with that.

**3. Blotches from the whole-level reflection (look) - confirmed** (`verify/cmp/lod_ab_*`). First fixed by reading the
fractional level (trilinear) - blotches gone, but SwiftShader paid 13-23 % at the full quality (two mip levels a fetch:
`repair/perf.txt`). Final fix (`0e1b6a8`): the lit shader reads the hall at one whole level per material (from its base
roughness, a level above the 32-pixel picture's own blockiness), so no level boundary crosses any surface; the pixel's
roughness still scales the reflection's strength smoothly. Proof: `repair/cmp/throne_floor_3way.png` (the floor under the
throne: as verified | repaired - the camouflage blotches and stair-stepped streaks gone), `repair/cmp/hall_floor.png` (the
hall floor's dashed scanlines gone); the suite's source check pins the per-material level. Cost (`repair/perf2.txt`,
SwiftShader 1200 x 600, the better of two runs of 12 frames): hall_v1 235 ms, seats 164, mats 145, the hall of the forms
644 - the verified tree's 235, 165, 142, 646 (WP-10's 179, 119, 109); the cheap level 203 ms both.

**4. uSheen / uTone flash (minor, light rule) - confirmed** (`verify/lightstep.py`). Fixed: the shader scales the
curvature, the hive's veins, bone's age, grime and pores by uSheen on the way to 0 instead of switching them at it; new
exports `stepSheen(U, want)` / `stepTone(U, want)` move the shared values at most `SURF_STEP` (0.05) a frame - a whole
change over 20 frames - junk wants counting as the default, a poisoned value set back. Proof (`repair/tools/
lightstep2.py` -> `repair/lightstep_after.out`, the hall rendered at 1, 0.95, 0.05 and 0):

| change | mean change of the lit pixels' luminance | lit pixels changing > 22 % |
|---|---|---|
| the hall, uSheen 1 -> 0 in one frame (no stepper, as before) | 20.6 % | 42.3 % |
| one stepSheen frame 1 -> 0.95 | 1.2 % | 0.00 % |
| the last stepSheen frame 0.05 -> 0 (no switch at the cheap level) | 1.1 % | 0.00 % |
| one stepTone frame 0.4 -> 0.35 | 1.2 % | 0.00 % |
| WP-10's hall: 1 -> 0 / one step 1 -> 0.95 / 0.05 -> 0 | 22.0 % / 1.4 % / 1.1 % | 51.0 % / 0.00 % / 0.00 % |

The suites: test_hollow_biomech checks the steppers (0.05 a frame, 20 frames to the cheap level, junk, poison, no
uniforms) and that the shader scales uSheen's terms; test_hollow_shaders renders a lit bone sac at uSheen 1, 0.95, 0.05,
0 and uTone 0.35 and checks one step moves a channel by at most 24 of 255 while the whole way moves far more (step max
2, the whole way 32; a mutation restoring the binary gate fails it: the step to 0 jumps by 32). The watch list itself
(`uI`, `uGlowI`, `uInner`) lives in test_hollow_devices.py, outside this package's files - so the rule is stated where the
hub reads it: **the hub writes U.uSheen and U.uTone only through stepSheen / stepTone.**

**5. Bone read as chrome (look) - confirmed** (`verify/cmp/zoom_throne_ribcage.png`). Fixed: bone is matte and porous,
polished only where its ridges are worn, its reflection cut by its stains and pits (SURF bone F0 0.035 -> 0.02, rough
0.55 -> 0.72, its share of the hall `envK` 0.45 x (1 - 0.75 stain) x (1 - 0.6 pore) + 0.25 ridge), no glassy crisp core
on rough surfaces, less greyed (0.42 -> 0.3 toward a warm ivory grey) and half graded. Proof: `repair/cmp/
throne_floor_3way.png`, `repair/cmp/mats_bone_sac.png`, `repair/cmp/final/hall_wp10_verified_repaired.png` (WP-10's
hall: striped camouflage | as verified: chrome | repaired: stained ivory bone), `repair/cmp/knuckles_arch.png`.

**6. Aliasing on small curved forms (look) - confirmed** (`verify/cmp/zoom_mats_aliasing.png`). Fixed: the crisp
highlight's edge follows fwidth uncapped and its core fades where the pixel spans more of the highlight than it can draw
(and on rough surfaces); the curvature fades where the normal turns fast across a pixel (the 2 x 2 quad checker); the
relief fades where the painting's texels are under two pixels (the glittering crosshatch on sinew came from the
per-quad slope of a pixel-sized texture, not only the strands); sinew's strands fade to their mean below a few pixels.
Proof: `repair/cmp/mats_bone_sac.png` (the checker gone), `repair/cmp/mats_sinew_sac.png` (the crosshatch sparkle gone:
one clean wet highlight on soft strands), `repair/cmp/hall_floor.png` (the dashed scanlines gone). What remains on the
carapace (`repair/cmp/carapace.png`) is its own form - each overlapping band shading from its lip, the dark notches the
gaps where one band rides over the next - and the chitin's painted ribs, resolved at that distance, not aliased.

**7. Forms that read cheap (look) - confirmed** (`verify/cmp/zoom_flasks.png`, the sheets). Fixed:
* `knuckles` are seeded tubercles - mounds turned about the surface's normal, their feet flaring into it, each of its own
  size and spacing (`o.jitter` 0.45), leaning, some fused with the next into a ridge-knot (`o.fuse` 0.22), the large ones
  raking a process back - never a row of pegs (`repair/cmp/knuckles_arch.png`; the glyph ring and lintel in
  `repair/sheets/light_t3_1.png` carry a crest of them).
* `flask`: no collar, stepped stem or cross-bar (the grenade), no drooping feed tubes (the spider legs): the glass blown
  long into a tapering neck, the claws closing on a knuckled bone ferrule, a short banded chitin sleeve clasped by a ring
  of scales, one ribbed feed tube from the sleeve curling down along the body into the socket's roots (`o.drop` keeps a
  falling tube) - `repair/cmp/flasks.png`; the flask costs what it did (3,990 vertices near).
* `conduit` is uneven by seed (`o.jitter` 0.35): collars set unevenly, each segment swelling its own amount, the radius
  wandering; the gallery's hose wall (scratch) is now hoses of every girth leaning and bowing, some arching back into the
  wall, webbed and knotted together - `repair/sheets/hall_t3_1.png`.
* `bio_flesh` is long fibred bundles instead of round Worley lobes (the cobbles) - `repair/cmp/flesh_wall.png`.
* The plain WP-10 generators name the art pass's call the factory's kinds use (in their comments and in doc_delta): spar
  -> longBone, vessel -> flask, piston -> spinePiston, bellowsGeo -> ribBellows, ribTube -> conduit, cable ->
  cableBundle, plates -> carapace / plateX, ribArch -> ribArch({style: 'band'}), iris -> iris({style: 'scale'}). Their own
  defaults stay WP-10's (the hard constraint).
Honest read of the whole (`repair/cmp/final/*`, `repair/sheets/*`): clearly better than the verified tree - bone reads as
bone, no camouflage on the floor, no sparkle, the hose wall and the knuckles grown - but the library's demonstration
scenes are still assemblies of parts standing apart more than one organism; that density is the kinds' compositions'
to reach (WP-25 onward), with the junction generators (`rootFlare`, `boneKnot`, `tendonWrap`, `webbing`, `boneClamp`).

**8. Fail-soft (minor) - confirmed** (`verify/fz2.mjs`, `fz3.mjs`; my `repair/fuzz.mjs`: 59 of 101 odd cases threw or
made NaN). Fixed: a path a new generator follows has its points made finite and, with fewer than two of them or none
apart, becomes a 1 mm stub; sizes and counts that are not positive numbers take their defaults or are clamped (ribCage's
and seatGeo's too - valid numbers unchanged, WP-10's shapes still exact). Proof: `repair/fuzz.mjs` 101 of 101 finite, no
throw; the suite feeds 77 of them ("the art pass's forms fail soft"); a mutation removing plateX's clamp fails it.

**API after the repair** (`verify/api2.mjs` rerun against 8214747 and against 13c5d8d): nothing removed or renamed, no
signature changed; the repair adds `SURF_STEP`, `stepSheen`, `stepTone` to bmat.js and options only (`style: 'v1'` on
vertebralArch / ribArch / seatGeo, `vert` on ribCage, `artic` on vertebra, `jitter` / `fuse` / `seed` on knuckles,
`jitter` on conduit). The new generators' own geometry changed where the findings asked (knuckles, flask, conduit, the
new vertebra, ribBand) - none is used outside this package's files today (fp/wp18 and fp/wp19 call none of them).

**Tests after the repair** (hrun wp10b, logs `runs/wp10b/logs/03*`):

| suite | result |
|---|---|
| tests/test_hollow_biomech.py (light) | 41 ok, ALL OK (new: WP-10's shapes exact, costs <= WP-10's, odd inputs, steppers, the shader's continuity) |
| tests/test_hollow_shaders.py (browser) | 14 ok, ALL OK: 31 programs of 32, no shader error, 14 kinds and every part cover pixels, the sheen/tone step check |
| tests/test_hollow_devices.py, people --no-browser, words, hud --no-browser, ufo_client (light) | 57 ok; 101 ok; 19 ok; 29 ok; 46 ok |
| fp/wp18 (90c3e0c) x fp/wp10b merged tree (`repair/m18`) | biomech 41 ok, devices 57 ok, factory_client 46 ok, shaders 14 ok - all green |
| fp/wp19 (a452386) x fp/wp10b merged tree (`repair/m19`) | standins 69 ok, people --no-browser 120 ok - all green |
| `git merge-tree` against factory 5468239, fp/wp18 90c3e0c, fp/wp19 a452386 | clean |
| owncheck `--base 8214747 --head fp/wp10b` | CLEAN (5 files) |

**For WP-18 / the hub (replaces the earlier note):** write `U.uSheen` and `U.uTone` only through `stepSheen(U, want)` /
`stepTone(U, want)` (at most 0.05 a frame); `uSheen` 0 is the cheap level, reached over 20 frames; set `dv.uFloorY` for
the contact darkness as before.

Content gate after the repair, read on every sheet in `repair/sheets` and the crops: nothing sexual or reproductive (the
flask is a glass belly with a long neck in a ferrule and a flat-cut sleeve - no dome, no knob; knuckles are bony
tubercles; the piston's rod a vertebral column; the hanging sacs hold fluid, no person), no gore, no human skull, face or
hand-like bone group, no person but the clothed crowd boxes.

---------------------------------------------------------------------------------------------------------------------

