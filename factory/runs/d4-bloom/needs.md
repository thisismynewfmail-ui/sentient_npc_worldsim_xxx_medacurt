# d4-bloom: found outside the seven files

1. **A button cannot carry an argument chosen live.** `sentient/hollow/panel.py` `verbw` + `web/js/hollow/widgets.js` `mkButton`: a verb with `ArgSpec.pick(...)` on a plain button
   sends no argument, so the server answers "not an argument". `phrases` takes only panel_text keys, `tray` only loot. The plan's `wither` (a flask index) is therefore an argless
   "Wither the fullest flask"; `flask` is a tray and carries its index. Proposed fix: a `chips` widget type (or `tray` for any class).
2. **CLIENT 6.17's body yaw (PI, feet at -z) disagrees with layout's blocks** (foot bar at -f of the anchor, stand at +f). Built by the blocks: head over the anchor, feet to model +z, the separator past her feet.
3. The branch once called `fp/wp28` held unrelated work (LESSONS 09:50); nothing of it was used here.
4. **`tests/test_hollow_kind.py` cannot say which woman a kind's first hour is about** (your list, item 2). A rested woman's visit to the Bloom is a 0.2 h tonic, so U2 (plasma), U-E (ichor) and U-W (tense)
   find nothing. `proof/runner_donors.py` runs the same runner with women 48 h after a tonic: those three are green. Fix: a `PROFILE` (or `REACH["woman"]`) in the kind's tests file. The row's `med.plasma.in` must stay
   0.025, not 0.0: `alloc` builds her exposure profile from it.
5. **U5 / U-E count goods without doing the chore that yields them.** The Bloom's flasks reach the tray by the Wright's `cut`; the runner does no chores in those scenes, so "it makes bloom 0". Fix: let the hive's hand do open chores in `works()` and `u5`.
   Own check: three ripe flasks, three `cut` chores through the chore engine, three in the tray.
6. **U-E cannot bring about `body.blood_loss >= 0.2`**: likely float, 1 - 0.8 = 0.19999999999999996 (not traced). Fix: `_just` a little past the mark for body fields.
7. **G4: `Devices.put` takes a pregnant woman** (red for `berth` and `frame` too). `hollow.takeable` (fp/wp23) guards the raid, not the door of a device. Boundary: `put` and `put_record` should ask `takeable` for a woman not yet held.
8. `tests/test_hollow_factory_client.py`: "every holding kind's pose is in HOLD_KINDS" imports `poses.js` alone, so a registered pose is never seen (red for every kind that is no longer a stub). Import `poses_all.js`.
9. `tests/test_hollow_chores.py` section K assumes no kind has a `service` table ("no row ... watched"): red as soon as a kind names its points. Leave the named jobs out of the "no row" cases.
10. `tests/test_hollow_safety.py`: "each refusal is counted" reads 0 with the Bloom's 12 verbs and is green without them; `devices.REFUSED` keeps only 500 distinct words, which is probably why. "offers only wave 0's verbs" also names every kind with a real panel.
11. `tests/test_hollow_castes2.py` (fp/wp23) opens `cut` and `grow` by writing `proc.ripe` / `proc.grow` alone, with no ripe flask and no paid growth behind them: 4 lines red. Use the kind's `REACH["chore:<job>"]` as the runner does.
12. `test_hollow_controls_fuzz.py` I-PREFIX wants every release step clicked; with an empty circuit `ret` is already done and never offered. No harm is found ([]), only "done == n" fails. Count steps already done.
13. `test_hollow_registry.py` has no state "built, not live": red for this branch until the row goes live (green with live=True, run in a scratch tree).
