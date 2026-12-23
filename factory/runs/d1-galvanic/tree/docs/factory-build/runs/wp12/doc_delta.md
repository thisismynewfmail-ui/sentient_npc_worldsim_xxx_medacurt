# WP-12 doc delta (plan 4.6) - for the I-B closer

Three targets. Old text is quoted exactly as it stands on `factory` at feec39f; the new text replaces it (or is added
after the anchor where marked "add after").

## 1. docs/hollow.md - section "## The device panel" (line ~192)

Add after the section's last paragraph (the one ending "for their custom entries."):

```
**Panel v2 in the browser** (`web/js/hollow/devpanel.js` + `widgets.js`; CONTROLS 2, 5 and 6.3; integration P-3). A
spec with `"pv": 2` (CONTROLS 2.3: `sig`, `head`, `tabs`, `cos`, `cfg`, `presets`, `vals`, `rt`, `v`, `refresh`) is drawn
by the v2 renderer: the hive's instrument in black chitin and bone - a header (the device's name in the Hollow's glyphs
with its translation, its state and the deck's power as lamps, its own gauge, who is held, for how long and doing what,
and "Failing: <vital>" when the vital floor has eased her), the tabs Held, Machine, Hive, Tamper, Looks and Find, a result
line and a foot (Compact, Close); a drag handle on its left edge widens it from 360 to 720 px (from 600 px a tab lays out
in two columns), kept per kind with the fold of each section and Compact. It is built once per `sig` and updated in
place: `hdev_live {pos, sig, v, rt, focus, tab, vals}` sets the widgets whose values changed (a place's own only when they
are for the place in focus), an `hdev_open` with the same `sig` changes values only, and a new `sig` rebuilds what changed
- a widget whose structure is unchanged stays as it was, and the tab, the place in focus, the scroll, a dial being
dragged, an armed key and a hold in progress are kept. The browser sends `hdev_act {pos, a, slot, arg, ph, rid}` (`slot`
null for a device's own verb or dial, the place in focus for a place's; `ph` "tap", or "down" then "up" for a hold, "cancel"
with Escape), and shows every `hdev_result {rid, code, text, need?}` on the result line; a control greys until its answer
(at most 2 s: "No answer.") and sends nothing more meanwhile - a double press acts once (a hold's up or cancel always
goes). Dials are one-way spines: they move only through their safe sweep - the other way the
slider bumps and the tip says "It turns only down." - preview the load on her, the header gauge's ghost needle and the
projection (`panel_math.proj`) while dragged, and send `{a: "dial", arg: [p, value]}` once, on release (or Enter). Holds
fill a ring round the key on the browser's clock; arm keys ask again for 3 s ("Open the bands?"). Sequences show each step
(done, under way, ready, or locked with its why) and only a ready step can be pressed. The five glyph locks (match: three
rings round the composite cut into the device; order: toggles under a strip that lights their glyphs in turn; timing: a
ring breathing on the server's time, caught as it dims; pins: the drum's grid over the hive's call; align: two rings
lined up with glowing marks) are turned without a message and send their answer once; a wrong answer shakes the lock and
counts a try (three: it will not turn for 30 s). A tray row can be taken unless it says `en: false` (CONTROLS 2.4's row
is `{i, k, label, n, note}`), with its item's sprite; a gauge draws its live marks (`{v, m}`). The census (`hdev_find {pos,
q, by, page, rid}` -> `hdev_found`) lists rows with Mark (the map's own `map_marker`) and the row verbs the server offers
(the Tally's "Dim her vial", "Silence her vial"; sent with `slot` null, the device's own). Focus and tab changes go out as
`hdev_focus {pos, slot, tab}` 100 ms after the last one. The Looks tab draws `cos` like the Display Stand's Field
section (colour pickers with swatches, sliders, checks, switches; previewed on the device at once, `hdev_cfg` at most every
160 ms and once on release) with the kind's presets (`hdev_preset {pos, op: load|save|delete|reset, name}`; the answer
`hdev_presets {kind, list}`). Keys: `[` / `]` change tabs, `1`-`9`/`0` focus a place, `/` (or Ctrl+F) the census query,
arrows turn a dial its safe way (PageDown/PageUp five steps, Home to its limit), Space or Enter press a key (held for a
hold), Escape cancels a hold first, then closes; the keys it takes stop at the panel. Everything it animates keeps the
light rule (no brightness moves more than 0.2 a frame; pulses +-22 % at most twice a second; a faltering lamp by
`flickerAt`), its stylesheet too: every state that changes an element's opacity or brightness filter takes 0.2 s, and a
state that brightens a background eases it (a lit pin, a done step). When the player's system asks for less motion
(`prefers-reduced-motion`, followed while the panel is open) nothing moves - no slide, shake or bump, the vitals trace and
waves drawn still, the flow's beads stopped, needles and map tokens set at once, a running step and a faltering lamp
steady; the order lock's clue reads as numerals and the timing lock says "Now - catch it." - while brightness changes
still ease. Meters and gauges are meters to assistive tech, a place and a census row say their tone in words as well as colour, and the
spark's and map tokens' hover values are SVG titles. A spec without `pv` (wave 0's)
still draws today's layout. In a held woman's menu, `free` with `free_panel` (top level, or under `labels`; `true` or
`{pos, slot}`) opens her device's panel on her place, Held tab, instead of freeing her at once. game.js hands
`hdev_live`, `hdev_result`, `hdev_found` and `hdev_presets` to the open panel.
```

## 2. docs/client.md - the bullet "**Devices**" under "## The Hollow's people and machines (`web/js/hollow/`)" (line ~578)

Old:

```
* **Devices** (`hollow/devices.js` `DeviceVisuals`, `hollow/devpanel.js`): every device kind from its anchor's `hdev`
  tile (a newer `v` wins; `hdev_state` is written back into the chunk's tile), the belts' treads and the gullets, shared
  shader materials, LOD like the display stand, the F6 cutaway, power dimming and faltering, quiet sounds near; the
  panel docked on the right (`#hdev-panel`) from the server's spec, `free` asking for a second click.
```

New:

```
* **Devices** (`hollow/devices.js` `DeviceVisuals`, `hollow/devpanel.js`, `hollow/widgets.js`): every device kind from
  its anchor's `hdev` tile (a newer `v` wins; `hdev_state` is written back into the chunk's tile), the belts' treads and
  the gullets, shared shader materials, LOD like the display stand, the F6 cutaway, power dimming and faltering, quiet
  sounds near; the panel docked on the right (`#hdev-panel`; panel v2 `#hdev-panel.hv2`) from the server's spec:
  `devicePanel(game, m)` - a v2 spec through `DevicePanel` (built once per `sig`, updated in place; `refresh`, `onLive`,
  `onResult`, `onFound`, `onPresets`, `onState`, `tick`, `dispose`, `widgets`), a v1 spec through today's layout -
  and `widgets.js` the 30 widget types of CONTROLS 2.4 (`makeWidget(spec, ctx)` -> `{el, set, busy, tick, dispose}`;
  its stylesheet `hdev-panel-style-v2`); `freePanel(game, win, m)` wires a held woman's menu (`free_panel`).
* **The glyph script** (`hollow/anchors.js` `GLYPHS`, `glyphOf`, `glyphZones`): the strokes of the Hollow's 216
  composite glyphs and its numerals (CONTROLS 2.13), import-free - the panel's glyph lines and lock clues draw with them
  (the same table as `panel_math.js`'s, held equal by the panel client suite).
```

## 3. docs/testing.md - the suite table (after the row of `python tests/test_hollow_devices.py`)

Add a row:

```
| `python tests/test_hollow_panel_client.py` | about 3 s | (Node) the device panel v2 in the browser (web/js/hollow/devpanel.js, widgets.js) in a tiny page with a fake clock, driven by hdev_open messages of the server's panel engine (WP-11's stand-in kinds: the Haem Orrery, a laboratory kind with every widget and lock, a census, a ten-place ward): built once (100 refreshes and 100 live messages make no element), state kept across refreshes, one-way dials, holds, sequences, locks, find, presets, keys, malformed input, the light rule both inline and through the panel's own stylesheet (a small cascade with its transitions; with and without reduced motion), pulses <= 2 Hz and +-22 %, reduced motion in what the widgets draw, a control inert until its answer, routing and focus guards, cost (build <= 60 ms, live message <= 2 ms), the v1 path, free_panel, the glyph table |
```

## 4. For WP-18 (the device's own clue drawing) - not a docs edit, a note the closer may carry into docs/hollow.md

The panel marks an order lock's toggle i with the composite glyph `glyphWord('order:' + <lock id> + ':' + i)[0]`
(`panel_math.glyph_word`; the numerals 1-6 instead if two toggles would look alike): `widgets.js` `orderGlyphs(lockId,
n)`. A device that pulses its order clue in the world (from `st.clue[<lock id>]`, the order) should light the same
glyphs, so the panel's strip and the device agree.
