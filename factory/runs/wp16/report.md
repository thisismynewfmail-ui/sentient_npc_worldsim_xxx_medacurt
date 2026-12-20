# WP-16 Growth, repair and decline (ECON, I-C) - builder's report

Branch `fp/wp16` (worktree `.claude/worktrees/fp-wp16`), base `380301b` (the factory tip at the restart, Dec 19).
Restarted fresh after the owner's pause (the first builder committed nothing). Files: `sentient/hollow/growth.py`
(WP-05's stub, filled) and `tests/test_hollow_growth.py` (new) - nothing else (owncheck CLEAN, 2 files).

**Repaired after the verification (verdict FAIL at e009e9d, 7 findings): section 8.** Head now e0358b9; the dormancy
of sections 2-3 below is superseded by the failing hive of 8.1 (finding 1).

## 0. Work list and state

| step | state |
|---|---|
| read plan/design/integration/audit/merged code (WP-05, WP-14, WP-15, WP-17, WP-13+20) | done |
| growth.py: wear, faults, broken, repair, regrowth (ECONOMY 3.1) | done (ed8da12, f8f8492, 05f04f3) |
| growth.py: growth into alcoves, buds, hollow_grow (ECONOMY 3.2, P-1, N-17, G-19, 3.5) | done |
| growth.py: upgrades, decline, dormancy, walls (3.3, 3.4, G-19) | done |
| tests/test_hollow_growth.py: stand-ins U1-U11 (< 5 s) + world W1-W5 (~15 s) | done (05f04f3, 7e8228b, e009e9d) |
| acceptance + touched suites via hrun, mutations (12/12 red), owncheck, doc_delta, builder_report.json | done |
| repair of the verifier's 7 findings (failing hive, stands, cap, contention, payment, log, W2 seed) + W6 world test | done (section 8) |

Commits (all signed `gpgsig`, both attribution lines; `git merge-tree --write-tree factory HEAD` clean):

| sha | subject |
|---|---|
| ed8da12 | growth.py: wear, faults, repair, breaking, regrowth, growth into alcoves, upgrades, walls, decline and dormancy |
| f8f8492 | growth.py: devices in round-robin slices on their own clocks, needs sampled only while a plan could follow |
| 05f04f3 | test_hollow_growth.py: the stand-in sections U1-U11; growth.py: exact work seconds, finer wear, junk entries |
| 7e8228b | test_hollow_growth.py: the world sections W1-W5 (one medium harvest hive, ~15 s) |
| 8c8db05 | growth.py: the module docstring follows the slices and the queue's work seconds; long lines wrapped |
| e009e9d | test_hollow_growth.py U10: a record that never had a crew stays alive empty and idle too |

## 1. Commands and results (all `hrun wp16 ...` from the worktree root; logs in `runs/wp16/logs/`)

| command | result |
|---|---|
| `hrun wp16 heavy 900 tests/test_hollow_growth.py` | ALL OK, 97 checks, 17 s (`065749_15540`; stand-ins 2.2 s); final run at e009e9d below |
| `hrun wp16 light 300 tests/test_hollow_growth.py --unit` | ALL OK, 71 checks, 1.5-2.2 s (`070046_17268`) |
| `hrun wp16 heavy 900 tests/test_hollow_growth.py --world` | ALL OK, 15-17 s (`065726_15390`) |
| `hrun wp16 light 600 tests/test_hollow_background.py` | ok, 17 s (`070156_17941`): B6 near 2.60 ms mean / 5.88 max, far 5.23 / 7.14, three hives near 2.63 / 6.92. Base 380301b (exported to scratch): near 2.51 / 4.58, far 5.03 / 7.06 (`064318_10069`) |
| `hrun wp16 light 300 tests/test_hollow_economy.py` | ok (`070114_17496`) |
| `hrun wp16 light 300 tests/test_hollow_logistics.py` | ok (`070116_17533`) |
| `hrun wp16 light 300 tests/hivetwin.py --self-test` | ok (`070116_17556`) |
| `hrun wp16 light 300 tests/test_hollow_registry.py` | ok (`070118_17579`) |
| `hrun wp16 light 300 tests/test_hollow_words.py` | ok - no `caul`, no forbidden word in growth.py or the suite (`070120_17631`) |
| `hrun wp16 light 300 tests/test_hive_v1_pin.py` | ok (`070125_17667`) |
| `hrun wp16 light 300 tests/test_hollow_cantor2.py` | ok (`070127_17707`) |
| `hrun wp16 light 600 tools/hollow_economy.py --size small --doctrine labor --days 3 --seed 3 --out .../out/wp16/eco` (steady, decline) | rc 0 (`070129_17733`, `070130_17756`); the steady run's totals equal the base's exactly (`070147_17830`; H2's gel spill note is the base's too) |
| `hrun wp16 heavy 1800 tests/test_hollow_plan_msg.py` | 1 FAIL: the known intermittent `sec_place` stamp-queue check (`070213_18054`, see 5) - WP-14's suite, nothing of growth.py in its path |
| `owncheck.py --repo <wt> --base 380301b --head fp/wp16 --allow runs/wp16/allow.txt` | CLEAN (2 files) |

Only beat2 imports growth.py (and beat2 is driven today by the stand-in suites and the harness tool; the manager runs
v1's beat for every hive until WP-30 wires beat2), so no world suite reaches the new code except this package's own.

**The cost** (B6's budget, measured on the large stand-in hive of test_hollow_background, 267 devices, 110 women):
growth.step 0.04 ms a near beat (1 s), 0.41 ms a far beat (20 s) mean, 2.1 ms max (a needs sample, ~1.5 ms, every 3
game hours and only while a plan could follow). The first version looked at every device every beat and sampled the
needs every game hour: 0.65 ms near, 1.1 ms far - B6 went red (near 3.16 > 3 ms); f8f8492 fixed it.

## 2. What was built (by the plan's "Implements" line)

* **ECONOMY 3.1 - wear, faults, broken, repair, regrowth.** Wear (0.3 + 0.7 activity) x (1 + 0.5 (1 - rhythm)) /
  (12 x 24) a game hour, x2 on a deck dark a game day (3.4). A beat looks at a round-robin slice of the devices
  (ceil(N dtc / 20 s), all of them at dtc >= 20 s: as background.cursor slices them), each over its own time since
  growth last looked at it (`dev["gt"]`), and the events in that time - a fault at the exact crossing of wear 1 or a
  design's flaw, an unseen repair UNSEEN_H after the fault, a break 2 game days after it, an unseen regrowth start and
  its end - in time order across the hive (one heap), so materials go to whichever chore came due first whatever the
  beat's length. A fault: `dev["fault"]`, `fault_t`, `st.fault` on the tile (devices.state publishes it), the repair
  chore open (`dev["ch_t"]`), economy.mult's x0.5. Repair: clot-silk 1 + plates 1 (+ a gem: dynamo, galvanic,
  ignition, vigil, orrery; + neural silk: ganglion, lattice, mindseye, mirrorhands, memory, vigil), all at once
  through logistics.take (the vault mirror and the stones' mix follow). Break: off, `st.broken`, its women placed at
  once (out of the world `put_record` into a free place of her kind - a store - recovery if failing - else a pen; in
  the world `release(n, "gone")` + an order prio 3 why "broken"). Regrowth: bloom 1 + clot-silk 2, `st.gr` 0 -> 1 over
  half a game day, then new (on, wear 0, up 0, no flaw or jam, st from the kind's st0, `dev["t"]`), the anchor put back
  through `manager.place_blocks` (block and meta from the plan spec's first part; tile None, so a present block is
  never rewritten and the devices push the tile), `index_hive`, the `hollow_grow` effect. v1 hives: never touched.
* **ECONOMY 3.2 - growth into reserved alcoves.** The bottleneck's memory: economy.needs folded into an exponential
  mean (tau 1.5 game days ~ a 3-day window), sampled every 3 game hours while a plan could follow. The daily plan
  (`growth.plan`, from step on its own day clock): the best (alcove, kind) by the mean remembered need of what the kind
  makes (a deck's own heat/nerve/calm at the alcove's deck), x1.5 for the doctrine's wants; live kinds only
  (`kindspec.live`, plan 0.4) that the game has a device and block for; fewer than 2 grown of the kind; under the cap
  `len(hive["grown"])` 4/6/8 (N-17); at most 2 queued; a design names any growable kind, the hive's own plan only
  built kinds; no plan it cannot hold the materials of (each stock's cap >= the cost) - a "wait" in the plan's summary.
  The queue entry `{slot, kind, t, paid, paid_t, t0, w_s, gr, gr_t, by, design, flaw}` - `slot` and `gr` the shape
  manager.plan_msg's buds and send_bud read (WP-14's assumption kept; U6 checks plan_msg reads it). Paid all at once
  (3 bloom, 6 plates, 2 silk, a gem or geode, a design - 9 plates and 3 silk without one); the grow chore (unseen: the
  hive's Wright 4 gh after payment); a game day of work (`w_s` clock seconds, exact sums) while the hive has a Wright;
  `H.send_bud(hive, slot, gr)` every beat (send_bud keeps one message a 0.05 step); at the end - once nobody stands in
  the parts' cells - `H.grow_device(hive, slot, kind, by)`, the device dated at the moment the work was done and worn
  from then, a spoiled design's flaw on it, the `hollow_grow` effect `{t: 'fx', kind: 'hollow_grow', pos, k, dev,
  regrow}` within 128 m, the log line. Integration 3.5's `hollow_grow` is emitted here (grow_device does not).
* **ECONOMY 3.3 - upgrades.** When the bottleneck's kind cannot grow and a design waits, its busiest device (output
  count, then places held) is queued for an upgrade; unseen 2 gh later a design + a plate: `dev["up"]` + 1 (max 2). A
  spoiled design (`eco["growth"]["flaws"]`, which the Lathe appends) leaves `dev["flaw"] = {t: built + U(2, 5) days,
  by}`; the flaw surfaces as a fault at its time and `hive["notes"][by]["flaw"]` counts it (5.11).
* **ECONOMY 3.4 - decline and dormancy.** Dark decks wear x2; faults halve then break; the flags `hungry` (captives
  < 10 % of capacity 3 game days), `stumble` (a Heart empty a game day), `leaderless` (no Cantor, no Keeper) for the
  modules that act on them; dormancy on no units (an hour after the crew was last seen alive) or no captives and nothing
  at work 3 game days - both only once a crew was seen. `_go_dormant` first lets go and frees every captive (device in
  and out of the world, display stand, pen, loose: `release`/`release_record` "gone", the stand's own release, then
  `H.escaped(nid, hive, why="dormant")`), then `hive["dead"]`, devices off, `H.broadcast_hives()` (the marker greyed).
* **G-19 - walls.** `growth.on_block_broken(H, x, y, z, bid, meta, tile, cause, hive=None)` remembers a broken hive
  block (`B.HOLLOW_BLOCKS`, not a device anchor, not a `("hollow", ...)` edit; a seal-door's two halves) in
  `eco["growth"]["walls"]` (64 at most); unseen 2 gh later a plate, `place_blocks` with a Wright's cause, never onto a
  person, dropped if its loaded cell holds another solid block; `route.doors_changed` after a door. `wall()` is the
  chore's effect. The manager's call is WP-30's (doc_delta 3).
* **Audit A5.** Every name, comment and log line: "a chitin burl starts to thicken over an alcove ...", "the husk over
  an alcove ... cracked open on a new ...", "... has regrown: its husk cracked open"; no caul, membrane, pod or birth
  word (the words suite and U7's log check).
* **For WP-23**: `growth.CHORES` (repair, regrow, grow, wall, apply as ECONOMY 6.1 ChoreSpecs, their `when` clauses
  compile in the registry DSL) and `growth.needs_of(job, dev)`; the effects `repair`, `regrow_start`, `grow_start`,
  `wall`, `upgrade` return True only when they did something.

## 3. Deviations from the plan and the designs, with reasons

1. **Chores near the player wait for the world's Wrights (WP-23).** growth.step does only the unseen path (ECONOMY
   6.1's rule: > 80 m or another deck, a Wright in the hive), as the v1 kinds do (dev_cocoon/dev_frame `unseen`). Until
   WP-23's chore index drives HollowTend to `growth.repair` etc., a fault or a broken device in the player's sight waits
   (a fault left 2 days breaks). Doing them in plain view with nobody at the machine would fake the work.
2. **Unseen delays from R6** (repair 1 gh, regrow 2 gh, grow 4 gh, apply 2 gh; G-19 wall 2 gh) - ECONOMY 3.1's "0.2 gh
   unseen" for the repair is read as superseded by R6's chore table.
3. **"While a Wright is assigned"**: once the grow chore started a growth, its work runs while the hive has any Wright
   (ECONOMY 3.2's unseen clause); a hive without Wrights stalls its growths (no Wrights: no repairs either).
4. **The queue's shape**: `slot`/`gr` (WP-14's reader) for ECONOMY's `alc`/`prog`; `w_s` keeps the work in clock seconds
   (gr rounded every beat drifted: 0.24 s over 600 beats). No change to WP-14's end - nothing for WP-25 to follow.
5. **The plan is growth.step's daily call** (ECONOMY says the Cantor's); WP-22 may call `growth.plan` instead.
6. **No growth in today's hives**: a growth's 3 bloom exceed the bloom cap (2) until the Root Bloom (D4) stores more;
   the plan then says "wait" rather than queueing what can never be paid (it would also have raised economy._targets'
   bloom/plates/designs targets in every hive). The world sections queue growths directly; U6/U7 add a stand-in store.
7. **The bottleneck's memory**: an exponential mean (tau 1.5 days) sampled every 3 gh, only while a plan could follow,
   rather than "the mean over the beats of 3 game days" - economy.needs costs ~1.5 ms on a large hive (B6).
8. **Dormancy guards**: the no-units rule after an hour (a crew counted dead in one beat should not silence a hive on a
   transient), and neither rule for a record that never had a crew - every stand-in hive of the other suites has no
   units and would otherwise fall silent (and stop) after 3 idle days.
9. **A break places its women** (her kind, a store, recovery, a pen; in the world a Keeper's order) where v1 only let
   go "gone" - the v1 Cantor never re-places a loose woman out of the world (she would stay unattended).
10. **Regrowth makes the device new**: up 0, jam and flaw gone, the kind's st0 (ECONOMY: "at 1 the device is new").
11. **Dark decks' x2 wear** applies to a whole beat once economy's `dark_t` passed 24 gh at that beat (a beat-sized
    approximation; dark_t itself is the settle's).
12. **`hollow_grow`'s grown kind is `k`** (the message's `kind` is the effect's name), with `dev` and `regrow`.

## 4. Mutations (scratch trees `out/wp16/mut/<name>` = HEAD with one rule removed; never the worktree)

All 12 go red on `test_hollow_growth.py --unit` (`out/wp16/mut/mutate.py`):

| mutation | red checks |
|---|---|
| M1 grow non-live kinds | U6 "the same alcoves with their kinds not live: nothing planned" |
| M2 no placing at a break | U4 x4 (placed in another frame, recovery, pen, the world's order) |
| M3 dormancy without freeing | U10 x2 (women freed; no captive left) |
| M4 unseen rule off (repairs in sight) | U3 "never in the player's sight" |
| M5 nobody-in-the-way off | U7 (slot), U9 (wall cell) |
| M6 the cap off | U6 the cap |
| M7 fault at the beat's end, not the crossing | U1 closed form, U2 the moment |
| M8 unseen hand without a Wright | U2/U3 x6 |
| M9 materials always affordable | U1 closed form, U3 x3 |
| M10 idle dormancy without the crew gate | U10 never-a-crew (added in e009e9d after it first survived) |
| M11 dark wear x1 | U1 dark deck |
| M12 slices 4x smaller | U1 slices, U3 |

## 5. Notes for the verifier and the coordinator

* **Known red, not WP-16's**: test_hollow_plan_msg.py's `sec_place` stamp-queue check (the coordinator's list:
  intermittent, under WP-14's post-merge fix) failed once here (`070213_18054`: "the hive's block at [1285, 58, 1534]
  is there (476; before: 2)" - the cell it picked holds a device anchor). growth.py is not in that suite's path; the
  base comparison is in section 6 below.
* **Block writes**: no lost or doubled write seen - W1 (a loaded chunk: one tracked write per part with a Wright's
  cause), W2 (a saved chunk: queued in `hive["edits"]`, made at the load, nothing left), W3 (a regrown anchor), W4 (a
  wall) all exact, every run.
* **For econz / the economy closer** (economy.py is not WP-16's): (a) economy.mult applies the fault's x0.5 inside the
  0.6..1.4 clamp - a fault takes a device to 60 % at most, not half (U2 checks the clamp as coded); (b) the upgrade
  factor applies only where a row's `mult` names `upgrade` - no v1 row does, so an upgrade changes no v1 output yet
  (U8 checks x1.2 with a row that names it); (c) `ensure` still writes `eco["growth"]["grown"]` (N-17 retired it).
* **Wiring for later packages** (doc_delta 3): WP-30 hands broken v2 hive blocks to `growth.on_block_broken`; WP-23
  takes `growth.CHORES` and leaves their unseen fallback to growth.step; WP-22 reads the decline flags; D4's Root Bloom
  stores bloom 3 (growth becomes possible); D6's Lathe appends spoiled designs to `eco["growth"]["flaws"]`.
* **What to look at first**: `_devices_step` / `_next` / `_apply` (the event queue and the slices), `_rehome`,
  `_go_dormant`, `plan` / `_plannable`, `_queue_step` / `_grow_now`, `_renew` / `_anchor`, `on_block_broken` / `_mend`.
* Emergence: every repair, break, regrowth and growth has a visible cause and its chain (wear from use and rhythm, a
  dark deck's damp, a designer's spoiled design, missing clot-silk, a dead crew); nothing is teleported - a woman leaves
  a broken machine by release and a Keeper's lead or a recorded placement; a device appears only through the husk's
  day of work and the plan's own blocks.

## 6. Base comparison for the plan_msg red

`hrun wp16 heavy 1800 tests/test_hollow_plan_msg.py` from the base tree (`git archive 380301b` in
`out/wp16/base`): the same single FAIL, the same values - "place_blocks into a loaded chunk still waiting for its stamp
((80, 95), queued True): ... the hive's block at [1285, 58, 1534] is there (476; before: 2)" (`070630_19613`) - so it is
WP-14's check (its cell choice lands on a device anchor), deterministic on this machine today rather than intermittent;
the WP-14 post-merge fix (sec_place cell choice) is the coordinator's. The branch's own run: `070213_18054`.

## 7. Final runs at e009e9d

* `hrun wp16 heavy 900 tests/test_hollow_growth.py`: ALL OK, 97 checks, 17 s of test (`070308_18377`; the stand-in
  sections 1.41 s; the lane wait made the wrapper's total 165 s).
* `hrun wp16 light 600 tests/test_hollow_background.py`: ok (`070156_17941`, numbers in section 1).
* owncheck CLEAN (2 files); 6 commits, every one signed with both attribution lines; merge-tree with factory clean;
  the worktree clean (no `.pyc`, nothing untracked).

## 8. Repair after the verification (verdict FAIL at e009e9d, 7 findings)

Repair commits on `fp/wp16` (each signed `gpgsig`, both attribution lines), on top of e009e9d:

| sha | subject |
|---|---|
| 76ba54e | growth.py: a hive whose crew dies fails before it falls silent - it lets go of every woman, its seal-doors fall, each walks out (findings 1-5; U10 rewritten for the failing hive in the same commit) |
| 443380b | test_hollow_growth.py: the per-kind cap counts queued growths (U6), scarce clot-silk goes to the repair due first (U1), a late payment is stamped at the beat's end (U7) |
| b484f9b | growth.py: the module docstring follows the failing hive, the event queue and the late payment; view leaves the failing hive's records out |
| 00fec95 | growth.py: a woman standing in a failing hive's open pen runs for the gate; walked out, she stands where a body can |
| ec21051 | test_hollow_growth.py: W6, a failing hive in the world walks its women out; W2 holds on any world seed |
| 6a29a59 | test_hollow_growth.py W6: before the gate, where a woman walked out of the world is set down, a body can stand |
| 34f6376 | growth.py: a failing hive drops its Keepers' orders and lets go again anyone put back in its holds out of the world |
| 59f594c | test_hollow_growth.py U10: the Keepers' orders dropped; one put back in a device out of the world let go again |
| e0358b9 | test_hollow_growth.py W6: the walk-out bound 420 clock s, from 06:00 so all of it is by day |

### 8.1 Each finding: confirmed? fixed how? proved how?

1. **Boundary - dormancy left freed women locked in, unfed, without a route.** CONFIRMED (code: `_go_dormant` called
   `H.escaped` in place and touched no door; `route.LegWalk._leg_hive` skips dead hives; the verifier's world log
   `wp16-v/logs/083011_19998` on e009e9d, the same code; its probe was not re-run here because hrun queued it until
   after growth.py had changed). FIX (the verifier's second option, kept inside growth.py): with women in it the
   hive **fails** instead of dying (`_fail`, `dec["failing"]`): devices off, queue and upgrades dropped, every woman
   let go (`_let_go_all`: device `release(_record)` "power", stand `s.displays.release(_record)` "gone", cord
   `tether_off` "holder_dead", crown `crown_off(_record)` "power", pen `_unpen` - out of the world she is set at the
   pen's outside), every seal-door cell (gate, pens, halls; both halves) in a loaded chunk **removed** through
   `manager.place_blocks` with the hive's own cause (a tracked write: the chunk is saved without it; a chunk loaded
   later loses its doors at the next beat), their states slack + fell, `route.doors_changed`. The hive stays alive and
   the women stay its loose captives, so route.py's graph and the captive mind's HollowEscape keep serving them - no
   other package's file needed. Each beat (`_failing_step`): in the world a woman is free (`H.escaped` "dormant") once
   out of its walls (`H.inside` pad 3; nobody is left to bring her back, so 140 m is not the measure); one standing in
   a pen whose door fell is started for the gate (`_from_pen`, the captive mind's own HollowEscape, at most every
   30 s - see 8.3); out of the world she walks out (`route.route_time` with a keyed captive's legs, else 1.5x the way
   with climbs x3) and is set down before the gate where a body can stand (`_out_spot`), then freed. The old (v1)
   beat still runs for a hive that is not dead - its background carries out the Keepers' orders out of the world
   (put_record, a free woman's stale order too) and its Cantor still staffs the devices with no crew - so the failing
   hive drops `hive["orders"]` at the fall and every beat, and its beat lets go again anyone the index shows held out
   of the world (`_held_again`). Only when no living woman is left does it fall silent (`_silent`: dead, devices off,
   marker greyed). A unit alive again makes it
   stir (`_stir`: the fallen doors become walls to mend). PROOF: U10 (stand-ins) and W6 (the world) - see 8.2; the
   world runs that failed on the way are in 8.4.
2. **Boundary - a woman on a gallery stand was never let down (`H.s.display`).** CONFIRMED (the verifier's
   `verify/probe_dormant_stand.py` re-run here before the fix: `093216_22549`, still on the stand after dormancy, taken
   gone). FIX: `getattr(H.s, "displays", None)` and its `release`/`release_record` before anything else; cords and
   crowns through holds.tether_off / crown_off(_record). PROOF: U10 "stands [('stood', 'gone')]", a crown off; W6 "the
   stand False"; mutations R1_display and R11_crown red.
3. **Bug - CAP_GROW ignored queued growths.** CONFIRMED (`verify/probe_caps_slices.py` P1, `093202_22445`: 3 looms).
   FIX: `_grown_of` counts the queue's entries of the kind. PROOF: U6 "one loom grown and one queued: the next is no
   loom" (red before: plans ['loom', 'loom', None]); mutation R6 red.
4. **Minor - scarce materials by slice order; a payment backdated to the beat's start.** CONFIRMED (same probe P2: 2 of
   15 scenarios differ; P3: paid_t 5600, the beat's start). FIX: every event-bearing device (fault, broken, flaw,
   regrowth; `g["ev"]`) is looked at every beat in the one time-ordered queue (heap keyed (time, device id)); only the
   quiet wear path is sliced; a payment found short at an earlier look (`e["short"]`) is stamped at the end of the beat
   its materials came in. PROOF: U1 contention (one clot-silk, two repairs due seconds apart, 9 beat schedules: the one
   due first is mended every time), U7 (short then paid at the beat's end, 6200); mutations R7, R8 red.
5. **Minor - every release reported as an escape (log, alarm +0.2, stats.lost).** CONFIRMED by reading e009e9d's
   `_go_dormant`: `H.escaped` for each woman at the moment of dormancy, and escaped logs "<name> got away from <hive>.",
   adds 0.2 to the alarm and 1 to stats.lost - the verifier's stand-in numbers (3 lines, alarm 0.6, lost 3) follow. FIX: the release logs the true cause once ("<hive> falters:
   its crew is dead, its machines go still and let go of everyone they held, and its seal-doors sag and fall from their
   frames."); "got away" (H.escaped's line) is logged once per woman when she really is out of it; a failing hive's
   alarm is put back to 0 every beat (nobody is left to be alarmed); stats.lost counts women lost to the hive - true
   now. PROOF: U10 "no escape told and no alarm yet" then "10 lost, 10 lines, no alarm"; W6 "got away once each (21 of
   21), after the failing was told"; mutation R9 red.
6. **Minor, cross-package - economy.mult's fault x0.5 inside the 0.6..1.4 clamp.** CONFIRMED (factory and fp/econz
   economy.py both clamp after the fault factor). NOT FIXED HERE: economy.py is not WP-16's file; U2 keeps asserting
   the clamp as coded; noted for econz / the closer (doc_delta 3, section 5 above).
7. **Minor - W2 depended on the world seed.** CONFIRMED (the verifier's `083942_24935`, seed 31337: the second slot's
   chunk not saved-and-unloaded). FIX: the player stands over the second slot while its chunk loads (`above(X, wa)`
   before `load_round`), so the ticks waiting for the stamper never drop it. PROOF: `--world 31337` - see 8.2.

### 8.2 Runs after the repair (all `hrun wp16 ...` from the worktree root; logs in `runs/wp16/logs/`)

| command | result |
|---|---|
| `hrun wp16 heavy 1800 tests/test_hollow_growth.py` at e0358b9 | **ALL OK**, 114 checks, 112 s of test (`113422_20682`): stand-ins 1.77 s; W1-W5 as before; W6: 21 women, 0 of 88 door cells standing, the pen / deck-3 / stand women free at 58 / 155 / 98 s, 21 of 21 free (all "dormant") within 420 s, nobody dead, none left in a pen, silent after the last, 21 "got away" lines after "falters" |
| `hrun wp16 heavy 1500 tests/test_hollow_growth.py --world 31337` at 6a29a59 | **ALL OK** (`111419_10018`): W2 "the slot's chunk (70, 118) saved and not loaded" - the chunk that failed for the verifier (finding 7); W6 with 26 women, all free (pen 139 s, deck 3 98 s, stand 36 s) |
| `hrun wp16 heavy 1500 tests/test_hollow_growth.py --world` at the working tree of 00fec95 | ALL OK (`111019_7358`): the first run with the open-pen rule - all 21 walk out on their own feet |
| `hrun wp16 light 300 tests/test_hollow_growth.py --unit` at e0358b9's growth.py | ALL OK, 79 checks, 2 s (`113248_20105`) |
| `hrun wp16 light 600 tests/test_hollow_background.py` at e0358b9 | ok (`113918_22784`); B6 base vs branch alternated at 00fec95: base `110437_4462`, `110516_5052`, branch `110457_4738`, `110536_5215` - all within budget (one earlier branch red under load, `110401_3816`, see 8.6) |
| `hrun wp16 light 600` test_hollow_economy / logistics / registry / words / hive_v1_pin / cantor2, `hivetwin.py --self-test` at e0358b9 | ok (`113904_22550`, `113906_22603`, `113907_22627`, `113909_22695` - no caul, no forbidden word in the new lines -, `113914_22719`, `113916_22748`, `113940_22959`) |
| `owncheck.py --repo <wt> --base 380301b --head fp/wp16 --allow runs/wp16/allow.txt` | CLEAN (2 files) |
| `git merge-tree --write-tree factory HEAD` (factory now 1a6ce4f) | clean; every commit 380301b..HEAD signed (`gpgsig`), both attribution lines; the worktree clean |
| the verifier's probes before the fix | `093202_22445` (probe_caps_slices: P1 3 looms, P2 2 of 15 differ, P3 paid_t 5600), `093216_22549` (probe_dormant_stand: still on the stand) |

Known reds that are not WP-16's were not re-run (no suite of theirs imports growth.py's new code: only beat2 imports
growth, and the manager still runs v1's beat for every hive).

### 8.3 New deviations (with reasons)

1. **A failing hive between the crew's death and silence** (alive, crewless, `dec["failing"]`): the verifier's second
   option. Dying at once would need route.py (dead hives skipped), the captive mind (`_candidates` returns on a dead
   hive) and the stamper (doors stamped into never-saved chunks) changed - other packages' files. Alive, every one of
   them keeps serving the women.
2. **Seal-doors removed, not unlocked**: the captive mind's `HollowEscape._door`/`_sealed` count any seal-door block
   standing at the gate as sealed, unlocked or not (WP-24's file), so an unlocked door would still stop her. Removal is
   a tracked write by the hive's own cause (saved with the chunk); on a stir the fallen doors become walls its Wrights
   mend (G-19).
3. **Free out of its walls** (H.inside pad 3), not at ESCAPED_R 140 m: no one of the hive is left to take her back.
4. **Out of the world, walked out** on her legs' time, then set down before the gate on standable ground and freed -
   no teleport in sight of the player (ECONOMY 9.4's way of walking anyone out of the world).
5. **An open pen starts her for the gate** (`_from_pen`): the captive mind reads a woman standing in a pen's cells as
   penned (`pen_at` by position) and offers no way out of a pen (a living hive's pens never stand open); in W6 three
   women grieved for the whole 300 s in a deck-1 pen whose door had fallen (`105029_27801`). growth now starts such a
   woman with the captive mind's own HollowEscape when - and only when - her pen's door is gone, at most every 30 s,
   never while she is already on her way. The mind should read the fallen door itself (WP-24, doc_delta 3); this nudge
   can go then.
6. **W6 runs by day with the night's creatures sent off, the player before the gate**: at night a night stalker in
   the courtyard frightened women (fleeing, cowering) and in one run killed one (`102545_8456`: n1446 dead, by the
   world's creature - not by anything of the hive); at night the minds also curl up till morning. The section is about
   the hive's rules, so it runs from 06:00 (night is 18:15-05:45 on this clock) with transient hostile creatures gone.
   A woman still in it after W6_SECS (420 clock s; none in the last runs) is checked for a way out, then set down
   before the gate by the test to prove the silent-after-the-last rule.
7. **The world sections take ~110 s** (budget 240 s, was 60 s): W6 walks 21 women out for real (up to 420 clock s).
8. **The failing hive drops its Keepers' orders and re-checks its holds every beat**: the old beat (v1: its
   background's orders, its Cantor's staffing) still runs for a hive that is not dead and would put women back -
   another package's code; dropping the orders and letting go again is growth's own answer.

### 8.4 The world runs that failed on the way (what each taught)

* `100954_4895`: 4 women counted free by a missing index `taken` - the test's measure was wrong (W6 now counts free
  by leaving the captives, H.escaped's own act). `102545_8456` (diagnostics): one woman dead at night, two hiding or
  fleeing inside. `103424_17757`: four inside - two fleeing/cowering from a night stalker, one hailing the player in the
  courtyard, one hiding; the way-out check was wrong for the courtyard (route.plan_route returns None for two surface
  ends - now the plain search there). `104321_20743`, `104810_26741`: by day no deaths, three women grieving in an open
  pen; the set-down failed (the raw gate spot was not standable - `_out_spot` fixed). `105029_27801`: pass with four
  set down (the three in the pen among them). `111019_7358`: with the open-pen rule all 21 walk out on their own feet.
  `112216_13631` (the full suite at 6a29a59): all 21 freed, then one taken again by a stale Keeper's order out of the
  world - the v1 beat's background (fixed in 34f6376, proved by U10 and R15/R16).

### 8.5 Mutations (scratch trees `out/wp16/rmut/<name>` = HEAD with one rule removed)

Each removes one rule this repair added; the stand-in sections (`--unit`) at the final growth.py, the world sections
(`--world`) for the three rules only the world has (trees from 6a29a59, the rules unchanged since):

| mutation | red | where |
|---|---|---|
| R1_display (the stands' manager read as `s.display`) | 1 | U10 let go (`113439_20922`) |
| R2_unpen (a pen still holds her) | 2 | U10 let go, out of her pen's door (`113440_20955`) |
| R3_silent_early (silent at once, as before) | 9 | U10 (`113442_20986`) |
| R4_walkout (out of the world never walked out) | 4 | U10 (`113444_21019`) |
| R5_within (never free out of the walls) | 3 | U10 (`113446_21047`) |
| R6_cap_queue (CAP_GROW ignores the queue) | 1 | U6 (`113448_21081`) |
| R7_ev (event devices only by their slice) | 1 | U1 contention (`113450_21118`) |
| R8_paid (payment backdated to the beat's start) | 1 | U7 (`113452_21153`) |
| R9_alarm (escaped's alarm kept) | 1 | U10 (`113454_21202`) |
| R10_stir (a crew back does nothing) | 1 | U10 stir (`113456_21254`) |
| R11_crown (a crown left on) | 1 | U10 let go (`113458_21289`) |
| R15_orders (the Keepers' orders kept) | 1 | U10 orders (`113500_21328`) |
| R16_recheck (one put back out of the world stays held) | 1 | U10 orders (`113502_21358`) |
| R12_unseal (no seal-door falls) - world | 4 | W6: 88 of 88 door cells standing, 1 of 21 free, no way out (`112703_16141`) |
| R13_from_pen (an open pen starts nobody) - world | 2 | W6: three women left in open pens (`112820_17195`) |
| R14_out_spot (the raw gate spot) - world | 3 | W6: the set-down spot inside the walls, the hive never silent (`113006_18907`) |

### 8.6 Notes for the verifier and the coordinator (additions)

* **WP-24 (captive_mind.py)**: a pen whose door has fallen should not count as a pen (`_candidates` by `pen_at`);
  `HollowEscape._door`/`_sealed` should read the lock, not just the block. growth works around both (8.3 items 2, 5).
* **WP-02/WP-14 (route.py)**: dead hives are skipped; growth never lets a hive die with a woman in it, but a visitor in
  a dead hive later meets the plain search (it cannot climb the decks).
* **econz / closer (economy.py)**: finding 6, the fault factor inside the clamp.
* **Load-sensitive timings seen today**: B6's 120 s remote beat once 12.96 ms > 12 under load (`110401_3816`); base and
  branch alternated twice right after both pass (base `110437_4462`, `110516_5052`: remote 7.87 / 8.38 ms; branch
  `110457_4738`, `110536_5215`: 8.97 / 8.50 ms). test_hollow_registry's R-11 fixture timing once 1.50 s (`110321_3256`),
  then 0.95 / 1.06 s (`110349_3655`, `110351_3722`).
* **The harness stand-in hive has no Wrights** (the verifier's note): past ~10 game days harness runs show decay with
  no repair - Z1/WP-05 should give it a crew.
