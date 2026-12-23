# WP-D5.2 consoler: what the first builder (main machine) found out, 09:10-09:55 UTC Dec 23

State: NOTHING committed, nothing built, no suite and no render run. Read-only work on f43b66c plus one measuring script. "MEASURED" = printed by a run; everything else was READ in the code, check what you rely on.
Files beside this one: `needs.md` (shared-code faults), `design.md` (the design), `draft/` (as far as it got; never run), `scratch/alcoves.py` (works, 24 s, light lane).

## 1. The room it really has (MEASURED, seed 1234; small labor, medium harvest, large choir)
Device frame: origin = anchor cell's floor centre, -z the way it faces, +x its right.
* Free cells of every alcove (but one, needs.md 1): x -1..0, z -1..0 (IN FRONT of the anchor), y 0..2. Solid: behind (from z +0.5), right (from x +0.5), above y 3.
  So the envelope is x -1.5..+0.5, z -1.5..+0.5, y 0..3. CLIENT 6.8's "reserved z 0..1" is wrong: there is no room behind the anchor.
* Stand cells (local x, z): hub (-1, -1); landing_d1 (-2, -2); spoke1_w:3, recovery, intake (0, -2).
* landing_d1 and spoke1_w:3 are open on the LEFT: the effigy's far side is seen there. Root it to the back wall and the floor, never to a left wall.
* Consequence for the seat: a long skirt reaches .36 behind her, the wall is .5 behind the anchor's centre; upper arms reach .54 (.62 at 1.92 m) and the right wall is at .5. CLIENT's seat `[0, .46, .2]` puts a tall
  woman's skirt and right arm into the wall. Proposed seat: `[-0.10, .46, .02]` (skirt to +.38, right arm to +.44/.52), the effigy from x -1.5 to about -0.70. NOT checked against a model.
* `body_at` (server), `seats` (client) and the seat height must be one number. The default `body_at` puts her inside the block.

## 2. Conflicts between the design files, and the answer taken
| conflict | answer |
|---|---|
| CONTROLS 4.1.8 has four phrases, the plan's override five | the plan: `help hold name look breathe` (`panel_text.PHRASES`) |
| CONTROLS marks `speak` as on the device | the engine demands `on="slot"`, cls care, `arg=ArgSpec.keys(...)` for `fx="phrase"` (panel.py) |
| "its hand rests on hers" against the coordinator's "Never touching her" | an open paw OVER her hand: fingertips on the arm rest round it, the palm 3-4 cm above, never closing. `lift` is labelled "Lift its hand away". No test compares labels with controls.json |
| the browser service `seat`/`put` aims at her shoulder ([0.4, 1.0, -0.7]) | decisions (Dec 19) and the handbook: a point ON THE MACHINE, .5 m or more from her face: the bench's right post |
| consoler hush in the load formula: x0.5 when plain | the procedure must do the same (plain hum: hush x0.5), or the toll lies |
| which `med.calls` rises here | `calls` is `{pattern: 0..1}`; an order's `call` = the device's hall name when `via == "calls"` (cantor.py ~1786), so the pattern is a HALL name. Nothing in f43b66c writes `med.calls`. Look at d3-carillon's draft before you choose; WP-28 caps it (.45) |
| `med_drift` | the beat's `drift_and_escapes` (beat2.py) fades hush .15 a day on every captive whose kind has `med_drift` False. With False she gains .02 a gh in the tick and loses .15 a day in the beat: say so or set True and fade it yourself |

## 3. Server facts this kind depends on
* `ah["phrase_ev"]` is set by the panel and still there when `k.tick` / `ease` run (the order in `_update_held`: k.tick or ease, floor, `sm["med"]` copy, `captive_mind.tick`). Read it there: bump `st.ph`, log `spoke`. Do not pop it. No verb
  may bump `ph` (a care verb that RAISES an st value is put back and counted in `devices.GUARDED`; tests fail on it).
* `plain`, `silence`, `lift` are care verbs: they may only LOWER `vc`, `hum`, `hand`. All three lower naturally (1 -> 0). "Hand returns after 10 s" must therefore be the procedure's work (tick), never a verb's.
* F4: those verbs also call `devices.lower_end(H, nid, t, now)`; it only ever lowers. `exit_t` must give the same projection: now + (fear - .25)/.15 gh.
* Kept voices live in `hive["lures"]`, keyed by the woman a lure is FOR: `{"kin_of", "name", "rel", "voice", "t", "town"}` (dev_echo.py, dev_memory.py:180-215, alien_actions.py:3017-3055). `voices` in the row's `eats` is ignored by the
  ledger: the kind handles it itself. `take_loot` takes `int(dev["tray"]["voices"])`.
* `mind.scores` names a Kind METHOD `fn(c, d, cm, now) -> {mode: score}`; `mind.body_text` a method `fn(n, now) -> str`.
* `_on_enter` of ANY device adds fear .45 + .35 (1 - courage): she arrives more frightened than she was; -0.15 a gh works against that. cap_h 2.0 therefore ends most sessions by time, not by fear < .25. Check with the runner before tuning.
* `panel_math.proj_consoler` gives only `{"toll"}`; `IN["consoler"] = {hush_rate, plain, silent}`; an eased device reports the flags its formula names.
* The mind's stress is `n.mind.stress` (life/mind.py:71), it decays by itself .0015 a real second (line 208).
* tests/test_hollow_economy.py:964 expects `"consoler": ("C", "calm", "voices power heat")`; tests/test_hollow_factory_client.py:133 `("consoler", "stool", "fold", "standard", 1)`.

## 4. Client facts
* `STUB_H.stool = 0.6` (kinds_common.js): the anchor's `stool` block may be drawn .6 m high while the seat is at .46: it would stick through the cushion. NOT resolved: check the chunk mesher; swallow the block or sit on it.
* `_kg` parts are merged with position/normal/uv only. A skinned arm, a breathing torso or a flowing glow need `mergeX` geometry made once in `build()`.
* `frame()` runs every frame near, every third far; not at all when broken. `dev.pwK` (power, faltering under .3), `dev.glowK`, `dev.look` (lightK, humK ...) are ready for use; own glow only through `glowStep` (at most .2 a step).
* `D._ik(base, tip, l1, l2, pole, out)`, `D._span(mesh, a, b, r)`, `D._model(e)`, `D._cuffPoints(m, v)`, `D._toLocal(dev, w, out)` allocate nothing. `D._flex(n, seg, radial, mat, dv, parent)` gives tubes rewritten in place (fingers, tendons).
* Generators worth using here: `spineColumn`, `ribBand`, `carapace`, `plates`, `rootFlare`, `tendonWrap`, `webbing`, `conduit`, `knuckles`, `horn` (biomech.js 1312-1892). Hero detail only at q >= .7.
* bmat.js was NOT read: whether it has `resinB/F` and a skinning form as CLIENT 6.8 names them is open. Only forms in `bmat.PROGRAM_FORMS` compile.

## 5. Not read yet
bmat.js, standins.js, chores.js, person.js, the gallery tools' code, devices.js 1060-1205 and 1870-1960 (the loom and the echo as worked examples), devkit demos, wp28/wp23 results.
