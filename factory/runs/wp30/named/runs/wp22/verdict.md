# WP-22 Cantor v2 (ECON, I-D) - verifier's verdict

**Verdict: FAIL** - 2 boundary, 5 bug, 8 minor findings (below).

The mechanical side is clean. There are 6 commits on `factory` 380301b (still the tip, so the merge is a fast-forward). Every commit carries `gpgsig` and the attribution lines. owncheck is CLEAN (only the 3 allowed files). There is no `.pyc` and the worktree is clean. The v1 Cantor is unchanged: the only edits to the v1 path multiply by 1.0 and pass `random.random` through, and R-11 is identical. Every acceptance suite I reran is green (table at the end).

Those suites still miss real defects in the v2 path, because they test pieces in isolation: the plan without the carry-out, the target without the consumption, one Cantor move but not the next. I wrote 21 probes and they found:

* two content-boundary safeguards that do not hold: F1(6) (fighting the aliens) and D6 (the daily draw budget);
* a way to hold a woman past the end of her session with no limit;
* a Heart that is never refilled in an unwatched hive;
* false heart stops for handovers the Cantor arranged itself;
* WP-17's routed finding ("decisions per unit of time") applied to the missions but not to the berth's per-decision 15 % exit roll, which is the roll the finding named.

Worktree: `/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp22` (detached at 0984b7c; removed at the end).
Probes: `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp22/verify/` (`run_all.sh <worktree>`; output in
`run_all.log`). Logs: `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp22-v/logs/`.

## Findings (most severe first)

### 1. BOUNDARY - F1(6): mending empties the ichor stock, so fighting the aliens leads to more Bellows sessions
* **Where:** `cantor.mend` / `mend_rate` (cantor.py, "the aliens' mending").
* **Problem:** this is audit F1 (MUST), the owner's accepted default.
  * `mend()` draws 10 ml a mend-hour from the ichor stock all the way down to its reserve (0 for ichor), well below the ichor target.
  * It also draws while mending "short" at x1.0, because of the condition `f > MEND_SLOW * 0.6`. ECONOMY 2.3 says a short hive mends at x1.0 *instead of* using ichor. The docstring says "a short hive mends slower, it never takes care's share".
  * So wounds empty the stock, the ichor need rises, and the Bellows' want rises. That is exactly audit F1 chain (d): "Combat raises the need for ichor, which brings more Bellows sessions". The accepted default exists to cut that chain, and keeping the *target* fixed is not enough.
* **Evidence:** P19 (`probe11.py`). The hive starts at its ichor target (100, need 0.000). Six wounded units mend 4 gh each. The stock falls to 0.0 and the Cantor's ichor need goes 0.000 -> 1.000. The builder's F1(6) check measures needs with wounded units but never calls `mend()`, so it says "no combat link to the women" while the link exists.
* **Fix:**
  * Mend at x1.6 only from the surplus above the ichor target, drawing at most `stock - target`.
  * Treat "short" as stock <= target, and draw nothing at x1.0 or x0.5.
  * Add a check: N wounded units mending for hours at the target leave the ichor need and the Bellows' want unchanged, compared with the same hive without wounds.

### 2. BOUNDARY - D6: the daily draw budget is forgotten after her next move (no live kind stamps `med.draw_t`)
* **Where:** `cantor._cand` (the draw clock), `alloc.DRAW_RULE`.
* **Problem:**
  * The gates hold `med.draw_h >= 24`, but no live kind stamps `med.draw_t`. The v1 frame does not either: grep finds no `draw_t` in `devices.py` or `dev_frame.py`.
  * The Cantor's fallback ("the start of the last draw session this Cantor put her in") reads `cs["mv"][nid]`, and every later Cantor move of her overwrites that entry.
  * A realistic chain with today's kinds: the frame draws her, she is moved to a cradle (plasma recovers at -0.031 an hour and is under the frame's 0.12 after about 14 gh), and the frame draws her again inside 24 gh.
  * The report's claim, "the Cantor's record of her last draw session is her draw clock until a device stamps med.draw_t", is false. The D6 chain test passes only because the test stamps `draw_t` itself; `w_draw_clock` checks only the decision straight after the draw move.
* **Evidence:** P7 (`probe2.py`). Drawn at a frame 5 gh ago gives draw clock 4750 and frame fit 0. Moved to rest 4 gh ago gives draw clock None and frame fit 0.396.
* **Fix:**
  * Keep a dedicated per-woman draw record, `cs["draw"][nid]`: the start of the last draw session the Cantor put her in, independent of `mv`, dropped only when she leaves the hive. Read it in `_cand` (taking the later of it and `med.draw_t`).
  * Add a chain test: draw, rest, draw again within 24 gh, refused.
  * Hand-off: WP-21 (dev_frame) should stamp `med.draw_t`, as integration 3.7 says it does.

### 3. BUG - a booked appointment suppresses her exits even when it cannot be carried out, so she is held past the end of her session indefinitely
* **Where:** `alloc.allocate` step 0 (`booked`) and `cantor._plan_after`.
* **Problem:**
  * Any appointment at a priority at or above her exit's skips that exit at step 0, including her own exit rule and "done". This is not limited to the Heart's handover.
  * When step 1 then refuses the appointment (no free place, her gate refuses, `min_h`, the budget), nothing moves her.
  * `cs["after"]` never lapses while she sits at the Consoler.
  * Example: a frantic woman calmed at a Consoler is booked "after" back to her old frame. If its place was taken meanwhile, or her plasma now fails its entry, she stays at the Consoler after its "calmer" exit fires and after its 2 gh cap, at every decision.
  * This is the F3 class (time held after `end_t`, unbounded). The F3 framework bound is WP-21's and is not merged.
* **Evidence:** P1/P1b and P2 (`probe1.py`). Booked back to a full frame: not moved in 10 of 10 decisions (the same woman without the booking goes to the shelf, "calmer"). Booked back to a free frame her plasma refuses: not moved.
* **Fix:**
  * Skip an exit only when the booking is actually carried out. Defer booked women's exits and run them after step 1 for those step 1 did not move.
  * Lapse an `after` plan when its device refuses her: at her session's end, or after N decisions.
  * Test both cases.

### 4. BUG - the next heart is chosen by `heart_ok` alone, but allocate also requires the Heart's own entry: the Heart is blocked in the world and never refilled out of it
* **Where:** `cantor._plan_hearts`, `_heart_pick_ok` and `alloc._appointments`.
* **Problem:**
  * The pool and the kept `next` are filtered by `heart_ok`. `_appointments` also requires the row's entry through `_gate_ok`/`_work_ok`.
  * (a) In the world, a woman who passes `heart_ok` (energy >= 0.6) but not the row (energy > 0.7) stays `next` for ever while another woman passes both. The Heart stays vacant.
  * (b) Out of the world, the row's body clauses are always False (kindspec `_MISSING`). `heart_ok`'s out-of-world branch is never usable, so an unwatched hive's Heart is never refilled. This breaks 9.5, "the same rules watched or not".
  * The builder's own `HEART_ROW` and the 47-kind model's `inmost` both have body clauses, and the D1.1 hand-off asks the real row to carry the full gate.
  * `w_heart` uses women held in the world only.
* **Evidence:**
  * P6 (`probe2.py`): vacant for 6 decisions, `next` stuck on hA (heart_ok True, entry False) while hB passes both.
  * P14 (`probe7.py`): vacant Heart, the only woman out of the world with heart_ok True and the row's gate False; never put in, `next` stuck.
  * P9 (`probe3.py`): the out-of-world handover is not carried out either.
* **Fix:**
  * Use one predicate in both places. For a Heart appointment, judge by `heart_ok` (which covers both worlds) plus the row's non-body clauses, and have `_plan_hearts` choose and keep `next` by exactly that predicate.
  * Drop `next` when its appointment is refused.
  * Test an in-world mismatch and an out-of-world refill.

### 5. BUG - a false heart stop (freeze, stumble, Sentinel, "The heart of X stopped.") whenever the Cantor moves the Heart's woman out by any route other than the "handover" swap
* **Where:** `cantor._carry_out` (it marks `released` only for `why == "handover"`) and `_hearts_seen`.
* **Problem:** the design's stop is for a cut-down without a handover: the player's release, a rescue, the floor's hard mark. These Cantor-arranged departures read as cuts:
  * (a) her own exit rule ("relieved");
  * (b) the floor's soft ask ("failing:...");
  * (c) her session's end while a tag lasts: "done" is not deferred under a tag, so it runs before the swap;
  * (d) her session's end while the next heart is on her way to the prep seat: no handover is planned that decision, so her "done" exit takes her.

  The effects are a 3 s freeze of every unit, decisions x1.2 slower for 1 gh, a Sentinel at alarm >= 0.6, and the log line.
* **Evidence:** P13 exit and floor (`probe5.py`): `stop_t` set, stumble 5140. P12 tag (`probe4.py`): the order for hO is "done", then `stop_t` and the stumble. P15 (`probe8.py`): no appointments, and ho is moved "done". P12(exit) in probe4 is superseded by P13: it had no free rest place.
* **Fix:**
  * In `_carry_out`, mark the Heart's record released for any move of its occupant that the Cantor itself carried out, and keep `heart_stop` for removals it did not order.
  * Do not let her "done" exit run before the handover (under a tag too).
  * Add tests for (a)-(d).

### 6. BUG - "decisions per unit of time" (WP-17's finding, routed to WP-22) is not applied to the exit rules' rolls
* **Where:** alloc's exit list and `ctx["rng"]` (the `roll` clause).
* **Problem:**
  * The live berth row's exits roll `["roll", "<", 0.15]` once per decision. That is the "15 % a decision" the routing note names.
  * With decisions every 30 s near and every 40 s far/remote (120 s with fp/econz's remote cadence), unwatched hives move berth women to the memory loom or the frame several times less often per game hour.
  * `_rate_p` covers only the missions' rolls. The report's statement "every rate a decision rolls is a rate a clock second" is false here.
* **Evidence:** P20 (`probe12.py`): over a game hour of decisions the "needed" exit fires for 27 % of women at 30 s and 9 % at 120 s.
* **Fix:** give the snapshot the time since the last decision, and make a `roll` clause's draw time-scaled. For example, draw u and use roll = 1 - (1 - u)^(V2_STEP / dt), so that P(roll < p) = 1 - (1 - p)^(dt / V2_STEP). Add a check that the share per game hour is the same at 30, 40 and 120 s.

### 7. BUG - the Consoler prep seat (5.7) is planned but never carried out for a calm woman
* **Where:** `cantor._plan_hearts` (the prep appointment has no `gate`) and `alloc._gate_ok`.
* **Problem:** the prep appointment uses the Consoler's own entry, `mind.fear >= 0.6`. The next heart is chosen calm by construction (nerve x calm x rested), so the prep seat never happens. `a8_heart` checks only what is planned, not what is carried out.
* **Evidence:** P3 (`probe1.py`): planned `{'why': 'prep', 'prio': 3, 'after': 'heart1'}`, carried out [] (her fear 0.20).
* **Fix:** give prep appointments their own gate, as the Bloom tonic has (none beyond target_ok and rested). Test that the move happens and that `cs["after"]` is set. Note that fixing this exposes finding 5(d).

### 8. MINOR - out of the world the handover's swap cannot land
* **Where:** `cantor._carry_out` with `background.move`.
* **Problem:** the outgoing woman's pending move is carried out first. The incoming woman's `background.move` to the Heart is then refused ("full"): `free_slot` skips the occupied place until the outgoing woman's own move lands. The Heart empties, and the swap degrades to a vacant refill at a later decision, which finding 4 blocks out of the world.
* **Evidence:** P21 (`probe13.py`): moved ['hO'] only; `background.move` for hN returns 'full'.
* **Fix:** chain the two moves. Reserve the Heart's place for the incoming woman once the outgoing move is pending, for example by letting `background.move` reserve a slot whose occupant holds a pending move out.

### 9. MINOR - at a shift change the rosters' out-of-world moves go past `background.io_moves`
* **Where:** `cantor._shift` and allocate.
* **Problem:**
  * `alloc.rosters` posts a shift's orders past the movers' budget ("it waits").
  * `cantor._shift` turns every one of them into a pending move at once.
  * allocate then spends a fresh `io_moves` budget on top, because `snap["movers"]` is not reduced.
  * The routed requirement is "out-of-world moves through background.move within background.io_moves".
* **Evidence:** P18 (`probe10.py`): a `bg` budget of 1 and 5 "to sleep" moves with `via='bg'`, all carried out.
* **Fix:** carry out roster moves out of the world only within the `bg` budget (the rest wait for the next decision, as an order waits for a Keeper), and pass allocate what is left.

### 10. MINOR - a lure that waits a day for its dose and is dropped loses its bait and its coins
* **Where:** `_launch_v2` / `_missions_v2`.
* **Problem:** the bait leaves the hoard and 2-6 coins are spent when the lure is planned. When the "wait" mission lapses, `ms.remove(m)` returns neither.
* **Evidence:** P8 (`probe3.py`): "Ilsa's ring" is gone from the hoard and money goes 10 -> 7.
* **Fix:** return `m["bait"]` (`hoard_add`, gems via `ECO.put`) and `m["coins"]` when a waiting mission is dropped, or take them at departure (`_go`).

### 11. MINOR - one junk Heart entry in a saved record breaks `heart_flow` and every later decision
* **Where:** `_cs`, `_hearts_seen`, `heart_flow`.
* **Problem:** `_cs` checks `cs["heart"]` but not its entries. One junk entry (for example the int 5) makes `heart_flow` raise AttributeError. That is the device API D1.1 is told to call. It also makes every `decide_v2` allocation fail ("the Cantor v2: the allocation" at every decision), so no exits, rotations or orders happen in that hive.
* **Evidence:** P16d and P17 (`probe9.py`).
* **Fix:** drop non-dict entries in `_cs` (as `_plan_after` does for `after`), and guard `heart_flow`.

### 12. MINOR - merge risk with fp/econz (the I-C economy closer, running in parallel)
* **Problem:**
  * (a) `_scope()` reads `economy._SCOPE`. fp/econz replaces it with `economy.scope(hive)`, a context manager, so on econz `_scope` does nothing. That is harmless today (B6 stays green on the merge) but it is dead code.
  * (b) On a scratch merge of fp/wp22 with fp/econz (d112e0c), `test_hollow_cantor2.py` fails `w_dispatch_moves`: "0 pending moves (budget 0 = background.io_moves)". econz's remote cadence (EVERY 120 s, CANTOR_AT 120 s) leaves `io_moves` at 0 with the test's 5 queued jobs.
  * The economy, econz and background suites are green on the merge.
* **Fix:** whichever merges second should use `economy.scope()` and have the test queue fewer jobs, or read the tier's budget. The coordinator should know the order matters.

### 13. MINOR - in-world mission returns skip the v2 rules (not in the WP-23 hand-off list)
* **Problem:** `alien_actions.mission_home`, the live return, removes the mission without calling `cantor._home_v2`, and the live raid and lure never read `m["false"]`. So towndust, the raid's carts, the unspent bait's return, the undosed blight and the false sum apply only out of the world, which breaks "the same rules watched or not".
* **Fix:** add this to the WP-23 hand-offs: call `cantor._home_v2` from `mission_home` for a v2 mission, and honour `m["false"]` in the live raid and lure.

### 14. MINOR - `heart_ok` fails open on missing or junk fields
* **Problem:** a body without energy, hunger or temp keys reads as rested, fed and warm (defaults 1.0 / 0.0 / 37.0), and NaN strain reads as 0. This is unreachable from the live snapshot (it passes a `Body` object) but the full gate should fail closed.
* **Evidence:** P4 (`probe1.py`).
* **Fix:** treat a missing or non-finite field as failing.

### 15. MINOR - A12 times `allocate` alone
* **Problem:** the plan's A12 bound is 3 ms for a decision. On the worst case, specials plus allocate on one `_Decision` (as `decide_v2` runs them) take 2.90 ms (2.68 ms with a Somnarium), without the snapshot or the carry-out. That is about 3 % headroom, and the acceptance A12 does not measure it.
* **Evidence:** `probe6.py`.
* **Fix:** time specials plus allocate in A12 (and the snapshot on the 267-device stand-in), or make specials cheaper.

## What I checked and found sound
* Ownership (owncheck CLEAN, 3 files), signatures (6/6 `gpgsig`), attribution lines, no `.pyc`, fast-forward merge.
* The v1 Cantor is byte-identical in effect: the only v1-path edits are `odds = (1.0, 1.0)`, `rnd = random.random` and the `wait` state (v1 has none). R-11 is identical, and test_hollow.py and test_hollow_registry.py are green.
* The Heart's full gate (`heart_ok`: rested, fed, warm, known ledger nerve >= 0.5, held 48 gh; stale or unconfident nerve, minors and men refused). It is never relaxed, never greedy, never an exit's destination (mutations caught). A vacant Heart is never refilled while a tag lasts (P5).
* F2: alloc.ANSWERS never point to a harsher kind; notes are bounded to 5.11's twelve keys; scream and restless_h send her to rest (no harsher than her kind); defy_with parts the pair both ways.
* F3: `CAPSULE_WAIT_H` is 1 gh, the order is dropped and she is asked "done" (mutated to 2 gh: caught).
* O-4: the lure's bait comes out of the hoard by `logistics.take(hive, "bait", 1, ...)` with its identity. WP-15's `logistics.pipeline` is folded into the needs without double-counting trays.
* Missions: per-time rates through `_rate_p`; the takings gap (fill, short rosters, care debt via `eco.debt_t`); dose at departure, the wait and the undosed rule; a launch spends 0.6 charge; the false sum is consumed. The raid's food item keys exist.
* Content boundaries: every new string was read (the verdict phrases, the log line, error texts). Nothing sexual or reproductive, no clothing, adults only (`target_ok` on every pick, pair and appointment; "not ours" is let go), no death wording. The words suite is green.
* Save and reload: the Cantor's record, notes and missions are JSON round-trippable, and decisions continue (P16, P16b). A one-game-day jump is clean (P16c).
* B3 and B-EQ do not XPASS, and cannot from WP-22: test_hollow_background.py freezes `cantor.decide` (`Frozen`, line 172) in those sections, as the builder reported.
* Mutation spot-check, 4 of 4 caught: the Heart gate in appointments, the D6 clause, `_dest_ok`'s greedy flag, `CAPSULE_WAIT_H`.

## Suites rerun (hrun as wp22-v, on 0984b7c)
| suite | result |
| --- | --- |
| tests/test_hollow_cantor2.py | rc 0, 304 ok, 0 FAIL (2.3 s); A12 model 2.167 / 1.992 ms, real registry 0.839 ms |
| tests/test_hollow_cantor2.py --pure | rc 0 |
| tests/test_hollow.py (heavy) | rc 0, ALL OK in 125 s (105 ok) |
| tests/test_hollow_holds.py (heavy) | rc 0, ALL OK in 56 s (52 ok); the sling 1.06-1.86 m up (v1 Cantor unchanged) |
| tests/test_hollow_registry.py | rc 0; R-11 identical (12 fixture hives, 828 first_station records, _prefill); 4.5 scan: cantor.py names no kind |
| tests/test_hollow_words.py | rc 0 |
| tests/test_hollow_economy.py / test_hollow_logistics.py | ALL OK / ALL OK |
| tests/test_hollow_background.py | 6 runs on the branch: 4 ALL OK (5 XFAIL: EQ, B-EQ, B3, D6 x2; no XPASS; B6 near 2.42-2.61 ms). 2 failed only on timing under the machine's load: the remote tier's max at 12.51 ms against <= 12, and the suite time at 21.6 s against < 20 s. The base 380301b, run in between, failed B6 timing too (near beat 3.63 ms against <= 3; three hives near 3.08 ms): load, not a regression. The branch's near beat is the base's (about 2.45 ms) |
| scratch merge with fp/econz d112e0c: cantor2 / background / economy / econz | 1 FAIL (`w_dispatch_moves`, finding 12) / ALL OK / ALL OK / ALL OK |
