# WP-10b art pass, explorer A (surface and light): what changed, why, what it costs, my verdict

Worktree `.claude/worktrees/art-a` (detached at factory `8214747`), three files changed: `web/js/hollow/bmat.js`,
`web/js/textures.js`, `tests/test_hollow_biomech.py`. The patch is `patch.diff` (it applies cleanly to `8214747`).
Nothing is committed. `biomech.js` (geometry) is untouched: everything here is in the materials, the shaders and the
bio texture layers.

## Pictures to compare (all rendered with the same tool, same sheets, same times)

* `before/` and `after/`: bones, soft, glass, light, seats, hall at t 0.6 and 3.1, and hall2 (the hall from the side and
  close up) and mats (each lit material on a sac, a ribbed tube and vertebrae).
* `after/*@mono_*`: the same with the Giger grade on (`uTone` 1); `after/hall@half_t3_1.png` at `uTone` 0.5 (my pick for
  the factory's default: cold silvered bone, muted flesh, every status colour intact). `after/hall@cheap_*`: the cheap
  level (`uSheen` 0).
* Montages: `montage_hall.png` (hall front, side and close, before | after), `montage_hall_mono.png` (before | after
  with uTone 1), `montage_bone_seats.png`, `montage_mats_soft.png`.
* The 14 v1 kinds on the new materials (repo tool `tools/hollow_devices_gallery.mjs`): `v1_before/` (from an export of
  `8214747`) and `v1_after/` for maw, organ, frame, dynamo, cradle, cocoon. All recognisable; bone is no longer striped.
* Iterations kept for the record: `iter1/` .. `iter16/` (each a round of change, render, read).

Note on the after sheets: the gallery page passes `uFloorY: 0` (its floor) so the contact darkness shows; in the game
it is off until WP-18 sets it (below). The before pages ignore it (old shaders have no such uniform).

## The changes

| # | what | why (from the pictures) | cost | verdict |
|---|---|---|---|---|
| 1 | **Bone layer repainted** (`bioBone`, textures.js): ivory lamellae running along the part (v), a little wavy, shallow flutes, fine pores in loose clusters, hairline cracks running with the grain, tobacco staining in the pits, cracks and in soft clouds; its height in alpha. The wall painter `P.hollow_bone` (terrain) is untouched. | Bone read as striped bamboo / camouflage: the old layer painted ribs in rows every 8 px, tiled 12 times a metre along every part. | Painted once at start (~1 ms); 0 at run time. | **keep** |
| 2 | **Bone in the lit shader** (`uPat` 1): no rib stripes; ivory to tobacco by the layer's cavities, the form's creases, broad age blotches and grime runs down it (world space); polish on ridges and raised fibres (curvature); 42 % of the light's colour taken out of the lit bone so it stays ivory under the hive's green (it read olive); `LIT.bone` `uTexK` 0.4 -> 0.5. | Same. "Bone that reads as bone: ivory to tobacco, pores, hairline cracks, polish and wear on ridges, darker in recesses." | 3 `cNoise` (skipped at the cheap level). | **keep** |
| 3 | **Height in alpha for every lit detail layer** (`bioDetail`), and the derivative bump reads it (was the painting's brightness). | A relief and crevices from a height, not from painted light; the alpha was unused (255). | 0 (same fetch). | **keep** |
| 4 | **Chitin layer repainted** (`bioChitin`): fine soft ribs round the part every 4 px, wandering a little, every fourth a deep segment seam; the shader drops chitin's `uRib` plate stripes. | First tries (iter1-6: Voronoi plates) read as cobblestones / a turtle shell. Ribbed lacquer plus the mirrored hall is the win of the pass (iter7): the floor reads as wet black ribbed obsidian with long streaked reflections of the lamps and the glyph ring; the car's shell as oily black chitin. | 0. | **keep** |
| 5 | **Flesh layer** (`bioFlesh`): the wall's own flesh (same lobes, veins, palette) without the glints the wall paints in, lobes of two sizes, its own relief as height. | The painted glints plus a real specular read as caviar / bubble wrap; a first new flesh painter (iter1, `bioFleshD`, Voronoi lobes) read as honeycomb and was dropped. The lobes now take the lamps' light for real. | 0. | **keep** (the brief liked the red flesh wall: palette and structure kept) |
| 6 | **The hall mirrored** (`bio_env`, layer 20 of the existing bio array; `GL_ENV` `envAt` / `envSky`): a 32 x 32 latitude-longitude picture of the hall painted at start from the hive's palette (black floor with the glyph ring's green, red flesh walls glowing low, bone ribs arching, lumen lamps), at half strength so a lamp may exceed white. LIT, glass, membrane, fluid and resin read it with Schlick fresnel; per material F0 and roughness (`SURF` -> fixed `uSurf`); whole mip levels (one level read); outdoors (`LL.x` x `uDaylight`) it fades to the sky's gradient. | "Wet, glossy speculars and a cheap environment reflection ... generated once at start from the hall's own palette ... in the existing lit program." | +1 layer: 4 KB (+1.3 KB mips); +1 `textureLod` and an `atan` per fragment of those 5 programs; **0 programs**. The largest single cost (measured ~15-25 ms of the hall's 236 ms on SwiftShader; the first version blended two mip levels and cost ~25 ms more - fixed). | **keep** |
| 7 | **Oily thin film on chitin**: `uIri` now tints chitin's reflections and highlights by the view angle (oil-slick hue) instead of adding a flat sheen. | "Obsidian / gunmetal chitin with an oily thin-film sheen." | ~6 ALU, chitin only. | **keep** |
| 8 | **Crisp wet highlights**: a glassy core (smoothstep) inside the broad sheen of the fixed light and of each lamp's glint, antialiased by one `fwidth` for all six lamps. | Surfaces read matte; the Giger "airbrushed wet" highlight. | ~5 % (measured on seats). | **keep** |
| 9 | **Crevice darkness**: the layer's cavities and the form's creases (screen-space curvature from how the normal turns across the pixel, fading out 10-28 m away so far thin parts do not speckle); undersides take less of the hall's light (hemispheric); **contact darkness** within 0.5 m of the device's floor on faces not facing up, from a new per-device `uFloorY` (default -1e4: off). | "Little crevice darkness, no sense of grown and heavy." | A few ALU, 4 derivatives; +1 per-device float. | **keep**; WP-18 should set `dv.uFloorY` to the device's floor (world y) to get the grounding seen in the after sheets |
| 10 | **Flesh**: glistening (`LIT.flesh` `uGloss` 0.55 -> 0.8, gloss on the lobes, rough in the creases), a cold hive-green rim on it. | "Glistening dark flesh with wrap lighting ... cold light against warm flesh." | ~3 ALU. | **keep** |
| 11 | **Cartilage**: pearly bluish rings, pink in the grooves, glossier; light from lamps behind passes through (`uSurf.w`). | "Cartilage with translucency." The trachea now reads as cartilage, not a grey hose. | In the shared lamp loop (below). | **keep** |
| 12 | **Lamp loop** `lampLightT` (`GL_LAMPS`): the lamps' light and their light from behind in one loop (`thru`), used by lit surfaces and membranes. | Translucency without a second loop. | ~1 ALU a lamp. | **keep** |
| 13 | **Membranes**: stronger light through from behind, veins dark against it, the hall mirrored on the skin; its own inner light kept out of the grade. | "Membranes back-lit, veins showing." | 1 env read. | **keep** |
| 14 | **Glass**: the hall mirrored, the glass's thickness catching light along its silhouette; opt-in etched graduations up one side (`uEtch`, per device, default 0). | Flasks read as soda bottles. The etching makes them read as measuring vessels; the bottle shape itself is geometry's. | 1 env read; etching a uniform branch. | env and edge **keep**; `uEtch` **optional** (modest) |
| 15 | **Fluid, resin**: the hall on their glass rim; a fluid's own glow kept out of the grade. | Same family of glass. | 1 env read each. | **keep** |
| 16 | **The hive's veins in world space**: a thin vein network continuing from part to part - dark red-brown on bone, the device's own glow colour running in chitin's grooves (`GC` x `GI`: it follows the watched glow), pink capillaries on cartilage; fades with distance. | "No sense of everything grown into everything": what touches now shares one network; the floor shows lumen veins. | 2 `cNoise` (skipped at the cheap level). | **keep, optional**: the art director may want it subtler (strength 0.45 on chitin) |
| 17 | **Glow**: the soft disc a hot core in a wide skirt; the corona a hot heart in a softer, faintly streaked halo (animation speeds unchanged). | "The lumen glow's corona and haze." | 0. | **keep** (small) |
| 18 | **Giger grade** `uTone` (shared, default 0): toward a cold, dark, nearly monochrome steel; strong colours and warm reds keep some of themselves; applied to surfaces only - glows, veins, glyphs, a device's glow colour on its seams and rims, a membrane's inner light and a fluid's own glow are never graded. | "A darker, colder, more monochrome palette option ... status colours and glyphs legible." Read in `after/*@mono*`: orrery red/gold, glyph green, flasks, the gland's light all legible. | Early-out at 0; ~10 ALU at 1. | **keep as an option**; I would try uTone 0.5-1 for the factory's halls |
| 19 | **Cheap level** `uSheen` (shared, default 1): at 0 no reflection is read, and lit surfaces skip curvature, veins and the bone's age noise. | "The cheap level stays cheap." | - | **keep** |
| 20 | **Tests** (`test_hollow_biomech.py`): the pinned layer count 20 -> **21** (measured; reason: `bio_env`), the texture depth 21, and two new checks: every lit detail layer carries its height in alpha (relief >= 120 of 255; measured 190-255), the hall picture is dark but for its lamps (mean 0.095, brightest 0.629). | Guard what was added. | - | - |

Rejected along the way (pictures in `iter1`-`iter6`): Voronoi chitin plates (cobblestones), Voronoi flesh lobes
(honeycomb), heavy bone pores (leopard spots), a strong rainbow film (cheap oil slick), the green seam glow in wide
plate seams (cracked egg).

## Cost (measured)

* **Programs: 31 of 32**, unchanged - `tests/test_hollow_shaders.py` with the real renderer (no new define, no new
  program form; the new uniforms are fixed or shared).
* **Texture memory**: +1 bio layer, 5.3 KB with mips (the array 109 -> 115 KB). No new texture: glass, fluid and resin
  now also sample the one bio array every lit material already binds.
* **Uniforms**: shared `uTone`, `uSheen`; lit fixed `uSurf` (vec4); lit per-device `uFloorY`; glass per-device `uEtch`.
* **Per frame (JS)**: 0 THREE objects, 0 typed arrays (the suite's 600-frame counter passes); APPLY writes one more
  per-device uniform on lit and glass draws.
* **GPU (SwiftShader 1200 x 600, the fastest of 12 frames, the better of two runs; `perf_final3.txt` before,
  `perf_final_after.txt` after)**: hall 187 -> 236 ms (+26 %), bones 94 -> 121 (+29 %), seats 121 -> 162 (+34 %), mats
  111 -> 145 (+31 %), soft 136 -> 167 (+23 %), glass 131 -> 167 (+27 %). At the cheap level (`uSheen` 0): hall 202
  (+8 %), bones 102 (+9 %), seats 137 (+13 %), mats 127 (+14 %). SwiftShader rasterises on the CPU, so every ALU and
  fetch counts; it is the design's upper bound. Breakdown (`perf_breakdown.txt`, noisy): the env read is the one
  large item; curvature, veins, bone noise, the crisp glints and the grade a few ms each.

## API (WP-18 builds against these files)

Additive only - checked by listing every `export` before and after: added `ENV_LAYER`, `GL_ENV`, `SURF`; nothing
removed or renamed; no signature changed. `GL_BIO` is byte-identical (the env functions are in the new `GL_ENV`, which
needs `GL_COMMON` and `GL_BIO` before it). `GL_COMMON` gains `uniform float uTone; vec3 tone(vec3)`; `GL_LAMPS` gains
`lampLightT`; `makeUniforms()` returns two more keys; `BIO_LAYERS` gains `'bio_env'` at index 20, so `bioLayers()`
returns 21 layers and `bioTexture().image.depth` is 21 (every older index is unchanged). Look data changed (not API):
`LIT.bone` `uTexK` 0.5, `LIT.flesh` `uGloss` 0.8, the repainted bio_chitin / bio_bone / bio_flesh layers (the old
layers are not kept behind an option: no one would want the stripes back; the terrain's wall painters are untouched).

## Rules kept

* Light rule: nothing new varies in time; glow animation speeds unchanged; the vein glow scales with the device's
  watched glow; crisp highlights are antialiased so small parts do not sparkle; the VEIN and GLYPH programs are
  untouched.
* WebGL2 / SwiftShader: no extension; `textureLod`, `fwidth`, `atan` are core GLSL ES 3.00; every sheet and suite
  compiled with no shader error and `gl.getError()` 0.
* Words: `test_hollow_words.py` green (no backticks or banned words in the shader text).
* Content gate, read on every after sheet: nothing sexual or reproductive in form, texture or name; no gore (red only
  in glass, tubes and the flesh wall's tissue; nothing open, spilling or hanging); no person but the clothed crowd boxes
  and the clothed v1 occupants; the bone is the aliens' own (vertebrae, ribs, spars), no human skull or face. The v1
  Hush Cradle's membrane chrysalis (pre-existing, flagged by WP-10, WP-18's residue) is unchanged in form.

## Suites (in the worktree, through hrun as wp10b-a)

`test_hollow_biomech.py` (light) ALL OK; `test_hollow_devices.py` (light) ALL OK; `test_hollow_shaders.py` (browser)
ALL OK, 31 programs; also `test_hollow_words.py` and `test_hud.py --no-browser` green.

## Tools (scratch, never in the repository)

`tools/parts_gallery.mjs` + `tools/parts_page.mjs` (copies of WP-10's): the seats sheet's car updated to the repaired
`capsule()` API (`shell`, `frame`, `pad`, the hatch turning about `dims.axis`), new sheets `hall2` and `mats`, sheet
options `@mono` (uTone 1), `@half` (0.5), `@cheap` (uSheen 0), and `--perf N` (frame times with a pixel read after
each frame). `tools/bio_check.mjs` prints every bio layer's means and writes `bio_after.png` (each layer and its alpha).
