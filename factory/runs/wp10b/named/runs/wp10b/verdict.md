# WP-10b verifier's verdict - the Hollow factory's art pass

**Verdict: FAIL** (8 findings: 2 bug, 2 minor, 4 look). Branch `fp/wp10b` @ `13c5d8d` (six commits on `factory` @
`8214747`), verified 2026-12-19 from a fresh detached worktree (`.claude/worktrees/v-wp10b`, removed at the end). Probes,
pictures and notes: `runs/wp10b/verify/` (notes.md is the running log).

The art pass is real progress - the bamboo/camouflage bone is gone, the floor and glossy parts are wet, the conduits have
collars and segments, the library gained junctions, spines, band ribs, a flask in claws, a reworked piston and bellows -
and it is clean on process (signatures, attribution, ownership, programs 31/32, every suite green, WP-18's and the
factory's merged trees green, the content gate clean). It is not finished: one hard constraint (WP-10's geometry
reachable) is broken while the report says it holds, the new ribCage default blows the budgets of the kinds the design
builds from it (the cheap level of the Choir Lung's cage doubles), a quantised reflection LOD paints camouflage blotches
on every flat glossy surface, the new shared uniforms can flash the whole picture, and in the pictures bone now reads as
chrome, small forms alias, and several forms still read cheap.

## Findings (most severe first)

1. **bug - WP-10's geometry is not reachable for `ribCage`, `ribArch` and three `seatGeo` frames; the report, doc_delta
   and suite call `ribCage({style: 'tube'})` WP-10's shape, and it is not.**
   Evidence: `verify/api2.mjs` -> `api2.out.json` (`oldReach`, exact positions, base 8214747 vs branch): WP-10's
   `ribCage()` has 5526 vertices, `ribCage({style: 'tube'})` 6436 - the cage's spine (biomech.js:477) calls
   `vertebralArch` with no style, so it always gets the new vertebra (also with `vert: {style: 'v1'}`; only `spine:false`
   matches). `ribArch(2.4, 2.2, 0.6)` 3355 -> 3745 (keystone `vertebralArch`, :1196) and `seatGeo('throne')` frame 9140 ->
   11690, `'seatN'` 5280 -> 6480, `'trough'` 7187 -> 9000 (spine :950, trough cage :903) change with no option at all
   (`style: 'v1'`/`'tube'` ignored). Only `vertebra({style: 'v1'})` and `vertebralArch(p, {vert: {style: 'v1'}})`
   reproduce WP-10. The suite pins `ribCageTube: 6436` under "WP-10's shapes stay reachable"; report.md (API) and
   doc_delta section 3 ("WP-10's `ribCage({style: 'tube'})`: 6436 / 2504") repeat it. Hard constraint: "If a default must
   change for the look, keep the old geometry reachable by an option and say so."
   Fix: thread the vertebra style through - `ribCage({style: 'tube'})` (or an `o.vert`) builds its spine with
   `vert: {style: 'v1'}`; `seatGeo(type, {style: 'v1'})` and `ribArch(..., {style: 'v1'})` build WP-10's frames; pin exact
   position equality with WP-10 in test_hollow_biomech; correct report.md and doc_delta.

2. **bug - the new `ribCage` default (band ribs) makes the cages the design names much heavier at both qualities; the far
   (cheap) quality of the Choir Lung's cage doubles.**
   Evidence: `verify/budget.mjs`, `budget2.mjs` -> `budget.out` (triangles = index count / 3). CLIENT 6.12's cage
   (`ribCage` h 7.8, w 4.8, d 4.0, n 9, open 0, r0 0.11 -> r1 0.05): near 18,780 -> **27,900** (+49 %, 93 % of the whole
   hero kind's 30k L0 budget in CLIENT 0.4; static vertices 11,838 -> 17,160), far q 0.45 4,848 -> **9,668** (+99 %; the
   kind's entire L1 allowance is 40 % of L0). CLIENT 6.17's Root Bloom trough (standard, 14k) 8,670 -> 10,310 near,
   3,030 -> 3,850 far. `seatGeo('throne')` 12,558 -> 14,462 a seat (CLIENT 6.21's Lattice seats six: 75k -> 87k against
   30k), seatN 7,702 -> 8,598, trough 10,146 -> 11,882. `ribCage({style: 'tube'})` still costs 19,180 for the lung (new
   spine). The report's "the far quality keeps the silhouette, cheaply" is checked only as far <= 80 % of near per part;
   no part or kind is set against CLIENT 0.4.
   Fix: cap ribBand's rings by arc length and q (radial 6 and fewer segments a metre at far; the knob head near only) or
   default long cages to the cheaper rib; measure L0/L1 for the kinds whose sections name these parts (6.12, 6.17, 6.21,
   6.33, the ribArch users) in the report; keep WP-10's cage reachable (finding 1) as a fallback.

3. **look - the reflection's whole-mip LOD paints hard-edged camouflage blotches on flat glossy surfaces.**
   Pictures: `verify/cmp/zoom_floor.png` (WP-10 | WP-10b, the floor under the throne), `verify/cmp/lod_ab_floor_zoom.png`
   and `lod_ab_seats.png` (as shipped | the same tree with `floor(lod + 0.5)` replaced by `lod` in `GL_ENV envAt`,
   scratch copy `verify/patched_lod`: the blotches vanish). Cause: LIT_FRAG modulates roughness by noise and cavities
   (metal `rough *= 0.7 + 0.6 * n`, chitin `0.7 + 1.1 * cav`, flesh `0.6 + 1.0 * cav`, bone by ridge) and the mirrored
   hall jumps a whole level wherever it crosses a boundary - dark islands on plates, panels, plateX, the capsule hull and
   floors, the very camouflage read the pass was meant to remove from bone.
   Fix: pass the fractional lod (the bio array is LinearMipmapLinear: one `textureLod` blends the two levels) or dither
   it; keep the roughness modulation smooth across level boundaries.

4. **minor - light rule: the new shared uniforms `uSheen` and `uTone` can flash every lit surface; neither is guarded or
   watched.** Evidence: `verify/lightstep.py` -> `lightstep.out`: `U.uSheen` 1 -> 0 changes 43.4 % of the lit pixels of the
   hall of the forms by more than 22 % in luminance in one frame (mean 20 %), 55.2 % on WP-10's hall; `uTone` 0.4 -> 0
   changes 0.8 % (mean 9.8 %). LIT_FRAG gates curvature, the hive's veins and bone age with `if (uSheen > 0.0)`, so easing
   cannot soften the switch; there is no stepper (as `stepLamp` is for lamps) and the light-rule checks watch only `uI`,
   `uGlowI`, `uInner` and the lamps - while the report tells WP-18/the hub to drive both ("`U.uSheen` 0 is the cheap
   level", "consider easing `uTone` toward 0 outdoors"). A frame-time quality governor toggling the cheap level would
   strobe the whole picture.
   Fix: make the gated terms scale continuously with `uSheen`; add `stepSheen`/`stepTone` (at most 0.2 a frame) or state
   that `uSheen` is a setting chosen once, never per frame; add both names to the light-rule watch list.

5. **look - bone now reads as polished chrome/pewter, not bone.** Pictures: `verify/cmp/zoom_throne_ribcage.png`,
   `verify/cmp/seats_t3_1_base_vs_new.png`, `verify/cmp/bones_t3_1_base_vs_new.png` (WP-10's shapes on WP-10b: throne,
   couch and bench frames, spars, ribArch hoops and iris ring read as stainless-steel furniture and plumbing with red
   vinyl cushions; band ribs as steel sickles), against `verify/sheets_newD/hall@cheap_t3_1.png` vs `hall_t3_1.png`: with
   the reflection off, the same bone reads as warm ivory. The mirrored hall (bone F0 0.035, rough 0.55), the grade (0.4)
   and the "bone stays ivory under green light" desaturation (0.42 toward grey) together turn ivory into metal. The
   coordinator's "bamboo / camouflage" is fixed; "reads as bone" is not yet.
   Fix: cut bone's reflection (rougher, env scaled down by stain and cavities), grade bone less so it keeps a warm ivory,
   break the polish with matte porous areas so only ridges shine.

6. **look - the new lighting aliases on small and curved forms.** Pictures: `verify/cmp/zoom_mats_aliasing.png` (mats
   and forms4, 3x nearest): a 2x2-pixel checker in bone's highlight (curvature and ridge come from per-quad derivatives
   of the normal and still drive bone gloss and roughness), sinew's strands each catching the crisp core (a sparkling
   crosshatch over the whole part), stair-stepped highlight bands and black notches on the chitin carapace;
   `verify/cmp/zoom_hall_floor.png`: the hall floor's reflections break into 1-px dashed scanlines. In motion these crawl
   and sparkle; `aw = min(fwidth(nh) * 1.5, 0.03)` caps the antialiasing exactly where small curved parts need more.
   Fix: let the crisp core's width follow fwidth uncapped (or fade the core where fwidth is large and with distance),
   keep the curvature-driven polish off high-frequency detail, fade sinew's strand gloss with distance.

7. **look - forms that still read cheap or wrong, and the whole is not yet Giger-grade.** Pictures:
   `verify/cmp/zoom_flasks.png`, `verify/sheets_newD/glass_t3_1.png` (claw-held flasks with the cross-barred valve stem
   read as hand grenades on a rack or carriage lanterns; the drooping feed tubes as spider legs);
   `verify/sheets_newD/bones_t3_1.png`, `light_t3_1.png`, `hall_t3_1.png` (knuckle strips are identical, evenly spaced
   pegs - rivets, push-pins, fairy lights - along every arch, lintel and glyph ring; the hose wall behind the orrery
   reads as neon tubes / organ pipes); the flesh wall's lobes read as cobbles (the builder's own deviation 6); and
   `verify/cmp/{bones,soft,glass}_t3_1_base_vs_new.png`: WP-10's spar, default ribArch, piston, bellowsGeo and vessel are
   unchanged in form (plain tubes, a soda bottle, a stack of rings), so any kind built from those calls looks as before.
   Read against WP-10 (`verify/cmp/hall_t3_1_base_vs_new.png`, `runs/wp10b/sheets/hall_t3_1.png`): clearly better - wet
   obsidian floor, silvered bone instead of camouflage, breathing collared conduits, junctions - but the parts stand
   apart, clean and evenly spaced, little is fused into anything, crevices stay shallow: not yet the "everything grown
   into everything" density the brief asks for.
   Fix: seeded jitter of knuckle size, spacing and fusing (merge them into the rib's crest); a tapered neck into the
   socket for the flask instead of the collar and cross-bar; break the hose wall's regularity (radii, collars, sag,
   membrane between); show the library through compositions that fuse parts (and say in the doc which calls the kinds
   should use instead of spar/vessel/piston/bellowsGeo).

8. **minor - fail-soft: degenerate input throws or makes NaN in the new generators.** Evidence: `verify/fuzz.mjs`,
   `fz2.mjs`: `conduit([[0,0,0],[0,0,0]], 0.08)` (a zero-length run) throws a TypeError inside CatmullRomCurve3.getPoint
   - `sweep`/`ribTube` take the same path; `webbing([[0,0,0]], [[0,1,0]])` throws; `plateX(0.5, 0)` yields 98 NaN
   positions (THREE: "Computed radius is NaN"). Invariant 5 (fail soft) and WP-10's repair standard ("odd inputs finite")
   are not met by the new forms.
   Fix: dedupe/guard degenerate paths (a stub or empty geometry), clamp plateX's sizes, add them to the suite's
   odd-inputs check.

## Checked and clean

* Commits: 6 (`744aa4d faf828a 76f1bf9 ef485f8 7f25ed6 13c5d8d`), each `gpgsig` 1, each ending with the two attribution
  lines; no model name in messages or diff beyond the mandated trailer; no `.pyc`; `owncheck.py --base 8214747 --head
  fp/wp10b --allow runs/wp10b/allow.txt` CLEAN (5 files).
* API (`verify/api2.mjs`): no export of biomech.js, bmat.js or textures.js removed or renamed; every function's parameter
  list and length identical; added: biomech 20, bmat `ENV_LAYER GL_ENV SURF`; `BIO_LAYERS` appended (`bio_env` the 21st,
  every older index unchanged); `makeUniforms` adds `uTone` 0.4, `uSheen` 1; per keys added with off defaults
  (`uFloorY` -1e4 on lit, `uEtch` 0 on glass); old generators keep every return key and attribute; LIT changes only
  bone uTexK 0.4 -> 0.5 and flesh uGloss 0.55 -> 0.8 (both reported); terrain painters untouched; no GLSL name collision
  with any other branch (`tone`, `uTone`, `uSheen`, `envAt`, `lampLightT` used nowhere else).
* Merges: `merge-tree` clean with fp/wp18 (`08dcd71`), factory @ `5cd005b` (`26f11ab`), fp/wp19 (`85ecb7e`). WP-18's
  merged tree: test_hollow_factory_client (44 ok; 0 THREE, 0 typed arrays in 600 frames, heap 224 B a frame - as on
  fp/wp18 alone), devices, biomech, words, ufo_client, panel_client, people --no-browser, shaders (31 programs) all
  green. factory x wp10b: the client suites green. fp/wp19 x wp10b: test_hollow_standins has one FAIL (dynamo seats) -
  identical on fp/wp19 alone, pre-existing.
* Budgets: programs 31 <= 32 measured with the real renderer (SwiftShader) on the branch and on the merged tree; no new
  define or program form; no `#extension`; `textureLod`/`fwidth` are core GLSL ES 3.00; every shader compiles on
  SwiftShader (suite + every gallery sheet: no shader error, glError 0). Per frame: APPLY and stepLamp make 0 typed
  arrays (`verify/alloc.mjs`) and no THREE object; every generator is build-time.
* Light rule: no new `uTime` term in any changed shader; VEIN and GLYPH bodies untouched; glows, veins, glyphs, seam glow
  and fluids' own light kept out of the grade; the crisp glints scale with the watched lamp strengths.
* Content gate: every sheet I rendered and read (bones, soft, glass, light, seats, hall at 0.6 and 3.1; hall2, hall_v1,
  hall@cheap/@mono/@tone0, machines, mats, forms1-4, plus WP-10's six sheets on both trees) and every new name,
  comment and string: nothing sexual or reproductive (the piston's rod is a vertebral column, irises are chitin scales
  and blades, the flask's stem a valve, horns flared trumpets), no gore, no human skull, face or hand-like bone group, no
  person but the clothed crowd boxes. Word hits are mechanical (`strip of knuckles` in a comment, `wound` = wound round,
  a cylinder's `mouth`, `oil slick`).
* Reproducibility: my renders of the director's sheets from my worktree are pixel-identical to `runs/wp10b/sheets/`
  (bones, soft, glass, light, seats, hall, hall2, @cheap, @mono, forms1-4); machines, mats and hall_v1 differ in ~1 % of
  pixels from lamp state the scratch tool carries between sheets (render order), not from code.

## Tests run (hrun wp10b-v, logs in `runs/wp10b-v/logs/`)

| suite | tree | result |
|---|---|---|
| test_hollow_biomech.py (light) | branch | 36 ok, ALL OK |
| test_hollow_shaders.py (browser) | branch | 13 ok, ALL OK, 31 programs, 67 parts and 14 kinds cover pixels |
| test_hollow_devices.py (light) | branch | ALL OK |
| test_hollow_people.py --no-browser (light) | branch | 0 failures |
| test_hollow_words.py (light) | branch | 0 failures |
| factory_client, devices, biomech, words, ufo_client, panel_client, people --no-browser, shaders | fp/wp18 x wp10b | all green |
| biomech, devices, words, ufo_client, panel_client, people --no-browser, hud --no-browser | factory 5cd005b x wp10b | all green |
| standins, people --no-browser, biomech | fp/wp19 x wp10b | standins 1 FAIL = fp/wp19 alone (pre-existing); others green |

Not re-measured: the report's SwiftShader timings (+32 % hall, +13 % at the cheap level) - the heavy lanes were held by
other verifiers' long suites; the cheap level was checked for its picture and light-rule effect instead (finding 4).

## Notes for the coordinator

* Pre-existing, not this package's files: the v1 Hush Cradle still draws its occupant inside a translucent membrane pod
  (`verify/cmp/cradle_wp10_vs_wp10b.png`; the art pass leaves it essentially as WP-10 drew it); WP-18's open cradle
  replaces it.
* APPLY's per-draw writes box doubles: 2.55 -> 3.64 KB of new-space a frame for 57 materials in my Node harness (the new
  per keys); not a THREE object or typed array, and pre-existing in kind.
* Every finding above needs only the package's five files.
