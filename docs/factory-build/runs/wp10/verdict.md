# WP-10 Part library, materials, shaders (CLIENT, I-B) - verifier's verdict

**Verdict: FAIL** - 1 MUST, 2 SHOULD, 4 NIT. The package is clean in its mechanics, its suites are green and have teeth,
and the materials and shaders are good work. But the transit car it ships per audit A4 cannot hold the upright seated
woman A4 and the errata require, and two API defects in files no later package may edit (Appendix A ends their owner
order at WP-10) need fixing now.

Verifier: a fresh detached worktree `.claude/worktrees/v-wp10` at `fp/wp10` = `eb1bcd3` (base `factory` 5444a31). Every
run went through `hrun wp10-v ...`; logs: `runs/wp10-v/logs/`. Probes, tools and pictures (the three verifier sheets are also copied into `runs/wp10/verify/`):
`runs/wp10/verify/` (scripts), `out/wp10-v/` (outputs, pictures in `out/wp10-v/sheets/` and `out/wp10-v/compare/`).

## What would be wrong if the builder cut a corner (written before running anything)

1. The car of audit A4 drawn as an opaque shell, but not checked against the woman who must sit upright in it.
2. Seat heights tested against the generator's own table instead of CLIENT 5.2 (and poses.js later).
3. The light rule claimed "inside the shader" but with an unbounded channel left over (fronts, lamps).
4. The no-allocation claim proved only for the happy path; NaN or junk inputs from tiles poisoning shared uniforms.
5. The program budget counted on a tidy set of forms that the real 14 kinds do not use.
6. v1's 14 kinds changed by the new materials (DoubleSide, the uSide pass, bone gloss) without being looked at.
7. Vertex counts pinned to whatever the code makes, so the check never measures the design's budget.
8. Glyph tokens decoded from colours that three.js converts; P-6 glyph fields clipped at their strip edges.
9. A content word or a reproductive image slipping into the library (sacs, pods, hatching, slings, cradles).
10. Files outside the list, unsigned commits, .pyc, a merge conflict with WP-08/09 already in `factory`.

## Mechanical checks (all pass)

| check | result |
|---|---|
| commits `factory..fp/wp10` | 7 (eaa501d 1149fd4 2af92ec d5c2c99 7641139 99cb142 eb1bcd3), each read in full |
| signatures | every commit carries a `gpgsig` header (1 each) |
| attribution | every message ends with the two lines, exactly |
| `owncheck.py --base 5444a31 --head fp/wp10 --allow runs/wp10/allow.txt` | CLEAN (5 files) - exactly the WP-10 file list |
| .pyc / untracked | none in the diff; builder's and verifier's worktrees clean |
| model names | none outside the attribution lines |
| merge into `factory` @ feec39f (WP-08, WP-09 in) | `git merge-tree --write-tree` clean (tree 64c82aa); the suites below green on that tree, exported to `out/wp10-v/merged` |

## Suites rerun (hrun, as wp10-v)

| suite | fp/wp10 | merged with factory feec39f |
|---|---|---|
| `tests/test_hollow_biomech.py` (light) | 24 ok, 0.7 s | 24 ok |
| `tests/test_hollow_shaders.py` (browser lock) | 11 ok, 4 s, 31 programs | 11 ok, 31 programs |
| `tests/test_hollow_devices.py` | 57 ok | 57 ok |
| `tests/test_hud.py --no-browser` | 29 ok | 29 ok |
| `tests/test_hollow_words.py` | 19 ok | 19 ok |
| `tests/test_hollow_people.py --no-browser` | 73 ok | 73 ok |
| `tests/test_hollow_ufo_client.py` | 46 ok | 46 ok |
| `tests/test_hollow_people.py` with its browser part | 75 ok, 0 FAIL | - |
| `tests/test_hud.py` with its browser part (textures.js reaches it) | 43 ok, 35 FAIL - **the same 43/35, line for line, on the base 5444a31** (the page times out waiting for `game.creative` after F4): pre-existing, not WP-10's; for the coordinator | - |

Mutations (scratch copies, `runs/wp10/verify/mutate.sh`, `mut_browser.sh`) - the suites have teeth where it matters:
lamp step 0.2 -> 0.5 FAILS; a `new THREE.Vector3()` inside `flexTubes.set` FAILS (26400 objects); Frenet-like frames
FAIL; no hatch FAILS; a `hammock` seat FAILS; `vIC` forced 0 (every plaque the same glyph) FAILS; metal FrontSide +
throat BackSide FAILS (45 programs); the fluid's level cut removed FAILS. One survives: the couch's height 0.55 -> 0.65
**passes** (finding 5).

The 14 v1 kinds before (WP-07's seeded gallery) and after (the same tool on fp/wp10): mean |diff| 0.2-2.3 per channel;
read side by side (`out/wp10-v/compare/cmp_*.png`): the same forms and palette, a little more grain and gloss, the
nexus's ring now in CONTROLS 2.13's script. No browser errors.

## Findings

### 1. MUST (bug; A4 / errata 5.3, 6.31) - the transit car cannot hold the upright seated woman it is built for

`web/js/hollow/biomech.js` `capsule()` (l. 744-784) and `SEAT_DEFS.capsule` (l. 812). The defaults (len 1.9, r 0.48,
the hull stretched 1.08 up) make a hull whose roof is at **y 1.017 m** (its floor at y -0.06;
`runs/wp10/verify/probe_capsule_fit.py`); its own seat puts her origin at **0.42 m** (a chair's height, not "knees up"). A woman
posed seated upright by poses.js (`'loom'`, whose origin is the seat) has her crown 1.089 / 1.160 / 1.206 / 1.263 /
1.331 m above the seat at 1.50 / 1.60 / 1.67 / 1.75 / 1.85 m tall, so her crown is **0.49-0.73 m through the roof**;
even on the car's floor a 1.67 m woman's crown (1.21 m) is above it. Picture: `out/wp10-v/sheets/car_t1_2.png` (the
seated envelope of a 1.67 m woman, grey, on the car's own seat: head and shoulders stand out of the hull from every
side). The side opening is 0.84 m long and **0.60 m tall** (y 0.18-0.78), too small to step out of. The suite's car check
proves the hatch and the window only; d5c2c99's "the capsule's seat low enough for its roof" checked the furniture
(pad top 0.767 m), not her. Errata row 147 / 43: "she sits upright on a padded seat, knees up, and steps out" - with
this part D1.6 can only clip her through the roof or curl her again (the A4 image).
*Fix:* size the default car to the seated envelope of the tallest adult captive (crown 1.33 m above the seat at 1.85 m)
inside the station's iris (R 0.75: a hull 2.16 r tall fits it at r <= 0.69), e.g. r ~0.69 with the seat lowered to
~0.10-0.12 m (knees up), or an upright oval section (taller than wide) so the tallest still clears the roof; a hatch
tall enough to step out (hatchA ~0.9 rad, or the opening up to the roof); `SEAT_DEFS.capsule` to match; a test that seats that envelope (and the 1.50 m one) on the car's
seat and checks the crown under the roof with clearance, the shoulders inside the hull and the opening's height.

### 2. SHOULD (bug; fail-soft, CLIENT 0.2 #5) - one junk lamp value blacks out every device for the rest of the session

`web/js/hollow/bmat.js` `stepLamp` (l. 781-791). `want` NaN gives `v.w = NaN`, and `toward(NaN, ...)` is NaN for ever:
the slot stays NaN after it is emptied (`id` null for 30 frames) and after another lamp is given to it
(`runs/wp10/verify/nan_lamp.mjs`, run from the staged copy `out/wp10-v/stage`: `afterJunk NaN, afterEmptied NaN, afterNewLamp NaN`); a NaN position is stored as
given. In the shaders `k = uLamps[i].w * 0.9 / (1.0 + dd * 0.35)` is then NaN in every lit, glass, membrane, fluid,
resin and crowd fragment: `out/wp10-v/sheets/nanlamp_t1_2.png` - left the lamps as given, right after one
`stepLamp(U, 5, 'junk', 0, 2, 0, NaN)`: the ribcage, the floor and the vessel go black. The hub will feed it a Vigil's
tile value (WP-18); tiles from old saves and junk are exactly what 0.2 #5 says must degrade, never break.
*Fix:* in `stepLamp`: `want = c01(want)` (or `num`), skip a non-finite x/y/z (fade the slot instead), and repair a
non-finite `v.w` to 0; a biomech test feeding NaN, Infinity, strings and undefined.

### 3. SHOULD (bug; API) - the couch's back cushion cannot be drawn as a cushion

`web/js/hollow/biomech.js` `seatGeo` (l. 866-886) and `seatRow` (l. 1088-1096). For a hinged seat (`couch`) the back's
bone ribs and its cushion are merged into one geometry (`back = mergeX([backGeo, backPad])`), so a kind can draw them
with one material only; `seatRow('couch', ...)` then folds the whole back, cushion included, into `frame`
(`probe_edges.mjs`: frame 6681 = 3 x 1472 frame + 3 x 755 back). The builder's own `seats_t0_6.png` and the verifier's
`sides_t1_2.png` show it: throne, deep and seatN have red back cushions, the couch's back is bone through and through.
The couch is the seat of five kinds (CLIENT 5.2: orrery hinged, orchard, thorn, palate, mindseye), and after WP-10 no
package owns biomech.js (Appendix A) to fix it.
*Fix:* return the back as `{frame, pad}` (or add `backPad`) with the hinge origin kept; in `seatRow` add the back's
cushion to `pad` and its bone to `frame`; a test that a couch's pad holds the back cushion (vertices above the hinge).

### 4. NIT (light rule / photosensitivity) - VEIN's travelling front is unbounded and unwatched

`web/js/hollow/bmat.js` `VEIN_FRAG` (l. 557-594): the comment says "The light rule is kept here whatever a caller
asks", but only the beads are clamped (width <= 0.4 m, <= 2 a second, contrast <= 0.45); the front's strength
`fi = uFrontI (x uTq.w)` and its width `uFrontW` (only `max(.., 0.05)`) are not, and `uFrontI` is not one of the
watched names (`uI uGlowI uInner`, CLIENT 0.2 #2), so WP-18's light-rule test will not see a front switched 0 -> 5 in one
frame or a 10 m wide front lighting a whole conduit at once.
*Fix:* clamp `fi` (e.g. <= 1) and `uFrontW` (<= 0.4 m, or a documented maximum) in the shader, and either rename the
strength into the watched family or hand WP-18 `uFrontI` for its watch list; make the comment true.

### 5. NIT (test) - the seat heights are tested against the generator's own table

`tests/test_hollow_biomech.py` "every seat's surface is where the pose puts her (CLIENT 5.2: ...)": it compares
`seatGeo` with `SEAT_DEFS` from the same file, so any height passes - the mutation couch 0.55 -> 0.65 stays green.
*Fix:* pin CLIENT 5.2's heights, back angles and arm rests as literals in the test (and, once WP-19 exports
`poses.SEATS`, compare with it - two tables now: `biomech.SEAT_DEFS` and the design's `SEATS`).

### 6. NIT (test; CLIENT 11.2) - the kinds are not checked for pixels

`tests/test_hollow_shaders.py` checks each of the 14 kinds by `d.vis.grp.children.length > 0`; CLIENT 11.2 asks that
"every kind covers > 0 pixels (group visible vs hidden)" and that the suite "prints per-kind draws and triangles". A
material that discards or blackens everything would pass for the kinds (the parts are pixel-checked; the kinds not).
*Fix:* render each kind near with its group shown and hidden and require a pixel difference; print draws/triangles per
kind from `renderer.info`.

### 7. NIT (budget; deviation 4) - vertex counts pinned to the implementation, several parts well over CLIENT 1.2

The counts check (+/-25 %) is against `COUNTS` taken from the code itself, so it can never flag drift from the design's
table: bellows 759 vs ~350, iris ring 637 vs ~300, lamp 726 vs ~380, vertebra 301 vs ~210, plates (36) 2016 vs ~1440,
capsule 1499 vs ~1100. The kinds budget against CLIENT 0.4's per-kind triangles with these parts.
*Fix:* lighten the heaviest to the table, or put the measured counts into the doc delta (CLIENT 1.2's table amended) so
the kind packages budget with the real numbers.

(Smaller robustness notes for the same closer, not separate findings: `sac({r: [0, 0, 0]})` gives NaN `aR`;
`vessel({neck})` deeper than the profile throws; `ribbonStrips.set` without a camera gives a vertical ribbon zero width;
VERT2's `SKIN` reads `uBones[int(aK + 0.5)]` unclamped while the library's own `aK` run past 23 on ribcages and arches.)

## What was checked and is right

* The part library: every CLIENT 1.2 generator, the helpers, 1.4's flex tubes and ribbons (owned buffers, set / hide /
  commit, no allocation: 600 frames, 0 THREE objects, 0 typed arrays; zero-length and up-parallel sets finite), 1.5's
  assemblies, `mergeX` (attributes kept, 0 where missing, 16/32-bit indices), parallel-transport frames (no flip; a
  closed ring meets itself), degenerate paths (same points, tiny, r 0, q 0) finite; deterministic.
* Materials v2: one `DataArrayTexture` sampled by every lit material (disposed with `S.tex` by `DeviceVisuals.dispose`),
  derivative bump, wrap and rim, chitin sheen, the cartilage material, six lamps (`stepLamp`: <= 0.2 a frame, a slot fades
  out before it moves), VERT2's defines (BREATHE PERI SWAY SKIN BATCH GROW USE_T USE_R), `mv` variants from the recipe
  (shared uniforms kept, memoised, order-independent, unknown define gives the base), FLUID / VEIN / GLYPH / CROWD, glow's
  corona, filaments (+/-21 % at 0.32 Hz) and haze, the glyph twinkle (<= 20 % at 0.41 Hz), the bead clamps.
* The budget: 31 programs measured by the real renderer over the 14 kinds, the warm-up scene and 47 parts; the reason
  for two-sided lit materials holds (one-sided metal and throat make 45).
* P-6: the 18 zone glyphs as distance fields from WP-04's `GLYPHS`, 0 at every strip edge; numerals, minus and the gap
  token as `panel_math` defines them; no `lockGlyphs`; `textures.js` imports nothing of the Hollow; the dais's strip in
  the script.
* v1: VERT2 without defines is VERT plus `vIC`; the 14 kinds draw as before (gallery diff above); the throat material
  (now two-sided) is only the gullet's floor disc.
* The doc delta's anchors exist in `docs/client.md` and `docs/testing.md`.

## Content boundaries (4.4)

* Every added string, layer name, palette key, generator name, GLSL text and comment read: nothing sexual or
  reproductive, no `caul` / `womb` / `strip` in strings, no hammock or sling seat (A3: asked for one, a couch), the car
  opaque with a side hatch and no seam (A4 - but see finding 1), no gore (blood only in vessels, rings and tubes), the
  crowd shader takes no glint (gloss 0: no sheen on garments), faces are dark marks only.
* Pictures read: the builder's 17 sheets, the verifier's `car_t1_2.png`, `sides_t1_2.png`, `nanlamp_t1_2.png` and the
  14-kind compare sheets. The verifier's car sheet uses a grey block for the seated figure (no person drawn).
* Outside this package (the builder flagged it; confirmed): the v1 **Hush Cradle** (devices.js) draws a curled woman inside
  a translucent veined membrane pod hung by red cords - the picture gate's "no person enclosed in a fleshy sac or pod"
  (A3, WP-27) applies; v2's membrane capillaries make its veins finer but the image is v1's. For the coordinator (WP-18 /
  the closer / WP-27), not a WP-10 finding.

## Notes for the coordinator

* Two tables will exist twice unless someone joins them: `biomech.SEAT_DEFS` vs WP-19's `poses.SEATS` (CLIENT 5.2 wants
  one table read by both), and `panel_math.GLYPHS` (what bmat/textures read) vs WP-12's `anchors.GLYPHS` (integration
  N-14).
* A glyph plaque's token is its instance colour's red x 255 in linear values: `Color.setHex`/`setStyle` (sRGB input)
  would corrupt it - a `setPlaque(inst, i, token, strength)` helper in bmat.js would make the kinds safe.
* Generators cost real build time in Node (ribCage ~10 ms, cable ~10 ms, coral ~10 ms, seatGeo('throne') ~13 ms, bio
  layers ~9 ms warm): fine at build with per-kind caching, worth WP-18's build-budget eye.
* The budget is 31 of 32: WP-18 and the waves must reuse `PROGRAM_FORMS`.
