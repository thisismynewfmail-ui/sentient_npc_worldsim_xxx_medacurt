# WP-12 Panel v2 renderer, client (CLIENT, I-B) - builder report

Worktree `/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp12`, branch `fp/wp12`, base `factory`
at `feec39f`. Every commit signed (gpgsig checked after each). Worktree clean; owncheck CLEAN.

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
