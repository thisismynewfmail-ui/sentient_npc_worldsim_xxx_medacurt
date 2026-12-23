# WP-10b - the Hollow factory's art pass (art director and builder's report)

Branch `fp/wp10b` (worktree `.claude/worktrees/fp-wp10b`), base `factory` @ `8214747`. Six signed commits (and six more
from the repair after the verification - the next section), each ending
with the two attribution lines; `owncheck.py --base 8214747 --head fp/wp10b` CLEAN (5 files, exactly the package's
list); `git merge-tree --write-tree factory fp/wp10b` clean against `factory` @ `78fba66`; the worktree is clean (no
`.pyc` touched).

| commit | what |
|---|---|
| `744aa4d` | textures.js: bio layers for the art pass - bone, chitin, flesh repainted, height in alpha, `bio_env` (explorer A) |
| `faf828a` | bmat.js: wet surfaces - the hall mirrored, crisp highlights, crevices, ivory bone, oily chitin, glistening flesh, `uTone`, `uSheen` (explorer A, tidied) |
| `76f1bf9` | biomech.js: the forms - tubeGrid, longBone, ribBand, conduit, junctions, spineColumn, flask, knuckles, cableBundle, webbing, carapace... (explorer B, tidied) |
| `ef485f8` | art direction: pearly cartilage, calmer chitin film and veins, crevices without blocks; the piston and bellows reworked |
| `7f25ed6` | art direction: the factory's grade by default (`uTone` 0.4); the hive's veins and the bone's cracks fainter |
| `13c5d8d` | test_hollow_biomech: the art pass's surface defaults pinned |

Files: `web/js/textures.js` (bioLayers' painters only), `web/js/hollow/bmat.js`, `web/js/hollow/biomech.js`,
`tests/test_hollow_biomech.py`, `tests/test_hollow_shaders.py`.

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
| fp/wp18 x fp/wp10b merged tree (`repair/m18`) | at fp/wp18 90c3e0c: biomech 41 ok, devices 57 ok, factory_client 46 ok, shaders 14 ok; again at the repair's head against fp/wp18 0d3d5ca (its repair in flight): factory_client 56 ok, shaders 14 ok, biomech 41 ok - all green |
| fp/wp19 (a452386) x fp/wp10b merged tree (`repair/m19`) | standins 69 ok, people --no-browser 120 ok - all green |
| `git merge-tree` against factory 683a3f2, fp/wp18 0d3d5ca, fp/wp19 a452386 (and earlier factory 5468239, fp/wp18 90c3e0c) | clean |
| owncheck `--base 8214747 --head fp/wp10b` | CLEAN (5 files) |

**For WP-18 / the hub (replaces the earlier note):** write `U.uSheen` and `U.uTone` only through `stepSheen(U, want)` /
`stepTone(U, want)` (at most 0.05 a frame); `uSheen` 0 is the cheap level, reached over 20 frames; set `dv.uFloorY` for
the contact darkness as before.

Content gate after the repair, read on every sheet in `repair/sheets` and the crops: nothing sexual or reproductive (the
flask is a glass belly with a long neck in a ferrule and a flat-cut sleeve - no dome, no knob; knuckles are bony
tubercles; the piston's rod a vertebral column; the hanging sacs hold fluid, no person), no gore, no human skull, face or
hand-like bone group, no person but the clothed crowd boxes.

---------------------------------------------------------------------------------------------------------------------

## How the decision was made

I read WP-10's sheets (`runs/wp10/sheets/*`), both explorers' before/after sheets, their montages and their patches, and
then built the two studies together in one worktree and rendered the combination (my tool: `runs/wp10b/director/tools`,
B's gallery page with A's sheets and options merged, plus a `machines` sheet). The two studies were made apart but are
complementary: A changed only surfaces (bmat.js, textures.js), B only forms (biomech.js). Together they fixed every
weakness the coordinator named; read side by side, they also showed four new faults the combination made and a few
places still short - those are the art-direction commits.

## What shipped, and why (judged from the pictures against the brief)

**Surfaces (explorer A, `744aa4d` + `faf828a`):**
* **Bone reads as bone.** The old `bio_bone` tiled the wall painter's rows of ribs 12 times a metre (bamboo /
  camouflage); the new layer is ivory lamellae along the part with pores and tobacco staining, and the lit shader ages
  it by cavities, blotches and grime runs, polishes its ridges and keeps it ivory under the hive's green. The single
  most visible change in every sheet and on the 14 kinds.
* **Wet, glossy, deep.** `bio_env` (a 32 x 32 picture of a hall painted from the hive's palette, layer 20) is mirrored
  by every glossy surface (Schlick, one whole-mip fetch by roughness, per-material F0/roughness in `SURF`); crisp
  glassy cores inside the highlights; chitin's oily thin film; flesh glossy on its lobes; cartilage with lamplight
  through it; membranes back-lit, veins dark on them; glass bright along its thickness. The floor became wet black
  obsidian with streaked reflections of the lamps and the glyph ring.
* **Height in alpha** for every lit detail layer, so relief and crevice darkness come from a real height.
* **Contact darkness** (`dv.uFloorY`, off by default) and undersides taking less of the hall's light: devices sit
  heavy on their floor.
* **The hive's veins in world space**, running on from part to part - everything that touches shares one network.
* **`uTone`** (the grade toward cold monochrome steel; glows, veins, glyphs and status colours never graded) and
  **`uSheen`** (0 = the cheap level).

**Forms (explorer B, `76f1bf9`):** `tubeGrid` (radius round the section as well as along it) under: `conduit` with
vertebral collars (the strongest single change in the hall: hoses that breathe, grip and grow into the floor),
`spineColumn`, `ribBand` (and the ribCage built of it), `longBone`, the junctions (`rootFlare`, `tendonWrap`,
`boneClamp`, `boneKnot`), `knuckles`, `cableBundle`, `webbing` (the vault's membranes), `carapace`, `flask` (no longer a
soda bottle: lobed ribbed glass in knuckled claws, a valve stem, drooping feed tubes), the scale iris, `plateX`; the new
vertebra and band ribs as defaults (WP-10's shapes reachable by `style` - exactly since the repair, finding 1). B's hall composition (the band arches with
knuckled spines, the hose wall, the collared trunk, the vault webbing) is the demonstration scene.

**Art direction (mine, `ef485f8` + `7f25ed6`):**
* **Cartilage repainted without rings.** In the combination every cartilage conduit and trachea showed rings beating
  against the form's own rings; `bio_cart` is now pearly blue-white with faint fibres along the part and a mottle going
  pink where it thins, and cartilage drops its `uRib` stripes - the rings are the form's.
* **Crevices without blocks.** A's screen-space curvature crease came out as a grid of dark rectangles on every fluted
  or ribbed form (the curvature is estimated a triangle at a time; the conduits' flutes alternate sign within three
  vertices). Band-limiting it did not cure it (pictures `director/sheets/c3`, `c4`), so the occlusion now darkens by
  the painting's cavities only; the curvature still ages bone and polishes its ridges, where the forms are smooth.
* **Chitin's film calmed** (a narrow gunmetal band of hues at a third of A's strength: the foreground trunk read as an
  oil slick) and **the veins on chitin** made dark grooves faintly lit, not neon worms across a flat wall; the veins on
  bone faint (they read as dark sutures along the arches); **bone's cracks** fewer and shallower (at 3 tiles a metre
  the same dark marks repeated along every long bone).
* **The piston reworked.** B's `spinePiston` sleeved its cylinder in five rib pairs - it read as a spine in ribs and the
  body vanished. Now: a cylinder of overlapping chitin bands (`carapace`) on a stepped foot, two bone clamps with lugs,
  two pairs of gripping ribs from the back spine (the bands show between them), a rod of vertebrae with transverse
  processes and a spinous blade, and a ribbed feed hose grown from its foot into the floor (new key `feed`).
* **The bellows reworked.** B's `ribBellows` read from the front as a stack of rings; now flat sinew straps run over the
  pleats from plate to plate, each drawing the crests in so the folds swell between them like quilting (new key
  `straps`), and the plates' rims are knuckled. Shown in flesh (an organ) and in chitin (a black machine bellows) on the
  `machines` sheet.
* **The factory's grade by default (`uTone` 0.4).** A offered the grade as an option (recommending 0.5). Read on the
  hall (`director/sheets/c2`: 0, 0.3, 0.5) and on the 14 kinds by day and night (`director/v1_tone_a.png`): at 0.4 bone
  silvers, the palette goes cold and Giger-like, and every kind still reads as itself; the status colours are untouched
  by construction. The hub may write another value (0 = full colour).
* **longBone and ribBand keep the sweep's uv** (v along the part). B defaulted them to `grain: 'along'`, which with A's
  bone layer (fibres along v) would have turned the fibres into rings - bamboo again. `grain: 'along'` stays an option.

## What was rejected, and why

* From A's study (its iterations 1-6): Voronoi chitin plates (cobblestones), Voronoi flesh lobes (honeycomb), heavy
  bone pores (leopard spots), a strong rainbow film (cheap oil slick), a wide green glow in plate seams (a cracked egg).
* From B's study: `grain: 'along'` as every bone part's default (bark); a claw of knuckled long bones with webbing (it
  read as a skeletal hand - no human bones in machinery); a dome-and-stub valve on the flask (could read as a breast
  form - replaced by a stepped stem with a cross-bar); a membrane hose wall over bright cores (neon signage).
* Mine: the curvature crease in the occlusion (blocks on fine forms - see above); B's sleeve of five rib pairs on the
  piston; B's plain accordion bellows; rounded bellows crests (tried: they read as stacked inner tubes, `c4`); the
  full-strength film and neon veins; the grade at 0 by default.
* Kept but optional: `uEtch` (the glass's etched scale - a modest gain on plain vessels; the flask's lobed glass does
  not need it), `ribArch({style: 'band'})` (+48 % over its default), `iris({style: 'scale'})`, `plateX` (subtle on
  near-black chitin, better with the mirrored hall; harmless in the library).

## Measured costs

* **Programs: 31 of 32**, unchanged - measured by `tests/test_hollow_shaders.py` with the real renderer over the 14
  kinds, the warm-up scene and 67 parts (no new define, no new program form; the new uniforms are fixed or shared).
* **Texture memory:** one more bio layer (`bio_env`): 4 KB + mips, the array ~115 KB. No new texture.
* **Per frame (JS):** 0 THREE objects, 0 typed arrays (the suite's 600-frame counting check passes); APPLY writes one
  more per-device uniform on lit (`uFloorY`) and glass (`uEtch`) draws. Nothing new runs per frame: every generator is
  build-time.
* **GPU, SwiftShader 1200 x 600** (the design's upper bound; the better minimum of two runs of 12 frames, the same
  sheets on the base tree and on the branch; `director/perf.txt`):

  | sheet | WP-10 (8214747) | WP-10b | WP-10b at the cheap level (`uSheen` 0) |
  |---|---|---|---|
  | WP-10's hall composition (`hall_v1`) | 182 ms | 241 ms (+32 %) | 207 ms (+13 %) |
  | bones (WP-10's cells; the vertebra now has more vertices) | 90 ms | 128 ms (+42 %) | - |
  | seats (the throne/seatN spines and trough ribs grew) | 120 ms | 169 ms (+41 %) | - |
  | mats (each lit material on three parts) | 108 ms | 152 ms (+41 %) | 131 ms (+21 %) |
  | the hall of the forms (620k triangles, a test scene) | - | 661 ms | - |

  The larger part of the increase is the per-fragment surface work (env fetch, curvature, veins, bone age, the grade);
  part of the parts-sheet increase is geometry (the new default vertebra +22 %, band ribs). The cheap level keeps the
  hall within +13 %.
* **Vertex counts** (full / far): every new part printed and pinned by the suite (±25 %) - in `doc_delta.md` section 3.
  The new forms put hero detail only at `q` >= 0.7; the far quality keeps the silhouette (the suite's "far at most
  80 %" check holds for every part). Watch: a flask ~4k near (racks: `q` 0.45 or `tubes: 0`), a conduit ~670 a metre
  near, the throne frame 9140 -> 11690 and the trough frame 7187 -> 9000 (the new vertebrae and band ribs - as verified;
  since the repair every default is at or under WP-10's: throne 9072, trough 7032, see finding 2 above), the
  reworked piston 5.9k and bellows 8.4k near (2.5k / 3.4k far).
* **Light rule:** nothing new varies in time (and since the repair the shared uSheen / uTone move only through
  stepSheen / stepTone, at most 0.05 a frame - finding 4); the crisp highlights are antialiased (one `fwidth`); the veins' glow
  follows the device's watched `uGlowI`; VEIN and GLYPH untouched.

## API (WP-18 is building against these files)

Additive only - every export listed before and after: biomech.js adds `tubeGrid frameAt pathLength longBone conduit
collarAt rootFlare tendonWrap boneClamp boneKnot spineColumn ribBand flask spinePiston ribBellows knuckles plateX
cableBundle webbing carapace`; bmat.js adds `ENV_LAYER GL_ENV SURF`; textures.js's export list is unchanged. No export
removed or renamed, no signature changed, no return shape changed (spinePiston gains `feed`, ribBellows `straps` - both
new this package). Defaults changed for the look, the old geometry reachable exactly (the repair; the suite pins it):
`vertebra` and `vertebralArch` (WP-10's: `{style: 'v1'}`), `ribCage` (WP-10's: `{style: 'tube'}` or `'v1'`), `ribArch` and
`seatGeo` / `seatRow` (WP-10's: `{style: 'v1'}`). Look data changed: the repainted bio_chitin, bio_bone,
bio_flesh, bio_cart; `bioLayers()` returns 21 layers (`bio_env` the 21st: every older index unchanged), the texture's
depth 21; LIT.bone `uTexK` 0.5, LIT.flesh `uGloss` 0.8; `makeUniforms()` gains `uTone` (0.4) and `uSheen` (1). The 14
kinds of today (devices.js) use only the old kit, so their geometry is unchanged; their surfaces take the new materials.
WP-18's branch (`fp/wp18`) does not touch these files and builds its uniforms with `makeUniforms()`.

**For WP-18 / the hub:** set `dv.uFloorY` (the device's floor, world y) to get the contact darkness; move `U.uTone`
(0 = full colour) and `U.uSheen` (0 = the cheap level) only through `stepTone` / `stepSheen` - at most 0.05 a frame
(the repair, finding 4).

## Tests (all through `hrun wp10b`, from the worktree; logs in `runs/wp10b/logs/`)

| suite | result |
|---|---|
| `tests/test_hollow_biomech.py` (light) | 36 ok, ALL OK in ~1.9 s (the new surface-defaults check red under a mutation: grade 0 or floor darkness on by default) |
| `tests/test_hollow_shaders.py` (browser) | 13 ok, ALL OK in 5 s: no shader error, `gl.getError()` 0 in every phase, 31 programs, the 14 kinds each cover pixels, 67 parts each cover pixels |
| `tests/test_hollow_devices.py` (light) | 57 ok |
| `tests/test_hollow_people.py --no-browser` (light) | 101 ok |
| `tests/test_hollow_words.py` (light) | 19 ok (no forbidden word in the shader text or textures.js strings) |
| `tests/test_hud.py --no-browser` (light) | 29 ok |
| `tests/test_hollow_ufo_client.py` (light) | 46 ok |
| `owncheck.py --base 8214747 --head fp/wp10b` | CLEAN (5 files) |
| `git merge-tree --write-tree factory fp/wp10b` (factory @ 78fba66) | clean |

## The pictures (read, every one; `runs/wp10b/sheets/`)

* `bones`, `soft`, `glass`, `light`, `seats`, `hall` at t 0.6 and 3.1 (breathing, flow, growth, the hatch, the pump
  moving between them). `hall` is the hall of the forms (B's composition on the final library).
* `montage_hall_wp10_vs_wp10b.png` - WP-10's hall (rendered at 8214747) | the same hall on WP-10b | the hall of the
  forms | the hall from the side and close. The striped camouflage bone becomes silvered ivory, the matte floor wet
  obsidian, the hoses breathe and grip, the vault fills with ribs, knuckles and membrane.
* `hall_v1_t3_1.png` (WP-10's composition on the new library), `hall2_t3_1.png`, `hall@cheap_t3_1.png` (the cheap
  level), `hall@mono_t3_1.png` (the grade at 1 - full Giger steel, status colours intact).
* `machines_t3_1.png` (the reworked piston from front and back, the strapped bellows close, plateX, a carapace trunk
  with a conduit and knuckles, the pump with chitin pleats), `mats_t3_1.png` (each lit material on a sac, a ribbed tube
  and vertebrae), `forms1..4_t3_1.png` (the forms beside what they replace).
* The 14 kinds of today on the final materials: `v1/<kind>.png` (each kind occupied and empty, day and night, close and
  from 30 m), WP-10's in `v1_wp10/`, and `v1_compare_1.png` / `v1_compare_2.png` (day, night and close, WP-10 | WP-10b).
  Every kind reads as itself; their bone (the frame's arm, the loom's frame, the berth's uprights, the maw, the organ's
  pipes) is ivory instead of green-striped camouflage; the cocoon's amber is a little muted by the grade.
* WP-10's base sheets for comparison: `wp10_base/`.

**Content gate**, read on every sheet: nothing sexual or reproductive in any form, texture or name (pistons are
vertebral rods in chitin housings, tubes ribbed and collared, irises scales and blades, the flask's valve a stepped
stem); no gore (red only in glass, tubes, cushions and flesh tissue - nothing open, spilling or hanging); no human
skull, face or bone - the bone is the aliens' own (no hand-like groups); no person in the library's sheets but the
clothed crowd boxes. Two pre-existing v1 pictures need the coordinator's eye (not this package's files, unchanged in
form): the **Hush Cradle** draws its occupant inside a translucent membrane chrysalis (the gate's "no person enclosed in
a fleshy sac or pod"; flagged by WP-10, WP-18's residue), and the **Skin Vat** shows its occupant in a glass vat (glass,
not a sac).

## Deviations and notes

1. `uTone` defaults to 0.4, not 0 (A's default) or 0.5 (A's recommendation): the factory's look by default, chosen
   from the pictures; the 14 kinds' surfaces change accordingly (still recognisable).
2. The curvature crease no longer darkens the occlusion (A's shipped it); it still ages bone. Crevice darkness comes
   from the layers' height, contact darkness and the forms.
3. `spinePiston` and `ribBellows` differ from B's study (reworked, new keys `feed`, `straps`; counts re-pinned with
   reasons in the test).
4. `longBone`/`ribBand` default to the sweep's uv (B: `grain: 'along'`).
5. Costs on SwiftShader are higher than A measured for its study alone (+32 % on the hall against A's +26 %): the grade
   is on by default and the parts sheets carry the new, heavier default vertebra and band ribs.
6. The flesh layer's lobes read as blisters / cobbles on a very large flat plane (the gallery's back wall in
   `hall_v1`); on device parts (cushions, ducts, pleats) they read as glossy tissue. The game's walls are the terrain's
   painters, untouched.

Scratch (never in the repository): `runs/wp10b/director/` - `tools/` (parts_gallery.mjs, parts_page.mjs with the
machines sheet and @mono/@half/@tone/@cheap options, render.sh, perf.sh, montage.py, v1_montage.py), `sheets/c0..c9`
(the iterations), `v1_base`, `v1_t0`, `v1_t45`, `perf.txt`, `notes.md`, `patches/`.
