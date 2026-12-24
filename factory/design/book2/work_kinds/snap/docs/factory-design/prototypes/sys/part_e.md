---------------------------------------------------------------------------------------------------------------------

## 5. The panel's look

The game's own windows are "dark enamel bound in brass" (`util.panel`, `style.css`): the player's world. A Hollow device's
panel is the hive's instrument, read by a human hand: the same window behaviour (docked right, `ui.open`, Escape,
`uiMode`), a different skin - `#hdev-panel.hv2` - in the H. R. Giger register the factory is built in: black chitin, bone,
ribbing and vertebrae, glossy only in its glass. CLIENT builds it (`panel2.js` and its stylesheet);
this section is the brief CLIENT renders to, and the tests' DOM contract (6.3).

### 5.1 The visual language

* **The frame.** Near-black chitin (`--hv-chitin #070a08`, `--hv-chitin2 #0e1511`) with a faint green-black radial depth;
  a 2 px border with an inner bevel; down the left and right edges a column of ribs (`repeating-linear-gradient`, 4 px
  ribs every 9 px, `#1a2620` on `#0b100d`); at the four corners a vertebral knuckle (a bone nub, `--hv-bone #d9cfb6` at 20 %)
  instead of the brass rivets. The title band is a spine: a repeating vertebra pattern (an inline SVG data URI) under the
  title text.
* **Palette.** Bone `#d9cfb6` (text), dim bone `#8f8670` (labels), hive green `#5dff8a` (`HGREEN`, the glyphs and live
  lines), dim green `#2b7a46`, amber `#ffb347`, red `#ff5a48`, lavender `#b388ff` (hush, sedation), ink `#030605`. Tones:
  ok `#79e07a`, warn `#ffd166`, bad `#ffa94d`, critical `#ff5a48` - always with a word. The factory's vein colours for
  schematics: haem red `#c0303a`, plasma gold `#e8c070`, silk pink-gold `#f0b8a0`, ichor green `#7affb0`, heat ember
  `#ff8a3a`, sap amber `#ffc040`, pneuma clear `#d8f0ff`, optic black-green `#1e4a32`, nerve pale `#e8f0ff`, power
  `#80ffb0`, torque bone `#d9cfb6`, calm lavender `#c8b8ff`.
* **Type.** Labels in the game's `--head` face, section titles uppercase with 1.6 px tracking; values in `--mono`; a glyph
  line (SVG, the strokes of 2.13, stroke 1.4 px, hive green at 75 %) above each section title, the device's name and each
  log entry, its translation under it in bone at 85 % size. Never a glyph without its translation.
* **Material cues.** Gauge faces are membranes (a translucent radial gradient over chitin); bars are tendons (a fibrous
  diagonal texture); buttons are bone keys; schematic nodes are bone discs and edges are veins.

### 5.2 Layout and scaling

* **Size.** 420 px wide by default, docked right (`right: 16px; top: 72px`), `max-height: calc(100vh - 96px)`; a drag
  handle on the left edge resizes it from 360 to 720 px (remembered in `localStorage` per kind); from 600 px a tab lays out
  in two columns (Held: the focused woman left, the slot map and her care right; Machine: gauges left, schematics right).
* **Regions.** The header (sticky, at most 150 px: title, glyphs, two lamps, the header gauge at 84 px, the who-line);
  the tab bar (a row of vertebra tabs, icon and label; Held, Machine, Hive, Tamper, Looks, Find); the tab body (scrolls);
  the result line (one line above the foot, `aria-live`); the foot (Close; Compact).
* **Density.** At most 16 widgets visible in a tab; sections fold (remembered per kind); lists show at most 12 rows, then
  "and N more"; logs show 6 entries, a click shows 16. **Compact** (a header toggle, remembered per kind): gauges 56 px,
  meters 6 px, the vitals block in one row of seven, logs 3 lines.
* **Many places.** A multi-place kind shows one woman at a time: the slot map (at most 72 px tall: a ring of 6, a row, a
  tier of 10, a series chain of 8, two rows of 4) above her pane; the tile of each place carries her name, a tone dot and
  the kind's one or two key numbers; empty places dim. Ten niches or eight cells never mean ten vitals blocks.
* **Scaling across 47 kinds.** The same five tabs everywhere, the same header, the same positions for release (the end of
  Held) and sabotage (Tamper): a player who learned one panel can work any. A kind's own widgets fill those regions.

### 5.3 Widget looks

| widget | look | interaction |
|---|---|---|
| gauge | a rib arc of 220 deg made of 24 ribs; ribs up to the value lit in its band's tone; marks as bone knuckles with a tiny label; the value, unit and band word in the hub; a second needle thinner; a ghost needle (40 % bone) at the previewed value while a dial is dragged | none |
| meter | a tendon bar 10 px high with a fibrous fill in its tone; marks as notches; value and word right | none |
| vitals | a grid: a small glyph, the label, the value (mono), the band word in its tone; blood pressure as `112/76`; a "Failing: blood loss" banner in amber across the top when the vital floor has eased her | none |
| spark | an SVG polyline on dark glass with a faint scanline grid; the newest value dotted; marks dashed | hover: the value at a sample |
| wave | a trace sweeping left to right (a sweep line erasing ahead of it), constant brightness, at most 30 fps while the tab is visible | none |
| curve | axes in dim bone, the curve in green, a now-line in bone, the peak or marks labelled | none |
| flow / map | bone discs and vein edges; an edge's thickness and opacity follow its value (toward the target at 0.2 a frame); tokens (capsules, sparks) glide along edges | hover or arrows: a token's label |
| log | rows: game time; the glyph line; the translation; a tone vein on the left | click: show all 16 |
| dial | a vertical spine track with a vertebra slider; the allowed sweep (from the current value to the limit) lit green, the rest hatched; a notch at the hive's setting; the floor or cap as a red or amber pin; the value and unit over it; dragging past the current value stops with a visible "clunk" (the slider bumps) and the tip "It turns only down." | pointer drag, arrows (5.5); sends on release (like the Stand's sliders: preview at once, one message per release, `final`) |
| button | a bone key (rounded, bone gradient, a dark icon, the label); class rims: care green, release amber, sabotage red-violet, loot bone; disabled: dimmed with the why under it (wave 0's `.hdp-why`) | `confirm: arm` - the label asks again ("Open the bands?") for 3 s; `hold` - a ring fills round the key for `hold` s |
| toggle | a latch: a bone lever that drops into its catch; once latched, dim, with "The hive must reset it." | one click |
| seq | a vertical chain of vertebrae joined by a spine line; each: its number in a numeral glyph, its label, its state (locked: dim, the why; ready: lit green, its key; run: amber with a progress gauge; done: bone with a check) | only ready steps respond |
| lock | match: three concentric glyph rings around the composite clue; order: bone toggles under the pulsing clue strip; timing: one ring breathing (0.78 +- 0.22) with a Catch key; pins: an 18-pin grid; align: two arcs with a glowing target line | rings turn by click/arrows; Submit sends once; a wrong answer shakes the rings (3 px, 0.3 s) and shows the tries left |
| find | an engraved slot (the query), a three-way switch (Name, Town, Kin of), rows with a tone dot, the place, "seen N min ago" and the row's keys (Mark, and the kind's row verbs) | Enter searches; arrows move; M marks |
| tray | rows: an item sprite (`items.py`'s), name, count, a Take key | |
| face / bones | line drawings in green on glass: the face's regions lit by activity; the bones of the limbs and the skull, breaks bright with knit progress, wounds dark - never a body outline, never a torso | none |

### 5.4 Motion and the light rule

Everything the panel animates keeps the game's photosensitivity rule (`devices.js` header, `display_pose.js`): no flash, no
strobe; any brightness moves toward its target at most 0.2 a frame; pulses (the timing lock's ring, the order lock's clue,
a running step) are at most 2 Hz and +-22 % (`0.78 + 0.22 sin`); a failing device's lamp falters with
`DP.flickerAt(t, seed)` (never a random value per frame); a waveform is a moving trace of constant brightness, not a
blinking light. The tests (6.3) measure it as they measure the devices: no element's opacity or filter brightness changes
by more than 0.25 between two 60 Hz frames.

### 5.5 Keyboard and accessibility

| key | where | does |
|---|---|---|
| Tab / Shift+Tab | anywhere | through the controls in reading order: header, tab bar, tab body, foot |
| `[` / `]` | anywhere | previous / next tab |
| `1`-`9`, `0` | a multi-place kind | focus place 1-10 |
| Left / Down (Right / Up for an up dial) | a dial | one step in its safe direction; the other two arrows do nothing (and say so in the tip) |
| PageDown (PageUp) | a dial | five steps in its safe direction |
| Home | a dial | to its limit (floor or cap) - previewed; Enter or leaving the dial sends it |
| Enter / Space | a button, a toggle, a ready step | press; an `arm` button needs a second press within 3 s; a `hold` button is held down for its time (keydown starts, keyup ends; early keyup cancels) |
| Left / Right, Up / Down, Enter | a lock | choose a ring or toggle, turn it, submit; order locks also take `1`-`4` in order |
| `/` or Ctrl+F | a panel with Find | focus the query; Enter searches; Up / Down move through rows; M marks the row on the map |
| Escape | anywhere | cancels a hold in progress first; otherwise closes the panel (as `ui.js` does) |

Every key the panel uses is handled with `stopPropagation` so the game never also acts on it (the player cannot move while
the window is open anyway: `input.uiMode`). ARIA: `role="tablist"`, `tab`, `tabpanel`; dials are `role="slider"` with
`aria-valuemin` / `max` / `now` / `valuetext` (the value with its unit and "turns only down"); gauges and meters
`role="meter"`; the result line `aria-live="polite"`; every glyph line `aria-hidden` (its translation is the text);
every control has a label or `title`; colour never carries state alone.

### 5.6 Sound

Quiet UI sounds through `audio.js` at the player's interface volume (none in Node): a dry bone click on a key, a rising
low hum while holding (cut off on release), a soft "clunk" when a one-way dial meets its stop, a clack for a wrong lock,
a low thrum when a step completes, a short rising tone when a find returns rows. A hold that the world can hear (2.8) is
the device's sound, from the server's fx, not the UI's.

