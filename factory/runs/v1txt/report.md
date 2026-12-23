# V1TXT - the Lithic Cocoon's words and icons after its redraw - builder report

Worktree `.claude/worktrees/fp-v1txt`, branch `fp/v1txt`, made from factory-next f43b66c. The brief is the coordinator's note (no plan
section). factory-next took this branch at 5b58cc2 (its merge ee36052, Dec 23 11:45); I merged the preview into the branch seven times as it
moved, last at ba05cbe (factory-next 3e7bfb4), and that tree is byte for byte the preview's. Since the preview took it the branch has
only gained merges: nothing of mine is waiting to be taken.

## The one fact everything now says

v1img opened the cocoon (audit A3): an upright back-shell of ribbed amber resin stands clear BEHIND her, a pointed tower beyond each arm that
ends in a horn, a spine of bone climbing out of its low middle and arching back behind her head to a crown of chitin spurs; four cold bands
of its resin hold her in front of it - low on her hips, round her shins, a claw round each upper arm. Her face and front are free, she is
clothed, nothing closes round her; geodes grow on its flanks and crown; it creaks; when a crystal is cracked off, its light dims.

v1img redrew it a second time while I worked (fp/v1img 22616bb to a864bea, NOT yet in factory-next: horns, claws for clamps, bands that go with
her as she sinks or straightens). I read every text again against v1img's newest statement (its doc_delta.md, Dec 23 10:39) and the commits:
every word is true of both models. The icon and the sigil show the newer one (b89a5a8). The two branches merge without a conflict.

## What changed

| file | what |
|---|---|
| sentient/hollow/kspec/cocoon.py | `describe`; `touches`: upper arms (pressure 0.5, cold 0.3), shins (pressure 0.4), abdomen (cold 0.3). Back, thighs and neck gone |
| sentient/hollow/captive_lines.py | the 9 `cocoon.*` keys of LINES (6,6,6,6,6,6,5,6,5 pairs) and the 9 of THOUGHTS (3 each): same keys, counts and moods, rewritten where they spoke of the pod |
| sentient/hollow/captive_mind.py | WORDS (7 modes), the plain word of `claustro`, PAINS, the crack's fear and memory, P_DEVICE; and `HELD_IN` / `_held_in`: every generated sentence that has her in her device or out of it ("They put me in ...", "... got me out of ...", fainting, moved on, the days away, let go, the record's memory out of the world) says "the cocoon's bands" |
| web/js/hollow/devpanel.js | DESC.cocoon; the plain word of `claustro` (only the cocoon has that mode); the seven cocoon entries of KIND_WORDS, in the server's words |
| web/js/icons.js | `I.cocoon` redrawn: the open amber back-shell on its roots, two horns, the bone spine and crown of spurs in its notch, two bands across, a claw for each upper arm, two crystals. No ellipse, no opening |
| web/js/textures.js | the plate's sigil redrawn: the U whose towers grow into horns, the free spine and crown, the claws, the hip and shin bands, roots to the ring |
| web/js/hollow/anchors.js | `COCOON` (the pod's lathe profile) removed: nothing referenced it |
| web/js/hollow/bmat.js | only the comment over RESIN_FRAG: what the shader is, now that the cocoon is not drawn with it |
| tests/test_hollow_lines.py | the Lithic Cocoon in V1_FIXES (what never comes back) and a check of what her lines must say |
| tests/test_hollow_captive_mind.py | `sec_cocoon`: five checks (texts, persona, describe and pains, touches, memories) |
| tests/test_hollow_panel_client.py | section 18: the panel's description and words in all 7 modes, the icon, the sigil |
| tests/test_hollow_devices.py | the empty cocoon's example reason said "Nobody is inside" |

### Left in place, as the brief allows
`RESIN_FRAG`, `resinB`, `resinF` and the warm-up entry stay: the tracked design draws kinds still to be built with them
(client_arch.md: 6.8 consoler, 6.19 arbour, 6.29 mindseye, 6.31 throatway, and the material table).

## Pictures read (out/v1txt/pics)
* `icons_3.png`, `small_zoom3.png` (Chromium): the final icon at 240 down to 16 px on dark and light, beside the old one and eight neighbours.
  Reads as an open, banded, horned back-shell with a spine and crown down to 24 px; at 16 px as a banded amber crown-shape.
* `plates2.png`: the final sigil large, the old one, five sibling plates, and eight at game size.
* My first drafts with the horns read as a horned FACE (almond claws for eyes, the notch's dark slot for a mouth). Fixed before the commit: the
  notch's floor sits at the hip band, the claws are hooked like talons.
* Content gate: nobody is drawn in either; neither closes round anyone; no egg, sac or opening; no body form.

## Acceptance (every run through hrun; logs in runs/v1txt/logs)

@@TABLE@@

@@FAILS@@

### Do the new checks catch what they are for?
@@MUT@@

## Deviations, with reasons
1. **The hip band is `abdomen`, cold 0.3 only.** There is no "hips" part; `pelvis` is intimate and `devices.touchable` refuses it. The band
   lies at her belt, so its cold is felt there and nothing presses.
2. **The clamps press at 0.5** (v1img proposed 0.4): the row's strongest touch stays what it was, so `alloc.exposure` and the wear a
   captive takes are unchanged. Seven touches, as before.
3. **`HELD_IN` in captive_mind.py** was not named in the brief, but "They put me in the cocoon" and "got me out of the cocoon" are strings
   she says and remembers. One small table; every other kind reads as before.
4. **`resinB` / `resinF` kept** (see above).
5. "Cut her out" stays as the action's label: it is true of the bands.
6. **The pictures follow v1img's second redraw** although it is not in the preview yet; on the model the preview has today the horns are the
   only thing the icon shows and the machine does not.
7. One merge conflict (d251f4a, captive_mind.py, four places): the preview now routes every memory through `_remember` / `_fill`; its calls are
   kept, with my `_held_in` as what they say. The whole captive mind suite passed on it.

## Hand-offs (other owners' files; nothing changed there)
1. **The Hush Cradle has the same mismatch, and nobody owns it** (checked again on ba05cbe; `clip` has only the models, `pads` only the pads).
   Its model is "an open cradle ... her whole figure in view (audit A3: no person enclosed in a sac or pod)" (devices.js:1380), but every word
   and picture still encloses her: kspec/cradle.py `describe` ("A membrane chrysalis ..."), devpanel.js DESC.cradle ("A chrysalis ..."),
   captive_mind P_DEVICE cradle ("... inside a Hush Cradle, a grey-green membrane"), WORDS cradle.despair ("weeping in the membrane"), PAINS
   cradle ("the membrane and the sweet air"), captive_lines `cradle.enter` and `cradle.wake_panic` ("it's all around me", "I'm wrapped in
   something", "I'm inside something's skin", "let me out of this bag"), icons.js I.cradle and the icon in textures.js `P.hdev_side` (an oval
   pod), docs/hollow.md's cradle bullet; and anchors.js `CHRYS`, its old profile, which nothing uses. It needs what this package did for the
   cocoon.
2. **WP-21b** (the cocoon's v2 controls): the design's "Score the shell", "Prise the shell open", "sealed / scored" and others describe the
   pod. Left in its folder: `runs/wp21b/from_v1txt.md`.
3. Comments and one notice: web/js/hollow/poses.js:328 ("sealed upright in resin" -> "upright before the back-shell, its bands round her hips,
   shins and upper arms"; the only old wording left in the client or the server); sentient/hollow/dev_basic.py:75 ("upright in its shell" ->
   "upright before its back-shell, held by its bands"); devices.py:1548, the comment "the resin at her back" by the touches; devices.py:2317,
   the player's notice "%s is in %s." ("Mara is in the cocoon."; `captive_mind._held_in` gives "the cocoon's bands"); ambient.py:64 "the women
   held in it" ("held by it" is true of every kind).
4. **Branches older than v1img** (WP-10b, 13, 15r3, 17, 18, 19 ...) still import `COCOON` in their devices.js. v1img already removed that import;
   if a merge keeps the old line, the client fails to load at once with a missing export. Take v1img's devices.js lines.
5. tests/data/registry47_model.json still lists the cocoon's old touches; only test_hollow_cantor2.py reads that file, for other fields.
6. **The panel suite's 60 ms bound is a wall-clock bound** (tests/test_hollow_panel_client.py section 10, not my section): see the failures above;
   `process.cpuUsage()` round the build would make it say what it means.
