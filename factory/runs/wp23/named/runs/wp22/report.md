# WP-22 Cantor v2 (ECON, I-D) - builder's report

Status: DONE, repaired after the verifier's FAIL (see "Repair after the verifier's FAIL" at the end): every acceptance suite
green; the repair's 111 mutants all caught; owncheck CLEAN; every commit signed.

Worktree `/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp22`, branch `fp/wp22` from `factory` at
`380301b` (still the factory tip at the end: the branch merges as a fast-forward). Files (allow.txt):
`sentient/hollow/cantor.py`, `sentient/hollow/alloc.py`, `tests/test_hollow_cantor2.py`. Nothing else touched.

## Commits (all signed, `gpgsig` checked on each)

| sha | subject |
| --- | --- |
| d5cc637 | alloc.py: the daily draw budget on every draw kind, the Heart's full gate, the Yoke's pairs from ties |
| cbfd958 | cantor.py: the Cantor v2 path - decide dispatches on the generator, the v1 Cantor kept |
| 62430fa | Cantor v2 tests (A8-A10, A12 live, D6, F1(2)-(3), F1(6), F2, F3) and the fixes they found |
| 1536cc4 | Cantor v2: a decision at 2.4 ms on the 267-device hive (from 4.9) - the economy's scope held, one decision read |
| 4145516 | Cantor v2 tests: four checks that only passed by accident before |
| 0984b7c | Cantor v2: the handover stamped on the Heart's record; tests for what the mutants showed unproved |

## What was built (plan item -> where -> proved by)

* **Dispatch on the generator, v1 kept.** `cantor.decide` / `cantor.ask` go to `decide_v2` / `ask_v2` for a gen-2 hive
  with its ledger (`economy.is_v2`); every other hive takes the v1 code, byte-for-byte unchanged. Proved: R-11 in
  test_hollow_registry.py (12 recorded fixture hives: the same 18 orders and 48 puts), test_hollow_holds.py,
  test_hollow.py; `w_dispatch_moves` in cantor2.
* **The decision (5.5).** Every 30 clock s (40 far/remote; beat2's `cantor_t`): housekeeping -> orders v2 -> the
  snapshot (`cantor.snapshot`: women held in devices/pens with med, live body, feelings, ledger, notes, ties; session
  end from `end_t` else put + `cap_h`; the draw clock; free places net of the background's reservations, none on a dark
  deck; the need vector = `economy.needs` folded with `alloc.need_vector` over the pipeline - `logistics.pipeline` plus
  scheduled sessions; movers = free Keepers, the Carillon's call, `background.io_moves`) -> shift change -> special
  allocations -> `alloc.allocate` -> carry-out -> `cantor.view`. One `_Decision` is shared by the planners and
  allocate; the economy's settle cache (`_SCOPE`) is held over the snapshot.
* **5.7 special allocations** (`cantor.specials`, appointments into `alloc.allocate`):
  * the Heart - the next heart 1 gh before the cap (or at once when failing/eased/done), best nerve x calm x rested,
    only through the full gate (`alloc.heart_ok`: rested, fed, warm, a known ledger nerve >= 0.5, held 48 gh - never
    relaxed; F1(3)); a Consoler prep seat first (`after` = the heart), then the handover as a swap at prio 3 (one in,
    one out, the outgoing to rest, why `handover`). The greedy, the exits, the re-assignment and the rosters never put
    anyone in the Heart (`kd.greedy` false; `_dest_ok`), and allocate re-checks `heart_ok` on every Heart appointment.
    A handover's empty moment idles at 0.25 for 60 clock s - now stamped on the Heart's record (`proc.handover_t`,
    which economy.py's flow reads; it was never written before 0984b7c); a cut (no handover) -> `heart_stop`: every
    unit in the world frozen 3 s (`rt["freeze_t"]`, brain interrupt `heart`), decisions x1.2 for 1 gh
    (`eco["stumble_t"]`), flow 0.1 until a new heart, a Sentinel at the column at alarm >= 0.6 (`eco["cantor"]["guard"]`),
    the log line "The heart of <hive> stopped."; nobody through the gate -> the Heart stays empty, its flow 0.1, and
    economy's heat model (E5 in test_hollow_economy) runs the comfort lamps.
  * the Twin Yoke - `alloc.pairs` from ties (>= 0.5 or kin, adults, never a parted pair, by bond x mean tone); pair
    appointments (both through the gate, one device with two free places, both paid or neither, never under a tag);
    the rosters staff a pair kind in pairs (`_roster_pairs`); a stopped beam's pair rests together; a pair defiant 1 gh
    of a shift (`dev["proc"]["defy"]`) is parted for good (`defy_with` both ways, both to rest).
  * the Lattice - `cantor.cross_check(H, hive, dev, colluders, now)`: p = 0.15 x ring / 6; found -> each noted
    (collude: barred 3 gd, fit x0.65); unfound -> `missions_v2.false_sum` (the next mission fails).
  * the Thorn's press at the titre peak +- 12 gh (`med.dose.peak`, else day 5 / day 3), never twice, never barred; the
    Bloom's tonic plan (best marrow among the eligible, no more mobilising than the bed cycles of 3 days, the daily
    draw clause on its gate) and the collection 48 gh later; the Consoler's frantic (fear >= 0.6 near an alcove,
    `after` back); the Carousel's newcomers then stalest ledgers.
* **5.8 orders v2** (`cantor.order`, `_carry_out`, `_orders_v2`): a higher prio replaces a lower one, a standing higher
  one refuses; `fb` from her exit (a drained woman never led back onto a frame); `after`; `call` (a hushed woman the
  Carillon calls, within its call budget); stale after a game day, or 2 gh at prio >= 2, unless a Keeper is on it. Out
  of the world a pending move through `background.move` (ETA from her legs, the slot reserved, within `io_moves`) -
  never an instant put.
* **5.9 missions v2** (`_missions_v2`, `_launch_v2`, `_depart`, `_home_v2`, `_odds_v2`): rates per unit of time
  (`_rate_p`); the takings gap x (0.5 + 0.5 fill), x0.7 with a roster short a day, + a day for a care debt older than
  a day; a serum dose drawn at departure, else wait for the press up to a game day, or undosed when the need is >= 0.6
  (home blighted a game day, mending x0.5); a launch planned at noon for dusk spends 0.6 charge (none without it); a
  false sum fails the next taking (unit raids and lures); a lure takes its bait out of the hoard with its identity
  (`logistics.take(hive, "bait", 1, ...)`) and 2-6 coins - the town records nothing; town dust and food carts home
  (`logistics.hoard_add`).
* **5.11 notes** (`cantor.note`, NOTE_KEYS - the twelve keys only; F2's answers): only lower fit, bar a kind for days,
  part a pair or send her to rest (a scream: replaced at once); never a harsher kind, a longer session or a crown; a
  rest answer already reached is spent.
* **5.12 / G-18** `cantor.view(hive)` (the last decision's view) and `cantor.verdict(hive, nid)` (fixed phrases, the two
  weightiest marks).
* **F1(6)** `cantor.mend_rate(hive, unit)` / `cantor.mend`: x1.6 with ichor, x1.0 when short, x0.5 blighted; the ichor
  target and need unchanged by six gravely wounded units (checked on a live stand-in ichor maker).
* **F3** a woman docked in a capsule past 1 gh: asked `done`, prio < 3 orders for her dropped - the decision re-opens.
* **D6** `alloc.DRAW_RULE` (`med.draw_h >= 24`) on every draw kind's compiled gate whatever its row says (the
  Spinneret, the Bellows and the Bloom gained it); the Cantor's record of her last draw session is her draw clock
  until a device stamps `med.draw_t`. The chain test: 40 decisions x 3 gh, every draw kind free and wanted, her body
  through every gate -> at most one draw a game day.

## Acceptance (final runs on 0984b7c, via hrun wp22)

| suite | lane | result | numbers |
| --- | --- | --- | --- |
| tests/test_hollow_cantor2.py | light | rc 0, 304 ok, 0 FAIL | A12 47-kind model 2.206 ms (no Somnarium) / 2.048 ms (a Somnarium), real registry 0.838 ms (<= 3 ms; medians of 7 rounds); pure 1.87 s, stand-in hive 0.36 s |
| tests/test_hollow_cantor2.py --pure | light | rc 0, 269 ok, 0 FAIL | 1.9 s |
| tests/test_hollow_registry.py | light | rc 0 | R-11 identical (12 fixture hives, 828 first_station records, _prefill); 4.5 scan: cantor.py names no kind |
| tests/test_hollow_holds.py | heavy | rc 0, ALL OK (53 s) on the rerun; the first run had 1 FAIL - see below | v1 Cantor unchanged; the same suite on the base 380301b: ALL OK (52 s) |
| tests/test_hollow.py | heavy | rc 0, ALL OK in 141 s (105 ok), no Hollow errors in the log | |
| tests/test_hollow_words.py | light | rc 0 | the verdict's phrases and the log line word-scanned |
| tests/test_hollow_economy.py | light | ALL OK | |
| tests/test_hollow_logistics.py | light | ALL OK | |
| tests/test_hollow_background.py | light | ALL OK, 5 XFAIL unchanged, no XPASS | B6 near 2.49 / 5.58 ms (<= 3 / 8), far 4.96 / 6.57 ms, three hives near 2.55 / 6.19, far 5.75 / 7.65 |

Commands (from the worktree root): `$HRUN wp22 light 300 tests/test_hollow_cantor2.py` (and `--pure`),
`$HRUN wp22 light 300 tests/test_hollow_registry.py`, `... test_hollow_words.py`, `... test_hollow_economy.py`,
`... test_hollow_logistics.py`, `$HRUN wp22 light 600 tests/test_hollow_background.py`,
`$HRUN wp22 heavy 1200 tests/test_hollow_holds.py`, `$HRUN wp22 heavy 1800 tests/test_hollow.py`
(`HRUN=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun`; logs under `runs/wp22/logs/`).

Earlier: test_hollow.py rc 0 in 182 s on 4145516; test_hollow_holds.py ALL OK (52 ok, 49 s) on 62430fa's tree. Before
1536cc4 the background suite had two B6 FAILs (the v2 Cantor on the 267-device stand-in at 4.9 ms a decision); the
economy's scope held over the snapshot, one shared decision read and direct stock/cap reads brought it to 2.4 ms.

### test_hollow_holds.py's sling check: an intermittent failure that is not this package's

The first final run (log `071725_23914_test_hollow_holds.log`) failed one check: "slung behind the walking holder: 1.00
m behind (0.04-1.00), 1.12 m up (0.64-1.84)" - the lowest of the sling's heights over 150 ticks dipped to 0.64 m under
the check's 0.7. The identical line (the same six numbers) failed in the WP-13 verifier's run on Dec 18, on code with no
WP-22 change (`runs/wp13-v/logs/054256_16382_test_hollow_holds.log`). This package cannot reach it: no live hive has a
ledger (no caller of `economy.init_eco` outside tests), so every hive in that world is decided by the v1 code, which
is unchanged - the dispatch's only v1-path edits pass `random.random` and odds of exactly 1.0 through (the same draws,
the same numbers). Reruns: the branch ALL OK (53 s; 1.06-1.86 m up), the base 380301b extracted to a scratch copy ALL
OK (52 s; 1.04-1.76 m up). Across the factory's 26 logged runs of the suite that minimum ranges 0.64-1.06 m. The
likely cause (not proved here): the world it is measured in is built by time-budgeted jobs (found.py and stamp.py work
to a wall-clock budget a tick), so the walk's ground can differ from run to run under load. For the suite's owner: the
0.7 floor is tighter than that variation (or the walk could wait for the founding job to finish).

### The background suite's XFAILs (the coordinator asked to report B3 and B-EQ)

They did **not** turn XPASS, and cannot from this package: test_hollow_background.py runs B3's whole-beat meter, EQ and
B-EQ inside `Frozen()` (its line 172: `cantor.decide` stubbed out), so neither Cantor's moves are in what they measure.
What remains over: B3 "at most (9, 9) a beat, 1 of 60 beats over" - the kinds' own bg record I/O (WP-21); B-EQ's "9
samples with someone elsewhere / 13 places held by someone else" - economy's RELEASE/FAILED moves and dark moves
(WP-05/fp-econz). The v2 Cantor's side is proved in cantor2 instead (`w_dispatch_moves`: with five I/O jobs queued the
budget is 3 < 6 and the pending moves stay within it, each with an ETA, every woman still in her old place). B3's text
naming WP-22 can be updated by its owner (WP-17's file) once the Cantor runs un-frozen there.

## Mutation testing

`out/wp22/mut/mutate.py` (68 mutants: 19 in alloc.py, 49 in cantor.py; each one exact replacement in a scratch copy,
the suite with A12_SKIP=1). First run: 63 mutants, 53 caught, 10 survived (allocate's own Heart gate, an exit naming
the Heart/Yoke, pairs() on a weak tie or a minor, a pair appointment under a tag or at a one-place beam, the rosters'
pairs, a stopped beam's pair, an appointment's own gate, the Consoler's threshold) - each now has a check. Five more
added (the handover stamp twice, the unfound sum, the verdict twice): two survived and got checks. Final run on
0984b7c: **68 mutants, 68 caught, 0 survived, 0 refused** (82 s, heavy lane).

## Deviations (and why)

1. **No kind name in cantor.py** (the registry's 4.5 scan): the special allocations find their kinds by role -
   `alloc.ROLES` (press/tonic/grade/calm/call), the Heart by `makes.flow`, a pair kind by `alloc.PAIR_KINDS` or a row's
   `social.adjacent == "pair"`, rest kinds by `alloc.rests`. A new kind joins by its row.
2. **An appointment's own gate** (`alloc._gate_ok`) stands in for the kind's entry - the Bloom's tonic comes before the
   marrow its collection gate asks - with the kind's stops, its bars and the daily draw clause still applied.
3. **The economy's private reads**: `economy._targets` (guarded) and the `_SCOPE` cache protocol - economy.py was not
   edited (fp/econz changes it in parallel). Need for the closer/econz: a public `economy.targets(hive)` and a public
   scope API; and the pipeline folded into `economy.needs` (WP-15's hand-off) - the Cantor folds it itself meanwhile.
4. **The live game does not run the v2 Cantor yet**: new hives are gen 2 but are beaten by v1 `_hive_beat` with no
   ledger until WP-30 wires `init_eco`/beat2; v2 decides only hives with a ledger (beat2, the stand-ins).
5. **The handover stamp** (`proc.handover_t`) is written by the Cantor; D1.1 (the Inmost Heart's device) may call
   `cantor.heart_released` from on_free - the same stamp, idempotent.
6. **A mission departs in a "wait" state** until dosed (or undosed by the 0.6 rule); `_advance_one` holds it.
7. **The false sum** fails unit raids and lures only; ufo.py's ship raids do not read it (not my file).

## Hand-offs (other packages' files; nothing edited)

* **WP-23** (alien_mind / alien_actions): call `cantor.mend_rate`/`mend` in HollowRest/on_activate (F1(6)'s effect
  needs a caller); honour `rt["freeze_t"]` and the `heart` interrupt (Idle 3 s); read `eco["cantor"]["guard"]` (a
  Sentinel at the column); `_bg_orders`/HollowLead read an order's `fb`, `after`, `call`; a mission unit in state
  `wait` stays home (bg_hive treats it as away).
* **D1.1 inmost**: read `cantor.heart_flow`; call `heart_released` (handover) or `heart_stop` (cut) from on_free; the
  row's entry should carry the full gate (the Cantor holds it regardless).
* **D2.1 yoke**: write `dev["proc"]["defy"] = {"pair", "s", "shift"}` or call `cantor.parted`.
* **D6.1 lattice**: call `cantor.cross_check(H, hive, dev, colluders, now)`.
* **Devices**: report what the hive learns with `cantor.note(hive, nid, key, ...)` (strike, open, scream, lie, flaw,
  falter, restless_h, escape, best); D4.x draw kinds stamp `med.draw_t`; the Thorn writes `med.dose.peak`; the Bloom
  `med.mob`.
* **economy (closer / fp-econz)**: the public targets/scope API and the pipeline in `needs` (deviation 3).
* **WP-20/21**: `put_record` should take a move's `end_t` (renewal in place keeps F-1's clock); WP-21: the kinds' bg
  record I/O through `background.io` (B3's remainder).
* **ufo.py owner**: the false sum on ship raids.

## Notes

* Content boundaries: adults only everywhere (`target_ok` in pairs, appointments, heart_ok, rosters); the only new
  player-facing text is the verdict's fixed phrases and the stop's log line (test_hollow_words green); nothing sexual,
  no minors; the notes never escalate (F2).
* Emergence: every choice comes from the hive's needs, her body, her ties, her fear and the hive's notes; rates are
  per unit of time on a per-hive seeded rng (`_rng(hive, ...)`), so a far hive decides like a near one.
* No pictures: a server package.
* Known reds not mine (not in this package's acceptance, not run): the aliens seeds, captive_mind 30 s mode,
  plan_msg sec_place, display_stand, capsule_place.

## Status log (newest last)

* read: plan WP-22, 0-0.4, 4, 5, 9, App A/C; decisions.md; ECONOMY 5 and 11; integration 1.4, G-18; audit F1, F2, F3,
  D6; WP-05/06/15/17 reports; the merged code. allow.txt written.
* d5cc637, cbfd958: alloc.py additions and the v2 path.
* 62430fa: the tests and the fixes they found (handover vs exits, moved_t, the Keeper, F1(6) vacuity, D6 rotation).
* 1536cc4: B6 back under its guards (decision 4.9 -> 2.4 ms).
* 4145516, 0984b7c: mutation survivors closed; the handover stamp; final runs.


## Repair after the verifier's FAIL (verdict.md: 2 boundary, 5 bug, 8 minor findings)

Status: DONE. All 15 findings confirmed with the verifier's probes on 0984b7c (logs/104708_25863_bash.log). 13 are fixed
at the root, 8 is mitigated (its last step is WP-17's file), and 13 is a hand-off (WP-23's files). Each fix has a check
that fails on the code before it and passes after. Probing also found one more defect, the root of finding 8: a move
standing for a woman was made again at every decision.

### Repair commits (all signed, `gpgsig` checked on each)

| sha | subject |
| --- | --- |
| ea832c7 | Cantor v2 boundary repairs: wounds mend only on spare ichor (F1(6)); a draw remembered for the whole day (D6) |
| 5e301a7 | Cantor v2: bookings defer exits, the Heart's one gate, arranged departures no stop, rolls per unit of time |
| 0893802 | Cantor v2 tests: the repairs proved in the stand-in hive, and A12 times the whole decision |
| 2a5def5 | Cantor v2 tests: a lapsed release, decide_v2's dt, a standing move and an appointment, the shift's places |
| 47b2c7c | Cantor v2 tests: the five repair mutants that survived now fail a check |
| da99dbb | Cantor v2 tests: the 90 %-of-cap floor proved with three Blooms, not a lowered cap |

### The findings and what was done

1. **BOUNDARY F1(6) - fixed (ea832c7).**
   * The fix: `mend` draws only the surplus above `_ichor_floor`. The floor is the higher of the ichor's reserve and the
     lower of the target and 90 % of the cap, because the needs read 0 at either. In a doctrine whose own kind makes
     ichor, the floor rises to 90 % of the cap once the stock is there, so a draw never turns that kind's identity
     floor on. Nothing is drawn while care is owed ichor (a debt), or when the target cannot be read. The share of the
     span the surplus covers mends x1.6 and the rest x1.0, with nothing drawn when short. `mend_rate` reads the same
     surplus.
   * Proof (`w_mend_f16`):
     * At the target: nothing drawn, x1.0, and the ichor need and the ichor maker's want are what they are without
       wounds.
     * A surplus of 15: drawn to the target and no further (the first unit x1.225).
     * Plenty: x1.6. Blighted: x0.8 and 20 ml.
     * The doctrine's own maker at 95 % of the cap: mending stops at 90 %.
     * A debt: nothing drawn, and the rate is x1.0.
     * Three Blooms (the target 280 against the cap 300): mending draws down to 270.
     * On 0984b7c the stock went 100 -> 0 and the maker's want 0 -> 0.715.
   * Probe P19: ok.
2. **BOUNDARY D6 - fixed (ea832c7, 47b2c7c); the device stamp is handed off.**
   * The fix: the Cantor keeps its own record, `cs["draw"][nid]`, apart from `mv`, so a later move never overwrites it.
     It is set by the Cantor's move into a draw kind, by every decision that sees her in one (at that decision's time),
     and by her move out of one (at that move's landing: she is drawn until she leaves). It is dropped when she is no
     longer the hive's, and read as the later of it and `med.draw_t`.
   * Proof (`w_draw_clock`): drawn at the frame, moved to rest, 14 gh later the frame refuses her (fit 0.000; without
     the clock 0.396); taken after 24.5 gh; dropped once she is not the hive's.
   * Probe P7: ok. P7b ("a live draw kind stamps `med.draw_t`") stays BAD: `dev_frame.py`/`devices.py` are WP-21's
     (hand-off below).
3. **BUG, a booking held her past her session - fixed (5e301a7).**
   * The fix: step 0 defers a booked woman's exits instead of dropping them. Booked means named by any appointment, as
     `nid`, `swap` or `pair`. Her exits run after step 1 if step 1 did not move her, through the same exit list. The
     after plan lapses when its device is gone or full, when her gate refuses, or after `AFTER_TRIES` (4) bookings.
   * Proof: `r_booked`. Probes P1, P1b, P2: ok.
4. **BUG, the Heart's two predicates - fixed (5e301a7).**
   * The fix: one gate, `alloc.heart_fit`. It is `heart_ok`, plus the row's entry (its body and mind paths waived out
     of the world, where `heart_ok`'s own out-of-world reading stands), plus the row's stops on her own context, plus
     the bars. It is used for the pool, the kept `next`, `_heart_pick_ok` and `_appointments`.
   * Proof: `r_heart_gate`; `w_heart_oow` (a vacant Heart refilled in an unwatched hive). Probes P6, P14: ok.
5. **BUG, false heart stops - fixed (5e301a7, 2a5def5).**
   * The fix: any move of the Heart's woman that the Cantor carries out marks the Heart's record released, so it is
     never a stop. A release whose order lapsed (she stayed) is cleared, so a later cut is a stop. The outgoing woman of
     a swap is booked, so her exits wait for the swap. A handover is planned under a tag too. `heart_stop` stays for
     removals the Cantor did not order.
   * Proof (`w_heart_stops`): (a) exit, (b) the floor's ask, (c) a tag and (d) a late prep seat give no stop; (e) a cut
     is a stop; a lapsed release followed by a cut is a stop. Probes P12(tag), P13(exit), P13(floor): ok.
   * Two probes stay BAD, as intended:
     * P15 flags any "done" move of the outgoing heart. Deviation 2 below: she leaves at her end, with no stop.
     * P12(exit) removes her with no Cantor order (no free rest place), which is a cut. The verifier marked it
       superseded by P13.
6. **BUG, rolls per decision - fixed (5e301a7, 2a5def5).**
   * The fix: `decide_v2` hands the snapshot `dt`. `_TimedRng` draws u' = 1 - (1-u)^(30/dt), so P(roll < p) =
     1 - (1-p)^(dt/30). `roll >` and `>=` clauses are normalised to `<` and `<=` when a row is compiled.
   * Proof: `r_rolls` (the share per game hour is the same at 30, 40 and 120 s); `w_dispatch_moves` checks that
     decide_v2 hands `dt` (40 / 120).
   * Probe P20 stays BAD by construction: it calls alloc with no `dt`.
7. **BUG, the prep seat never carried out - fixed (5e301a7).**
   * The fix: the prep appointment has its own gate (`"gate": []`: target_ok and rested).
   * Proof: a8_heart; `w_heart_stops` (d). Probe P3: carried out.
8. **MINOR, the out-of-world swap - mitigated (5e301a7, 0893802).**
   * The root defect: a standing pending move was re-issued at every decision, with its ETA pushed back
     (`out/wp22/repair/x_reissue.py`).
   * The fix: the standing-move rule (5.8). A move standing for her is kept and never made again. Only a higher
     priority replaces it, and her exits at or under its priority are skipped (a failing woman's exit at prio 3 still
     runs over a prio-2 move).
   * Out of the world the handover now goes in turn:
     * the outgoing woman's pending move is made once (why "handover": released, so no stop);
     * the next heart's move follows once the Heart is empty;
     * she is not chosen again in between.
   * Proof: `w_standing`, `w_heart_oow`.
   * Chaining both moves into one decision needs `background.move` to reserve a slot whose occupant has a pending
     move out. That is WP-17's file (hand-off). Probes P9 and P21 stay BAD by their literal criterion (both moves
     pending in one decision).
9. **MINOR, shift moves past `io_moves` - fixed (5e301a7, 2a5def5).**
   * The fix: the rosters post out-of-world moves only within the `bg` budget and the rest "wait" (a pair moves
     together or both wait). `_shift` queues the waiting moves in `cs["shq"]` and drains them within the budget at the
     next decisions of that shift. The snapshot's free places and movers are reduced by what the shift took
     (`_shift_post`).
   * Proof: A7 (bg 1: 1 move, 4 wait); `w_shift_wait`. Probe P18: ok.
10. **MINOR, a dropped lure's bait and coins - fixed (5e301a7).**
    * The fix: `_bait_back` returns the bait (`hoard_add` with its identity, gems to the stock) and the coins, once,
      when a waiting lure is dropped. A lure home unspent also returns its bait through `_bait_back`.
    * Proof: `w_lure_refund`.
    * Probe P8 stays BAD because of how it measures: it reads the hoard without routing the vault queue. With
      `hoard_route` added, the ring is back and money goes 7 -> 10 (`out/wp22/repair/x_p8.py`).
11. **MINOR, a junk Heart entry - fixed (5e301a7).**
    * The fix: `_cs` drops non-dict Heart entries and sanitises `draw`.
    * Proof: `w_junk_heart`. Probes P16d, P17: ok.
12. **MINOR, the fp/econz merge - fixed (5e301a7, 0893802).**
    * The fix: the snapshot runs inside `economy.scope(hive)` where it exists, else the `_SCOPE` cache.
      `w_dispatch_moves` queues jobs relative to the tier's budget.
    * Proof: `w_scope`.
    * fp/econz has since been merged into factory (e5e65e2). A scratch merge of fp/wp22 with factory 1a6ce4f is clean
      (no file in common) and green: see Acceptance.
13. **MINOR, the in-world mission return - hand-off to WP-23** (`alien_actions.py`, not this package's).
14. **MINOR, `heart_ok` failed open - fixed (5e301a7).**
    * The fix: missing or non-finite energy, hunger, temp or held_h refuse, and junk strain refuses (missing strain
      reads 0).
    * Proof: `r_heart_gate`. Probe P4: ok.
15. **MINOR, A12 timed allocate alone - fixed (0893802).**
    * The fix: A12 now times the special allocations plus allocate on one `_Decision`, as decide_v2 runs them.
      `_plan_hearts` is cheaper: one ranking, and the gate tested lazily.

### Acceptance (final code; hrun wp22)

| suite | result |
| --- | --- |
| tests/test_hollow_cantor2.py | rc 0, 351 ok, 0 FAIL (2.7 s) on da99dbb; A12 2.58 / 2.33 ms (no Somnarium / Somnarium, the special allocations included) <= 3 ms, real registry 0.87 ms; `--pure` rc 0 (2.2 s) |
| tests/test_hollow.py (heavy) | rc 0, ALL OK in 131 s (105 ok) |
| tests/test_hollow_holds.py (heavy) | rc 0, ALL OK in 50 s (52 ok); the sling 1.00 m behind, 1.06-1.89 m up (v1 Cantor unchanged) |
| tests/test_hollow_registry.py | rc 0; R-11 identical (12 fixture hives: 18 orders, 48 puts; 828 first_station; _prefill); 4.5 scan: cantor.py names no kind |
| tests/test_hollow_words.py | rc 0 |
| tests/test_hollow_economy.py / test_hollow_logistics.py | ALL OK / ALL OK |
| tests/test_hollow_background.py | ALL OK in 17.6 s; 5 XFAIL unchanged (EQ, B-EQ, B3, D6 x2), no XPASS; B6 near 2.56 / 5.96 ms |
| scratch merge of fp/wp22 da99dbb with factory 1a6ce4f (fp/econz merged; `git merge-tree`, tree f2e44df): cantor2 / words / registry / economy / econz / logistics / background | 351 ok, 0 FAIL (A12 2.58 / 2.33 ms) / rc 0 / R-11 identical / ALL OK / ALL OK / ALL OK / ALL OK (B3's one XFAIL, the econz version) |
| the verifier's probes, rerun (logs/112756_17002_bash.log) | ok: P1, P1b, P2, P3, P4, P5, P6, P7, P10 (x3), P11, P12(tag), P13(exit), P13(floor), P14, P16, P16b, P16c, P16d, P17, P18, P19; BAD: P7b, P8, P9, P12(exit), P15, P20, P21 - each explained above |

### Mutation testing (the repair)

`out/wp22/repair/mutate2.py` has 111 mutants: the builder's 58 that still apply, 5 retargeted to the repaired code, and
48 new ones, at least one for every repair rule. As before, each mutant is one exact replacement in a scratch copy, and
the suite runs with A12_SKIP=1.

* First run (heavy lane, 186 s): 106 caught, 5 survived, 0 refused.
  * The survivors: the 90 %-of-cap floor, the ichor debt guard, the decision-time draw record, the draw record at the
    move out, and the after plan spent.
  * 47b2c7c adds a check for each, and all 5 are now caught.
  * 47b2c7c's floor check lowered `economy.BASE_CAP`, which the merged economy never re-reads (it keeps caps in its
    device table), so on the scratch merge the check failed. da99dbb builds the case with three Bloom stand-in rows
    instead, green on the branch and on the merge.
* Final run on da99dbb (heavy lane, 183 s, logs/114013_23228_mutate2.log): **111 mutants, 111 caught, 0 survived, 0 refused**.

### Hand-offs added by the repair (other packages' files; nothing edited)

* **WP-21 (dev_frame / devices):** the frame (every draw kind) stamps `med.draw_t` as it draws (integration 3.7). The
  Cantor's record covers its own moves and what its decisions see.
* **WP-17 (background.py):** let `background.move` reserve a slot whose occupant holds a pending move out, so the
  out-of-world handover's two moves are made together. Until then the handover goes in turn.
* **WP-23 (alien_actions / alien_mind):**
  * call `cantor._home_v2` from `mission_home` for a v2 mission, and honour `m["false"]` in the live raid and lure
    (finding 13);
  * call `cantor.mend` from HollowRest (F1(6)'s effect needs that caller).
* **The nopreg package (decisions.md, Dec 19: the Hollow never takes a pregnant woman):** `cantor._pick_victim` (the
  out-of-world raids' and lures' pick, v1 code the v2 missions reuse with their own dice) checks only `target_ok`. It
  must also refuse the index's `preg`, there or where the taking happens (`H.abduct_record`). cantor.py is this
  package's file, so that edit comes after this branch merges, or by the coordinator's routing. No other path in
  cantor.py or alloc.py takes anyone: the v2 allocations move women the hive already holds (`target_ok` on every pick).
  Neither file has any text about pregnancy, birth or offspring.

### Deviations (the repair's)

1. **Finding 8:** out of the world the handover is made in turn, not as one chained swap. The reservation it would need
   is `background.move`'s (WP-17).
2. **Finding 5(d):** when the outgoing heart's session ends while the next heart is still on her way to her prep seat,
   she leaves at her end ("done", released: no stop), and the next heart refills the vacant Heart once her prep is
   over. She is not held past her end to wait for the prep, which would be finding 3's F3 class.
3. **The standing-move rule (5.8) is new:**
   * a woman with a move standing (a pending move or an order) is not planned again;
   * only a strictly higher priority replaces that move;
   * her exits at or under its priority are skipped.
   This keeps the Keeper's claim and the ETA, and it is what lets a failing woman out of the world reach recovery.
4. **Finding 6's scaling applies to every `roll` clause** a decision draws (exits, entries, stops) through the
   decision's rng. A rule tuned as "p a decision" keeps that meaning at the 30 s step.

### Notes

* The branch now merges into factory as a 3-way merge, not a fast-forward: factory has 30 new commits (fp/econz, the
  Dec 19 decisions and words_allow), none in these 3 files. The scratch merge is green.
* Content boundaries: the repair adds no player-facing text (test_hollow_words green). Nothing sexual, no minors
  (`target_ok` on every pick, pair and appointment), no pregnancy or birth (the Dec 19 decision: see the hand-off).
  F1(6) and D6 now hold in the code, not only in the targets.

Status log (repair, newest last):
* all 21 probes reproduced on 0984b7c; the re-issue defect found at the root of finding 8.
* ea832c7: F1(6) and D6. 5e301a7: findings 3-7, 9-12, 14 and the standing-move rule. 0893802, 2a5def5: the stand-in
  sections and A12. Mutation run: 106 of 111; 47b2c7c closes the 5; da99dbb makes the floor check merge-safe (the
  merged economy keeps its caps in its device table). Final acceptance as in the table.

## Repair round 2 (after reverdict.md, R1 to R14)

Commits: 56e28b66, 580f3408, 103c1060, 229a4c9d, d311e38e, 4817688d (the agents before), the merges of factory-next
(0e74cec1; be88ae38, then 3076f61c), 2f65699a (this one). All fourteen findings are real; every one has a check, every guard a mutant.

- R1, R2: every exit's list ends in recovery for what wore her out, rest, holding; all full: a pen on a lit deck, tag or not.
- R3, R4: taken from KITS (2f68811, 7dcaa31). The case left over in R4 (a frame halted while empty) needs no change: the
  hive's Wright starts it again unseen after 3 gh and it is used; only the Wright-less stand-in never did.
- R5: looks ahead past the next decision; a mover kept for each finished session; the move lands at her end.
- R6, R9: one waiting list for the shift, after the exits, before the needs, every woman read again; a pair goes together.
- R7: a prio-3 order stands only if it leads to usable care with her place there. R8: "ordered" is not "led out"; the real
  Heart (dev_inmost.on_free) holds the same rule. R10: the next Heart keeps her prep seat. R11 to R13 as advised. R14: checks.
- INTEG's note: hivetwin with the generator cut, seeds 5, 1, 7, 23: nothing worse than the twin. WP-28's two lines: done.

**Found in this round:** 4817688d had taken the guard off `dev_cradle.breaks`, which is on fp/wp28 only: every woman
failed to be read and no decision was made (38 reds in cantor2, more in ground, growth, fuzz, background). Guard back;
its check now runs with and without WP-28. And `check_answers` called it a fault that no rest kind is live yet (red on
factory-next since ganglion, murmur and yoke are live): it now judges where the answer really leads.

Not mine: Murmur's exit asks `dev.proc.restless`, which the Cantor cannot see (kspec/murmur.py:23, LESSON 140).
