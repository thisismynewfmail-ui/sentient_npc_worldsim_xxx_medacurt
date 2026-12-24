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

