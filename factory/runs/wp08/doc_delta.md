# WP-08 doc delta (plan 4.6) - for the I-C closer

WP-08 edits no shared doc. Below, file by file: the anchor (the heading or table the text sits under), the exact old
text (whole lines, in a fenced block, as `docs/` has them at `factory` e814499 - `docs/hollow.md`, `docs/testing.md`,
`docs/npc-mind.md` and `docs/client.md` are unchanged there since 2ace123) and the new text. A later package may have
moved the lines, never the words. Every old block was checked with `grep -F` against those files.

A last section lists the player-facing strings and the message fields the server now sends, for WP-09 (the client half
of the same fixes, built at the same time) to match.

## docs/hollow.md

### 1. Anchor: "## Hard rules (tested)" (the bullet list near the top)

Old:
```
* Device poses are fixed and neutral: supine with the arms at the sides, upright with the wrists at the sides, seated,
  curled on the side, kneeling. Alien-placed NPC Display Stands go through the stand's own cleaned settings and envelope.
```
New:
```
* Device poses are fixed and neutral: supine with the arms at the sides, upright with the wrists at the sides, seated
  (the Echo Cistern's captive upright on a low bone seat, hands in her lap, head level), curled on the side - never
  kneeling. Alien-placed NPC Display Stands go through the stand's own cleaned settings and envelope, and a stand holding
  one of the hive's captives (in its gallery, in its extent or anywhere else) keeps her pose in the gallery's neutral
  envelope whoever sets it: the player's panel there moves only the field's look, and Release ("The device kinds", the
  gallery). Every other stand, empty or with anyone else in it, is the owner's Display Stand as it always was.
* **Adults only, everywhere a hive touches.** Nobody under eighteen is put in a device or taken (`target_ok`), and the
  town watch sends nobody under eighteen into a hive: no rescue at a device anywhere, and no search, fight or errand
  within a hive's reach or `hooks.MINOR_PAD` (24 m) past it (`hooks.minor_add`); sheltering, running away, hurrying home
  and a cry go on anywhere, and a young kin's search goes on in town and on the roads. A Display Stand in a hive's
  extent or gallery (whoever is in it) or holding one of its captives is never a youth's rescue target nor a curious
  youth's closer look.
* **No mark on her skin.** The Sorting Maw closes a removable band round her left wrist (`med.band`): it burns nothing,
  marks nothing and hurts nothing. A glyph from an older save glows while she is the hive's and is gone at most three
  game days after her release; an old "scar" reads as faded. The Memory Loom's filaments rest on her hair: no needle, no
  nosebleed, no headache, and the names it takes come back within days.
```

### 2. Anchor: the client file list ("Browser, `web/js/hollow/`: ...", under "## Files")

Old:
```
crown cables, memory needles on the generalised chain), `fx.js` (effects and sounds).
```
New:
```
crown cables, the memory halo's filaments on the generalised chain), `fx.js` (effects and sounds).
```
(WP-09 draws the filaments; if its own delta words tether.js differently, its words win.)

### 3. Anchor: "## NPC snapshot fields (`ents`, type `npc`)" (the table's row after `crown`)

Old:
```
| `mark` | the hive mark on the back of her left hand: 1 glowing (held), 2 a scar (after) |
```
New:
```
| `band` | 1: the hive's band round her left wrist (the Sorting Maw closes it: `med.band`); sent only while she is the hive's (`dev_maw.band_on`) - it comes off with her release |
| `mark` | 1: a glyph from an older save on the back of her left hand while it still glows - while she is the hive's, and at most three game days after her release (`dev_cradle.mark_glows`); never a scar: 2 is never sent |
```

### 4. Anchor: "### `hold.k` kinds and poses" (rows `maw`, `echo`)

Old:
```
| `maw` | standing rigid, arms a little out, trembling | as frame |
| `echo` | kneeling, head raised, mouth open when made to speak | as frame |
```
New:
```
| `maw` | standing still under the arch, arms a little out, trembling | as frame |
| `echo` | seated upright on a low bone seat under the bell, hands in her lap or on her knees, head level; a resonator plate at the side of her jaw (never the throat, nothing at the mouth); the mouth moves only when she speaks | as frame (the seat is the client's; the server's body position is unchanged) |
```

### 5. Anchor: "## Device tiles (`{"type": "hdev"}` on the anchor block)" (the models list: `* **memory**`, `* **maw**`, `* **echo**`)

Old:
```
* **memory** (Memory Loom): the chair is the anchor; above the head a halo of glass-fine needles (tether.js needles to the
  scalp), a lens ring before the eyes, and a cloud of light with floating images of what is being read (`img`).
```
New:
```
* **memory** (Memory Loom): the chair is the anchor; above the head a halo of fine contact filaments resting on her hair
  (nothing pierces her), a lens ring before the eyes, and a cloud of light with floating images of what is being read
  (`img`).
```
Old:
```
* **maw** (Sorting Maw): an arch of fused ribs like a jaw over the anchor (3 wide, 4 high), feelers inside that sweep when
  `busy`, a throat of pale light.
* **echo** (Echo Cistern): a tall bell of dark glass over the kneeling captive, a ribbed probe at her throat.
```
New:
```
* **maw** (Sorting Maw): an arch of fused ribs like a jaw over the anchor (3 wide, 4 high) whose ribs close round her
  when `busy` (nothing reaches over her body), a tray at its side for what it took from her pockets, a pale light that
  scans her, and the band it closes round her left wrist.
* **echo** (Echo Cistern): a tall bell of dark glass over the captive seated upright on a low bone seat, a resonator
  plate resting at the side of her jaw.
```
(The models are WP-09's; where its delta words them differently, its words win.)

### 6. Anchor: "## Effects (`{"t": "fx", "kind": ...}`)" (the paragraph of `hollow_*` kinds)

Old:
```
`hollow_stun {id, by}` (a neural lash), `hollow_mark {id}` (the hive mark burned in at the Maw), `hollow_chord {pos, n, broken}`,
```
New:
```
`hollow_stun {id, by}` (a neural lash), `hollow_mark {id}` (a painless glyph set on her hand where no Sorting Maw stands to band her), `hollow_chord {pos, n, broken}`,
```
Old:
```
(let out), `hollow_gulp {pos}` (the gullet swallows an item), `hollow_maw {pos}` (the Maw's feelers sweep),
`hollow_bleed {id}` (a nosebleed after the Memory Loom), `hollow_tether {id, by}` (a tow tether clamps on),
```
New:
```
(let out), `hollow_gulp {pos}` (the gullet swallows an item), `hollow_maw {pos, id}` (the Maw's ribs close round her: the
search, the scan; with `band`: its band closes on her left wrist; with `twitch`: its ribs twitch at the player),
`hollow_tether {id, by}` (a tow tether clamps on),
```
(`hollow_bleed` is no longer sent: the Memory Loom leaves no nosebleed.)

### 7. Anchor: "### The hive's people (index flag `ax`)" (the escaped captive: "An escaped captive (loose and more than `ESCAPED_R` ...")

Old:
```
hive, or freed into a capsule) loses `ax` and `taken` and becomes an ordinary person again (`was_taken`, the scar).
```
New:
```
hive, or freed into a capsule) loses `ax` and `taken` and becomes an ordinary person again (`was_taken`; the hive's band
is off her wrist, and a glyph from an older save is gone at most three game days after `was_taken.back` - never a scar).
```

### 8. Anchor: "### The device framework (devices.py)" (the paragraph on `Devices.put`)

Old:
```
strip her (an Eat's food goes back in her pocket first), set `n.d["ahold"]` and `dev["occ"]`, mirror the index,
```
New:
```
empty her pockets (an Eat's food goes back in her pocket first), set `n.d["ahold"]` and `dev["occ"]`, mirror the index,
```
(This is the `[pending]` entry `docs/hollow.md | strip her | strip her (an Eat's food` of `tests/data/words_allow.txt`:
remove that entry with this change.)

### 9. Anchor: "### The device framework (devices.py)" (the `med` paragraph: "`med` (a captive's lasting body state ...")

Old:
```
`Body.bone` makes fractures likelier), `hush` (conditioning), `strain`, `hoarse`, `memgap`, `mark`, `voice`.
```
New:
```
`Body.bone` makes fractures likelier), `hush` (conditioning), `strain`, `hoarse`, `memgap` (the names the Memory Loom
took: each back within one to three game days, never past five - `dev_memory.gaps_now` reads the ones still missing),
`band` (the hive's band on her wrist, `dev_maw.band_of`, also in `taken["band"]`; on while she is the hive's:
`dev_maw.band_on`), `mark` (a glyph from an older save: `dev_cradle.mark_glows`; an old `"scar"` reads as faded),
`voice`.
```

### 10. Anchor: "### The safety layer (devices.py)" (the soft mark) and "**Failing.**"

Old:
```
her stand, the Maw lets her through unmarked; the default does nothing to her), the panel shows her `failing`, and the
```
New:
```
her stand, the Maw lets her through at once; the default does nothing to her), the panel shows her `failing`, and the
```
Old:
```
Maw, whose ease lets her through unmarked to recovery). The crown walks her to no machine
```
New:
```
Maw, whose ease lets her through at once to recovery). The crown walks her to no machine
```

### 11. Anchor: "### The castes' minds (alien_mind.py, alien_actions.py, alien_lines.py)" (the Keepers' candidates: "... loose stock in sight in the hive or within 20 of it ...")

Old:
```
blocks (1.2); loose stock in sight in the hive or within 20 of it (1.4 + 0.4 tend) - the hive's mark on her hand tells
```
New:
```
blocks (1.2); loose stock in sight in the hive or within 20 of it (1.4 + 0.4 tend) - the hive's book of her (its band) tells
```
(`taken["mark"]`, which the Keepers read, is the hive's note that it can find her - set with the band; nothing on her
skin.)

### 12. Anchor: "### Hooks into the rest of the game (hooks.py)" (npcs.py: the snapshots list; the brain.py sentence)

Old:
```
`cloak`, `hold`, `lead`, `crown`, `mark`); names (a true form's designation); `wont_stop_for_player`; `has_key` (a
```
New:
```
`cloak`, `hold`, `lead`, `crown`, `band`, `mark`); names (a true form's designation); `wont_stop_for_player`; `has_key` (a
```
Old:
```
the tethered, the crowned and every alien get only their own candidates) and `hooks.human` (the town watch's candidates,
a captive's in a pen); `switch` gated by `hooks.switch_ok`. situation.py: a locked cage in a hive is blamed on the hive,
```
New:
```
the tethered, the crowned and every alien get only their own candidates) and `hooks.human` (the town watch's candidates,
a captive's in a pen; for someone under eighteen the watch's go through `hooks.minor_add` - a rescue at a device never,
nothing whose place - its `pos`, a search's last-seen place, where the one it is about is now - lies within a hive's
reach and `MINOR_PAD` past it (`hooks.hive_near`); sheltering, running away, hurrying home and a cry anywhere);
`switch` gated by `hooks.switch_ok`. situation.py: a locked cage in a hive is blamed on the hive,
```

### 13. Anchor: "### The device kinds (dev_*.py)" (the table's rows `memory`, `maw`, `echo`)

Old (the memory row's tail - the row is one line; replace this part of it):
```
`taken["read"]`; afterwards memory gaps, a headache, a nosebleed, dazed (`ah["dazed"]`); `taken_home`, `taken_map`, `taken_kin`, `taken_face`, `shield`, `read` |
```
New:
```
`taken["read"]`; afterwards memory gaps (each name back within one to three game days, never past five: `gaps_now`) and a moment's daze (`ah["dazed"]`) - its filaments rest on her hair: no needle, no nosebleed, no headache; `taken_home`, `taken_map`, `taken_kin`, `taken_face`, `shield`, `read` |
```
Old:
```
| maw | `dev_maw.intake(H, hive, dev, n, by)`: strip and scan at 2 s, the mark at 4 s (left hand), through at 6 s to her first station (or out with an order for a pen); the player under the arch: the feelers twitch; `feelers`, `mark`, `through` |
```
New:
```
| maw | `dev_maw.intake(H, hive, dev, n, by)`: search / scan / band - her pockets emptied into its tray ("What it took from her pockets"; a Keeper's hands empty them, her clothes stay hers) and the scan at 2 s, a removable band of black chitin closed round her left wrist at 4 s (`med.band`, `taken.band`: `dev_maw.band_record`; painless - it touches her hands only, at 0.2 or less; a glyph from an older save gives way to it), through at 6 s to her first station (or out with an order for a pen); out of the world the same band on her record; the player under the arch: its ribs twitch; `search`, `band`, `through` |
```
Old (the echo row's head):
```
| echo | a forced line every 30 s (her kin's names); her voice kept after a game hour (slower while `ah["silence"]`): `med.voice`, `taken["voice"]`, every lure profile of her kin `voice: true`; `speak`, `silence`, `voice` |
```
New:
```
| echo | seated upright under the bell, a resonator plate at the side of her jaw (its only touch: head pressure 0.1); a forced line every 30 s (her kin's names); her voice kept after a game hour (slower while `ah["silence"]`): `med.voice`, `taken["voice"]`, every lure profile of her kin `voice: true`; `speak`, `silence`, `voice` |
```

### 14. Anchor: "### The device kinds (dev_*.py)" (the gallery paragraph under the table: "The gallery (gallery.py): the hive's NPC Display Stands ...")

Old:
```
stage `gallery` (not counted against the hive's device capacity).
```
New:
```
stage `gallery` (not counted against the hive's device capacity). The Hollow's captives on Display Stands (sim/display.py
`hive_of`; audit E2; decisions: "Display Stand with a Hollow captive"): a stand holding one of the Hollow's captives
(`taken`) - in a hive's gallery, inside its extent or anywhere else - is the hive's study while she is theirs. There
the player's panel - settings, presets, reset - moves only the field's look (`display_cfg.FIELD_KEYS`: color, field,
glow, veil, pulse, sparks, hum, scan, light) and Release; the Motion and Restraint keys are refused with a word why ("The
hive keeps her pose: ...") and the panel is sent the stand's settings as they are held (its `display_open` and
`display_state` carry `hive: {why, keys, env}`). Whoever sets them - a Wright's `study`, an older save's tile, or nobody
(a stand that becomes the hive's while she is held there, looked at every second) - the pose stays in the gallery's
neutral envelope (`display_cfg.hive_clamp`: arm <= 0.2, leg <= 0.08, hip 0-8, tilt 0, slack >= 0.5, no waist band:
upright, arms low, legs together, the cuffs never tight, no strain) and her body follows. Nobody under eighteen is sent
to such a stand, nor to any stand in a hive's extent or gallery whoever is in it (`hive_place`, `minors_barred`: no
rescue, no curious closer look). Every other stand - empty, or with anyone else in it, wherever it stands - is the
owner's Display Stand as it always was.
```

### 15. Anchor: "### The captive's mind (captive_mind.py)"

Old:
```
leads; the device's events (`gem`, `faint`, `wake`, `taken_home`, `mark`, `pulse`...) force their modes. `rt["mode"]` is the
```
New:
```
leads; the device's events (`gem`, `faint`, `wake`, `taken_home`, `band`, `pulse`...) force their modes. `rt["mode"]` is the
```
Old:
```
`hollow`. One voice: a device that speaks for her (the Echo Cistern's probe) says its line and calls
```
New:
```
`hollow`. One voice: a device that speaks for her (the Echo Cistern's plate) says its line and calls
```
(Persona text, for reference: the Echo's is "You sit upright on a low bone seat under the Echo Cistern, a tall bell of
dark glass; a cold resonator plate rests at the side of your jaw. ..."; the Maw's "You stand still inside the Sorting
Maw, an arch of fused ribs like a jaw: what was in your pockets goes into its tray, a pale light passes over you, and a
band of black chitin closes round your left wrist - the hive's tally of you."; the Memory Loom's "a halo of fine contact
filaments resting on your hair"; released, she is never told of a scar - a glyph that still glows is "fading, and will
soon be gone".)

## docs/npc-mind.md

### 16. Anchor: "## The NPC Display Stand" (the bullet "**The pose envelope**")

After the bullet that ends:
```
  setting, preset, junk message or struggle asks for.
```
add the bullet:
```
* **The Hollow's captives** (docs/hollow.md, the gallery): a stand holding one of the Hollow's captives, wherever it
  stands, is the hive's study while she is theirs - the player's settings, presets and reset move only the field's look
  (`display_cfg.FIELD_KEYS`) and Release; the pose is kept in the gallery's neutral envelope (`display_cfg.hive_clamp`)
  whoever sets it. Nobody under eighteen is sent there, nor to any stand in a hive's extent or gallery, to rescue or to
  look. Every other stand - empty, or with anyone else in it, wherever it stands - is as above.
```

## docs/client.md

### 17. Anchor: "## The NPC Display Stand" (the bullet "**The panel**")

Old:
```
  when the stand goes or when you die; closing sends `display_close`.
```
New:
```
  when the stand goes or when you die; closing sends `display_close`. At a stand holding one of the Hollow's captives
  `display_open` and `display_state` carry `hive: {why, keys, env}` (the keys the player may still set - the field's
  look - and the envelope the pose is kept in); the server refuses the rest with a notice and sends the settings as
  held, so the sliders go back to them.
```

## docs/testing.md

### 18. Row `python tests/test_hollow.py [seed]`

After `a death frees the device;` add:
`the Sorting Maw end to end - her pockets emptied, a band round her left wrist (med.band, taken.band), never a mark, no pain; the snapshot's band 1 while she is the hive's, off with her release; an older save's glyph (mark 1) glows while she is theirs and at most three game days after her release, a "scar" reads as faded at once - in the snapshot and the F6 inspector, an old record's "scar" built in the test too; adults only: the town watch's candidates for someone of 17.9 - a rescue at a device, a search or an errand inside the hive's reach or the margin past it - are never offered (a search in town, home before the curfew and shelter are), a grown-up's all are;`
Time: `~50 s` -> `~65 s`.

### 19. Row `python tests/test_hollow_lines.py`

After `every line short enough for a speech bubble;` add:
`no childbirth in any of its phrasings (BIRTH: phrases, never "bore" or "labour" alone - the patterns proved on samples both ways); no form of "strip" in anything said or thought; the v1 kinds as the boundaries left them - the Maw's lines (maw_search, maw_band, maw_through) without feelers, fingers, tickling, "get them off", burning, branding or marking, the Echo's without a kneel, a probe or the throat, the Memory Loom's without needles, a nose, bleeding or blood; no captive speaks of a brand, a scar or the hive's mark on her;`

### 20. Row `python tests/test_hollow_captive_mind.py [--no-world] [seed]`

After `(not again at once, never for someone they never held);` add:
`the v1 kinds as the boundaries left them - the Echo seats her upright with a resonator plate at her jaw (no kneel, probe or throat), the Maw empties her pockets and bands her wrist (its band event forces her terror and is remembered once, as a band), the Memory Loom's filaments rest on her hair (no needles in what she is told, feels or remembers) and its gaps are bounded (only the names still missing count); a glyph from an older save glows while she is the hive's and fades within three game days of her release, a "scar" reads as faded and she is never told of a scar;`

### 21. Row `python tests/test_hollow_work_devices.py [seed] [--unit]`

Old (part of the row):
```
marking her read, gaps, a headache and a 30 ml nosebleed - in the world and out of it - and slower against her shield;
```
New:
```
marking her read and gaps that come back within days (bounded) - its filaments on her hair, no needle, no nosebleed, no head-pain spike - in the world and out of it, and slower against her shield; the Sorting Maw's search, scan and band (a removable band round her left wrist in her record, the hive's book and the index - never a mark, no pain, no fx hollow_mark; an older save's glyph gives way to it; the band off with her release; a glyph fading within three game days of release, a "scar" read as faded), in the world and out of it;
```
Old (part of the row):
```
a captive walked through the Sorting Maw (stripped, marked, on to her first station in six to eight seconds or so)
```
New:
```
a captive walked through the Sorting Maw (her pockets emptied, banded - no mark, no pain - on to her first station in six to eight seconds or so)
```

### 22. Row `python tests/test_display_stand.py [...]`

After `the background; save and reload.` (the server part) add:
`The Hollow's stands: one holding a Hollow captive - in a hive's gallery, inside its extent or anywhere else - is the hive's study - the player's settings, presets and reset move the field's look only (Motion and Restraint refused with a word why, the panel sent the clamp), Release still frees her; whoever sets them (a Wright, an older tile, nobody: a stand that becomes the hive's while she is held) the pose stays in the gallery's neutral envelope and her body follows (no strain); no youth is a rescuer or a curious onlooker there, nor at any stand inside a hive's extent; a stand inside a hive's extent or in its gallery with someone of the player's own in it, and the owner's own stand, take every setting as before.`

## For WP-09 (the client half): what the server now says and sends

Player-facing strings (server, `sentient/hollow/dev_basic.py`; the device panel shows `describe`):
* Echo Cistern: "A bell of dark glass over a woman seated upright on a low bone seat; a resonator plate rests at the side
  of her jaw: it makes her speak, and keeps her voice." (free: "Lift the bell")
* Sorting Maw: "An arch of fused ribs like a jaw: what is in her pockets goes into its tray, a pale light scans her, and a
  band of black chitin closes round her left wrist - the hive's tally of her." (free: "Pull her out")
* Memory Loom: "A reclined chair of bone under a halo of fine contact filaments resting on her hair: it reads out what
  she knows - her town, her roads, her people." (free: "Lift the halo")
* The Maw's phases: `dev_maw.PHASES = ("search", "scan", "band")`; its tray: `dev_maw.TRAY = "What it took from her
  pockets"`; the hive log: "<name> was banded and sent to <device>." / "<name> was banded; no station was free for her."
* Mode words (`captive_mind.WORDS`, the device panel's "mode" line on the server side): memory - "shielding her home from
  the filaments", "panicking under the filaments", "begging it to stop", "reliving what it reads", "drifting, emptied",
  "weeping under the halo"; echo - "made to speak", "holding her voice back", "raging at the bell", "weeping under the
  bell" (unchanged); the Maw's events for her mind: `search`, `band`, `through` (no `feelers`, no `mark`).
* The Display Stand holding one of the Hollow's captives: the notice "The hive keeps her pose: here only the field's
  light, colour and sound answer you - and Release."

Fields and effects:
* Snapshot: `band: 1` (new) while the hive's band is on her wrist (left wrist; it comes off with her release); `mark: 1`
  only while a glyph glows (an older save's); `mark: 2` is never sent any more - the client should draw no scar.
* fx `hollow_maw {pos, id}` (the ribs close round her: the search, then the scan), `hollow_maw {pos, id, band: true}`
  (the band closes on her left wrist), `hollow_maw {pos, twitch: true}` (the ribs twitch at the player).
* fx `hollow_mark` is no longer sent by the Maw (it bands); only the Keepers' fallback where no Maw stands
  (`alien_actions.py`, outside WP-08) still sends it - a painless glyph. fx `hollow_bleed` is never sent.
* Display Stand: `display_open` / `display_state` of a stand holding one of the Hollow's captives carry `hive: {why:
  "gallery"|"hive"|"taken" (where she is held), keys: [the 9 field keys], env: {arm: [0, 0.2], leg: [0, 0.08], hip: [0,
  8], tilt: [0, 0], slack: [0.5, 1]}}`; an empty stand, or anyone else's, never carries it.
