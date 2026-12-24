# WP-06 Allocator core (ECON, I-A) - verifier's verdict

**FAIL** - 3 boundary findings, 4 bugs, 8 minor findings.

Branch `fp/wp06` @ `06c5c3b`, base `factory` @ `feec39f`. The verifier's worktree was a fresh detached one
(`.claude/worktrees/v-wp06`), removed when the verification ended. Every run went through
`hrun wp06-v light ...` from that worktree. The logs are in `runs/wp06-v/logs/` and the probes in `runs/wp06/verify/`
(`probes.py`, `probes2.py`, `probes3.py`, `a12_probe.py`, `a12_profile.py`, `mutate_v.py`, `mutate_builder_copy.py`).
Mutation copies were written to `out/wp06-v/mut` and `out/wp06-v/mutb`.

## What holds (checked, fine)

- **Commits:** all 7 are signed (one `gpgsig` each). Every message says what and why and ends with the two
  attribution lines.
- **Ownership:** owncheck against `runs/wp06/allow.txt` is CLEAN (3 new files). No `.pyc` was touched and the
  worktree is clean.
- **Merges:** the branch merges into the current `factory` tip `8214747` without conflict. On the merged tree
  (`--no-commit`, scratch) these all pass: `test_hollow_cantor2.py --pure`, `test_hollow_registry.py`,
  `test_hollow_words.py` and `test_hollow_economy.py`.
- **Acceptance suite** (161 ok, 0 FAIL, 0.57-0.6 s): passes on seeds 20261218, 31, 4242, 909, 123457 and 77.
  `test_hollow_registry.py`: 0 FAIL. `test_hollow_words.py`: 0 FAIL.
- **A3 (adults only):** every path calls `target_ok` again: the needs, the exits ("not ours"), the appointments,
  re-assignment, renewal, the rosters (`_keep` and the pool), `place_one` and `fit`. My mutations v01-v04 (removing
  each check) are all caught.
- **Need vector, wants and constants:** `need_vector` matches every formula of 5.2. `wants` matches 5.3. The constants
  match Appendix A.
- **F1(1) and F1(4):** relaxation happens only for the hive's own droughts, never while a tag lasts, never below
  rested-lite, never for the sleeping group and never for the Heart.
- **F1(2):** holds for the needs, the exits' destinations, `place_one` and the rosters' pool. The exception is the
  rosters' pool when `now` comes only as an argument (finding 5).
- **F2:** "to crowned labour", "re-graded sooner" and "berths before niches" are gone. The rests are checked against
  exposure profiles.
- **Determinism and purity:** there is no clock and no global random. Without an rng, kindspec's `roll` reads 1.0.
- **Compiled gates:** they equal `kindspec.test`, the audit 3.4 check.
- **The builder's 23 mutations,** re-run in my scratch: all are caught.
- **Model rows:** the Lavage and the Thorn draw no water. The Heart's entry is the full gate (rested, fed, warm,
  nerve 0.5, held 48 h). Slots, decks and halls were spot-checked against integration 2.1.
- **Strings:** I read every string in `alloc.py`, the model JSON and `doc_delta.md`. None is sexual or reproductive,
  none involves nudity or wetness, none puts a minor near a device, and none is gore.

## Findings

### 1. BOUNDARY (F2) - `place_one(.., "returned")` sends a recaptured escapee straight into crowned labour or a draw

- **Where:** `sentient/hollow/alloc.py:2084`, `order = plan.resolve_to(("@wants",), D.doctrine) + plan.holding`, for
  every `why` other than "intake" and "failing:*".
- **What happens:** `resolve_to("@wants")` lists the doctrine's own capacity kinds before any niche:
  - labor: galvanic, stepmill, galley, yoke, loom, dynamo (stepmill, galley, loom and dynamo are crowned);
  - harvest: orrery, spinneret, thorn, bellows, bloom, frame, cocoon.
- **Evidence** (probe P1, log `runs/wp06-v/logs/032344_1050_probes.log`):
  - Labor hive with a free Endless Stair and a free Shelf Ward: `place_one(.., "returned")` gives a move to
    `stepmill` (crowned, prio 1). The same woman with "intake" goes to `shelfward`.
  - Harvest hive: `orrery`.
  - "freed": `stepmill`.
- **Why it is wrong:** the docstring and the report both say "a returned woman goes back to a niche like anyone".
  v1 sends a captive taken back to a pen first (`alien_mind._dest_for`). The audit's F2 says an answer to
  resistance never sends her to a harsher kind or puts a crown on her. An escape is resistance, and a player's release
  or rescue can end in recapture, so this path brings back the deleted crowned-labour sanction. It also skips the
  wants, the 0.08 threshold, the 2-gh rule and the recovery reserve.
- **Why the test misses it:** the test (`tests/test_hollow_cantor2.py:780-783`) builds only a berth and a shelf, so no
  doctrine kind can take her.
- **Fix:**
  - A returned or freed woman goes to holding or rest first (a non-distressing holding kind no harsher than her last
    place). She never goes directly to a working, draw or crowned kind; the needs may place her later through the
    normal gates.
  - Add tests: a labor hive with a stepmill and a harvest hive with an orrery must both give `shelfward` for
    "returned" (and for any other why).

### 2. BOUNDARY (F1(2)) - a tagged "swap" appointment named by kind adds a woman; a self-swap starts a new session

- **Where:** `sentient/hollow/alloc.py:1616-1627`. While tagged, the code checks only that the swap woman is at that
  kind (and at that device when one is given). For a kind-named appointment, `dest = D.place(c, k)` then takes a free
  place.
- **Evidence** (probe P2):
  - P2a. Tag live; `old` in session at `inm1`; `inm2` free; appointment `{"nid": "new", "kind": "inmost", "swap":
    "old"}`. Result: `Move(new -> inm2)`, and `old` is not moved, so one more woman is held while the tag lasts.
  - P2b. The same with the Orrery (`inc -> ory2`, `out` stays).
  - P2c. `{"nid": "old", "kind": "inmost", "swap": "old"}`: `old -> inm2`, a fresh session (`end_t` None) for a woman
    already in session.
- **Why the test misses it:** the test (`:714-725`) covers only a dev-named swap, a ghost swap and a no-swap
  appointment.
- **Fix:**
  - While a tag lasts, a swap's destination must be the outgoing woman's own device (`dest = out["dev"]`, the same
    kind).
  - Refuse `swap == nid`.
  - Either emit the outgoing woman's move to rest in the same decision, or refuse unless the outgoing woman is moved.
  - Add tests: a kind-named swap and a self-swap must both give no added held woman.

### 3. BOUNDARY (F-10 / CONTROLS 4.1.1) - ledger readings ignore the confidence, so an uncertain blood reading wins a draw

- **Where:** `alloc.py:1091-1098`. `reading()` applies staleness and stale:alloc but never the confidence `c`.
  `grade()` (`:1075-1089`) applies it only to `med.grade.*` terms.
- **Who is affected:** the aptitudes of all six draw kinds are ledger readings. In the model: the Orrery
  `ledger.hb`, the Spinneret `plt`, the Bellows and the Frame `plasma`, the Thorn `titre`, the Bloom `marrow`.
- **Why it matters:** integration 3.6 gives the ledger a single `c` (in `g`), "scaled by the dials' fractions"
  (F-10). CONTROLS 4.1.1's `lancet` care dial makes "the blood readings carry less confidence". It also says
  "Calibration dials never re-route anyone to harder work: an uncertain reading makes the Cantor use its gentlest
  default (`fit` treats a reading with confidence under 0.5 as unknown)".
- **Evidence** (probe P5):
  - Orrery fit: confident hb 0.0 gives 0.96; hb 0.0 at c 0.2 also gives 0.96; unknown (the mean) gives 0.48.
  - Thorn: titre 1.0 at c 0.1 gives 0.95, against the mean's 0.7125.
  - `allocate` gives the single Orrery place to the woman with the c 0.2 reading over a confident average donor.
- **Why the tests miss it:** they check confidence only with `grade.mind` at the Lattice.
- **Fix:**
  - In `reading()`, apply the entry's confidence (`g.c` x the falter trust) exactly as `grade()` does: under 0.5,
    read the population mean.
  - Add tests for the Orrery's `ledger.hb` and the Thorn's `titre` at c < 0.5.

### 4. BUG - a finished session goes to its kind's first exit's destinations though that exit's condition failed: Echo, Memory and Cradle women go straight into draws or crowned labour, with no want

- **Where:** `alloc.py:1518-1522` (`_done_to`) and `:1512-1513`. Step 3 (`:1663-1676`) sends any finished session
  that no need took to the destinations of `kd.exit_rules[0]`, without testing that rule.
- **The kinds hit:** for the v1 kinds in every v2 hive whose exits read `("@wants", ...)` (`memory`, `echo` and
  `cradle`), `resolve_to("@wants")` is the doctrine's working kinds:
  - harvest: orrery, spinneret, thorn, bellows, bloom, frame, cocoon;
  - labor: galvanic, stepmill, galley, yoke, loom, dynamo.
- **What step 3 skips:** each such move goes at prio 2 through `_best_dest` with no want, no 0.08 threshold and no
  recovery reserve. For labour it also goes outside the rosters (5.3/5.6: "shift kinds are staffed by the rosters,
  never by allocate").
- **What is and is not at fault:** when the exit's own condition holds (the reading is complete, the voice is kept,
  she is rested), going to `@wants` is the row's exit and is not this finding. The fault is using those destinations
  when the condition failed.
- **Evidence** (`runs/wp06/verify/probes4.py`, logs `runs/wp06-v/logs/033708_7432_probes4.log` and
  `033749_7703_probes4.log`):
  - R1: a Memory Loom session past `end_t`, wants `{}`, harvest: a move to the `orrery`.
  - R2: a Hush Cradle stay asked done while her cradle's own "rested" exit is NOT met (strain 0.3, hush 0.1), wants
    `{}`: a move to the `orrery`. `exits()` lists `('orrery', ... 'cocoon'), 'done'` for her. A woman not recovered
    leaves recovery for a blood draw.
  - R3/R3b: a finished Echo session, labor hive, rosters running (a Somnarium built), wants `{}`: a move to
    `galvanic`. With no String built it goes to `stepmill` (crowned): a shift kind staffed outside the rosters, a
    crown with no need.
  - R1 tagged: the same Memory woman gets no move at all although a niche is free. There is no rest fallback, so she
    is held past `end_t` while the tag lasts, which F3's `held_after` forbids a player's effect to raise.
- **Fix:**
  - A finished session that no need took goes to rest: the first exit's destinations only when that exit's rule holds
    (it is then an exit, step 0). Otherwise rest (`plan.rest_for(k)` or holding), and never a working kind.
  - Always give rest as the last fallback, so a finished woman is never left in her device for want of a working
    destination.
  - Add tests for R1, R2, R3 and the tagged case.

### 5. BUG (A12) - the 3 ms bound holds only on an easy snapshot

- **The test's case:** its "worst case" (`tests/test_hollow_cantor2.py:960-990`) draws random states. 40% of the
  women are out of the world, deficits and strain are random and many readings have c 0.4, so most gates fail and few
  (woman, kind) pairs are weighed.
- **How it is judged:** the test takes the lowest median of up to 3 rounds (`:1022-1030`), not the median of
  repeated runs.
- **My measurements** (CPU-time medians of 120 decisions a round, 3 rounds, hrun light, load 1.4-1.6;
  `runs/wp06-v/logs/032434_1236_a12_probe.log`, `032449_1288_a12_probe.log`, `032602_2133_a12_probe.log`, `032608_2160_a12_probe.log`):

  | case | CPU median per decision |
  |---|---|
  | the builder's snapshot | 2.05-2.29 ms (one run 2.95 / 3.07 / 2.96) |
  | the same snapshot, but each weighed woman in the world, rested, fed and with a fresh confident ledger so her gates pass | **3.05-3.17 ms** |
  | all 60 pass, no Somnarium | **4.13-4.25 ms** (40 moves) |
  | the same with a 12-move budget | **4.13-4.29 ms** |
  | the same with no droughts | **4.10-4.12 ms** |
  | with a Somnarium, 12 moves | **3.74-3.84 ms** |

- **Profile:** `base_fits`, `apt_value` and `hist` per (woman, kind) pair dominate.
- **Fix:**
  - Make A12's snapshot the real worst case (every weighed woman passes the wanted kinds' gates; with and without a
    Somnarium) and judge the median of rounds.
  - Bring the decision under 3 ms. For example: weigh fits lazily per kind with a cheap upper bound (want x max apt)
    and stop once it cannot beat the current pick; precompute `hist` once per woman; keep only the top budget+1
    candidates per kind (`heapq.nlargest`) instead of sorting full lists.
  - Or have the coordinator re-baseline the bound.

### 6. BUG (F1(2) via the API) - `rosters(snap, rng, now)` ignores its `now` for the targets

- **Where:** `alloc.py:1956` calls `shift_targets(snap)`. That reads `snap["now"]` (0 when absent) for the hour
  (`:1886`), for `live_tags` (`:1926`) and for the cap's shift number (`:1928`). The rosters themselves use `D.now`.
- **Evidence** (probe P3; tag live; the last shift had 1 worker and this shift's group has 3 ready):
  - `now` in the snapshot: 1 sent to work.
  - The snapshot without "now" and `now=T` as the argument: 3 sent to work (targets `{'galley': 3}`).
  - The snapshot's now one shift behind the argument: also 3.
- **Fix:** give `shift_targets` (and the `live_tags` call in it) a `now` parameter, pass `D.now` from `rosters`, and
  add a test with `now` given only as the argument.

### 7. BUG (proof missing for safety guards) - four guards can be removed and the suite stays green

These are scratch mutations in `out/wp06-v/mut` (log `runs/wp06-v/logs/032928_3874_mutate_v.log`). Each one
survives:

- **v13:** an exit's working destination taken without `_work_ok`, the full gate. The test comment at `:403` ("a
  drained woman never led onto a draw") is never exercised: no case has a free working destination she fails.
- **v14:** appointments without `_work_ok`. This is the mechanism F1(3) relies on (a replacement heart passes the
  full gate), and no test has an appointment for a woman who fails the gate.
- **v15:** the rosters send the working group to work without `_rested_for`, the rested check and the F1(4) bound.
- **v07:** `_needs` staffs shift kinds while the rosters run when the wants are given explicitly (5.3: "never by
  allocate").

Plan 4.2 asks for every framework rule to be shown failing without its guard.

**Fix:** add tests:
- an exit whose first destination is a free working kind she fails the gate of goes to the next destination;
- an appointment for a woman who fails the kind's entry (the Heart with `held_h` 10) gives no move;
- a working-group woman with strain 0.5 is not sent to work (and in a drought only through rested-lite);
- explicit wants for labour with a Somnarium built give no `need:` move to a shift kind.

### 8. MINOR - appointments skip 5.5's `min_h` rule and the roster gate

**Evidence** (probe Q1/Q2, `runs/wp06-v/logs/032809_3034_probes2.log`):
- Q1: an appointment takes a woman out of an active Lattice session 0.2 gh into it (`min_h` 0.5) and puts her
  straight into a Thorn press.
- Q2: an appointment pulls a roster's working woman off her shift mid-shift.

5.5 says "never out of an active session whose min_h has not passed" (only exits and the floor are excepted), and 5.4
says "not on a roster (unless the move is the roster's)".

**Fix:** in step 1, refuse a woman in an active session before its `min_h`, and a working-group woman unless the
appointment is the roster's own move.

### 9. MINOR - `rosters()` spends the budget but ignores it, so its moves can carry `via` None

**Where:** `alloc.py:1996-1998` and `:2035-2037`: the result of `_spend` is ignored.

**Evidence** (probe P4): with a budget of 0, the moves come out as `('b1', 'somnarium', 'to sleep', None)` and
`('a1', 'galley', 'to work', None)`. The Move docstring defines `via` None as "no mover - she stays where she is".

**Fix:** name the mover (`via or D.mover(c)`, as the floor's moves do), or stop at the budget like the other steps.

### 10. MINOR - re-assignment checks neither the kind's stops nor its bars

**Where:** `alloc.py:1636-1657`.

**Evidence** (probe P6): a Lung woman past its nausea stop (0.5 >= 0.4; no exit rule fires) is moved into another
Lung to continue with her `end_t` kept.

**Fix:** if her body is past one of the kind's stops (or she is barred), send her to her exit or to rest instead.

### 11. MINOR - test gaps outside the safety rules

These mutations survive:
- v06: the apt floor in the allocate path's `base_fits`. Only the single-pair `base_fit` is tested, through `fit()`.
- v09: the stay factor is not isolated by the hysteresis test.
- v18: the move cost (0, 0.05, 0.12, 0.25).
- v19: the reserve's initial `free_rec < releases` check.
- v17: renewal at a stopped or jammed device. This was caught only because A12 timed out at 3.098 ms, which also
  shows how thin A12's margin is.

**Fix:** add direct checks for each.

### 12. MINOR - F2's registry test on the live registry is vacuous

**Evidence** (probe Q4): none of the nine answer source kinds (lung, galvanic, lattice, lexicon, mindseye, ganglion,
murmur, yoke, carousel) is live, so `check_answers(None) == []` (`tests/test_hollow_cantor2.py:748`) proves nothing.

**Fix:** run `check_answers` over every SPECS row (the stubs once WP-31 lands), or drop the claim until the kinds go
live.

### 13. MINOR - junk snapshots raise instead of reading as defaults

**Evidence** (probe Q7/probes3, log `032842_3577_probes3.log`):
- `allocate(None)`: `alloc.py:1574`;
- a non-string `ask` (3): `:1491`, `ask.startswith`;
- a `None` roster group from a saved record: `:1951`;
- an unhashable nid: `:999`;
- a list as an appointment's kind or dev: `:1613`.

These come from the Cantor's own records (saved JSON), so one bad record stops every decision of that hive.

**Fix:** guard the types: `str(ask)`, skip non-list groups, skip unhashable ids and kinds.

### 14. MINOR - a held minor or man is let go only when her record names a device

**Where:** `alloc.py:1484-1486` requires `c.get("dev") is not None`.

**Evidence** (probe P7): a 17-year-old holding at the Shelf Ward with no `dev` id gets no "not ours" move. G4 should
make this unreachable.

**Fix:** let go any held woman who fails `target_ok`, whatever her `dev`.

### 15. MINOR - the docstring of `view()`'s "short" does not match the code

`alloc.py:2104` says "kinds wanted with no place filled", but `:2135` lists every wanted kind with any free place.
Probe Q6: the Orrery is listed with 1 of 2 places held.

**Fix:** align the docstring and the code.

## Notes (no change asked of this package)

- **Renewal in place (deviation 4):** a finished session can be renewed at the same device decision after decision,
  bounded only by the kind's entry gate. Probe Q3: a finished 8-gh Lung session is renewed rather than following R3's
  "8 gh -> niche". This is design-sanctioned (5.4's stay at "the device she is in"), but WP-22 should set `moved_t`
  on a renewal and the coordinator may want R3's time exits honoured for distressing kinds.
- **`need_vector` and `economy.needs`** implement 5.2 twice (deviation 11). WP-22 should feed one from the other.
- **A12 on the real registry** is WP-22's. Finding 5 should be settled first, because the real rows will not be
  cheaper than the model's.
