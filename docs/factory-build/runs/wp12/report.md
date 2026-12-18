# WP-12 Panel v2 renderer, client (CLIENT, I-B) - builder report

Worktree `/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp12`, branch `fp/wp12`, base `factory`
at `feec39f`. Every commit signed (gpgsig checked after each). Worktree clean; owncheck CLEAN.


## Repair round (after the verifier's FAIL, runs/wp12/verdict.md) - DONE at `6e80c43`

The verifier found no BLOCKER or MUST and 11 SHOULD/NIT items. Each was confirmed on the pre-repair code (`f6c52b2`)
before any change, fixed at the root on `fp/wp12`, and proved by a check that fails with the fix reverted.

**Repair commits** (all signed, each ending with the two attribution lines): `1dcbaad` (the stylesheet's light rule),
`f98689a` (waiting controls, reduced motion, controls.md's forms, arms, the dial's echo, a11y, sprites, prototype-free
maps), `5eac232` (suite sections 12-17), `7fb1475` (a test-harness leak that hid the stopPropagation check), `c9bd16f`
(map nodes with the plan's x/z), `3439356` (full-swing overlays fade 0.25 s linear, after a dropped-frame reading in
Chromium), `0d48c45` and `6e80c43` (a place's tone word placed and wrapped so 'critical' is never cut; read from the
pictures), `c72e264` (a census row's tone in a word). owncheck: CLEAN (the same 5 files).

### Findings: confirmation, root cause, fix, proof

| # | finding | confirmed on f6c52b2 | root cause and fix | proof (fails with the fix reverted) |
|---|---|---|---|---|
| 1 | light rule in the stylesheet (boundary/SHOULD) | Chromium probe (out/wp12/repair/light_before.json): 0.55 a frame (lock body), 0.60 (ring station), 0.55 (empty cells, ward filter), 0.40 (latch); under reduced motion 1.00 (the hold ring) and 0.42 (a disabled key) | state rules set opacity/brightness on elements with no transition, and the reduced-motion block was `transition: none !important` for everything. Now every element whose state rules change opacity or filter carries a 0.2 s transition (`.hv-lbody .hv-latch .hv-cell .hv-station .hv-place .hv-w`); brightness carried by a background moves onto properties that ease (drum pins and the pin lock: an `::after` overlay's opacity; order-lock toggle: a filter; a step's node: background-color; the vitals' critical tint: an overlay); the reduced-motion block keeps opacity/filter/colour transitions (0.2 s) and drops only movement | suite section 12: a cascade of the panel's own stylesheet (179 rules) with its transitions in the tiny page, 300 frames of server and player state changes + the ward's filter, normal and reduced motion: worst 0.200 (normal; the lamp's own JS easing) / 0.188 (reduced). Mutations R1 (the old CSS: 4 FAIL), R1b (old reduced block), R1c (one transition removed), R1d (pins by background swap) all caught. Chromium after: see below |
| 2 | no pulse rate/swing check | the verifier's M20/M21/M22 survive | suite section 13: each pulse (running step, order clue, timing ring) swing <= 0.22 and rate <= 2 Hz over 5 s; the vitals monitor and a wave say the rate they draw (`data-hz`, capped at 2) | M20 (3 Hz), M21 (+-45 %), M22 (beat uncapped), R2 (ring at 4 Hz), R2b (wave uncapped) caught |
| 3 | reduced motion stopped only CSS | Chromium probe: trace, sweep, needle, beads and waves move; run swell, order clue and timing ring swing 0.44 | the panel reads `prefers-reduced-motion` (matchMedia, followed while open, released on dispose) into `ctx.calm()`; widgets then draw the vitals trace and waves still (no sweep), stop and fade the flow's beads, set needles and map tokens at once, hold a running step and a faltering lamp steady, show the order clue as numerals ("Read still: press the glyph marked 1, then 2...") and the timing lock's moment in words ("Now - catch it." / "Not yet: wait for it..."); the hold ring and cooldown rings (progress) stay | suite section 14; R3 (calm always false: 6 FAIL), R3b, R3c caught. Chromium after: see below |
| 4 | a waiting control still sent | probe2: 3 clicks on Take -> 3 acts; the flask key 2 acts 150 ms apart | `_act` refuses a tap or down from a widget whose act is unanswered (2 s at most, as the grey); a hold's up/cancel always go; a waiting dial is inert. The suite's older scenarios fired several acts on one widget without answers - they now answer like the server (`answerAll`) | sections 3, 5, 15 (Take x3 -> 1, then 2 after the answer; flask x2 -> 1, again after 2 s; a quick hold still sends up; a second Submit sends nothing); R4 caught; verifier probe2 after: 1 act each |
| 5 | WP-11's forms followed where controls.md differs | code read | (a) a tray row is taken unless it says `en: false` (CONTROLS 2.4 row `{i, k, label, n, note}`; WP-11's `en`/note still honoured); (b) row verbs go with `slot: null` - controls.md agrees (2.1 "slot int or null"; 3.3: `verb_slot` maps null to place 0, which is where 2.11 keys `(verb, 0)`); WP-11 keys the offer `(verb, None)`; both take null - recorded below for WP-21; (c) a gauge draws its live marks `{v, m}` (knuckles of their own, moved in place); also the Tally's row verb reads "Silence her vial" (CONTROLS 4.1.2) | section 17; R5, R5b caught |
| 6 | routing/focus guards untested | M5, M6, M12, M13, M16 survive | section 16: another place's values leave her widgets alone (the device's are applied), another device's live values and answers are ignored (the wait is not ended), handled keys stop at the panel (and the panel did take them), the window listener goes on dispose. The first version of the keys check passed under M5 because section 11's hand-over window was never closed and its own capture listener took the key - fixed in the harness (`7fb1475`) | M5, M6, M12, M13, M16 caught (29/29 overall) |
| 7 | an armed key survived `en: false` | probe1 (b) | `mkButton.set` disarms an arm key whose value says it is not offered (CONTROLS 6.3) | section 15; R7 caught; probe1 after: not armed while disabled, one click after re-enabling only asks |
| 8 | the dial snapped back after release | probe1 (a): 1.0 -> 0.65 -> 1.0 | a released dial is busy while its act waits (the echo is held back) and keeps the value it sent; a done answer drops an older held-back echo (one already carrying the sent value is kept), any other answer puts the knob back; the ghost needles go when the server's setting is shown | section 15; R8, R8b caught; probe1 after: snappedBack false |
| 9 | a11y details | probe2: 4 meters role null | meters are `role=meter` with value/valuetext; the spark's and map tokens' hover text are SVG `<title>` children; a place says its tone in words (title, aria-label, and in the tile's numbers row for warn/bad/critical; a census row likewise in its title and label) | section 17; R9, R9b, R9c caught |
| 10 | tray rows at open had no sprite | code: the first `_itemIcon` call started a dynamic import and returned null; rows never retried | `sprites.js` is imported with the module (no import-time side effects; ui.js and panels.js already import it statically; the Node suites copy it) | section 17 (a canvas that answers like one in the tiny page): the row at open has `url(data:image/...)`; R10 (the old late import) caught |
| 11 | prototype-named ids / `__proto__` in vals | probe1 (c): 'constructor' drawn, not registered; P.vals' prototype replaced | the panel's id-keyed maps are `Object.create(null)` | section 17; R11, R11b caught (probe1 after: `consRegistered` true; its `valsProtoPolluted` reads true only because the prototype is now null, not Object.prototype - section 17 checks it stays null) |

### Acceptance (re-run at the repair head through hrun; logs in runs/wp12/logs/)

| command | rc | result |
|---|---|---|
| `hrun wp12 light 120 tests/test_hollow_panel_client.py` | 0 | 122 ok, 0 FAIL, 2.7 s at `6e80c43` (2.1-3.5 s with the machine loaded; < 4 s) (was 81) |
| `hrun wp12 light 300 tests/test_hollow_devices.py` | 0 | 57 ok |
| `hrun wp12 light 300 tests/test_hollow_words.py` | 0 | 19 ok (the new strings are scanned) |
| `hrun wp12 light 600 tests/test_hollow_panel_math.py` | 0 | 53 ok |
| `hrun wp12 light 600 tests/test_hollow_people.py --no-browser` | 0 | 101 ok |
| `hrun wp12 light 600 tests/test_hud.py --no-browser` | 0 | 29 ok |
| `hrun wp12 heavy 900 out/wp12/repair/tools/mutate_r.py` | 0 | 29 of 29 reverted repairs / replayed verifier mutations caught (logs 043724_12019 and, at `c72e264`, 045238_20489) |
| owncheck `--base feec39f --head HEAD --allow runs/wp12/allow.txt` | 0 | CLEAN (5 files) |

### In the browser (headless Chromium through hrun browser; out/wp12/repair/tools/light_probe.mjs)

The probe measures every element's and every ::before/::after box's computed opacity x brightness(), ancestors
included, frame by frame, through the same state changes as the suite's section 12. It runs on a git archive of
`f6c52b2` (before) and on the worktree (after, at `c9bd16f`):

| scenario | before: worst step a frame | after |
|---|---|---|
| Tamper (a lock opens, seizes, shuts; keys enabled/disabled; a pending key; pins pressed) | 0.55 (`.hv-lbody`) | 0.20 (JS easing cap) |
| Machine (latch set; cells, stations, drum pins emptied and back twice a second) | 0.60 (`.hv-station.empty`) | 0.188 |
| Held (a hold pressed and let go, a care key, the arm key disabled/enabled) | 0.20 | 0.297 on the hold ring across a 41 ms frame (a 0.2 s ease fade; peak 0.13 a 60 Hz frame) - made a 0.25 s linear fade in `3439356` |
| Ward (the place filter typed) | 0.55 (`.hv-pdim`) | 0.20 |
| the same four under prefers-reduced-motion | 0.55 / 0.60 / 1.00 (hold ring) / 0.55 | 0.20 / 0.188 / 0.20 / 0.20 |

Re-measured at the repair head (after `3439356`, out/wp12/repair/light_after2.json): normal 0.20 / 0.213 (across a
21 ms frame: 0.169 per 60 Hz frame) / 0.20 / 0.20, reduced motion 0.20 / 0.067 / 0.20 / 0.20 - no element or box over
0.25 in any scenario; under reduced motion nothing drawn moves (trace, sweep, needle, beads, waves still; swells 0).

Reduced motion, JS-drawn motion (before -> after): vitals trace moves yes -> no, sweep yes -> no, gauge needle glides
yes -> no, flow beads move yes -> no (hidden), waves move yes -> no; run swell, order clue and timing ring swing
0.44 -> 0; the order clue reads `3,1,2` in numerals; CSS: keys' transitions `none 0s` -> `opacity, filter,
background-color, border-color, color, fill, stroke`. No page errors in any run (devpanel.js -> sprites.js loads).

### Pictures read (runs/wp12/shots/repair_*.png, from WP-11's real messages; panel_shots_r.mjs)

repair_orrery_held, repair_orrery_hold (the ring held round "Trip the bands", "Hold it..."), repair_orrery_drag,
repair_orrery_failing (the critical tint on Stress, amber trace), repair_orrery_held_calm (reduced motion: the trace
still, no sweep), repair_lab_machine, repair_lab_marks (the header gauge's live marks as hollow knuckles; lit drum pins;
the tray's second row disabled with the hive's why; the magenta lumps are sprites.js's picture for an item the shot
page's empty registry does not know - the game has items.py's), repair_lab_tamper (step nodes: done in bone, under way
in amber, locked dim), repair_lab_tamper_low, repair_lab_tamper_calm (reduced motion: the order clue in numerals with
"Read still: press the glyph marked 1, then 2, then 3.", the timing lock's "NOW - CATCH IT."), repair_ward_held,
repair_ward_tones (WARN / BAD / CRITICAL - first cut to "CRITI" beside the dot, then "CRITIC" beside the numbers; in
`0d48c45` and `6e80c43` the word moved to the numbers row, which wraps; the final picture, re-rendered at `6e80c43`,
reads every word in full), repair_census_find ("SILENCE HER VIAL"). The look is the builder's and meets the bar the verifier read; the
repair changes only how states ease, the reduced-motion forms and the words added.


### WP-11 against controls.md (updated for the coordinator)

* **Tray rows**: the client now takes controls.md's row (`{i, k, label, n, note}`, takeable) and WP-11's (`en: false`
  with the why in `note` disables it).
* **Find row verbs**: the client sends `slot: null`. controls.md 2.1/3.3 (null is mapped to place 0 by `verb_slot`,
  where 2.11 keys the offer `(verb, 0)`) and WP-11 (`(verb, None)`) both accept it; WP-21 should settle which key the
  offer uses, the browser needs no change either way.
* **Gauge live marks** `{v, m}`: drawn; WP-11 sends none yet.
* **Map nodes**: CONTROLS takes them "from the plan"; the client places a node by `y`, or by `z` when it has no `y`.
* Unchanged from the builder's list: the toll `{v, x}` (x feeds the dial preview), `proj` on gauge specs, log `n`.

### Notes for the verifier and the coordinator

* The suite's tiny page now answers acts the way the server does where a scenario presses one control more than once
  (`answerAll`), because a control is inert until its answer; the canvas element answers like one (so sprites.js can
  draw), and a `matchMedia` stub drives reduced motion.
* `data-hz` on the vitals monitor's and a wave's SVG says the rate drawn (capped at 2); it exists for the check.
* The order lock's numerals appear only under reduced motion (the normal clue stays the lit strip), and the timing
  lock's words likewise.
* Not changed (not findings): the verifier's probe1 (d) - a tab switch keeps a hold in the browser (the server cancels
  it by its own check) - left as is.

## What was built

* **`web/js/hollow/widgets.js`** (new, ~2,500 lines): CONTROLS 2.4's 30 widget types (`section slotmap gauge meter bars
  vitals spark wave curve flow map log readout list lamp dial button toggle phrases seq lock tray find face bones pins
  strip series ring note`), each `makeWidget(spec, ctx) -> {el, set(v), busy(), tick(dt, now, visible), dispose()}`,
  built once and updated in place; values unwrapped per CONTROLS 2.4 (`{v, h}`, `{v, t}`, null = a dash); text only by
  `textContent`; the light rule in every animation (brightness eased <= 0.2 a frame through `ctx.ease`; pulses 0.78 +-
  0.22 under 2 Hz; a faltering lamp by `flickerAt`, eased; waves and the vitals trace <= 30 fps, visible tab only); the
  glyph painter (SVG strokes of `anchors.js` `GLYPHS`); the six classes in CLIENT 9.3's colours (integration P-3), any
  other class not drawn; the v2 stylesheet `hdev-panel-style-v2` (CONTROLS 5.1-5.3: chitin, rib columns, vertebral
  knuckles, the spine title band, membrane gauges, tendon meters, bone keys, vertebra tabs, bone-disc schematics with
  vein edges and travelling beads; `prefers-reduced-motion` stops motion).
  - the vitals block is a **monitor of the occupant**: a swept pulse trace from her heart rate (drawn at most 2 beats
    a second) over the readings, band words from `panel_math.band`, the "Failing: <vital>" banner;
  - the **one-way dial** is a vertebral spine: safe sweep lit, the rest hatched, the hive's notch, the floor/cap pin,
    its ends labelled; a drag or key the unsafe way bumps the slider ("It turns only down."); `panel_math.dialTake`
    snaps; previews (`ctx.preview`) before sending once on release/Enter/blur;
  - **locks**: match (three rings of the band glyphs round the composite clue, "your rings make" beside "cut into it"),
    order (toggles marked with glyphs under a strip lighting them in the clue's order, keys 1-n), timing (a ring
    breathing by `panel_math.timingGlow` on the server's time, a Catch key), pins (the drum over the call, per-row
    hints and `pinsOk`), align (two rings, glowing targets, the quality in words); wrong -> shake + a try counted.
* **`web/js/hollow/devpanel.js`** (rewritten): `devicePanel(game, m)` - a v2 spec (`pv: 2`) through `DevicePanel`
  (`refresh`, `onLive`, `onResult`, `onFound`, `onPresets`, `onState`, `tick`, `dispose`, `widgets`), a v1 spec through
  `LegacyPanel` (today's layout and DOM, kept for test_hollow_devices.py; now keeping an armed free and a dragged setting
  through the server's re-sends); either hands the window to the other renderer if the server switches (`superseded`:
  no false hdev_close). v2: header (glyph name + translation, hive, lamps, the kind's gauge(s), who/for/doing/failing,
  describe on one line - <= 150 px but with a failing banner), vertebra tabs, panes, result line (aria-live), foot
  (Compact, Close), left-edge resize 360-720 px (two columns from 600), fold/compact/width kept per kind (localStorage).
  Build once per sig; a new sig keeps every widget whose structure (spec minus kids) is unchanged, the tab, focus,
  scroll, drag, armed keys and a hold; a hold whose control is no longer offered ends with "The panel changed under
  your hand.". Outgoing: `hdev_act {pos, a, slot, arg, ph, rid}` (slot null for device-scoped widgets), holds down/up/
  cancel, `hdev_focus` debounced 100 ms, `hdev_cfg` 160 ms + final, `hdev_preset` (load/save/delete+kind/reset),
  `hdev_find` (<= 4/s, Enter or 300 ms), `map_marker`, `hdev_close`. Keys per CONTROLS 5.5 (also reached with nothing
  focused, through a window capture listener while it is the top window). UI sounds per CONTROLS 5.6 through
  `game.audio` (click, clunk, clack, thrum on step completion, rising tone on find rows, a rising hum held). Looks tab:
  `cos` grouped like the Display Stand's Field section (its own / light / air and membrane / sound), swatches, sliders,
  checks, switches, presets block; device preview at once. `freePanel(game, win, m)` exported for the NPC menu.
* **`web/js/hollow/anchors.js`**: `GLYPHS` (CONTROLS 2.13, import-free), `glyphOf`, `glyphZones`, `GLYPH_NUM0/GAP/
  MINUS` - equal to `panel_math.js`'s table for all 224 tokens (tested).
* **`web/js/game.js`**: `hdev_live`, `hdev_result`, `hdev_found`, `hdev_presets` routed to the open panel
  (`_hdevPanel`); the NPC menu's `free_panel` wired (`freePanel(this, w, m)`); the hdev_close/rejoin lines unchanged.
* **`tests/test_hollow_panel_client.py`** (new): 81 checks, about 1 s (see acceptance).

## Commits (fp/wp12, all signed)

f337711 anchors GLYPHS - d6b61b1 renderer (widgets.js, devpanel v2 + legacy, game.js) - a3b2f28 look refined from
pictures - fb51f6f test_hollow_panel_client + fixes it found - 4a7e7bb bones allow-list / face glass / looks width -
2c06010 debounce check tightened - 98f75e2 header <= 150 px, sounds, no per-frame arrays - f6c52b2 a latch's one
press and lasting state, a held key that keeps filling across a refresh (checks).

## Acceptance (plan WP-12) - commands through hrun, logs in runs/wp12/logs/ (all re-run at HEAD f6c52b2, 03:16)

| command | rc | result |
|---|---|---|
| `hrun wp12 light 120 tests/test_hollow_panel_client.py` | 0 | 81 ok, 0 FAIL, 0.8 s |
| `hrun wp12 light 300 tests/test_hollow_devices.py` | 0 | 57 ok (the v1 legacy path, the hub) |
| `hrun wp12 light 300 tests/test_hollow_words.py` | 0 | 19 ok, 0 failures (scans web/js/hollow string literals: the new modules included) |
| `hrun wp12 light 600 tests/test_hollow_panel_math.py` | 0 | 53 ok (panel_math untouched) |
| `hrun wp12 light 600 tests/test_hollow_people.py --no-browser` | 0 | 101 ok (imports devpanel.mjs without a DOM: still fine) |
| `hrun wp12 light 600 tests/test_hud.py --no-browser` | 0 | 29 ok |
| `hrun wp12 browser 900 tests/test_hud.py` | 1 | 45 ok / 33 FAIL (030914_27060), rerun 43 ok / 35 FAIL (031508_29066): every FAIL after one 30 s wait for the F4 creative toggle's round trip (hud.mjs:127 = test_hud.py:431 creative off; the rerun one wait earlier, :113 = :417 creative on); **factory feec39f fails the same** (git archive in out/wp12/base_feec39f, same lock: the same 33 FAIL lines, 031312_28363); no errors in the page or on the server in any run - see the note below |

Plan acceptance items, each a check in test_hollow_panel_client.py: identity kept over 100 refreshes (647 elements,
0 made by 100 refreshes, 0 by 100 live messages); armed and held controls kept (a hold keeps filling across a
refresh, 0.33 -> 0.50; a latch sends its verb once, then stays down, dim, with the hive's why); one-way dials (pointer drags and keys,
200 random moves never out of the sweep; one message on release); holds on the fake clock (down, ring 0.33 after 1 s of
3, early up -> "You let go too soon.", full -> one up, Escape -> cancel, Space keydown/keyup, withdrawn -> ended and
said so); sequences (only ready steps); locks (all five types' arguments; turns send nothing; wrong -> shake + try);
find (q/by/page/rid, rows, Mark -> map_marker, row verbs with the band, 4 a second, kin); presets (load/save/delete/
reset, a built-in name refused locally, another kind's list ignored); cosmetics (160 ms + final, echo never moves the
control in hand, swatches); keyboard ([ ] with one hdev_focus at 100 ms and none at 60 ms, digits, /, window-level
keys, the reading order); malformed specs never throw (junk specs, junk values x 13 shapes x every widget x every tab of
4 fixtures, junk messages); the light rule over 300 frames: worst 0.200 per frame (<= 0.25; 43 elements eased);
largest spec build: median 3.62 ms (ward, 10 places) / 4.30 ms (lab, 48 values) in Node (<= 60 ms); a live message
(48 values): median 0.057 ms, 90th 0.107 ms (<= 2 ms); a v1 spec renders through the legacy path.

**Mutations** (scratch copies, out/wp12/tools/mutate.py): 13 run, 12 caught (rebuild-every-refresh, dial direction,
lamp jump, early release as cancel, every step responding, unknown class drawn, debounce removed (caught after the
check was tightened), innerHTML label, hand-over sending hdev_close, place acts with slot null, withdrawn hold kept, arm
lost on refresh). 1 survives by design: removing the panel's busy-queue leaves the dragged dial unmoved because the
dial's own `set()` also keeps the dragged value (two guards, same behaviour).

**test_hud.py (browser)**: the coordinator's note says it is timing-flaky here (software GL starves the page), so I
compared it with factory instead of chasing it. My base feec39f, archived to out/wp12/base_feec39f and run under the same
browser lock, fails exactly like the branch's first run: the same 33 FAIL lines, all after `page.waitForFunction` at
hud.mjs:127 (test_hud.py:431, waiting for the server to turn F4 creative mode off). The branch's rerun timed out one
wait earlier, at the creative-on round trip (hud.mjs:113 = test_hud.py:417; 35 FAIL = the same 33 plus the two
creative-on checks). wp07 logged the same 33 on its base 2ace123, and a slow 403 s run of theirs passed. WP-12 touches
neither the HUD, the link nor creative mode: game.js only adds four routes, an import and the NPC menu's free_panel, and
its modules have no import-time side effects. Every check before the wait passes, and the page and the server log no
errors.

## WP-11's messages against controls.md (read from fp/wp11; for the coordinator)

Where WP-11 and controls.md differ, the client accepts the controls.md form and uses WP-11's extras only when they are
present:

1. **The toll's value**: WP-11 sends `{"v", "x"}` (x = the kind's load inputs, panel.py `_v_toll`). CONTROLS 2.4's gauge
   value is "a number, `[n1, n2]`, or `{"v", "m"}`". The client draws `v` from any of these and previews a dragged dial
   with `panel_math.proj(kind, x)` only when `x` comes (CONTROLS 6.2: `load(kind, x)` "on the values x the panel
   holds"; 2.15's Orrery example shows `"toll": 0.6`). If WP-11 moves to the bare number, the gauge still works, but
   the ghost needle and the "Here: ..." note get no inputs.
2. **`proj` on a gauge spec** (WP-11, the kind name for `panel_math.proj`) is not among CONTROLS 2.4's gauge fields. It is
   used when present. Without it the gauge draws, but no ghost needle.
3. **Log entries** carry `n` (a running number) beyond CONTROLS' `{t, g, text, tone}`, and **sparks** carry `{all, n}`.
   The client keys log rows by `n` when present, else by `t` + text, so the controls.md form works too.
4. The duplicated "what she is doing" (`mode` and `h.who.doing`) is deviation 7 below.

They agree on the points I checked before relying on them: device-level acts with `slot: null` (CONTROLS 2.1's table,
"`slot` int or null", and 3.3's `verb_slot`), the lock value `{st, tries, until, clue, t0}`, find `acts` as verb names,
`hdev_presets {kind, list}`, and log/spark `{all}`/`{add}`.

## Pictures read (runs/wp12/shots/, rendered in headless Chromium from WP-11's real messages over a WP-10 hall sheet)

orrery_held, orrery_drag (ghost needles, preview "Here: Draw 35 ml/h, Hb at the end 12.8 g/dL, 3 h left, load heavy"),
orrery_failing (amber trace, failing banners, tone words), orrery_tamper, orrery_hold (ring on the key, "Hold it..."),
orrery_looks, orrery_hive (telemetry glyph lines + translations, tone veins), lab_held, lab_machine (bars, breath wave,
curve, flow with beads, empty map note, list, lamp, drum), lab_tamper (sequence states, match lock rings + clue, order
lock locked out), lab_tamper_low (timing ring, pins with hints, align rings, overload chain), lab_looks (enum, swatch,
check), lab_wide (700 px two columns), lab_compact_wide, bones_full (bone lantern: limbs and skull only), ward_held
(tier of 10 + filter), census_find (rows, Mark, row verbs), frame_legacy2 (a v1 kind through WP-11's legacy adapter),
legacy_v1 (today's v1 look, for comparison). Earlier rounds in out/wp12/shots1..7 drove these fixes: solo gauges with a
side readout, ghost needle values, dial end labels, compact vitals, empty map note, tab-body fade, header <= 150 px,
bones allow-list, face glass, looks groups full width. Content: no body outline, no torso, nothing suggestive; the
words are the server's (word-scanned) and mine pass test_hollow_words.py.

## Deviations and differences for the coordinator

1. **Class colours**: CONTROLS 5.3 says rims care green, release amber, sabotage red-violet, loot bone; integration P-3
   (binding over the designs) keeps CLIENT 9.3's six colours (info #8fd3ff, care #79e07a, sabotage #ffb347, release
   #ff6a5a, loot #e8c060, cosmetic #b69cff). I followed P-3.
2. **find row verbs carry no labels/classes** in CONTROLS 2.4 / WP-11 (`acts` are verb names): the client words them
   from a small table (`dim` "Dim her vial", `silence` "Silence her band", else the verb title-cased) and styles them as
   sabotage. Suggest WP-21 sends `{a, label, cls}` (or a `labels` map) on the find widget.
3. **Lock tries**: the lock widget spec does not carry its tries limit (`Lock.tries`, default 3); the client assumes
   3 ("N tries before it seizes"). Suggest the value carries `left` or the spec `tries`.
4. **Order-lock toggle glyphs**: CONTROLS says toggles are "marked with glyphs" without naming them; the client marks
   toggle i with `glyphWord('order:<lock>:<i>')[0]` (numerals if two collide) - `widgets.orderGlyphs`. WP-18 (the
   device's own clue drawing) should use the same rule; listed in doc_delta.
5. **free_panel** shape is not fixed by WP-11 (WP-21's): the client accepts `m.free_panel` (or `m.labels.free_panel`),
   `true` or `{pos, slot}`, falling back to her snapshot's `hold.at`/`hold.s`.
6. **Header <= 150 px** holds (142 px measured) except with the failing banner (166 px), which I let through on
   purpose (the vital floor's word must show).
7. The mode note (`mode`) and `h.who.doing` repeat "what she is doing" (both in WP-11's spec); drawn as sent.
8. `hdev_live` with another sig: the client asks again (`hdev_open {reopen: true}`, at most every 2 s) rather than
   apply values to a stale structure.

## Notes for the verifier

* Run `tests/test_hollow_panel_client.py` (Node; 81 checks); the fixtures are WP-11's real hdev_open messages (dumped by
  out/wp12/tools/dump_specs.py from fp/wp11; re-dumped at 075853f after its repairs: byte-identical).
* Pictures: `node out/wp12/tools/panel_shots.mjs <worktree> out/wp12/specs <outdir> [scenario,...]` under
  `hrun wp12 browser` (DOM only, no WebGL: ~400 MB, ~20 s for 19 scenarios).
* test_hud.py's browser part: compared with factory (see the note under Acceptance). It fails the same way on feec39f.
* tests/data/words_allow.txt has a [pending] entry, `web/js/hollow/devpanel.js | strips`, that was already stale on factory
  (WP-09 rewrote the Maw's DESC). test_hollow_words reports it as a note, not a failure. Its owner may remove it.
