# WP-30 part one: the wiring (builder's report)

STATUS: IN WORK - rows marked (open) are still running. Branch `fp/wp30`, worktree `.claude/worktrees/fp-wp30`.

The factory is live: every hive of generator 2 founded in the real game, or loaded from an old save, runs on its ledger, its Cantor v2, its background, its growth and its vaults. A v1 hive keeps v1's beat, frozen.

## 1. Commits
(filled in at the end)

## 2. The routed items
| # | item | where | proof |
|---|---|---|---|
| 1 | `_hive_beat` dispatches on `gen`; due(), staggered | manager `_beats2`, `_hive_beat`, `_hive_beat_v1` | U1, U2; test_hive_v1_pin, R-11 (registry), E11 (economy); the world test's W2-W4 |
| 2 | a founding opens a ledger; old v2 saves get one; device records topped up | manager `_found`, restore | U3; W1 (founded), W2 (loaded), test_hollow_saves |
| 3 | `logi.after_beat` after each v2 beat | manager `_hive_beat` | U1, U13; W2 `looted_short` |
| 4 | prefill and first station: v1's own, v2 the allocator's | manager `_prefill`, `first_station` | U4; W1 |
| 5 | the messages, one empty moves list at the end | manager `_browser_step`, `moves_out`, `_send_plan` | U7; W2 (told counts) |
| 6 | a wall broken goes to growth | manager `on_block_broken` | U8; the play |
| 7 | unload lets the tables go; a long gap in the background's own steps | manager `shutdown`, `_beats2` | U2, U11 |
| 8 | `sm["hl"]` for everybody held | manager `_record2`'s callers, `_look_later` | U5; W2, W4 |
| 9 | what is stripped is stored with whose it was; the container's own browser; vault takes booked at once; the refresh flag | manager `strip`/`_stow`, interact `_vault`, `_send_container` | U4, U13; test_hollow_logistics |
| 10 | `background.move` chained swap | background `move`, `land` | U6 |
| 11 | the admin's `power` op | manager `admin` | U8 |
| 12 | the snapshot: `band`, `tend`, `called` | hooks `snapshot` | U10 |
| 13 | an escape takes the band, the scar line is gone | manager `escaped` | U5 |
| 14 | a pursuer under eighteen lets go at a hive's pad | ai/actions.py `Attack`/`Chase` | U9 |
| 15 | route.py passes a silent hive by | route `hives_near`, `minor_*` | U9, test_hollow_route |
| 16 | the use key on a machine's body | web/js/player.js | U12 (Node); one browser check |
| 17 | the belts' speed in the levels message | `economy.levels_msg` reads `logistics.belt_speed`; manager sends it | U7 |
| 18 | a generation counter for `economy.scope` | not done: measured first (`logs/114803_13482_scope_probe.log`). In a large hive the player walks through (133 machines, 41 women) the kept device table is read outside a scope 0.28 times a tick, 0.015 ms of a tick of 22.9 ms, never in the device round: a counter would save nothing | the measurement |

From `more_from_coordinator.md`: the vault hook on both sides of the move and the mirror when a vault is dug out (U13), a Mask's tells by what its hive has learned of faces (U16).

## 3. What the living economy needed besides the calls
(filled in at the end)
