
---------------------------------------------------------------------------------------------------------------------

## 9. The panel v2 client renderer (`devpanel.js` rewritten, `widgets.js` new)

The owner wants panels like the NPC Display Stand's: rich, sectioned, built once and alive. The CONTROLS design defines
what each kind's panel contains, the verbs, their safety classes and the server side; this section is the browser's
renderer for any such panel, keyed on the widget types of decisions.md #6. It replaces today's panel, which rebuilds every
control on every refresh (pitfall 2 of map_client: a dragged slider replaced, the two-click free disarmed).

### 9.1 The shape the renderer reads [I-9]

```
hdev_open {t, pos, kind, label, v,
  sig: "<a hash of the panel's structure>",                     // same sig = same structure: values only
  head: {gauge: <widget>, glyphs: [<glyph indices: the kind's alien name>]},
  tabs: [{id, label, icon, sec: [{id, label, icon, glyphs: [..], w: [<widget>, ...]}]}],
  val: {<widget id>: <value>},
  occ: [{slot, id, name, mode, words, since, vit: {...}, failing} | null],      // as today, plus since (game seconds held)
  actions: [{a, label, slot, enabled, why, cls, hold, arm}],                  // as today, plus cls (the safety class),
                                                                              //   hold (ms to hold), arm (two clicks)
  fields: [...], presets: {list: [..], builtin: [..]}}                         // v1 cosmetic fields, kept
hdev_ui {t, pos, v, val: {<id>: <value>}}                                      // values while the panel is open (<= 4 Hz)
-> hdev_act {pos, a, slot, arg?}   hdev_cfg {pos, cfg, final}   hdev_preset {pos, op, name}   hdev_close {pos}
<widget> = {id, type, label?, tip?, slot?, a?, k?, ...props of its type}
```

If CONTROLS names things differently, `SCHEMA` (a small map at the top of `devpanel.js`: message keys and widget type
names) adapts it; a v1 spec (no `tabs`) renders as today's layout through the same widgets (`meter`, `button`, `color`,
`range`, `check`), so the 14 kinds keep working before their v2 panels exist.

### 9.2 Build once, update in place

```
refresh(m):                          // every hdev_open (the first, and the server's re-sends after each push or act)
  if m.sig !== this.sig: this._restructure(m) else this._apply(m)
_restructure(m):
  remember: the selected tab and slot, each scroll position, the armed button's key, the dragged or held widget's id
  for each section of m (by id): reuse its DOM and widget instances if its own signature (a hash of its JSON without
    values) is unchanged; else build it anew; dispose the sections that are gone (their widgets' dispose())
  restore the remembered state by key; then _apply(m)
_apply(m):
  header and the occupants strip: updated in place, per slot (name, time held, mode words, vitals, failing)
  actions: a Map keyed "a|slot" -> its button record: label, enabled, why updated in place; new keys added, missing
    removed - except an armed or held button, kept until its own timer or release
  values: for each id in m.val -> widget.set(value), unless widget.busy() (dragged, held, armed, a lock being turned,
    an input focused): then queued and applied on release
onUi(m) (hdev_ui): if m.v >= this.v: _apply values only
onState(m) (hdev_state): as today (power, st for the state rows, occupants' ids; a changed id refreshes that slot's block)
```

A widget is `create(spec, ctx) -> {el, set(v), busy(), tick?(dt), dispose()}`; `ctx` gives `send(a, slot, arg)`,
`cfg(k, v, final)` (throttled 160 ms + final, as today), `preview(patch)` (the device's live preview), `glyphs(parent,
indices, px)` (SVG strokes from `anchors.GLYPHS`), `plan` (the browser plan, for maps), `slot()` (the selected slot) and
`pending(id)` (a sent act not yet answered: the widget shows a small turning glyph until the next `v` or 1.5 s). Text is
always set with `textContent` (never `innerHTML`): server strings cannot inject markup.

### 9.3 The widgets (`widgets.js`)

| type | spec props | value | element and behaviour |
|---|---|---|---|
| `text` | `fmt` | string | a paragraph |
| `kv` | `rows: [label]` | [string] | label / value rows (today's `.hdp-kv`) |
| `meter` | `min max col warn: [op, v, word]` | number | today's bar with its value and warning word |
| `gauge` | `min max unit bands: [[v, col, word]] marks: [v]` | number | an SVG arc (120 x 70) with coloured bands, tick marks (e.g. the Spark's 0.6 and 1.0), a needle eased by a CSS transition (0.25 s), the value and the band's word under it |
| `vitals` | - | `{pulse, sys, dia, spo2, temp, pain, stress, conscious}` | a 4 x 2 grid of tiles, each the value with its unit, coloured by fixed norms (pulse 55-100 green, -120 amber, else red; SpO2 >= 95 / 90; temp 36.1-37.5 / 38.5; pain, stress <= 0.3 / 0.6; conscious >= 0.85 / 0.5), a small trend arrow from the last value |
| `spark` | `min max n (48)` | number (appended) or [numbers] | a 96 x 22 canvas sparkline over a ring buffer (a `Float32Array(n)` made once) |
| `wave` | `kind: breath / pulse / ring` | `{rate, amp, jit}` | a 140 x 30 canvas drawn locally at 15 fps by `tick` from the parameters (no stream): a breath's slow swell, a pulse's rounded beats (never above 2 Hz drawn: a faster pulse is drawn as a number only), a ring's rotation |
| `flow` | `nodes: [{id, x, y, label, icon}] edges: [{id, a, b}]` | `{n: {id: [lvl, st]}, e: {id: f}}` | an SVG schematic (340 wide): nodes as rounded cells filled to `lvl`, coloured by `st`; edges as paths whose dashes move at a speed proportional to `f` (a steady CSS animation; reversed for negative flow; still at 0): the heat main, the series string, the sap main, the lines |
| `ring` | `n layout: ring / row / series labels` | `[{name, st, col, v} or null]` | places as circles in a ring, cells in a row or links in a chain, coloured by state; clicking one selects that slot |
| `map` | `decks` | `{pts: [[x, z, deck, col, label]]}` | a canvas map of the hive drawn once from the browser plan (halls, runs, stations), the points as dots that move as values come; deck tabs above it (the Throatway switchboard, the Ganglion's nerve map, the Tally's finder) |
| `log` | `n (12)` | `[[t, glyphs, text]]` newest first | telemetry rows: a line of alien glyphs (SVG strokes) and its translation under it in muted italic; new rows slide in at the top, old ones drop off; existing rows are never rebuilt |
| `seq` | `steps: [{id, label, a, hold}]` | `{i, st: [done / now / wait / blocked], why}` | the ordered steps of a release or a sabotage; the current one carries its button (hold-to-confirm when `hold`), done ones ticked, blocked ones show `why` |
| `lock` | `n (3..5) a glyphs (12)` | `{tries, ok, show?}` | n bone tumblers, each a small vertical wheel of glyphs turned by click, wheel or arrow keys (client state only), and a Turn button sending `{a, arg: [indices]}`; the pattern to match is read in the world (the lintel the 3D model draws from `lockGlyphs`); a spec's `show` draws it faintly when CONTROLS wants the panel to give it |
| `valve`, `dial` | `min max step dir (-1 / +1) a unit` | number (the server's current) | a ribbed knob (SVG) that turns only in the safe direction: a drag the other way stops at the current value; on release sends `{a, arg: value}` (the server clamps it too) |
| `toggle` | `a` or `k`, `on off` | bool | a switch: `a` -> an act with `arg` 0/1; `k` -> a cosmetic cfg |
| `hold` | `a ms (1200) label danger` | - | hold to confirm: a ring fills while the pointer (or Space / Enter) is held; released early it empties; full, it sends |
| `button` | `a label icon danger arm` | - | a button; `arm`: a second click within 3 s (today's free) |
| `color`, `range`, `check`, `swatch`, `select` | `k`, as today; `colors`; `options: [[value, label]]` | the cfg value | cosmetic settings, previewed live (today's three plus swatches and a select) |
| `preset` | `keys` | `{list, builtin}` | a select with Load / Save (a name, <= 24 chars) / Delete; loading previews the preset's cfg and sends it |
| `find` | `a ph` | `[{name, deck, where, st}]` | a text box (<= 40 chars) for a name, town or kin (an info verb, sent on Enter as `{a, arg: text}`); the answers listed; clicking one points the deck map at her |

The safe classes colour their buttons and icons: info #8fd3ff (eye), care #79e07a (hand), sabotage #ffb347 (spanner),
release #ff6a5a (unlock, danger styling), loot #e8c060 (bag), cosmetic #b69cff (brush). The client renders only actions
whose `cls` is one of these six when `cls` is present (an action with another class is dropped and logged once: defence
in depth behind the server's guard); valves and dials refuse the unsafe direction locally.

### 9.4 Layout and look

```
+-----------------------------------------------+  #hdev-panel.win, right-docked, 392 px, the Stand panel's frame
| [glyph line: the kind's alien name]            |
| Haem Orrery                            (x)     |  title
| [gauge: the kind's own live gauge]  Mara Velden|  head: the gauge, the selected occupant: name, time held,
|                               held 2 d 4 h     |   what she is doing (mode words), "her body is failing (...)"
|  o Mara  o Ilsa  . place 3  . place 4          |  occupants strip: one chip per slot (state dot), click selects
| [Look] [Her] [Machine] [Release] [Settings]    |  tabs (icons + labels)
| +- section: glyphs / Her blood ------------+   |  sections: an icon, a glyph line and the label; collapsible
| |  vitals grid, meters, sparklines          |   |
| +-------------------------------------------+  |
| [Close]                                        |
+-----------------------------------------------+
```

CSS (injected once, `hdev-panel-style-v2`): today's variables (`--brass2 --amber --muted --ink --line2 --head --mono`);
a faint ribbed border (`repeating-linear-gradient` of the panel's edge, 1 px ribs every 6 px); section headers with a thin
vein line under them (a gradient from the class colour to transparent); meters drawn as membranes (rounded bars, an inner
shadow, a soft inner glow of their colour); glyph lines in the hive green at 70 %. No flashing: every animation is <= 2 Hz
and low in contrast (dashes, a needle's ease, a ring filling), and `@media (prefers-reduced-motion: reduce)` stops them.
Keyboard: Tab moves through controls, arrows turn tumblers and knobs (in the safe direction), Space/Enter holds a
hold-button; Escape closes (today's window behaviour).

### 9.5 Rules kept from today

Opening, closing at 9 m, the block check, `hdev_close` on dispose, `hub.rejoin` after a reconnect (wave 0), the 160 ms
cfg throttle with a final send, an echo never moving a dragged control, a malformed spec never throwing (every widget
validates its props and values: unknown types render a muted "-" row and are logged once). The client tables `DESC`,
`MODE_WORDS`, `OWN`, `FAIL_WORDS` remain the fallback for v1 specs; v2 specs carry their own text from the server, and
every client string is in the word scan (G6, 11.1).
