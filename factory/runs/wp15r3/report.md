# WP15R3 - Logistics v2, the third post-merge fix (builder)

Branch `fp/wp15r3` in `.claude/worktrees/fp-wp15r3`; base = `factory` 3756b6c, the merge of fp/wp15-r2. Files:
`sentient/hollow/logistics.py`, `tests/test_hollow_logistics.py`, nothing else. The brief is
`coordinator_notes.md` (four minors of `runs/wp15/postcheck.md`). Probes, the fuzz, the mutation harness and scratch
trees: `out/wp15r3/`; logs: `runs/wp15r3/logs/`. A server package: no pictures.

STATUS: WORKING VERSION - rows marked (open) are still running.

## 1. The four findings, confirmed on 3756b6c before anything was changed

| finding | the checker's probe on the untouched base | result |
|---|---|---|
| 1 guards of what is owed untested | cf7 (085603_17528) | the code is right (nothing from nothing); a gap in the checks only |
| 2 the at-once mirror runs every tick for a chest it cannot write | cf4 (085600_17282) | confirmed: 2 runs in 100 ticks loaded, 101 unloaded, 101 with no cell |
| 3 the hoard-identity window | cf5 (085601_17365) | confirmed: a duplicate 0, 1, 20, 60, 98 ticks after a scripted batch, after_beat or not |
| 4 a junk save's owed reach, faces, crowns | cf8 (085605_17677) | confirmed: one beat took reach 0.8 -> 0.3, faces 5 -> 2, the purse 50 -> 30 |

## 2. What was done

| commit | |
|---|---|
| 3df66fb | **Finding 2.** `_mark` counts what the pass read (`_mark(hive, read)`), so an old offer in a vault that cannot be written no longer keeps `_dropped` true. That alone would have cost something the old loop gave for free: a chest whose chunk loads again was rewritten at the next tick, and would now have waited up to 5 s offering what is gone. So the pass remembers the vaults it could not read (`_away`), and `_dropped` says yes once when one can be read. `sec_unread`: 1 run in 60 ticks loaded, unloaded and with no cell (was 1, 60, 60); the chunk back, 1 run at the next tick (10 plates -> the 1 left), then 0 in 30 ticks. |
| 8a4b2f7 | **Finding 4.** `_clean` keeps `owed` only for `OWABLE`: the products' stocks, gems, geodes, money, food, tools, medicine. Checks: a junk save owing every stock there is keeps exactly those, and a beat later reach, faces and crowns stand; ten kinds of thing the router banked and the hive used up, taken from the chest that still showed them, are each owed under their own stock and survive a save and a load (the narrower filter drops no real debt). |
| 4b06cb4 | **Finding 1.** Checks only: two kinds of stone in one race owe the sum (MC10); stones, cells and plates owed at once with the battery under its reserve - the others are paid (MC14); the reserve rises in the beat with every chest shut, after_beat writes chest 1 over (MC4); every stock the chests show, one at a time, is one fewer at the next tick, chest 3's salt among them (MC11, "the at-once check"). |
| c15f9ec | **Found on the way, not in the brief** (section 4). |
| 8087cd1 | **Finding 3.** The docstrings of the module and of `after_beat`, the suite's header, and `sec_identity`, which holds the two hand-offs to what the text promises. The corrected report text and hand-offs are sections 3 and 6 here; `doc_delta.md` corrects the sentence WP-15's delta would put into `docs/hollow.md`. |
