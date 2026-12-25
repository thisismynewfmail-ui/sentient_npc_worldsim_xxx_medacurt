# WP-V1IMG doc delta (for the closer: text to put in the shared docs; nothing here was edited in the repo)

Rewritten by the repair (Dec 23). It replaces the builder's version: the back-shell was redrawn after the verification (it had
cut through braids, long skirts, broad arms and a tall woman's head), so the sentence that describes it changed; a crack never
"jolted" anything (finding 4: it dims the light); and the list of strings that still describe the pod was incomplete (finding 3).

## What the picture is now (every string and drawing has to agree with this)

* An **upright back-shell of ribbed amber resin standing BEHIND her**: a deep U open in front, low across the back of her legs,
  rising into a pointed tower beyond each arm, no higher than her shoulders, each tower ending in a dark horn that sweeps out
  and back. Its edges are thin as blades. Ribs of dark chitin drape down round its back from the spine, clasp its lips and end
  in claws on the resin; a knuckled chitin track runs up each lip; roots of its own resin and black tendrils grip the floor.
* A **spine** of bone vertebrae on a dark chitin core climbs out of its low middle and arches back **behind** her head; three
  pairs of bone ribs reach down from it over the towers' backs; it ends above and behind her head in a fan of seven chitin
  spurs.
* She **stands in front of it, in the open**, clothed, face and whole front free, arms crossed over her chest. She does not lean
  on it: nothing of the shell or the spine touches her.
* **Four bands of its resin hold her**: one low round her hips, one round her shins, a clamp round each upper arm. Nothing is at
  her neck, chest, back or thighs. The bands grow out of the tracks as she is put in and draw back into them when she is cut out.
* **Empty**: the bare back-shell, bands drawn back; nothing stands open.
* Geodes bud from its flanks, towers and crown; pale mineral veins creep up it as they grow.
* **A crack (`hollow_crack`) dims its light for a moment. Nothing moves, shakes or opens.**
* Mechanics, modes (claustro, endure, muffled, plead, listen, numb, despair) and actions are unchanged.

## docs/hollow.md - replace the cocoon bullet (the devices list, lines 359-360 on be88ae38; still the old pod text there)

Now:

    * **cocoon** (Lithic Cocoon): an upright man-high shell of amber resin rooted by tendrils, an oval opening for the face,
      mineral veins creeping over it, crystal clusters budding and growing (`grow`, `cr`).

New:

    * **cocoon** (Lithic Cocoon): an upright back-shell of ribbed amber resin standing behind her, a deep U open in front: low
      across the back of her legs, rising beyond each arm into a pointed tower that ends in a horn swept out and back, clasped
      by claws of chitin and rooted to the floor by its tendrils. Out of its low middle climbs a spine - vertebrae of bone on a
      dark chitin core - that arches back behind her head, sends ribs down over the towers' backs and ends above her in a fan
      of chitin spurs. She stands in front of it in the open, clothed, her face and front free, held by four bands of its resin
      grown out of the knuckled tracks on its lips: low round her hips, round her shins, and a claw round each upper arm, all
      fitted to her (height, build, skirt or dress); nothing of it touches her head, hair, neck, chest or back, whatever she
      wears and wherever she looks. The bands reach round her as she is put in and draw back into the tracks when she is taken
      out - an empty cocoon is the bare back-shell, nothing standing open.
      Pale mineral veins rise over it with the growth and crystal clusters bud from its flanks, towers and crown (`grow`,
      `cr`); a crack (`hollow_crack`) dims its light for a moment.

(The pose row - "| `cocoon` | upright, arms crossed over the chest, only the head moves | as frame |" - and the mechanics row of
the device table stay as they are.)

## docs/testing.md

`test_hollow_devices.py` row (line 40): replace "whose joints the cuffs, sleeves, masks and the cocoon's opening follow)" with
"whose joints the cuffs, sleeves, masks and the cocoon's bands follow)", and add after "every kind builds ... disposes": "; the
cocoon holds her by resin bands round her front at her hips, her shins and her upper arms at the heights of her joints, and an
empty one draws them back into its tracks".

`test_hollow_people.py` row (line 39): add, after "unknown kinds and modes harmless;": "the Lithic Cocoon built round women of
1.50, 1.67 and 1.92 m (slim, broad, a long skirt, a long dress, every long hairstyle) at every facing, in every mode, with the
body language their snapshot carries (fear, anxiety, sadness, shame, pride) and their gaze following someone who walks round
behind them, low, level or up on a catwalk (long hair swinging, the widest hats' brims, a hooded cloak, the fullest dress on the
broadest build, every geode grown), and round the crowd's stand-ins: its bands reach round her and never through her (G9: her
surface sampled 6 mm apart, every mesh) nor through her hair, lie at her joints, keep off her chest; no part of her - body,
clothes, hat, hair, head - inside or within a centimetre of its static body (voxelised at 5 mm) or a crystal; nothing of that
body in front of her middle (no shell round her); an empty one's bands drawn back;".

## docs/client.md

No change needed (the cocoon appears only in the icon list and the poses bullet). Optional, in the **Devices** bullet's list of
exports: "`cocoonBands(dev)` (the cocoon's fitted bands: heights, reach, the ribbons' points - for tests)".

## Hand-offs: strings and pictures elsewhere that still describe the pod (not this package's files)

**State on factory-next be88ae38 (Dec 24): sections 1-3, the panel's line of section 4 and the pictures of section 5 are done (v1txt, merged). Still open, 8 text
entries that `handoff_text.py <tree> --write` applies as they stand: the comments poses.js:328 and dev_basic.py:75, client_arch.md:2221,
controls.md 2269, 2276, 2287, 2288, 2299 - and the docs/hollow.md bullet above.**

**Applicable as they stand**: `runs/v1img/repair/handoff_text.py` holds all 42 text entries (old text -> proposed text), each found
exactly once on the trunk (3756b6c) and on factory-next (f43b66c).

    python3 -B handoff_text.py <tree>            # where each one is
    python3 -B handoff_text.py <tree> --write    # apply them (or take them as a list and write better ones)

Applied to a scratch export of factory-next they keep every suite where it was: test_hollow_lines, test_hollow_words and
test_hollow_captive_mind --no-world rc 0 (test_hollow_registry's two time limits fail under load with and without them).
An owner who writes better lines keeps the counts and the moods; what must not stay is any text of the old column.

### 1. What a player hears: sentient/hollow/captive_lines.py (owner: v1txt)

Line numbers: trunk / factory-next. **Bold: not in the builder's list** (finding 3, and what the repair found besides).

| line | now | proposed |
|---|---|---|
| **279 / 287** | It's closing round me - it's warm - it's setting hard! | The bands are growing round me - they're warm - they're setting hard! |
| **280 / 288** | I can't move my arms! It's like being poured into a mould! | I can't move my arms! It's grown right round them! |
| **281 / 289** | Only my face - only my face is free - | There's a spine behind me - a great spine - it goes up over my head - |
| **283 / 291** | Roots - there are roots growing round my feet - | Roots - it has roots, gripping the floor behind me - |
| 284 / 292 | Amber. I'm in amber. Like a fly in a necklace bead. | Amber. It's set round my arms like amber round a fly's legs. |
| 285 / 293 | Too close - it's too close to my face - I can't - | It won't give - I can't move - I can't, I can't - |
| **286 / 294** | It presses round me like packed earth. I can't move a finger. | It's cold and it's tight and I can't lift my arms. |
| 287 / 295 | Breathe. There's air at the hole. There's air. | Breathe. There's air. There's all the air in the world. |
| **288 / 296** | Like being buried standing up. | Hung up like a coat on a peg. Hung up and left. |
| **293 / 301** | It's only a shell. I'm still inside it. Still me. | It's only stone and glue. It has my arms, not me. Still me. |
| 297 / 305 | Hello? Can anyone hear me through this? | Hello? Can anyone hear me? |
| **298 / 306** | Help! I'm inside the amber - help! | Help! It's got me by the arms - help! |
| 299 / 307 | My voice just... sinks into it. Hello? | This place just... swallows my voice. Hello? |
| 301 / 309 | Here! In the shell! The one by the wall! | Here! By the amber! The one with the spikes! |
| **302 / 310** | Knock on it! Somebody knock on the shell! | Say something! Somebody say one word! |
| 303 / 311 | Please, crack it open. | Please, cut me loose. |
| **307 / 315** | Don't leave me in here another night. | Don't leave me standing here another night. |
| **323 / 331** | Nobody looks at the stone and sees a woman. | They look at the stones. Nobody sees the woman. |
| **328 / 336** | The whole shell shook. My teeth rattled. (nothing shakes) | I felt it come up through the bands. My teeth rattled. |
| 917 / 925 | Only my face is free. / A fly in amber. | I can't move my arms. / There's a spine behind me. |
| 918 / 926 | Too close. / There's air at the hole. | It won't give. / Just breathe. |
| **919 / 927** | Still me inside. | It has my arms. Not me. |
| 920 / 928 | My voice sinks into it. | This hall swallows my voice. |
| **921 / 929** | Let me out before I'm stone. | Cut me loose before I'm stone. |
| 924 / 932 | No one sees the woman in the stone. | They see the stones. Not me. |

(Each row's second, stronger form is in the script.) The mode names (claustro, muffled) are mechanics and stay.

### 2. What she is doing, what hurts, what she is told: sentient/hollow/captive_mind.py (v1txt)

* `WORDS` 264-267 / 296-299: "panicking in the shell" -> "panicking in the bands"; "enduring the shell" -> "enduring the bands";
  "calling through the resin" -> "calling out to anyone"; "weeping in the resin" -> "weeping in the bands".
* **`PAINS["cocoon"]` 970 / 1384**: "the resin presses on every part of me" -> "the bands set hard round my arms and my shins".
* `P_DEVICE["cocoon"]` 1962 / 2587: "You are sealed upright inside a Lithic Cocoon ... only your face is free, through an oval
  opening" -> "You stand held before a Lithic Cocoon, a man-high back-shell of ribbed amber resin and chitin rooted to the floor
  behind you, its spine arching up over your head. Bands of its resin have set round your hips, your shins and your upper arms;
  your arms are crossed and held, your face and your front are free. The resin leaches the minerals out of your bones and grows
  crystals on its skin."

### 3. The kind's row: sentient/hollow/kspec/cocoon.py (v1txt)

* `describe` (line 6): "A shell of amber resin rooted by tendrils; ..." -> "A back-shell of amber resin and chitin rooted by
  tendrils, its spine arching up behind her head; bands of its resin hold her before it, leach minerals from her bones and grow
  geodes on its flanks and crown."
* **`touches` (line 23)**: now back 0.5, both upper arms 0.4, both thighs 0.4, neck 0.35 (pressure), abdomen 0.3 (cold). They must be
  what holds her: `l_upper_arm`, `r_upper_arm`, `l_shin`, `r_shin` pressure 0.4 and `abdomen` pressure 0.3.
  - no `neck`, no `thigh`: nothing is there. No `back` either: the shell's inner face stands well clear of her back.
  - the low hip band is `abdomen`, **never `pelvis`**: life/body.py marks the pelvis intimate, and a device never touches there.
  - a small mechanical effect to know about: alloc.py (trunk 861) takes a kind's strongest touch as how hard it handles her; without
    the back's 0.5 that is 0.4. If the balance suite minds, one of the four bands may carry 0.5 instead.

### 4. The panel's line and two comments

* web/js/hollow/devpanel.js:34 `DESC.cocoon` (v1txt): "Seals her in amber resin to the face. ..." -> "Holds her upright before a ribbed
  back-shell of amber resin, banded at the hips, the shins and the upper arms - her face and front free. The resin leaches minerals
  from her bones and grows crystal geodes on the shell over days."
* **web/js/hollow/poses.js:328** (comment): "sealed upright in resin, ..." -> "upright before the back-shell, its resin bands round her
  hips, shins and upper arms, arms crossed over the chest: only the head moves".
* **sentient/hollow/dev_basic.py:75** (docstring): "upright in its shell" -> "upright before its back-shell, held by its resin bands".

### 5. The two pictures (v1txt)

* web/js/icons.js:488-491 `I.cocoon` (an egg-shaped pod with a face opening) and web/js/textures.js:4287 the sigil `cocoon(sh)` (an
  ellipse ring with a small ellipse near its top). Draw the back-shell: a wide amber U with two pointed towers, a dark horn curving
  out from each, and a low flat middle; a spine up out of the middle, three pairs of ribs drooping from it to the towers, a fan
  of five to seven straight spikes at its top, WIDER than it is tall; short tendrils at the foot; two or three crystals on the flanks. The four bands may be short dashes reaching inward from
  the towers. No ellipse, no opening, no single upright shape between two rounded ones: keep the towers' tops pointed and the
  spikes a wide fan.

### 6. Dead code (v1txt)

* web/js/hollow/anchors.js:24-25 `COCOON` (the pod's lathe profile): nothing imports it any more.
* web/js/hollow/bmat.js:533-547 `RESIN_FRAG`, 1040-1043 `resinB` / `resinF`, and the `['resinF', 'mesh']` warm-up entry (1085): only the
  v1 cocoon drew with them. test_hollow_shaders counts programs: removing them lowers the count by one.

### 7. The v2 cocoon's controls and the design documents (wp21b, the docs closer)

* docs/factory-design/design/controls.md 4.4.3: line 2269 "sealed (cocoon)" -> "banded upright (cocoon)"; 2276 lamp words "sealed / scored" ->
  "set / scored"; 2287 "Score the shell" / "the shell scored round her" -> "Score the bands" / "the bands scored at her hips, shins and
  arms"; 2288 "Prise the shell open" / "Score the shell first." -> "Snap the bands" / "Score the bands first."; 2299 the log line "A shell
  cracked: {n} geodes" -> "Geodes cracked off the shell: {n}". The machine-readable copy has the same strings: controls.json 9525, 9540,
  9542, 9634, 9655.
* **docs/factory-design/design/client_arch.md:2221**: "the cocoon's face opening follows a stand-in's head point." -> "the cocoon's resin bands
  are fitted to the stand-in's boxes."
* docs/factory-build/kit/plan/kinds_all.json:6880 repeats "sealed (cocoon)". The prototypes, the ideas and the audits are history: leave them.
