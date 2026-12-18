# WP-17 Background simulation (ECON, I-C) - builder's report, repaired

**Read the section "Repair after the verifier's FAIL" at the end first: it supersedes this report where they differ - the remote tier now beats at the far cadence (ECONOMY 9.1's 120 s remote beat is not equivalent with today's economy, and neither are one-day steps past the care reserve: expected failures routed to WP-05/closer), the I/O cap is the background's own share (the kinds' own record I/O: WP-21/WP-22), and the suite has 57 checks and 5 expected failures.**

Branch `fp/wp17` (worktree `.claude/worktrees/fp-wp17`), base `factory` @ `818aa45` (WP-05 merged). Python always
`PYTHONDONTWRITEBYTECODE=1 python3 -B`, every suite and tool through `hrun wp17 ...`; every output, probe and log under
`/tmp/claude-0/s/700943689241/scratchpad/factory/{out,runs}/wp17/`. Worktree clean, no `.pyc` touched. `owncheck.py
--base 818aa45 --head fp/wp17`: CLEAN (2 files).

## Summary

`sentient/hollow/background.py` replaces WP-05's stub with ECONOMY 9.1-9.6: the tiers (near / far / remote by the
player's distance to the hive's bounds), the device-work cursor (round-robin slices sized by the beat's dtc, every
device and every out-of-world occupant on its own clock), the I/O queue (at most 4 loads and 4 writes a hive a beat,
shared by the moves that land and the queued operations), pending moves (legs, ETA, reserved slot; landing at the ETA
with both places worked to it; an order for a Keeper when she comes into the world first), the `moves` message (audit
2 #5), and the background part of D6 (one-day steps; `on_return`/`left_world` around the framework's catch-up).
`tests/test_hollow_background.py` (40 checks, 9-11 s) proves B1-B4, B6's unit part (one large stand-in hive, and three
close together with the player inside one), the near/far/remote equivalence over a game day, D6's background part and
the care rules at every step size *(superseded: within the care reserve only - past it D3's 1 gh holds at the 20 s cadence and fails at 120 s and in one-day steps; see the Repair section)*.

## Commits (all signed - `gpgsig` checked after each - and ending with the two attribution lines)

| sha | subject |
|---|---|
| 4946301 | background.py: the tiers, the device-work cursor, the I/O queue and pending moves (WP-17 first step) |
| 4c2397c | background.py: moves land at their ETA with their places worked to it; turns in steps; the tiers' suite begun |
| 3c559f9 | test_hollow_background.py: B3, B4, the moves message, D6 and B6; the cursor's cost cut |
| 733bd05 | test_hollow_background.py: B3 checks that a waiting move's old place works her no further |
| 0a76039 | test_hollow_background.py: left_world - her clock out of the world runs from the moment she left it |
| 22696b1 | test_hollow_background.py: B6 with three large hives close together, the player inside one (audit 3.4) |
| 166773c | background.py: the I/O queue and budget belong to the hive record; a move passes over a target that would refuse her |
| d1c5c7e | test_hollow_background.py: a save and reload mid-move; junk in the saved fields |
| 64f794d | test_hollow_background.py: the docstring's D6 entry says the women still held are brought back |
| 548e0fa | test_hollow_background.py: B3 sums the declared costs of the operations that really ran in each beat |
| 62106f2 | test_hollow_background.py: the failing woman's refusal and fallback tested where they can fail |

## Files (owncheck CLEAN against `runs/wp17/allow.txt`)

| file | lines | what |
|---|---|---|
| `sentient/hollow/background.py` | ~1150 | WP-05's stub replaced (same `tier`/`cursor`/`moves` names; beat2.py untouched) |
| `tests/test_hollow_background.py` | ~1160 | new: B1, B2, EQ, B3, B4, MSG, RL, D6, B6 (+ three hives) |

## What is implemented (by the plan's list)

* **9.1 tiers**: `tier(H, hive)` - near within the hive's `bounds` (LAYOUT's, `manager._make_record`; else `half`,
  else 64 round its centre) + 60 blocks horizontally, far within 1,000, remote beyond; `EVERY` = 1 / 20 / 120 clock s *(repair: 1 / 20 / 20 as run, `EVERY_DESIGN` keeps 9.1's table)*
  and `due(H, hive, now, last)` for the manager's loop; beat2's fixed `CANTOR_EVERY` = 30 then gives decisions every
  30 / 40 / 120 s (proved); `ambient_on`, `social_mode` ("full" / "bg" / "off") for WP-24.
* **9.2 the cursor**: `cursor()` (beat2's step 3): first the orders of women who left the world become pending moves,
  the due moves land, then a slice of ceil(N x dtc / 20 s) devices in sorted-id order (`hive["_cur"]`; all of them at
  dtc >= 20 s). Each device's turn (`work_one`) keeps Devices.work's order (the kind's work, then each out-of-world
  occupant's bg), each over its own time since `dev["wt"]` (capped at a game day), each occupant on her own clock
  (`dev["ws"]`); a device holding someone is worked in up to 3 steps of >= 20 s on a long turn. Dead occupants freed as
  Devices.work does; a failing woman mending in a Hush Cradle goes through the I/O queue. The economy's settle cache is
  held over the turn; `occ_of(H, dev)` for a kind's `ECO.made`.
* **9.3 the I/O queue**: `io()`, `io_step()`, one budget a hive a beat (4 loads, 4 writes) shared by landings and queued
  operations, each operation's declared cost spent before it runs; `io_moves()` (5.10's bg budget: min(6, 4 x the beats
  until the next decision - what waits)); reservations `dev["res"][slot] = nid` (`reserve`, `unreserve`, `reserved`,
  `free_slot`), lifted by `_sweep` when no move or order stands behind them.
* **9.4 pending moves**: `move()` - out of the world: legs from `route.legs` when LAYOUT's router is importable and
  answers for the hive (automatic after MG1), else 9.4's estimate (1 s a block walked, 30 s a deck crossed at the deck's
  station stand or the hive's centre); ETA = their sum; the slot reserved. In the world: an order with 5.8's prio rule.
  A move lands at the start of the first cursor at or after its ETA: the old and the new place worked to the ETA, then
  `put_record` (the old place released in the same step), her clock in the new place from the ETA. Waiting for I/O, her
  clock stays at the ETA. In the world first: `_to_order` (the legs left, the slot kept). Never onto a broken device, a
  slot someone else holds, a dark deck (D3), or - she began to fail since - a working kind: the fallbacks, else dropped.
* **9.5**: EQ (below) runs one hive near, far and remote with the same decisions.
* **9.6 cost targets**: B6 (below).
* **audit 2 #5 (server part)**: `moves_msg(H, hive, now, pos)` exactly `{t: 'hollow', kind: 'moves', hive, list: [{nid,
  lk, legs: [{from, to, deck, t0, t1}]}]}`: the legs on the player's deck within 72 m still to walk, of women out of the
  world only, `lk` = `sm["hl"]` (WP-20's look cache; None until it exists). WP-30 sends it.
* **audit D6 (background part)**: far/remote steps up to a game day (turns stepped), `on_return` (her clock brought up
  to now before the framework's catch_up) and `left_world`; the D6 checks below.
* **audit 3.4 (unit part)**: B6 with three large stand-in hives within 400 blocks, the player inside one.

## Acceptance (through hrun; logs in `runs/wp17/logs/`)

| command | rc | result |
|---|---|---|
| `hrun wp17 light 120 tests/test_hollow_background.py` | 0 | ALL OK, 40 checks, 9-11 s (< 20 s; the suite checks it) |
| `hrun wp17 light 120 tests/test_hollow_economy.py` | 0 | ALL OK (its beat-order check sees `cursor` and `moves` at their places) |
| `hrun wp17 light 120 tests/hivetwin.py --self-test` | 0 | ALL OK |
| `hrun wp17 light 300 tests/test_hollow_words.py` | 0 | ALL OK (scans background.py's strings) |
| `hrun wp17 light 300 tests/test_hollow_registry.py`, `test_hollow_lines.py`, `test_hollow_safety.py --unit` | 0 | ALL OK |
| `owncheck.py --repo <wt> --base 818aa45 --head fp/wp17 --allow runs/wp17/allow.txt` | 0 | CLEAN (2 files) |
| `hrun wp17 heavy 1500 runs/wp17/mutate.py <wt> out/wp17/mut` | 0 | 18 of 18 caught (see Mutations) |

Numbers from the last full run:

* **B1**: the ten tier cases at the edges (60 / 1,000 blocks, diagonals); the decks below near; a record without bounds;
  cadences 1 / 20 / 120 s -> decisions every 30 / 40 / 120 s; the switches; a near beat works ceil(83 / 20) = 5 devices,
  each again within 20 clock s (longest wait 17 s), far and remote all 83; a grown device in the round within 10 beats;
  a v1 hive's devices all worked every beat; junk works nothing.
* **B2**: a game day of 1 s slices (5 of 83 devices a beat) = every device every beat (WP-05's stub) within 1 % on 266
  values (stocks, outputs, sessions, banks, lines, bodies): worst strain 0.2816 vs 0.2796, resin 4.436 vs 4.43, cocoon
  0.3472 vs 0.3475; 48 plates made. The loom's strain: slices 0.5011, the exact closed form 0.5000, the stub 0.4800.
* **EQ** (one hive, 30 women, five scripted moves, a game day at 1 s sliced / 20 s / 120 s): near = far within 1 % on
  291 values (banks and lines 0.01, cells 0.1, bodies 0.005; worst strain 0.1123 vs 0.1088, cells 2.909 vs 2.848);
  near = remote within 1 % but the power ledger (banks and lines 0.05, 1 cell) and the bodies (0.03): worst strain 1 vs
  0.98, cells 2.909 vs 3.552, resin 5.57 vs 5.536; the same women in the same places *(superseded: true at the end of that one day only - along the day and over 3 days the 120 s beat is another hive; see the Repair section)*; staffing within 3.9 %; every move
  at the first beat at or after its ETA (late by at most 0 / 15 / 112 s); the remote hive made 50.1 plates, moved 32
  body values and did 5 of 5 moves (not frozen).
* **B3**: 30 due moves land [4, 4, 4, 4, 4, 4, 4, 2] a beat, the loads and writes counted on the records [(4, 4) x 7,
  (2, 2)]; while they wait each woman's clock in her old place stands still (26 women); reserved slots refused to
  others; operations by priority then age, a key once, a declared cost held to the budget; a failing woman's mending:
  the cursor itself (0, 0), the queue (1, 1), her flag cleared; bg budget [6, 6, 4] near / far / remote, 1 remote with 3
  moves waiting.
* **B4**: the ETA one deck 64 s (64 blocks), two decks 163 s (110 + 30 + 23); she stays until the ETA and lands at the
  first beat after; her body's clock 18 spans back to back (no gap, no overlap), switching exactly at the ETA; 60 s in
  the world no span, out again from the moment she left; in the world first -> an order (to, prio, fb, slot, 3 legs
  left), the slot kept; 5.8's prio rule; refusals (a minor, a man, not the hive's, the dead, full, failing, no device); a
  failing woman to a berth moved; the cap; one a captive; failing since planning -> her recovery fallback; a dark deck
  -> the fallback on a lit deck, or she stays; an out-of-world order adopted (ETA 216 s), a pen's order left.
* **MSG**: the shape exactly; the two women walking on deck 1 (the one in the world not sent), only the legs on deck 1
  within 72 m (2 of 3), her look from the cache; plain JSON; None on deck 3, 500 blocks off, or every leg walked.
* **RL**: the moves, reservations and clocks round-trip through JSON in the hive record; after the record is replaced by
  its reloaded copy (the runtime queue gone) both pending moves land at their ETAs, no reservation left; junk in the
  saved fields (a NaN clock, junk own clocks and reservations, junk moves, orders and cursor) neither raises nor stops
  the beat, the junk moves dropped.
* **D6**: three one-day remote steps; the 21 women still held brought back through `on_return` and the framework's
  first tick (catch_up), 9 set down when their decks went dark: nobody dead, no vital past a hard mark, the frame's women
  at or under STOP_LOSS 0.32, every body value in range. Care first: a dark hive with nothing generating, one step of N
  = 6 gh and 18 steps of 20 s alike - 14 kept in the wards, care fed 1.0, the frames' women set down, nobody dead.
* **B6** (267-device stand-in hive, 110 held, decks lit; the beat thread's CPU time, best of three; the wall clock
  beside it): near 2.29 ms mean / 3.35 max (<= 3 / <= 8), the slice 0.14 ms (<= 1), wall 2.32 / 5.09; far 4.14 / 5.55
  (<= 12; 9.6's 4 ms mean reported, 6 guarded), the cursor 1.21; remote 6.78 / 6.94 (<= 12), the cursor 2.64. Three
  hives within 400 blocks, the player inside one: near 2.33 / 3.87, the far ones 4.54 / 7.18, the busiest second 9.4 ms.

## Mutations (plan 4.2; `runs/wp17/mutate.py`, output `runs/wp17/mutations.txt`)

18 guards of background.py removed one at a time in scratch copies of the worktree; the suite must go red for each: M1
landings ignore the budget, M2 the queue ignores it, M3 no round robin, M4 a half slice, M5 a new clock a day back, M6
no stop at the ETA, M7 a dark deck allowed, M8 minors and men moved, M9 no order when she comes into the world, M10 no
reservation, M11 reservations never lifted, M12 the message ignores the deck, M13 no steps on a long turn, M14 bg before
work, M15 near only inside the bounds, M16 a failing woman to a working kind, M17 the mending not queued, M18 the old
place not worked to the ETA.

* Run 1 (`mutations_run1.txt`, 03:45-04:02, waited ~14 min for the lane): 16 of 18 caught. Not caught: **M2** (B3 read
  the caps from the budget's own bookkeeping, which a queue running past its budget does not update) and **M16** (the
  refusal check fell back to a literal when no frame was free; the fallback check took a woman from a berth, where
  "stayed" and "fell back" look alike). Both tests fixed (548e0fa, 62106f2).
* Run 2 (`mutations_run2_M2_M16.txt`): M2 and M16 caught (2 of 2).
* Run 3 (`mutations.txt`, on the final code 62106f2, 181 s): **18 of 18 caught**.

## Experiments that decided the design (scratch: `out/wp17/probe/`)

* `prof1.py`: the stub's near beat on 237 devices 2.95 ms mean / 6.08 max; the settle alone 1.77 ms (WP-05's).
* `eq1-eq6.py`: the settle alone is closed form at 1 / 20 / 120 s. The first cursor (work then bg, one step a turn) was
  off at remote by 4.9 lumen cells and 9 % on the banks: the Dynamo's work decided its walkers on the state of the
  turn's start and the bg then applied that decision to the whole 120 s. bg-then-work fixed the Dynamo but broke the
  Cocoon (its shell integrates the step from her bone at the step's start: 1.4 % short) - so the order stays
  Devices.work's and long turns are stepped instead.
* `sub1.py`: near vs remote with SUB_MAX 1 / 2 / 3 / 6: worst scores 4.96 / 0.75 / 0.67 / 0.67 (1.0 the tolerance) - 3
  steps (40 s) as good as 6 at half the cost.
* `eq5.py`: the stub's own bias - the v1 loom and Dynamo round strain to 1e-4 at every call; at 1 s calls the drift's
  fraction is lost (0.0400 vs the exact 0.0417 a game hour). B2 therefore compares the kinds the stub integrates
  correctly and proves on the loom that the slices keep the closed form.
* `far1.py`, `steps1.py`: the far beat's parts - the settle ~1.8-2.9 ms, the cursor 1.2-1.7, the v1 Cantor ~2 ms a
  decision (every other far beat), drift 0.2-0.3. A kind's `ECO.put` walked every device for the caps (0.27 of 1.3 ms of
  a far cursor before the scope was held); `ECO.made` without `occ` walks the whole hive's occupancy.
* `care1.py`: after the care reserve is spent (6 gh at every step size), the powered care kinds let go per beat
  (WP-05's RELEASE "one device a beat" / FAILED "on the next dark beat"): within ~80 s at 20 s steps, ~400 s at 120 s,
  ~600 s at 300 s, not within a one-day step.
* `beq1.py`: B-EQ with the v1 Cantor deciding, 3 game days: the stocks agree within 2 %, the staffing does not (organ
  -29 % far, echo -100 % remote): its dice are per decision (the berth's "needed" 15 % a decision), keyed by the
  decision time, and its out-of-world moves are instant put_records.

## Deviations from the plan and the design (each with its reason)

1. **The slice is sized by dtc, not by the tier** (ceil(N x dtc / 20 s), all at dtc >= 20): the same formula gives
   9.2's near slice and "all of them far and remote", needs no tier in the cursor and keeps every device within ~20 s
   under irregular beats.
2. **Long turns are stepped** (a device holding someone: up to 3 steps of >= 20 s) - not in 9.2. Without it a remote
   beat's devices decide 120 s late (above). Cost: a remote beat 6.8 ms of CPU, still cheaper per clock second than far.
3. **Moves land at the start of the cursor (step 3), not in `moves()` (step 6)**, so both places are worked to the ETA
   before the slice works them past it: her body's time and both places' outputs are exact at every tier. `moves()`
   keeps the conversions to orders, the queued operations and the sweep, and returns the beat's landings.
4. **A landing's put_record is paid from the beat's I/O budget directly** (not a queued operation): it must happen at
   the start of the cursor; landings and the queue share the one budget, so the caps hold for both together.
5. **Orders for women out of the world are adopted as pending moves in `cursor()`**, before beat2's step 5 where v1's
   `alien_mind._bg_orders` would carry them out at once (6.4/9.4: out of the world the same order is a pending move).
   Orders to a pen, the Maw, a niche or a stand are left to the hive's own way.
6. **Reservations are honoured by the background and its callers only**: `devices.free_slot`/`put` (WP-20's file)
   still ignore `dev["res"]`; a landing whose reserved slot was taken falls back (another slot, the fb kinds, else it is
   dropped and she stays).
7. **Record I/O inside the kinds' bg hooks is not routed** (memory's and echo's `_finish_record`, the Maw's intake, the
   skin vat's finish): their files are WP-21's; `background.io` is the door they should use. The v1 Cantor's instant
   put_records and economy.dark_moves' put_records are likewise outside the queue (WP-22; WP-05/closer).
8. **B6 is measured in the beat thread's CPU time** (`time.thread_time`), best of three, with the wall clock reported:
   the machine is shared by up to six agents, and a 2x wall-clock inflation under load (seen: near 4.1 ms of wall at
   load 4.1 while the CPU time stayed 2.3) is not the beat's cost. The far beat's mean (9.6: <= 4 ms) is reported and
   guarded at 6 ms (B6 asks <= 12 ms max): the settle (WP-05) is ~1.8-2.9 ms of it against 9.6's 0.4 ms budget, and the
   v1 Cantor ~1 ms a beat on average.
9. **EQ runs with the Cantor's decisions held off and five moves scripted at fixed clock times** (the same decisions in
   every run): with the v1 Cantor deciding, staffing differs by up to 100 % (its dice are per decision) - not the
   background. The world B-EQ (WP-30) needs WP-22's allocator.
10. **The suite's large hive is a stand-in** (the small plan's 79 v1-kind devices x3, 24 stand-in presses, 6 stand-in
    generators: 267 devices, 110 held): generator v2 was not on my base. Real large v2 hives were measured once MG1
    landed on `factory` (below); the suite keeps the stand-in so it runs on its base and grows heavier than today's live
    hives.
11. **A one-day step keeps 3 steps (400 s each)**: cheap; D6 shows nothing past a stop at that size.

## B6 on real large v2 hives (MG1 landed on `factory` at 2eba9a8 during this build)

Generator v2 reached `factory` while this package was being built (my branch stays on its base 818aa45, so the
ownership diff stays my two files). Measured from a scratch export of the `factory` tip (76526d4: `git archive factory`
into `out/wp17/factory_tip/`, my two files copied in; no branch touched), `out/wp17/probe/real_b6.py` through `hrun wp17
heavy`: `build_hive2(seed, doctrine, "large", blocks=False)` trimmed as the fixture is, grown into stand-in v2 hives with
their live kinds (the 14 v1 kinds: 137-139 of the plans' 236-244 devices), 6 stand-in generators, 110 women (70-73 held,
the rest penned):

| hive | near (mean / max ms CPU) | slice | far | remote |
|---|---|---|---|---|
| large labor, seed 3 | 1.40 / 2.25 | 0.095 | 2.57 / 3.46 | 4.36 / 4.58 |
| large harvest, seed 5 | 1.41 / 2.55 | 0.085 | 2.68 / 3.72 | 4.57 / 5.09 |
| large choir, seed 7 | 1.36 / 2.33 | 0.080 | 2.42 / 3.28 | 4.18 / 4.89 |
| the three within 400 blocks, the player inside the first | 1.44 / 2.94 | | 3.01 / 3.76 | busiest second 5.58 |

Every target holds on the real plans (the far mean under 9.6's 4 ms too). My suite (40 checks) and the economy suite
also pass on that export. When the 33 kinds are live the hives hold ~240 devices: the 267-device stand-in's numbers
(near 2.3 ms) are the better forecast then.

## B6 again later (how to re-measure)

With `hive_gen2.build_hive2` on `factory` (now): `plan = hollowstand.trim_plan(build_hive2(seed, doctrine, "large",
blocks=False))` (WP-05's `trim_plan` takes the real plan; `out/wp17/probe/real_b6.py` does all of this) and `HS.v2_hive(H, plan=plan)` grows its live kinds (the 14 v1 kinds until
the D-waves); set `hive["bounds"]` from `plan["extent"]`; fill ~110 women; run the suite's `timed()` near (inside the
bounds), far (400 blocks off) and remote, best of three, CPU and wall. Then in WP-30's world test the same with three
founded large v2 hives within 400 blocks and the player inside one, and again in Z3 when the 33 kinds are live (their
works' cost is what the stand-in presses approximate today; each kind must pass its own occupancy to `ECO.made` -
`background.occ_of` - and finds `ECO.put` cheap inside the cursor's scope).

## Findings for other packages (for the coordinator to route)

* **WP-05 / closer (economy.py), cost**: `made(..., occ=None)` recomputes the whole hive's occupancy at every call and
  `put()` -> `caps()` walks every device outside a settle: O(N) a call, O(N^2) a far beat once ~200 v2 kinds produce.
  The cursor holds `_SCOPE` over its turn (caps, devs, made cached) and kinds can pass `occ_of(H, dev)`; a public
  `economy.scope(hive)` and a per-beat occupancy cache would be cleaner. The settle itself is 1.8-2.9 ms on 267 devices
  (9.6 budgets 0.4 ms): most of the near beat.
* **WP-05 / closer (economy.py), care after the reserve**: once the care reserve is spent, the release of powered care
  holders goes by beats (one device a beat in RELEASE, all at the next dark beat in FAILED), so its timing scales with
  the beat (80 s at 20 s steps; none within a one-day step). A rule by time (when within the step the reserve ran out)
  would be tier-independent. Within the reserve's 6 gh every step size keeps the wards' women (D6 check).
* **WP-22 (Cantor v2)**: decisions per unit of time, not per decision (v1's 15 % a decision moves 4x fewer women
  remote), and moves out of the world through `background.move` (v1's `_order` puts at once): B-EQ depends on both. The
  movers' `bg` budget is `background.io_moves(H, hive)` (WP-06's `IO_MOVES` 6 is its cap).
* **WP-20 (devices.py)**: `free_slot`/`_refuse`/`put_record` should skip a slot whose `dev["res"][slot]` names someone
  else; `put_record` could take a move's `end_t` (WP-06's Move.end_t is kept on the move).
* **WP-21 (v1 kinds)**: memory's and echo's `_finish_record`, the Maw's bg intake and the skin vat's finish do record
  I/O inside bg: route them through `background.io(H, hive, key, fn, ..., loads=, writes=)`.
* **WP-23 (castes)**: `alien_mind._bg_orders` can leave device orders of out-of-world women to the cursor (it adopts
  them first) and should carry the rest through `background.io`; a Keeper taking a converted order should use its `slot`
  (reserved for her) and its `legs`.
* **WP-24**: `ambient.update` when `background.ambient_on(H, hive)`; `social.bg` by `background.social_mode(H, hive)`.
* **WP-30 (manager.py)**: beat a v2 hive when `background.due(H, hive, now, last)` (the tiers' cadences; the manager's
  220 m rule is v1's); send `background.moves_msg(H, hive)` with the `levels` message when it changed; call
  `background.on_return(H, nid, now)` at activation, before her first tick, and `background.left_world(H, nid, now)`
  when a held woman leaves the world.

## Pictures read

None: a server and test package (no browser part).

## Notes for the verifier

* Reproduce: `hrun wp17 light 120 tests/test_hollow_background.py`; the mutations: `hrun wp17 heavy 1500
  runs/wp17/mutate.py <worktree> <scratch dir>`; the probes in `out/wp17/probe/` run from the worktree root.
* EQ holds the v1 Cantor off on purpose (deviation 9) and scripts five moves at fixed clock times, each planned at its
  own time even when the beat that sees it comes later (`move(..., now=t_sched)`).
* The stand-in kinds `bx_press` (a v2-style producer whose bg logs her clock) and `bx_gen` (a generator) live in the test
  process only (`hollowstand.standin_kind` / `forget_kind`).
* B6 uses the thread's CPU time; under heavy load the wall clock may pass 3 ms mean while the CPU stays under it.

## Status log (kept during the build; containers restart)

* 03:00 read: plan WP-17, 0-0.4, 4, 5, 9, App A/C; decisions.md; ECONOMY 9.1-9.6, 5.8, 5.10, 6.4, 11; audit D6, 2 #5,
  3.4; integration 1.5, G-1; WP-05's code and report; factory-gen's route.legs (read only). allow.txt written.
* 03:15 4946301; 03:31 4c2397c (B1, B2, EQ ok); 03:43 3c559f9 (all sections ok); 03:45-03:53 733bd05, 0a76039,
  22696b1, 166773c; regression suites ok; owncheck CLEAN; mutations queued on the heavy lane (both lanes busy).
* 03:58-04:03 d1c5c7e (RL), 64f794d, 548e0fa and 62106f2 (the two weak checks the mutations found); mutation runs 1-3.

## Repair log (kept current during the repair; containers restart - newest last)

* 04:50 read the verdict, the probes and the code; reproduced on fp/wp17 @ 62106f2 through `hrun wp17 light`:
  finding 1 (`p1_ws_lost.py`: "DOUBLE-COUNTED 5.00 s"), finding 4 (`p14_junk_legs.py`: AttributeError in moves_msg and
  moves(), the queue stalled), finding 7 (`p16_pen_move.py`: the released woman re-taken by her stale move), finding 5
  (`mutations_v.txt`: V19, V21, V25, V27, V31 not caught).
* 04:59 **finding 1 fixed** (42d4800): `work_one` keeps an occupant's own clock that stands past the turn's end
  (bounded a game day ahead) instead of dropping it with the popped `dev["ws"]`. New section B4c: two women leave the
  world (left_world at 10 s) into places whose landings were due at 5 s (a move into the device) and 6 s (one out of
  it), landed at 12 s: their spans start at 10 s, back to back (on 62106f2: from 5 s and 6 s - FAIL); plus on_return
  (finding 5). Suite ALL OK, 42 checks.
* 05:06 **findings 4 and 7 fixed, finding 5's checks added** (db39e3a). 4: saved moves read leniently everywhere (`_mv`,
  `_legs_of`, `_fb_of`, junk orders/reservations passed over), a move with no finite ETA dropped with its reservation,
  each move in `moves()` guarded (one bad record never stops `io_step`/`_sweep`); `p14_junk_legs.py` now: no error,
  the queued operation ran, an order without legs. 7: a move is dropped (reservation lifted) in `moves()` and at its
  landing when she is loose or no longer where it was planned from (`_stale`: `from` vs her device/pen now); no pending
  move is planned for a loose woman out of the world ("loose": the Keepers' to catch; v1's order path untouched);
  `p16_pen_move.py` now: "stage loose, held at None, pending False". New sections B4p (pen move end to end; released
  -> not re-taken; put elsewhere -> dropped), B4g (broken/off target "down"; reserved-for-another slot -> the other
  slot; dead and vanished occupants freed with on_free) and an RL check with junk inside real moves on all three paths.
  On 42d4800 the stale and junk checks FAIL; suite ALL OK, 49 checks, 10.7 s.
* 05:18 **finding 2** (1226930): measured (`out/wp17/repair/eqm.py`, `eqm3.py`): along the day (every 120 clock s,
  B-EQ's tolerances) far tracks near on the EQ hive (stocks 0.46, staffing 0.08 of tolerance after a 4.8 gh start-up;
  the start-up 1.14) and over 3 days on D6's hive (0.70 / 0.32; same places at the end); ECONOMY 9.1's 120 s remote
  beat does not (EQ: stocks 1.66, staffing 1.13; 3 days: stocks 3.75, staffing 2.51, 13 places held by someone else, a
  deck failed). A care-triggered remote cadence (20 s only while a deck is not full/dim) fixed the places and staffing
  but not the stocks, and never switched on for the EQ hive: rejected. Decision: `EVERY["remote"]` = the far cadence
  (`EVERY_DESIGN` keeps 9.1's table; the remote tier keeps its switches and I/O budget) until WP-05/closer makes the
  economy's per-beat rules step-size independent. EQ now samples along the day; new B-EQ section (3 game days);
  the 120 s beat is an expected failure with its numbers (`expect()`: XFAIL/XPASS, never fails the suite). 52 checks,
  2 XFAIL, 14.4 s.
* 05:16 care probe (`out/wp17/repair/care.py`, the suite's dark hive): the reserve runs short at 6.4 gh and the wards'
  women are out of unfed care devices on failed decks 0.8 gh later at 20 s beats (D3: 1 gh) - 4.8 gh later at 120 s
  beats; at 12 gh and one-day steps the care is fed for 58 % / 29 % of the step and the women stay held to its end.
* 05:22 **findings 3 and 6** (4ac484a). 3: D6 runs the dark hive past the reserve and measures, per woman, how long
  she stays held unfed in a care kind on a failed deck (from the moment within the beat her care fell short to the end
  of the last beat that holds her there): 0.40 gh at the 20 s cadence the far and remote tiers are run at (check, D3
  1 gh); 2.40 gh at the 120 s beat and 17.08 gh in one-day steps (expected failures, WP-05/closer); nobody dead at any
  step size. 6: B3 counts a game day of far beats on the large hive split by who does the I/O: the background's own
  share <= (4, 4) every beat (check); the whole beat (9, 9) in 1 of 60 beats from the kinds' own bg hooks (expected
  failure, WP-21/WP-22). B6 times the remote tier as run: 4.1 ms mean / 5.2 max a 20 s beat = 10.2 ms of CPU a game
  hour (2.7 ms at the 120 s beat). Suite: 57 checks, 5 XFAIL, 15.8 s.
* 05:25 mutation run started: `runs/wp17/mutate_r.py` (M1-M18 re-anchored, the verifier's V19-V32, R1-R7 for this
  repair's guards), heavy lane, output `runs/wp17/mutations_r.txt` when done.
* 05:31 mutation run 1 (`mutations_r_run1.txt`, 617 s): 33 of 39 caught. Not caught: M13 (no steps on a long turn)
  and M18 (the old place not worked to the ETA) - the builder caught them with the tight near-vs-120 s end-of-day
  comparison, now an expected failure, and the live remote tier has no long turns any more; V20, V22, V24, V32 (the
  verifier's redundant/equivalent ones). 71ec25c adds B2's long-turn check (120 s turns in their steps = six 20 s
  turns, the ledger held still: 0.37x the tolerance, one step 1.85x) and B4c's landing-work check (each place worked
  to the ETA with whom it held, from it with whom it holds). Run 2 (`mutations_r_run2.txt`): M13, M18 caught; V22's
  one FAIL was B6's three-hive CPU timing on the loaded heavy lane, not the mutant. V22 is not redundant after all -
  the Maw is a passage outside RECOVERY - so cb96199 adds a B4g check (a failing woman, the Maw first among her
  fallbacks, lands in a cradle).

## Repair after the verifier's FAIL (verdict.md: 7 findings) - done

Repair on `fp/wp17` from 62106f2 (base still 818aa45): 42d4800, db39e3a, 1226930, 4ac484a, 71ec25c, cb96199, 57cc4f3 - each signed
(`gpgsig` checked) and ending with the two attribution lines. Every finding was reproduced first with the verifier's
probe through `hrun wp17 light` (logs in `runs/wp17/logs/`); my own probes are in `out/wp17/repair/`.

### The findings and what was done

| # | finding | confirmed | done (where) | proof |
|---|---|---|---|---|
| 1 | `work_one` drops an own clock past the turn's end (MUST) | yes: `p1_ws_lost.py` "DOUBLE-COUNTED 5.00 s" | 42d4800: `work_one` keeps an occupant's own clock that stands past the turn's end (bounded a game day ahead) instead of losing it with the popped `dev["ws"]` | new B4c: two women leave the world at 10 s into places whose landings were due at 5 s (into the device) and 6 s (out of it): spans from 10 s, back to back - FAIL on the old code (spans from 5 s and 6 s), ok after; `p1` now "exact"; mutant R1 caught |
| 2 | EQ checks one end-of-day snapshot (MUST) | yes: `p6`/`p7`/`p11` and my `eqm.py`/`eqm3.py` - far tracks near, the 120 s beat does not (13 of 30 places held by someone else after 3 days, a deck failed) | 1226930: EQ samples every 120 clock s (B-EQ's tolerances after a 4.8 gh start-up, reported); new B-EQ section (3 game days on D6's hive); the remote tier beats at the far cadence (`EVERY["remote"]` = 20; `EVERY_DESIGN` keeps 9.1's table); the 120 s beat stays in the suite as an expected failure with its numbers | EQ along the day near = far = remote as run: stocks 0.46, staffing 0.08 of tolerance (start-up 1.14 at 2.4 gh); B-EQ 3 days: 0.70 / 0.32, the same places at the end; XFAIL at 120 s: EQ stocks 1.66 / staffing 1.13, B-EQ 3.75 / 2.51, 13 places, deck 2 failed; mutant R7 (back to 120 s) caught |
| 3 | care past the reserve differs at the remote cadence (boundary, MUST) | yes: `p18`/`p19` and my `care.py` - 0.8 gh at 20 s beats, 4.8 gh at 120 s, the whole step in 12 gh / one-day steps | 4ac484a: D6 runs the dark hive past the reserve and measures, per woman, how long she stays held in a care kind on a failed deck whose care the cells no longer feed (from the moment within the beat her care fell short to the end of the last beat that holds her there); the live remote tier now beats at 20 s (finding 2), so it holds D3 | check at the far and remote cadence as run: 0.40 gh (D3: 1 gh), nobody dead; XFAIL: 2.40 gh at 120 s, 17.08 gh in one-day steps (nobody dead: the vital floor); docstrings no longer claim the care rules hold at every step size |
| 4 | junk legs in a saved move raise and stall the queue (SHOULD) | yes: `p14_junk_legs.py` AttributeError in `moves_msg` and `moves()`, the queue never ran | db39e3a: saved moves read leniently everywhere (`_mv`, `_legs_of`, `_fb_of`, junk orders and reservations passed over); a move with no finite ETA dropped with its reservation; each move in `moves()` guarded | new RL check (junk inside real moves on every path: the message, she comes into the world first, it comes due, a timeless one): FAIL on the old code, ok after; `p14`: no error, the queued operation ran, an order without legs; mutants R4, R5, R6 caught |
| 5 | guards not proved by the suite (SHOULD) | yes: V19, V21, V25, V27, V31 not caught (`mutations_v.txt`) | 42d4800, db39e3a: B4c (on_return, her place last worked 15 s before she comes in), B4p (a move from a pen end to end), B4g (a broken / switched-off target refused "down"; a landing whose reserved slot is held for another woman's move takes the other slot; the cursor frees a dead and a vanished occupant, on_free called) | `runs/wp17/mutations_r.txt`: 36 of 39 caught on the final code - run 1 (`mutations_r_run1.txt`, 39 mutants on 4ac484a) 33; run 2 (`mutations_r_run2.txt`, on 71ec25c) M13, M18 caught; run 3 (`mutations_r_run3.txt`, on cb96199) V22 caught. Not caught: V20 and V24 (redundant double guards: `_landing`'s `_refuse` drops the same move one step later) and V32 (equivalent: a move not yet due never reaches her ETA) - the three the verifier called redundant or equivalent (V22, the fourth, is not: the Maw is a passage outside RECOVERY). Two runs saw B6's three-hive CPU timing fail on the loaded heavy lane for mutants its beats never reach (V20, V22): 57cc4f3 freezes the earlier sections' heap while B6 times beats; an A/B in the same conditions times the builder's and the repaired code alike |
| 6 | the I/O cap is only the background's own share (SHOULD) | yes: `p12`/`p13`; my B3 count - (9, 9) in 1 of 60 far beats from the kinds' hooks | 4ac484a: B3 counts a game day of far beats on the large hive split by who reads and writes: the background's own share is a check, the whole beat an expected failure naming WP-21 and WP-22; B3's text and the docs say "the background's own share" | own share at most (4, 4) a beat with 20 landings and 20 queued operations; XFAIL: the whole beat (9, 9) in 1 of 60 beats |
| 7 | a stale pending move re-takes a released woman (SHOULD) | yes: `p16_pen_move.py` "stage held, held at h1:bx_press:801" | db39e3a: a move is dropped (its reservation lifted) in `moves()` and at its landing when she is loose or no longer in the place it was planned from (`_stale`: `m["from"]` against her device or pen now); no pending move is planned for a loose woman out of the world ("loose" - out of the world as in it she is the Keepers' to catch; v1's order path untouched) | B4p: released -> still loose, the move dropped; put elsewhere by another hand -> dropped; `move()` refuses "loose" - both FAIL on the old code, ok after; `p16` now "stage loose, held at None, pending False"; mutants R2, R3 caught |

The verifier's notes: `work_one`'s docstring now states the real step rule (the nearest whole number of 20 s steps,
at most 3); the EQ docstring says the player stays away in every run (EQ compares the beats; the near tier's gallery
and the ambient/social switches are WP-24's, the world B-EQ WP-30's); the far beat's mean on the stand-in (3.98-4.2 ms)
is unchanged and settle-dominated (deviation 8). B2 along the day was not added (optional in the verdict): its
end-of-day check stands.

### Deviations the repair adds

12. **The remote tier beats at the far cadence** (`EVERY` = 1 / 20 / 20 clock s; `EVERY_DESIGN` keeps ECONOMY 9.1's
    1 / 20 / 120): at 120 s today's economy makes a remote hive another hive and breaks D3's 1 gh (above), and the
    causes are in economy.py/beat2.py (not my files). The remote tier keeps its switches (ambient off, social off) and
    its I/O budget; beat2's Cantor then decides every 40 s there (`CANTOR_AT`), and `io_moves` is 6 remote. Cost (B6,
    the 267-device stand-in): a 20 s beat 4.1 ms mean / 5.2 max = 10.2 ms of CPU a game hour against 2.7 ms at 120 s
    (on real large v2 hives the far beat was 2.4-2.7 ms) - at 1x about 0.2 ms of CPU a real second a remote hive. One
    constant returns it once WP-05/closer's fix turns the four 120 s / one-day expected failures into XPASS.
13. **No pending move for a loose woman out of the world, and stale moves dropped** (finding 7).
14. **Expected failures** (`expect()`): printed XFAIL with their numbers and owner, listed at the end, never failing the
    suite (the owner cannot edit this file); XPASS once they hold - the owner's closer turns them into checks.

### For the coordinator (routing)

* **WP-05/closer - blocking for ECONOMY 9.1's 120 s remote beat and for one-day steps past the care reserve**: (a) the
  settle runs on the devices' state left by the previous beat (2.4 gh of lag at 120 s): settle on the beat being
  settled (generation and occupancy over it), or run the cursor before the settle on long beats; (b) RELEASE lets go of
  one device a beat and FAILED frees the care kinds on the next dark beat: make them time-based (by when within the
  beat the bank crossed / the reserve ran out, the places worked to that time as background's landings are); (c)
  `dark_moves` keeps a device-held woman "until one frees" even after the reserve is spent: after the reserve no woman
  stays in an unpowered care device on a FAILED deck; (d) `DARK_GRACE_H` (0.25 gh) and `TRUNK_BACK_H` (1 gh) are finer
  than a 120 s beat: evaluate them in closed form within the beat. Re-verify with `test_hollow_background.py`: EQ along
  the day, B-EQ and D6's two past-the-reserve lines at 120 s / one-day turn XPASS; then `EVERY["remote"] =
  EVERY_DESIGN["remote"]` and the XFAILs become checks.
* **WP-21** (add to its plan section): route the kinds' bg record I/O through `background.io` (memory's and echo's
  `_finish_record`, the Maw's intake, the skin vat's finish). **WP-22** (add to its section): out-of-world moves through
  `background.move` within `background.io_moves`. Then B3's whole-beat line turns XPASS.
* **WP-23**: the order side of finding 7 - an order for a woman let go after it was given (v1's `_bg_orders` carries it
  out); `adopt()` leaves orders for loose women to it.
* **WP-30**: beat v2 hives by `background.due()` (20 s far and remote); a hive caught up after a long gap should be
  beaten at the live cadence where the cost allows - one-day steps lose the ledger's per-beat care rules until
  WP-05/closer's fix.

### Acceptance after the repair (every command through hrun; logs in `runs/wp17/logs/`)

| command | rc | result |
|---|---|---|
| `hrun wp17 light 120 tests/test_hollow_background.py` (final, 57cc4f3) | 0 | ALL OK - 60 checks, 5 expected failures (owners named), 16.2 s (< 20 s); B6 near 2.38 / 3.48 ms CPU, far 4.20 / 5.36, the remote tier as run 4.50 / 5.74 (11.3 ms a game hour), the 120 s beat timed beside it, three hives near 2.61 / 4.83, far 5.16 / 8.18 |
| `hrun wp17 light 300 tests/test_hollow_economy.py` / `tests/hivetwin.py --self-test` / `tests/test_hollow_words.py` / `tests/test_hollow_registry.py` / `tests/test_hollow_lines.py` / `tests/test_hollow_safety.py --unit` | 0 | 112 / 11 / 19 / 340 / 50 / 100 ok, no FAIL |
| the suite and the economy suite on a scratch export of `git merge-tree factory fp/wp17` (factory 78fba66, at 4ac484a) | 0 | ALL OK (57 checks, 5 XFAIL, 15 s; the economy suite ok); the merge is clean |
| `owncheck.py --base 818aa45 --head fp/wp17 --allow runs/wp17/allow.txt` | 0 | CLEAN (2 files); no `.pyc`; worktree clean |
| `hrun wp17 heavy 2400 runs/wp17/mutate_r.py <wt> out/wp17/mut_r` | 0 | 36 of 39 caught on the final code - run 1 (`mutations_r_run1.txt`, 39 mutants on 4ac484a) 33; run 2 (`mutations_r_run2.txt`, on 71ec25c) M13, M18 caught; run 3 (`mutations_r_run3.txt`, on cb96199) V22 caught. Not caught: V20 and V24 (redundant double guards: `_landing`'s `_refuse` drops the same move one step later) and V32 (equivalent: a move not yet due never reaches her ETA) - the three the verifier called redundant or equivalent (V22, the fourth, is not: the Maw is a passage outside RECOVERY). Two runs saw B6's three-hive CPU timing fail on the loaded heavy lane for mutants its beats never reach (V20, V22): 57cc4f3 freezes the earlier sections' heap while B6 times beats; an A/B in the same conditions times the builder's and the repaired code alike |
| the verifier's probes `p1`, `p14`, `p16` on the repaired code | 0 | exact; no error, the queue ran; the released woman stays loose |

### Repair log, continued

* 05:31-05:37 mutation runs 2 and 3 (above); cb96199 (V22's check), 57cc4f3 (B6's quiet heap).
* 05:45 mutation run 4 (a re-confirmation on 57cc4f3) never got a heavy lane (both held by other agents' suites) and was stopped; runs 1-3 stand.
* 05:39 final acceptance on 57cc4f3: the suite ALL OK (60 checks, 5 XFAIL, 16.2 s); owncheck CLEAN; every commit
  signed; worktree clean. `doc_delta.md` rewritten for the repaired package (the builder's kept as
  `doc_delta_builder.md`). `repair_report.json` written.
