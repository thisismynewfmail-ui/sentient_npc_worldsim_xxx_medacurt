# WP-D4.4 `bellows` - repair report (after the first verdict: FAIL, 21 findings)

Branch fp/d4-bellows at 1c5349d9, on factory-next edca05be (merged, signed), seven files, owncheck CLEAN. All 21 findings were
confirmed as real; none was refuted. This part replaces the builder's report below wherever the two differ.

## Gates at 1c5349d9 (all through hrun)
| gate | result |
|---|---|
| test_hollow_kind.py --kind bellows (factory-next's own runner) | 0 failed, seeds 1892529912, 7, 99; five skips the runner explains (four U-E stops, and U-C because chores.py is not in the trunk). --world: no such option yet, NOT RUN |
| tests/kinds/bellows.py model check (Node: 1.50/1.67/1.92 m, slim/broad, three modes) | green; ten mutations of the model each turn it red |
| devkit client run.py | ALL OK: 5 draws in its scene (6 in the gallery), 7,892 triangles, no garbage in its busiest state |
| gallery g10: dev, side, top, tall, short | every automatic gate PASS; pictures read, review.md filled in there |
| test_hollow_floor2.py (scratch merge with fp/wp28) | green, 7 of 26 draws are the Bellows' |
| fuzz_shim (controls_fuzz with a stand-in for economy._fail) | green; the plain suite: 1 red, `economy._fail` does not exist (factory-next's fault) |
| minds2, check_mind, lines, words, captive_mind --no-world, framework2, devices, shaders, standins, panel_client, panel_math, people --no-browser, check_pose | green |
| test_hollow_panel_kind.py | RED: `vials` never offered (the gate cannot fill a crown); `withdraw` and `free` never offered in about half of the runs (needs 12); a values pass 0.25 ms in one run and 0.35 in another (bound 0.3), the machine loaded |
| test_hollow_panel.py --kind bellows | RED for the same lines |
| test_hollow_registry.py | 1 red: kindspec itself imports life.mind for a live row (needs 13) |
| test_hollow_factory_client.py | 1 red: HOLD_KINDS (the suite never imports the pose modules) |
| test_hollow_chores.py | 2 red: the suite expects no kind to have service rows (needs 9) |
| test_hollow_castes2.py (scratch merge with fp/wp23) | 2 red, "a small factory hive founded (None)", the same without the Bellows |
| test_hollow_economy.py, test_hollow_cantor2.py | timing reds, rerun once in the timed lane and still red (3.5 s of 3 s; 3.2-3.4 ms of 3.0 ms; 3.6 s of 3 s); the first report found such reds on factory-next too, not compared again here. cantor2 also has a purity red with the cause of needs 13 |
| devkit check_fit.py | NO RESULT: it did not finish in 100 s nor in 580 s (light lane); the fit is judged by the kind's own model check instead |

## Still weak
* At 30 m by night the bed is about 40 pixels wide on the sheet: crest, rails and the green flasks can be made out, not more.
* The rim light follows the framework's own step, so it could not be raised with distance.
* From some sides the hoses' and bladder's dark rings shine a little by day.

---

# WP-D4.4 `bellows` - builder's report

Branch fp/d4-bellows, 8 signed commits on factory-next 4bf2378, exactly the seven files (owncheck CLEAN), worktree clean, row `live=True`.

## Gates, and how each ran
| gate | result |
|---|---|
| test_hollow_kind.py --kind bellows (scratch worktree: factory-next + fp/wp31r + fp/wp23 + fp/nopreg) | 97 ok, 0 failed (5 seeds without a red of its own; a woman with child is refused only with fp/nopreg) |
| test_hollow_kind.py --world | NOT RUN: the runner has no world half yet |
| test_hollow_panel.py --kind bellows | green; 14.4 KB held tab |
| test_hollow_controls_fuzz.py --kinds bellows | walks, I-PREFIX, I-CARE, U-EXP green; F-8 red for any one-kind run (also `frame` on the base); S4's dark-deck half crashes on `economy._fail` in every tree: green with a stand-in for it (d4-bellows/fuzz_shim.py) |
| test_hollow_lines, words, captive_mind --no-world, devices, shaders, standins, panel_client, panel_math | green |
| test_hollow_castes2.py (scratch) | green |
| test_hollow_chores.py (scratch) | 2 red: the suite expects no kind to have service rows (needs 9) |
| test_hollow_registry.py | 16 red. 12 are red on factory-next itself; `live_kinds`, `draw_kinds`, `doctrine_wants`, `prefill_fav` hold the tables to the 14 v1 kinds and turn red when a kind goes live |
| test_hollow_minds2.py | 1 red: "no factory kind is live yet" |
| test_hollow_cantor2.py | 3 red, all timing, the same on factory-next run in turns |
| test_hollow_economy.py | 1 red, its own running time (3.6 s of 3), also on factory-next |
| test_hollow_framework2.py | 1 red, also on factory-next |
| test_hollow_people.py --no-browser | red on factory-next too (poses_all's import form); green in the scratch tree with `export {} from` |
| test_hollow_factory_client.py | 2 red: HOLD_KINDS (the suite never imports the pose modules; arbour's half is red on the base) and N-5b's fixed count of 40. Heap 224 B a frame of 256 |
| test_hollow_floor2.py, test_hollow_balance.py | NOT RUN: in no branch yet. The caps, the draw budget and the numbers are proven in tests/kinds/bellows.py and the runner's U2, U3, U8 |
| devkit panel gate | `vials` never offered (needs 7); on a busy machine the values pass reads 0.31-0.33 ms, 0.23 when quiet (bound 0.3); two of four runs did not reach `withdraw` (one of them nor `free`); the release sequence itself is green in I-PREFIX and in the kind's own checks |
| devkit client run | all ok: near 4 draws of its own plus 2 batched, 7,948 triangles; far 1,132; 0 bytes a frame; light step 0.2 |
| check_pose.py | 0 failures |

## Faults found and mended on the way
* The panel showed a draw of 35 ml an hour and full load on a woman whose bed had been eased. Now 0 and "idle", with a check.
* frame() made 108 bytes a frame in the full scene. Now 0.
* The seat stood 2.2 cm from the server's. Now equal.
* The crown stayed full when the bank was drained. Now it sinks with it.

## Pictures read
out/d4-bellows/v9: bellows (12 cells), rows, panel, failing, lock; review.md ticked there. v8: empty, fx, together. v6: seq. v10: bellows (12 cells) after the last seat change. p1 (an earlier draft of the same pose): holds, standins.
fx.png draws no Bellows cell; together.png's camera shows only the floor. At 30 m by night on the sheet the bed is a dim silhouette; by day from 40 m it reads plainly.
A hair lock can touch the top pleat of the left sleeve, and a finger of forearm shows at the bend of the elbow between two pleats.

## Deviations
* far draws 3 (CLIENT 2): the crown stays lit. Triangles 8,000, the class's bound (CLIENT 7,000).
* Hips 0.7425 x height - 0.45 m toward the foot, so that head and feet stay inside the bed at every height.
* Sleeves, hoops and bladder are one instanced ring shape in matte bone material tinted dark, not breathing membrane; no glow seams, no drop at the drip.
* Ichor is banked as it is drawn; the crown is a view; `tray` is empty where the stub had 6.
* The row's `verbs` and `effects` repeat the panel table, so that tools reading the rows alone see them.
