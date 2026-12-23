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
`_lure_bait`; r3_real_path 093555_20677, r3_real_break 094750_19457; the hive has ONE ring, TWICE = the lure and the
player both got it):

| | the chest held open, a lure in the beat, then the click | opened, emptied, shut in one batch, a lure 1 or 60 ticks later | the vault broken, a lure 1 or 60 ticks later |
|---|---|---|---|
| neither call (as fp/integ is wired) | TWICE | TWICE | TWICE |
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

## 4. Found on the way, and every deviation from the brief

1. **c15f9ec, a real bug outside the four points.** A stone the router banks stays shown in its hoard chest until the
   next write. Taken in that moment, its stock was debited but the stone stayed in the gems' mix, so chest 0 offered
   the same stones again in place of the founding quartz: of the hive's 2 rubies 4 were handed out, two quartz gone
   (r3_unroute_mix 091557_32132). The count was right, the kind was not. One statement in `_unroute`, one check, one
   mutation. It is its own commit: drop it if you want the four points alone.
2. **`_away`** (finding 2) goes past the brief's letter ("counts only chests read in this pass"): the reason is in
   section 2. Without it a chest whose chunk loads offers for up to 5 s what the hive has used.
3. **The hand-off differs from the brief's wording** ("the interact hook ... closes both cases"): it must run on both
   sides of the move, and a broken vault needs a line in the manager (section 3).
4. **More checks than named:** `sec_identity` (3), the ten kinds of thing the router banks, the routed stones.
5. **`runs/wp15/report.md` annotated** (dated notes, the original text left standing) because point 3 asks for the
   report and hand-off to be corrected. The file as it was: `out/wp15r3/wp15_report_before.md`.
6. **Process:** one run of the logistics suite (about 4 s) was started directly, not through hrun, while I split the
   first two commits; and one 59 s probe (r3_cpu_ab) went through the light lane, which is meant for runs under 30 s.

## 5. Acceptance

Load average 30-54 on 4 cores the whole time (some 30 agents); every process got about a fifth of a core.

| suite | on | result |
|---|---|---|
| tests/test_hollow.py (heavy) | 1ae1e25 | rc 0, ALL OK, 105 checks, 1480 s (102235_20013) |
| tests/test_hollow_creative.py (heavy) | 1ae1e25 | rc 0, all checks passed, 85 checks, 522 s (102235_20013) |
| tests/test_hollow_econz.py (light) | 8087cd1 | rc 0, ALL OK, 41 checks (093226_32429) |
| tests/test_hollow_logistics.py (light) | 1ae1e25's files | 137 ok; its wall-clock line red, 6.27 s (095514_24381) |
| the same, PYTHONHASHSEED 1, 77, 4242 (light) | 8087cd1 | 136 ok each; only the wall-clock line red (093938_11266, 094136_31249, 094246_7294) |
| the same (timed) | 1ae1e25 | 137 ok; only the wall-clock line red, 8.02 s (105633_11879) |
| tests/test_hollow_economy.py (light, then timed) | 8087cd1, 1ae1e25 | 111 ok; only its wall-clock line red, 8.99 s and 14.73 s against 3 s (093210_30450, 105633_11879) |
| tests/test_hollow_background.py (light, then timed) | 8087cd1, 1ae1e25 | **not green here**: every check that is not a timing passes; B6's CPU guards red (2, then 4 of them, 0.5-32 % over) and the suite's wall clock (093649_26602, 105633_11879) |

**The reds are timings, and none comes from this package:**
* Logistics' own line: the base tree, run in turn with this one, fails it too, 4 of 4 rounds (3.49-6.65 s; this one
  4.92-8.18 s). The CPU of the whole run is 1.37 s there and 1.43 s here (r3_cpu_ab 094521_32435).
* Background's B6: right after, in the same lane, the base tree failed one of the same guards and passed the others; its
  beats had taken 14-38 % longer here than there. That could have been this package, so it was counted instead of
  timed. B6 makes the same calls on both trees:
  per near beat 23.09 thousand and 23.09, far 51.97 and 51.97, remote 108.67 and 108.65; 20,349,826 in all on the base,
  20,349,791 here. Of the functions this package changed it enters only `_clean`, once, on both (r3_b6_count
  110500_10707).
* They still have to be seen green on a quiet machine: I could not show that here.

**The mutations** (r3_mutate `all`, 111337_1250; the wall-clock line is ignored, or load would make every one look
caught; the clean copy was run first and is green): 111 run, 106 red.
* This package's own 17: 17 red. The brief's four are among them - MC10, MC14, MC4 and MC11 (chest 3's salt) -, each by
  the check written for it; the others bend the unread vaults (4), `OWABLE` (4), the routed stone, a broken vault's
  booking, `_settle`'s order, chest 0's marks and after_beat's eye for the hoard.
* The checker's 14: 9 red (5 in its own run). The 5 not caught are the 5 it judged itself: MC2, MC3, MC5, MC9
  equivalent or benign, MC6 a guard with no caller.
* The earlier rounds: 80 of 80 applicable red. Eight old patterns no longer exist; their ports from WP-15's post-merge
  fix (PX-M3, M4, R1, R3, RM3, RM4, RM9; RM2 is PX-M4) are red. PB7 and MC11 moved with this fix and were ported.

**The fuzzes and the checker's probes on the final code:**

| | result |
|---|---|
| r3_fuzz, new: vaults whose chunks go and come, a missing vault cell, stones counted by kind, the router, on top of the checker's operations; 150 seeds x 300 operations, each vault's chunk by itself (111337_1250) | under a reserve 0, goods from nothing 0, stale offers 0, the mirror run for nothing 0, errors 0; one stone kind handed out once too often: (open) |
| the same on bent copies, 12 seeds: the marks as before / the 5-second wait / away for good | caught: 398, 61, 1510 violations. MC10 and the routed stone are not seen at 12 seeds: (open) at size; the suite's own checks catch both |
| the checker's cf2_fuzz, lure off, 100 x 400 | D3 0, conservation 0, stale offers 0, identity 0 |
| pf_d3_fuzz, 60 x 400 | D3 0, goods from nothing 0 |
| cf4 | 2 mirror runs in 100 ticks loaded, unloaded, no cell (was 2, 101, 101) |
| cf7 | made from nothing 0.0 in both cases |
| cf8 | reach 0.8, faces 5 stand; the purse pays the 20 it "owes" (money can be owed: the brief's list) |
| cf5 | unchanged, as documented: the residual needs the hand-offs |

## 6. Hand-offs

**`handoff_hoard_identity.patch`** (beside this file) holds all three calls. It applies cleanly to `factory` 3756b6c and to
`fp/integ` 5ef89da. Tried on a scratch copy of fp/integ 5ef89da with this package's two files, through the game's own
`inv_op`, `break_block`, `on_block_broken` and `_lure_bait` (r3_wired): unpatched 100054_6852 the ring is handed out
TWICE in all six cases; patched 101952_22449 once in all six, no error reported, the other thing in the chest neither
lost nor doubled; the logistics suite there 137 ok. NOT tried in a running game: that is the world test below.

* **WP-30 (manager.py), two lines.** `self.logi.after_beat(hive)` right after `_hive_beat` in `step`'s hive loop;
  `self.logi.mirror(hive)` in `on_block_broken` when the broken block is `B.HOLLOW_VAULT`.
* **interact.py (no package of the plan lists it: the coordinator routes it).** `_vault_sync()` before the op in `inv_op`
  and after it, ahead of `push_inventory`. A click that races a rewrite moves what lies in that slot now, as it already
  does with the at-once mirror.
* **Order:** all three with or before the Cantor v2 merge; it is the first caller that takes a hoard thing.
* **D-waves:** a verb that takes hoard things by identity goes through `logistics.take`; with the hook in place it can
  share a batch of messages with a vault take.
* **WP-30's world test** (WP-15's report) stays right as written: its draw comes before the take. Two cases to add for
  the identity: a lure's bait take in the beat with the ring's chest held open, then the click; the vault dug out, then
  the lure's beat.
* **Closer:** `doc_delta.md`, after `runs/wp15/doc_delta.md`.

## 7. Open for the coordinator

* The suite's own "ran in < 3 s" line measures the machine, not the suite (section 5). `time.process_time()` would hold
  the same line under load. Not changed here: it is a guard, and loosening it was not asked for.
* An in-file way to book a broken vault at the next tick exists (compare each shown vault's block once a tick near the
  hall, a handful of lookups). Not done: for this residual the brief chose text and a hand-off.
