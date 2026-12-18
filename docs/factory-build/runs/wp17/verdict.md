# WP-17 Background simulation (ECON, I-C) - verifier's verdict: FAIL

Verifier worktree `.claude/worktrees/v-wp17` (detached at `fp/wp17` = 62106f2; base 818aa45). Every run through
`hrun wp17-v ...`; probes in `runs/wp17/verify/`, logs in `runs/wp17-v/logs/`. Nothing committed; the builder's branch
untouched. A scratch merge with the factory tip d530d6f was made (`git merge --no-commit --no-ff`), tested, aborted and
removed.

Summary: the package is careful and mostly right - owncheck clean, every commit signed and attributed, the suite green
here and on a merge with the current factory tip, the builder's 18 mutations reproduced (18/18), B6 reproduced on real
large v2 hives. It fails on one real bug in the cursor (a lost own clock), on the equivalence proof the coordinator
required (it holds only at the chosen end-of-day snapshot; the remote tier diverges along the day and at the design's
3-day B-EQ horizon), and on care after the reserve at the remote cadence (D3's 1-gh bound broken; WP-05's per-beat rules,
not seen by WP-17's D6 check). Four smaller items follow.

## Findings

### 1. [bug - MUST] `work_one` loses an out-of-world occupant's own clock that stands past the turn's end
* File: `sentient/hollow/background.py`, `work_one` (pops `dev["ws"]`, restores only clocks stopped at an ETA).
* What: a clock set by `left_world(t_lw)` is dropped whenever `_complete` works that device to an earlier ETA
  (`work_one(dev, eta)` with `dev["wt"] < eta < t_lw`); her next turn then runs her kind's bg over `[eta, now]`, including
  time the world already ticked her. Up to ~20 clock s near (a device's slice age) of extra draw/strain; breaks the
  module's own "her body's clock exact at every tier".
* Evidence: `verify/p1_ws_lost.py`: A left the world at t0+10; B's move into A's press, due t0+5, landed at t0+12; after
  the landing `X.ws` held only B's entry; A's next turn covered [t0+5, t0+12] = 7 s instead of 2 s - "DOUBLE-COUNTED 5.00 s".
* Fix: keep every popped `ws` entry of an out-of-world occupant whose time is after the turn's end (no bg this turn) and
  write it back after the turn. Add a B4 check (left_world, then a landing into/out of that device with an ETA between
  its last turn and t_lw: her spans start at t_lw, back to back).

### 2. [bug - MUST] EQ, the coordinator's near/far/remote equivalence proof, checks one end-of-day snapshot
* File: `tests/test_hollow_background.py` `sec_eq` (and report.md's claims); root causes in WP-05's `economy.py`/`beat2.py`.
* What: sampled along the day (every 120 clock s = whole beats at every tier, the suite's own tolerances) EQ fails at
  far and remote; it passes only at 24 gh, when most values have converged or saturated. Over the design's B-EQ horizon
  (3 game days, economy_minds.md 9.5/11) the remote hive is a different hive. WP-05's stub cursor shows the same gaps:
  the causes are the beat's - the settle reads the devices' state left by the previous beat (a remote beat = 120 s =
  2.4 gh of lag) and RELEASE frees one device a beat / FAILED on the next dark beat. The background narrows the gaps
  against the stub but the test hides what is left.
* Evidence: `verify/p6_eq_along.py`, `p7_eq_windows.py` (five scripted moves): after the start-up window, far - cells
  11.58 vs 10.78 at 19.2 gh (score 6.9); remote - cells 23.66 vs 17.76 and gel 19.29 vs 17.92 at 9.6 gh, deck heat 0.52
  vs 0.998 at 16.8 gh; at 2.4 gh a frame's output 2.24 vs 1.6 and deck heat 0.89 vs 0.29; end-of-day worst scores 0.70 /
  0.67 (what the suite sees). Stub: same or worse. `p11_3days.py`: near = far after 3 days (8 held, 0 women elsewhere),
  remote 21 held, 13 of 30 women elsewhere, deck 2 FAILED with heat 0 vs 0.99 - identical with the stub; `p8_d6_steps.py`:
  one-day steps end like 120 s steps. B2 along the day (`p10_b2_along.py`): a frame's output 2.1 vs 2.38 at 2.4 gh,
  hoarse 0.993 vs 0.96 at 19.2 gh.
* Fix: EQ samples along its window and runs 3 game days (B-EQ: staffing 10 %, stocks 15 %) and reports what it finds;
  with today's economy it fails at remote - say so in report.md (not "the same women in the same places"), keep the check
  failing or explicitly expected-fail with its numbers, and route the per-beat rules and the settle's one-beat lag to
  WP-05/closer (time-based releases and dark moves; generation and occupancy over the beat being settled, or the cursor
  before the settle at remote) as blocking for the remote tier; re-verify EQ after.

### 3. [boundary - MUST] Care first after the reserve differs at the remote cadence (D3's 1-gh bound broken)
* Files: WP-05's `economy.py` (per-beat RELEASE/FAILED releases, `dark_moves` keeping a device-held woman "until one
  frees"); WP-17's `tests/test_hollow_background.py` `sec_d6` (its care check stops at N = 6 gh, inside the reserve).
* What: the coordinator made "a far hive never neglects care" binding for this package. At 120 s beats the wards' women
  stay held in unpowered care devices on FAILED, unheated decks for several game hours after the cells run out; at 20 s
  beats they are let go and re-housed within about 1 gh. D3 asks a dark deck's women moved within 1 gh; one remote beat is
  2.4 gh. The report says the care rules hold at every step size; the builder's note (b) mentions the per-beat release but
  not that it breaks D3 at the remote tier.
* Evidence: `verify/p19_care_timeline.py` (the suite's own dark hive): cells out by 7.2 gh at both cadences; wards empty
  by 8.4 gh at 20 s steps, still 14 held at 12.0 gh and empty only by 14.4 gh at 120 s steps (300 s: 24 gh).
  `p18_care_where.py` at 12 gh: 120 s - 12 in berths on deck 1, 2 in cradles on deck 2, all decks failed, heat 0.01
  everywhere; 20 s - none held, 9 moved to surface pens, 9 loose, deck 2 heated 0.85. `p15_care_steps.py`: identical
  inside the reserve (the suite's check), divergent after it.
* Fix: route to WP-05/closer as blocking for the remote tier (release care holders and move a dark deck's women by the
  time the reserve ran out within the beat, worked to that time as the landings are; no woman left in an unpowered care
  device on a FAILED deck after the reserve). WP-17: extend D6's care check past the reserve (e.g. 12 gh) at 20 s, 120 s
  and one-day steps asserting D3's bound; correct report.md.

### 4. [minor - SHOULD] Junk legs in a saved move raise and stall the hive's queue and sweep
* File: `background.py` `moves_msg` (catches KeyError/TypeError/IndexError, not AttributeError), `_to_order` (`lg.get`).
* Evidence: `verify/p14_junk_legs.py`: legs `[1, "x", None]` on a real woman's move - moves_msg raises AttributeError;
  when she comes into the world, moves() raises in `_to_order`; via beat2's guard the error repeats each beat, io_step and
  _sweep never run for the hive, the move never drops. The RL check's junk moves all have a missing device.
* Fix: read legs leniently (dict legs with numeric t0/t1 only) in `_to_order`, `moves_msg` and the landing; drop
  unreadable moves; guard each move in `moves()`; add an RL check with junk legs on a real woman/device.

### 5. [minor - SHOULD] Guards not proved by the suite (plan 4.2)
* Evidence: `verify/mutate_v.py` -> `verify/mutations_v.txt`: the builder's M1-M18 caught 18/18; of 14 extra mutants 5
  caught (V23, V26, V28, V29, V30) and 9 survive - 4 redundant or equivalent (V20, V22, V24, V32) and 5 real gaps: V21
  (`_out_of_pens` removed: no move from a pen is ever tested - the allocator's commonest move; `p16_pen_move.py` shows it
  works today), V27 (`on_return` emptied: D6 calls it only right after one-day steps worked every device to now, B4
  activates without it), V31 (the cursor's freeing of a dead/vanished occupant), V25 (move()'s "down" refusal), V19 (a
  landing refusing a slot reserved for someone else).
* Fix: add those five checks (pen move end to end; on_return near with the device last worked ~15 s earlier; dead
  occupant freed with on_free; move() to a broken/off device refused; a landing whose slot is reserved for another falls
  back).

### 6. [minor - SHOULD] The I/O cap is only the background's own share, and nobody owns the rest
* Evidence: `verify/p12_io_real.py`, `p13_io_who.py` (a game day of far beats): large stand-in, Cantor off - max 6/6 a
  beat, all from `dev_echo.bg` and `dev_memory._finish_record` inside `background.work_one`; small hive, Cantor on - max
  11/11, 6 of 60 beats over (4, 4), 77 put_records a day from `cantor._order`. The builder lists this (deviation 7,
  notes c/e) but WP-21's and WP-22's plan sections do not include the routing.
* Fix: coordinator adds the kinds' bg record I/O through `background.io` to WP-21 and out-of-world moves through
  `background.move`/`io_moves` to WP-22; B3 then counts the cursor's whole turn; until then report.md/B3 say "the
  background's own share".

### 7. [minor - SHOULD] A stale pending move re-takes a woman released after it was planned
* Evidence: `verify/p16_pen_move.py`: a pending move to a press, then `release_record(v, "freed", by="player")` (loose);
  at the ETA the move landed - "stage held, held at h1:bx_press:801". Neither the release nor the landing drops it (the
  landing re-checks alive / the hive's / the target only). Not a regression (v1's `_bg_orders` has the same stale-order
  behaviour), but pending moves stretch the window to minutes and bypass the Keeper a loose woman needs in the world.
* Fix: in `moves()`/`_complete` drop a move (and its reservation) whose woman is no longer where it was planned from
  (stage loose, or her place is not `m["from"]`); test it; route stale orders after a release to WP-23.

## Checked and fine
* 11 commits read in full; all signed, all end with the two attribution lines; owncheck CLEAN (2 files); no .pyc.
* `hrun wp17-v light 180 tests/test_hollow_background.py`: ALL OK, 40 checks, 9.3 s (B6 near 2.28 / 3.41 ms CPU, far
  4.01 / 5.08, remote 6.77 / 6.94; three hives near 2.30 / 3.90). Regressions ALL OK: test_hollow_economy, hivetwin
  --self-test, test_hollow_words, test_hollow_registry, test_hollow_lines, test_hollow_safety --unit.
* Merge into factory d530d6f clean; the suite and the economy suite ALL OK there; route.legs picked up.
* B6 on real large v2 hives (merged tree, `out/wp17/probe/real_b6.py`, heavy): near 1.34-1.39 ms mean / 2.28-2.62 max,
  far 2.35-2.62 / 3.02-3.65, remote 4.14-4.45 / 4.32-4.94; three hives near 1.43 / 3.06, far 3.24 / 4.32 - the
  builder's numbers hold. route.legs on a real graph: 0.18 ms median, 2.5 ms max a move; the moves message works with
  real walk/capsule/stair legs (`p17_router_moves.py`).
* tier() reads manager's `bounds` format; cadences in v1's units; the moves message shape exactly audit 2 #5's.
* Boundaries: moves/landings only for adult women of the hive (target_ok twice; M8), a failing woman only to recovery or
  a passage (M16), never onto a dark deck (M7) or a broken device; no body write outside kinds' bg; no sexual or
  reproductive vocabulary, no model names in the diff; the tile does not publish wt/ws/res.

## Notes (not findings)
* The far beat's mean on the 267-device stand-in is 4.0-4.2 ms against ECONOMY 9.6's 4 ms (guarded at 6 ms; deviation
  8; settle-dominated); real v2 hives today 2.35-2.62 ms. Re-check at Z3 with the 33 kinds live.
* `work_one`'s docstring says steps are never shorter than CURSOR_FULL; `int(dtc / 20 + 0.5)` gives ~13-15 s steps for
  dtc 30-40 s.
* EQ's three runs keep the player 4,000 blocks away (tier remote in all three; only dt differs), so beat2's near
  gallery and the ambient/social switches are not exercised by "near".
* The root causes of findings 2 and 3 are WP-05's; far (20 s) tracks near well even at 3 game days.
