# WP-09 doc delta (plan 4.6) - for the I-B closer

WP-09 edits no shared doc. Below, file by file: the anchor, the exact old text (whole lines, as `docs/` has them at
`factory` e814499; every old block checked with `grep -F` there) and the new text.

WP-08 (the server half, built at the same time) words some of the same lines in its own delta
(`runs/wp08/doc_delta.md`, its sections 1, 2, 4 and 5) and says that for the device models WP-09's words win. Where both
deltas replace the same old lines, apply ONE of them: for the `hold.k` row of the echo and the three model bullets, take
the text below (it describes what the browser draws); for the hard-rules bullet, the client file list and everything
server-side (snapshot `band`/`mark`, the effects list, the device kinds table), take WP-08's.

## docs/hollow.md

### 1. Anchor: "### `hold.k` kinds and poses" (row `echo`)

Old:
```
| `echo` | kneeling, head raised, mouth open when made to speak | as frame |
```
New:
```
| `echo` | seated upright on the low bone bench under the bell (its top `poses.ECHO_SEAT` = 0.2 m over her soles: her legs are solved so that the upper legs lie about level and the soles rest on the floor whatever her height), knees together, hands in her lap, head about level; a resonator plate rests at the side of her jaw (devices.js: never the throat, nothing at the mouth); her mouth moves only when she speaks (the talking modes), and an open-mouthed face is shown closed-mouthed. Never kneeling | as frame (the bench is the browser's; the server's body position is unchanged) |
```
(WP-08's row for `maw` - "standing still under the arch, arms a little out, trembling" - matches the browser; take it.)

### 2. Anchor: the device models list under "## Device tiles" (`* **memory** ...`, `* **maw** ...`, `* **echo** ...`)

Old:
```
* **memory** (Memory Loom): the chair is the anchor; above the head a halo of glass-fine needles (tether.js needles to the
  scalp), a lens ring before the eyes, and a cloud of light with floating images of what is being read (`img`).
```
New:
```
* **memory** (Memory Loom): the chair is the anchor, cupped from behind by a hand of bone whose fingers stay behind and
  beside her head; above the head a halo whose fine contact filaments rest on her hair (tether.js draws them; nothing
  pierces her), a lens ring before the eyes, and a cloud of light with floating images of what is being read (`img`).
```
Old:
```
* **maw** (Sorting Maw): an arch of fused ribs like a jaw over the anchor (3 wide, 4 high), feelers inside that sweep when
  `busy`, a throat of pale light.
* **echo** (Echo Cistern): a tall bell of dark glass over the kneeling captive, a ribbed probe at her throat.
```
New:
```
* **maw** (Sorting Maw): an arch of fused ribs like a jaw over the anchor (3 wide, 4 high), a throat of pale light, a tray
  of black chitin on a bone stalk at her right for what it took from her pockets (lit pale while it works), and a pale
  band of light passing up and down through the arch when `busy`. Nothing of it reaches for her: no feelers, no part
  within 0.3 m of her body; the band round her left wrist is hers to wear (the snapshot's `band`), not the arch's.
* **echo** (Echo Cistern): a tall bell of dark glass over a low bone bench; the captive sits upright on it, and a
  resonator plate on a jointed arm from the bell's crown rests at the side of her jaw, its membrane glowing faintly with
  the voice it takes (`on`); a ring of light rises through the glass while she is made to speak.
```

### 3. Anchor: "## The device panel" (the paragraph), after "An occupant whose device the vital floor has eased carries `"failing": <vital>`; the panel says so."

Old:
```
whose device the vital floor has eased carries `"failing": <vital>`; the panel says so. The panel closes beyond
```
New:
```
whose device the vital floor has eased carries `"failing": <vital>`; the panel says so. What she is doing is the
server's `words`; when her mode changes while the panel is open the browser words it itself from her snapshot's mode
(`hold.m`) - in the kind's own words for the echo, the Maw and the Memory Loom (`devpanel.js` `doingWords`: `KIND_WORDS`,
as `captive_mind.WORDS` has them, keyed by the mode the snapshot carries for each - the echo's rage arrives as
`struggle`), else plainly (`MODE_WORDS`). The Maw's state line names its phases: search, scan, band. The panel closes beyond
```

## docs/testing.md

### 4. Row `python tests/test_hollow_people.py [--no-browser]`

Old (part of the row):
```
the wheel walks in place, the maw trembles with the arms out, the echo kneels and speaks, the beam turns, the sling reclines), unknown kinds and modes harmless;
```
New:
```
the wheel walks in place, the maw trembles with the arms out, the echo sits upright on its low bench and speaks, the beam turns, the sling reclines), unknown kinds and modes harmless; the Echo Cistern seated, never kneeling - the soles on the floor, the knees well above it, the upper legs about level and resting on the bench's top, for women of 1.50, 1.67 and 1.92 m - the head about level, the mouth working only as she is made to speak and closed when she is silent, afraid, crying, surprised or on a hum; G9 (CLIENT 5.5) for the echo on holdPose itself: the 32 modes and unknown ones x struggle and sag 0 or 1 x 8 moments x three heights (3456 poses) inside the neutral envelope, always seated, the head never tipped back, talk only in the talking modes, never an open-mouthed face for any of face.js's expressions (read from its table), the figure never turned; a look target high above her or at her side neither lifts nor turns her head; devices.js round women posed by poses.js: for women of 1.50, 1.67 and 1.92 m in every mode her snapshot carries (from captive_mind: her own, talking, unconscious; the struggle and the despair also at their worst), the worst of twelve moments, the echo's resonator plate at the side of her jaw (in her head's frame), the plate and its arm clear of her mouth and throat, nothing of the cistern inside her head, its bench under her (its top under her thighs; in her own frame her hips over the slab, her shins clear of it); no solid part of the Sorting Maw within 0.3 m of her body (no feeler on her); nothing of the Memory Loom more than a graze inside her head (no needle, no finger: women of 1.50 and 1.67 m); the device panel says what she is doing in the echo, the Maw and the Memory Loom in the server's words (captive_mind.WORDS) for every mode of hers, looked up by the mode her snapshot carries;
```
(The time column stays: the suite runs in about 2-3 s without the browser part.)

## Not docs, but the closer's: `tests/data/words_allow.txt`

The `[pending]` entry
```
# web/js/hollow/devpanel.js - WP-09 (audit A2: the Maw's DESC)
web/js/hollow/devpanel.js | strips | intake: it strips what a
```
matches nothing any more (the words suite reports it as stale, a note): remove both lines.
