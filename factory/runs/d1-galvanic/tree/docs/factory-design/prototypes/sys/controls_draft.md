# Controls: the device panel v2, the verb guard and every kind's controls

The CONTROLS design for the Hollow's factory (one of four: LAYOUT, ECONOMY & MINDS, CONTROLS, CLIENT). Binding inputs:
`decisions.md` (the owner's request, the content boundaries, decisions 4 and 6, the amendments), `selection.md` /
`selection.json` (the 33 kinds and their control themes), `architecture_brief.md` and its maps. It builds on **wave 0**, the
safety layer already committed on branch `hollow-factory` at `7f1df70` (the verb guard, the vital floor, fed workers, the
one door to a body part: `sentient/hollow/devices.py:60-286`, `:1444-1591`, `tests/test_hollow_safety.py`), and on the NPC
Display Stand's panel, the model the owner named (`web/js/displaymenu.js`, `web/js/display_pose.js`,
`sentient/sim/display_cfg.py`, `sentient/sim/display.py:1455-1530`).

`controls.json` beside this file is the structured form of section 4 (every kind's widgets, dials, verbs, sequences,
locks, looks, presets, exposure keys and log keys), produced with this text by the scratch tool
`/tmp/claude-0/s/700943689241/scratchpad/factory/sys/ctl_build.py` (data in `ctl_deck1.py`, `ctl_deck2.py`, `ctl_deck3.py`,
`ctl_old.py` beside it), which also checks it (classes, declared steps, dial limits, a way out for every
holding kind, the Lavage's dry vocabulary, and the tests' word scans over every string - no hits).

Conventions: as in the brief. "clock s" are clock seconds (`H.now()`, a game hour is 50, a game day 1200); "real s" are
real seconds (`s.tick_n * 0.05`): every timing the player's hands feel (a hold, a lock's cooldown, a live update) is in
real seconds, every process in the device (a bowl draining, a fuse, a cooldown on a care verb) in clock seconds. `H`,
`hive`, `dev`, `k`, `n`, `sm`, `ah` as in the brief. "occ" = the focused place is occupied; "empty" = nobody held in the
device; "in the world" = she is a live NPC.

---------------------------------------------------------------------------------------------------------------------

## 0. The design in one page

**What the player gets.** Every one of the 47 kinds (the 33 new and the 14 registered today - the docs' "thirteen" counts
the `dev_*` modules; all 14 are covered) opens a panel in the Display Stand's manner, docked on the right with
the world in view: a sticky header (what the device is, its name in the Hollow's glyphs with a translation, the deck's
power, the device's state, a headline gauge, who is held and for how long and what she is doing), and up to five tabs -
**Held** (a slot map of every place and the focused woman's vitals - pulse, blood pressure, SpO2, temperature, pain,
stress, consciousness - her "load" gauge, her care levers and her release sequence), **Machine** (gauges, meters,
schematics, waveforms, the one-way dials), **Hive** (the lines it makes and eats, the alarm, a telemetry log in alien
glyphs with a translation line), **Tamper** (sabotage sequences, glyph locks, overload) and **Looks** (cosmetics and
presets). Census devices add **Find**. The panel is built once per spec signature and updated in place twice a second;
nothing the player is holding, dragging or arming is ever rebuilt under the pointer.

**What the player can do - and cannot.** The kinds' own 258 verbs (64 care, 80 sabotage, 84 release, 30 loot; info and
cosmetics are values, find, `map_marker` and `hdev_cfg`, not verbs) plus the framework's `dial`, `override` and `overload`;
34 one-way dials, 48 multi-step sequences with interlocks, 10 locks
(glyph match, glyph order, timing, a pin drum, an alignment), cosmetic fields with built-in and personal presets, a find
for the census. Every verb is declared with its safety class; every dial turns only toward less harm, never below its
floor and never past the current rate; no verb starts or intensifies a procedure, lengthens a hold or puts anyone into a
device; sabotage that breaks a device needs it empty or her circuit safely closed; every release returns whatever the
device holds of her body first.

**The decisions made here** (each argued where it is specified):

1. **One renderer for every kind.** The server sends a v2 spec for all 47 kinds; a kind without its own table gets one
   from its v1 hooks (the legacy adapter, 2.16). `devpanel.js` is replaced, its tables (`DESC`, `OWN`, `MODE_WORDS`)
   move to the server, where the word scan covers them.
2. **Sequences are state, not counters.** A step is done when the device's state says so (the clamp is shut, the bowl is
   empty); interlocks are predicates over the same values the player sees. Sequences survive reloads, a second browser
   and the hive undoing a step (2.9).
3. **The monotone-safety invariant is measured, not promised.** Every holding kind supplies `exposure()` - what it will
   do to her over the next game hour, component by component, and how long she is still to be held - and every player
   verb must leave every component of every occupant in the hive at or under its value before (3.4). The fuzz tests check
   it for every kind; a runtime monitor counts any breach.
4. **The session clock.** Each session has an end time fixed when it starts and only ever moved earlier; an eased rate
   shrinks what is left to draw instead of stretching the hold (3.4). Without it "ease" would lengthen holds.
5. **The trap rule.** A stop that would keep people standing on, walking on or cuffed to a carrier (the Carousel's wheel,
   the Lavage floor, the Drover's hub) needs the carrier empty; stops that brake smoothly under seated or crowned workers
   are allowed (3.5).
6. **The RX rule.** Every way out of a device - free, override, power, the vital floor, a rescuer, a transfer - returns
   the blood, plasma or fluid the device holds of her before she is out (3.7). It changes one existing behaviour: a freed
   woman's blood no longer stays in the Harvest Frame's gland.
7. **Override and overload are framework verbs.** Every kind with a multi-step release offers `override` (a 3 s hold: the
   kind's fast safe stop, then free, loud, the device left stopped until a Wright restarts it); every machine that is not
   a care kind offers `overload` (needs it empty: two holds and a 5 s fuse break it) (3.6, 3.7).
8. **One alarm door.** Every alarm a panel act raises - level, minds, noise, sabotage record - goes through
   `devices.raise_alarm`; in creative mode it does nothing at all (today `on_freed` and the frame's halt still move the
   level in creative mode). Quiet sabotage raises nothing until the hive finds it (3.9).
9. **No speech through the Murmur Conduit; no riding the Throatways** (both left open by the selection): the first would
   be a hive-wide hope lever that reaches crowned workers, whose resistance the crown answers with pain; the second is a
   new hold on the player's own body and a fast-travel exploit (4.2.10, 4.3.9).
10. **Cosmetic audio is the player's.** "Hum volume", "beat volume", "peal volume" change what the player hears, never
    what she hears; a Vigil's glass tint never changes her light (perception reads her light, not the tint).

**Built with the other designs.** ECONOMY & MINDS' `economy_minds.md` landed while this was written: its names are used
here (`KindSpec`, `ECO.*`, the session kinds of its R3, the census record, the effect keys of its 2.11, which section 8.1
maps every sabotage and loot verb to); LAYOUT's and CLIENT's designs were not yet in the folder, so what this design needs
from them is stated as interfaces (section 8).

**Files** (6.1-6.3): server `sentient/hollow/panel.py` (the engine), `panel_math.py` (pure, mirrored line for line by
`web/js/hollow/panel_math.js`), `panel_text.py` (every player-facing string), changes in `devices.py`, `manager.py`,
`hooks.py`, `sim/player.py` and each kind's module; client `web/js/hollow/panel2.js` (CLIENT's renderer), `glyphs.js`;
tests `tests/test_hollow_panel.py`, `tests/test_hollow_controls_fuzz.py`, `tests/test_hollow_panel_math.py`, a rewritten
panel section in `tests/test_hollow_devices.py`.

---------------------------------------------------------------------------------------------------------------------

## 1. Where this starts: wave 0, and what v2 adds

| concern | wave 0 (`hollow-factory` 7f1df70) | v2 (this design) |
|---|---|---|
| verbs | `Kind.verbs = {verb: class}`, classes `info care sabotage release loot cosmetic` (+ `"hive"`, never offered); `safe_verb`, `verb_slot` (`devices.py:157-171`) | kept as the class map, now **derived** from the kind's `controls` table (3.2); `safe_verb` unchanged |
| offers | `Devices.offers[id(conn)] = (anchor, frozenset((verb, place)))` of the enabled actions last sent (`:1506-1516`) | `panel.Offer`: anchor, sig, focus, tab and `{(verb, place): ArgOffer or None}`; replaced on every `hdev_open`, `hdev_live` that changes an enabled flag, and `hdev_found` (3.3) |
| refusal | `verb_refusal`: undeclared / no panel / not offered (`:1518-1529`); `_refused` counts and logs once (`:1531-1541`) | the same three, then `bad arg` and `hold out of order` (counted the same); then gameplay results (precondition, hold too short, item, cooldown, lock) answered with `hdev_result`, not counted (2.7) |
| act | `hdev_act {pos, a, slot}` -> `free_slot_by` or `Kind.act` | `hdev_act {pos, a, slot, arg, ph, rid}` -> the panel engine: guard, preconditions, effect (framework dial / step / lock / loot, or the kind's `do_<verb>`), alarm, exposure monitor, `hdev_result`, live update |
| panel | `panel_spec` (`:1444-1504`): occ, vit, st, cfg, actions, fields; re-sent whole after every act and push | `hdev_open` with `pv: 2`, `sig`, header, tabs, widgets, values; then `hdev_live` deltas; `hdev_open` again only when `sig` changes or the browser asks |
| fields | `color`, `range`, `check`; `clean_cfg` keeps unknown `cur` keys | `color`, `range`, `check`, `enum`, `swatch`; v2 `clean_cfg` keeps exactly the declared keys; presets per kind (2.12) |
| vitals | `hp, blood, fear, conscious, plasma, bone, hush, energy` + `Kind.vitals`; `failing` (`:1477-1479`) | the vitals block (pulse, BP, SpO2, temperature, pain, stress, consciousness, fear, energy, thirst, hunger, blood, failing) with bands from shared maths (2.4, 6.2) |
| vital floor | `FLOOR` soft / hard / lethal, `Kind.ease`, `cantor.ask` | unchanged; the session clock (3.4) reuses `Kind.ease` at the session's end |
| alarm | per kind (`hive["alarm"] +=` and `AM.on_alarm`), creative gate in `on_alarm` only | `devices.raise_alarm` for everything a panel act raises; sabotage records and discovery (3.9) |

Nothing in wave 0's tests changes meaning: `tests/test_hollow_safety.py`'s 2622 refused verbs keep reaching nothing (the
harmful-word list, junk types, other kinds' verbs, the hive's own), the frame's `halt` and the dynamo's `jam` still work
from an offered panel, `unjam` and `restart` stay the hive's. Its declared-verb check (`sec_verbs`, `:557-570`) is updated
to the v2 tables of the 14 kinds (section 4.4).

---------------------------------------------------------------------------------------------------------------------

## 2. The panel v2 protocol

### 2.1 Messages

Browser to server (all handled on the game thread by `Devices.on_message`, routed from `manager.on_message`, whose tuple of
types grows by three; a malformed `pos` is swallowed as today; every message but `hdev_close` and `hdev_preset op delete`
needs the player alive and within `PANEL_R` = 9 m of the panel's reference cell, else it is ignored silently):

| message | fields | meaning |
|---|---|---|
| `hdev_open` | `pos` [x,y,z]; optional `focus` int, `tab` str | open, or ask again (after a reconnect: wave 0's `Hollow.rejoin`). Within `USE_R + 1` = 7 m of the reference cell, else the notice "Step closer to it." |
| `hdev_focus` | `pos`, `slot` int, `tab` str | the focused place or the visible tab changed: the server answers with an `hdev_live` for that view and replaces the offers (3.3) |
| `hdev_act` | `pos`, `a` str, `slot` int or null, `arg` (absent, a number, a string, a list), `ph` "tap" (default) / "down" / "up" / "cancel", `rid` int | a verb. Holds use `down` then `up` (or `cancel`); everything else `tap` |
| `hdev_cfg` | `pos`, `cfg` {...}, `final` bool | cosmetics, unchanged from today (at most 32 keys, else dropped as junk) |
| `hdev_preset` | `pos`, `op` "load" / "save" / "delete" / "reset", `name` str | presets of the device's kind (2.12) |
| `hdev_find` | `pos`, `q` str, `by` "name" / "town" / "kin", `page` int, `rid` int | the census search (2.11) |
| `hdev_close` | `pos` | closed: the offers and any hold are dropped |

Server to browser:

| message | fields | when |
|---|---|---|
| `hdev_open` | `pv` 2, `pos`, `sig`, `kind`, `dev`, `label`, `alien`, `describe`, `hive`, `slots`, `focus`, `tab`, `head`, `tabs`, `cos`, `cfg`, `presets`, `vals`, `rt`, `v`, `refresh` | on open, when asked again, and when the device's spec signature changes |
| `hdev_live` | `pos`, `sig`, `v`, `rt`, `focus`, `tab`, `vals` {widget id: value} | every 0.5 real s while something it shows changed; at once after an act; changed values only |
| `hdev_result` | `pos`, `rid`, `a`, `slot`, `ok` bool, `code`, `text`, optional `need` (s), `prog` 0..1 | the answer to every `hdev_act` and `hdev_find` that reached the panel engine |
| `hdev_found` | `pos`, `rid`, `q`, `by`, `page`, `pages`, `total`, `rows` | find results |
| `hdev_presets` | `kind`, `list` [{`name`, `builtin`, `cfg`}] | after save / delete, and in `hdev_open` |
| `hdev_state` | `pos`, `tile` | unchanged: the tile broadcast every browser draws from; the panel takes only `cfg` from it (another browser's cosmetics) |
| `hdev_close` | `pos` | unchanged: walked off, the device gone, the player dead |
| `notify` | as today | only for things that are not the panel's own answer (a preset saved) |

`rt` is the server's real time (`tick_n * 0.05`); the browser keeps `off = rt - performance.now()/1000`, smoothed
(`off += (new - off) * 0.2`), to draw timing locks and waveform phases on the server's time.

### 2.2 Lifecycle

1. **Open.** `use_block` on the anchor or a console cell, or "Device" in a held woman's menu (that sends `focus` = her
   place and `tab` "held"). The server resolves the cell to a device (anchor or console, 2.3), checks 7 m, builds the
   spec, records the offers, sends `hdev_open` (`refresh` False).
2. **Build once.** The browser builds the DOM for the spec. It keeps `sig`; every widget is reachable by its id.
3. **Live.** Twice a real second the server computes the values the browser can see (the header, the visible tab, the
   focused place), diffs them with the last values sent on that connection and sends what changed. A device push (a
   state change) triggers the same at once. An `enabled` flag that changes changes the offers in the same step, before the
   message is sent.
4. **Act.** The browser sends `hdev_act` with a fresh `rid`; the answer is `hdev_result` (and an `hdev_live` with the
   consequences). The browser greys the control until the result (at most 2 real s, then it re-enables and shows "No
   answer").
5. **Refresh.** An `hdev_open` with the same `sig` updates values in place (nothing rebuilt); a new `sig` rebuilds, keeping
   the tab, the focus, the scroll position, any value being dragged and any armed button whose id survives.
6. **Close.** Walking beyond 9 m (the server's once-a-second check, and the browser's own every 0.5 s), the anchor's block
   gone, death, Escape, Close: `hdev_close` both ways; the offers and any hold are dropped.
7. **Reconnect.** The connection object changes; the new one has no offers until it asks (wave 0's `rejoin` sends
   `hdev_open`); the browser keeps its DOM if the answer's `sig` matches.

### 2.3 The spec, the reference cell and the signature

**The reference cell.** The anchor, unless the device has consoles: big, hanging or overhead devices (the Censer, the
Choir Lung, the Inmost Heart, the Carillon, the Shelf Ward galleries, the Throatway stations) get console cells from the
blueprint (LAYOUT places them; section 8): `hive["consoles"][cell] = dev_id`, indexed by `Devices.index_hive` into
`Devices.by_console`. `Devices.at(cell)` resolves an anchor or a console; the panel's distance checks (7 m to open, 9 m to
act and to stay open) use the cell the panel was opened from.

**The spec** (`panel.spec(H, hive, dev, conn, focus, tab)`):

```json
{"t": "hdev_open", "pv": 2, "pos": [x, y, z], "sig": "9f3c01aa", "kind": "orrery", "dev": "h1:orrery:2",
 "label": "Haem Orrery", "alien": {"name": "Morauveth-Ulm", "tr": "the turning red", "g": [103, 18]},
 "describe": "A reclined woman's blood circles in three counter-rotating rings ...", "hive": "The Weeping Barrow",
 "slots": 1, "focus": 0, "tab": "held",
 "head": [ <widget>, ... ],
 "tabs": [ {"id": "held", "label": "Held", "icon": "body", "kids": [ <widget>, ... ]}, ... ],
 "cos": [ {"k": "ring", "type": "color", "label": "Ring tint", "def": "#2f7a52"}, ... ],
 "cfg": {"ring": "#2f7a52", "spoke": 0.6},
 "presets": [ {"name": "Hive", "builtin": true, "cfg": {...}}, ... ],
 "vals": { <widget id>: <value>, ... }, "rt": 4821.35, "v": 17, "refresh": false}
```

**The signature** is the structure without values: `sig = "%08x" % zlib.crc32(json.dumps({"pv": 2, "kind", "slots",
"head", "tabs", "cos"}, sort_keys=True, separators=(",", ":")).encode())`, where every widget is reduced to its static
fields. Everything that changes at run time - names, numbers, enabled flags, why-texts, hidden flags, live marks,
results, logs - is a value, never structure, so a device's `sig` normally never changes (a kind may vary structure only by
a device variant fixed at founding, e.g. the short Lavage colonnade). The structure is cached per `(kind, slots,
variant)`; building a spec is the cache plus values.

### 2.4 The widget schema

Every widget is a JSON object with the common fields `w` (its id: `[a-z][a-z0-9_.]*`, at most 24 characters, unique in the
spec), `type`, `label` (plain words, at most 40 characters), optional `tip` (at most 140), `g` (the label in glyphs, a
token list, 2.13), `scope` ("device", or "slot": it shows the focused place), and its type's fields. Values are sent in
`vals[w]`; `null` means "unknown or beyond sight" and the widget shows a dash. Any widget's value may be wrapped as
`{"v": value, "h": true}` (hidden) or `{"v": value, "t": tone}` (a tone override). Tones are `0` ok, `1` warn, `2` bad,
`3` critical, always shown with a word as well as a colour.

| type | static fields | value | what the renderer does |
|---|---|---|---|
| `section` | `label`, `icon`, `open` (default true), `kids` | `{"h": bool}` | a foldable group (its fold state is the browser's, per kind) |
| `slotmap` | `layout` (`ring6`, `row3`, `row4`, `row6`, `strip4`, `tier10`, `series8`, `rows2x4`, `pair`), `n`, `fields` [{`k`, `label`, `fmt`}], `names` (place labels) | list of `n`: `null` (empty) or `{"name", "tone", "f": {k: v}, "fail": vital or null, "town", "kin": [names]}` | the places in their layout; click or 1-9/0 focuses one (`hdev_focus`); a client-side filter box when `n` >= 10 (name, town, kin) |
| `gauge` | `lo`, `hi`, `unit`, `dec`, `marks` [{`v`, `label`, `tone`}], `bands` [{`lo`, `hi`, `tone`}], `needles` 1 or 2, `words` (a band-word table name from panel_math) | a number, `[n1, n2]`, or `{"v", "m": live marks}` | a rib arc (5.3); while a dial is dragged, a ghost needle at the previewed value |
| `meter` | `lo`, `hi`, `unit`, `dec`, `marks`, `words` | a number | a tendon bar with marks |
| `bars` | `items` [{`k`, `label`}], `lo`, `hi`, `dec` | `{k: number}` | a small bar group |
| `vitals` | `rows` (a subset of `hr bp spo2 temp pain stress con fear energy thirst hunger blood`) | `{"hr", "bp": [sys, dia], "spo2", "temp", "pain", "stress", "con", "fear", "energy", "thirst", "hunger", "blood", "failing"}` or `null` | the vitals block: each row a value, a band word and a tone from `panel_math.band` (6.2); a "Failing: <vital>" banner when `failing` |
| `spark` | `n` (samples), `lo`, `hi`, `dec`, `every` (real s between samples), `marks` | `{"all": [..]}` (on open) or `{"add": [..]}` | a sparkline; the newest point dotted |
| `wave` | `shape` (`breath`, `beat`, `tremor`, `sine`), `lo`, `hi` | `{"hz", "amp", "ph0"}` (rate, depth, the server real time of phase 0) | a trace drawn by the browser from the parameters (no samples streamed), sweeping at most 30 fps while visible |
| `curve` | `xlo`, `xhi`, `ylo`, `yhi`, `xunit`, `yunit`, `marks` | `{"pts": [[x, y], ..], "now": x}` | a plotted curve with a now-line (the Fever Thorn's titre, the Root Bloom's mobilisation) |
| `flow` | `nodes` [{`id`, `label`, `x`, `y`, `kind`}], `edges` [{`id`, `a`, `b`, `res`}] (`res`: the resource colour: `haem plasma silk ichor heat sap water pneuma nerve power torque calm`) | `{"e": {edge: 0..1}, "n": {node: tone}}` | a schematic: edge thickness and glow by value (never flashing) |
| `map` | `decks`, `nodes`, `edges` (from the plan) | `{"tok": [{"id", "e", "t" 0..1, "tone", "label"}], "e": {..}}` | a live map with moving tokens (the Throatways' switchboard, the Ganglion's nerve) |
| `log` | `max` (at most 16) | `{"all": [entry]}` or `{"add": [entry]}`; entry `{"t": clock s, "g": tokens, "text", "tone"}` | rows: game time, the glyph line, the translation under it |
| `readout` | `rows` [{`k`, `label`}] | `{k: text}` | label / value rows |
| `list` | `cols` [{`k`, `label`}], `max` | `[{k: text}]` | a small table (at most `max` rows, then "and N more") |
| `lamp` | `states` {state: [word, tone]} | a state key | a status lamp with its word |
| `dial` | `p`, `unit`, `lo`, `hi`, `step`, `dec`, `dir` (-1 down only, +1 up only), `hive`, `lim` | `{"cur", "range": [a, b], "en", "why"}` | a one-way dial (5.3): moves only inside `range` (the safe sweep, from the current value to the limit); on release sends `hdev_act {a: "dial", slot, arg: [p, value]}` |
| `button` | `a` (verb), `confirm` "none" / "arm" (two clicks within 3 s) / "hold", `hold` s, `cls` (its class, for the look), `arg` (fixed arg, rare) | `{"en", "why", "cd"}` (cooldown s left) | a bone key (5.3) |
| `toggle` | `a`, `on`, `off`, `latch` true (one-way) | `{"on", "en", "why"}` | a latch: once set, disabled with the hive's why ("The hive must reset it.") |
| `phrases` | `a`, `items` [{`k`, `label`}] | `{"en", "why", "cd"}` | a row of fixed phrases (2.14); a cooldown ring |
| `seq` | `s` (id), `cls`, `steps` [{`id`, `a`, `label`, `hold`, `auto` (a wait, no button)}] | `{"st": [[state, why, prog], ..]}`, states `done`, `run`, `ready`, `locked` | a chain of steps (2.9); only `ready` steps are clickable |
| `lock` | `l`, `ltype` (`match`, `order`, `timing`, `pins`, `align`), `n`, `k` (alphabet), `rows`/`cols` (pins), `a` (the input verb) | `{"st": "shut" / "open" / "out", "tries", "until" (real s left), "clue", "t0"}` | the lock's own control (2.10); the input is sent once, on submit |
| `tray` | `a` (the take verb), `cols` | `[{"i", "k", "label", "n", "note"}]` | rows with a Take button each (`arg` = `i`) |
| `find` | `modes` (`name town kin`), `acts` [verbs a row may offer] | - (results come in `hdev_found`) | 2.11 |
| `face` | `regions` (`brow`, `eyes`, `mouth`) | `{region: 0..1}` | a stylised face diagram (the Mimic Glass) |
| `bones` | `parts` (limb bones and the skull only: never the torso, never an outline) | `{part: {"knit", "frac", "infect", "wound"}}` | the bone lantern (the Mending Arbour) |
| `pins` | `rows`, `cols`, `labels` | `[[bool, ..], ..]` | a read-only pin grid (the Carillon's drum); the lock widget is the editable one |
| `strip`, `series`, `ring` | `n`, `labels` | per type: `[value, ..]`; `{"cells": [..], "V", "I"}`; `{"angle", "cells": [..]}` | small diagrams: a row of cells, a series chain, a ring of stations |
| `note` | - | text | a live note line (like the Stand's "limited to 1.20 m by the ceiling") |

Standard widget ids (the framework adds them; a kind's table uses other ids): `h.state` (the device state lamp: `run`,
`idle`, `eased`, `halted`, `jammed`, `stilled`, `capped`, `fault`, `broken`), `h.power` (the deck's power lamp), `h.who`
(the focused woman: name, held for, what she is doing, failing), the kind's header gauge (its own id, section 4), `slots`
(the slotmap, multi-place kinds), `vit` (vitals), `toll` (her load gauge), `mode` (her doing, live from the snapshot's
`hold.m` as today), `lines` (the lines it makes and eats), `alarm` (the hive's alarm lamp), `log` (its telemetry), and
per declared thing `d.<dial>`, `a.<verb>`, `seq.<sequence>`, `lk.<lock>`, `tray.<verb>`, `find`.

### 2.5 Value sources

A widget's value comes from a source named in the kind's table; the framework resolves it
(`panel.values(H, hive, dev, focus, tab)`), then quantises it to the widget's `dec`:

| source | means |
|---|---|
| `st.<key>` | `dev["st"][key]` |
| `s.<key>` | the focused place's state, `dev["st"]["s"][slot][key]` (the per-place convention for new kinds) |
| `p.<dial>` | the dial's current value: `dev["st"]["p"][dial]` (list per place for `scope` "slot"), default the hive's setting |
| `med.<key>` | the focused woman's `med` (`n.d["med"]` in the world, `sm["med"]` out of it) |
| `vit.<key>` | a live body value (`hr`, `bp`, `spo2`, `temp`, `pain`, `con`, `energy`, `thirst`, `hunger`, `blood`) or her mind's (`fear`, `stress`); `null` out of the world |
| `ah.<key>` | her hold record (will flags: `shield`, `silence`, `spoil`) |
| `line.<key>`, `line.<key>@deck` | `ECO.level(hive, key[, dev])` (`hive["eco"]["line"]`; per deck for heat, nerve, calm) |
| `stock.<key>`, `study.<key>`, `ledger.<key>`, `census` | `hive["eco"]["stock"]`, `hive["eco"]["study"]`, `hive["ledger"][nid]`, `hive["census"]` (economy_minds.md 1.3) |
| `hive.<key>` | `alarm`; `power` = `ECO.power_at(hive, dev)` and `band` = `ECO.band(hive, dev)`; `shift` = `hive["eco"]["shift"]` |
| `fn:<name>` | `Kind.vals()` returns it (anything computed) |
| `pm:<fn>(...)` | a `panel_math` function of other values: computed on the server for the value, and in the browser for previews |

Every value is JSON (string keys, lists, plain numbers, no NaN or Infinity: `panel.q(v, dec)` turns non-finite numbers into
`null`).

### 2.6 Live values: cadence, diffing, budget

* `Devices.step` (wave 0: panel distance once a real second) gains `panel.tick_live(H, now_real)` every 0.5 real s: for
  every open panel, the values of the header, the visible tab and the focused place; diffed per connection against
  `Devices.sent[id(conn)]` (a dict of the last value per widget); only changed values go out. A push of the device
  (`Devices.push`) calls the same for its open panels at once (instead of wave 0's re-send of the whole panel).
* Sparks: a device within 32 m of the player samples its declared traces every `every` real s into a runtime ring
  (`Devices.traces[dev_id][w]`, a `deque(maxlen=n)`), whether a panel is open or not, so a panel opens with history; beyond
  48 m the ring is dropped. Logs: `Devices.log(dev, key, **params)` appends to a runtime `deque(maxlen=16)` per device
  and to every open panel's next live message.
* Focus and tab: the server computes only what the browser can see. A hidden tab's values arrive when it becomes visible
  (`hdev_focus` with `tab`).
* Budget (measured in the test, 7.1): a live tick costs at most 0.3 ms per open panel (a kind's values are O(widgets),
  reading records already in memory); a live message is at most 1.5 KB; the largest spec (the Shelf Ward, the Galvanic
  String) at most 16 KB.

### 2.7 Acts, results and refusals

`hdev_act` runs the pipeline of 3.3. The answer is always one `hdev_result` (unless the message was malformed beyond
reading `pos`). Codes and their fixed texts (`panel_text.RESULT`, word-scanned):

| code | `ok` | text | counted in `devices.REFUSED` |
|---|---|---|---|
| `ok` | true | the verb's own line (`panel_text.DONE[kind.verb]`, e.g. "The draw clamps; nothing more is drawn.") | no |
| `holding` | true | "Hold it..." (with `need`) | no |
| `cancelled` | false | "You let go." / "The panel changed under your hand." | no |
| `stale` | false | "The panel had changed: look again." | yes (wave 0's "not offered", "no panel of this device open") |
| `bad` | false | "That cannot be set so." | yes ("bad arg") |
| `refused` | false | "Nothing happens." | yes ("not a declared player's verb", "hold out of order") |
| `precondition` | false | the verb's why ("Return the bowl first.") | no |
| `hold_short` | false | "You let go too soon." | no |
| `need_item` | false | "You need a hive sigil." / "You need a metal tool." / "You carry no food." | no |
| `cooldown` | false | "Not yet." (with `need`) | no |
| `wrong` | false | the lock's wrong line ("A dry clack: the tumblers fall back.") | no |
| `locked_out` | false | "It will not turn again yet." (with `need`) | no |
| `nothing` | false | "Nothing changes." (a dial asked for its current value, a loot tray emptied meanwhile) | no |
| `full` | false | "Your pack is full." (the item stays where it was) | no |
| `busy` | false | "Something else is under your hand." (a hold already running on this connection) | no |

The browser shows the text in the panel's result line (`.hv-result`, `aria-live` polite) for 4 s and, for `stale`, asks
for nothing: the live message that follows already carries the new state.

### 2.8 Holds (hold-to-confirm)

A verb declared with `hold` > 0 (0.5-5 real s) is worked by pressing and holding:

* `ph: "down"` - the guard (3.3 steps 1-5, the offer must include the verb) and the preconditions; then
  `Devices.holding[id(conn)] = {"dev", "a", "slot", "arg", "t0": real now, "need": hold}`; answer `holding` with `need`.
  A second `down` while one runs: `busy`.
* `ph: "up"` - must match the record (device, verb, place); if `real now - t0 >= need - 0.15` (a margin for the network),
  the preconditions are checked again and the effect runs; else `hold_short` and nothing happens.
* `ph: "cancel"` - the record dropped, `cancelled`.
* The record is dropped (and `cancelled` sent) when the panel closes, the player moves beyond 9 m or dies, or a live
  update takes the verb out of the offers (the device changed under her hand).
* Noisy holds (prising a crown, the overload's push) start their sound at `down` (an fx `hollow_hold_noise` with the
  verb's noise, broadcast within 32 m) - a Sentinel can hear the player at work.

The browser fills a ring round the key while held (`prog` from its own clock), sends `up` on release, and treats an
early release as a cancel (sends `up`; the server answers `hold_short`). Keyboard: hold Space or Enter (5.5).

### 2.9 Sequences: state, not counters

A sequence is an ordered list of steps, each a declared verb (or an automatic wait), with predicates over the device's
values:

```python
Seq("out", cls="release", on="slot", label="Let her up", steps=[
    Step("clamp",    done=lambda v: v["clamp"]),
    Step("ret",      done=lambda v: v["bowl_ml"] <= 1, run=lambda v: v["returning"], prog=lambda v: 1 - v["bowl_ml"] / 250),
    Step("withdraw", done=lambda v: not v["lines"], ready=lambda v: v["clamp"] and v["bowl_ml"] <= 1,
         why="Return the bowl first."),
    Step("free",     done=lambda v: v["occ"] is None, ready=lambda v: not v["lines"], why="Withdraw the lines first."),
])
```

* `v` is the same value dict the panel shows (2.5) for the place - the player and the guard judge by the same numbers.
* A step's state, recomputed with every live tick: **done** if `done(v)`; else **run** if `run(v)` (a process the step
  before started is still going: `prog` 0..1 shown as a gauge in the step); else **ready** if every earlier step is done and
  `ready(v)` (default: true); else **locked**, with `why` (or the first not-done earlier step's label: "Clamp the draw
  first.").
* **Only ready steps are offered** (3.3), so the order and the interlocks are the guard's, not the browser's.
* An automatic step (`auto`: the Bellows' "the bladder empties", the Inmost Heart's "wait for the sap to froth") has no
  verb: it is a run state with a gauge.
* Nothing is stored about a sequence: if the game reloads, if a second browser does a step, or if the hive undoes one (a
  Wright unclamps the draw), the next live tick shows the truth and the later steps lock again by themselves.
* Every step leaves the device in a state that is safe to stay in: a release sequence abandoned halfway leaves the draw
  clamped, the bowl returned or the mask off - never a woman worse off than before the first step (the fuzz test runs
  every prefix of every sequence, 7.2).
* Sabotage sequences abandoned halfway leave a visible partial state (a cracked valve, an open housing) that the hive's
  service rounds may find (3.9).

### 2.10 Glyph locks with deterministic patterns

Five lock types. Each has a server-side pattern derived from the hive's seed, never stored and never re-rolled, so the
world drawing (the clue on the device) and the panel always agree, and a test can compute the answer:

```
key  = "%d|%s|%s|%d" % (hive["seed"] & 0xffffffff, dev["id"], lock_id, epoch)      # ASCII only (asserted)
rand = panel_math.mulberry32(panel_math.fnv1a32(key))                               # util.js's rng and strHash, twinned
```

| type | the player sees | pattern | the answer (`arg`) | right when |
|---|---|---|---|---|
| `match` | 3 rings, each turning through the 6 glyphs of its zone (top, middle, bottom band, 2.13); the clue: a composite glyph (the three zone glyphs overlaid) cut into the device and drawn in the panel | `[floor(rand() * 6) for 3]` | `[g0, g1, g2]`, each 0-5 | equal |
| `order` | 3 (or 4) bone toggles marked with glyphs; the clue: the device pulses the toggles' glyphs in an order (0.8 s each, 1.6 s dark, repeating; the panel mirrors it) | Fisher-Yates over `range(n)` with `rand` (`for i = n-1 .. 1: j = floor(rand() * (i+1)); swap`) | the order pressed, a permutation of `range(n)` | equal |
| `timing` | a ring that dims and brightens (`0.78 + 0.22 sin`, period 2.4 s: never a flash) | phase origin `t0 = (fnv1a32(key) % 2400) / 1000` real s | nothing: the press itself | the server's own phase at receipt `((rt - t0) / 2.4) % 1` lies within 0.5 +- 0.22 |
| `pins` | the Carillon's drum: 3 rows x 6 pins, toggled freely in the browser | the three rows the hive's call patterns make (ECONOMY & MINDS' patterns, deterministic per hive) | the grid, 18 booleans | every row differs from its original in >= 2 pins, no two rows equal, every row keeps >= 2 pins |
| `align` | two rings to line up with a glowing line (the Mending Arbour's set) | `[round_d(0.15 + 0.7 * rand(), 2) for 2]` per break (`lock_id` = the break's part) | `[a1, a2]` in 0..1 | not a gate: the quality `1 - max(|a - t|) / 0.1`, clamped 0..1, scales the benefit |

Worked (checked against `util.js` in Node): seed 7741, device `h1:shelfward:3`, lock `grille`, epoch 0 - key
`7741|h1:shelfward:3|grille|0`, `fnv1a32` 2679737731, match pattern `[4, 3, 2]`; after a re-key (epoch 1) `[0, 3, 4]`;
`h1:spinneret:1` / `seal` / 0 - order `[1, 2, 0]`; `h1:vigil:5` / `loop` / 0 - timing origin 0.931 s.

Rules: three wrong answers shut the lock for 30 real s (`locked_out`, a dry clack: noise 0.15 within 16 m); `tries` reset
when it opens and on reload (runtime `Devices.lockrt`); `epoch` is saved (`dev["st"]["lk"][lock_id]`, default 0) and the
hive re-keys a lock (epoch + 1) when it finds it forced (3.9) - a new pattern, a new clue. The tile carries what the clue
drawing needs (`st.clue[lock_id]`: the composite's three indices, or the pulse order), so the device in the world shows
the same clue as the panel. A `hive_sigil` in the pack offers the lock's sigil verb where the kind declares one (the
Shelf Ward's niches): a 1 s hold, the key never used up.

### 2.11 Find (the census)

`hdev_find {pos, q, by, page, rid}` on a device whose kind declares `find` (the Tally Spindle: the whole hive's census;
the Shelf Ward: its gallery's tiers):

* The query: a string, stripped, at most 32 characters, printable only (else `bad`); `name` and `town` need at least 2
  characters ("Type at least two letters."); matched case-insensitively as a substring, accents folded
  (`unicodedata.normalize("NFKD")`, combining marks dropped).
* `by: "kin"`: rows are captives with a kin (`sm["kin"]`, `sm["partner"]`) whose name matches - "find the family of
  Mara Holt"; the row says whose kin ("kin of Mara Holt").
* What it reads: the census (`hive["census"]`, ECONOMY & MINDS' structure: band id -> `{"nid", "col", "deck", "dev",
  "pos", "t", "dim"}`) - only
  what the bands report: a woman without a band is not found; a dropped band reads where it lies; a dark vial reads its
  last place and "seen 2 h ago". The Shelf Ward's find reads its gallery's occupants (it holds them).
* Rows (`hdev_found`): `{"id", "band", "name", "town", "tone", "deck", "place", "ago", "pos": [x, z], "acts": [verbs]}` -
  at most 10 a page, sorted by name; `acts` are the row verbs offered for that row (the Tally: `dim` for a woman held,
  `silence` for one no longer held). The offers gain `(verb, 0)` with `ArgOffer("set", {bands on this page})`.
* "Mark on the map" is the browser's: it sends the existing `{"t": "map_marker", "x", "z"}` with the row's `pos`
  (`sim/travel.py:1112`) - no server verb.
* At most 4 finds a real second per connection (more: `busy`); a find costs at most O(captives of the hive) with no record
  loads.

### 2.12 Cosmetics, presets, reset

Cosmetic fields are declared per kind (`Cos(k, type, label, default, ...)`), sent in the spec's `cos`, changed with
`hdev_cfg` exactly as today (live preview in the browser, at most every 160 ms while dragging and once on release, a
dragged value never moved by an echo). Types and their cleaning (`panel_math.clean_cos`, the same rule in both languages,
like `display_cfg.clean_cfg`):

| type | fields | clean |
|---|---|---|
| `color` | `def` | a string `#rrggbb` (case-insensitive), lowercased; anything else keeps the current value |
| `swatch` | `def`, `list` (up to 8 colours) | as `color`, and it must be one of `list` |
| `range` | `def`, `lo`, `hi`, `step` (decimals from it) | a finite number (not a bool), clamped, `round_d` to its decimals |
| `check` | `def` | a bool, or 0 / 1 |
| `enum` | `def`, `list` | one of `list` |

v2's `clean_cfg` returns exactly the declared keys (missing ones at their defaults) - unlike wave 0's, which keeps unknown
current keys - and refuses a message with more than 32 keys. Cosmetics never reach a body, a mind or perception: they are
read only by the browser (and saved in `dev["cfg"]`). A cosmetic "volume" is what the player hears. Pulsing cosmetics stay
within the light rule (5.4): no cosmetic sets a rate over 2 Hz or a swing over +-22 %.

Presets (as the Display Stand's, per kind): built-in ones are code constants in the kind's table (2-3 each, section 4; their
names reserved); the player's own live on the player (`p.hdev_presets = {kind: {name: cfg}}`, at most 8 a kind and 64 in
all, names by `panel_math.preset_name` = the Stand's `presetName` rule, 1-24 printable characters), saved with the player
(`sim/player.py` `to_dict` / `from_dict` with `clean_hdev_presets`: unknown kinds dropped, each cfg cleaned by its kind's
`clean_cfg`). `hdev_preset`: `load` = `clean_cfg(preset, current)` then `touch(now=True)`; `save` = the device's current
cfg under the name (a built-in name refused: "That name belongs to a built-in preset."; the 9th of a kind refused: "You
can keep 8 presets for each kind."); `delete` (no device needed); `reset` = every field to its default. The answer is
`hdev_presets {kind, list}`; the cfg change reaches every browser by the tile (`hdev_state`).

### 2.13 Logs and the glyph script

**Logs.** A kind writes `Devices.log(dev, key, tone=0, **params)` (params: names, places and numbers only). The server
renders the translation from `panel_text.LOG[kind.key]` (a template with named fields; word-scanned) and the glyph line
from `panel_math.glyph_line(key, numbers)`; the entry `{"t", "g", "text", "tone"}` goes to the device's runtime log
(16 entries) and to open panels. Logs are not saved.

**The glyph script** (shared maths, so a test can check both languages agree; the strokes are drawn only by the browser):

* A glyph token is an int: `0..215` a composite glyph `(a, b, c) = (t // 36, (t // 6) % 6, t % 6)` - a top-band glyph
  `a`, a middle-band glyph `b` and a bottom-band glyph `c` overlaid; `216..221` the numerals 0-5 (the Hollow count in
  sixes); `222` a gap between words; `223` a minus sign.
* `glyph_word(key)`: `r = mulberry32(fnv1a32(key))`; `n = 2 + floor(r() * 3)`; `[floor(r() * 216) for n]` - a fixed alien
  word per log key, label or kind, the same in every hive (the player can learn to read "the stutter glyph":
  `glyph_word("stutter")` = `[81, 211, 203, 81]`; the Orrery's `glyph_word("Morauveth-Ulm")` = `[103, 18]`).
* `glyph_num(x)`: `x` rounded to an integer (`round_d(|x|, 0)`, the sign kept), base 6, most significant first, each
  digit `216 + d`, `223` first if negative, at most 6 digits (from 6^6 on: `[221] * 6`). `glyph_num(58)` = `[217, 219,
  220]` (1, 3, 4: 36 + 18 + 4); `glyph_num(-7)` = `[223, 217, 217]`.
* `glyph_line(key, nums)` = `glyph_word(key)` then, for each number, `222` and `glyph_num(n)`.
* The kind's alien name in the header: `glyph_word(alien_name)` with the name and its translation from `selection.json`.

**The strokes** (CLIENT draws them; the zone rule is the contract): a 5 x 5 grid, `y` down. Top band glyphs keep to rows
0-1, middle band to row 2 (ticks up to 1.6-2.4), bottom band to rows 3-4, so a composite splits back into its three parts
by eye - that is what makes a `match` lock solvable. A default set (polylines of grid points):

| zone | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| top (rows 0-1) | (0,0)-(4,0) | (0,1)-(2,0)-(4,1) | (0,0)-(1,1)-(3,1)-(4,0) | (1,0)-(1,1); (3,0)-(3,1) | (0,1)-(4,1); (2,0)-(2,1) | (0,0)-(4,1) |
| middle (row 2) | (0,2)-(4,2) | (0,2)-(1.5,2); (2.5,2)-(4,2) | (0,2)-(2,2); (2,1.6)-(2,2.4) | a ring at (2,2) r 0.5 | (1,1.6)-(3,2.4) | (0,2)-(4,2); (2,1.6)-(2,2.4) |
| bottom (rows 3-4) | (0,4)-(4,4) | (0,3)-(2,4)-(4,3) | (0,4)-(1,3)-(3,3)-(4,4) | (1,3)-(1,4); (3,3)-(3,4) | (0,3)-(4,3); (2,3)-(2,4) | (4,3)-(0,4) |

Numerals: a ring holding 0-5 dots on a pentagon (0: the empty ring). The glyph colour is the hive green; a glyph line is
never animated (no flicker of text).

### 2.14 Phrases and taps (fixed lists)

The player's words reach a held woman only as keys from fixed lists in `panel_text` (word-scanned; never free text):

| key | text | intended effect (the numbers are ECONOMY & MINDS' MindSpec) | offered by |
|---|---|---|---|
| `help` | "Help is coming." | hope +0.15 | Consoler, Inmost Heart |
| `hold` | "Hold on - not much longer." | fear -0.10 | Consoler, Inmost Heart |
| `name` | "Remember your name." | will +0.05 | Consoler, Inmost Heart |
| `look` | "Your people are looking for you." | hope +0.15 | Consoler |
| `breathe` | "Breathe slowly. You are not alone." | fear -0.10, the Heart's calm held more easily | Inmost Heart |

Taps on the Ganglion's palm plate: `hope` (long, short, long), `together` (three short), `wait` (two long); she feels it
(hope +0.10) and may pass it along the trunk (ECONOMY & MINDS: a `strike` rumour, their 7.6). How it reaches her: the
verb sets `ah["phrase_ev"] = key` (or `ah["tap_ev"]`), read on her next tick as the event word `phrase` (or `tap`) - the
frame's `gem_ev` pattern - and her MindSpec (economy_minds.md 7.2: the Consoler's `phrase` hope +0.15, the Heart's fear
-0.1 and hope +0.1) applies it; the key chooses the words she hears. Each phrase or tap verb: 60 clock s
cooldown per device, at most 6 a game hour, she must be in the world ("She is beyond your sight."); effects are bounded by
the mind's own caps.

### 2.15 A complete example: the Haem Orrery

The spec (abridged to one widget of each kind; the full table is 4.2.1):

```json
{"t": "hdev_open", "pv": 2, "pos": [512, 36, -88], "sig": "3be0c911", "kind": "orrery", "dev": "h1:orrery:2",
 "label": "Haem Orrery", "alien": {"name": "Morauveth-Ulm", "tr": "the turning red", "g": [103, 18]},
 "describe": "Three rings of dark glass turn over a reclined woman; her blood separates in them, the cells are kept, the rest goes back.",
 "slots": 1, "focus": 0, "tab": "held",
 "head": [{"w": "h.state", "type": "lamp", "label": "State", "states": {"run": ["drawing", 0], "idle": ["idle", 0], "halted": ["clamped", 1], "broken": ["broken", 3]}},
          {"w": "draw", "type": "gauge", "label": "Draw", "unit": "ml/h", "lo": 0, "hi": 60, "dec": 0,
           "marks": [{"v": 58, "label": "the hive's rate", "tone": 1}]},
          {"w": "h.who", "type": "readout", "label": "Held", "rows": [{"k": "name"}, {"k": "for"}, {"k": "doing"}]}],
 "tabs": [{"id": "held", "label": "Held", "icon": "body", "kids": [
     {"w": "vit", "type": "vitals", "label": "Vitals", "rows": ["hr", "bp", "spo2", "temp", "pain", "stress", "con"]},
     {"w": "hb", "type": "gauge", "label": "Haemoglobin", "unit": "g/dL", "lo": 9, "hi": 15, "dec": 1, "scope": "slot",
      "marks": [{"v": 11.0, "label": "the floor", "tone": 2}]},
     {"w": "d.gov", "type": "dial", "label": "Ring governor", "p": "gov", "unit": "x", "lo": 0.3, "hi": 1.0,
      "step": 0.05, "dec": 2, "dir": -1, "hive": 1.0, "lim": 0.3},
     {"w": "seq.out", "type": "seq", "s": "out", "cls": "release", "label": "Let her up", "steps": [
         {"id": "clamp", "a": "clamp", "label": "Clamp the draw"}, {"id": "ret", "a": "ret", "label": "Return the bowl"},
         {"id": "withdraw", "a": "withdraw", "label": "Withdraw the lines", "hold": 1},
         {"id": "free", "a": "free", "label": "Open the bands"}]},
     {"w": "a.override", "type": "button", "a": "override", "label": "Trip the bands", "confirm": "hold", "hold": 3, "cls": "release"}]},
   {"id": "machine", "label": "Machine", "icon": "gears", "kids": ["..."]},
   {"id": "hive", "label": "Hive", "icon": "hive", "kids": ["..."]},
   {"id": "tamper", "label": "Tamper", "icon": "warn", "kids": ["..."]},
   {"id": "looks", "label": "Looks", "icon": "appearance", "kids": []}],
 "cos": [{"k": "ring", "type": "color", "label": "Ring tint", "def": "#2f7a52"},
         {"k": "spoke", "type": "range", "label": "Spoke glow", "def": 0.6, "lo": 0, "hi": 1, "step": 0.05}],
 "cfg": {"ring": "#2f7a52", "spoke": 0.6},
 "presets": [{"name": "Hive", "builtin": true, "cfg": {"ring": "#2f7a52", "spoke": 0.6}}],
 "vals": {"h.state": "run", "draw": 58, "h.who": {"name": "Elsa Varn", "for": "1 h 20 min", "doing": "Enduring it, jaw set"},
          "vit": {"hr": 84, "bp": [112, 76], "spo2": 97, "temp": 36.6, "pain": 0.12, "stress": 0.41, "con": 1.0, "failing": null},
          "hb": 12.9, "d.gov": {"cur": 1.0, "range": [0.3, 1.0], "en": true, "why": null},
          "seq.out": {"st": [["ready", null, 0], ["locked", "Clamp the draw first.", 0], ["locked", "Return the bowl first.", 0],
                             ["locked", "Withdraw the lines first.", 0]]},
          "a.override": {"en": true, "why": null, "cd": 0}},
 "rt": 4821.35, "v": 17, "refresh": false}
```

The offers recorded with it: `{("clamp", 0): None, ("dial", 0): ArgOffer("dials", {"gov": (0.3, 1.0, 0.05, 2)}),
("override", 0): ArgOffer("hold", 3.0), ...}`. The player drags the governor to 0.6; the browser previews `draw` (ghost needle 35 ml/h)
and the `toll` and the note ("Hb 12.4 at the end, 2 h 10 min left") from `panel_math.orrery_proj`, and on release sends:

```json
{"t": "hdev_act", "pos": [512, 36, -88], "a": "dial", "slot": 0, "arg": ["gov", 0.6], "ph": "tap", "rid": 41}
```

The server: the guard (declared, open, offered, `0.6` within `0.3..1.0` on the step), then `new = clamp(0.6, 0.3, cur
1.0)`, the session's remaining volume scaled by `0.6 / 1.0` (her end time unchanged, 3.4), the exposure monitor (`draw_ml`
58 -> 35, `held_s` unchanged: no breach), `touch(dev)`. Answers:

```json
{"t": "hdev_result", "pos": [512, 36, -88], "rid": 41, "a": "dial", "slot": 0, "ok": true, "code": "ok",
 "text": "The rings slow; the draw eases."}
{"t": "hdev_live", "pos": [512, 36, -88], "sig": "3be0c911", "v": 18, "rt": 4823.1, "focus": 0, "tab": "held",
 "vals": {"draw": 35, "d.gov": {"cur": 0.6, "range": [0.3, 0.6], "en": true, "why": null}, "toll": 0.6}}
```

The dial's range is now `0.3..0.6`: it cannot be turned back up by the player (only a Wright's service resets it to the
hive's setting, ECONOMY & MINDS' `service`).

### 2.16 The legacy adapter

A kind without a v2 `controls` table (any kind during the waves; the 14 existing ones until their tables land) gets one
from its v1 hooks, so there is one renderer: header = state lamp + power; Held = the generic vitals, the kind's `vitals()`
as readouts, `free` per place as a button (confirm `arm`); Machine = `st` as readouts (keys sorted, numbers to 2
decimals); Tamper = every other `actions()` entry as a button (its class from `Kind.verbs`); Looks = `fields()` as `cos`.
The adapter never invents a verb: it shows only what `actions()` offers and wave 0 declared.

---------------------------------------------------------------------------------------------------------------------

## 3. The verb guard v2: what the player may do, enforced

### 3.1 The classes, as rules on what a verb may change

| class | may change | may never | examples |
|---|---|---|---|
| `info` | nothing in the hive; the player's own map marker or notes (both done by the browser) | any record | (find is a message, not a verb; marks are `map_marker`) |
| `care` | her state toward comfort: a rate down toward its floor, a warmth up toward its cap, water given, a pause, a mask lifted, a hum silenced, a phrase heard; the device's dials in their safe direction | start, restart, raise a rate, lengthen her session, move anyone in | `ret`, `ease`, `unmask`, `speak`, every dial |
| `sabotage` | the device's ability to work (a stop, a jam, a break), the hive's knowledge, stock or lines | any occupant's exposure upward (3.4); break with anyone at risk (3.5) | `jam`, `cap`, `cloud`, `weight`, `ov_push` |
| `release` | a step toward her freedom, or her freedom (the framework's `free_slot_by`) | leave any of her body in the device (the RX rule, 3.7) | `clamp`, `withdraw`, `free`, `override`, `open_tier` |
| `loot` | an item from the device's tray, rack, crop or capsule into the player's pack | the care reserve (gel, water, salt, haem kept for the herd); anything she wears | `flask`, `tray`, `goods`, `back` |
| `cosmetic` | `dev["cfg"]` only (by `hdev_cfg` / `hdev_preset`, never `hdev_act`) | anything a body, a mind or perception reads | colours, glows, what the player hears |

A sequence's steps keep their own classes (the Harvest Frame's release begins with `halt`, a sabotage step); the
sequence's class is what it is for. The hive's own levers stay declared `"hive"` and are never offered (`unjam`,
`restart`, `retune`, `rekey`).

### 3.2 Declaring the controls (one table per kind)

Each kind declares one `controls` table in its module (`dev_<kind>.py`), compiled at registration (`@register` calls
`panel.compile_controls(cls)`), from which the framework derives `Kind.verbs` (wave 0's class map: `{verb: class}` for
every declared verb, `"dial": "care"` when it has dials, `"override": "release"` and `"ov_open"`, `"ov_push":
"sabotage"` when the kind opts in, plus its `"hive"` verbs), the spec's structure, the offers and the checks:

```python
from .panel import Controls, Wd, Dial, Verb, Seq, Step, Lock, Cos

controls = Controls(
    head=Wd.gauge("draw", "Draw", src="pm:orrery_rate(p.gov, hive.power)", lo=0, hi=60, unit="ml/h",
                  marks=[(58, "the hive's rate", 1)]),
    tabs={"held": [Wd.gauge("hb", "Haemoglobin", src="med.hb", lo=9, hi=15, dec=1, marks=[(11.0, "the floor", 2)]), ...],
          "machine": [...], "hive": [...], "tamper": [...]},
    dials=[Dial("gov", "Ring governor", unit="x", hive=1.0, lim=0.3, step=0.05, dir=-1, on="device",
                apply="scale_session")],
    verbs=[Verb("ret", "care", on="slot", label="Return the bowl",
                when=lambda c: None if c.v["bowl_ml"] > 1 else "The bowl is empty.",
                do="do_ret"),
           Verb("weight", "sabotage", on="device", label="Shift the counterweight",
                when=lambda c: None if c.v["bowl_ml"] <= 1 and (c.v["clamp"] or c.empty) else
                "Only with the bowl empty and the draw clamped.",
                do="do_weight", alarm=Alarm(now=0.10, noise=("shriek", 0.9))),
           Verb("flask", "loot", on="device", label="Take a Haem Flask", when=..., gives=("haem_flask", 1), take="rack")],
    seqs=[Seq("out", "release", on="slot", label="Let her up", steps=[...])],
    override="Trip the bands", overload=True,
    cos=[Cos("ring", "color", "Ring tint", "#2f7a52"), Cos("spoke", "range", "Spoke glow", 0.6, lo=0, hi=1, step=0.05)],
    presets={"Hive": {...}, "Garnet": {...}, "Smoked": {...}},
    logs={"floor": "The draw stopped at her floor (Hb {hb})", ...},
    exposure=("draw_ml", "held_s"),
)
```

Every `Verb` declares: `v` (the name), `cls`, `on` (`device`, `slot`, `row`: a find row, `pair`), `label`, `when(c) ->
None | why` (the precondition, on a context `c` with `c.v` the values, `c.n`/`c.sm` the focused woman, `c.empty`,
`c.player`), `do` (the name of a kind method `do_<v>(H, hive, dev, slot, arg, by, conn) -> panel.Done | why`, or a
framework effect: `take=` for loot, a step's `run`), `arg` (an `ArgSpec`, below), `hold` (real s), `cd` (a cooldown in clock
s, per device and place), `needs` (`"sigil"`, `"metal"`, `"metal_or_plate"`, `"food"`, `"empty"`, `"safe_circuit"`),
`alarm` (3.9), and for loot `gives=(item, n)`.

**Dials** are framework-applied care: `Dial(p, label, unit, hive, lim, step, dir, on, apply)` where `apply` is
`"plain"` (the kind's procedure reads `panel.dial(dev, p, slot)`) or `"scale_session"` (also rescales the session's
remaining yield, 3.4). Their one verb is `dial` with `arg = [p, value]`.

`ArgSpec` kinds: `num(lo, hi, step, dec)` (dials: computed live, 3.3), `pick(fn)` (a member of a set the live values
offer: a chime, a vein, a tray index, a flask, a find row's band, a phrase key, a food item key), `glyphs(n, k)` (a match
lock), `order(n)` (a permutation), `grid(r, c)` (pins), `align(n)` (n numbers in 0..1), `pair(a, b)` (two picks: the
Throatway's capsule and target).

### 3.3 Offers v2, and the order of refusal

`send_open` and every live tick compute, for the connection's view (header, visible tab, focused place, last find page),
the set of enabled verbs and their arguments:

```python
Offer(anchor=(x, y, z), sig="3be0c911", focus=0, tab="held",
      entries={("clamp", 0): None,
               ("dial", 0): ArgOffer("dials", {"gov": (0.3, 1.0, 0.05, 2)}),     # live: [lim, cur] or [cur, lim]
               ("override", 0): ArgOffer("hold", 3.0),
               ("dim", 0): ArgOffer("set", frozenset({"b:h1:17", "b:h1:22"})),    # the Tally's last page
               ...})
```

`Devices.offers[id(conn)]` holds it; `verb_slot` (wave 0) still maps a device-level verb (`slot` null) to place 0. The
refusal order for an `hdev_act` - the first that fails answers:

1. **Not declared** - `safe_verb(k, a)` false (any other word, a verb of another kind, a `"hive"` verb): `refused`,
   counted (wave 0's reason).
2. **No panel** - no offer on this connection, or another anchor: `stale`, counted (wave 0).
3. **Not offered** - `(a, place)` not in `entries` (disabled, not ready, another place, another tab): `stale`, counted.
4. **Bad argument** - the `arg` does not fit the entry's `ArgOffer` (type, length, range, step, set membership; NaN,
   Infinity, bools as numbers, strings as numbers, nested junk): `bad`, counted as "bad arg".
5. **Hold out of order** - `up` without a matching `down`, `down` on a verb without `hold`, `tap` on a hold verb: `refused`,
   counted as "hold out of order".
6. **Precondition now** - `when(c)` is evaluated again on the state at receipt (the state may have changed since the
   offer): `precondition` with its why. Not counted.
7. **Item** - `needs` a sigil, a metal tool, food or a plate the pack does not hold: `need_item`.
8. **Cooldown** - `cd` running: `cooldown` with `need`.
9. **Lock** - a lock input: `wrong` (tries + 1), `locked_out` after the third.
10. **Effect** - the framework or the kind applies it; `nothing` if nothing changed; `full` if the pack is full (the item
    stays put).

Then the alarm (3.9), the exposure monitor (3.10), `touch(dev)`, the live update and the result. Steps 1-5 never reach the
kind (as wave 0); steps 6-10 run in the panel engine with the kind's `when` and `do`. A refusal at 1-5 answers `stale`,
`bad` or `refused` and re-sends nothing else (wave 0 re-sent the whole panel; the next live tick is enough).

**Dial arguments, judged twice.** The offer says `range = [lim, cur]` (down dials) or `[cur, lim]` (up dials) at the time
it was sent; at receipt the engine recomputes `cur` and takes `new = quantise(clamp(arg, lim, cur))` (down) or
`clamp(arg, cur, lim)` (up). An argument on the wrong side of the limit is `bad`; one on the wrong side of the current
value (the dial moved since: another browser, the hive's retune) is clamped to `cur` and answers `nothing`. A dial can
therefore never move against its safe direction, whatever the browser sends and whenever.

### 3.4 The monotone-safety invariant

**Exposure.** Every holding kind implements

```python
def exposure(self, H, hive, dev, slot, n, sm):        # -> {component: float >= 0}
```

what the device will do to the woman in `slot` over the horizon `h = min(1 game hour, end_t - now)` given its state now
(dials, running flags, the session plan, the hive's lines and power), closed form (it is called in the act path and in
tests: no record loads, no randomness). Components (`EXPOSURE`, 6.2): `draw_ml`, `plasma_ml` (ml drawn, net of what is
returned within the horizon), `strain`, `energy` (drained), `hoarse`, `hush`, `bone` (leached), `fever` (degree-hours over
37.5 C), `cold` (degree-hours under 36.0), `heat` (degree-hours of air over 40 C), `pain` (the floor the device imposes),
`sed` (sedation imposed), `nausea`, `head`, `eye`, `nerve`, `hand`, `pressure` (sleeve or cage), `field` (charge on her),
`fear` (stimulus: the startle), `thirst`, `hunger` (added), `paced` (breath paced away from her own), `dose` (a pending
dose), `ache`, `reading`, `voice` (forced speech), `lancet`, `grip`, `spo2` (test load), and `held_s` = `max(0, end_t -
now)`, capped at a game day. Each kind lists the components it uses (section 4); the rest are 0.

**The invariant (I-MS).** For every player verb `v` applied to state `S` giving `S'`, for every device `d` in the hive and
every place `s` occupied in both `S` and `S'`:

    exposure_S'(d, s)[c] <= exposure_S(d, s)[c] + eps(c)      for every component c,
    eps(c) = 1e-6 x max(1, exposure_S(d, s)[c])

and, besides: (a) no place goes from empty to occupied; (b) no procedure flag of any device goes from False to True (no
start, no restart) - each kind lists them in `Controls.procedure`, the state keys whose truth means its procedure acts on
someone (the Orrery's `drawing`, the frame's `on`, the Lung's `pacing`, the Carousel's `turning`, a crowned kind's
`working`), while a care process it starts (a bowl returning, a vapour purging) is not one; (c) no `end_t` increases;
(d) every dial moves only in its safe direction; (e) for `info` and
`cosmetic`, `S'` equals `S` on every hive record but `dev["cfg"]`. Release verbs are judged on the other occupants (the
freed woman's place is empty in `S'`).

**The ease rule.** A dial takes `new = clamp(arg, lim, cur)` (down) - so it is never above the current rate and never below
the kind's floor - or `clamp(arg, cur, lim)` (up: a warmth toward its cap). The player cannot turn it back; the hive's
`retune` service (a Wright, ECONOMY & MINDS) can. For `apply="scale_session"` dials the session's remaining planned yield
is scaled by `new / cur` at the same moment, so the session ends when it was going to, having taken less:

    remaining_yield' = remaining_yield x (rate(new) / rate(cur));    end_t unchanged

**The session clock (a framework rule this invariant needs; owner of the numbers: ECONOMY & MINDS).** Every holding kind
returns `Kind.session_s(H, hive, dev, slot, med) -> clock s`, the planned length of a session; the framework stores
`end_t = now + session_s` in her hold (`ah["end_t"]`, mirrored to the index's taken record for the background) when the
session starts (on `put`, `put_record`, or when the kind starts a new session on its own clock), and only ever lowers it.
At `end_t` the framework treats her like the vital floor's soft mark: `Kind.ease` instead of `Kind.tick` (nothing more is
done to her) and `cantor.ask(H, hive, dev, nid, "done")`. Without it, easing a rate would stretch the time to a rotation
threshold - a longer hold. With it: thresholds (strain 0.55, a plasma deficit, a volume) can only end a session sooner;
the planned lengths are the session caps (below); a care verb such as "Cancel the collection" or "Ease her seat" sets
`end_t = now`.

Planned lengths come from ECONOMY & MINDS' registry (economy_minds.md 4.4 R3, `KindSpec.session`), not from this design:
`end_t = start + cap_h x GAME_HOUR` for `session`, `pass`, `appointment` and `shift` kinds (a shift: 8 game hours by the
roster); a session capped by a volume (the Orrery's 290 ml, the Bellows' 300 ml, the frame's 800 ml) takes its cap as the
volume at the hive's rate when the session starts (the Orrery: 5 game hours); a `stay` kind uses its own cap (the Orchard's
20 game hours) and a player verb only ends it sooner; a `transit` is the trip plus at most a game hour waiting at an
unmet arrival; `hold` kinds (the Shelf Ward, the Transport Rack) have no clock, and nothing a player verb does changes how
long they hold anyone. One interaction needs the hive's side: a Hush Cradle whose vapour the player purged must not keep
her for want of hush (today's rested test needs hush >= 0.35) - the rested test waives the hush mark for a purged stay
(section 8).

**What the invariant does not cover, and why that is the hive's.** After a sabotage the Cantor reacts (pulls rowers to the
stair, staffs the Galley when sap falls); those are new decisions by the hive, each going through the same framework
rules (target_ok, the vital floor, the session clock), not effects of the verb. The invariant is about the state the
verb leaves.

### 3.5 Sabotage: stops, quiet sabotage, breaks, and the trap rule

The decisions allow sabotage "only with nobody held, or after a safe release". Applied, exactly: **a sabotage's effect may
reach the device, the hive's lines and its knowledge, never her body.** Where she is held, whatever acts on her is released
safely first - either as the verb's precondition (the bowl empty and the lines out before the Orrery's counterweight
shifts; the line withdrawn before the Bellows back-flushes; the device empty before an overload) or as the sabotage's own
first effect, designed into the kind by the selection (a stop that brakes smoothly so nobody stumbles; the Choir Lung's
masks decoupled before its valves close; the Ganglion's plates dark before its rod touches the core; the Galvanic pile
spent into its own rod; the Spark Gallery's charge bled through the ground chains). I-MS (3.4) is the test of it: no
sabotage leaves any occupant's exposure higher.

| kind of sabotage | allowed with people held? | condition | examples |
|---|---|---|---|
| **stop** - a procedure paused or ended, braking smoothly | yes | the stop never raises exposure (I-MS) and never traps anyone | `halt` (frame), `jam` (stair, dynamo: v2 brakes over 2 s), `uncouple`, `still` (lung), `open` (galvanic), `brake` |
| **trap stop** - a stop of a carrier people stand on, walk on or are cuffed to | no: **the carrier must be empty** (or every cuff open) | the trap rule: a jammed wheel, floor or hub would keep them there until a Wright comes | Carousel `jam`, Lavage `jam`, Drover `jam` |
| **quiet** - the hive's knowledge, plans, stock or reels spoiled | yes | it touches no body | `cloud`, `salt`, `wipe`, `smear`, `scramble`, `false` sum, `muffle`, `tangle`, `dim`, `silence` |
| **line** - a hive line cut or bled | yes | its effect on every other occupant passes I-MS because ECONOMY's care floor holds: "shortfalls never reach care" (cisterns' drinking reserve; the power of the cradles, the Orchard and the Somnarium; the Shelf Wards' warmth; the vines' base refill) | `valve3` (lung), `closecock` (heart), `openv` (galley), `bleed` (throatway), `rod` (ganglion), `open` (galvanic), `jam` (stair) |
| **break** - the device damaged | **only empty, or after a safe release**: no circuit of hers open (bowl, lines, bladder) | `needs="empty"` or `"safe_circuit"`, checked at offer and at receipt | `weight` (orrery), `backflush` (bellows), `crack` (censer), `jaw` (maw), `ov_push` (overload) |

Sabotage that would take something from the herd is not offered at all: nothing sabotages a Nutrient Vine, the Orchard,
the Arbour, the Somnarium's care, the cisterns' reserve or a Hush Cradle; the Tally's tangle and the Carillon's wedge are
offered because care rounds and food calls fall back to the Keepers' own checks and the spouts (an interface ECONOMY &
MINDS must keep, section 8; the fuzz's twin-hive test checks it).

### 3.6 Overload (the generic break)

A kind with `overload=True` (section 4 marks each) gets the sequence `overload` "Overload it" on its Tamper tab:

1. `ov_open` "Open the governor housing" (sabotage, hold 1 s, needs empty).
2. `ov_push` "Push the governor past its stop" (sabotage, hold 3 s, needs empty; a rising whine from `down`).
3. *the fuse* (automatic, 5 clock s: "Stand clear"): if the device is still empty when it ends,
   `Devices.break_device(hive, dev, why="overload", by=player)` (ECONOMY's broken state, regrown by Wrights with bloom and
   clot-silk); fx `hollow_overload` (sparks, a shriek; flash-free), noise 1.0 "bang", alarm +0.15. If anyone is put in
   during the fuse, the governor drops back: nothing breaks.

Care kinds (the Shelf Ward, the Orchard, the Arbour, the Somnarium, the Hush Cradle, the Transport Rack) and the Nutrient
Vine, the Palate, the Lithic Cocoon (no governor: it holds without power), the Inmost Heart and the Cantor's dais are never
overloaded.

### 3.7 Release: the RX rule, override, mass release, the NPC menu

**The RX rule.** `Devices._leftovers` (wave 0's "every way out runs the leftovers") calls, for every way out, the new hook
`Kind.give_back` and then `Kind.on_free`; `give_back` returns to her, before she is out, everything the device holds of her
body - the
Orrery's bowl, the Spinneret's circuit, the Thorn's press, the Bellows' bladder, the Bloom's circuit, the Orchard's line,
the Harvest Frame's gland - for every `how` (freed, rescued, power, floor, transfer, intake, capture, admin, gone), in
the world onto her body, out of it onto her blood clock (`dev_cradle.rinse`-style). The one exception is `death`, where
nothing is returned. This changes the frame: today `on_free` leaves the gland's blood in the gland for any `how` but
`transfer` and `floor` (`dev_frame.py` at 7f1df70); v2 returns it always. A test proves it per kind (7.1).

**Override.** Kinds with a multi-step release offer `override` (release, hold 3 s, on the focused place) with the kind's
label (section 4): `Kind.emergency(H, hive, dev, slot)` performs every step's effect at once in a safe order (stop,
return, withdraw, open - as a power loss does), then `free_slot_by(..., how="freed")`; noise 0.6 "clatter" within 24 m,
alarm freed +0.35 and +0.05; the device is left stopped (`ECO.sabotage(H, hive, dev, "stop", by)`: idle, holding nobody
new, until a Wright's restart chore). The sequence is the quiet way, override the loud one; both always end with her body
whole.

**A way out, always (I-OUT).** For every occupied place, while the panel is open, some sequence of offered verbs, with
waits of at most 30 real s (a lock's cooldown, a bowl draining), frees her. Section 4's checker proves it statically for
every kind; the fuzz proves it dynamically.

**Mass release.** `open_tier` (Shelf Ward, a sigil, 3 s), `catch` (Lavage), `all` (Drover, a sigil), `both` (Twin Yoke): each
frees every occupant; alarm `0.35 + 0.10 x (n - 1)`, capped at 1.0, one `on_alarm("freed")` per woman.

**The NPC menu.** `hooks.menu` keeps "free" with the kind's label; for a kind whose release is a sequence, the menu entry
carries `"free_panel": true` and the browser sends `hdev_open {pos: her device, focus: her place, tab: "held"}` instead of
`npc_action free`; `manager.free_person` refuses (with a notice) a direct free for such kinds. Rescuers (town watch) keep
`free_slot_by`: the RX rule makes their pull safe.

### 3.8 Items the verbs need and give

* `hive_sigil` (`needs="sigil"`): carried, never used up (the Shelf Ward's `sigil` and `open_tier`, the Drover's `all`).
* A metal tool (`needs="metal"`): an inventory item whose tags include `metal`, or whose category is `tool` or `weapon`
  with a material tag in `copper bronze iron steel tin silver gold` (`items.py` tool materials) - not used up (the
  Ganglion's `cap` and `rod`).
* `needs="metal_or_plate"`: one such item or a `chitin_plate`, **used up** (it stays in the Galvanic bypass).
* `needs="food"`: a food item the player carries, chosen by `arg` from the offered keys, used up (the Palate's `feed`).
* Loot: `I.make(key, n)` into `p.inv.add`; a leftover means the pack was full: the device keeps it and the answer is
  `full`; `push_inventory(conn)` after a change. Items are the selection's 13 new keys and the reused ones (`lumen_cell`,
  `thrall_crown`, `hollow_gel`, `salt`, `splint`, gems, the loom's parts); "Take back what it took" (the Maw) and the
  Lexicon Well's tray give the very stolen items, owner tags kept.
* The care reserve: verbs that use the hive's gel, water, salt or haem (`spouts`, `full`, `transfuse`, `gel`, `salt`,
  `bowl`) draw as a non-care consumer (`ECO.draw(hive, res, n, care=False)`, economy_minds.md 2.9-2.10: care is drawn first
  and in full, so a player's draw can never take what the herd's care needs) and are offered only while `ECO.view(hive)`
  shows stock above the reserve and no care debt for that resource.

### 3.9 The alarm, sabotage records and discovery

**One door.** `devices.raise_alarm(H, hive, why, level, by, nid=None, pos=None, noise=None)`: if `by` is the player and
`player_hidden(H.s)` (creative mode), it does nothing at all; else `hive["alarm"] = clamp(alarm + level)`, `noise` ->
`H.s.npcs.hear_noise(pos, loud, kind, by)`, and `alien_mind.on_alarm(H, hive, why, nid, by, pos)`. `manager.on_freed`, the
frame's `halt`, the dynamo's `jam` and the organ's chord move to it (today they add the level even in creative mode).

**The table** (levels on the existing scale: freed 0.35, decay 1/600 a clock s):

| what | level now | noise | minds (`on_alarm` why) | later |
|---|---|---|---|---|
| info, care, cosmetic | 0 | holds that make a sound (2.8) | - | care dials found eased by a Wright's service are retuned, no alarm |
| release: one woman | 0.35 | - (override: 0.6 "clatter", +0.05) | `freed` | - |
| release: n women at once | 0.35 + 0.10 (n - 1), max 1 | - | `freed` per woman | - |
| release: the Inmost Heart cut down | 0.35 + 0.30 | the heart stops (heard on every deck) | `freed`, `heart` (every unit freezes) | - |
| loud sabotage (a jam, a crack, a shriek, a burst) | the verb's (0.05-0.15) | the verb's (0.3-1.0) | `noise` at the device | - |
| line sabotage felt hive-wide | 0.10-0.15 | - | `breath` (lung), `pressure` (throatway), `nerve` (ganglion), `blind` (vigil) | - |
| quiet sabotage | 0 | - | - | found: the verb's `found` level (0.03-0.10), `on_alarm("sabotage")` |
| loot | 0 | prising a gem 0.2 | - | missing goods found +0.03-0.05 |

**The lasting effect** of a sabotage or loot verb is ECONOMY & MINDS' (economy_minds.md 2.11): the verb's `do` calls
`ECO.sabotage(H, hive, dev, effect_key, by)` or `ECO.take_loot(H, hive, dev, key, by)` with the key of section 8.1, and
those apply the effect only - the alarm, now or when found, is raised here through `raise_alarm` with the levels of this
design (R7's levels were provisional, as R7 says), so nothing is raised twice and creative mode stays silent in one place.

**Sabotage records.** A sabotage verb with a `found` level writes `dev["sab"][verb] = {"t": now, "by": player id, "lv":
found}` (saved; never written in creative mode). `devices.found(H, hive, dev, verb, by_unit)` - called by ECONOMY &
MINDS' discovery (a Wright's service at the device, the Cantor reading a failed mission, a Keeper reading a frozen
census; out of the world at the next service round) - raises it (`why "sabotage"`, `by` the recorded player id, at the
device), pops the record, and re-keys any lock that was forced (`epoch + 1`).

### 3.10 The runtime monitor

After every effect a player verb reached, the engine compares `exposure()` before and after for every occupied place of
the device (cheap: at most 10 places, closed form). A breach (I-MS) is counted in `devices.MONOTONE[(kind, verb)]`,
noted once (`errors.note`), and every framework-applied change of that act (dials, latches) is undone; the result is
`refused`. The tests fail on any count (7.1); in a player's game it can only ever make a lever do less.

### 3.11 The invariants the tests prove

| id | invariant | proved by |
|---|---|---|
| I-DECL | every verb a kind offers is declared with a class in `VERB_CLASSES`; every widget's verb is declared; every sequence step's verb is declared | `test_hollow_panel` (all 47 tables) |
| I-GUARD | nothing undeclared, unoffered, ill-argued or out of hold order reaches a kind's `when`/`do` or changes any record | `test_hollow_safety.sec_verbs` (extended with args and phases), the fuzz |
| I-MS | the monotone-safety invariant (3.4) for every verb, every argument, every state, every occupant in the hive | the fuzz (7.2) |
| I-OUT | a way out for every occupied place, always | the checker (static) and the fuzz (dynamic) |
| I-RX | every way out returns what the device holds of her body | `test_hollow_panel` per kind, through each `how` |
| I-PREFIX | every prefix of every sequence leaves her no worse than before its first step | the fuzz |
| I-TRAP | trap stops are offered only on an empty carrier | the fuzz (an occupied carrier never offers them) |
| I-CARE | after every line or quiet sabotage, no occupant anywhere in a twin hive does worse over a game hour | the fuzz's twin-hive test |
| I-QUIET | `info` and `cosmetic` change nothing else | the fuzz (deep record compare) |
| I-ALARM | every alarm from a panel act goes through `raise_alarm`; creative mode raises nothing and records nothing | `test_hollow_panel`, `test_hollow_creative` |
| I-PARITY | `panel_math.py` and `panel_math.js` agree bit for bit | `test_hollow_panel_math` |
| I-WORDS | every label, why, text, log template, phrase and preset name passes the word scans | `test_hollow_panel` (and G6) |

---------------------------------------------------------------------------------------------------------------------

## 4. Every kind's controls

### 4.0 How to read the tables, and what every panel has

**What every panel has (the framework adds it; the tables below list only the kind's own):**

* **Header (sticky):** the label; the alien name in glyphs over its translation (new kinds); `h.power` (the deck's power
  band, `ECO.band(hive, dev)`: full, dim, shed, release, failed - with `ECO.power_at` as a number); `h.state`; the kind's **header gauge** (each table's
  first line); `h.who` - the focused woman's name, held for (game time, the Stand's `heldFor`), what she is doing (her
  mode's words, live from the snapshot), and "Failing: <vital>" when the vital floor has eased her device.
* **Held tab** (holding kinds): `slots` (the slot map, multi-place kinds: click or 1-9/0 to focus), `vit` (the vitals
  block: pulse, blood pressure, SpO2, temperature, pain, stress, consciousness - plus fear, energy, thirst, hunger, blood
  when the kind lists them), `toll` ("Load on her": the kind's load formula in shared maths, words Idle / Light / Steady /
  Heavy / At the limit; previewed live while a dial is dragged), `mode`, the kind's held widgets, its care levers, its
  release sequence `seq.out` and, when it has one, `a.override` (a 3 s hold).
* **Machine tab:** the kind's machine widgets and its device dials (`d.<id>`). A dial that acts on her - every dial of a
  one-place kind, and every `on: slot` dial - sits in the Held tab instead, under her vitals, so the player sees the
  effect where it lands.
* **Hive tab:** `lines` (what it makes and eats, with levels, from ECONOMY's line table), `alarm`, `log` (the telemetry,
  glyphs over translations), and the kind's hive widgets.
* **Tamper tab:** the kind's sabotage (buttons, sequences, locks) and, when allowed, the `overload` sequence (3.6).
* **Looks tab:** the cosmetic fields, the presets (built-in and the player's own: load, save, delete), Reset.

**Columns.** *Widgets*: the tab, the id, the type (2.4), the label, the source (2.5) and notes (ranges, marks). *Dials*:
the id, `on` (`device` or `slot`: one value for each place), the unit, the hive's setting (where it starts and where a
Wright's retune puts it back), the limit (the floor of a down dial, the cap of an up dial), the step, the safe way, and its
effect (each dial also needs the kind's procedure to read it). *Verbs*: `on` (`device`, `slot` = the focused place, `row`
= a find row); "offered when" lists the precondition (the engine shows the why when it fails); "does" names the state
change (keys as the economy names them - ECONOMY & MINDS may rename the keys, not the behaviour); "alarm" in the 3.9
scale ("found +x" = raised when the hive discovers it); "hold" in real s. *Sequences*: steps in order, each "done when"
(a predicate over the panel's values), its interlock when it is more than "the step before is done", and the process it
runs (a gauge in the step). *Locks* (2.10). *Looks* and *built-in presets*. *Exposure*: the `Kind.exposure` components the
kind uses (3.4) and its load formula. *Log keys* with their translation templates (`panel_text.LOG`).

Every verb listed is also, implicitly: refused unless offered (3.3), passed through the exposure monitor (3.10), and
answered with `hdev_result`. `free` always calls `free_slot_by` (and so the RX rule and `on_freed`). Cooldowns are per
device and place, in clock time.

### 4.1 Deck 1 (local -15): The Fold

#### 4.1.1 `carousel` - Grading Carousel (Ithaerek-Varr, 'the turning that weighs')

- **Holds** 6 (standing; slotmap `ring6`); **where** deck 1, the Intake Hub; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Trip her cuffs".
- **Header gauge** `pace` gauge "Wheel" - st.pace: ratchet swings a game hour, 0-12 - marks 4 'hand-turned' (torque under 0.3); lamp words turning / halted / jammed / hand-turned.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | The ring | per cradle: name, station (glyph + word), bound-for gate, vial tone | ring of 6, rotating with st.angle; empty cradles dim |
| held | `station` | lamp | Station | s.station: plate / lancets / horn and grip / bell / pane / bander | a line of what it is doing to her now |
| held | `card` | bars | Grade card | med.grade: build, stamina, voice, nerve, mind (0-1) + s.verdict | each bar shows its confidence as a hatched tail; verdict: 'bound for the blood gate (Haem Orrery)' |
| held | `ledger` | readout | Ledger entry | ledger[nid]: blood type, Hb, platelets, titre, marrow, hygiene, tone, hush | 'read 2 days ago' - a stale entry is drawn as a guess (italic, +-) |
| held | `read` | readout | Read her | fn:read_her - home town; kin held here and where (up to 4 rows) | a lead for the player; rows name the device and room, never a guess |
| machine | `ring` | ring | Stations | st.angle, st.halt, st.jam; per station: which cradle, what it tests | the six stations round the wheel as a ring diagram |
| machine | `torque` | meter | Line shaft | line.torque (0-1) | mark 0.3: a Keeper hand-turns it below |
| machine | `bands` | readout | Bander | st.bands spare bands in the magazine |  |
| hive | `gates` | readout | Out-gates | st.sent: today's count per gate (ward, blood, quiet, works, atelier, rest) |  |
| hive | `reflex` | meter | What it teaches | study.reflex, study.anatomy (0-1) | tooltip: every new subject teaches the Reapers how people flinch |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `lancet` | Lancets | device | drops | 5 | 1 | 1 | down only (floor 1) | fewer fingertips pricked a test; the blood readings carry less confidence |
| `horn` | Breath horn | device | x | 1 | 0.4 | 0.1 | down only (floor 0.4) | a shorter breath test (it still stops at SpO2 94); stamina reads uncertain |
| `grip` | Grip bulb | device | x | 1 | 0.4 | 0.1 | down only (floor 0.4) | a lighter pull; stamina reads uncertain |
| `bell` | Startle bell | device | x | 1 | 0.2 | 0.1 | down only (floor 0.2) | a softer sound: her fear spike x bell; nerve reads uncertain |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `halt` | care | device | Halt the wheel | the wheel turns, not jammed (else: "The wheel is still.") | st.halt: it stops at the next station; every test pauses; a Keeper re-engages it on its round (no alarm: care) | - | - |
| `mute` | care | device | Mute the startle bell | not muted (else: "The bell is muted.") | st.mute: no startle for anyone; nerve unread (the Cantor's gentlest default); a Wright unmutes it | - | - |
| `cloud` | sabotage | slot | Cloud her ledger entry | occ and her entry is under 3 game days old (else: "Her entry is already old.") | ledger[nid].t -= 3 game days: stale, read as a guess; the Cantor falls back on its gentlest default for her | found +0.05 when she is re-graded | - |
| `jam` | sabotage | device | Jam the ratchet | empty and not jammed (else: "Someone stands on the wheel: it must be empty.") | st.jam: no grading until a Wright frees it | +0.10, noise 0.8 'bang' | - |
| `lock` | release | device | Lock the ratchet | the wheel not locked (else: "The ratchet is locked.") | st.locked: the wheel swings to its next rest (up to 4 s) and locks; every test stops | - | - |
| `cuffs` | release | slot | Open her cuffs | occ, ratchet locked, cuffs shut (else: "Lock the ratchet first.") | s.cuffs = open | - | - |
| `free` | release | slot | Lower her plate | occ, cuffs open (else: "Open her cuffs first.") | she steps down onto the hub floor (free_slot_by) | freed +0.35 | - |
| `band` | loot | device | Take a spare band | st.bands >= 1, fewer than 4 taken this game day (else: "The magazine is empty.") | st.bands -= 1 [gives `hive_band`] | - | - |

- Sequence `out` (release, per slot) "Let her down":
  1. `lock`; done when st.locked; runs: 'swinging to rest' while the wheel finishes its swing
  2. `cuffs`; done when s.cuffs is open; interlock: ratchet locked
  3. `free`; done when she is out; interlock: cuffs open

- **Looks**: `pane` color "Lantern-pane colour" (default #7fe0d0); `arms` range "Arm glow" (default 0.6, 0-1 step 0.05).
- **Built-in presets**: "Hive" {pane: #7fe0d0, arms: 0.6}; "Cold glass" {pane: #a8c8ff, arms: 0.35}; "Ember" {pane: #ffb070, arms: 0.5}.
- **Exposure** (`Kind.exposure` keys): `lancet`, `spo2`, `grip`, `fear`, `held_s`. **Load on her** (the `toll` gauge, shared maths): (lancet/5 + horn + grip + bell) / 4, x0 while halted or locked.
- **Log keys**: `graded` "{name} graded: bound for the {gate} gate"; `startle` "The bell behind {name}: she settled in {s} s"; `stale` "A ledger entry clouded"; `handturn` "Torque low: a Keeper turns the wheel"; `halt` "The wheel halted at {station}".
- Calibration dials never re-route anyone to harder work: an uncertain reading makes the Cantor use its gentlest default (ECONOMY & MINDS: `fit` treats a reading with confidence under 0.5 as unknown).
- Jam needs the wheel empty (the trap rule, 3.5): a jammed wheel would keep six women standing on it.

#### 4.1.2 `tally` - Tally Spindle (Nyrouss-Esk, 'the count that does not sleep')

- **Holds** nobody (a fixture); **where** deck 1, the count-room off the Intake Hub; **panel opens from** the anchor block; **tabs** `find`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `census` gauge "Census" - census banded / held in this hive, and st.missing - a red lamp beside it while any vial is dark (missing).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| find | `find` | find | Find someone | hdev_find over hive.census (by name, town or kin of a named person) | rows: name, town, vial tone, deck, place, 'seen N min ago'; row buttons Mark (client: map_marker), Dim, Silence |
| machine | `vials` | bars | Vials | census counts by tone: green, amber, red, violet, dim |  |
| machine | `drum` | lamp | Spindle | st.tangle_until: turning / tangled (until) |  |
| machine | `spare` | readout | Spare bands | st.spare |  |
| hive | `rounds` | list | Rounds | census rounds the Keepers walk now: what, who, to where | max 8 rows |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `dim` | sabotage | row | Dim her vial | the row is a woman held in this hive; none dimmed in 10 clock min (else: "Too soon: the Keepers are still looking.") | a false missing alarm at her last place: Keepers go there [arg: a band offered on the last page; cooldown 10 clock min] | on_alarm 'missing' at her place (by the player), +0.05 | - |
| `tangle` | sabotage | device | Tangle the spindle | not tangled (else: "The spindle is already tangled.") | st.tangle_until = now + a game hour: the census freezes (call lists, missing alarm); care rounds fall back to the Keepers' own eyes | found by a Keeper +0.05 | 2 |
| `silence` | sabotage | row | Silence her vial | the row is a woman no longer held (freed, escaped, loose) (else: "She is still held here.") | census[band].silent: no missing alarm for her, ever [arg: a band offered on the last page] | found +0.05 | - |
| `bands` | loot | device | Take spare bands | st.spare >= 1 (else: "No spare bands.") | st.spare -= min(2, spare) [gives `hive_band`] | - | - |

- **Looks**: `palette` enum "Vial palette" (default hive, hive / ember / frost); `glyph` range "Glyph glow" (default 0.6, 0-1).
- **Built-in presets**: "Hive" {palette: hive, glyph: 0.6}; "Ember" {palette: ember, glyph: 0.5}; "Frost" {palette: frost, glyph: 0.8}.
- **Log keys**: `missing` "{name}'s vial went dark at {place}"; `round` "Round called: {what} to {place}"; `resort` "The Cantor re-sorts the ledger"; `tangle` "The spindle stopped".
- Find is info: the query reads only what the bands report (a dropped band reads where it lies). 'Mark' is the client's own `map_marker` message with the row's position - no server verb.
- Tangle never stops care: red, amber and foul still reach a Keeper through `alien_mind`'s own checks (interface to ECONOMY & MINDS, section 8).

#### 4.1.3 `shelfward` - Shelf Ward (Azoul-Oss, 'the shelving of the stock')

- **Holds** 10 (free in a niche; slotmap `tier10`); **where** deck 1, the Shelf Wards (the Catacomb); **panel opens from** the grille board at each gallery head (a console cell naming every tier of the gallery) and each tier's anchor; **tabs** `held`, `machine`, `find`, `tamper`, `looks`; **framework verbs** a care kind (nothing here takes from the herd; never overloaded).
- **Header gauge** `spring` gauge "Mainspring" - st.wind 0-1 - marks every 0.1 = a game hour of lock after a power failure.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Niches | per niche: name, mood glyph, hunger, vial tone, grille (shut / up / jammed) | a row of 10; a client-side filter box (name, town, kin names carried in each entry) |
| held | `mood` | readout | Her | mode words; hunger, thirst; how long shelved |  |
| held | `whisper` | log | Along the tier | fn:whispers - the last 8 lines passed along the tier (captive lines) |  |
| machine | `spouts` | lamp | Spouts | st.spout_gel, st.spout_water: running / dry |  |
| machine | `lamp` | gauge | Floor lamps | st.temp C (16-24) | mark 18: the hive's floor |
| machine | `sap` | meter | Grille lifts | line.sap | mark 0.25: grilles cannot lift below |
| machine | `disq` | meter | Disquiet | st.disquiet | read by the Censer |
| machine | `miasma` | meter | Miasma | st.miasma | brings a Lavage round |
| find | `find` | find | Find in this gallery | hdev_find over the gallery's tiers (name, town, kin of) | a row on this tier focuses its niche; others name tier and niche |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `lamp` | Floor lamps | device | C | 18 | 22 | 0.5 | up only (cap 22) | the niches warm; costs heat (never below the care floor) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `spouts` | care | device | Open the spouts | the hive holds spare gel and water; not opened this game hour (else: "The spouts are dry.") | every niche's basin fills: hunger and thirst eased to 0.3 [cooldown 1 game hour] | - | - |
| `jam_open` | sabotage | slot | Jam the grille open | the niche is empty and its grille shut (else: "Someone is in it: use the tumblers.") | the niche can hold nobody until a Wright mends it | found +0.03 | - |
| `bl_open` | sabotage | device | Open the spring housing | not open, not bled | st.housing = open | - | 1 |
| `bl_pawl` | sabotage | device | Pull the pawl | housing open (else: "Open the housing first.") | st.wind = 0, st.bled: the springs cannot wind; the grilles fail open at the next power failure | found +0.05 | 2 |
| `tumble` | release | slot | Turn the tumblers | occ, grille shut, the lock not shut out | the lock's input (3 glyphs) [arg: [g0, g1, g2], each 0-5] | - | - |
| `free` | release | slot | Raise the grille | the lock is open (right tumblers or the sigil) (else: "Set the tumblers first.") | the grille rises: she is free to climb out | freed +0.35 | - |
| `sigil` | release | slot | Use the sigil | occ, the player carries a hive_sigil (else: "You have no sigil.") | the lock opens for her niche [needs: hive_sigil] | - | 1 |
| `open_tier` | release | device | Open the tier | the player carries a hive_sigil; anyone held (else: "You have no sigil.") | every grille of this tier rises (a mass release) [needs: hive_sigil] | +0.35 + 0.10 a woman after the first | 3 |

- Sequence `bleed` (sabotage, per device) "Bleed the springs":
  1. `bl_open`; done when housing open
  2. `bl_pawl`; done when st.bled
- Sequence `out` (release, per slot) "Raise her grille" - or `sigil` in place of step 1:
  1. `tumble`; done when the lock is open
  2. `free`; done when she is out

- Lock `grille` (match, per slot) "Niche tumblers": 3 bone tumblers, 6 glyphs each; clue: the composite glyph on the niche's lintel (drawn on the device and in the panel); right: the grille's lock opens; wrong: a dry clack (noise 0.15); tries 3, then shut 30 s; input verb `tumble`.

- **Looks**: `hue` color "Floor-lamp hue" (default #ffb36b).
- **Built-in presets**: "Hive" {hue: #ffb36b}; "Embers" {hue: #ff7a3a}; "Pale" {hue: #e8e0c8}.
- **Exposure** (`Kind.exposure` keys): `cold`, `hunger`, `thirst`. **Load on her** (the `toll` gauge, shared maths): max(cold/2, hunger, thirst).
- **Log keys**: `knock` "Knocking along tier {tier}"; `song` "A song along the tier"; `dry` "The spouts ran dry"; `grille` "A grille raised at niche {n}".
- A care kind: the ward is where the herd lives; nothing here may be overloaded and no lever cools it.
- `open_tier` is a mass release (as the Lavage's catch, the Drover's sigil and the Yoke's both): the alarm table (3.9) adds 0.10 a woman after the first, capped at 1.

#### 4.1.4 `censer` - Lull Censer (Vohra-Iru, 'the slow breath')

- **Holds** nobody (a fixture); **where** deck 1, hanging over each Shelf Ward gallery; **panel opens from** the chain-pull console on the floor under it; **tabs** `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `disq` gauge "Disquiet" - the ward's disquiet 0-1 (the tines' tremor) - a live mark at the breath threshold (p.thr).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| machine | `haze` | strip | Haze | per tier in reach: haze density 0-1 | the gallery as a strip of tiers |
| machine | `loud` | list | Loudest niches | the 4 niches adding most disquiet: tier, niche, name, mode |  |
| machine | `charge` | meter | Charge | st.charge resin breaths (0-24) |  |
| machine | `breaths` | readout | Breaths | today x/6; the next at disquiet >= threshold |  |
| machine | `swing` | lamp | Swing | swinging / braked / capped |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `thr` | Breath threshold | device | disquiet | 0.6 | 0.95 | 0.05 | up only (cap 0.95) | it breathes only above this: fewer breaths |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `purge` | care | device | Purge the haze | any haze in reach (else: "There is no haze.") | fresh-air vents clear the haze in 20 clock s | - | - |
| `brake` | sabotage | device | Brake the swing | not braked (else: "The swing is braked.") | st.braked | noise 0.3 'chain' | 2 |
| `cap` | sabotage | device | Slide the cap over the gills | braked, not capped (else: "Brake the swing first.") | st.capped: no breaths until a Wright uncaps it | found +0.05 | 1 |
| `crack` | sabotage | device | Crack the reservoir | st.charge > 0 and not breathing now (else: "It is breathing: wait.") | st.charge = 0 (the hive's resin lost) | +0.05, noise 0.5 'crack' | - |
| `canister` | loot | device | Take the resin canister | st.charge >= 4 (else: "Too little resin.") | st.charge -= 4 [gives `hush_resin`] | - | - |

- Sequence `capseq` (sabotage, per device) "Cap the censer":
  1. `brake`; done when st.braked
  2. `cap`; done when st.capped

- **Looks**: `haze` color "Haze tint" (default #c9a8e8); `ember` range "Ember glow" (default 0.5, 0-1).
- **Built-in presets**: "Hive" {haze: #c9a8e8, ember: 0.5}; "Smoke" {haze: #9a9a9a, ember: 0.3}; "Amber" {haze: #e8c08a, ember: 0.7}.
- **Log keys**: `breath` "It breathed: disquiet {d} ({why})"; `purge` "The vents cleared the haze"; `capped` "The censer capped".
- No player verb makes it breathe; the haze's effect on the ward's women is their own exposure (`sed`), which `purge` and a higher threshold only lower.

#### 4.1.5 `carillon` - Calling Carillon (Vesirn-Ohm, 'the bells that move them')

- **Holds** nobody (a fixture); **where** deck 1, the Bell-Well; **panel opens from** the rim console on the Bell-Well's balcony; **tabs** `hearing`, `machine`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `next` readout "Next call" - st.next: the pattern, where it calls them, when - and how many would answer.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| hearing | `cond` | list | In hearing | per captive in hearing: name, hush, calls she knows, would answer | sorted by hush; max 12 rows |
| machine | `drum` | pins | Score-drum | st.rows: each pattern's row of pins and its name | read-only display |
| machine | `chimes` | strip | Chimes | per tube: glow, muffled | 12-16 tubes |
| machine | `striker` | lamp | Striker | swinging / wedged |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `spindle` | sabotage | device | Lock the spindle | not wedged | st.spindle_locked | - | 1 |
| `wedge` | sabotage | device | Slide a wedge under the striker | spindle locked (else: "Lock the spindle first.") | st.wedged: no calls; Keepers lead by hand | noise 0.4, found +0.05 | 2 |
| `muffle` | sabotage | device | Muffle a chime | an unmuffled chime (else: "Every chime is muffled.") | every pattern using it becomes noise [arg: a chime index from the offered set] | found +0.03 | - |
| `pins` | sabotage | device | Set the pins | the drum lock not shut out | the drum lock's input (a 3x6 grid of pins) [arg: 18 booleans] | - | - |

- Sequence `wedgeseq` (sabotage, per device) "Wedge the striker":
  1. `spindle`; done when st.spindle_locked
  2. `wedge`; done when st.wedged

- Lock `drum` (pins, per device) "Scramble the drum": 3 rows x 6 pins (the hive's three most-used patterns); clue: the rows as they stand; right: every row differs from its old self in >= 2 pins, no two rows alike, each keeps >= 2 pins: the hushed stop answering for a game day; wrong: the drum clunks back (noise 0.2); tries 3, then shut 30 s; input verb `pins`.

- **Looks**: `glow` color "Tube glow" (default #a8ffd0); `peal` range "Peal volume (what you hear)" (default 0.7, 0-1).
- **Built-in presets**: "Hive" {glow: #a8ffd0, peal: 0.7}; "Bone" {glow: #f0e6d0, peal: 0.5}; "Hush" {glow: #8fa8c8, peal: 0.3}.
- **Log keys**: `call` "Called '{pattern}': {n} answered"; `noise` "A pattern rang as noise"; `wedged` "The striker stopped".
- No control plays a call or uses anyone's conditioning: the panel shows the calls and only breaks them.
- Wedging never stops food or water: the troughs' call falls back to the Keepers and the spouts (interface, section 8).

#### 4.1.6 `lavage` - Lavage Colonnade (Sseithl-Rau, 'the rinsing walk')

- **Holds** 4 (walking; slotmap `strip4`); **where** deck 1, the Intake Lane; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `warm` gauge "Vapour warmth" - st.vap_c C (30-40) - band 34-38 drawn as the safe band.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Walkers | per walker: name, arch (1-8), hygiene, warmth | a strip of 8 arches |
| held | `hyg` | meter | Hygiene | her body hygiene 0-1 | mark 0.95: where a pass ends |
| machine | `strip` | flow | The arches | 8 arches (5 antiseptic vapour, 3 warm air) with walkers as tokens |  |
| machine | `floor` | meter | Floor | st.floor m/s (0-0.6) |  |
| machine | `air` | gauge | Warm-air arches | st.air_c C (30-45) | mark 45: the cap |
| machine | `torque` | meter | Line shaft | line.torque | mark 0.3: below it they walk it on foot |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `vap` | Vapour warmth | device | C | 35 | 38 | 0.5 | up only (cap 38) | a warmer vapour (never past 38 C) |
| `air` | Warm-air arches | device | x | 0.6 | 1 | 0.05 | up only (cap 1) | warmer air in the last three arches (1.0 = 45 C, the cap) |
| `floor` | Floor pace | device | m/s | 0.5 | 0.2 | 0.05 | down only (floor 0.2) | a slower floor: a gentler walk |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `halt` | care | device | Halt the floor | the floor moves (else: "The floor is still.") | st.halt: the floor stops | - | - |
| `vent` | sabotage | device | Vent the vapour | not vented (else: "It is vented.") | the arches breathe plain warm air: no antiseptic until a Wright refills it | found +0.03 | - |
| `jam` | sabotage | device | Jam the floor | empty, not jammed (else: "Someone is on the floor: it must be empty.") | st.jam until a Wright frees it | +0.10, noise 0.6 | - |
| `catch` | release | device | Open the rail catch | halted, anyone held (else: "Halt the floor first.") | every loop slides off the rail: all four free | +0.35 + 0.10 a woman after the first | 1 |
| `free` | release | slot | Slip her loop | occ, halted (else: "Halt the floor first.") | her loop slips off the rail | freed +0.35 | - |

- Sequence `out` (release, per slot) "Let her off":
  1. `halt`; done when the floor is still
  2. `free`; done when she is out
- Sequence `group` (release, per device) "Let them all off":
  1. `halt`; done when the floor is still
  2. `catch`; done when every loop off

- **Looks**: `hue` color "Vapour hue" (default #cfe8d8); `arch` range "Arch glow" (default 0.6, 0-1).
- **Built-in presets**: "Hive" {hue: #cfe8d8, arch: 0.6}; "Warm" {hue: #f0d8b0, arch: 0.8}; "Pale" {hue: #e8eef0, arch: 0.4}.
- **Exposure** (`Kind.exposure` keys): `held_s`, `energy`, `heat`. **Load on her** (the `toll` gauge, shared maths): 0.6 x floor/0.5 + 0.4 x max(0, air_c - 40)/5, x0 while halted.
- **Log keys**: `still` "{name} stood still: the floor stopped"; `pass` "{name} passed: hygiene {h}"; `foot` "Torque low: they walk it on foot".
- Entirely dry (decisions, amendments): a warm, dry antiseptic vapour and warm air; no word in its panel suggests otherwise (the checker scans its strings).
- Jam needs the floor empty (the trap rule); halting is care and keeps her end time (the session clock).

#### 4.1.7 `drover` - Drover's Ring (Zhouveth-Kael, 'the round')

- **Holds** 6 (walking; slotmap `ring6`); **where** deck 1, the Paddock; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring every cuff".
- **Header gauge** `pace` gauge "Pace" - st.speed m/s (0-1.1) - mark 1.1: the cap.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Arms | per arm: name, tone, energy, laps, at the bar | a ring of 6 |
| held | `tone` | meter | Tone | med.tone 0-1 |  |
| held | `talk` | log | The walkers' talk | fn:talk - the last 8 lines they traded |  |
| machine | `ring` | ring | The hub | st.angle; per arm: cord, clutch engaged / slipping |  |
| machine | `torque` | meter | Line shaft | line.torque |  |
| machine | `sky` | lamp | The shaft | daylight / night / snow on the grate |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `pace` | Pace lever | device | m/s | 0.9 | 0.3 | 0.05 | down only (floor 0.3) | slower for every arm (still paced to each one's energy) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `ease` | care | slot | Ease her down | occ, walking (else: "She is resting.") | her arm stops, the cord lowers: she sits | - | - |
| `bar` | care | slot | Rest her at the bar | occ, walking (else: "She is resting.") | her arm stops: she stands with her forearms on the padded bar | - | - |
| `jam` | sabotage | device | Jam the hub | empty, or every cuff open (else: "Someone is cuffed to an arm.") | st.jam: the Ring stops until a Wright frees it | +0.10, noise 0.8 'bang' | - |
| `lock` | release | device | Lock the hub's ratchet | not locked | the boom stops and locks | - | - |
| `pin` | release | device | Pull the clutch pin | locked, pin in (else: "Lock the ratchet first.") | the arms swing free | - | 1 |
| `free` | release | slot | Open her cuff | occ, pin out (else: "Pull the clutch pin first.") | her cuff opens | freed +0.35 | - |
| `all` | release | device | Open every cuff with the sigil | pin out, anyone held, the player carries a hive_sigil (else: "You have no sigil.") | every cuff opens [needs: hive_sigil] | +0.35 + 0.10 a woman after the first | 2 |

- Sequence `out` (release, per slot) "Free her":
  1. `lock`; done when st.locked
  2. `pin`; done when the pin is out
  3. `free`; done when she is out

- **Looks**: `arms` color "Arm glow" (default #9fe8b0); `haze` range "Shaft haze" (default 0.4, 0-1).
- **Built-in presets**: "Hive" {arms: #9fe8b0, haze: 0.4}; "Dawn" {arms: #ffd8a0, haze: 0.6}; "Clear" {arms: #c8f0ff, haze: 0.1}.
- **Exposure** (`Kind.exposure` keys): `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): speed/1.1 x (1.3 - tone), x0 while she rests.
- **Log keys**: `stumble` "{name} stumbled: the boom stopped"; `sit` "They sat down on the track together"; `lap` "{name}: {n} laps".

#### 4.1.8 `consoler` - Consoler (Nyrehhl-Nai, 'the soft one')

- **Holds** 1 (seated); **where** deck 1, alcoves at the gallery heads and the hub; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `fear` gauge "Her fear" - her fear 0-1 (live) - mark 0.2: the floor it works toward.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `fear_t` | spark | Fear | her fear, a sample every 2 real s, 60 samples |  |
| held | `stress_t` | spark | Stress | her stress, the same |  |
| held | `voice` | readout | Whose voice | fn:voice_of - 'her sister Anna's (kept by the Echo Cistern) - Anna is held here: Shelf Ward 2, niche 4' | a lead |
| machine | `hum` | lamp | Hum | kin's voice / plain hum / silent |  |
| machine | `hand` | lamp | Its hand | resting on hers / lifted |  |
| held | `speak` | phrases | Speak through it | the fixed phrases help, hold, name, look | cooldown shown as a ring |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `plain` | care | device | Change to a plain hum | a kin's voice is in use (else: "It hums plainly already.") | a voice that is no one's: less grief | - | - |
| `silence` | care | device | Silence the hum | humming (else: "It is silent.") | no hum | - | - |
| `lift` | care | device | Lift its hand from hers | its hand rests on hers (else: "Its hand is lifted.") | its hand lifts and waits | - | - |
| `speak` | care | device | Speak through it | occ and in the world (else: "She is beyond your sight.") | the event word `phrase` on her next tick (2.14): her MindSpec's hope +0.15 (help, look), calm (hold), will (name) [arg: one of help, hold, name, look; cooldown 60 clock s; 6 a game hour] | - | - |
| `free` | release | slot | Open the cuff | occ | the cuff opens | freed +0.35 | 1 |
| `reed` | loot | device | Take the voice-reed | a kin's kept voice in use (else: "No kept voice is in it.") | it falls back to a plain hum until the Echo Cistern grows another reed [gives `voice_reed`] | found +0.03 | - |

- **Looks**: `inner` color "Inner-light hue" (default #ffbf70); `hum` range "Hum volume (what you hear)" (default 0.6, 0-1).
- **Built-in presets**: "Hive" {inner: #ffbf70, hum: 0.6}; "Candle" {inner: #ffd9a0, hum: 0.4}; "Cold" {inner: #b0c8ff, hum: 0.5}.
- **Exposure** (`Kind.exposure` keys): `hush`, `held_s`. **Load on her** (the `toll` gauge, shared maths): hush rate / 0.02 x (0.5 if plain, 0 if silent).
- **Log keys**: `leaned` "{name} leaned on it"; `turned` "{name} turned away"; `spoke` "Through it: '{phrase}'".
- Phrases are keys from panel_text.PHRASES (fixed text, word-scanned); never free text.

#### 4.1.9 `mimic` - Mimic Glass (Zheisk-Esk, 'the glass that learns faces')

- **Holds** 1 (seated); **where** deck 1, the Atelier of Faces; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `reel` gauge "Reel" - st.reel 0-1 (this session) - tone amber when she spoils it.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `face` | face | The expression | st.face: brow, eyes, mouth activity 0-1 each | a face diagram |
| held | `blank` | meter | Her blanking | ah.spoil (her will) 0-1 |  |
| held | `session` | meter | Session | held time / 2 game hours |  |
| machine | `masks` | list | Masks | which Masks rehearsed, and when they go out |  |
| machine | `drum` | lamp | Reel drum | the drum's turn (the timing catch's clue) | a ring pulsing 0.42 Hz |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `booth` | Booth light | device | x | 1 | 0.2 | 0.1 | down only (floor 0.2) | a dimmer booth |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `cover` | care | device | Cover the glass | occ, not covered (else: "It is covered.") | recording pauses; she rests from the Mask's eyes | - | - |
| `wipe` | sabotage | device | Wipe the reel | st.reel > 0 (else: "The reel is blank.") | the session's reel is lost | found +0.05 | - |
| `veil` | release | slot | Lift the veil | occ, veil down | the filament veil rises | - | - |
| `free` | release | slot | Open the cuffs | occ, veil up (else: "Lift the veil first.") | she is out | freed +0.35 | - |
| `catch` | loot | device | Catch the reel | a reel on the drum, the lock not shut out (else: "No reel on the drum.") | the timing lock's input (judged on the server's clock) [gives `mimic_reel`] | - | - |

- Sequence `out` (release, per slot) "Free her":
  1. `veil`; done when veil up
  2. `free`; done when she is out

- Lock `drum` (timing, per device) "The drum's turn": a ring dimming and brightening, period 2.4 s; clue: press at its dimmest (phase 0.5 +- 0.22); right: the reel comes free: a Mimic Reel naming its Mask; wrong: the reel snaps back (noise 0.1); tries 3, then shut 30 s; input verb `catch`.

- **Looks**: `tint` color "Glass tint" (default #203830).
- **Built-in presets**: "Hive" {tint: #203830}; "Smoke" {tint: #303030}; "Sea" {tint: #183048}.
- **Exposure** (`Kind.exposure` keys): `held_s`. **Load on her** (the `toll` gauge, shared maths): 0.5 x booth + 0.5 x (0 if covered else 1) while the session runs.
- **Log keys**: `reel` "A reel for {mask}"; `spoiled` "{name} spoiled the reel".

#### 4.1.10 `lexicon` - Lexicon Well (Ithaex-Venn, 'the well of words')

- **Holds** 1 (seated); **where** deck 1, the Atelier of Faces under the Vault Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `learned` gauge "Learned" - study.lexicon[her town] 0-1.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `hoarse` | meter | Hoarseness | med.hoarse | mark: the floor where the session ends |
| held | `answers` | log | What she named | fn:answers - the last 8 ('the mill on Ashford road: Haller's mill') |  |
| machine | `queue` | tray | On the tray | st.queue: item, its owner's name, where it will go | row button: Take |
| machine | `route` | readout | Routed today | food to the Palate, tools to the Lathe, medicine to the Arbour, coins, valuables |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `rest` | care | device | Rest her voice | occ, not resting (else: "She is resting.") | the horn asks nothing for a game hour | - | - |
| `water` | care | device | Give her water | occ | thirst -0.3 [cooldown 20 clock min] | - | - |
| `salt` | sabotage | device | Salt the record | anything recorded this game hour (else: "Nothing new to spoil.") | the last game hour's words spoil | found +0.05 | - |
| `free` | release | slot | Open the cuffs | occ | she is out | freed +0.35 | - |
| `take` | loot | device | Take it from the tray | an item queued (else: "The tray is empty.") | the item, to carry back to its owner [arg: a queue index from the offered set; gives `(stolen items)`] | - | - |

- **Looks**: `horn` color "Horn glow" (default #d8c898).
- **Built-in presets**: "Hive" {horn: #d8c898}; "Ash" {horn: #a8a8a0}.
- **Exposure** (`Kind.exposure` keys): `hoarse`, `held_s`. **Load on her** (the `toll` gauge, shared maths): hoarse rate / 0.06, x0 while resting.
- **Log keys**: `named` "She named {thing}: '{word}'"; `routed` "{item} routed to the {where}".

#### 4.1.11 `ignition` - Spark Gallery (Azaesh-Kael, 'the raised field')

- **Holds** 4 (standing; slotmap `row4`); **where** deck 1, the Flight Works under the pad; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `charge` gauge "Charge" - line.charge 0-1 - marks 0.6 'a launch', 1.0 'a black start'.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Pedestals | per pedestal: name, field, heart rate, grounded | a row of 4 |
| held | `field` | meter | Her field | s.field 0-1 (the hair-rise gauge) |  |
| machine | `belt` | meter | Belt | belt speed from line.torque |  |
| machine | `next` | readout | Next launch | the Pilots' next launch (time, ship) |  |
| hive | `arcs` | log | Arcs | the spire's discharges |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `ground` | care | slot | Ground her globe | occ, not grounded (else: "Her globe is grounded.") | its chain lowers: her pedestal bleeds its charge with a soft fizz and builds none | - | - |
| `slip` | sabotage | device | Slip the belt | the belt runs (else: "The belt is off.") | no charge builds until a Wright re-threads it | noise 0.3, found +0.05 | - |
| `chain1` | sabotage | device | Lower the first chain | the first chain up | pedestal 1 grounded | - | 1 |
| `chain2` | sabotage | device | Lower the second chain | chain 1 down | pedestal 2 grounded | - | 1 |
| `chain3` | sabotage | device | Lower the third chain | chain 2 down | pedestal 3 grounded | - | 1 |
| `chain4` | sabotage | device | Lower the fourth chain | chain 3 down | pedestal 4 grounded: the whole charge bleeds into the rods (no launch tonight) | found +0.05 | 1 |
| `free` | release | slot | Lift the straps | occ, grounded, her field under 0.05 (else: "Ground her globe first.") | she steps down | freed +0.35 | - |

- Sequence `bleed` (sabotage, per device) "Bleed the whole charge":
  1. `chain1`; done when chain 1 down
  2. `chain2`; done when chain 2 down
  3. `chain3`; done when chain 3 down
  4. `chain4`; done when line.charge = 0
- Sequence `out` (release, per slot) "Free her":
  1. `ground`; done when grounded; runs: 'her charge bleeds away' (5 clock s)
  2. `free`; done when she is out; interlock: her field under 0.05

- **Looks**: `corona` color "Corona hue" (default #b8d8ff); `horn` range "Horn glow" (default 0.5, 0-1).
- **Built-in presets**: "Hive" {corona: #b8d8ff, horn: 0.5}; "Violet" {corona: #c8a8ff, horn: 0.6}; "Dim" {corona: #a0b8c8, horn: 0.2}.
- **Exposure** (`Kind.exposure` keys): `field`, `held_s`. **Load on her** (the `toll` gauge, shared maths): her field rate (0 grounded).
- **Log keys**: `arc` "The spire arced: {why}"; `grounded` "Pedestal {n} grounded"; `start` "A deck black-started".
- The arc never runs through anyone; the panel shows it holds at heart rate 130 (a lamp).

#### 4.1.12 `lung` - Choir Lung (Azuul-Ohm, 'the lung of the choir')

- **Holds** 6 (reclined; slotmap `ring6`); **where** deck 1, the Breath Hall at the column's head; **panel opens from** the pacers' ring console on the deck-1 landing; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Lift every mask".
- **Header gauge** `mult` gauge "Throughput" - pm:throughput(line.rhythm) = 0.85 + 0.25 x rhythm (x0.85-x1.10) - a second needle: line.pneuma.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Pacers | per seat: name, breaths a minute, pulse, in sync | a ring of 6 |
| held | `breath` | wave | Her breath | s.breath: her breaths a minute and depth, as the Lung's procedure works them out from her fear and the lung's pace (the body keeps no breath rate); shape 'breath' |  |
| held | `pulse_t` | spark | Pulse | her heart rate, 60 samples |  |
| machine | `lung` | wave | The lung | st.rate breaths/min, st.depth; shape 'breath' |  |
| machine | `sync` | meter | Synchrony | st.sync 0-1 |  |
| machine | `pneuma` | gauge | Pneuma | line.pneuma 0-1 | mark 0.3: capsules coast below |
| hive | `stutter` | log | Stutters | what caused each (a pacer's panic, a breath strike) |  |
| hive | `vines` | readout | Vine beds | refill x(1 + 0.12 a pacer), at most x2 |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `ease` | Ease the lung | device | x | 1 | 0.6 | 0.05 | down only (floor 0.6) | slower and deeper: calmer pacers, a slower factory |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `follow` | care | device | Let it follow their breath | it sets the pace (else: "It follows them.") | the lung follows the pacers' own mean breath | - | - |
| `unmask` | care | slot | Unmask her | occ, masked (else: "Her mask is off.") | she breathes the hall's air | - | - |
| `decouple` | sabotage | device | Decouple the masks | any mask on | every mask lifts (the first step of stilling it) | - | - |
| `valve1` | sabotage | device | Close the first hose valve | masks decoupled (else: "Decouple the masks first.") |  | - | 1 |
| `valve2` | sabotage | device | Close the second hose valve | valve 1 shut |  | - | 1 |
| `valve3` | sabotage | device | Close the third hose valve | valve 2 shut | rhythm and pneuma fall to their floors for 2 game hours | +0.10 (every unit feels the rhythm fall) | 1 |
| `free` | release | slot | Open her cuffs | occ, unmasked (else: "Lift her mask first.") | she is out | freed +0.35 | - |

- Sequence `still` (sabotage, per device) "Still the lung":
  1. `decouple`; done when every mask off
  2. `valve1`; done when valve 1 shut
  3. `valve2`; done when valve 2 shut
  4. `valve3`; done when st.still_until > now
- Sequence `out` (release, per slot) "Free her":
  1. `unmask`; done when mask off
  2. `free`; done when she is out

- **Looks**: `membrane` color "Membrane glow" (default #c8b0b8); `breath` color "Breath-pulse hue (ceilings)" (default #9fffc0).
- **Built-in presets**: "Hive" {membrane: #c8b0b8, breath: #9fffc0}; "Dusk" {membrane: #a88898, breath: #ffc89f}; "Pale" {membrane: #e0d8d8, breath: #d8f0ff}.
- **Exposure** (`Kind.exposure` keys): `paced`, `held_s`. **Load on her** (the `toll` gauge, shared maths): |lung pace - her own| / her own, x0 unmasked or following.
- **Log keys**: `stutter` "{name} broke rhythm: {cause}"; `strike` "A breath strike: {n} pacers"; `stilled` "The lung stilled".
- The breath pulse on the ceilings stays a slow, smoothed glow whatever the hue (the light rule, 5.4).

### 4.2 Deck 2 (local -26): The Sanguine Works

#### 4.2.1 `orrery` - Haem Orrery (Morauveth-Ulm, 'the turning red')

- **Holds** 1 (reclined); **where** deck 2, the Sanguine Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Trip the bands".
- **Header gauge** `draw` gauge "Draw" - pm:orrery_rate(p.gov, power): ml a game hour (0-60) - marks 58 'the hive's rate', the live dial value as a ghost needle while dragging.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `hb` | gauge | Haemoglobin | med.hb g/dL (9-15) | mark 11.0: the floor where the draw stops |
| held | `bowl` | meter | The bowl | s.bowl_ml (0-250): her blood outside her | tone amber over 1 ml while she is freed |
| held | `session` | meter | Session | s.ml / 290 ml cap |  |
| held | `proj` | note | At this setting | pm:orrery_proj(p.gov, med.hb, s.ml, s.end_t): 'Hb 12.4 at the end, 2 h 10 min left' | recomputed in the browser while the dial is dragged |
| machine | `rings` | readout | Rings | st.rpm of the three rings, st.sep (separation %) |  |
| machine | `bank` | meter | Haem bank | stock.haem units (0-cap) |  |
| hive | `perf` | flow | Perfusion | the flesh devices it feeds and their perfusion (1.0-1.15, 0.85 without) |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `gov` | Ring governor | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | draw rate x gov; the session's remaining volume shrinks so her end time never moves later (3.4) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `ret` | care | slot | Return the bowl | occ and s.bowl_ml > 1 (else: "The bowl is empty.") | the draw clamps; the bowl drains back into her over 20 clock s | - | - |
| `clamp` | release | slot | Clamp the draw | occ, not clamped (else: "The draw is clamped.") | s.clamp: nothing more is drawn | - | - |
| `withdraw` | release | slot | Withdraw the lines | clamped and s.bowl_ml <= 1 (else: "Return the bowl first.") | the lines slide out (the elbow sealed) | - | 1 |
| `free` | release | slot | Open the bands | lines out (else: "Withdraw the lines first.") | she is out | freed +0.35 | - |
| `weight` | sabotage | device | Shift the counterweight | the bowl empty and no circuit running (clamped or empty) (else: "Only with the bowl empty and the draw clamped.") | the rings brake with a shriek: dead until a Wright rebalances them | +0.10, noise 0.9 'shriek' | - |
| `flask` | loot | device | Take a Haem Flask | st.rack >= 1 (flasks waiting for a Drone) (else: "The rack is empty.") | st.rack -= 1 [gives `haem_flask`] | - | - |

- Sequence `out` (release, per slot) "Let her up":
  1. `clamp`; done when s.clamp
  2. `ret`; done when s.bowl_ml <= 1; runs: 'returning' (the bowl's gauge falls over 20 s)
  3. `withdraw`; done when lines out; interlock: clamped and the bowl empty
  4. `free`; done when she is out

- **Looks**: `ring` color "Ring tint" (default #2f7a52); `spoke` range "Spoke glow" (default 0.6, 0-1).
- **Built-in presets**: "Hive" {ring: #2f7a52, spoke: 0.6}; "Garnet" {ring: #6a2030, spoke: 0.5}; "Smoked" {ring: #303830, spoke: 0.3}.
- **Exposure** (`Kind.exposure` keys): `draw_ml`, `held_s`. **Load on her** (the `toll` gauge, shared maths): draw ml/h / 58 (x0 clamped).
- **Log keys**: `floor` "The draw stopped at her floor (Hb {hb})"; `unit` "A unit of haem to the bank"; `ret` "The bowl returned".
- Every exit returns the bowl first (the RX rule, 3.7): a freed, overridden, powered-down or moved woman never leaves blood in the rings.

#### 4.2.2 `spinneret` - Clot Spinneret (Thyssa-Kael, 'the binding thread')

- **Holds** 1 (standing); **where** deck 2, the Mill Gallery; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring the spars".
- **Header gauge** `silk` gauge "Bobbin" - st.bobbin 0-1 (a bobbin each 1.5 game hours) - and st.tension as a second needle.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `plt` | gauge | Platelets | med.plt (x10^9/L, 100-400) | mark: the floor where the draw stops |
| held | `circuit` | meter | Circuit | s.circuit_ml (0-200): her blood outside her |  |
| held | `bleed` | lamp | Bleed watch | any open bleed on her: stops it |  |
| held | `arms` | lamp | Her arms | spars raised / lowered |  |
| machine | `spindles` | readout | Spindles | st.rpm, st.gland drip (ichor ml) |  |
| machine | `bobbins` | readout | Bobbins | st.bobbins on the rack |  |
| tamper | `pulses` | strip | The gland's pulses | lock.seal clue: the glyph pulse order | pulses 0.8 s each, 1.6 s dark |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `clamp` | Draw clamp | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | draw rate x clamp (end time kept: 3.4) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `spars` | care | slot | Lower the spars | occ, spars raised (else: "Her arms rest already.") | her arms rest low at her sides | - | - |
| `brake` | care | device | Brake the spindles | spinning (else: "The spindles are still.") | the strand gels and is wasted; the draw pauses | - | - |
| `toggle` | sabotage | device | Throw the toggles | the seal lock not shut out, not sealed | the seal lock's input (3 toggles in order) [arg: an order of the 3 toggles] | - | - |
| `snarl` | sabotage | device | Snarl the spool | st.bobbin > 0.1 (else: "Nothing on the spool.") | the bobbin is ruined | found +0.03 | - |
| `rinse` | release | slot | Rinse and return | occ, circuit > 1 ml (else: "The circuit is empty.") | the draw stops; the circuit rinses back into her over 15 clock s | - | - |
| `withdraw` | release | slot | Withdraw the lines | circuit <= 1 ml (else: "Rinse the circuit first.") | lines out | - | 1 |
| `free` | release | slot | Release the spars | lines out (else: "Withdraw the lines first.") | she is out | freed +0.35 | - |
| `bobbin` | loot | device | Take the bobbins | st.bobbins >= 1 (else: "No bobbins.") | every bobbin on the rack [gives `clot_silk`] | - | - |

- Sequence `out` (release, per slot) "Free her":
  1. `rinse`; done when circuit <= 1 ml; runs: 'rinsing' (15 s)
  2. `withdraw`; done when lines out
  3. `free`; done when she is out

- Lock `seal` (order, per device) "Seal the gland": 3 bone toggles; clue: the order of the gland's glyph pulses; right: st.sealed: no silk until a Wright regrows the gland (found +0.05); wrong: only the trough gels (nothing to her); tries 3, then shut 30 s; input verb `toggle`.

- **Looks**: `sheen` color "Thread sheen" (default #f0b8a0); `gland` range "Gland glow" (default 0.5, 0-1).
- **Built-in presets**: "Hive" {sheen: #f0b8a0, gland: 0.5}; "Rose gold" {sheen: #e8a890, gland: 0.7}.
- **Exposure** (`Kind.exposure` keys): `plasma_ml`, `held_s`. **Load on her** (the `toll` gauge, shared maths): draw rate / the hive's rate (x0 braked).
- **Log keys**: `bobbin` "A bobbin wound"; `stop` "The draw stopped: {why}".

#### 4.2.3 `thorn` - Fever Thorn (Iraeth-Nai, 'the kindling tree')

- **Holds** 1 (reclined); **where** deck 2, the Warm Gallery; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring the chair".
- **Header gauge** `temp` gauge "Fever" - her core temperature C (36-40) - a red band over 38.5; mark 38.0: the leaves fan.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `titre` | curve | Titre | pm:titre_curve(dose times, now): days 0-12, today marked | the peak day marked |
| held | `course` | readout | Course | doses given, the next dose, the peak day, press day? |  |
| held | `press` | meter | Press | on press days: plasma ml / 1.5 volumes |  |
| machine | `serum` | meter | Serum | stock.serum doses |  |
| machine | `antigen` | readout | Thorns | antigen per thorn; reaction lamp |  |
| hive | `heat` | meter | Fever heat | W sent to the Warm Gallery |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `flow` | Press flow | device | x | 1 | 0.4 | 0.05 | down only (floor 0.4) | the root-press draws slower (press days) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `fan` | care | slot | Fan the canopy | occ, not fanned (else: "The canopy fans.") | the leaves fan cool air: target -0.5 C | - | - |
| `gall` | care | slot | Give a gall of ease | occ, temperature over 37.2 (else: "She is not feverish.") | an antipyretic sap: -1 C [cooldown 2 game hours] | - | - |
| `skip` | care | slot | Skip her dose | a dose is due within a game day (else: "No dose is due.") | her next dose is cancelled (the course waits 3 game days) | - | - |
| `latch` | sabotage | device | Latch the branch | not bound | st.latched | - | 1 |
| `pin` | sabotage | device | Drive the bone pin | latched (else: "Latch the branch first.") | st.pinned | - | 2 |
| `glyph` | sabotage | device | Turn the lock glyph | pinned, the lock not shut out (else: "Drive the pin first.") | the bind lock's input (3 rings) [arg: [g0, g1, g2]] | - | - |
| `drain` | sabotage | device | Drain the thorns | antigen in the thorns (else: "The thorns are empty.") | the antigen spoils: no doses until refilled | found +0.05 | - |
| `flood` | sabotage | device | Flood the column | a press is running (else: "No press is running.") | the session's serum to the drain - nothing to her | found +0.05 | - |
| `ret` | release | slot | Return the plasma | occ, plasma in the press > 1 ml (else: "Nothing to return.") | the press's plasma flows back into her (15 clock s) | - | - |
| `withdraw` | release | slot | Withdraw the line | occ, line in, nothing in the press (else: "Return the plasma first.") | line out | - | 1 |
| `free` | release | slot | Unbind her | line out (or no line today) (else: "Withdraw the line first.") | she is out; over 38.5 C the panel warns 'carry her' | freed +0.35 | - |
| `vials` | loot | device | Take serum vials | st.rack >= 1 (else: "No vials on the rack.") | up to 3 [gives `serum_vial`] | - | - |

- Sequence `bind` (sabotage, per device) "Bind the thorns":
  1. `latch`; done when latched
  2. `pin`; done when pinned
  3. `glyph`; done when st.bound
- Sequence `out` (release, per slot) "Free her":
  1. `ret`; done when nothing in the press; runs: 'returning'
  2. `withdraw`; done when line out
  3. `free`; done when she is out

- Lock `bind` (match, per device) "The bind glyph": 3 rings, 6 glyphs each; clue: the composite glyph cut into the trunk; right: st.bound: no doses until a Wright unbinds them (found +0.05); wrong: the pin springs back (noise 0.2); tries 3, then shut 30 s; input verb `glyph`.

- **Looks**: `ember` color "Root ember hue" (default #ff8a3a); `leaf` range "Leaf glow" (default 0.5, 0-1).
- **Built-in presets**: "Hive" {ember: #ff8a3a, leaf: 0.5}; "Coal" {ember: #c04020, leaf: 0.3}.
- **Exposure** (`Kind.exposure` keys): `fever`, `plasma_ml`, `dose`, `held_s`. **Load on her** (the `toll` gauge, shared maths): max((temp - 37.5)/1.0, press rate/hive's, a dose due within the hour).
- **Log keys**: `dose` "A dose for {name}"; `press` "Pressed: {n} doses"; `reaction` "A reaction: she is barred".

#### 4.2.4 `bellows` - Ichor Bellows (Uloura-Seth, 'the breathing sleeves')

- **Holds** 1 (lying); **where** deck 2, the Lower Ward; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring the latches".
- **Header gauge** `ichor` gauge "Ichor" - s.ichor_ml this session (0-300).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `limbs` | bars | Sleeve pressure | four limb pressures 0-1 (left arm, right arm, left leg, right leg) |  |
| held | `bp` | gauge | Blood pressure | vit.bp systolic (70-160) | mark 95: the stop |
| held | `thirst` | meter | Thirst | her thirst | mark 0.7: the stop |
| held | `bladder` | meter | The bladder | s.bladder_ml in the circuit (0-120) |  |
| machine | `wave` | readout | Wave | the sleeves' wave rate (a minute) |  |
| machine | `flasks` | bars | Flasks | the crown of flasks, fill 0-1 each |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `press` | Pressure governor | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | the sleeves press lighter |
| `wave` | Sleeve wave rate | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | slower waves; the draw slows with them |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `retlast` | care | slot | Return the last draw | occ, bladder > 1 ml (else: "The bladder is empty.") | the bladder drains back into her (20 clock s) | - | - |
| `valve` | release | slot | Open the bleed valve | occ, valve shut (else: "The valve is open.") | the draw stops; the bladder starts to empty | - | - |
| `withdraw` | release | slot | Withdraw the line | bladder <= 1 ml (else: "Wait for the bladder to empty.") | line out | - | 1 |
| `free` | release | slot | Open the four limb latches | line out (else: "Withdraw the line first.") | she is out | freed +0.35 | 2 |
| `puncture` | sabotage | device | Puncture the ichor tank | stock.ichor > 0 (else: "The tank is dry.") | the hive loses 150 ml of ichor | noise 0.3 'hiss', found +0.05 | - |
| `backflush` | sabotage | device | Back-flush the pump | nobody's line in (empty, or withdrawn) (else: "Only with the line withdrawn.") | the pump runs backward: the flasks burst | +0.05, noise 0.7 | - |
| `vials` | loot | device | Take ichor vials | a flask full (else: "No flask is full.") | up to 2 [gives `ichor_vial`] | - | - |

- Sequence `out` (release, per slot) "Free her":
  1. `valve`; done when valve open
  2. *wait*; done when bladder <= 1 ml; runs: 'the bladder empties' (20 clock s, a gauge)
  3. `withdraw`; done when line out
  4. `free`; done when she is out

- **Looks**: `glow` color "Sleeve and flask glow" (default #7affb0).
- **Built-in presets**: "Hive" {glow: #7affb0}; "Bile" {glow: #c8e070}; "Glass" {glow: #a8f0e8}.
- **Exposure** (`Kind.exposure` keys): `plasma_ml`, `pressure`, `thirst`, `held_s`. **Load on her** (the `toll` gauge, shared maths): max(draw rate/hive's, press x wave).
- **Log keys**: `stop` "The sleeves stopped: {why}"; `flask` "A flask filled".

#### 4.2.5 `bloom` - Root Bloom (Oruiranx-Arath, 'the root of the hive')

- **Holds** 1 (lying); **where** deck 2, the Root Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring the trough".
- **Header gauge** `phase` readout "Cycle" - s.phase: mobilising (day 1 or 2) / collecting (h of 4) / resting.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `mob` | curve | Mobilisation | pm:bloom_curve(tonic time, now) | now marked |
| held | `ache` | meter | Bone ache | s.ache 0-1 | marks: eased, the stop |
| held | `yield` | meter | Yield | s.yield 0-1 of a flask set |  |
| machine | `flasks` | bars | Flasks | five flasks, growth 0-1 each (ripe at 1) |  |
| machine | `plan` | readout | What grows next | the growth plan: 'next: a second Haem Orrery, west hall' |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `clamp` | Draw clamp | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | collection draws slower (end time kept) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `ease` | care | slot | Ease the ache | occ, ache > 0.1 (else: "She feels no ache.") | analgesic vapour: ache -50% for 2 game hours [cooldown 2 game hours] | - | - |
| `cancel` | care | slot | Cancel the collection | occ, mobilising or collecting (else: "Nothing to cancel.") | the cycle is wasted; she is spared it (her session ends now) | - | - |
| `wither` | sabotage | device | Wither a flask | a flask growing (else: "No flask grows.") | that flask's growth -0.5 [arg: a flask index from the offered set] | found +0.03 | - |
| `chill` | sabotage | device | Chill the flasks | any flask growing (else: "Nothing to chill.") | every flask's bloom dies and the draw stops | found +0.05 | - |
| `ret` | release | slot | Return the circuit | occ, circuit > 1 ml (else: "The circuit is empty.") | it flows back into her (15 s) | - | - |
| `withdraw` | release | slot | Withdraw the lines | circuit <= 1 ml (else: "Return the circuit first.") | lines out | - | 1 |
| `free` | release | slot | Release her | lines out (else: "Withdraw the lines first.") | she is out | freed +0.35 | - |
| `flask` | loot | device | Take a ripe Bloom Flask | a ripe flask (else: "No flask is ripe.") | that flask [arg: a ripe flask index; gives `bloom_flask`] | found +0.03 | - |

- Sequence `out` (release, per slot) "Free her":
  1. `ret`; done when circuit <= 1 ml; runs: 'returning'
  2. `withdraw`; done when lines out
  3. `free`; done when she is out

- **Looks**: `flask` color "Flask glow" (default #9fe0a0); `coral` color "Coral tint" (default #f0ece0).
- **Built-in presets**: "Hive" {flask: #9fe0a0, coral: #f0ece0}; "Blood-root" {flask: #e08080, coral: #f8e0d8}.
- **Exposure** (`Kind.exposure` keys): `plasma_ml`, `ache`, `held_s`. **Load on her** (the `toll` gauge, shared maths): max(draw rate/hive's, ache).
- **Log keys**: `ripe` "A flask ripened"; `grown` "Grown into {where}: {kind}"; `barred` "An ache under the ribs: she is barred".

#### 4.2.6 `orchard` - Replenishment Orchard (Kaeul-Nai, 'the refilling grove')

- **Holds** 6 (reclined; slotmap `ring6`); **where** deck 2, the Recovery Wing; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** a care kind (nothing here takes from the herd; never overloaded).
- **Header gauge** `bank` gauge "Haem bank" - stock.haem units - transfusions are drawn from what lies above the care reserve.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Couches | per couch: name, drip, hunger, thirst, temperature, plasma deficit | a ring of 6 |
| held | `drip` | meter | Drip | s.ml / s.cap (the cap 1.5 L) |  |
| held | `needs` | bars | Her needs | hunger, thirst, plasma deficit (0-1) |  |
| machine | `fruit` | bars | Fruit | gel, salt, water levels |  |
| machine | `trunk` | lamp | Trunk | the gel swell climbing |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `warm` | Couch warmth | slot | C | 36.6 | 36.9 | 0.1 | up only (cap 36.9) | her couch warms her toward this (never past 36.9) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `full` | care | slot | Open her drip to full | occ, under the cap, the hive holds spare gel (else: "The hive holds no spare gel.") | her drip runs at full: she refills faster | - | - |
| `transfuse` | care | slot | Return fluids | occ, her type known and matched in the bank, blood loss > 0.05 (else: "No matched haem above the reserve.") | a transfusion: never past her full volume | - | - |
| `close` | release | slot | Close the valve | occ, valve open | the drip stops | - | - |
| `easeout` | release | slot | Ease the line out | valve shut (else: "Close the valve first.") | the line seals | - | 1 |
| `free` | release | slot | Open the cuffs | line out (else: "Ease the line out first.") | she is out | freed +0.35 | - |
| `dripflask` | loot | device | Take a Drip Flask | st.rack >= 1 (else: "The rack is empty.") | food and water for a weak captive [gives `drip_flask`] | - | - |
| `salt` | loot | device | Take salt | spare salt above the reserve (else: "No spare salt.") | one [gives `salt`] | - | - |

- Sequence `out` (release, per slot) "Free her":
  1. `close`; done when valve shut
  2. `easeout`; done when line out
  3. `free`; done when she is out

- **Looks**: `fruit` color "Fruit glow" (default #d8c890); `veins` range "Trunk veins" (default 0.5, 0-1).
- **Built-in presets**: "Hive" {fruit: #d8c890, veins: 0.5}; "Moon" {fruit: #e8e8f8, veins: 0.3}.
- **Exposure** (`Kind.exposure` keys): `held_s`. **Load on her** (the `toll` gauge, shared maths): 0 (a care kind: the gauge shows her needs instead).
- **Log keys**: `refilled` "{name} refilled"; `transfusion` "A unit returned to {name}".
- No player verb slows her recovery or keeps her longer; release is always offered.

#### 4.2.7 `arbour` - Mending Arbour (Thovaul-Ulm, 'the knitting lattice')

- **Holds** 2 (reclined (patient) / working at a station (healer); slotmap `pair`); **where** deck 2, the Recovery Wing (the Mending Row); **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** a care kind (nothing here takes from the herd; never overloaded).
- **Header gauge** `knit` gauge "Knit" - the patient's worst break, knit 0-1.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Board and healer | slot 0 the patient, slot 1 the healer |  |
| held | `bones` | bones | Bone lantern | her bones: breaks bright with knit progress, wounds dark with infection | limbs and skull only: no outline, no torso |
| held | `skill` | meter | Healer's skill | study.medicine and her skill | slot 1 |
| machine | `fingers` | lamp | The fingers | idle / setting a break / dressing |  |
| machine | `cage` | meter | Cage | s.cage pressure 0-1 |  |
| held | `guide` | dial | Guide the set | two alignment rings (0-1 each) and the target window | live only while setting |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `cage` | Ease the cage | slot | x | 1 | 0.5 | 0.05 | down only (floor 0.5) | the cage holds lighter (never too light to hold the splint) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `guide` | care | slot | Guide the set | the fingers are setting her break (else: "Nothing is being set.") | two values line the rings up: within 0.1 of the break's line the pain spike halves; a poor line is merely no faster [arg: [a1, a2], each 0-1] | - | - |
| `draught` | care | slot | Ease her pain | occ, stolen medicine in stock (else: "The vaults hold nothing for pain.") | pain -50% for a game hour (one stolen medicine used) [cooldown 1 game hour] | - | - |
| `warm` | care | slot | Warm her | occ, under 36.9 C (else: "She is warm.") | the resin's warmth: toward 36.9 C | - | - |
| `bands` | release | slot | Loosen the bands | the patient held, bands tight | bands loose | - | - |
| `fingers` | release | slot | Lift the fingers clear | bands loose, no set in progress (else: "The fingers are setting: wait.") | the fingers lift | - | - |
| `free` | release | slot | Open the cage | fingers clear (patient) / always (healer) (else: "Lift the fingers first.") | she is out; the splint goes with her; an unknit limb is flagged 'escort her' | freed +0.35 | - |
| `splint` | loot | device | Take a splint | st.splints >= 1 (else: "No splints.") | one [gives `splint`] | - | - |
| `silk` | loot | device | Take dressings | st.dressings >= 1 (else: "No dressings.") | one [gives `clot_silk`] | - | - |

- Sequence `out` (release, per slot) "Free the patient" - the healer (slot 1): `free` alone:
  1. `bands`; done when bands loose
  2. `fingers`; done when fingers clear
  3. `free`; done when she is out

- Lock `set` (align, per slot) "Guide the set": 2 rings, 0-1 each; clue: the break's line, drawn on the bone lantern; right: the pain spike halves; wrong: no worse than unguided; tries 99, then shut 0 s; input verb `guide`.

- **Looks**: `resin` color "Resin glow" (default #ffbf50).
- **Built-in presets**: "Hive" {resin: #ffbf50}; "Honey" {resin: #e8a830}.
- **Exposure** (`Kind.exposure` keys): `pain`, `sed`, `pressure`, `held_s`. **Load on her** (the `toll` gauge, shared maths): max(cage pressure, sedation/0.3).
- **Log keys**: `set` "A break set ({quality})"; `knit` "{name}'s {part} knit to {pct}%".
- `guide` is the one dial-like care verb with a target: the shared maths scores the alignment the same in both languages, and the guard checks it never makes the spike larger than not guiding (monotone).

#### 4.2.8 `inmost` - Inmost Heart (Ithouveth-Ohm, 'the heart within the heart')

- **Holds** 1 (reclined); **where** deck 2, the middle of the Vital Column; **panel opens from** the railed landing console on deck 2 (and deck 3); **tabs** `held`, `machine`, `hive`, `tamper`, `looks`.
- **Header gauge** `flow` gauge "Flow" - line.flow 0-1 - a second needle: line.temper.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `beat` | wave | Her beat | her heart rate, shape 'beat' | the calm band 55-90 bpm marked |
| held | `temper` | readout | Temper | line.temper and what it does: 'Sentinels hear at x1.12', 'units decide every 1.6 s' |  |
| held | `session` | meter | Session | held time / 12 game hours | the handover mark |
| held | `speak` | phrases | Speak to her | breathe, hold, name, help |  |
| machine | `main` | flow | The heat main | engine halls -> heart -> each deck's processes, heat delivered on each edge |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `warm` | Warm the chamber | device | C | 36.6 | 36.9 | 0.1 | up only (cap 36.9) | the chamber warms her toward this |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `speak` | care | device | Speak to her | occ, in the world (else: "She is beyond your sight.") | the phrase's effect (2.14); her calm holds more easily, and so does the beat [arg: one of breathe, hold, name, help; cooldown 60 clock s; 6 a game hour] | - | - |
| `cock` | sabotage | device | Open the air cock | cock shut, not bled | the sap starts to froth | - | 1 |
| `closecock` | sabotage | device | Close the cock | the sap frothed (8 clock s) (else: "Wait for the sap to froth.") | flow 0.2 for two game hours: the processes cool (care never below its floor) | noise 0.3 'hiss', found +0.05 | - |
| `cut` | release | slot | Cut her down | occ | she is out; the heart stops: every unit freezes a few seconds, then the hive stumbles for a game hour | freed +0.35, a stopped heart +0.30 | 3 |
| `tap` | loot | device | Tap the conduit | not tapped this game day (else: "Tapped already today.") | a lumen cell [gives `lumen_cell`] | - | - |

- Sequence `bleed` (sabotage, per device) "Bleed the main":
  1. `cock`; done when cock open
  2. *wait*; done when the sap froths; runs: 8 clock s
  3. `closecock`; done when st.bled_until > now

- **Looks**: `artery` color "Artery glow" (default #7aff9a); `beat` range "Beat volume (what you hear)" (default 0.7, 0-1).
- **Built-in presets**: "Hive" {artery: #7aff9a, beat: 0.7}; "Deep" {artery: #4ac070, beat: 0.9}; "Quiet" {artery: #6ad08a, beat: 0.3}.
- **Exposure** (`Kind.exposure` keys): `held_s`. **Load on her** (the `toll` gauge, shared maths): held time / 12 h.
- **Log keys**: `handover` "A handover: {name} in"; `flutter` "The beat fluttered: {why}"; `stopped` "The heart stopped".
- Not overloaded and not jammed: its only sabotage is the bleed; the plan cutting her down is a release (3 s hold), with its consequences shown before the hold starts.

#### 4.2.9 `lattice` - Reckoning Lattice (Kaeyrek-Tesh, 'the ring that counts')

- **Holds** 6 (seated; slotmap `ring6`); **where** deck 2, the Choir Crown (the Cognition Vault); **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Lift every net".
- **Header gauge** `cons` gauge "Consensus" - st.consensus 0-1 - a second needle: study.reckon.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Thrones | per throne: name, contribution, strain, a falsifier's jitter | a ring of 6 |
| held | `headp` | meter | Head pain | her head pain | mark 0.4: she drops out |
| held | `energy` | meter | Energy | her energy | mark 0.15: she drops out |
| machine | `sum` | readout | The sum | st.sum in plain words: 'Next taking: Eastford, the mill road, two hours after dusk - 0.71' |  |
| tamper | `rings` | lock | Glyph rings | the false-sum lock |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `pause` | care | device | Pause the ring | running (else: "It is paused.") | every mind rests for a game hour | - | - |
| `lift` | care | slot | Lift her filaments | occ, filaments on (else: "Her filaments are off.") | she rests; her thread goes slack | - | - |
| `easeseat` | care | slot | Ease her seat | occ | she drops out gently: her session ends now | - | - |
| `housing` | sabotage | device | Open the housing | shut | st.housing open | - | 1 |
| `rings` | sabotage | device | Turn the glyph rings | housing open, the lock not shut out (else: "Open the housing first.") | the false-sum lock's input [arg: [g0, g1, g2]] | - | - |
| `closeh` | sabotage | device | Close the housing | the rings set right (else: "Set the rings first.") | the next mission miscalculates and fails (never turned on anyone else) | found +0.10 when it fails | - |
| `free` | release | slot | Open the cuffs | occ, filaments off (else: "Lift her filaments first.") | she is out | freed +0.35 | - |

- Sequence `false` (sabotage, per device) "Inject a false sum":
  1. `housing`; done when open
  2. `rings`; done when set right
  3. `closeh`; done when st.false_sum
- Sequence `out` (release, per slot) "Free her":
  1. `lift`; done when filaments off
  2. `free`; done when she is out

- Lock `false` (match, per device) "The falsifier's pattern": 3 glyph rings; clue: the jitter on the falsifying mind's thread (or the sphere's dead glyph when nobody falsifies); right: the sum is false; wrong: the rings slip back (noise 0.1); tries 3, then shut 30 s; input verb `rings`.

- **Looks**: `sphere` color "Sphere hue" (default #c0e8ff).
- **Built-in presets**: "Hive" {sphere: #c0e8ff}; "Gold" {sphere: #ffe0a0}.
- **Exposure** (`Kind.exposure` keys): `head`, `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): max(head pain/0.4, (1 - energy)/0.85).
- **Log keys**: `sum` "A sum: {words}"; `collusion` "The cross-check failed".
- 'Copy the sum' is the browser's own: a button by the sum pushes its words into the Journal (`game.journal`, as news is) - no server verb, nothing in the hive changes.

#### 4.2.10 `murmur` - Murmur Conduit (Arehhl-Iru, 'the soft throat')

- **Holds** 1 (seated); **where** deck 2, the Choir Crown; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `calm` bars "Calm" - line.calm per deck (3 bars).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `says` | readout | What she says | st.says: the script, or her own words of hope |  |
| held | `hoarse` | meter | Hoarseness | med.hoarse |  |
| machine | `veins` | flow | Speaking-veins | each hall's vein: calm there, cut or whole |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `water` | care | device | Give her water | occ | thirst -0.3 [cooldown 20 clock min] | - | - |
| `rest` | care | device | Rest her voice | occ, speaking (else: "She is silent.") | she rests a game hour | - | - |
| `cut` | sabotage | device | Cut a vein | a vein whole (else: "Every vein is cut.") | that hall hears nothing until mended [arg: a vein id from the offered set] | noise 0.2, found +0.03 | - |
| `cowl` | release | slot | Lift the cowl | occ, cowl down | the cowl lifts | - | - |
| `free` | release | slot | Open the cuffs | cowl up (else: "Lift the cowl first.") | she is out | freed +0.35 | - |

- Sequence `out` (release, per slot) "Free her":
  1. `cowl`; done when cowl up
  2. `free`; done when she is out

- **Looks**: `vein` color "Vein glow" (default #c8d8ff).
- **Built-in presets**: "Hive" {vein: #c8d8ff}; "Rose" {vein: #ffc8d8}.
- **Exposure** (`Kind.exposure` keys): `hoarse`, `held_s`. **Load on her** (the `toll` gauge, shared maths): hoarse rate / 0.06 (x0 resting).
- **Log keys**: `phrase` "Through the veins: '{words}'"; `hope` "Hope in the halls: {hall}".
- Decision (open in selection.md): the player does not speak through the Murmur. Its veins reach every holding hall, crowned workers' among them; raised hope there means more resistance, which the crowns answer with pain - a lever whose effect the boundary forbids. Her own voice stays the conduit's point.

### 4.3 Deck 3 (local -37): The Engine Deck, and the three kinds on every deck

#### 4.3.1 `galvanic` - Galvanic String (Khaessa-Iru, 'the strung')

- **Holds** 8 (seated; slotmap `series8`); **where** deck 3, the Coil Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Throw her bypass".
- **Header gauge** `power` gauge "Power" - the string's power against the hive's need (0-1) - pm:galvanic_power(cells) = 0.075 x closed cells x the weakest cell's quality.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | The string | per cell: name, quality, drain, brine, contact light, bridged | eight boxes in series |
| held | `drain` | meter | Her drain | s.drain 0-1 | marks 0.5 'tapers', 0.7 'shunts itself' |
| machine | `series` | series | Series | voltage V, current I (set by the weakest cell), each cell's share |  |
| machine | `pile` | meter | The pile | st.pile lumen charge 0-1 |  |
| machine | `trough` | gauge | Troughs | st.trough_c C (30-40) |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `warm` | Warm the troughs | device | C | 34 | 38 | 0.5 | up only (cap 38) | warmer brine-gel troughs (capped) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `cover` | care | slot | Open the bypass cover | occ, not bridged (else: "Her cell is bridged.") | the cover swings up | - | 1 |
| `lay` | care | slot | Lay metal across the bypass | cover open (else: "Open the cover first.") | the metal stays in the bypass [needs: a metal item or a chitin_plate (used up)] | - | - |
| `closec` | care | slot | Close the cover | metal laid (else: "Lay metal across first.") | she is bridged: no longer drawn on, the string stays closed - no alarm | - | - |
| `lift` | release | slot | Lift her hands | bridged (else: "Bridge her cell first.") | her hands out of the troughs | - | - |
| `free` | release | slot | Unstrap her | hands lifted (else: "Lift her hands first.") | she is out | freed +0.35 | - |
| `open` | sabotage | device | Open the string | the string closed (else: "The string is open.") | the knife-switch: all eight stop; the pile spends itself into its own rod; power falls | +0.05, noise 0.6 'clack' | - |
| `tap` | loot | device | Tap the pile | st.pile >= 0.25 (else: "The pile is low.") | a lumen cell (the pile -0.25); the draw on the women never rises [gives `lumen_cell`] | - | - |

- Sequence `bridge` (care, per slot) "Bridge her cell":
  1. `cover`; done when cover open
  2. `lay`; done when metal laid
  3. `closec`; done when s.bridged
- Sequence `out` (release, per slot) "Free her":
  1. *bridge*; done when s.bridged
  2. `lift`; done when hands lifted
  3. `free`; done when she is out

- **Looks**: `cable` color "Cable glow" (default #80ffb0); `arc` color "Arc colour" (default #a0ffd0).
- **Built-in presets**: "Hive" {cable: #80ffb0, arc: #a0ffd0}; "Violet" {cable: #b090ff, arc: #d0b0ff}.
- **Exposure** (`Kind.exposure` keys): `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): her drain rate (0 bridged).
- **Log keys**: `open` "Cell {n} opened: the string dropped"; `shunt` "{name}'s cell shunted itself"; `share` "They share the load".

#### 4.3.2 `stepmill` - Endless Stair (Voira-Esk, 'the climb without end')

- **Holds** 6 (walking; slotmap `row6`); **where** deck 3, the Mill Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring her stall".
- **Header gauge** `torque` gauge "Torque" - line.torque 0-1 - mark 0.3: belts stop below.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Stalls | per stall: name, energy, strain, crown grip | a row of 6 |
| held | `strain` | meter | Strain | med.strain | mark 0.55: her shift ends |
| machine | `map` | flow | Torque map | what each deck's machines get: belts, the Carousel, the Ring, the Lavage floor, the Spark belt |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `drum` | Drum speed | device | x | 1 | 0.4 | 0.05 | down only (floor 0.4) | a slower climb for every stall |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `stopstall` | care | slot | Stop her stall | occ, climbing (else: "Her stall is still.") | she stands on a still step | - | - |
| `jam` | sabotage | device | Jam the drum | turning (else: "The drum is jammed.") | it brakes smoothly to a stop (nobody stumbles) | +0.10, noise 0.7 | - |
| `crown` | release | slot | Prise the crown off | her stall still, crowned (else: "Stop her stall first.") | the crown comes off inert: yours [item: thrall_crown] | - | 2 |
| `free` | release | slot | Open the stall | crown off (else: "Prise the crown off first.") | she is out | freed +0.35 | - |

- Sequence `out` (release, per slot) "Free her":
  1. `stopstall`; done when her stall still
  2. `crown`; done when crown off
  3. `free`; done when she is out

- **Looks**: `drum` color "Drum light" (default #a8ffc0).
- **Built-in presets**: "Hive" {drum: #a8ffc0}; "Forge" {drum: #ffb070}.
- **Exposure** (`Kind.exposure` keys): `strain`, `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): drum x (strain rate), x0 her stall still.
- **Log keys**: `cascade` "Torque {t}: {what} stopped"; `slump` "{name} slumped: her stall stopped".
- The jam is allowed with climbers on it: it is a stop that brakes smoothly, and her end time (the session clock) does not move.

#### 4.3.3 `galley` - Galley (Kaeirax-Rau, 'the rowing dark')

- **Holds** 8 (working at a station; slotmap `rows2x4`); **where** deck 3, the Galley Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring her loops".
- **Header gauge** `sap` gauge "Sap" - line.sap 0-1 - marks 0.5 'doors hold', 0.25 'doors can be forced'.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Benches | per oar: name, energy, strain, crown grip | two rows of 4 |
| held | `strain` | meter | Strain | med.strain | mark 0.55: her shift ends |
| machine | `stroke` | readout | Stroke | the stroke rate and its source (the Lung's rhythm) |  |
| machine | `main` | flow | The sap main | what it holds: seal-doors, grille lifts, irises |  |
| tamper | `valve` | meter | Relief valve | st.valve 0-1 open; the hiss |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `stroke` | Stroke rate | device | x | 1 | 0.4 | 0.05 | down only (floor 0.4) | a slower stroke for every bench |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `ship` | care | slot | Ship her oar | occ, rowing (else: "Her oar is shipped.") | she rests | - | - |
| `crack` | sabotage | device | Crack the relief valve | shut | st.valve = 0.25: a hiss | - | - |
| `openv` | sabotage | device | Open it fully | cracked and the hiss steady (6 clock s) (else: "Wait for the hiss to steady.") | sap 0.2 while it stays open: the seal-doors can be forced | noise 0.5 'hiss'; found when sap stays under 0.25 (+0.10) | 1 |
| `uncouple` | sabotage | device | Uncouple the crank | coupled (else: "The crank is free.") | the oars swing free and stop | noise 0.4 | - |
| `crown` | release | slot | Prise the crown off | her oar shipped, crowned (else: "Ship her oar first.") | the crown comes off inert: yours [item: thrall_crown] | - | 2 |
| `free` | release | slot | Slip the loops | crown off (else: "Prise the crown off first.") | she is out | freed +0.35 | - |

- Sequence `relief` (sabotage, per device) "Open the relief valve":
  1. `crack`; done when valve 0.25
  2. *wait*; done when the hiss steadies; runs: 6 clock s
  3. `openv`; done when valve 1.0
- Sequence `out` (release, per slot) "Free her":
  1. `ship`; done when oar shipped
  2. `crown`; done when crown off
  3. `free`; done when she is out

- **Looks**: `drum` color "Drum glow" (default #ff9a6a); `sap` color "Sap hue" (default #ffc040).
- **Built-in presets**: "Hive" {drum: #ff9a6a, sap: #ffc040}; "Dark" {drum: #803020, sap: #c08020}.
- **Exposure** (`Kind.exposure` keys): `strain`, `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): stroke x strain rate, x0 shipped.
- **Log keys**: `slack` "Sap {s}: the doors go slack"; `unship` "{name}'s oar unshipped itself".

#### 4.3.4 `yoke` - Twin Yoke (Eshoul-Kael, 'the two who lift')

- **Holds** 2 (standing; slotmap `pair`); **where** deck 3, the Well Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `cistern` gauge "Cisterns" - line.water 0-1 - mark 0.4: the drinking reserve (no shortfall reaches it).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | The pair | each: name, energy, strain, fear, who carries | two ends of the beam |
| held | `bond` | meter | Their bond | the bond between them 0-1 (kin, a friend from her town) |  |
| machine | `stroke` | readout | Stroke | strokes a minute; the beam level or rocking |  |
| machine | `check` | lamp | Check valve | sound / fouled |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `bias` | Ease the bias | device | x | 1 | 0.4 | 0.05 | down only (floor 0.4) | a lighter beam for both |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `level` | care | device | Lock the beam level | rocking (else: "The beam is level.") | both rest | - | - |
| `drink` | care | slot | Draw water for her | occ | thirst -0.4 [cooldown 15 clock min] | - | - |
| `foul` | sabotage | device | Foul the check valve | sound (else: "It is fouled.") | the pump lifts nothing; the reserve stays | found +0.05 | - |
| `free` | release | slot | Unyoke her | occ, the beam level (else: "Lock the beam level first: the other must never carry alone.") | she steps out | freed +0.35 | - |
| `both` | release | device | Release both | the beam level, both held (else: "Lock the beam level first.") | both step out | +0.45 | 3 |

- Sequence `out` (release, per slot) "Unyoke her":
  1. `level`; done when the beam level
  2. `free`; done when she is out

- **Looks**: `cistern` color "Cistern glow" (default #80e0c0).
- **Built-in presets**: "Hive" {cistern: #80e0c0}; "Deep" {cistern: #4090a0}.
- **Exposure** (`Kind.exposure` keys): `strain`, `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): bias x stroke rate, x0 level.
- **Log keys**: `carry` "{name} carries for both"; `defy` "They stopped together"; `parted` "A pair parted for defiance".

#### 4.3.5 `palate` - Palate (Ulehhssa-Oss, 'the tasting fold')

- **Holds** 1 (reclined); **where** deck 3, the Gut Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`.
- **Header gauge** `gelq` gauge "Gel quality" - stock gel_q 0-1.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `nausea` | meter | Nausea | her nausea | mark 0.4: the cup withdraws |
| held | `hunger` | meter | Hunger | her hunger |  |
| held | `recipe` | readout | The recipe | flavour notes the hive is learning |  |
| machine | `home` | list | Home flavours | per town: how near the gel tastes of it |  |
| machine | `queue` | readout | Batches | the batch queue; the gut's fill; salt crust |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `cup` | care | device | Withdraw the cup | the cup at her lips (else: "The cup is withdrawn.") | it stays withdrawn this session | - | - |
| `rinse` | care | device | Rinse | occ | water: thirst -0.3, nausea -0.1 [cooldown 15 clock min] | - | - |
| `feed` | care | device | Feed the gut | the player carries food (else: "You carry no food.") | your food goes in: better gel for every captive (gel quality up) [arg: a food item key from the offered set] | - | - |
| `crop` | sabotage | device | Close the crop valve | open | st.crop shut | - | 1 |
| `valves` | sabotage | device | Turn the crop's valves | crop shut, the lock not shut out (else: "Close the crop valve first.") | the sour lock's input (3 valves in order) [arg: an order of 3] | - | - |
| `lift` | release | slot | Lift the cup | occ, cup at her lips | the cup swings away | - | - |
| `free` | release | slot | Open the cuffs | cup away (else: "Lift the cup first.") | she is out | freed +0.35 | - |
| `gel` | loot | device | Draw a portion of gel | spare gel above the care reserve (else: "No spare gel.") | one [gives `hollow_gel`] | - | - |
| `homegel` | loot | device | Draw a Gel of her town | the gut makes her town's flavour (else: "It makes no home flavour.") | proof to her family that she lives [gives `home_gel`] | - | - |
| `salt` | loot | device | Take salt | spare salt (else: "No spare salt.") | one [gives `salt`] | - | - |

- Sequence `sour` (sabotage, per device) "Sour the homecoming":
  1. `crop`; done when crop shut
  2. `valves`; done when st.soured
- Sequence `out` (release, per slot) "Free her":
  1. `lift`; done when cup away
  2. `free`; done when she is out

- Lock `sour` (order, per device) "The crop's valves": 3 valves; clue: the order of the crop's glyph pulses; right: st.soured: the home flavour and its hush stop; nutrition unchanged (found +0.05); wrong: the crop gurgles (noise 0.1); tries 3, then shut 30 s; input verb `valves`.

- **Looks**: `gut` color "Gut glow" (default #a8e070).
- **Built-in presets**: "Hive" {gut: #a8e070}; "Amber" {gut: #e0c070}.
- **Exposure** (`Kind.exposure` keys): `nausea`, `hush`, `held_s`. **Load on her** (the `toll` gauge, shared maths): max(nausea/0.4, home hush rate).
- **Log keys**: `batch` "A batch tasted: {notes}"; `refused` "{name} refused the cup"; `home` "It tastes of {town}".
- Not overloaded: the gut makes the herd's food.

#### 4.3.6 `somnarium` - Somnarium (Morahnn-Ithe, 'the shut eye')

- **Holds** 4 (lying; slotmap `row4`); **where** deck 3, the Night Ward; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** a care kind (nothing here takes from the herd; never overloaded).
- **Header gauge** `shift` readout "Shift clock" - hive.shift: which shift works, the next change.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Beds | per bed: name, sleep stage, energy, strain | a row of 4 |
| held | `stage` | spark | Sleep | her sleep stage (0 awake .. 3 deep), 60 samples |  |
| machine | `canopy` | lamp | Canopy | its pulse (slow, at sleep rhythm) |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `dim` | Dim the canopy | device | x | 1 | 0.1 | 0.1 | down only (floor 0.1) | the filaments glow dimmer |
| `warm` | Warmth | device | C | 36.6 | 36.9 | 0.1 | up only (cap 36.9) | warmer beds |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `cutclock` | sabotage | device | Cut the shift clock | the clock runs (else: "It is cut.") | staffing falls back to orders only (her own wake time stands) | found +0.05 | - |
| `wake` | release | slot | Wake her gently | occ, asleep (else: "She is awake.") | she wakes over 20 clock s | - | - |
| `free` | release | slot | Lift the bands | awake (else: "Wake her first.") | she is out | freed +0.35 | - |

- Sequence `out` (release, per slot) "Free her":
  1. `wake`; done when awake; runs: 'waking' (20 clock s)
  2. `free`; done when she is out

- **Looks**: `canopy` color "Canopy colour" (default #90a8ff).
- **Built-in presets**: "Hive" {canopy: #90a8ff}; "Moon" {canopy: #d0d8f0}; "Ember" {canopy: #ffb080}.
- **Exposure** (`Kind.exposure` keys): `held_s`. **Load on her** (the `toll` gauge, shared maths): 0 (a care kind).
- **Log keys**: `shift` "Shift {n} woke"; `woken` "{name} woken".

#### 4.3.7 `mindseye` - Mind's-Eye Lathe (Vesisk-Ithe, 'the slate that imagines for us')

- **Holds** 1 (reclined); **where** deck 3, the Wrights' Studio; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `design` gauge "Design" - st.design 0-1 (1.0 a design).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `headp` | meter | Head pain | her head pain | mark: the stop |
| held | `slab` | readout | On the slab | the design in progress: 'an upgrade for Clot Spinneret 2: its spindle bearings' |  |
| machine | `queue` | list | Growth queue | kind and alcove per planned growth |  |
| machine | `carries` | list | Her designs | devices that carry designs from her |  |
| machine | `tools` | readout | Reference shelf | stolen tools and their wear |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `rest` | care | device | Let her rest | occ, working (else: "She is resting.") | the slab dims for a game hour | - | - |
| `smear` | sabotage | device | Smear the slate | st.design > 0 (else: "Nothing on the slate.") | the design is lost | found +0.05 | - |
| `whiskers` | release | slot | Lift the whiskers | occ, whiskers on | they lift from her temples | - | - |
| `free` | release | slot | Open the cuffs | whiskers off (else: "Lift the whiskers first.") | she is out | freed +0.35 | - |
| `slate` | loot | device | Take a Design Slate | st.slates >= 1 (else: "No finished slate.") | the hive's plan of its halls [gives `design_slate`] | found +0.03 | - |

- Sequence `out` (release, per slot) "Free her":
  1. `whiskers`; done when off
  2. `free`; done when she is out

- **Looks**: `slate` color "Slate glow" (default #e0f0ff).
- **Built-in presets**: "Hive" {slate: #e0f0ff}; "Chalk" {slate: #f0ece0}.
- **Exposure** (`Kind.exposure` keys): `head`, `held_s`. **Load on her** (the `toll` gauge, shared maths): head pain rate (0 resting).
- **Log keys**: `design` "A design: {what}"; `flaw` "A plan finished".

#### 4.3.8 `mirrorhands` - Mirror Hands (Thaesk-Venn, 'the kept hands')

- **Holds** 1 (working at a station); **where** deck 3, the Atelier of Hands; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `fid` gauge "Fidelity" - s.fidelity 0-1 (1 - 0.8 x her will to spoil).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `hand` | meter | Hand strain | her hand strain | mark: the stop |
| held | `taken` | readout | Taken from her | skills and how much of each |  |
| machine | `library` | bars | Library | hands[skill] levels |  |
| machine | `looms` | list | Used by | the looms using her patterns |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `rest` | care | device | Rest her hands | occ, working (else: "Her hands rest.") | a game hour's rest | - | - |
| `warm` | care | device | Warm the sleeves | not warmed (else: "The sleeves are warm.") | warmer sleeves (ease the strain) | - | - |
| `scramble` | sabotage | device | Scramble the spool | anything taken this game hour (else: "Nothing new on the spool.") | the last game hour's pattern is lost | found +0.05 | - |
| `sleeves` | release | slot | Draw the sleeves back | occ, sleeves on | her forearms free | - | - |
| `free` | release | slot | Free her | sleeves back (else: "Draw the sleeves back first.") | she is out | freed +0.35 | - |
| `spool` | loot | device | Take a Hand-Pattern Spool | st.spools >= 1 (else: "No spool.") | a valuable spool [gives `hand_spool`] | - | - |

- Sequence `out` (release, per slot) "Free her":
  1. `sleeves`; done when back
  2. `free`; done when she is out

- **Looks**: `sleeve` color "Sleeve glow" (default #c0f0ff).
- **Built-in presets**: "Hive" {sleeve: #c0f0ff}; "Pearl" {sleeve: #f0e8f8}.
- **Exposure** (`Kind.exposure` keys): `hand`, `held_s`. **Load on her** (the `toll` gauge, shared maths): hand strain rate (0 resting).
- **Log keys**: `pattern` "Taken: {skill}"; `spoiled` "A spoiled pattern".

#### 4.3.9 `throatway` - Throatways (Kheissa-Tesh, 'the swallowing ways')

- **Holds** 1 (curled); **where** every deck: the Spine and each station; **panel opens from** the switchboard at every station; **tabs** `board`, `held`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `pneuma` gauge "Pressure" - line.pneuma 0-1 - mark 0.3: capsules coast below.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| board | `map` | map | Switchboard | decks stacked, tubes, stations, capsules as moving lights (amber a captive: who; green goods) | hover or keyboard-select a capsule: who or what |
| board | `goods` | tray | Docked goods | the goods capsule at this station: its items | row button: Take |
| held | `capsule` | readout | The docked capsule | sealed / equalising / open; who; fresh air |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `reroute` | release | device | Reroute her capsule | a captive's capsule in flight or waiting (else: "No captive in the tubes.") | her capsule goes to the Surface Lock or here and opens (an unordered arrival draws a Sentinel in 20 s) [arg: [capsule id from the offered set, 'lock' or 'here']] | freed +0.35 when it opens | - |
| `equalise` | release | slot | Equalise the capsule | a captive docked here (else: "No capsule is docked.") | it hisses open-ready (5 clock s) | - | - |
| `free` | release | slot | Split the seam | equalised (else: "Equalise it first.") | she climbs out | freed +0.35 | - |
| `bleed` | sabotage | device | Bleed the line | pressure > 0.3 (else: "The line is down.") | every capsule coasts to its nearest station and opens | +0.10 (the hive feels its capsules stop) | - |
| `wheels` | sabotage | device | Turn the valve wheels | the lock not shut out | the lockout lock's input (3 wheels in order) [arg: an order of 3] | - | - |
| `goods` | loot | device | Take from the goods capsule | a goods capsule docked here (else: "No goods capsule here.") | an item from it (gems, parts, vials) [arg: an item index from the offered set; gives `(stolen items)`] | found +0.05 | - |

- Sequence `out` (release, per slot) "Let her out":
  1. `equalise`; done when equalised; runs: 5 clock s
  2. `free`; done when she is out

- Lock `lockout` (order, per device) "Lock out the station": 3 valve wheels; clue: the order of the glyphs over the iris; right: it refuses the hive's capsules for two game hours (trips not yet launched only; found +0.05); wrong: the wheels jam a moment (noise 0.2); tries 3, then shut 30 s; input verb `wheels`.

- **Looks**: `tube` color "Tube and iris glow" (default #ffd890).
- **Built-in presets**: "Hive" {tube: #ffd890}; "Bile" {tube: #d0f080}.
- **Exposure** (`Kind.exposure` keys): `held_s`. **Load on her** (the `toll` gauge, shared maths): 0 (her trip is seconds; the panel shows her air).
- **Log keys**: `trip` "A capsule: {from} to {to}"; `coast` "Pressure low: capsules coast".
- Decision (open in selection.md): the player does not ride capsules in this design - a moving player inside a capsule is a new kind of hold for the player's body and a fast-travel exploit; reroute and vent are the rescue tools.
- A lockout affects trips not yet launched: no capsule already carrying someone is sent the long way round.
- Overload here needs the station empty in the strict sense: no capsule docked and none in flight bound for it.

#### 4.3.10 `vigil` - Vigil Lantern (Ithirn-Esk, 'the lamp that sees')

- **Holds** 1 (standing); **where** every deck: the Long Throats, junctions, the gate and the pad; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `light` gauge "Her light" - st.light 6-14 - and a lamp: sending / averted / blind / hooded / looped.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `flicker` | spark | Flicker | her light, 60 samples |  |
| held | `sees` | list | What she sees | who and what, with distances |  |
| held | `eye` | meter | Eye strain | s.eye | mark 0.6: her light goes dark |
| held | `energy` | meter | Energy | her energy | mark 0.15 |
| machine | `reports` | log | Her reports | each report and which Sentinel it sent |  |
| tamper | `pulse` | lamp | Junction ring | the loop lock's clue (a pulsing ring) |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `perch` | care | slot | Lower the perch | occ, perch up (else: "She is seated.") | she sits | - | - |
| `vent` | care | slot | Open the warm vent | occ, vent shut (else: "The vent is open.") | warm air at her feet | - | - |
| `water` | care | slot | Give her water | occ | thirst -0.3 [cooldown 20 clock min] | - | - |
| `hood` | care | slot | Hood her eyes | occ, not hooded (else: "Her eyes are hooded.") | she rests and reports nothing; the hive notices a blank eye only after a while | - | - |
| `shade` | sabotage | device | Lower the shade | shade up (else: "The shade is down.") | her light is hidden: the corridor darkens | found +0.03 | - |
| `junction` | sabotage | device | Open the junction | shut | the junction box open | - | 2 |
| `catch` | sabotage | device | Catch the frame | junction open, the lock not shut out (else: "Open the junction first.") | the timing lock's input | - | - |
| `seal` | sabotage | device | Seal the junction | the frame caught (else: "Catch the frame first.") | two game hours of a still picture of the empty hall | found +0.05 | - |
| `blind` | sabotage | device | Blind the relay | the stalk whole (else: "The relay is cut.") | the stalk is cut: noticed at once | +0.10 'blind' at the place | - |
| `seal1` | release | slot | Break the first seal | occ |  | - | 1 |
| `seal2` | release | slot | Break the second seal | seal 1 broken |  | - | 1 |
| `free` | release | slot | Open the glass | seal 2 broken (else: "Break the seals first.") | she steps out; the lantern goes dark (the next unit to pass notices) | freed +0.35 | 1 |
| `cell` | loot | device | Take the charge | her charge full (else: "Her charge is not full.") | a lumen cell [gives `lumen_cell`] | - | - |

- Sequence `loop` (sabotage, per device) "Loop the frame":
  1. `junction`; done when open
  2. `catch`; done when caught
  3. `seal`; done when st.loop_until > now
- Sequence `out` (release, per slot) "Free her":
  1. `seal1`; done when broken
  2. `seal2`; done when broken
  3. `free`; done when she is out

- Lock `loop` (timing, per device) "Catch the frame": a ring pulsing, period 2.4 s; clue: press at its dimmest; right: the frame is caught; wrong: the picture jumps (noise 0.1); tries 3, then shut 30 s; input verb `catch`.

- **Looks**: `glass` swatch "Glass tint" (default #1e4a32, 6 swatches; never her light level).
- **Built-in presets**: "Hive" {glass: #1e4a32}; "Smoke" {glass: #2a2a2a}; "Amber" {glass: #4a3a18}.
- **Exposure** (`Kind.exposure` keys): `eye`, `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): max(eye rate, energy drain) (0 hooded).
- **Log keys**: `seen` "Seen: {who} at {place}"; `sent` "Sentinel {unit} sent"; `averted` "She looked away".

#### 4.3.11 `ganglion` - Ganglion (Sseitesh-Esk, 'where the will passes')

- **Holds** 1 (seated); **where** every deck: a relay niche on each column landing; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `nerve` gauge "Nerve" - line.nerve on this deck 0-1.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `feeling` | lamp | The knot | her feeling as its colour: white fear, red-violet anger, green calm |  |
| held | `fid` | meter | Fidelity | s.fidelity |  |
| held | `strain` | meter | Nerve strain | s.nerve | mark 0.6: rotation |
| held | `taps` | phrases | Tap a pattern | hope, together, wait |  |
| machine | `map` | map | The nerve | decks and the trunk, sparks labelled with the orders they carry |  |
| machine | `crowned` | list | Crowned on this deck | name, device, grip |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `damp` | Damp the crown | device | x | 0 | 1 | 0.1 | up only (cap 1) | less strain for her, less fidelity for the hive |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `shunt` | care | slot | Shunt the junction | occ, not shunted (else: "It is shunted.") | the signal routes round her with loss: she rests | - | - |
| `tap` | care | slot | Tap a pattern on her palm plate | occ, in the world (else: "She is beyond your sight.") | she feels it - hope - and may pass it on along the trunk [arg: one of hope, together, wait; cooldown 60 clock s] | - | - |
| `cap` | sabotage | device | Unscrew the cap | the player carries a metal tool (else: "You need a metal tool.") | the cap off; the plates go dark (2 clock s) [needs: a metal tool] | - | 2 |
| `rod` | sabotage | device | Touch the rod to the core | cap off and the plates dark (else: "Wait for the plates to go dark.") | the deck's nerve is silent for a game hour: its crowns slack, nothing restarts by order [needs: a metal tool] | +0.15 (every crown on the deck slackens) | 3 |
| `filaments` | release | slot | Lift the filaments | shunted (else: "Shunt the junction first.") | the filaments lift | - | - |
| `free` | release | slot | Free her palms | filaments off (else: "Lift the filaments first.") | she is out | freed +0.35 | - |

- Sequence `ground` (sabotage, per device) "Ground the knot":
  1. `cap`; done when cap off
  2. *wait*; done when the plates dark; runs: 2 clock s
  3. `rod`; done when st.silent_until > now
- Sequence `out` (release, per slot) "Free her":
  1. `shunt`; done when shunted
  2. `filaments`; done when off
  3. `free`; done when she is out

- **Looks**: `glow` color "Nerve glow hue" (default #e8f0ff).
- **Built-in presets**: "Hive" {glow: #e8f0ff}; "Ice" {glow: #b0e0ff}.
- **Exposure** (`Kind.exposure` keys): `nerve`, `head`, `held_s`. **Load on her** (the `toll` gauge, shared maths): nerve strain rate x (1 - damp) (0 shunted).
- **Log keys**: `order` "An order passed: {words}"; `scream` "A relay screamed"; `tap` "A pattern passed along the trunk".
- Grounding runs through the knot's own rod: the plates go dark first (the step waits for it), never through her.

### 4.4 The fourteen existing kinds

#### 4.4.1 `berth` - Transport Rack

- **Holds** 1 (supine (berth)); **where** the racks (v1) / beside the Shelf Wards (v2); **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** a care kind (nothing here takes from the herd; never overloaded).
- **Header gauge** `stasis` readout "Stasis" - held still since (game hours); the mist on / off (power 0.15 / 0.2).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `frozen` | note | Held still | her body as it was when the mist rose (the vitals block greys) |  |
| held | `fog` | meter | Lid fog | st.fog 0-1 |  |
| machine | `field` | lamp | Mist | on / off; the rack's power draw |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `wake` | release | slot | Wake her gently | occ, in stasis (else: "She is awake.") | the mist thins: she wakes over 20 clock s | - | - |
| `free` | release | slot | Open the pod | occ (awake, or the plain way) | she is out | freed +0.35 | - |
| `drain` | sabotage | device | Drain the pod's charge | empty (else: "Someone is in it.") | the mist cannot rise in it until a Wright recharges it: the hive cannot park anyone here | found +0.03 | - |

- Sequence `out` (release, per slot) "Let her out" - `free` is offered at any time too: opened asleep she wakes inside it, as today:
  1. `wake`; done when awake; runs: 'waking' (20 clock s)
  2. `free`; done when she is out

- **Looks**: `fog` range "Lid fog" (default 0.6, 0-1 step 0.05 (existing)); `glow` color "Underside glow" (default #5dff8a, existing).
- **Built-in presets**: "Hive" {fog: 0.6, glow: #5dff8a}; "Clear lid" {fog: 0.1, glow: #5dff8a}; "Frost" {fog: 0.9, glow: #b0e0ff}.
- **Exposure** (`Kind.exposure` keys): `held_s`. **Load on her** (the `toll` gauge, shared maths): 0 (a care kind).
- **Log keys**: `wake` "{name} woke in the pod".

#### 4.4.2 `frame` - Harvest Frame

- **Holds** 1 (upright (frame)); **where** the hall (v1) / the Sanguine Hall (v2); **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring the clamps".
- **Header gauge** `draw` gauge "Draw" - ml a game hour (0-300) - mark 250: the hive's rate (x1.2 in a harvest hive).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `deficit` | meter | Plasma deficit | vit.deficit | mark 0.55: the Cantor's rotation |
| held | `gland` | meter | The gland | s.fill ml of her blood in it (0-350) |  |
| held | `session` | meter | Session | ml / 800 |  |
| machine | `gem` | meter | Gem | st.gem 0-1 and st.gk |  |
| machine | `flow` | meter | Flow | st.flow |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `pumps` | Ease the pumps | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | the draw slows (end time kept) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `halt` | sabotage | device | Halt the draw | drawing (else: "The draw is stopped.") | the pumps stop; a Wright restarts it | +0.05 (existing) | - |
| `rinse` | care | slot | Rinse the gland back | halted, the gland holds > 1 ml (else: "Halt the draw first.") | the gland's blood flows back into her (15 clock s) | - | - |
| `free` | release | slot | Unclamp her | halted and the gland <= 1 ml (or nobody drawing) (else: "Rinse the gland back first.") | she is out | freed +0.35 | - |
| `choke` | sabotage | device | Choke the gland | nobody drawing (empty, or halted and rinsed) (else: "Halt and rinse first.") | no gem grows until a Wright clears it | found +0.05 | - |
| `gem` | loot | device | Prise the half-grown gem | st.gem >= 0.5 (else: "Nothing to prise.") | its gem; the gland starts again [gives `gem_*`] | found +0.03 | - |

- Sequence `out` (release, per slot) "Unclamp her":
  1. `halt`; done when st.on is False
  2. `rinse`; done when the gland <= 1 ml; runs: 'rinsing'
  3. `free`; done when she is out

- **Looks**: `glow` color "Gland glow" (default #5dff8a, existing).
- **Built-in presets**: "Hive" {glow: #5dff8a}; "Amber" {glow: #ffbf50}.
- **Exposure** (`Kind.exposure` keys): `draw_ml`, `held_s`. **Load on her** (the `toll` gauge, shared maths): draw ml/h / 250 (0 halted).
- **Log keys**: `gem` "A gem: {k}"; `faint` "{name} fainted"; `halted` "The draw halted".
- v2 change (the RX rule): every way out returns the gland's blood to her; today a free leaves it in the gland.

#### 4.4.3 `cocoon` - Lithic Cocoon

- **Holds** 1 (sealed (cocoon)); **where** the gallery (v1) / Deep Rock (v2); **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`.
- **Header gauge** `grow` gauge "Geodes" - st.grow 0-1 (st.cr crystal clusters).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `bone` | gauge | Bone | med.bone (0.6-1.0) | marks 0.72 the rotation, 0.6 the floor |
| held | `nausea` | meter | Nausea | her nausea (the leach's) |  |
| machine | `resin` | lamp | Resin | sealed / scored |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `leach` | Slow the leach | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | bone leached x leach; the geodes grow slower |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `water` | care | slot | Give her water | occ | thirst -0.3 [cooldown 20 clock min] | - | - |
| `score` | release | slot | Score the shell | occ, not scored | the shell scored round her | - | 2 |
| `free` | release | slot | Prise the shell open | scored (else: "Score the shell first.") | she is out; ripe geodes fall at the stand | freed +0.35 | 3 |
| `sour` | sabotage | device | Sour the resin | empty (else: "Someone is in it.") | this shell grows nothing until re-poured | found +0.03 | - |
| `geode` | loot | device | Break off a ripe geode | st.grow >= 0.95 (else: "Nothing is ripe.") | one gem; growth -0.25 [gives `gem_*`] | found +0.03 | - |

- Sequence `out` (release, per slot) "Cut her out":
  1. `score`; done when scored
  2. `free`; done when she is out

- **Looks**: `amber` color "Resin hue" (default #e8a040).
- **Built-in presets**: "Hive" {amber: #e8a040}; "Honey" {amber: #f0c060}.
- **Exposure** (`Kind.exposure` keys): `bone`, `nausea`, `held_s`. **Load on her** (the `toll` gauge, shared maths): leach x bone rate / 0.03.
- **Log keys**: `crack` "A shell cracked: {n} geodes".
- No overload: it holds without power (the resin).

#### 4.4.4 `cradle` - Hush Cradle

- **Holds** 1 (curled (cradle)); **where** the cradles (v1) / the Recovery Wing (v2); **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** a care kind (nothing here takes from the herd; never overloaded).
- **Header gauge** `hush` gauge "Hush" - med.hush 0-1 - mark 0.35: 'rested' needs it.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `sed` | meter | Sedation | her sedation |  |
| held | `rested` | readout | When she is moved on | the Cantor's rested test: plasma, bone, strain, hoarse, hush - each met or not |  |
| held | `mend` | readout | Mending | the parts mending |  |
| machine | `vapour` | lamp | Vapour | on / off (power 0.1) / purged for her |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `purge` | care | slot | Purge the vapour | occ, vapour on (else: "Her air is clean.") | clean air for her stay: sedation fades, no hush gained; mending goes on at half | - | - |
| `free` | release | slot | Cut her down | occ | she is out (sedation lingers 60-120 s unless purged first) | freed +0.35 | - |
| `resin` | loot | device | Scrape hush resin | st.resin >= 1 (else: "No resin yet.") | the condensate [gives `hush_resin`] | - | - |

- Sequence `out` (release, per slot) "Bring her down" - `free` alone is offered too:
  1. `purge`; done when purged and sedation under 0.3; runs: 'clearing'
  2. `free`; done when she is out

- **Looks**: `glow` color "Chrysalis glow" (default #b388ff).
- **Built-in presets**: "Hive" {glow: #b388ff}; "Pale" {glow: #e0d0ff}.
- **Exposure** (`Kind.exposure` keys): `hush`, `sed`, `held_s`. **Load on her** (the `toll` gauge, shared maths): hush rate (0 purged).
- **Log keys**: `woke` "{name} stirred".
- Purging must not lengthen her stay: the hive's 'rested' test waives its hush mark for a woman whose vapour was purged (today `cantor._stock` needs hush >= 0.35 to move her on - an interface to ECONOMY & MINDS, section 8).

#### 4.4.5 `loom` - Labor Loom

- **Holds** 1 (seated (loom), crowned); **where** the Loom Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring her sleeves".
- **Header gauge** `parts` gauge "Parts" - her part progress 0-1; st.tray.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `strain` | meter | Strain | med.strain | mark 0.85: rotation |
| held | `energy` | meter | Energy | her energy |  |
| held | `grip` | meter | Crown grip | the crown's grip (nerve, power, reach) |  |
| machine | `tray` | tray | Tray | st.tray parts |  |
| machine | `pattern` | readout | Pattern | the Mirror Hands pattern in use |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `pace` | Slow the shuttle | device | x | 1 | 0.4 | 0.05 | down only (floor 0.4) | slower hands: strain rises slower |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `rest` | care | slot | Rest her hands | occ, working (else: "Her hands rest.") | the sleeves still for a game hour | - | - |
| `still` | release | slot | Still the sleeves | occ, sleeves moving | the sleeves stop | - | - |
| `crown` | release | slot | Prise the crown off | sleeves still, crowned (else: "Still the sleeves first.") | yours, inert [item: thrall_crown] | - | 2 |
| `free` | release | slot | Draw her arms free | crown off (else: "Prise the crown off first.") | she is out | freed +0.35 | - |
| `snap` | sabotage | device | Snap the shuttle | empty or the sleeves still (else: "Still the sleeves first.") | no parts until a Wright mends it | noise 0.4 | - |
| `tray` | loot | device | Empty the tray | st.tray >= 1 (else: "The tray is empty.") | the parts [gives `(loom parts)`] | - | - |

- Sequence `out` (release, per slot) "Free her":
  1. `still`; done when still
  2. `crown`; done when crown off
  3. `free`; done when she is out

- **Looks**: `weave` color "Weave glow" (default #5dff8a).
- **Built-in presets**: "Hive" {weave: #5dff8a}.
- **Exposure** (`Kind.exposure` keys): `strain`, `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): pace x strain rate (0 resting).
- **Log keys**: `part` "A part: {k}"; `pulse` "The crown pulsed".

#### 4.4.6 `memory` - Memory Loom

- **Holds** 1 (seated reclined (memory)); **where** the Atelier of Faces; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `read` gauge "Reading" - progress 0-1 - marks 0.15 home, 0.40 places, 0.65 kin, 0.85 face.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `headp` | meter | Head pain | her head pain |  |
| held | `shield` | meter | Holding back | ah.shield |  |
| held | `taken` | readout | Taken | what has been taken: her town, places, kin, a face |  |
| machine | `cloud` | readout | The light cloud | st.img words |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `needles` | Slow the reading | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | a slower reading (end time kept) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `still` | care | slot | Still the needles | occ, reading (else: "The needles are still.") | the reading fades out over 10 clock s; lifted after it: no nosebleed and a lighter headache | - | - |
| `scramble` | sabotage | device | Scramble the reading | progress > 0.05 (else: "Nothing read yet.") | this session's reading is lost to the hive | found +0.05 | - |
| `free` | release | slot | Lift the halo | occ | she is out | freed +0.35 | - |

- Sequence `out` (release, per slot) "Lift it gently" - `free` alone is offered too (today's after-effects):
  1. `still`; done when still for 10 clock s; runs: 'fading'
  2. `free`; done when she is out

- **Looks**: `halo` color "Halo glow" (default #9fe8ff).
- **Built-in presets**: "Hive" {halo: #9fe8ff}.
- **Exposure** (`Kind.exposure` keys): `reading`, `head`, `held_s`. **Load on her** (the `toll` gauge, shared maths): needles x reading rate (0 still).
- **Log keys**: `taken` "Taken: {what}".

#### 4.4.7 `organ` - Choir Organ

- **Holds** 1 (upright (organ)); **where** the Choir Crown; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `chord` gauge "Chord" - st.hum 0-1; st.brk.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `hoarse` | meter | Hoarseness | med.hoarse | mark 0.85: rotation |
| machine | `voices` | readout | Voices | st.n in the chord; the hive's reach |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `rest` | care | slot | Rest her voice | occ, humming (else: "She is silent.") | she stops for a game hour; the chord thins | - | - |
| `water` | care | slot | Give her water | occ | thirst -0.3 [cooldown 20 clock min] | - | - |
| `free` | release | slot | Unfasten her | occ | she is out; the chord breaks | freed +0.35, on_alarm 'chord' (existing) | - |
| `crack` | sabotage | device | Crack a pipe | empty (else: "Someone sings in it.") | this alcove's voice is lost until mended | noise 0.6 | - |

- **Looks**: `pipe` color "Pipe glow" (default #5dff8a).
- **Built-in presets**: "Hive" {pipe: #5dff8a}.
- **Exposure** (`Kind.exposure` keys): `hoarse`, `thirst`, `held_s`. **Load on her** (the `toll` gauge, shared maths): hoarse rate / 0.06 (0 resting).
- **Log keys**: `broke` "The chord broke".

#### 4.4.8 `dynamo` - Lumen Dynamo

- **Holds** 3 (walking (wheel), crowned; slotmap `row3`); **where** the Coil Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring her off".
- **Header gauge** `power` gauge "Power" - the power its walkers make against the need.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Walkers | per place: name, energy, strain, on her feet |  |
| held | `strain` | meter | Strain | med.strain | mark 0.85 |
| machine | `spin` | readout | Wheel | st.spin rad/s; walkers |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `pace` | Ease the wheel | device | x | 1 | 0.4 | 0.05 | down only (floor 0.4) | slower walking for every place |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `jam` | sabotage | device | Jam the axle | turning (else: "The axle is already jammed.") | v2: it brakes over 2 s (smooth) and locks | +0.10, noise 0.85 'bang' (existing) | - |
| `brake` | release | device | Brake the wheel | turning (else: "The wheel is still.") | a smooth stop over 3 s | - | - |
| `crown` | release | slot | Prise the crown off | occ, the wheel still (else: "Brake the wheel first.") | yours, inert [item: thrall_crown] | - | 2 |
| `free` | release | slot | Step her off the wheel | crown off (else: "Prise the crown off first.") | she is out | freed +0.35 | - |

- Sequence `out` (release, per slot) "Free her":
  1. `brake`; done when still; runs: 'braking' (3 s)
  2. `crown`; done when crown off
  3. `free`; done when she is out

- **Looks**: `coil` color "Coil glow" (default #5dff8a).
- **Built-in presets**: "Hive" {coil: #5dff8a}.
- **Exposure** (`Kind.exposure` keys): `strain`, `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): pace x strain rate.
- **Log keys**: `stumble` "{name} stumbled"; `jam` "The axle jammed".
- `unjam` stays the hive's own (declared "hive", never offered).

#### 4.4.9 `maw` - Sorting Maw

- **Holds** 1 (maw); **where** the surface, under its hood; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `phase` readout "The Maw" - feelers / strip / scan / band (v2) or mark (v1) / through.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `took` | tray | What it took | the items stripped from her, still in its crop | row button: Take back |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `stay` | care | slot | Stay the brand | occ, before the band or mark step (else: "Too late.") | the band or mark step is skipped for her | - | - |
| `free` | release | slot | Pull her out | occ | she is out | freed +0.35 | - |
| `back` | loot | device | Take back what it took | items in its crop (else: "Its crop is empty.") | an item of hers (to give back to her) [arg: an item index from the offered set; gives `(her own items)`] | - | - |
| `jaw` | sabotage | device | Jam the jaw | empty (else: "Someone is in it.") | intake stops until a Wright frees it | +0.05, noise 0.7 | - |

- **Looks**: `throat` color "Throat glow" (default #5dff8a).
- **Built-in presets**: "Hive" {throat: #5dff8a}.
- **Exposure** (`Kind.exposure` keys): `held_s`. **Load on her** (the `toll` gauge, shared maths): 0 after the strip; her seconds left.
- **Log keys**: `intake` "{name} taken in".

#### 4.4.10 `echo` - Echo Cistern

- **Holds** 1 (kneeling (echo)); **where** the Atelier of Faces; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `voice` gauge "Her voice" - progress 0-1 to keeping it.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `silence` | meter | Her silence | ah.silence |  |
| held | `said` | log | What it made her say | the forced lines |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `bell` | Muffle the bell | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | fewer forced lines; slower keeping |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `reed` | sabotage | device | Crack the bell's reed | a session running (else: "Nothing to spoil.") | her voice is not kept this session | found +0.05 | - |
| `free` | release | slot | Lift the bell | occ | she is out | freed +0.35 | - |

- **Looks**: `bell` color "Bell glow" (default #5dff8a).
- **Built-in presets**: "Hive" {bell: #5dff8a}.
- **Exposure** (`Kind.exposure` keys): `voice`, `held_s`. **Load on her** (the `toll` gauge, shared maths): bell x forced-line rate.
- **Log keys**: `spoke` "She was made to speak".

#### 4.4.11 `vine` - Nutrient Vine

- **Holds** nobody (a fixture); **where** the halls and the Gut Hall; **panel opens from** the anchor block; **tabs** `machine`, `looks`.
- **Header gauge** `pods` gauge "Pods" - st.pods 0-1.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| machine | `q` | readout | Gel | quality (the Palate's), refill rate |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `bowl` | loot | device | Squeeze a pod into a bowl | st.pods >= 0.4 (else: "Too little left: the herd needs it.") | pods -0.2 [gives `hollow_gel`] | - | - |

- **Looks**: `pod` color "Pod glow" (default #9fd08a).
- **Built-in presets**: "Hive" {pod: #9fd08a}.
- No sabotage: it feeds the captives.

#### 4.4.12 `skinvat` - Skin Vat

- **Holds** nobody (a fixture); **where** the Atelier of Faces; **panel opens from** the anchor block; **tabs** `machine`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `grow` gauge "The face" - st.grow 0-1.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| machine | `for` | readout | For | which Mask, and the town's culture of the face |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `spoil` | sabotage | device | Spoil the face | st.grow > 0 (else: "Nothing grows.") | the Mask waits a game day for another | found +0.05 | - |

- **Looks**: `fluid` color "Fluid hue" (default #c8e0b0).
- **Built-in presets**: "Hive" {fluid: #c8e0b0}.

#### 4.4.13 `rest` - Rest Niche

- **Holds** nobody (a fixture); **where** the quarters, the Mending Hall; **panel opens from** the anchor block; **tabs** `machine`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `mend` readout "Mending" - who of the Hollow mends here now, and the ichor it drinks.

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `foul` | sabotage | device | Foul the niche | clean (else: "It is fouled.") | no mending here until a Drone cleans it | found +0.03 | - |

- **Looks**: `glow` color "Niche glow" (default #5dff8a).
- **Built-in presets**: "Hive" {glow: #5dff8a}.

#### 4.4.14 `nexus` - The Cantor's Dais

- **Holds** nobody (a fixture); **where** the Choir Crown; **panel opens from** the anchor block; **tabs** `machine`, `hive`, `tamper`, `looks`.
- **Header gauge** `will` readout "Its will" - the Cantor's top need x want now.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| machine | `needs` | bars | Needs | the hive's shortfalls per line and stock |  |
| machine | `alloc` | list | Planned moves | who it means to move where, and why |  |
| hive | `orders` | log | Orders | the last orders sent |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `smear` | sabotage | device | Smear the glyph ring | not smeared this game hour (else: "It is smeared.") | the Cantor's next allocation is lost | found +0.05, noise 0.2 | - |

- **Looks**: `ring` color "Ring hue" (default #5dff8a).
- **Built-in presets**: "Hive" {ring: #5dff8a}.
- No overload: breaking the dais would end the hive's allocation outright - the Cantor's death is the way to do that.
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

---------------------------------------------------------------------------------------------------------------------

## 6. Implementation plan

### 6.1 The server

**`sentient/hollow/panel_math.py`** (new; pure: no game imports; mirrored line for line by `web/js/hollow/panel_math.js`,
exactly as `sim/display_cfg.py` is by `web/js/display_pose.js`) - 6.2.

**`sentient/hollow/panel_text.py`** (new): every player-facing string the panel engine sends, in one place the word scans
read: `RESULT[code]`, `DONE[(kind, verb)]` (the line an act answers with), `WHY` (shared whys), `PHRASES[key]`, `TAPS[key]`,
`LOG[(kind, key)]` (templates with named fields), `TABS` (labels), `STATES` (lamp words), `FAIL_WORDS` (wave 0's, moved
from `devpanel.js`), the kinds' `describe` lines (moved from `devpanel.js` `DESC` for the 14 existing kinds).

**`sentient/hollow/panel.py`** (new; the engine):

```python
# declarations (imported by each kind's module)
class Wd:      # widget builders returning plain dicts: Wd.gauge(w, label, src, lo, hi, unit="", dec=2, marks=(), ...),
               # Wd.meter, Wd.bars, Wd.vitals, Wd.spark, Wd.wave, Wd.curve, Wd.flow, Wd.map, Wd.log, Wd.readout, Wd.list,
               # Wd.lamp, Wd.slotmap, Wd.button, Wd.toggle, Wd.phrases, Wd.tray, Wd.face, Wd.bones, Wd.pins, Wd.strip,
               # Wd.series, Wd.ring, Wd.note, Wd.section
class Dial:    def __init__(self, p, label, unit, hive, lim, step, dir, on="device", apply="plain", dec=None, effect=""): ...
class Verb:    def __init__(self, v, cls, on, label, when=None, do=None, arg=None, hold=0.0, cd=0.0, needs=None,
                            alarm=None, gives=None, take=None): ...
class Step:    def __init__(self, v, done, ready=None, run=None, prog=None, why=None, auto=False): ...
class Seq:     def __init__(self, s, cls, on, label, steps): ...
class Lock:    def __init__(self, l, ltype, on, label, n, k, verb, ok_text, bad_text, tries=3, lock_s=30.0, sigil=None): ...
class Cos:     def __init__(self, k, ctype, label, default, lo=None, hi=None, step=None, choices=None): ...
class Alarm:   def __init__(self, now=0.0, found=0.0, why="noise", noise=None): ...       # noise = (kind, loudness)
class ArgOffer: ...                                                                        # num/dials/set/glyphs/order/grid/align/pair/hold
class Offer:   def __init__(self, anchor, sig, focus, tab, entries): ...
class Controls:
    def __init__(self, head, tabs, dials=(), verbs=(), seqs=(), locks=(), cos=(), presets=None, logs=None,
                 exposure=(), procedure=(), override=None, overload=False, find=None, variant=None,
                 hive_verbs=()): ...                 # hive_verbs: declared "hive" (unjam, restart, retune, rekey...)

def compile_controls(cls):                    # at @register: validate (ids, classes, steps, dial limits), derive cls.verbs,
                                              # cache the structure per (slots, variant); raise on a bad table (tested)
def legacy_controls(k):                       # 2.16
def struct(k, slots, variant) -> dict         # the cached static spec
def sig_of(structure) -> str                  # "%08x" % zlib.crc32(canonical json)
def values(H, hive, dev, focus, tab) -> dict  # 2.5: every visible widget's value, quantised
def spec(H, hive, dev, conn, focus=0, tab="held") -> dict
def offer(H, hive, dev, vals, focus, tab, rows=None) -> Offer
def send_open(D, conn, cell, first=False, focus=None, tab=None)
def tick_live(D, real_now)                    # from Devices.step every 0.5 real s
def on_push(D, dev)                           # from Devices.push
def act(D, conn, msg) -> dict                 # 3.3's ten steps; returns the hdev_result it sent
def arg_check(entry, arg) -> (bool, clean)    # step 4, pure (tested with junk)
def seq_states(seq, v) -> list                # [[state, why, prog]] per step
def lock_answer(hive, dev, lock, epoch)       # panel_math.lock_pattern on the hive's seed
def lock_try(D, conn, hive, dev, lock, arg) -> code
def find(D, conn, msg)                        # 2.11
def preset(D, conn, msg)                      # 2.12
```

**`sentient/hollow/devices.py`** (changes on wave 0):

* `Kind`: `controls = None`; `procedure = ()`; hooks with safe defaults -
  `exposure(H, hive, dev, slot, n, sm) -> dict` (default `{}`, plus `held_s` when the session clock runs; a kind with a
  `procedure` must say what it does - `compile_controls` refuses a table with a procedure and no `exposure` keys),
  `session_s(H, hive, dev, slot, med) -> float or None` (default `None`: no session clock, for kinds that only hold or mend
  - the Shelf Ward, the Transport Rack, the Hush Cradle; every kind with a `procedure` overrides it, also checked),
  `give_back(H, hive, dev, slot, nid, n) -> float` (ml returned; default 0; the RX rule),
  `emergency(H, hive, dev, slot)` (default: `give_back` then nothing),
  `vals(H, hive, dev, slot, n, sm) -> dict` (the `fn:` values), `find(H, hive, dev, q, by, page)` (census kinds),
  `retune(H, hive, dev, by)` (declared `"hive"`: dials back to the hive's settings; refuses anyone `hive_hand` refuses),
  `do_<verb>(H, hive, dev, slot, arg, by, conn)` per kind verb.
* `Devices`: `by_console` (in `index_hive`), `at(cell)` resolving consoles; `sent`, `holding`, `traces`, `logs`, `lockrt`
  (runtime dicts keyed by connection or device id); `log(dev, key, tone=0, **params)`; `step` calls `panel.tick_live`;
  `push` calls `panel.on_push` instead of re-sending whole panels; `send_panel` becomes `panel.send_open`; `on_message`
  accepts `hdev_focus`, `hdev_find`, `hdev_preset` and passes `hdev_act` to `panel.act` (wave 0's `verb_refusal` stays its
  first three steps); `_leftovers` calls `Kind.give_back` before `on_free` for every `how` but `death` (the RX rule);
  `_put` and `put_record` set `ah["end_t"]` (and the index mirror's `taken.end_t`) from `session_s`; `_update_held` and
  `work` treat `now >= end_t` like the vital floor's soft mark (`ease` + `cantor.ask(..., "done")`); `power_fail`
  unchanged.
* Module functions: `raise_alarm(H, hive, why, level, by, nid=None, pos=None, noise=None)`, `found(H, hive, dev, verb,
  by_unit)`, `metal_tool(item)`, `MONOTONE` (the monitor's counter), `EXPOSURE` (the component names).

**`sentient/hollow/manager.py`**: `on_message`'s tuple gains `hdev_focus`, `hdev_find`, `hdev_preset`; `on_freed` uses
`raise_alarm`; `free_person` refuses a sequence kind's direct free ("Open her device's panel to free her."); `debug()`
adds `REFUSED` and `MONOTONE` totals. **`hooks.py`**: `menu` adds `"free_panel": True` for sequence kinds.
**`sim/player.py`**: `hdev_presets` (default `{}`), saved and loaded with `clean_hdev_presets`. **Each kind's module**: its
`controls` table, `exposure`, `session_s`, `give_back` (kinds with a circuit), `emergency` (kinds with override), `vals`,
`do_<verb>` methods, and `Devices.log` calls with the keys of section 4.

### 6.2 The shared pure maths: `panel_math.py` / `panel_math.js`

One module in each language, the same functions with the same names (snake_case in Python, camelCase in JS), the same
constants and the same rounding (`round_d(v, d) = floor(v * 10**d + 0.5) / 10**d`, the Stand's rule), proved equal on
grids and junk (7.1):

| function | what |
|---|---|
| `round_d`, `num`, `c01`, `clamp` | as `display_cfg` / `display_pose` |
| `BANDS`, `band(name, v) -> (tone, word)` | the vitals bands below, and the load words |
| `dia_of(sys)` | `round_d(0.6 * sys + 9, 0)` (the body keeps the systolic only; the diastolic is shown as this estimate, labelled "est.") |
| `load(kind, x) -> float`, `load_word(v)` | each kind's load formula (section 4), on the values `x` the panel holds; `LOAD_WORDS` Idle < 0.05, Light < 0.35, Steady < 0.6, Heavy < 0.85, At the limit |
| `dial_range(cur, lim, dir)`, `dial_take(arg, cur, lim, dir, step, dec) -> value or None` | 3.3's dial rule (the browser uses it to limit the slider; the server to judge) |
| `orrery_rate(gov, power)`, `orrery_proj(gov, hb, ml, cap, end_t, now)`; `thorn_titre(doses, now)`, `bloom_curve(t0, now)`; `galvanic_power(cells)`; `throughput(rhythm)`; and one `proj_<kind>` per kind with a dial | the projections the panel previews with; the kind's procedure uses the same function and constants (one formula, two languages) |
| `fnv1a32(s)`, `mulberry32(seed) -> rand()` | `util.js`'s `strHash` and `rng`, twinned (32-bit masks; ASCII keys) |
| `lock_pattern(seed, dev_id, lock_id, epoch, ltype, n, k)`, `lock_ok(ltype, pattern, arg)`, `pins_ok(rows, grid)`, `timing_ok(rt, t0, period, win)`, `align_quality(target, arg)` | 2.10 |
| `glyph_word(key)`, `glyph_num(x)`, `glyph_line(key, nums)` | 2.13 |
| `clean_cos(fields, raw, cur) -> (cfg, changed)`, `preset_name(raw)` | 2.12 (the Stand's junk rules: NaN, Infinity, bools as numbers, bad colours, over 32 keys) |
| `EXPOSURE`, `PHASE_PERIOD = 2.4`, `TIMING_WIN = 0.22`, `HOLD_MARGIN = 0.15` | constants both sides read |

The two primitives every deterministic pattern rests on, as Python twins of `util.js`'s `strHash` (FNV-1a) and `rng`
(mulberry32) - checked bit for bit in Node on five keys (the empty string and a 32-bit-max seed among them):

```python
def fnv1a32(s):                        # ASCII keys only (device ids, lock ids, log keys): asserted
    h = 0x811c9dc5
    for ch in s:
        h ^= ord(ch)
        h = (h * 0x01000193) & 0xffffffff
    return h

def _imul(x, y):
    return ((x & 0xffffffff) * (y & 0xffffffff)) & 0xffffffff

def mulberry32(seed):
    st = [seed & 0xffffffff]
    def rand():
        a = (st[0] + 0x6D2B79F5) & 0xffffffff
        st[0] = a
        t = _imul(a ^ (a >> 15), 1 | a)
        t = ((t + _imul(t ^ (t >> 7), 61 | t)) & 0xffffffff) ^ t
        return ((t ^ (t >> 14)) & 0xffffffff) / 4294967296.0
    return rand
```

The vitals bands (upper bound exclusive, tone 0 ok - 3 critical, word):

| name | bands |
|---|---|
| `hr` (bpm) | < 40 crit "very slow"; < 50 bad "slow"; < 55 warn "low"; < 100 ok "steady"; < 120 warn "quick"; < 140 bad "racing"; else crit "pounding" |
| `sys` (mmHg) | < 70 crit "collapsing"; < 85 bad "very low"; < 95 warn "low"; < 140 ok "normal"; < 160 warn "high"; else bad "very high" |
| `spo2` (%) | < 85 crit "failing"; < 90 bad "very low"; < 94 warn "low"; else ok "good" |
| `temp` (C) | < 34 crit "dangerously cold"; < 35 bad "cold"; < 36 warn "cool"; < 37.5 ok "normal"; < 38.5 warn "feverish"; < 39.5 bad "high fever"; else crit "dangerous fever" |
| `pain` | < 0.15 ok "none"; < 0.4 warn "aching"; < 0.7 bad "in pain"; else crit "severe" |
| `stress` | < 0.3 ok "settled"; < 0.6 warn "strained"; < 0.8 bad "distressed"; else crit "overwhelmed" |
| `con` | < 0.25 crit "unconscious"; < 0.55 bad "fading"; < 0.85 warn "drowsy"; else ok "awake" |
| `fear` | < 0.15 ok "calm"; < 0.4 warn "uneasy"; < 0.65 bad "afraid"; < 0.85 crit "terrified"; else crit "beside herself" (wave 0's `fearWord`) |
| `energy` | < 0.1 crit "spent"; < 0.25 bad "exhausted"; < 0.5 warn "tired"; else ok "rested" |
| `thirst` / `hunger` | < 0.3 ok "fine"; < 0.6 warn "thirsty" / "hungry"; < 0.85 bad "parched" / "starving"; else crit "desperate" |
| `blood` (fraction kept) | < 0.6 crit "critical"; < 0.7 bad "heavy loss"; < 0.85 warn "pale"; else ok "full" |

The marks the bands meet are the vital floor's (`FLOOR`) and the selection's stops (SpO2 94, heart rate 130, blood
pressure 95), so a panel never calls "ok" what a device stops for.

### 6.3 The client, at the level of the protocol

CLIENT owns the renderer; this is the contract it renders to and the tests hold it to:

* **Modules.** `web/js/hollow/panel2.js` exports `devicePanel(game, m)` (the same name and signature as today, so
  `Hollow.openPanel` keeps working) returning an object with `kind = 'hdev'`, `pos`, `sig`, `refresh(m)` (an `hdev_open`:
  same `sig` - values in place; new - rebuild keeping tab, focus, scroll, drag, armed, hold), `onLive(m)`, `onResult(m)`,
  `onFound(m)`, `onPresets(m)`, `onState(m)` (cfg only, as today's `_takeCfg`), `tick(dt)` (distance, block gone, death -
  as today), `dispose()`, and `widgets` (`id -> {el, set(value)}`) for tests. `panel_math.js` and `glyphs.js` beside it;
  `devpanel.js` is retired (its tests move to the new contract).
* **Routing.** `game.js` adds `on('hdev_live' | 'hdev_result' | 'hdev_found' | 'hdev_presets', ...)` to `Hollow`, which
  passes each to the open panel at the same `pos`; `Hollow.rejoin()` (wave 0) stays.
* **Outgoing.** `hdev_focus` on every focus or tab change (debounced 100 ms); `hdev_act` with `rid` (a counter per panel),
  `ph`, `arg`; dials send on release only; `hdev_cfg` as today (160 ms throttle + final); `hdev_preset`; `hdev_find`
  (at most 4 a second, Enter or 300 ms after typing stops); `map_marker` for Mark; `hdev_close` on dispose.
* **State kept across refreshes.** `dragKey` (a dial or cosmetic being dragged: an echo never moves it), `pending`
  cosmetics, the armed button (by verb and place: survives a refresh whose spec still offers it), the hold in progress (by
  verb and place: a refresh that no longer offers it cancels it and shows "The panel changed under your hand.").
* **Previews.** A dial being dragged recomputes `toll`, the header gauge's ghost needle and the dial's notes through
  `panel_math` before anything is sent; cosmetics preview on the device (`devices.preview`, as today).
* **The DOM contract the tests read.** Root `#hdev-panel.hv2`; every widget root `[data-w="<id>"]`; every verb control
  `[data-a="<verb>"]` (and `[data-slot]` for per-place ones); tabs `[data-tab="<id>"]` with `.on` for the active one;
  steps `[data-step="<seq>.<i>"]` with `data-state`; the result line `.hv-result`; a hold ring `.hv-hold` with `data-prog`;
  the find input `input[data-k="find"]` and rows `[data-row]`; cosmetic inputs `[data-k="<key>"]` (as today).
* **NPC menu.** A captive's menu entry `free` with `free_panel` sends `hdev_open {pos, focus, tab: "held"}`.
* **The world.** The device draws its locks' clues from the tile's `st.clue` and plays `hollow_overload` and
  `hollow_hold_noise` (two new fx, `fx.js`); nothing else in the device visuals depends on the panel.

### 6.4 Order of work

The panel lands in the infrastructure wave, after wave 0 (on which it builds) and before the first new kind, because
every kind needs it:

1. `panel_math.py` + `panel_math.js` and their parity test; `panel_text.py` (+ its word scan).
2. `panel.py` with the legacy adapter, the devices.py hooks, offers v2 and the guard v2, results, holds, sequences, locks,
   find, presets; `raise_alarm` (and migrate `on_freed`, `halt`, `jam`, the chord); the RX rule (`give_back`: the frame
   first); the session clock (with ECONOMY & MINDS: `session_s` for the 14 kinds, `cantor.ask(..., "done")`).
3. CLIENT's `panel2.js` and `glyphs.js`, the routing, the NPC menu; the Node panel tests.
4. The 14 existing kinds' v2 tables (4.4), each with `exposure`, `session_s`, `give_back` where it has a circuit,
   `emergency` where it has an override; `test_hollow_panel` and the fuzz suite over them; `test_hollow_safety` updated.
5. Each kind wave (selection.md section 10: utilities and transit; herd-keeping; blood, growth, flight and the gut; minds
   and the nerve) lands each kind with its table and hooks; the fuzz iterates `KINDS`, so a new kind is fuzzed the day it
   registers.

### 6.5 Budgets

| what | budget | how it is met |
|---|---|---|
| a spec build (server) | <= 2 ms | the structure cached per (kind, slots, variant); values only |
| a live tick (server) | <= 0.3 ms per open panel, 0-2 panels open | visible widgets only; closed-form values; no record loads |
| an act (server) | <= 1 ms + the monitor's <= 0.1 ms | exposure is closed form over at most 10 places |
| a spec (network) | <= 16 KB (the largest: Shelf Ward, Galvanic String) | short keys, static fields once |
| live (network) | <= 1.5 KB a message, <= 3 KB/s | deltas only, 2 Hz, quantised values |
| the first build (browser) | <= 25 ms in a browser, <= 60 ms in Node, for the largest spec | one DOM build per sig; SVG gauges from a shared template |
| an update (browser) | <= 2 ms a live message | `set(value)` per changed widget; DOM writes batched in a frame |
| animation (browser) | waves <= 30 fps, only the visible tab; zero work for hidden tabs | |

---------------------------------------------------------------------------------------------------------------------

## 7. Tests

### 7.1 The suites

| suite | runs | proves |
|---|---|---|
| `tests/test_hollow_panel_math.py` (new; Python and Node, < 5 s) | `panel_math.py` and `panel_math.js` on the same JSON inputs | I-PARITY: `round_d` on exact halves for 0-3 decimals; every band on a grid and junk; `dia_of`; every kind's `load` and `proj_<kind>` on grids; `fnv1a32` on 500 ASCII keys; `mulberry32`'s first 1000 values for 50 seeds; `lock_pattern` (match, order, timing, align) for 200 keys; `glyph_word` / `glyph_num` / `glyph_line`; `clean_cos` on every field type with the Stand's junk list (`test_display_stand.clean_cases`'s values); `preset_name` |
| `tests/test_hollow_panel.py` (new; stand-ins, < 10 s; `--world` adds a live hive, ~15 s) | the engine | I-DECL and I-WORDS over all 47 tables (ids unique; classes; steps declared; dial limits; every string scanned); `sig` stable across calls and processes and unchanged by values; every spec <= 16 KB with every place occupied; values <= 0.3 ms; offers = exactly the enabled verbs in view; the refusal order (a table of messages: junk verbs, junk arguments, wrong phases, stale, other places) -> codes and `REFUSED`; holds (short, long, cancel, closed, walked off, the verb withdrawn mid-hold); sequences (states on scripted values; a step undone by the hive relocks the later ones; nothing stored); locks (patterns equal `panel_math`'s; three wrong -> locked out 30 s; re-key changes the pattern; the sigil path); find (sanitising, two letters, kin rows, census only, pages, 4 a second, row offers); presets (save, load, delete, reset, limits, reserved names, the player's save round trip with junk); `raise_alarm` (levels, noise, minds; creative: nothing, no record) and `found`; I-RX for every kind with `give_back` through every `how`; the session clock (`end_t` set by `put` and `put_record`, never raised by any verb, ease and ask at it); the NPC menu's `free_panel` and `free_person`'s refusal; the legacy adapter; the theme coverage (a `THEMES` table in the test, copied from selection.md's control lines: each
class the selection names for a kind has a verb, a dial or a widget). World: every device of a large v2 hive opens, lives 30 real s without an error; one release sequence completed end to end per family (the Orrery, the Endless Stair, a Galvanic bridge, the Censer cap, a Tally find and Mark) |
| `tests/test_hollow_controls_fuzz.py` (new, < 90 s at the default size) | 7.2 | I-MS, I-GUARD, I-OUT, I-PREFIX, I-TRAP, I-CARE, I-QUIET for every registered kind |
| `tests/test_hollow_devices.py` (Node; the panel section rewritten, < 3 s) | `panel2.js` in the tiny DOM | 7.3 |
| `tests/test_hollow_safety.py` (wave 0) | `sec_verbs` | the declared-verb check reads the v2 tables; junk `arg` and `ph` added to the junk list; 2622+ verbs still reach nothing |
| `tests/test_hollow_creative.py` | a survival and a creative pair | a sabotage and a free in creative mode: no level, no minds, no record, no noise |

### 7.2 The fuzz

* **The stand-in hive.** One device of every registered kind (multi-place kinds full), occupied by real `make_npc` adult
  women with bodies drawn from healthy to tired (never past the vital floor's soft marks: wave 0's floor tests cover
  those), lines and stocks at random working levels (`economy.settle` runnable on a stand-in), the Cantor frozen
  (no allocation: the hive's decisions are not the verb's).
* **The walk.** For each kind, `N` walks (default 60, `FUZZ_N` to scale) of 30 steps from a fresh hive, seeded
  `Random(7001 + kind index)`: each step one of - the kind's `work` for a random `dtc` up to 300 clock s; a hive lever
  (`restart`, `retune`, `unjam` with `by="hive"`); a player verb chosen from the current offers with an argument drawn
  from: the limit, the current value, current +- one step, a random in-range value, and junk (NaN, strings, bools, lists,
  huge numbers) - sent as the real `hdev_act` message through `Devices.on_message`.
* **The oracles at each player verb.** I-MS on every occupant of the hive (`exposure` before and after), procedure flags,
  `end_t`, occupancy, dial directions, I-QUIET (deep compare of the hive's records for `info` / `cosmetic`), I-GUARD (a spy
  on every `when`/`do`: junk never reaches them), `MONOTONE` stays empty; after a release: the RX check (her blood and
  circuit) and her place empty; after a trap-stop offer: the carrier is empty (I-TRAP).
* **I-OUT.** After every step, for every occupied place: a breadth-first search over offered release verbs (simulating
  waits of up to 30 real s and the kind's runs) reaches her freedom.
* **I-PREFIX.** For every sequence, for every prefix: from a fresh state, apply the prefix and compare exposure with the
  state before its first step.
* **I-CARE (the twin hive).** For every line or quiet sabotage verb: deep-copy the hive (records and bodies), apply the verb
  in one copy, run a game hour of `economy.settle` and `devices.work` in both (`dtc` 50), and compare every occupant's harm (med
  deltas, blood, temperature, thirst, hunger): the sabotaged copy never worse beyond 1e-6.
* **The exposure's honesty (per kind, U-EXP).** Run the kind's `tick` for a game hour on a woman and compare what happened
  with what `exposure` projected at the start: each component within 10 % (or 0.01 absolute). A kind whose `exposure` lies
  cannot pass the invariant by lying.

### 7.3 The Node panel tests (the tiny DOM, extended)

The harness of `test_hollow_devices.py` (`RUN_JS`'s `El`, fake clock) gains `createElementNS`, `dataset`, `focus()`,
`dispatchEvent` with `key` for `keydown` / `keyup`, and no `getContext` (a wave must not throw without a canvas). Checks:

* **Built once:** 100 refreshes with the same `sig` keep every element object (identity) and rebuild nothing; values change
  in place; a new `sig` rebuilds and keeps the tab, the focus and the scroll.
* **Kept across refreshes:** an armed `arm` button stays armed; a dial being dragged is not moved by an `hdev_live` echo; a
  hold in progress survives a refresh that still offers it and is cancelled by one that does not.
* **One-way dials:** pointer drags and keys (arrows, PageDown/Up, Home) never move a dial out of `range`; a live update
  that shrinks `range` moves the knob to the new current value; the message on release carries `[p, value]` once.
* **Holds:** with the fake clock - a release before `hold` sends `up` and shows "You let go too soon." on the server's
  answer; a full hold sends `up` once; Escape cancels.
* **Sequences, locks, find, presets:** only ready steps respond; lock rings turn without messages and Submit sends one;
  find sends `hdev_find`, renders rows, Mark sends `map_marker`; presets load/save/delete messages; Reset.
* **Keyboard:** `[` `]` switch tabs and send `hdev_focus`; digits focus places; Tab order follows the reading order.
* **Robustness:** malformed specs (missing fields, unknown widget types, wrong value shapes, NaN) never throw and show a
  dash; unknown `hdev_result` codes show their text.
* **The light rule:** over 300 frames of animated widgets (a running step, a timing lock, a wave), no opacity or filter
  brightness changes by more than 0.25 between frames.
* **Cost:** the largest spec builds in <= 60 ms and a live message applies in <= 2 ms in Node.

### 7.4 Pictures

`tools/hollow_ui_shots.mjs` gains a panel sheet: every kind's panel, each tab, with a stand-in spec and values (occupied
and empty, a failing woman, a running step, a locked-out lock), written outside the repository (`--out`); read every PNG.

---------------------------------------------------------------------------------------------------------------------

## 8. The interfaces this design assumes from the other three

**LAYOUT** - console cells for big, hanging and overhead devices (the Censer's chain-pull console, the Choir Lung's ring
console, the Inmost Heart's landing consoles on decks 2 and 3, the Carillon's rim console, each Shelf Ward gallery's grille
board, each Throatway station's switchboard), each within reach of a standing cell, listed in the plan and copied into
`hive["consoles"]` (a console is a block the player can aim at; a new `hdev_console` block appended to the device block
list, or an existing plate tagged `hollow_device` - LAYOUT's choice; either way its tile names the device); the room of
each Shelf Ward tier (the gallery a find covers); `dev["deck"]` for the header's deck power; a device variant fixed at
founding where a kind has one (`dev["var"]`).

**ECONOMY & MINDS** (economy_minds.md, read with this design's last draft; its names are used throughout) - per kind,
in its `KindSpec` and module: the `st` keys and the procedures reading the dials (`panel.dial(dev, p, slot)`, scaled with
`ECO.rate`), the procedure flags, `exposure` (by default from `KindSpec.med` rates x the kind's current rate and dials),
`session` (R3: the session clock reads `cap_h` and `kind`), `give_back`, `emergency`, `vals` (or the values those names
stand for in section 4: keys may be renamed, behaviour not); `compile_controls` fills `KindSpec.verbs` and
`KindSpec.effects` (their 4.2) from each kind's `Controls`, so their registry-sync test sees them. From the economy:
`ECO.level`, `ECO.power_at`, `ECO.band`, `ECO.rate`, `ECO.draw(..., care=False)`, `ECO.view`, `ECO.needs`,
`cantor.view(hive)` (the Nexus, Tally and Somnarium panels), `ECO.sabotage` and `ECO.take_loot` applying the effect keys of
8.1 **without raising the alarm themselves** (3.9); `economy.settle` runnable on a stand-in (the twin-hive test); the
census `{"nid", "col", "deck", "dev", "pos", "t", "dim"}`, the ledger, `hive["eco"]["study"]`; `cantor.ask(..., "done")`
at a session's end; the event words `phrase` and `tap` in the MindSpecs (their 7.2) read from `ah["phrase_ev"]` /
`ah["tap_ev"]`; the line logs behind `fn:whispers`, `fn:talk`, `fn:answers` (their social 7.6); discovery calling
`devices.found` (a Wright's service, a failed mission, a frozen census); the hive-only services that undo the player
(`retune`, `rekey`, and their R7 levers: `restart`, `unjam`, `rebalance`, `rethread`, `unbind`, `regrow`, `refill`);
regrowth after `break` (their 3.1); the fallbacks the boundary needs - care rounds without the Tally, food calls without
the Carillon, the vines' base refill without the Palate - and the Hush Cradle's rested test waiving hush after a purge.
The alarm levels of section 4 replace R7's provisional ones; `freeze:census`, `shift_cut` and the `stale:` targets marked
NEW in 8.1 are proposed additions to their 2.11.

**CLIENT** - `panel2.js` and `glyphs.js` rendering 2.4 and section 5 with the DOM contract of 6.3; the clue drawings on
the devices (`st.clue`); the fx `hollow_overload` and `hollow_hold_noise`; the NPC menu's `free_panel`; the tiny-DOM
extensions in `test_hollow_devices.py`.


### 8.1 Each sabotage and loot verb's effect key (for `ECO.sabotage` / `ECO.take_loot`)

`stop`, `jam`, `line_zero:<line>:<h>`, `stock_spoil:<res>:<n>`, `stale:<what>`, `lockout:<h>`, `false_sum`,
`nerve_zero:<deck>:<h>`, `break` are economy_minds.md 2.11's keys; `take <res> <n>` is `ECO.take_loot`; `-` is the device's
own state (no economy effect); `(step)` is a sequence step before the one that applies the effect; NEW marks a proposed
key.

| kind | verb -> effect key |
|---|---|
| `carousel` | `jam` -> jam; `cloud` -> stale:ledger; `band` -> take band |
| `tally` | `dim` -> - (a false 'missing' alarm at her last place); `tangle` -> freeze:census:1 (NEW); `silence` -> - (census[band].silent); `bands` -> take band |
| `shelfward` | `jam_open` -> - (the niche out of use); `bl_open` -> (step); `bl_pawl` -> line_zero:mainspring:0 (until the pawl is reset) |
| `censer` | `brake` -> (step); `cap` -> stop; `crack` -> stock_spoil:resin:all; `canister` -> take resin 4 |
| `carillon` | `spindle` -> (step); `wedge` -> stop; `muffle` -> - (a chime's patterns are noise); `pins` -> lockout:24 |
| `lavage` | `vent` -> stop; `jam` -> jam |
| `drover` | `jam` -> jam |
| `consoler` | `reed` -> take voice_reed |
| `mimic` | `wipe` -> stale:reel; `catch` -> take mimic_reel |
| `lexicon` | `salt` -> stale:lexicon; `take` -> take the hoard item itself |
| `ignition` | `slip` -> stop; `chain1` -> (step); `chain2` -> (step); `chain3` -> (step); `chain4` -> line_zero:charge:0 |
| `lung` | `decouple` -> (step); `valve1` -> (step); `valve2` -> (step); `valve3` -> line_zero:pneuma:2 (+ rhythm at its floor 2 gh) |
| `orrery` | `weight` -> jam; `flask` -> take haem 1 |
| `spinneret` | `toggle` -> jam (when right: regrow, 1 bloom); `snarl` -> stock_spoil:clotsilk:tray; `bobbin` -> take clotsilk |
| `thorn` | `latch` -> (step); `pin` -> (step); `glyph` -> jam (when right); `drain` -> stock_spoil:towndust:2; `flood` -> stock_spoil:serum:session; `vials` -> take serum |
| `bellows` | `puncture` -> stock_spoil:ichor:150; `backflush` -> stock_spoil:ichor:tray; `vials` -> take ichor 50 a vial |
| `bloom` | `wither` -> stock_spoil:bloom:flask; `chill` -> stop; `flask` -> take bloom 1 |
| `orchard` | `dripflask` -> take gel 0.2 + water 0.3; `salt` -> take salt |
| `arbour` | `splint` -> take splint; `silk` -> take clotsilk |
| `inmost` | `cock` -> (step); `closecock` -> line_zero:flow:2 (flow 0.2); `tap` -> take lumen 1 |
| `lattice` | `housing` -> (step); `rings` -> (step); `closeh` -> false_sum |
| `murmur` | `cut` -> line_zero:calm@deck:0 (that deck's share from it, until mended) |
| `galvanic` | `open` -> stop (the pile into its rod); `tap` -> take lumen |
| `stepmill` | `jam` -> jam; `crown` -> take crown (her inert Thrall Crown) |
| `galley` | `crack` -> (step); `openv` -> line_zero:sap:1; `uncouple` -> stop; `crown` -> take crown |
| `yoke` | `foul` -> stop |
| `palate` | `crop` -> (step); `valves` -> stale:home (when right); `gel` -> take gel; `homegel` -> take gel (as home_gel); `salt` -> take salt |
| `somnarium` | `cutclock` -> shift_cut (NEW: their R7's 'shift cut') |
| `mindseye` | `smear` -> stale:designs; `slate` -> take design_slate |
| `mirrorhands` | `scramble` -> stale:hands; `spool` -> take hand_spool |
| `throatway` | `bleed` -> line_zero:pneuma:0; `wheels` -> lockout:2 (when right); `goods` -> take the capsule's crate |
| `vigil` | `shade` -> - (her light hidden); `junction` -> (step); `catch` -> (step); `seal` -> - (2 gh looped picture); `blind` -> - (the relay cut); `cell` -> take lumen 1 |
| `ganglion` | `cap` -> (step); `rod` -> nerve_zero:<deck>:1 |
| `berth` | `drain` -> stop |
| `frame` | `halt` -> stop; `choke` -> stop (the gland: no gem); `gem` -> take gems 1 |
| `cocoon` | `sour` -> stop; `geode` -> take gems 1 |
| `cradle` | `resin` -> take resin 1 |
| `loom` | `snap` -> jam; `tray` -> take the tray; `crown` -> take crown |
| `memory` | `scramble` -> stale:reading (NEW what) |
| `organ` | `crack` -> jam (that alcove) |
| `dynamo` | `jam` -> jam; `crown` -> take crown |
| `maw` | `jaw` -> jam; `back` -> take her item back |
| `echo` | `reed` -> stale:voice (NEW what) |
| `vine` | `bowl` -> take gel 0.2 |
| `skinvat` | `spoil` -> stale:face (NEW what) |
| `rest` | `foul` -> stop |
| `nexus` | `smear` -> stale:alloc (NEW what: the next allocation) |
| (framework) | `ov_open` -> (step); `ov_push` -> break (after the fuse, empty only); `override` -> stop (the device idle until a Wright's restart) |

---------------------------------------------------------------------------------------------------------------------

## 9. Risks and points left open

1. **A kind's `exposure` that lies** would let a harmful lever through. Mitigation: U-EXP (7.2) compares the projection
   with a real game hour of `tick` for every kind; the monitor counts any breach in play.
2. **The session clock changes every kind's rotation.** It is the one framework rule this design needs that touches the
   economy; it lands with the panel in the infrastructure wave and ECONOMY & MINDS owns the lengths (`session_s`).
3. **Tedium.** Sequences are at most four steps, holds at most 3 s (the Galvanic bridge and the overload are the longest
   chains), and every multi-step release has a 3 s override. Playtesting may shorten waits (the bowl's 20 clock s).
4. **Spec size and density** on the largest kinds: the slot map shows one woman at a time; Compact mode and folding exist
   from the start.
5. **Balance of care levers.** A player can ease every governor in a hall; the hive retunes on its service rounds
   (ECONOMY decides how fast). Care is never punished; only quiet sabotage and loud acts raise the alarm.
6. **Phrase and tap strengths** (hope +0.15, fear -0.10) are the minds' to tune within their caps.
7. **Left open for later:** a player's journal entry from "Copy the sum" is browser-only (`game.journal`, like news) and
   lost on reload; whether presets should be shared between kinds with the same looks (not now: per kind).

