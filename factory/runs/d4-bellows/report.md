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
