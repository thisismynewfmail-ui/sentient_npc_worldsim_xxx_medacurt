
---------------------------------------------------------------------------------------------------------------------

## 2. Materials, textures and shaders (`bmat.js`, `textures.js`)

### 2.1 The bio texture array (from `web/js/textures.js`)

The hive's walls are painted by `textures.js`'s Hollow painters (`P.hollow_carapace`, `hollow_bone`, `hollow_flesh`,
`hollow_resin`, `hollow_vein`, `hollow_conduit`, palettes `CHITIN`, `HBONE`, `FLESH`, `AMBER`, `HGREEN`, `LAVENDER`,
`textures.js:3847-3852`). The devices use the same painters, so a machine and the wall it grows from share one surface.

New export in `textures.js`: `bioLayers() -> {names, index: Map, data: Uint8Array, count, size: 32}` painting, with the
existing `Tex` class and palettes (no document needed: Node runs it), these 32x32 RGBA layers in this order:

| i | name | painter | used as |
|---|---|---|---|
| 0 | `bio_chitin` | `P.hollow_carapace` | chitin detail (plates, seams) |
| 1 | `bio_bone` | `P.hollow_bone` | bone detail (ridges, pores) |
| 2 | `bio_flesh` | `P.hollow_flesh` | flesh detail (veins) |
| 3 | `bio_resin` | `P.hollow_resin` | amber with inclusions |
| 4 | `bio_memb` | new: `branches()` veins (FLESH ramp) on a pale translucent ground, alpha = vein mask | membrane veins |
| 5 | `bio_sinew` | new: diagonal twisted strands (CHITIN 3-6 + a wet highlight row) | sinew, tendons |
| 6 | `bio_cart` | new: pale cartilage rings (HBONE 5-7, bluish shade) every 8 px | cartilage bands, tracheae |
| 7 | `bio_scale` | new: overlapping rounded scales (CHITIN) in a brick offset | the Lavage floor, iris blades |
| 8 | `bio_coral` | new: white coral branches on transparent | bloom flasks, thorn fronds |
| 9-12 | `bio_glyph0..3` | new: the 12 glyphs of `anchors.GLYPHS` stroked 2 px wide, 3 per layer (cells 10x32... see 2.6) | glyph rings, lintels, slabs |
| 13-16 | `bio_face0..3` | new: a stand-in face at 4x scale (8x8 face cells -> 32x32): neutral, uneasy, eyes closed, afraid; dark marks only (eyes, brows, mouth) on transparent, multiplied over the skin colour in the crowd shader | stand-in heads |
| 17 | `bio_vein` | `P.hollow_vein` | conduit sheaths |
| 18 | `bio_conduit` | `P.hollow_conduit` | metal-chitin conduits, line shafts |
| 19 | `bio_noise` | new: smooth value noise (deterministic) | general modulation |

`devices.js` makes `S.tex.bio = new THREE.DataArrayTexture(data, 32, 32, count)` once (`RGBAFormat`, `UnsignedByteType`,
`LinearMipmapLinearFilter` / `LinearFilter`, `RepeatWrapping`, anisotropy 4, `colorSpace` none - the shaders treat the
values as the terrain does). 20 layers x 4 KB = 80 KB, painted in ~4 ms at hub start. Every lit device material samples
this one texture: no texture switch between device draws.

### 2.2 Lit materials v2 (`LIT_FRAG` upgraded in place; per-device keys unchanged: `uLL`, `uGlowC`, `uGlowI`)

Fixed per material (new fixed uniforms in parentheses): `uBase, uPat, uRib, uGloss` + `(uLayer, uTexS, uTexK, uBump,
uWrap, uIri)`. The fragment adds, before the existing pattern branch:

```glsl
vec4 tx = texture(uBio, vec3(vUv * uTexS, uLayer));            // the wall's own painter, tiled uTexS per metre
float lum = dot(tx.rgb, vec3(0.299, 0.587, 0.114));
base = mix(base, base * tx.rgb * 2.2, uTexK);                   // the painted detail over the procedural base
// a bump from the painting's brightness (derivative bump mapping on an unparametrised surface: no tangents needed)
vec3 dpx = dFdx(vWorld), dpy = dFdy(vWorld);
vec3 r1 = cross(dpy, N), r2 = cross(N, dpx);
float det = dot(dpx, r1);
vec3 grad = sign(det) * (dFdx(lum) * r1 + dFdy(lum) * r2);
N = normalize(abs(det) * N - uBump * 0.012 * grad);            // uBump 0..1: up to ~1 cm of relief
```

then the existing pattern code; lighting gains a wrap term for flesh and cartilage (`ndl = max(0, (dot(N, L) + uWrap) /
(1 + uWrap))`, a reddish transmission rim `uWrap * 0.35 * pow(1 - dot(N,V), 2) * vec3(0.9, 0.25, 0.2)` for flesh) and a
thin-film iridescence on chitin (`col += uIri * fres * mix(vec3(0.1,0.5,0.35), vec3(0.45,0.25,0.6), 0.5+0.5*sin(fres*9.0))`).

| material | uPat | base | uRib | uGloss | uLayer | uTexS | uTexK | uBump | uWrap | uIri | side |
|---|---|---|---|---|---|---|---|---|---|---|---|
| chitin | 0 | .06 .07 .065 | 9 | 1.0 | 0 | 2.0 | 0.35 | 0.6 | 0 | 0.12 | Double |
| bone | 1 | .80 .76 .66 | 20 | 0.15 | 1 | 3.0 | 0.45 | 0.5 | 0.15 | 0 | Double |
| flesh | 2 | .38 .12 .17 | 6 | 0.55 | 2 | 1.5 | 0.4 | 0.35 | 0.5 | 0 | Double |
| metal | 3 | .085 .095 .10 | 4 | 0.6 | 18 | 2.0 | 0.3 | 0.4 | 0 | 0.04 | Front |
| sinew | 4 | .27 .29 .25 | 7 | 1.2 | 5 | 4.0 | 0.4 | 0.5 | 0.2 | 0.05 | Double |
| throat | 5 | .32 .10 .13 | 1 | 0.6 | 2 | 1.5 | 0.25 | 0.2 | 0.4 | 0 | Front |
| resin | 6 | .50 .30 .09 | 9 | 0.7 | 3 | 2.0 | 0.4 | 0.3 | 0.3 | 0 | Front |
| cart (new) | 7 | .62 .66 .68 | 6 | 0.45 | 6 | 2.5 | 0.5 | 0.3 | 0.4 | 0 | Double |

(`uPat 7` cartilage: `sh = 0.8 + 0.2 * plate`, `base *= 0.92 + 0.16 * n`, a cool rim `vec3(0.55,0.65,0.7) * fres * 0.18`.)
The existing 14 kinds render through the same materials and gain the detail automatically; their looks stay recognisable
(uTexK <= 0.45 keeps the procedural pattern dominant). The base colours are unchanged; each now names its palette ramp
in a comment (`CHITIN[2]`, `HBONE[3]`...) so palettes and walls stay one family.

### 2.3 The vertex programs (`VERT2` with defines)

```glsl
// VERT2: VERT plus optional attributes and deformations
#if defined(BREATHE) || defined(PERI) || defined(SWAY) || defined(USE_T)
in float aT; in float aW; in float aK;
uniform float uPh, uAmp, uK, uBT, uBT2, uBA, uBW, uSw;
out float vT;
#endif
#ifdef USE_R
in float aR; out float vR;
#endif
#ifdef BATCH
in vec4 iA;            // per instance: sky, block, power, glow strength
in vec3 iC;            // per instance: glow colour
out vec4 vA; out vec3 vGC;
#endif
#ifdef SKIN
in float aK;           // the rigid piece this vertex belongs to
uniform mat4 uBones[24];
#endif
...
#ifdef SKIN
  mat4 bm = uBones[int(aK + 0.5)];
  p = bm * p; n = mat3(bm) * n;        // rigid skinning: arms, oars, fingers, blades, a beam - many pieces, one draw
#endif
#ifdef BREATHE
  p.xyz += normal * aW * uAmp * (uK > 0.0 ? sin(uPh - aT * uK) : sin(uPh));
#endif
#ifdef PERI
  float b1 = exp(-pow((aT - uBT) / uBW, 2.0)), b2 = exp(-pow((aT - uBT2) / uBW, 2.0));
  p.xyz += normal * aW * uBA * max(b1, b2);
#endif
#ifdef SWAY
  p.x += aW * uSw * sin(uPh + aT * 3.0 + aK);
#endif
```

`BATCH` replaces the uniforms `uLL`, `uGlowC`, `uGlowI` in the lit and glow fragments by `vA.xyz`, `vGC`, `vA.w`
(`#ifdef BATCH` in the fragment). A material variant is `S.mv(base, defines)`: a memoised clone of the base material with
`defines` set (same uniforms object references for the shared `U` keys, its own `per` defaults), so a variant is a
separate program but never a separate material per device.

### 2.4 The special shaders (new; each `mk(FRAG, per, opts)` as today)

| key | program | blending | per-device keys (dv) | look |
|---|---|---|---|---|
| `fluid` | `FLUID_FRAG` (+`USE_T USE_R`) | transparent, no depth write, renderOrder 7 | `uLL, uC0, uC1, uC2, uLevel, uSep, uFlow, uBub, uI, uMode, uSeed, uAlpha` | fluid in glass: level with a meniscus (vessels, `uMode 0`), two bands across a tube (`uMode 1`: red outer, gold inner as `uSep` rises), a cloudy swirl (`uMode 2`: sacs, fruits, the gut); flow noise and bubbles travelling with `uFlow`; a thin glass rim of its own (fresnel) so a vessel or ring is ONE draw |
| `vein` | `VEIN_FRAG` (+`USE_T`) | additive, no depth write, renderOrder 10 | `uColor, uI, uSpeed, uSpacing, uWidth, uAmp, uFront, uFrontW, uFrontI` | the glowing core of a cable or conduit: a base glow `uI * 0.55`, soft beads every `uSpacing` m moving at `uSpeed` m/s (width `uWidth`, contrast `uAmp` <= 0.45), and a single travelling front (`uFront` metres along, width `uFrontW`, strength `uFrontI`: the Heart's beat, a Murmur phrase, a relay scream, a bridged cell's surge) |
| `glyph` | `GLYPH_FRAG` | additive, Double | `uColor, uI, uScroll, uCells, uLayer0, uTw` | glyph cells from `bio_glyph*` scrolling round a band; each cell twinkles at its own phase, <= 0.5 Hz, +/-20 % (`uTw`); on an InstancedMesh of single-glyph quads (lintels, plaques) the glyph index comes from the instance colour's red channel (`round(vCol.r * 11.0)`) |
| `haze` | `HAZE_FRAG` | additive, no depth write, renderOrder 16 | `uColor, uI, uSeed` | a soft noisy puff on a camera-facing quad (instanced); the censer's haze, the Lavage's dry vapour, the shaft's motes' glow, the vent puffs |
| `glow` / `glowSoft` | `GLOW_FRAG` (+`BATCH`, +`USE_T`) | additive | `uColor, uI` (+ `uSoft` 2: noisy filament streaks for corona; 3: a pulse along `aT` for filaments) | as today, plus corona and filaments in the same program family |
| `crowd` | `CROWD_VERT/FRAG` | opaque | none (instance attributes) | the stand-in boxes (4.3) |
| `imp` | `PTS_VERT/IMP_FRAG` | additive | none (point attributes) | the impostor beacons (3.6) |
| `glassB/F`, `membB/F` (+`BREATHE`), `gland`, `resinB/F`, `cryst`, `tread`, `tex`, `pts` | as today | | | unchanged; `memb` gains the `BREATHE` variant and samples `bio_memb` for its veins in place of the noise veins when `uVein > 0` |

`FLUID_FRAG` (the core of the "glass vessels and rings with fluid shaders"):

```glsl
uniform vec3 uLL, uC0, uC1, uC2;
uniform float uLevel, uSep, uFlow, uBub, uI, uMode, uSeed, uAlpha;
in float vT; in float vR;
void main() {
  if (vWorld.y > uCut) discard;
  if (uMode < 0.5 && vT > uLevel + 0.012) discard;                        // a vessel: nothing above its level
  vec3 N = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0), V = normalize(cameraPosition - vWorld);
  float fres = pow(1.0 - abs(dot(N, V)), 2.4);
  float a = atan(vObj.z, vObj.x);
  float s;                                                                // 0 -> c0, 1 -> c1
  if (uMode < 0.5) s = smoothstep(uLevel - 0.3 * uSep - 0.06, uLevel - 0.3 * uSep + 0.06, vT);  // the lighter band on top
  else if (uMode < 1.5) s = 1.0 - smoothstep(-0.2, 0.2, vR * (0.15 + 1.6 * uSep));               // inner gold, outer red
  else s = cNoise(vec2(a * 2.0 + uSeed, vT * 5.0 - uTime * uFlow)) * uSep;                       // a cloudy swirl
  vec3 c = mix(uC0, uC1, s);
  float sw = cNoise(vec2(vT * 22.0 - uTime * uFlow * 22.0, a * 3.0 + uSeed));
  c *= 0.72 + 0.56 * sw;
  vec2 q = vec2(vT * 64.0 - uTime * (uMode < 0.5 ? 0.9 : uFlow * 64.0), a * 4.0 + uSeed);   // bubbles ride the flow
  float bub = step(1.0 - 0.07 * uBub, cHash(floor(q))) * smoothstep(0.45, 0.1, length(fract(q) - 0.5));
  c = mix(c, uC2, bub * 0.75);
  float men = uMode < 0.5 ? smoothstep(uLevel - 0.012, uLevel, vT) : 0.0;  // the meniscus catches the light
  vec3 light = worldLight(N, uLL);
  vec3 col = c * (0.22 + 0.78 * light) + c * uI * 0.55 + vec3(0.55, 0.7, 0.62) * fres * (0.12 + light * 0.5) + men * 0.2;
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, clamp(uAlpha + fres * 0.3 + bub * 0.2, 0.0, 0.97));
}
```

`FLUIDS` (palette, `bmat.js`; c0 / c1 / c2 linear-ish values as the other shaders write them; `I` the self-glow):

| key | c0 | c1 | c2 | I | used by |
|---|---|---|---|---|---|
| `blood` | .42 .02 .05 | 1.0 .80 .32 | 1 .6 .55 | .15 | orrery rings (separating), lines in |
| `haem` | .30 .01 .03 | .45 .03 .05 | .9 .4 .4 | .1 | orrery bowl, haem flasks, red veins |
| `plasma` | .95 .72 .28 | 1.0 .9 .55 | 1 1 .8 | .3 | thorn press, frame-adjacent pipes |
| `ichor` | .45 .95 .70 | .75 1.0 .85 | 1 1 1 | .35 | bellows flasks and capillaries, galvanic gel |
| `serum` | .06 .05 .04 | .90 .55 .18 | 1 .8 .4 | .2 | serum vials (black with amber) |
| `sap` | 1.0 .52 .10 | 1.0 .74 .32 | 1 .9 .6 | .3 | galley pipes, sap main |
| `gel` | .30 .38 .28 | .46 .52 .34 | .7 .8 .6 | .12 | vine pods, orchard broth (bands reversed: amber sediment low) |
| `broth` | .55 .54 .50 | .82 .58 .24 | .9 .9 .8 | .1 | orchard fruits |
| `water` | .20 .42 .55 | .45 .72 .85 | .9 1 1 | .08 | yoke well, cisterns |
| `slurry` | .30 .21 .11 | .33 .58 .24 | .8 .9 .5 | .25 | palate gut (home batch: c1 = 1.0 .78 .3) |
| `bloom` | .45 .05 .08 | .20 .60 .30 | 1 1 .9 | .25 | bloom flasks (with coral) |
| `silk` | 1.0 .58 .58 | 1.0 .84 .48 | 1 1 .9 | .35 | spinneret trough and thread |
| `lumen` | .36 1.0 .54 | .7 1.0 .8 | 1 1 1 | .6 | galvanic pile, lamps, vigil net |

### 2.5 Uniforms the hub writes once a frame (into the shared `U`)

`uTime, uDaylight, uMinLight, uFogNear, uFogFar, uHaze, uCut, uAmbColor, uSunColor, uSunDir, uFogColor, uPx` (as today)
plus `uBio` (the bio array), `uLamps` (`vec4[6]`: xyz + intensity of the six vigils nearest the camera, 3.9) and
`uLampC` (`vec3[6]`). The lit, glass, memb, fluid and crowd shaders add the lamps:
`light += uLampC[i] * uLamps[i].w * 0.9 / (1.0 + dot(d, d) * 0.35)` for `d = vWorld - uLamps[i].xyz`, `i < 6` (a
constant loop; intensity 0 for empty entries). The lamps are written with `toward(..., 0.2)` per frame (a lamp's
intensity is a watched glow: the test adds `U.uLamps` to its watch list).

### 2.6 Glyphs (`anchors.js`)

`GLYPHS`: 12 alien glyphs, each a list of strokes, each stroke a list of points in a 0..1 box (angular, no letters, no
human script, none resembling a body part or a symbol of anything): the same data stroked by `textures.js` into the
`bio_glyph*` layers (3 glyphs a layer in 10-px columns, so glyph g is layer `9 + floor(g/3)`, column `g % 3`) and drawn as
SVG polylines by the panel (widgets 9.4). `lockGlyphs(key, n)`: FNV-1a of the string `key` (e.g. `"h1:shelfward:3:7"`
= device id + ':' + slot) seeds an xorshift32; returns `n` glyph indices 0..11 (no two neighbours equal). The Python twin
(for the server's check, if CONTROLS adopts glyph locks keyed this way) is 12 lines; the test compares both on 1000 keys.

### 2.7 Program budget

LIT, LIT+BATCH, LIT+BREATHE, LIT+PERI, LIT+SKIN, GLOW, GLOW+BATCH, GLOW+USE_T, GLASS B/F, MEMB B/F, MEMB+BREATHE B/F,
FLUID, FLUID+PERI (the Palate's gut), VEIN, GLYPH, HAZE, CRYST, TREAD, TEX, PTS, IMP, CROWD, RESIN B/F, GLAND = 29
programs (<= 32). At hub start
`renderer.compileAsync(warmScene, camera)` compiles all of them in the background (a hidden scene with one 3-vertex mesh
per variant carrying every attribute its program declares); in Node `compileAsync` is absent and skipped.
