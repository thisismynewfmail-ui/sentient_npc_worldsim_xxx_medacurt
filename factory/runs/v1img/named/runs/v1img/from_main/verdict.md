# WP-V1IMG verdict (adversarial verifier): FAIL

Package: WP-V1IMG v1 imagery under the content gate: the Lithic Cocoon opened (CLIENT, I-C closer). Branch `fp/v1img`
at 6fdd179 (7 commits on factory 380301b; the factory tip has not moved). Fresh detached worktree
`.claude/worktrees/v-v1img`. Runs through `hrun v1img-v`; probes in `runs/v1img/verify/`; my pictures in
`out/v1img-v/gallery/g1/`.

The rebuild gets the decision right: there is no pod. She stands clothed in front of an opaque, ribbed back-shell, held
by fitted bands, and an empty cocoon is the bare back-shell. The bands never pass through her: I checked every height
from 1.50 to 1.92 m, every mode and her body language. I read the pictures against the content gate and they pass. Two
correctness defects remain in the new geometry and both are in this package's files. The static back-shell cuts through
her hair, long skirts and a broad tall woman's arms and hips, and no test looks for this. The spine reaches into a tall,
frightened woman's head, a game condition the suite never runs. The hand-off list is also incomplete.

## What I expected a corner-cut to look like (written before running)

- a pod in disguise: a shell wrapping her sides or front, or an empty shell reading as an opened pod;
- bands fitted once and then left behind as her body moves (modes, breath, body language, heights between the tested
  ones);
- the static shell never checked against her: hair, skirts, broad builds;
- tests loosened rather than repinned; strings left saying she is sealed inside; work outside the allow list.

## Mechanical gates

- 7 commits, each with a `gpgsig` header and the two attribution lines.
- `owncheck.py --base factory --head HEAD`: CLEAN (5 files, all on allow.txt). No .pyc; the worktree is clean.
- `devices.js` diff: only the cocoon is touched (the header comment, imports, `KIND.cocoon`, the `cocoonBands` export,
  `S.g.cocoon` removed). `dev_cocoon.py`: the docstring and three comments only, no code.
- `git merge-tree` of fp/v1img with fp/wp21a, wp22, wp24, wp25, wp26, wp27, wp16 and econz: clean. None of them touches
  these five files.

## Suites rerun (hrun v1img-v; logs in runs/v1img-v/logs)

All green: test_hollow_factory_client (rc 0, 4 s: cocoon 3/0 own draws, 12,508 / 3,140 tris, frame 0.0005 ms),
test_hollow_devices (rc 0), test_hollow_people --no-browser (rc 0), test_hollow_people with Chromium (rc 0, 131 ok),
test_hollow_standins (rc 0, cocoon stand-in 1.681 m), test_hollow_words, test_hollow_registry, test_hollow_biomech,
test_hollow_shaders (browser, rc 0, cocoon 2743 px / 9 draws / 12508 tris) and test_hollow_body_devices (heavy, rc 0,
32 s). None of the known reds was involved.

## Probes

- **P1, P2, P7, P8: G9 for the bands** (p1_posture.py, p2_joints.py, p7_modes_g9.py, p8_heights.py; the suite's own
  women and measurement). Coverage: 1.50, 1.55, 1.60, 1.67, 1.74, 1.80, 1.86 and 1.92 m; slim, broad, long skirt and
  long dress; every cocoon mode for 4 s; the snapshot's `em` changed after the fit (sadness, grief, fear, joy, pride),
  cold and pain. Result: no band inside her anywhere; nearest 6.0-9.0 mm. Her body language moves her shoulders up to
  8 cm (sadness: chestX +0.18 tilts them back toward the shell), but the clamps' binding front is the forearm by the
  elbow, which barely moves. The coordinator's G9 requirement holds.
- **P3: her head against every part, with `em`** (p3_head.py): see finding 2.
- **P4, P5, P6: her body against the static back-shell** (p4_body_shell.py analytic; p5_meshes.py per mesh;
  p6_exact.py, ray parity on the rendered static geometry): see finding 1. P6's chitin hits at z 0.16-0.17 are probably
  false positives from the open-ended rib sweeps (they have no caps), so I count only the resin and bone hits.
- **Mutation** (applied to the worktree and restored with `git checkout`): `CO_ZC 0.235 -> 0.15` moves the shell's
  inner face 8.5 cm forward into her back. test_hollow_devices, test_hollow_people --no-browser and
  test_hollow_factory_client all stay green.

## Pictures read (the Read tool)

I read the builder's r6 sheets (cocoon_heights, cocoon, cocoon_states). I rendered my own with
runs/v1img/verify/gallery_v.mjs, a copy of the builder's gallery with new scenes, into out/v1img-v/gallery/g1:
- v_gate.png: straight front at the hip band and at the arm clamps, a long skirt low, the empty shell straight front
  low, its side silhouette, empty with no growth, night front, night three-quarter, from behind;
- v_clip.png: a broad 1.92 m woman from behind-side, at the hips and from the front; a long dress (1.92 m) at the hem
  side and behind-side; a long skirt (1.50 m); a braid (1.67 m); a 1.92 m woman calling out in fear, both sides.

**Content gate: pass.**
- No person enclosed in a sac or pod: the shell stays behind her and her whole front shows.
- No hatching image: empty, it is a U-shaped back-shell with band stubs and nothing standing split.
- No phallic, yonic, genital or breast form:
  - the hip band sits at the belt line;
  - the arm clamps sit at the elbow line, under the crossed forearms, and do not frame the chest;
  - the spine's root is a flat plate;
  - the empty U with its crowned, ribbed spine reads as a throne back or a lyre.
- Nothing wet: matte amber with ribbing.
- Clothed and neutral: arms crossed.
- The light seams beside the tracks read as glowing grooves, not as a split.

The clipping in finding 1 is plainly visible in v_clip.png:
- the dress hem comes out through the shell's flank and track (cells 4-5);
- the skirt runs into the flank (cell 6);
- the broad woman's sleeve passes into the track and tower, and her hair slab goes into the shell (cell 1;
  c_shoulder.png and c_dress_back.png are enlargements).

## Findings

1. **bug (MUST) - the static back-shell passes through her hair, clothes and a broad tall woman's body, and no test
   checks it** (`web/js/hollow/devices.js` `KIND.cocoon` parts / `cocoonShellGeo`; `tests/test_hollow_people.py`).
   Evidence: P6, exact ray parity on the rendered static body, with the people suite's own 12 women and no body
   language:
   - **Braid tail inside the resin in every braided woman:** 1.50 m 511/704 surface samples (73 %); 1.67 m 840/840
     (100 %: the tail is buried); 1.92 m 30 %, plus 32 % inside the bone plate at the notch floor.
   - **Long skirt and long dress:** 12-19 % of the skirt's surface is inside the resin, at 1.50, 1.67 and 1.92 m. At the hem it is 9.5-12.3 cm deep (P5: [0.369, 0.114, 0.295] at 1.67 m,
     [0.317, 0.121, 0.34] at 1.92 m) and runs through the flank tracks' full depth (28 mm; P5's tube test, with P6's chitin hits as
     support).
   - **Broad 1.92 m woman:** her upper arms are inside the towers and tracks (resin 340-361 and chitin ~195 samples
     each; 4.5 cm, P5). Her long straight hair is inside the shell (2,567 of 21,068 samples). Her pelvis mesh is inside
     the shell (1,544 samples, ~2 cm: P5 [0.31, 0.956, 0.21]). The `CO_ZC` comment's "clear of the broadest hips" does
     not hold at 1.92 m.
   - **Smaller grazes:** the broad 1.67 m and the slim, skirt and dress 1.92 m women's upper arms graze the towers by
     6-14 mm.
   - **Stand-ins:** the crowd figure's hair box is inside the shell (150 and 167 cm: 2,795-4,404 of ~19k samples) and,
     at 192 cm, inside the spine's bone and cartilage.
   - **With body language:** the snapshot's `em` (sadness or fear) tilts her chest 0.12-0.18 rad and her shoulders go
     7-8 cm further back toward the towers (P2).
   - **Mutation:** `CO_ZC 0.15` puts the shell 8.5 cm into her back and every suite stays green.
   - **Pictures:** g1/v_clip.png cells 1, 4, 5 and 6.

   Fix: shape the back-shell to clear her and prove it.
   - Give the shell's middle a channel or set it back so a hanging braid and long hair pass clear.
   - Set the towers' inner faces and the tracks clear of a broad 1.92 m woman's sleeves, and move the inner face back
     enough for her pelvis.
   - Set the shell's lower flanks and tracks back or outward below the knee, clear of a long skirt's flare.
   - Add a people-suite check: her surface (every mesh, the 12 women and the 5 stand-ins, with `em` variants) never
     inside the static body (resin, tracks, spine, bone). p6_exact.py's ray parity, or the analytic solid in
     p4_body_shell.py, can serve.

2. **bug (SHOULD) - the spine enters a tall, frightened woman's head; the suite never runs the game's body language**
   (`devices.js` `CO_SPINE` and the `vertebralArch` along it; `tests/test_hollow_people.py` COCOON_JS).
   Evidence: P3 (the suite's B set at 1.50/1.62/1.74/1.86/1.92 m, every mode, 40 samples over 4 s). With `em` fear 1.0
   or anxiety 1.0, in the 'call' mode, a bone vertebra comes 0.30 px (about 1.8 cm) inside a 1.92 m woman's head box
   at [0, 1.817, 0.465], and 0.16-0.22 px inside at 1.86 m. Without `em` the nearest approach stays 0.37 px clear (at fear 0.5, 0.23 px clear).
   - The cause: person.js `_emotionLayer` adds `chestX`/`spineX` (fear +0.12; sadness +0.18), and the 'cocoon' case in
     poses.js does not reset them. Her upper body and head move back toward the spine.
   - The NPC snapshot always carries `em` once the dominant feeling passes 0.12 (sim/npcs.py), and fear is a cocoon
     captive's usual state.
   - COCOON_JS never sets `em`, so the suite's "nothing of it inside her head in any mode" holds only without body
     language.

   Fix: move the spine (and its arch) back, or bow it backward, above about y 1.4, to clear a tipped-back head moved
   back by the emotion layer. Run the suite's head check, and its band checks, with `em` (at least fear 1.0 and sadness
   1.0) as the snapshot carries it.

3. **minor - the hand-off list in doc_delta.md is incomplete** (runs/v1img/doc_delta.md "Hand-offs"). Still describing
   the pod and not listed:
   - **sentient/hollow/captive_lines.py** (cocoon lines):
     - 281 "Only my face - only my face is free -" (the very phrase the decision names; only the 917 short form is
       listed);
     - 279 "It's closing round me ... it's setting hard!" and 280 "poured into a mould";
     - 286 "It presses round me like packed earth" and 288 "Like being buried standing up";
     - 292 "It's only a shell. I'm still inside it";
     - 298 "I'm inside the amber"; 302 "Knock on the shell"; and the short forms at 917-924 beyond those listed.
   - **docs/factory-design/design/client_arch.md:2221** "the cocoon's face opening follows a stand-in's head point" (a
     design doc).
   - **sentient/hollow/kspec/cocoon.py `body.touches`**: it presses the `neck` (0.35) and the thighs (0.4), but the
     picture now has nothing at her neck and its bands at her shins. The server's body writes no longer match what is
     drawn.
   - Non-player comments, lower priority: poses.js:328 "sealed upright in resin" and dev_basic.py:75 "upright in its
     shell".

   Fix: add them to the hand-offs with proposed text. For the touches, swap the thighs for the shins and drop or rename
   the neck, through the kspec owner.

4. **minor (NIT) - doc_delta's proposed docs/hollow.md bullet says "a crack (`hollow_crack`) jolts it".** The code only
   dims its light for a moment (`sm.kick` scales the glow by 1 - 0.5·kick); nothing moves. The builder's own comment in
   devices.js says "a crack dims its light for a moment". Fix: "a crack (`hollow_crack`) dims its light for a moment".

## Notes for the coordinator

- **Strings outside the package's files still contradict the picture.** The player sees these:
  - devpanel.js `DESC.cocoon` 'Seals her in amber resin to the face';
  - captive_mind.py `P_DEVICE["cocoon"]` ("sealed upright inside ... only your face is free, through an oval opening")
    and `WORDS` ("panicking in the shell", "calling through the resin", "weeping in the resin");
  - captive_lines.py (finding 3).

  The pictures in icons.js `I.cocoon` and the textures.js sigil still draw the pod. These need routing (WP-24 for
  captive_mind/captive_lines) before the closer, or the panel and the lines will describe a pod beside an open
  back-shell.
- **Deviations accepted as reported.** A shoulder band cannot clear the 'cocoon' pose's crossed forearms (the wrists rest
  on the opposite shoulders), so the builder used clamps round each upper arm. The waist band sits low on the pelvis,
  under her elbows. The kind's `describe` lives in kspec/cocoon.py, outside the allow list. These are the coordinator's
  to confirm.
- **Look (not a finding):** from the side the spine and crest read as a column standing behind the slab, not fused
  into it.
- **Now unused:** anchors.js `COCOON` and bmat.js `RESIN_FRAG`/`resinB`/`resinF` (still warmed up as `['resinF',
  'mesh']`) are left for their owners, as the builder says.
