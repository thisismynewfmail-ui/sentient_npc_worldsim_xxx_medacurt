# WP-10b - the Hollow factory's art pass (art director and builder's report)

Branch `fp/wp10b` (worktree `.claude/worktrees/fp-wp10b`), base `factory` @ `8214747`. Six signed commits, each ending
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
vertebra and band ribs as defaults (WP-10's shapes reachable by `style`). B's hall composition (the band arches with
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
  near, the throne frame 9140 -> 11690 and the trough frame 7187 -> 9000 (the new vertebrae and band ribs), the
  reworked piston 5.9k and bellows 8.4k near (2.5k / 3.4k far).
* **Light rule:** nothing new varies in time; the crisp highlights are antialiased (one `fwidth`); the veins' glow
  follows the device's watched `uGlowI`; VEIN and GLYPH untouched.

## API (WP-18 is building against these files)

Additive only - every export listed before and after: biomech.js adds `tubeGrid frameAt pathLength longBone conduit
collarAt rootFlare tendonWrap boneClamp boneKnot spineColumn ribBand flask spinePiston ribBellows knuckles plateX
cableBundle webbing carapace`; bmat.js adds `ENV_LAYER GL_ENV SURF`; textures.js's export list is unchanged. No export
removed or renamed, no signature changed, no return shape changed (spinePiston gains `feed`, ribBellows `straps` - both
new this package). Defaults changed for the look, the old geometry reachable: `vertebra` (WP-10's:
`{style: 'v1'}`), `ribCage` (WP-10's: `{style: 'tube'}`). Look data changed: the repainted bio_chitin, bio_bone,
bio_flesh, bio_cart; `bioLayers()` returns 21 layers (`bio_env` the 21st: every older index unchanged), the texture's
depth 21; LIT.bone `uTexK` 0.5, LIT.flesh `uGloss` 0.8; `makeUniforms()` gains `uTone` (0.4) and `uSheen` (1). The 14
kinds of today (devices.js) use only the old kit, so their geometry is unchanged; their surfaces take the new materials.
WP-18's branch (`fp/wp18`) does not touch these files and builds its uniforms with `makeUniforms()`.

**For WP-18 / the hub:** set `dv.uFloorY` (the device's floor, world y) to get the contact darkness; write `U.uTone`
if a hall wants another grade (0 = full colour; consider easing it toward 0 outdoors); `U.uSheen` 0 is the cheap
level.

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
