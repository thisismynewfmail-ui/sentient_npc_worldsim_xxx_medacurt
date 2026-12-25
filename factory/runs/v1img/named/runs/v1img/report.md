# WP-V1IMG - report after the repair (Dec 24). Head 2c353b8b on fp/v1img, factory-next be88ae38 merged in

The first verdict was FAIL with four findings. All four were real and are fixed. The builder's report follows below; **its shell is no
longer what is drawn**: where the two disagree, this part is right. The last sitting changed no code: it checked, tested and reported.

## Commits (all signed): f6e359e, c2aa647 (already in factory-next), 22616bb7, a2ed1eea, c9844817, a864beaa, bd34ac0a, 35705b3f, merge 2c353b8b

## The findings
1. **The shell passed through hair, skirts, arms.** Redrawn round a measured map of her reach (3,760 figures: garments, hats, long hair, 1.50-1.92 m, every
   mode): a deep U behind her, slim towers with horns outside her arms, thin edges. The people suite now voxelises the static body and
   tests her whole surface against it.
2. **The spine entered a frightened tall woman's head.** It arches back behind her (its core to 1.13 m, bones to 1.38 m). The suite sends the
   feelings, cold and pain the snapshot carries; nearest to her head's box 2.19 px over 162 cases.
3. **Hand-offs incomplete.** 42 texts in doc_delta.md; 34 are already in factory-next through v1txt. 8 are open (two comments, client_arch.md:2221,
   five controls.md lines), and so is the docs/hollow.md cocoon bullet, which still describes the pod.
4. **"A crack jolts it."** Now "dims its light for a moment", as the code does.

Found besides and fixed: her gaze (`look`) swung hair into the towers; wide brims cut the shell; the bands did not follow her when her feelings changed.

## Proof: people suite's cocoon checks on other versions of devices.js (repair/mutate.py)
* As it is: 19 green. The builder's 6fdd179: 8 red. The first repair c2aa647: 4 red. a864beaa: 1 red.
* 14 of the 18 mutations go red. M3, M8, M10, M13 stay green: they move the shell or the hip band only within its slack. Pushed further each goes red
  (walls 14 cm in, towers 40 cm taller, tips 12 cm in, hip band 1.2 px higher). So **the suite does not notice a tower wall moved 6-10 cm
  inward, towers 16 cm taller, or the hip band back at its old height**. Their earlier red (Dec 23) proved nothing: the unmutated file was red then too.

## Acceptance on 2c353b8b (Dec 24, hrun, logs 2343*-2347*)
rc 0: factory_client, devices, standins, registry, biomech, body_devices (heavy), people (with Chromium), shaders (Chromium).
rc 1: words - one hit, docs/hollow.md:21 'undressed'; the same on factory-next itself, not this package's file.
owncheck CLEAN (5 files); worktree clean. Near 13,200 triangles / far 3,350 (budget 13,500); bands at the nearest 2.5 mm clear of her swinging hair.

## Pictures read: out/v1img/repair/gallery/g14 (all five sheets, rendered from this head)
No pod: she stands clothed in front of an open back-shell, front and face free; empty, nothing stands open; no forbidden form; nothing wet. No
clipping seen at 1.50, 1.67, 1.92 m, skirt, dress, braid, sun hat. At 30 m and at night it is small and dark.

## Not proven
* Pictures come from the gallery page, not from a running hive. That there is room behind it was read from the hall layouts (hive_gen.py), not watched.
* No second verifier has seen the redrawn shell.

## For the coordinator
* fp/clip conflicts with this branch in one comment (tests/test_hollow_factory_client.py, about line 1665): keep this branch's cocoon sentence and
  clip's sentences on berth, frame and organ.
* To confirm: claws round the upper arms instead of a shoulder band (crossed forearms are in the way); the waist band low on the hips; she does not
  lean on the shell.
* Unused, for their owner: bmat.js RESIN_FRAG, resinB, resinF.

---

# WP-V1IMG - v1 imagery under the content gate: the Lithic Cocoon opened (CLIENT, I-C closer) - builder report

Worktree `.claude/worktrees/fp-v1img`, branch `fp/v1img` from factory `380301b` (factory has not moved since). Restarted
after the owner's pause (the first builder left only allow.txt; nothing of it is used).

Status: DONE. Seven signed commits; owncheck CLEAN (5 files, all on allow.txt); worktree clean; every acceptance suite
green; the final pictures (r6) read against the content gate. Hand-offs for strings and pictures in other owners' files
are listed in doc_delta.md ("Hand-offs") and under Deviations below.

## The decision this package carries out (the coordinator's note is the section)

The v1 cocoon drew a woman enclosed in a man-high translucent amber pod, her face in an oval opening, the empty pod
standing split open - the "person enclosed in a sac or pod" of the content gate (audit A3; A4's "no translucent shell
round her"). Rebuild the picture so it is no pod: her body held upright against an opaque ribbed amber-resin and chitin
back-shell rooted by tendrils, resin bands across her, her front visible and clothed; empty, the bands retracted into the
back-shell; geodes on the back-shell's flanks and crown; mechanics unchanged.

## What was built

`web/js/hollow/devices.js` (the cocoon's parts only; the old `KIND.cocoon`, its pod lathe and its use of the
translucent `resinB`/`resinF` face-opening materials are gone):

* **The back-shell** (`cocoonShellGeo`): one thick curved sheet of ribbed amber resin (bmat `resin`, lit, opaque) behind
  her - as wide as her hips' tracks below, widening above the waist into two shoulder towers; the notch between them is
  open behind her neck and head, the towers' tops rounded down into it. Chitin ribs wrap its back and flank edges; a
  knuckled chitin track runs up each flank's front edge (the bands' roots) into a raked horn; a thin seam of the hive's
  light beside each track; dorsal spines down the towers' outer edges; bone knots at the towers' crests; root flares
  into the floor and six floor tendrils (sinew/chitin) gripping the deck round its foot (never under her feet).
* **The spine** up the shell's back and on behind her head: a cartilage `ribTube`, a `vertebralArch` of bone, a sinew
  ligament, a flat bone plate welding it to the notch's floor and a `boneClamp` collar where it leaves it (no round knob:
  see Pictures), a second clamp higher, `tendonWrap` at hero quality; it ends in a **crest**: seven chitin spurs fanned
  above and behind her head with cartilage `webbing` between their roots and a flat bone plate where they meet.
* **The bands** (one owned dynamic geometry, four flat resin straps with beaded edges): a hip band low on her pelvis
  (1.4-2.7 px above her hips joint, under her lowest elbow), a shin band, and a clamp round each upper arm growing out of
  the towers and ending short of her chest. Each is fitted to the woman: her joints (live model or a `Figure` posed in
  `cocoon`), a scan of her live meshes (body, clothes, hair, skirt flare) in its height slab, a Figure fallback for a
  skeleton model, the crowd figure's boxes for a stand-in; the path wraps her at 9 mm, its rings spaced by curvature-
  weighted length (no chord cuts a corner into her), outward-only flare and ridges. They reach round her in 2.2 s when she
  is put in and draw back in 1.6 s into the tracks (3.5 cm stubs) when she is taken out; refit on source change, at 0.5 s
  and 1.2 s after she settles and when her hips move more than 3 cm. Exported `cocoonBands(dev)` for tests.
* **Geodes and veins**: 36 crystal instances in nine seeded sites (flanks, tower tops, crest) growing with `st.grow` /
  `st.cr` as before; pale mineral veins (bone + GROW, revealed with the growth). The crack fx (`hollow_crack` -> kick),
  the creak sound, glow/pulse and power handling are as before.
* **KIND v2 contract kept**: seats `[[0, 0.0625, 0, 0]]`, pose `cocoon`, stand-in unchanged, tier standard, batch, far,
  ownGlow, LOD tiers, beacons, pick box, demo state; budget `{draws: 4, drawsFar: 2, tris: 13000}` (inside the standard
  class 9/4/14k). No allocation in steady frames; `frame()` 0.0006 ms.

`sentient/hollow/dev_cocoon.py` (text only): the module docstring and three comments now describe the open back-shell and
the bands ("an upright back-shell of ribbed amber resin and chitin ... She stands against it in the open, clothed, her
face and her front free, held by bands of its resin ..."); no rate, rule, event or label changed.

Tests (the cocoon's expectations only): `test_hollow_factory_client.py` (the cocoon's pinned budget, with the reason),
`test_hollow_devices.py` (the face-opening checks replaced by band checks: heights, reach, front, empty), and
`test_hollow_people.py` (new cocoon checks, below).

## Commits (all signed)

| sha | subject |
|---|---|
| 068b5dc | Lithic Cocoon redrawn: an open back-shell and fitted resin bands, no pod round her |
| 0d509de | Cocoon bands: rings follow the bends, swell outward only; the people suite proves them clear of her |
| 2a5343c | Cocoon tests: its pinned numbers follow the redraw; stand-ins proved clear of the bands |
| 02a1305 | dev_cocoon.py: its text says what the cocoon is now (an open back-shell, resin bands), not a shell round her |
| 730c5c1 | Cocoon: the spine's root a flat plate and a collar, not a knob; the towers' tops rounded clear of a rolling head |
| bc1389d | test_hollow_people.py: its docstring names the cocoon checks |
| 6fdd179 | test_hollow_factory_client.py: the cocoon budget's note gives today's triangle counts |

## Commands and results (final code; all through hrun from the worktree root)

| command | result |
|---|---|
| `hrun v1img light 600 tests/test_hollow_factory_client.py` | rc 0, ALL OK (59 checks) - log 085334_2976 |
| `hrun v1img light 300 tests/test_hollow_devices.py` | rc 0 - log 084639_30577 |
| `hrun v1img light 600 tests/test_hollow_people.py --no-browser` | rc 0 - log 085102_1647 |
| `hrun v1img browser 1200 tests/test_hollow_people.py` (with the Chromium part) | rc 0, 131 ok, 0 failures - log 084914_579 |
| `hrun v1img light 900 tests/test_hollow_standins.py` | rc 0 - log 084848_32513 |
| `hrun v1img browser 900 tests/test_hollow_shaders.py` | rc 0 - log 084851_32567 |
| `hrun v1img heavy 900 tests/test_hollow_body_devices.py` (dev_cocoon.py text) | rc 0 (35 s) - log 084924_32512 |
| `hrun v1img light 300 tests/test_hollow_words.py` | rc 0 - log 082819_19286 |
| `hrun v1img light 300 tests/test_hollow_registry.py` | rc 0 - log 082825_19408 |
| `HOLLOW_ROOT=$PWD hrun v1img browser 900 node out/v1img/tools/gallery_v1img.mjs --port 8891 --out out/v1img/gallery/r6` | rc 0, no browser errors |
| `owncheck.py --repo <worktree> --base 380301b --head fp/v1img --allow runs/v1img/allow.txt` | CLEAN (5 files) |

None of the known reds named in the task were touched or needed (no failures to compare). Logs are in
`runs/v1img/logs/`. Merge check: factory is still 380301b; `git merge-tree` of fp/v1img with each in-flight package branch
(fp/wp21a, wp22, wp24, wp25, wp26, wp27) is clean and none of them touches these five files.

## Numbers

* Factory client (manager v2, 14 kinds): cocoon near 3 own draws (batched body) / 12,508 triangles; far 0 own draws /
  3,140 triangles (25 % of near; the rule is <= 40 %); `frame()` 0.0006 ms a device; 0 THREE objects and 0 typed arrays
  made in 600 frames; heap 224.1 B a frame (<= 256); no glow moves more than 0.2034 a frame; static vertices within class.
  Old pinned budget `{draws 5, drawsFar 2, tris 4000}` (the pod lathe, ~2,600 triangles) -> `{draws 4, drawsFar 2, tris
  13000}` (reason in the test's note).
* Shaders suite (unbatched, materials v2): cocoon near 2,743 px covered / 9 draws / 12,508 triangles; builds near and far.
* People suite, cocoon: 12 cases (1.50/1.67/1.92 m x slim, broad, long skirt, long dress, facings) - every band reaches;
  G9: no band through her, nearest 7.0-7.2 mm clear (her surface sampled 6 mm apart, every mesh); bands at her joints'
  heights; nothing across her chest; static body's nearest vertex in front of her middle z 0.102 m (>= 0.08); her head:
  33 cases (three heights x every cocoon mode x 12 moments), no vertex of the cocoon within her head's box, nearest
  0.29-0.57 px clear over eleven runs (it was -0.05..+0.10 px with square tower tops: grazing); five stand-ins (150/167/192
  cm, build -3..3) reached, none inside their boxes (7.1-7.9 mm clear); empty: bands drawn back (nearest z 0.152 m, reach
  0), 28 crystals.
* Devices suite: band heights off by [0, 0, 0, 0] m from the joints, reach 1, their front z -0.22; seven clusters (28
  crystals) at the demo state; empty z 0.152, reach 0; the creak plays.
* Stand-ins suite: the cocoon's standing stand-in 1.681 m for a 1.70 m look.

## Mutation proofs (each applied to a scratch copy in the worktree and restored)

M1 band gap -0.012 (into her) -> G9 and the stand-in check red; M2 arm clamps ending at x 0.01 (across her chest) ->
"nothing across her chest" red; M3 root flares with 5 roots creeping forward -> "no shell round her" red; M4 bands never
retracting -> the empty checks red (people and devices suites); M5 hip slab at 3.2-4.6 px (into her elbows) -> the
heights checks red (both suites); M6 rings spaced by length only (CO_BEND 0) -> G9 red; M7 square tower tops (the old
coTop) -> the head check red in two runs of three (it depends on the head's motion).

## Pictures read (out/v1img/gallery/r6: cocoon_heights.png, cocoon.png, cocoon_states.png)

Rendered by `out/v1img/tools/gallery_v1img.mjs` (a scratch copy of WP-18's gallery18.mjs cut to the cocoon: person.js
women posed by poses.js through their hold, a stand-in from standins.js's crowd as the hub wires it): women of 1.50, 1.67
and 1.92 m front, side and close at night; occupied day / night / another side; empty day / night; 30 m by night and by
day (occupied and empty); close looks day and night; the hive's power failing (occupied and empty); a long skirt (1.60 m)
and a long work dress (1.78 m); a stand-in (1.72 m); a woman put in (the bands reaching at 0.5 s, 1.1 s, round her at
2.7 s); the empty one close (bands drawn back); from behind; from above.

Read against the content gate:

* No person enclosed in a sac or pod: she stands in front of an opaque back-shell, her whole front visible; nothing of
  the cocoon is in front of her but the four straps (hips, shins, upper arms). Not egg- or bullet-shaped: the silhouette
  is a U-backed shell with two towers, a spine and a fanned crest.
* No hatching image: empty, it is the bare back-shell with the band stubs in the tracks; nothing stands open or split.
* No phallic, yonic, genital or breast form: no band over her chest (clamps end short of it, the hip band sits low on
  the pelvis); the crest is a flat plate with a fan of spurs (no knob); the spine's root, which r4 showed as a round
  bone knob at the bottom of the notch with the column rising out of it (a bulb at the base of a shaft, visible whenever
  the cocoon is empty), is now a flat plate and a clamp collar (730c5c1) - read again in r5/r6: a joint, not a bulb. The
  towers are flat boards with raked, rounded tops and dark horns.
* Nothing wet that reads sexual: the resin is matte amber with ribs and bead edges; no drips, no gloss, no membranes
  near her.
* Clothed and neutral: every woman clothed (trousers, skirt, dress), arms crossed as the `cocoon` pose has it; faces
  show the modes' expressions (fear in claustro), nothing else.

Two things seen and explained rather than changed: a soft white halo in the empty notch in r4 was the impostor beacon
at [0, 1.2, 0.3] still fading after the gallery's camera jumped 60 m in one frame (a beacon's glow moves 0.2 a quarter
second, by design: a walking player never sees it near; probe out/v1img/probe/hunt.mjs proved it - hiding the impostor
Points removes it); the gallery now waits 1.5 s after a jump. The 30 m night views are dark, like every kind's in a dark
hive (the beacons take over from 54 m).

The skin vat: the coordinator's note says the v1 skin vat was read too and stays as it is; this package does not touch
it (no skinvat code or test changed).

## Deviations

1. **Shoulder band -> two upper-arm clamps.** The note asks for resin bands across her shoulders, waist and shins. A
   band across her shoulders/chest is impossible clear of her: the `cocoon` pose crosses her forearms over her chest with
   the wrists at the opposite shoulders and the bowed head comes down to them; a strap there passes through her arms or
   lies over her bust (a content risk of its own). The shoulder hold is two resin clamps grown out of the towers round
   each upper arm, ending short of her chest (proved: "nothing across her chest").
2. **Waist band low on the pelvis.** Her lowest elbow is 3.0 px above the hips joint, so a waist band would pass through
   her forearms; the band sits 1.4-2.7 px above the hips joint (proved: G9 and the heights check).
3. **`describe` is not in dev_cocoon.py.** The kind's player-facing description lives in `sentient/hollow/kspec/cocoon.py`
   ("A shell of amber resin rooted by tendrils; ..."), which is not on this package's allow list. dev_cocoon.py's own text
   (docstring, comments) is done; the describe and the other strings that still put her inside a shell are hand-offs
   with proposed text in doc_delta.md: kspec/cocoon.py describe; devpanel.js `DESC.cocoon` ('Seals her in amber resin to
   the face. ...'); captive_mind.py `P_DEVICE["cocoon"]` ("You are sealed upright inside ... only your face is free,
   through an oval opening") and four `WORDS` (WP-24); captive_lines.py's cocoon lines that put her inside it ("Only my
   face is free.", "There's air at the hole.", "through this damned shell", "crack it open", ...) (WP-24).
4. **Pictures outside devices.js still show the pod** (hand-offs): `web/js/icons.js` `I.cocoon` (an amber egg with a dark
   face opening) and `web/js/textures.js` sigil `cocoon(sh)` (an ellipse with a face opening). Proposed redraws in
   doc_delta.md. Also now unused, for their owners to remove: anchors.js `COCOON` (the pod's lathe profile) and bmat.js
   `RESIN_FRAG`/`resinB`/`resinF` (the face-opening resin) with its comment.
5. **test_hollow_devices.py's Python checks of the face opening** (the hole that followed her face) were replaced, with
   the reason in the file: the opening no longer exists; the band checks take their place.
6. **The people suite's head check is stricter than it started**: it now requires no vertex of the cocoon within her
   head's box at all (it allowed a 0.6 px graze), after the towers' tops were rounded to give that margin.
