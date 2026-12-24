# WP-06 Allocator core (ECON, I-A) - builder report (repaired after the verification)

Branch `fp/wp06` (worktree `.claude/worktrees/fp-wp06`), base `factory` @ `feec39f`; head `aaa9bde` after the repair
(the builder's head was `06c5c3b`; its report is kept as `runs/wp06/report_builder_06c5c3b.md`). 16 commits, every one
signed (gpgsig) and ending with the two attribution lines; the repair's 9: `1ab9ee9`, `cde5261`, `284a077`, `2c3464f`,
`0d804dd`, `e24aa65`, `8d0c439`, `aa52fe0`, `aaa9bde`. owncheck `--base feec39f --head fp/wp06`: CLEAN (3 files);
worktree clean, no `.pyc` touched. Merges into the current `factory` tip `d530d6f` without conflict (`git merge-tree`);
on the merged tree (exported to scratch) `test_hollow_cantor2.py --pure`, `test_hollow_registry.py`,
`test_hollow_words.py` and `test_hollow_economy.py` all pass (logs `044221_14401`, `044223_14462`, `044224_14483`,
`044229_14550`).

## Repair after the verification (verdict FAIL: 3 boundary, 4 bugs, 8 minor)

Every finding was confirmed first by re-running the verifier's probes on `06c5c3b` through `hrun wp06 light`
(`runs/wp06/logs/034355_10181_probes.log`, `034402_10265_probes2.log`, `034402_10287_probes3.log`,
`034402_10309_probes4.log`; A12 with `out/wp06/repair/prof.py`). All 15 were real. Each fix has checks that fail on
the code before it (the new test file run against scratch exports of `06c5c3b`, `1ab9ee9` and `cde5261`:
16, 11 and 3 FAIL lines respectively) and pass after; each new guard has a mutant that turns the suite red.

| # | finding | fix (commit) | proof |
|---|---|---|---|
| 1 | BOUNDARY F2: `place_one(.., "returned")` sent a recaptured escapee to the doctrine's kinds (the crowned stepmill, the orrery) | a returned/freed/any-other woman goes to rest only: the rest kinds no harsher than her last place (a niche when none), never a working, draw, crowned or distressing kind; prio 2; no niche free: None (`1ab9ee9`) | 4 checks (labor, harvest, archive with every kind built; full niche; last place); probes P1a-c gone; mutants r01b caught (r01a, the filter behind `rest_for`, equivalent) |
| 2 | BOUNDARY F1(2): a tagged swap by kind added a woman at a free place; a self-swap started a session | a swap is one in for one out (tagged or not): the incoming woman takes the outgoing woman's own place, the outgoing one leaves to rest in the same decision (why "replaced"; already moved by an exit counts), both moves paid or neither; `swap == nid` refused (`1ab9ee9`, `_appointments`) | 8 checks (Heart by dev and by kind, Orrery, self-swap tagged/untagged, no rest place, one Keeper for two moves, untagged); probes P2a-c gone; mutants m13, r02a-d caught |
| 3 | BOUNDARY F-10: ledger readings (hb, plt, plasma, titre, marrow) ignored the entry's confidence | readings read the entry's one confidence (g.c x0.8 a falter) like the grades: under 0.5 the population mean; the mean leaves out unconfident entries (`1ab9ee9`; the per-woman view became `_know`/`known_of` in `e24aa65`) | 5 checks (Orrery hb at c 0.2, Thorn titre at c 0.1, falter, the draw goes to the confident donor, the mean); probes P5a-c gone; mutants m10, r03a, r03c caught |
| 4 | BUG: a finished session went to its kind's first exit's destinations though the rule failed (Memory/Cradle onto the orrery, Echo onto the String or the crowned Stair); nothing while tagged | `_done_to` gives rest only; an exit's destinations only when its rule holds, with rest appended last (`_with_rest`: an exit always has somewhere to go); a shift kind is never an exit's destination while the rosters run (`cde5261`) | 8 checks (R1, R1 tagged, R2 with `exits()`, R3, R3b, exit to labour with and without rosters, full recovery wing); probes R1-R3 gone; mutants r04a-c caught |
| 5 | BUG A12: the bound held only on an easy snapshot; the lowest of three rounds was judged | the suite's `_worst_snap`: every one of the 60 weighed women passes the wanted kinds' gates (44 in the world, 10 hushed; 6 out of it), 40 in sessions, 47 kinds x 3 devices all free, every staffable kind wanted 0.6-1.0, droughts everywhere, the largest budget 5.10 allows (12 + 6 + 6: 23 moves), without and with a Somnarium; judged on the median of 5 rounds' medians. The allocator made ~1.7x faster with the same moves (`2c3464f`, `0d804dd`, `e24aa65`, `8d0c439`, `aa52fe0`; below) | the numbers below; mutant rA12 (a decision twice as slow) caught by A12 |
| 6 | BUG: `rosters(snap, rng, now)` read the snapshot's now for the targets (the tagged cap from the wrong group) | `shift_targets(snap, now=None)` reads the hour, the live tags and the cap's shift at now; `rosters` passes its own (`cde5261`) | 2 checks (now only as the argument, the snapshot one shift behind); probes P3, P3b gone; mutant r06 caught |
| 7 | BUG: four guards could be removed with the suite green | tests: an exit's working destination through its full gate (the cradle's 'rested' exit to the Orrery), an appointment through the full gate (the Heart at 10 h), the rosters' working group only rested (rested-lite in the hive's own drought, never tagged), no need move to a shift kind while the rosters run (`cde5261`, `guards()`) | the verifier's v13, v14, v15, v07 caught |
| 8 | minor: appointments skipped min_h and the roster gate | `_appt_ok`: never out of an active session before its min_h; a roster's woman only for an off-shift light pass (never her working or sleeping shift, never a draw) (`1ab9ee9`, tested in `284a077`) | 2 checks; probes Q1, Q2 gone; mutants r08a, r08b caught |
| 9 | minor: the rosters' moves carried via None once the budget was spent | the shift's orders name their mover (`_post`: the budget's while it lasts, else the one she needs - they wait for it): dropping them would keep last shift on the line a whole shift (`cde5261`) | 2 checks (budget 0 and partial); probe P4 gone; mutant r09 caught |
| 10 | minor: re-assignment ignored the kind's stops and bars | a woman in a stopped device past one of its stops, or barred from it, goes to rest (why "eased", prio 2) instead of another device of the kind (`284a077`) | 2 checks (Lung nausea, collusion bar); probe P6 gone; mutant r10 caught |
| 11 | minor: test gaps (apt floor on the allocate path, stay factor, move cost, the reserve's first check, renewal at a stopped device) | direct checks for each, then four more gaps the repair's own mutation sweep found (`284a077`, `aa52fe0`) | the verifier's v06, v09, v17, v18, v19 caught, plus v03, v16, v18b, v20 |
| 12 | minor: F2 on the live registry vacuous | reported as `skip` with its reason (none of the nine answer kinds is live yet; the model is the proof); it runs by itself once one is (`284a077`) | probe Q4: still no answer kind live (a fact of the registry), no longer counted as a pass |
| 13 | minor: junk snapshots raised | junk reads as defaults everywhere (None snapshot, non-string ask, junk groups, unhashable ids/kinds/halls/towns, junk waiver, care_critical, devices, doctrine); a seeded junk fuzz (120 snapshots x 8 entry points) joined the suite (`cde5261`, `284a077`) | probes3: no RAISE; junk fuzz clean over 150 seeds (`out/wp06/repair/junkhunt.py`); mutant r13 caught |
| 14 | minor: a held minor without a device was not let go | any held woman failing target_ok is let go ("not ours") whatever her record (no device, a newcomer, in a session) (`cde5261`) | 1 check; probe P7 gone; mutant r14 caught |
| 15 | minor: `view()`'s docstring of "short" | the docstring says what the code lists: wanted kinds with a place still free on the deck (`284a077`) | the existing check now matches the documented behaviour |

### A12, the numbers (finding 5)

The speed work kept the allocator's decisions identical: `out/wp06/repair/eq/equiv.py` compares the moves of the
repaired allocator with `284a077` (the last commit before the speed work) on 280 seeded decisions - the builder's
snapshots, the verifier's harsh ones, the suite's worst case, budgets 0-60, with and without droughts: 0 differ. What
changed: the candidates are indexed in the seeded rank's order; each aptitude term is a column read once a decision
(the ledger's F-10 view of each woman once, `_know`); a kind's base fits are products of columns (a full-length list,
the gate-refused zeroed); hist only for the women whose notes name the kind, stay only for the women finished in it;
ordered clauses are sums of bits over value lists where a body out of the world is NaN (the 10,000-case equality with
`kindspec.test` holds); the hours-since and derived paths read for every woman at once; when a pick finds her mover
spent, every woman needing that mover leaves the greedy at once; the population mean only when some candidate's value is
unknown; the decision setup sorts by string ids directly.

On the same snapshots, A/B on the shared box (`out/wp06/repair/eq/ab.py`, the median of 6 interleaved round medians,
CPU ms): the suite's worst case 3.81 (`06c5c3b`) -> 2.25, with a Somnarium 3.42 -> 2.10, the verifier's harsh 60-move
case 4.09 -> 2.45, the builder's old snapshot 2.13 -> 1.92.

Through `hrun wp06 light` (the verifier's probe, copied with the suite's worst case added:
`out/wp06/repair/a12_probe_r.py`, log `runs/wp06/logs/*a12_probe_r*.log`, load 0.6-1.9), the median of 3 rounds each:
builder 2.05, builder_rested 2.26, harsh (60 moves) 2.64, harsh_b24 2.20, harsh_b12 2.15, harsh_nocrit 2.20,
harsh_somn_b24 2.04, the suite's worst 2.33, worst with a Somnarium 2.14 ms - every case PASS (the verifier measured
3.05-4.29 ms OVER on `06c5c3b`).

The suite's own A12 on `aa52fe0` (5 rounds a case, one case after the other), 13 runs through `hrun wp06 light` at
load 0.7-3.3: worst case without a Somnarium 2.26-2.61 ms in 12 runs (median of the 13 runs 2.39 ms), with one
2.08-2.30 ms (median 2.19 ms). One run of the 13 (`043634_11563`) failed both cases (3.25 / 3.09 ms): its rounds read
2.46, 2.53, then 3.34, 3.31, 3.25, and 3.08-3.20 for four rounds of the second case - a burst of other work slowing
every CPU-second by ~1.35x for over a second, inside one case's whole window. `aaa9bde` interleaves the two cases round
by round (7 rounds of 40 decisions a case, the same work), so each case's rounds span the whole ~1.2 s window and a
burst must last more than half of it to move a case's median; the baseline is unchanged (back to back: 2.33-2.51 vs
2.37-2.45 ms). On `aaa9bde`, 8 runs through hrun light at load 1.4-2.0 (5 `--pure`, seeds 7, 31, 4242): 211 ok, 0 FAIL
each; without a Somnarium 2.45-2.68 ms, with one 2.28-2.45 ms (logs `044436_15702` ... `044542_16481`). The margin on
this box is ~15-20 %; a burst longer than ~0.6 s at ~1.35x can still fail a run - rerun the suite, or have the
coordinator re-baseline the bound for the shared box; on WP-22's real registry the same arithmetic applies.

### The mutation sweep

`out/wp06/repair/mutate_r.py` with `out/wp06/repair/mutants.py` (scratch copies only; a pattern not found exactly once
is refused): the builder's 23 and the verifier's 20 mutants adapted to the repaired code, and one per guard the repair
added - 64 mutants, 62 caught (log `runs/wp06/logs/043532_10953_mutate_r.log`). The two survivors are equivalent by
construction: r01a (place_one's rest filter, behind `rest_for`, which holds only rest kinds) and r05 (the stuck women
leaving the greedy one by one instead of at once: the same moves, proved on 280 decisions; only slower). The suite
skips A12 under `A12_SKIP=1` for the mutation runner's scratch runs only (it prints the skip); the A12 mutant runs it.

### Acceptance (final commit `aaa9bde`, through hrun light, from the worktree root)

```
hrun wp06 light 120 tests/test_hollow_cantor2.py --pure   (x5)    211 ok, 0 FAIL each (A12 2.45-2.68 / 2.30-2.45 ms)
hrun wp06 light 120 tests/test_hollow_cantor2.py 7 | 31 | 4242      211 ok, 0 FAIL each (A12 2.46-2.51 / 2.28-2.30 ms)
hrun wp06 light 300 tests/test_hollow_registry.py                    rc=0, 0 FAIL
hrun wp06 light 300 tests/test_hollow_words.py                       rc=0, 0 failures (alloc.py's strings scanned)
owncheck.py --base feec39f --head fp/wp06                            CLEAN (3 files)
git merge-tree --write-tree factory fp/wp06 (factory d530d6f)       clean
```
On `aa52fe0` (the same alloc.py): 13 suite runs, 12 with 0 FAIL, one with the two A12 FAILs above. The suite runs in
1.8-2.0 s (< 3 s). Local runs over seeds 1-12, 31, 4242, 909, 123457, 77: 0 failures.

### Deviations added or changed by the repair

- Builder deviation 12 is replaced: `place_one(snap, c, why)` for any why but "intake" and "failing:*" (a return, a
  release taken back...) gives rest only - a niche, or a bed no harsher than her last place - or None (she waits; the
  caller keeps v1's pen); never the doctrine's kinds.
- A swap appointment is one in for one out even without a tag (the appointment says she replaces someone): two moves,
  the outgoing woman's first (why "replaced", to rest), both paid or neither.
- An exit always has rest last (the rest kinds no harsher than the kind); a shift kind is never an exit's destination
  while the rosters run.
- The shift's moves name their mover even with the budget spent (orders wait for a Keeper).
- Re-assignment sends a woman past one of the kind's stops, or barred from it, to rest (why "eased").
- The batch exit of stuck women changes no move (equivalence above); in the builder's loop a pick of a woman with no
  mover could set the reserve's x0.3 although no draw would start - that cannot happen now.
- `D.grade`, `D.reading`, `D.apt_value` and `D.conf` are gone (no callers after the column arithmetic); the F-10 rule
  lives in `_Decision._know`.

### Notes for WP-22 (unchanged from the builder's, plus)

- A swap now yields the outgoing woman's move too; the framework executes both (the Heart's handover).
- Renewal in place still chains sessions bounded only by the entry gate (the verifier's note on Q3): set `moved_t` on
  a renewal and decide whether distressing kinds rest between sessions.
- `economy.needs` and `alloc.need_vector` still implement 5.2 twice.

---

## The builder's report (06c5c3b), updated where the repair changed it

Where this part and the repair section above disagree, the repair section holds: A12's case and judgment (the
worst case, the median of 5 rounds - not the lowest of 3), `place_one` for a return (rest, not the doctrine's
kinds: deviation 12), swaps (one in for one out with or without a tag), finished sessions (rest, never the first
exit's destinations), the rosters' movers, and the numbers of checks (211) and of mutants (64, 62 caught).

## Files (all new, all in the package's list)

| file | lines | what |
|---|---|---|
| `sentient/hollow/alloc.py` | 2589 (after the repair) | the Cantor v2's pure parts (ECONOMY 5.1-5.6, 5.10, 5.12, 8.4; integration F-1, F-3, F-10; audit F1(2), F1(4), F2, 3.4) |
| `tests/test_hollow_cantor2.py` | 1497 (after the repair) | `--pure`: A1-A7, A11, A12, F-10, F1(2), F1(4), F2, audit 3.4, determinism, purity, the view, movers, exits, place_one |
| `tests/data/registry47_model.json` | 5271 | the synthetic 47-kind registry (14 v1 rows from the live registry's gen-2 view + 33 factory rows transcribed from integration 2.1-2.3 and ECONOMY R1-R8), generated in scratch by `out/wp06/gen/make_model.py` and copied in |

## Commits

- `e2b8cce` alloc.py: the Cantor v2's pure parts (needs, wants, fit, allocate, rosters, place_one, movers, view)
- `94343d4` alloc.py: faster gates and greedy, never the Maw; the 47-kind registry model
- `92ccfc6` test_hollow_cantor2.py --pure: A1-A7, A11, A12, F-10, F1(2), F1(4), F2; alloc fixes it found
- `15e7a69` alloc.py: a finished session wherever end_t passed, real swaps only while tagged, min_h on re-assignment
- `a522571` alloc.py: exact fast readers for the gates' derived paths; A12 judged per round on the shared box
- `d7cc786` alloc.py: the hive's hour and the shifts on the game clock (day 0 begins at 06:00)
- `06c5c3b` test_hollow_cantor2.py: an exit's working destination and a roster's fill, each refused while a tag lasts

## What alloc.py provides (the API WP-22 builds on)

- `need_vector(lv)` - every formula of 5.2 (stocks with pipelines and debts, power with the anticipation, torque by day
  and night, sap with the alarm, water x2 under 0.25, pneuma, rhythm, flow (no heart -> 1.0), charge (launch, dark
  deck, else x0.4), calm/heat/nerve per deck, light, reach, the knowledge needs); junk reads as defaults.
- `wants(needs, snap)` - 5.3: main product x 1, by-product x 0.6, doctrine weight, the identity floor 0.3 under 90 % of
  the cap; never shift kinds while the rosters run, never recovery/care/holding/fixtures/transit/the Maw.
- `fit(c, k, snap)` - 5.4: gate x apt x hist x stay x move. Gate = target_ok, the entry rule, her body past none of the
  kind's stops, bars (`med.dose.bar`, `med.mob.bar` through the rows' entries, `notes.sus_t` through the collusion
  answer), no roster (the off group: light passes only, never a draw), no appointment, not moved for a need within
  2 gh, not in a session. Apt from the term vocabulary (`med.grade.<g>` and `ledger.<f>` through the ledger with F-10,
  `med.*`, `body.*`, `mind.*`, `calm`, `rested`, `skill.*`/`hands.*`, `study.*`, `stale.ledger`, `low.<term>`); an
  unknown term is a ValueError when the kinds are compiled. Term weight w: factor `1 - w + w x value` (the Orrery's
  `("calm", 0.2)` = 0.8 + 0.2 calm, integration 3.1).
- `allocate(snap, now, rng) -> [Move]` - 5.5: step 0 the floor's asks (prio 3, never refused for the budget, its mover
  named) and the exit rules (prio 2; a working destination only through its full gate); step 1 appointments (full
  gate); step 2a re-assignment out of a stopped device (same kind, `end_t` kept, never before `min_h`); step 2b the
  needs (greedy want x fit, x0.85 a pick, 0.08 threshold, the movers' budget, the recovery reserve, renewal in place
  for a finished session chosen for her own kind - no mover); step 3 finished sessions no need took -> their kind's
  exit destination or rest.
- `exits(snap, rng)`, `top_candidates(D)`, `movers(ms)` (5.10), `shift_targets(snap)` and `rosters(snap, rng)` (5.6),
  `place_one(snap, c, why)` (the v2 first station, ECONOMY 4.5), `view(snap, moves)` (5.12), `paired_ok(a, b)`
  (defy_with), `hive_hour(now)`, `shift_n(now)`, `shift_start(n)`, `live_tags(snap)`, `rosters_run(snap)`.
- `ANSWERS`, `answer(key)`, `exposure(row)`, `exposure_le(a, b)`, `check_answers(kinds)` - F2 (below).
- `Move = namedtuple("Move", "nid dest kind why prio fb via end_t")`.

## The audit findings applied

- **F1(1)/F1(4) - care-critical relaxation.** Only for the hive's own droughts as `economy.care_critical` reports them
  (water, deck:<d>, debt:<res>; never a tagged one), never while any attribution tag lasts, never below rested-lite
  (energy >= 0.5, strain <= 0.4, `med.draw_h >= 24`, evaluated by the DSL: out of the world it fails), never for a woman
  of a roster's sleeping group, and never for the Heart (F1(3): the `heart` flag relaxes nothing and the Heart is kept
  out of a lumen debt's relaxation though it makes lumen). Relaxed gate = her body past none of the kind's stops AND
  rested-lite; apt floors at 0.3. Same rules in the rosters' pool fill and working-group check.
- **F1(2) - conservation.** While any live tag lasts the hive adds no woman and no held hour: the need phase is not run
  (no new session, no renewal); re-assignment out of a stopped device keeps kind and `end_t`; an appointment goes only
  as a real one-for-one swap (the outgoing woman present at that kind and device); an exit goes only to rest, recovery
  or holding; `place_one` never picks a working kind; the rosters rotate their own groups, capped at the clock's last
  shift's working count, and take nobody from the pool.
- **F2 - answers.** `ANSWERS` keeps only fit factors, bars, parting, trust and rest. Deleted from 5.11: strike's "to
  crowned labour" (the audit), falter's "re-graded sooner" (it brought her back to the wheel sooner as an answer) and
  escape's "berths before niches" (a stasis berth's restraint as an answer; a returned woman goes back to a niche,
  `place_one(.., "returned")`). Rest destinations are computed per source: rest kinds (non-distressing holding, and the
  labour beds that harm nothing) whose exposure profile is <= the source's. `check_answers` is the registry test: it
  refuses a fit factor outside 0..1, more trust, an unknown field (a session, a destination by another name), and any
  destination that is crowned or has a harsher profile; it passes on the model and on the live registry and refuses
  the deleted crowned answer.
- **3.4 - compiled gates.** Every rule of every kind is interned into clauses (keyed by value type: the DSL keeps False
  apart from 0); each clause is evaluated once per woman per decision as a bitmask over the decision's women; a kind's
  gate is a few integer ANDs. Equality with `kindspec.test` is proved on 10,000 seeded rule x woman pairs (junk, out of
  the world, waived paths, every path shape the fast readers take) and on every entry gate of the model.

## Acceptance (through hrun light, from the worktree root)

```
hrun wp06 light 120 tests/test_hollow_cantor2.py --pure   (x5 on the final commit)   rc=0, 161 ok, 0 FAIL, 0.58-0.64 s
hrun wp06 light 120 tests/test_hollow_cantor2.py 7                                     rc=0, 161 ok, 0 FAIL, 0.59 s
hrun wp06 light 300 tests/test_hollow_registry.py                                      rc=0, 340 ok, 0 FAIL, 0.9 s
hrun wp06 light 300 tests/test_hollow_words.py                                         rc=0, 0 failures, 4.1 s
```
Logs: `runs/wp06/logs/0311*_test_hollow_cantor2.log`, `031108_27647_test_hollow_registry.log`,
`031109_27671_test_hollow_words.log` (and `summary.txt`). Local runs over seeds 1, 2, 3, 4, 5, 6, 7, 99, 12345,
777777, 20261218: 0 failures.

| acceptance item | result |
|---|---|
| A1 need vector (every 5.2 formula, pipelines, anticipation, junk) | pass |
| A2 wants, doctrine weights, identity floor on/off at 90 %, never-wanted kinds | pass |
| A3 17.9-year-old woman and a man never placed by any path (60 seeded hives: allocate, appointments, exits, rosters, place_one; fit 0 for every kind; one held is let go) | pass |
| A3 gates: entry, stops, bars, rosters, appointments, sessions, 2-gh rule | pass |
| A4 greedy, x0.85 to the 0.08 threshold (exact count), budget (world, calls, bg), hysteresis (renewal in place; a large gain moves her), floor first, exits, finished sessions, re-assignment | pass |
| A5 recovery reserve (x0.3 when a draw would leave a release with no recovery place; releases beyond 4 gh ignored; draws only) | pass |
| A6 care-critical relaxation and its bounds (F1(1), F1(3), F1(4)) | pass |
| A7 shift change: A/B/C, Somnarium bed a sleeper, targets of every line, pool fill, clock cut, no Somnarium, game-clock hours | pass |
| A11 notes change fit as 5.11 (with F2's answers); F-10 confidence/staleness/stale:alloc/falter | pass |
| A12 a decision <= 3 ms at 60 candidates x 47 kinds | pass: CPU median 2.21-2.39 ms on the final runs (wall 2.21-2.40 ms), at load average 4.9 |
| determinism (same seed and snapshot in any order -> same moves; global random untouched) | pass |
| F1(2), F1(4), F2 (registry test) | pass |
| suite < 3 s | 0.58-0.64 s |

### A12, the numbers

The case: the model's 47 kinds, every staffable kind wanted (0.4-1.0) with free places, 60 women weighed and 40 in
sessions (exits evaluated), a movers' budget of 24 moves (the greedy makes 24), a care debt (relaxation active). Each
decision is timed on its own; a round is 5 snapshots x 24 = 120 decisions; its CPU-time median is judged (wall time
printed beside it). The box is shared: a round over 3 ms is run again (at most 3 rounds) and the lowest round median is
judged - observed once, round 1 at 3.26 ms during another agent's multiprocessing world suite, round 2 2.07 ms. Final
hrun light runs (round 1 every time): CPU median 2.343, 2.263, 2.302, 2.240, 2.209, 2.391 ms; wall 2.211-2.403 ms;
p90 2.35-2.67 ms. Quiet-machine phase split (CPU ms): decision setup 0.13, exits 0.15, candidates 0.03, contexts 0.07,
gates 0.66, base fits 0.59, greedy and the rest ~0.4. Before the optimisation passes the same case took 2.8 ms.

### Mutations (plan 4.2), scratch copies only (`out/wp06/mutate.py`)

23 single mutations of alloc.py's rules, each run against the suite in its own scratch root - all 23 turn it red:
target_ok out of the need gate; needs not frozen by a tag; rested-lite out of the relaxation; the Heart relaxed by a
lumen debt; relaxation while a tag lasts; "to crowned labour" back; clauses interned by equality; no recovery reserve;
no 2-gh rule; F-10 confidence ignored; stops out of the gate; rest kinds not filtered by exposure; a fake swap accepted
while tagged; exits to working kinds while tagged; the shift number off the game clock; tagged shift targets uncapped;
pool fill while tagged; a woman past end_t still in session; re-assignment ignoring min_h; place_one working kinds while
tagged; re-assignment dropping end_t; the Maw wanted; renewal spending a mover. One equivalent mutant noted: the
Heart's exclusion in the rosters' relaxation path is unreachable (no labour line makes flow).

## Pictures

None: a pure server module with no visual output.

## Deviations (with reasons)

1. **F-10 without noise.** An unknown aptitude (confidence < 0.5, stale, a stale:ledger t = 0, a stale:alloc effect)
   reads as the population mean (the fresh confident readings of the decision's women, or `snap["ledger_mean"]`) with no
   seeded noise: integration F-10 ("the population mean - the gentlest default") overrides ECONOMY 5.4's "mean +- noise";
   ties among unknowns break by the seeded shuffle. A ledger entry with no `c` reads as a full test (c = 1).
2. **5.11's answers under F2.** Besides "to crowned labour", falter's "re-graded sooner" and escape's "berths before
   niches" are gone (see F2 above); falter keeps "her ledger trusted x0.8 a count" (capped at two counts).
3. **The shift clock on the game clock.** `shift_n(now) = floor((now / GAME_HOUR + 6) / 8)` and `hive_hour(now) =
   (now / GAME_HOUR + 6) % 24`: the game clock's day 0 begins at 06:00 (sim/clock.py), and ECONOMY 5.6's labels (A
   00-08, B 08-16, C 16-24 hive time) need the offset that its formula `int(now / (8 x GAME_HOUR))` lacks; the merged
   economy (WP-05 repair, 6adae14) reads the hour the same way. Tested against `sentient.sim.clock.Clock`.
4. **Who the needs move.** Candidates are finished sessions (first), newcomers and women holding - never a woman in an
   active session (5.5's `min_h` rule taken to its end: a session ends by its `end_t`, an exit or the floor). A woman
   still marked in session past her `end_t`, or asked "done", is a finished one. The stay factor x1.15 applies to her
   finished session's own kind, and choosing it renews her where she is (a Move to her own device, `via` None). The
   design's "0.6 within 2 gh of her last move" is subsumed by the absolute 2-gh rule (A4 tests the rule).
5. **Re-assignment** (a step the audit's "re-assignment within the roster" needs): a woman in a session whose device is
   stopped, jammed, faulted or broken goes to another device of the same kind with her `end_t` kept (`Move.end_t`),
   never before her session's `min_h`; allowed with or without a tag.
6. **The recovery reserve counts the draws it starts**: the x0.3 applies at once when the free recovery places are
   fewer than the draws ending within 4 gh, and the moment a counted draw (a session of at most 4 gh) would leave one
   more release than places - so the reserve is kept, not overrun by one. Once a decision.
7. **The exposure profile (F2's test)** is derived from the KindSpec fields so it works on any registry: a working
   session's planned hours, a crown, `distressing` (D8), exertion above rest (0.05), the strongest painful and other
   touch, and each med/body field's harmful rate (tone left out: it falls everywhere a body is still - the outside
   drift; hygiene, stamina, consciousness are care or the floor's). Componentwise order.
8. **F1(2) is hive-wide**: any live tag freezes the added work (the audit's indirect chains run through stocks and
   lines a scoped rule would miss). The care moves (floor, exits to rest and recovery, re-assignment, real swaps, the
   rosters' own rotation) go on.
9. **The model's Vigil and Ganglion are "session" kinds** (5.6: "chosen by the allocator as wants with session.kind ==
   session"), not R3's "shift (8 gh)"; the allocator staffs whatever the real rows declare (the device packages decide).
10. **A12 judged on CPU time per round** (up to three rounds, the lowest median) - the coordinator's "median of
    repeated runs" on a shared box; wall time is always printed beside it.
11. **`need_vector` is alloc's own pure copy of 5.2** (WP-05's `economy.needs(H, hive)` computes the same from the
    hive): alloc may not import the economy (the coordinator's note), and A1 needs the formulas world-free. Known
    differences: `economy.needs` adds 2.5.2's "a brown-out release this game hour -> power 1.0" and has no launch term;
    `need_vector` has the launch term and per-kind fill comes from the levels. WP-22 should feed one from the other.
12. **`place_one(snap, c, why)` is pure** (ECONOMY 4.5 sketches `alloc.place_one(H, hive, nid, "intake")`): the
    Cantor or WP-30 builds the snapshot. An intake goes to the Lavage when it can take her, then the Carousel, then
    holding; while a tag lasts, holding.
13. **`capacity` does not decide what is staffed** (the Carousel, Lavage, Drover and Consoler hold nobody for the
    capacity count); the Maw (the `intake` hook) is never a want.
14. **kindspec internals.** For exact DSL semantics the gates reuse kindspec's `_getter`, `_get`, `_fin`, `_OPF`,
    `_MISSING`, `_hours_since` and `path_default` (kindspec.py is WP-03's, not mine to extend); the randomized
    equality test guards the coupling.

## Notes for the verifier

- Start with `tests/test_hollow_cantor2.py --pure [seed]`; every check prints its numbers. The A12 line prints each
  round. Mutations: `PYTHONDONTWRITEBYTECODE=1 python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp06/mutate.py <worktree> [names...]`
  (scratch copies only; refuses a pattern that does not apply).
- The model (`tests/data/registry47_model.json`) is synthetic: the 33 factory rows follow integration 2.1-2.3 and
  ECONOMY R3/R4 but are not the real KindSpec rows (WP-31 and the device packages write those); a few model choices are
  judgment calls (the Thorn's apt weight 0.5, the Palate's and Mirror Hands' skill weights, the Shelf Ward
  non-distressing, the Somnarium's light straps as pressure 0.05).
- `alloc` imports only `kindspec` and the package's `target_ok` (a clean-interpreter test proves it); no clock, no
  global random, no file.

## Notes for the coordinator and WP-22

- The snapshot contract is in alloc.py's docstring (women, devices, tags, care_critical, shift, movers, appointments,
  ledger_mean, study, stale_alloc, levels or needs or wants). `tags` takes `economy`'s `eco["sab"]` as it is (merged
  records with `until`); `care_critical` takes `economy.care_critical(hive)`.
- `Move.end_t`: a re-assignment must be put in with that `end_t` (never later; F-1). A Move whose `dest` is her own
  device renews her session there (no Keeper). A Move with `dest` None and why "not ours" lets go a woman the hive may
  not hold (target_ok failed) - the framework's G4 should make it unreachable.
- Appointments: `{"nid", "kind" | "dev", "why", "prio", "swap"}` - while a tag lasts only a swap whose outgoing woman is
  in the snapshot at that kind (and device) goes. The Heart's handover and F1(3)'s full gate are WP-22's; the inmost
  row's entry carries the full gate and relaxation never touches it.
- `hive["notes"]` writers (WP-22) should use `answer(key)`; a "replaced"/"parted" answer is asked through a woman's
  `ask`, and `exits` sends her to `rest_for(kind)`.
- A12 on the real registry (once WP-31's rows exist) is WP-22's acceptance; this package measured the 47-kind model.
