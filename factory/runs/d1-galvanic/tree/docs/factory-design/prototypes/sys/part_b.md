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

