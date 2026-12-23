# V1TXT - the Lithic Cocoon's words and icons after its redraw - builder report

Worktree `.claude/worktrees/fp-v1txt`, branch `fp/v1txt` from factory-next f43b66c; factory-next 4bf2378 (WP-31's stubs) merged in at
7877d06. The brief is the coordinator's note (no plan section). STATUS: see "Acceptance" for what ran on which tree.

## The one fact everything now says

v1img opened the cocoon (audit A3): an upright back-shell of ribbed amber resin stands clear BEHIND her, a spine of bone rising out of its
low middle behind her head to a crown of chitin spurs; four cold bands of its resin hold her in front of it - low on her hips, round her
shins, a clamp round each upper arm. Her face and front are free, she is clothed, nothing closes round her; geodes grow on its flanks and
crown; it creaks; when a crystal is cracked off, its light dims. I read the repairer's newest renders (out/v1img/repair) before writing.

## What changed

| file | what |
|---|---|
| sentient/hollow/kspec/cocoon.py | `describe`; `touches`: upper arms (pressure 0.5, cold 0.3), shins (pressure 0.4), abdomen (cold 0.3). Back, thighs and neck gone |
| sentient/hollow/captive_lines.py | the 9 `cocoon.*` keys of LINES (6,6,6,6,6,6,5,6,5 pairs) and the 9 of THOUGHTS (3 each): same keys, counts and moods, rewritten where they spoke of the pod |
| sentient/hollow/captive_mind.py | WORDS (7 modes), the plain word of `claustro`, PAINS, the crack's fear and memory, P_DEVICE; and `HELD_IN` / `_held_in`: every generated sentence that has her in her device or out of it ("They put me in ...", "... got me out of ...", fainting, moved on, the days away, let go, the record's memory out of the world) says "the cocoon's bands" |
| web/js/hollow/devpanel.js | DESC.cocoon; the plain word of `claustro` (only the cocoon has that mode); the seven cocoon entries of KIND_WORDS, in the server's words |
| web/js/icons.js | `I.cocoon` redrawn: the open amber back-shell on its roots, green seams on its lips, the bone spine and crown of spurs in its notch, four bands, two crystals. No ellipse, no opening |
| web/js/textures.js | the plate's sigil redrawn: the U with its two towers, the free spine and crown, the hip and shin bands, roots to the ring, a crystal on each tower |
| web/js/hollow/anchors.js | `COCOON` (the pod's lathe profile) removed: nothing referenced it |
| web/js/hollow/bmat.js | only the comment over RESIN_FRAG: what the shader is, now that the cocoon is not drawn with it |
| tests/test_hollow_lines.py | the Lithic Cocoon in V1_FIXES (what never comes back) and a check of what her lines must say |
| tests/test_hollow_captive_mind.py | `sec_cocoon`: five checks (texts, persona, describe and pains, touches, memories) |
| tests/test_hollow_panel_client.py | section 18: the panel's description and words in all 7 modes, the icon, the sigil |
| tests/test_hollow_devices.py | the empty cocoon's example reason said "Nobody is inside" |

### Left in place, as the brief allows
`RESIN_FRAG`, `resinB`, `resinF` and the warm-up entry stay: the tracked design draws kinds still to be built with them
(client_arch.md: 6.8 consoler, 6.19 arbour, 6.29 mindseye, 6.31 throatway, and the material table).

## Pictures read
* `out/v1txt/pics/icons_1.png` (Chromium): the icon at 240, 96, 48, 32, 24, 20 and 16 px on dark and light, beside the old one and eight
  neighbours. Reads as an open, banded back-shell with a spine and crown at every size down to 24 px; at 16 px a banded amber crown-shape.
* `out/v1txt/pics/plates.png`: the new sigil large, the old one, five sibling plates, and eight at game size.
* Content gate: nobody is drawn in either; neither closes round anyone; no egg, sac or opening; no body form.

## Acceptance (every run through hrun; logs in runs/v1txt/logs)

| suite | lane | tree | result |
|---|---|---|---|
| test_hollow_captive_mind.py (full, world) | heavy | 7877d06 | rc 0, 289 s: 16 held all choose and change modes, 0.081 ms each a tick (101126_20359) |
| test_hollow_panel_client.py | timed | 7877d06 | rc 0, 26 s; the largest spec builds in 40 ms (<= 60) (101126_20422). In the light lane at load 36 that one bound failed at 65 ms |
| test_hollow_shaders.py | browser | 7877d06 | rc 0, 91 s, Chromium (101126_20373) |
| test_hollow_devices.py | light | 7877d06 | rc 0, 13 s (101126_20465) |
@@REST@@

### Failures that are not this package's, proved on factory-next itself
* **test_hollow_registry.py**: 12 checks fail on 7877d06, and every one of them fails on an untouched export of factory-next 4bf2378
  (101211_31548 against 101320_13806; that export's two extra failures are only that I did not export `tools/`). Ten are WP-31's stub
  rows against pins of "the 14 v1 kinds", two are wall-clock limits at load 36. @@PRE@@
* **test_hollow_factory_client.py** (timed): 2 fail on 7877d06 and on 4bf2378 (101608_9193, 101729_25961): the arbour stub's pose list
  (WP-31), and `frame()` <= 0.05 ms, which names another device each run (cradle here, the Memory Loom there), never the cocoon.

### Do the new checks catch what they are for?
21 mutations in a scratch copy of the tree, each run through the suite that should notice: 21 caught (`out/v1txt/tools/mutate.py`,
logs 095731_13637, 100828_17733). Among them the old persona, lines table, description, icon and sigil put back; one stray word each
("neck", "inside"); the neck or the thighs back in the touches; `HELD_IN` emptied, or one sentence of it; one band lost from the icon;
the sigil's notch closed at the top. The lines rule finds 34 of the old table's 131 texts and none of the new.
(In the first pass one mutation was "missed" because the mutation itself left a gap in the outline it was meant to close; corrected, it is
caught.)

## Deviations, with reasons
1. **The hip band is `abdomen`, cold 0.3 only.** There is no "hips" part; `pelvis` is intimate and `devices.touchable` refuses it. The band
   lies at her belt, so its cold is felt there and nothing presses.
2. **The clamps press at 0.5** (v1img proposed 0.4): the row's strongest touch stays what it was, so `alloc.exposure` and the wear a
   captive takes are unchanged. Seven touches, as before.
3. **`HELD_IN` in captive_mind.py** was not named in the brief, but "They put me in the cocoon" and "got me out of the cocoon" are strings
   she says and remembers. One small table; every other kind reads as before.
4. **`resinB` / `resinF` kept** (see above).
5. "Cut her out" stays as the action's label: it is true of the bands.

## Hand-offs (other owners' files; nothing changed there)
1. **The Hush Cradle has the same mismatch, and nobody seems to own it.** Its model is now "an open cradle ... her whole figure in view (audit
   A3: no person enclosed in a sac or pod)" (devices.js:1367), but every word and picture still encloses her: kspec/cradle.py `describe`
   ("A membrane chrysalis ..."), devpanel.js DESC.cradle ("A chrysalis ..."), captive_mind P_DEVICE cradle ("... inside a Hush Cradle, a
   grey-green membrane"), WORDS cradle.despair ("weeping in the membrane"), PAINS cradle ("the membrane and the sweet air"),
   captive_lines `cradle.enter` and `cradle.wake_panic` ("it's all around me", "I'm wrapped in something", "I'm inside something's skin",
   "let me out of this bag"), icons.js I.cradle and the icon in textures.js `P.hdev_side` (an oval pod), docs/hollow.md's cradle bullet;
   and anchors.js `CHRYS`, its old profile, which nothing uses. It needs what this package did for the cocoon.
2. **WP-21b** (the cocoon's v2 controls): the design's "Score the shell", "Prise the shell open", "sealed / scored" and others describe the
   pod. Left in its folder: `runs/wp21b/from_v1txt.md`.
3. Comments and one notice: web/js/hollow/poses.js:328 ("sealed upright in resin" -> "upright before the back-shell, its bands round her hips,
   shins and upper arms"); sentient/hollow/dev_basic.py:75 ("upright in its shell" -> "upright before its back-shell, held by its bands");
   dev_cocoon.py's docstring "She stands against it" (she stands clear of it); devices.py, the comment "the resin at her back" by the
   touches; devices.py:2054, the player's notice "%s is in %s." (-> "Mara is in the cocoon."; `captive_mind._held_in` gives "the cocoon's
   bands"); ambient.py:62 "the women held in it" ("held by it" is true of every kind).
4. **Branches older than v1img** (WP-10b, 13, 15r3, 17, 18, 19 ...) still import `COCOON` in their devices.js. v1img already removed that import;
   if a merge keeps the old line, the client fails to load at once with a missing export. Take v1img's devices.js lines.
5. tests/data/registry47_model.json still lists the cocoon's old touches; only test_hollow_cantor2.py reads that file, for other fields.
