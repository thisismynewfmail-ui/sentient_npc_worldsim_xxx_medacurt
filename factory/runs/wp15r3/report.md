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
| 8087cd1, 1ae1e25 | **Finding 3.** The docstrings of the module and of `after_beat`, the suite's header, and `sec_identity`, which holds the hand-offs to what the text promises. WP-15's own report is corrected in place (section 3); `doc_delta.md` corrects the sentence WP-15's delta would put into `docs/hollow.md`. |

## 3. Finding 3: the hoard-identity residual as it really is

A hoard thing cannot be owed. One that another hand takes (`take(hive, "bait")`) while a chest still offers it, or before
the player's own take of it is booked, is handed out twice. The window lasts until the chest is written over or the take
is booked. Three ways in, measured on the game's own code (`Interact.inv_op`, `Session.break_block`, the Cantor's
`_lure_bait`; r3_real_path 093555_20677, r3_real_break 094750_19457; the hive has ONE ring):

| | the chest held open, a lure in the beat, then the click | opened, emptied, shut in one batch, a lure 1 or 60 ticks later | the vault broken, a lure 1 or 60 ticks later |
|---|---|---|---|
| neither call (as the trunk and fp/integ are) | TWICE | TWICE | TWICE |
| `after_beat` alone | once | TWICE | TWICE |
| the interact hook, only after the move | TWICE | once | - |
| the interact hook, before and after the move | once | once | TWICE (a dig does not pass through interact) |
| `mirror(hive)` from the manager's `on_block_broken` | - | - | once |

Two things the brief's wording does not say, both needed for the hand-off to work:
* **The hook must run on both sides of the move.** Booking the take as it is made closes the batch case only. In the
  held chest the lure has already taken the ring when the click arrives; the mirror must run before the move, so the
  chest no longer offers it. (`after_beat` plus the half after the move also closes both.)
* **A vault broken open is a third way in**, and the one an ordinary player reaches: one dig, the ring lies on the floor,
  the loss is booked up to 5 s later. (A lure first, then the break: `after_beat` closes it.) It needs its own line.

No stock is ever made from nothing in any of these (r3_hook_stocks 091355_20784: what outruns is owed and paid).

**When it matters:** nothing on `factory` takes a hoard thing. On `fp/integ` the Cantor's `_lure_bait` does, in the
hive's beat: the double goes live when that merges, unless the hand-offs in section 6 land with it.

Corrected where it was wrong: the module docstring, `after_beat`'s docstring, and - as dated notes beside the original
text, nothing removed - `runs/wp15/report.md` at fix B, at "The coordinator's focus" item 2, and at the WP-30 and
D-wave hand-offs. `runs/wp15/doc_delta.md` is untouched; mine is applied after it.
