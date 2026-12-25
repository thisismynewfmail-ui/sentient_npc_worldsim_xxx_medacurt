# d4-bloom: found outside the seven files

1. (closed: `chips` is in the panel; `wither` takes the flask that is chosen.)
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

## From the repair (Dec 23, after the first verdict)

4 and 5 above are half solved by wp31r: `REACH["woman"]` names the woman and the runner tends chores. What is left, with a patch to apply: `runner_making.patch` (two lines).
14. **`tests/kinds/__init__.py` `Bed.woman`**: with a kind that has `REACH["woman"]`, `her.set(**over)` gets `sex` (already popped from `prof`, still in `over`) and raises KeyError: G4 breaks. Fix: leave `sex` out.
15. **`tests/test_hollow_kind.py` `amount`**: goods that grow inside a machine for a whole session are not counted (a flask is ripe after 4 game hours; one woman makes one), so U-E reads 0 bloom an hour. Fix: add `REACH["making"](bed)[res]`; the Bloom's file has that hook already.
16. **`kindspec._event`** imports `sentient.life.mind` for the EMOTIONS when a live row has mind events, so "kindspec in a clean interpreter loads nothing" (registry) and "purity: alloc" (cantor2) turn red with this row live. Fix: copy the emotion names into kindspec, or import on first use.
17. **Economy `sabotage()` `stock_spoil:<res>:flask`** takes `tray` units from the bank. For a machine whose flask hangs in it, nothing there is the flask. The row uses `stock_spoil:bloom:session`, which signs the deed and takes nothing.
18. `tests/test_hollow_creative.py`: its creative pass needs a held woman whose panel offers a sabotage; with the Bloom live the seeded hive has nobody in a frame then. Fix: put one in itself.
19. `tests/test_hollow_growth.py` U6 "a non-live kind is never grown" counts the Bloom among the non-live kinds.
20. `check_fit.py` measures soles as if she stood: on a vertical bar it always reads -0.05 m. For a lying kind it should measure along her legs.

## From repair 2 (Dec 23)

14 is still open and is the runner's only red line for this kind: `runner_sex.patch` (one line). With it G4 is 8 of 8 green, a pregnant woman refused by both doors. 15 is closed without a patch (`REACH["U-E"]`).
8, 18: still red. 9, 10, 12, 13, 16, 19: check the table in report.md; most are repaired in factory-next.
21. **`devkit/demo/look/check_fit.py` puts a woman of every height at the client's one seat**, not where the server's `body_at` puts her. For a kind that shifts her by height (the Bloom) it reports a shin 6.4 cm in the foot
    bar at 1.92 m that no game shows. `proof/fit/` is the tool with the shift (and, since main was merged, with the folders weapons and android copied: the devkit copy stops with ERR_MODULE_NOT_FOUND), and with the head's and the soles' support measured along a lying body. Fix: let a kind file or a flag give the shift.
22. **Economy, for the owner of the hive's rules**: glass the player empties is filled from the next woman, as glass a Wright cuts is. The Bloom bounds what any act costs the woman in it; it does not bound what the hive asks of
    others to make up for a theft (true of every stock that can be looted).
23. **`devkit/demo/look/_mods.py`** copies web/js and hollow only: with the owner's main merged, person.js needs `weapons/` and `android/` too. Fixed copy: `proof/fit/_mods.py` (three lines).

## Repair 2, on the merged tree (Dec 24, factory-next 3076f61c)

24. **`tools/hollow_devices_gallery.mjs` line 248 still builds its world 128 high; the client reads 192 (`WORLD_H`).** Every kind's sheet comes out without the machine (murmur and yoke too: "drawn: 0.00 %"), and the tool still exits 0.
    Fix: `gallery_height.patch` (one number). A failed "drawn" gate should also give exit 2.
25. **`runs/devkit/demo/look/_device.mjs` line 23**: the same 128 (check_fit, sketch stop with "reading 'mid' of null"); its `_mods.py` must copy every folder under web/js (`kit` came with main). Fixed copies: `proof/fit/`.
14 is still open on 3076f61c (`runner_sex.patch`): the runner's only red line for this kind.
18 (creative), 8 (HOLD_KINDS), 10 (safety), 12 (fuzz), 13, 16, 19: all green on the merged tree, closed.
