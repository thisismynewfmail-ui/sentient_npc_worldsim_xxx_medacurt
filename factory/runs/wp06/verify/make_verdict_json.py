"""Writes runs/wp06/verdict.json (the verifier's structured verdict, the exact object returned)."""
import json

V = {
    "verdict": "FAIL",
    "findings": [
        {
            "kind": "boundary",
            "problem": "F2: place_one(snap, c, 'returned') - and every why other than 'intake' or 'failing:*' - sends a recaptured escapee straight into the doctrine's own working kinds before any niche: crowned labour in a labor hive (stepmill, galley, loom, dynamo), a blood draw in a harvest hive (orrery first). The audit's deleted sanction ('to crowned labour') returns as the hive's answer to an escape. The move also skips the wants, the 0.08 threshold, the 2-gh rule and the recovery reserve. The docstring and the report say 'a returned woman goes back to a niche like anyone', and v1 sends a captive taken back to a pen first (alien_mind._dest_for).",
            "evidence": "alloc.py:2084 order = plan.resolve_to(('@wants',), D.doctrine) + plan.holding. Probe P1 (runs/wp06-v/logs/032344_1050_probes.log): labor hive with a free stepmill and a free shelfward, place_one(..,'returned') -> Move kind 'stepmill' (crowned=True, prio 1); the same woman with 'intake' -> shelfward; harvest hive -> 'orrery'; why 'freed' -> 'stepmill'. The test (tests/test_hollow_cantor2.py:780-783) builds only a berth and a shelf, so no doctrine kind can take her.",
            "fix": "Send a returned or freed woman (any why but intake and failing) to holding or rest first: a non-distressing holding kind no harsher than her last place, never a working, draw or crowned kind directly. The needs may place her later through the normal gates. Add tests: a labor hive with a stepmill built and a harvest hive with an orrery built both give shelfward for 'returned' and for any other why."
        },
        {
            "kind": "boundary",
            "problem": "F1(2): the 'one in for one out' swap guard has holes. While a tag lasts, an appointment named by kind with a swap puts the incoming woman at a FREE place of that kind while the outgoing woman stays in her session, so one more woman is held. An appointment whose swap is the woman herself starts her a fresh session at another device.",
            "evidence": "alloc.py:1616-1627: while tagged the code checks only that the swap woman is at kind k (and at the device when one is named), then takes dest = D.place(c, k), a free place. Probe P2 (log 032344_1050_probes.log), tag live: (a) old in session at inm1, inm2 free, {'nid':'new','kind':'inmost','swap':'old'} -> Move(new->inm2) and old is not moved; (b) the same with the orrery (inc->ory2, out stays); (c) {'nid':'old','kind':'inmost','swap':'old'} -> old->inm2 with end_t None. The F1(2) test (:714-725) covers only a dev-named swap, a ghost swap and no swap.",
            "fix": "While tagged: the destination of a swap must be the outgoing woman's own device (dest = out['dev'], the same kind); refuse swap == nid; emit the outgoing woman's move to rest in the same decision, or refuse unless she is moved. Add tests for a kind-named swap and a self-swap: no added held woman."
        },
        {
            "kind": "boundary",
            "problem": "F-10 is applied only to med.grade.* terms. The ledger readings - the aptitudes of all six draw kinds (orrery ledger.hb, spinneret plt, bellows and frame plasma, thorn titre, bloom marrow) - ignore the ledger's confidence c. So an uncertain blood reading, which the Carousel's lancet care dial produces ('the blood readings carry less confidence'), is read as exact and can win a draw. CONTROLS 4.1.1 requires 'Calibration dials never re-route anyone to harder work: ... fit treats a reading with confidence under 0.5 as unknown'. Integration 3.6/F-10 gives the ledger one c (in g) scaled by every dial's fraction.",
            "evidence": "alloc.py:1091-1098 reading() checks staleness and stale_alloc but never c; grade() (:1075-1089) applies c. Probe P5 (log 032344_1050_probes.log): orrery fit with a confident hb 0.0 = 0.9600, with hb 0.0 at c 0.2 = 0.9600, unknown (the mean) = 0.4800; thorn titre 1.0 at c 0.1 = 0.95 against the mean's 0.7125; allocate gives the only orrery place to the c 0.2 woman over a confident average donor. The F-10 tests use only grade.mind at the Lattice.",
            "fix": "In reading(), apply the entry's confidence (g.c times the falter trust) exactly as grade() does, reading the population mean under 0.5. Add tests for the orrery's ledger.hb and the thorn's titre at c < 0.5."
        },
        {
            "kind": "bug",
            "problem": "A finished session that no need took goes to the destinations of its kind's FIRST exit rule even though that rule did not hold (_done_to). For the v1 kinds in every v2 hive whose exits read ('@wants', ...) - memory, echo and cradle - that means the doctrine's working kinds at prio 2, with no want, no 0.08 threshold and no recovery reserve, and for labour outside the rosters: a woman not rested leaves the Hush Cradle for a blood draw; a finished Echo session goes onto the crowned Endless Stair. While a tag lasts the same woman gets no move at all although a niche is free: there is no rest fallback, so she is held past end_t (F3's held_after).",
            "evidence": "alloc.py:1512-1513 and 1518-1522 (_done_to uses kd.exit_rules[0][1]); step 3 at 1663-1676. Probes R1-R3 (runs/wp06/verify/probes4.py; logs runs/wp06-v/logs/033708_7432_probes4.log and 033749_7703_probes4.log): R1 a Memory Loom session past end_t, wants {}, harvest -> 'orrery' 'done' prio 2; R2 a Hush Cradle stay done while the cradle's own rested exit fails (strain 0.3, hush 0.1), wants {} -> 'orrery', and exits() lists ('orrery'..'cocoon'),'done'; R3 a finished Echo session in a labor hive with a Somnarium built (rosters_run True), wants {} -> 'galvanic', and with no String built -> 'stepmill' (crowned); R1 tagged -> no move with a free shelfward.",
            "fix": "A finished session no need took goes to rest: use an exit's destinations only when its rule holds (it is then an exit, step 0), else rest_for(k) or holding, never a working kind. Always keep rest as the last fallback so nobody is left in a device for want of a working destination. Add tests for R1, R2, R3 and the tagged case."
        },
        {
            "kind": "bug",
            "problem": "A12 (<= 3 ms a decision at 60 candidates x 47 kinds) holds only on an easy snapshot. The test's 'worst case' (tests/test_hollow_cantor2.py:960-990) draws random states: 40% of the women out of the world, random deficits and strain, many c 0.4 readings. Most gates fail, so few pairs are weighed. The test also judges the LOWEST median of up to 3 rounds (:1022-1030), not the median of repeated runs. When the weighed women pass their gates a decision exceeds 3 ms on this machine.",
            "evidence": "Verifier probes through hrun light at load 1.4-1.6 (runs/wp06/verify/a12_probe.py; logs runs/wp06-v/logs/032434_1236_a12_probe.log, 032449_1288_a12_probe.log, 032602_2133_a12_probe.log, 032608_2160_a12_probe.log), CPU-time medians of 120 decisions a round, 3 rounds each: the builder's snapshot 2.05-2.29 ms (one run 2.95/3.07/2.96); the same snapshot with each weighed woman in the world, rested, fed and with a fresh confident ledger 3.05-3.17 ms; all 60 passing with no Somnarium 4.13-4.25 ms (40 moves), with a 12-move budget 4.13-4.29 ms, with no droughts 4.10-4.12 ms, with a Somnarium and 12 moves 3.74-3.84 ms. The profile (a12_profile.py) is dominated by base_fits, apt_value and hist per (woman, kind) pair.",
            "fix": "Make A12's snapshot the real worst case (every weighed woman passes the wanted kinds' gates; with and without a Somnarium) and judge the median of rounds. Bring the decision under 3 ms: weigh fits lazily per kind behind a cheap upper bound (want x max apt) and stop once it cannot win; compute hist once per woman; keep the top budget+1 per kind (heapq.nlargest) instead of sorting full lists. Or have the coordinator re-baseline the bound."
        },
        {
            "kind": "bug",
            "problem": "rosters(snap, rng, now) ignores its now for the targets. shift_targets(snap) reads snap['now'] (0 when absent) for the hour, for live_tags and for the shift number of F1(2)'s cap, while the rosters themselves use D.now. With now given as the argument (the documented signature), the tagged cap is taken from the wrong group and more workers are sent than last shift had while a tag lasts.",
            "evidence": "alloc.py:1956 targets = shift_targets(snap); :1886 hive_hour(snap.get('now')); :1926 live_tags(snap); :1928 shift_n(snap.get('now')). Probe P3 (log 032344_1050_probes.log), tag live, last shift 1 worker, this shift's group 3 ready: snapshot with now -> 1 to work; snapshot without 'now' and now=T as the argument -> 3 to work (targets {'galley': 3}); the snapshot's now one shift behind the argument -> 3.",
            "fix": "Give shift_targets a now parameter (used for the hour, shift_n and live_tags), pass D.now from rosters, and add a test with now given only as the argument."
        },
        {
            "kind": "bug",
            "problem": "Four safety guards have no test: each can be removed and the suite stays green (plan 4.2 requires every framework rule to be shown failing without its guard). They are the full gate on an exit's working destination ('a drained woman never led onto a draw', the comment at tests/test_hollow_cantor2.py:403, is never exercised), the full gate on appointments (what F1(3)'s replacement heart relies on), the rosters' rested check on the working group (the F1(4) bound included), and the needs never staffing shift kinds while the rosters run (5.3).",
            "evidence": "Scratch mutations (runs/wp06/verify/mutate_v.py, copies in out/wp06-v/mut, log runs/wp06-v/logs/032928_3874_mutate_v.log), all SURVIVED: v13 exits skip _work_ok; v14 appointments skip _work_ok; v15 the rosters' working group sent without _rested_for; v07 _needs staffs shift kinds while the rosters run (with explicit wants).",
            "fix": "Add tests: an exit whose first destination is a free working kind she fails the gate of goes to her next destination; an appointment for a woman failing the kind's entry (the Heart with held_h 10) gives no move; a working-group woman with strain 0.5 is not sent to work (and in a drought only through rested-lite); explicit wants for labour with a Somnarium built give no need: move to a shift kind."
        },
        {
            "kind": "minor",
            "problem": "Appointments skip 5.5's min_h rule and 5.4's roster gate. An appointment pulls a woman out of an active session before its min_h, and a roster's working woman off her shift, straight into another working session.",
            "evidence": "Probe Q1/Q2 (runs/wp06-v/logs/032809_3034_probes2.log): a Lattice session 0.2 gh old (min_h 0.5) plus an appointment {'kind':'thorn'} -> Move to th1; a galley working-group woman mid-shift -> Move to th1. alloc.py:1603-1634 checks only target_ok, moved and _work_ok.",
            "fix": "In step 1, refuse a woman in an active session before its min_h, and a working-group woman unless the appointment is the roster's own move. Test both."
        },
        {
            "kind": "minor",
            "problem": "rosters() spends the movers' budget but ignores the result. Once the budget is spent its 'to sleep' and 'to work' moves carry via None, which the Move contract defines as 'no mover - she stays where she is'.",
            "evidence": "alloc.py:1996-1998 and 2035-2037 ignore _spend's result. Probe P4: budget 0 -> ('b1','somnarium','to sleep',None) and ('a1','galley','to work',None).",
            "fix": "Name the mover (via or D.mover(c)), as the floor's moves do, or stop at the budget like the other steps. Document it."
        },
        {
            "kind": "minor",
            "problem": "Re-assignment out of a stopped device checks neither the kind's own stops nor its bars, so a woman past a stop is moved into another device of the kind to continue.",
            "evidence": "alloc.py:1636-1657. Probe P6: a Lung woman with nausea 0.5 (past the Lung's 0.4 stop; no exit rule fires) at a jammed lu1 -> Move reassign:lung to lu2, end_t kept.",
            "fix": "If her body is past one of the kind's stops (or she is barred), send her to her exit or to rest instead of re-assigning. Test it."
        },
        {
            "kind": "minor",
            "problem": "Test gaps outside the safety rules: the allocate path's apt floor (base_fits duplicates base_fit and only base_fit is tested, through fit()), the stay factor, the move cost, the reserve's initial check and renewal at a stopped device are each unproved.",
            "evidence": "Mutations v06 (no apt floor in base_fits), v09 (no stay factor), v18 (move cost ignored) and v19 (no initial reserve check) SURVIVED. v17 (renewal at a jammed device) was caught only because A12 timed out at 3.098 ms, a timing flake that also shows A12's thin margin (log 032928_3874_mutate_v.log).",
            "fix": "Add direct checks: a care-critical allocate where the floored apt decides the pick; the stay factor isolated (equal fits elsewhere); same hall, same deck, other deck and slow pneuma move terms; a non-counted draw (orrery) against a short reserve; no renewal at a jammed or broken device."
        },
        {
            "kind": "minor",
            "problem": "F2's registry test on the live registry is vacuous: none of the nine answer source kinds is live, so check_answers(None) == [] proves nothing, yet the suite reports it as a pass.",
            "evidence": "Probe Q4: answer source kinds present in the live plan = [] of carousel, galvanic, ganglion, lattice, lexicon, lung, mindseye, murmur, yoke. Live kinds are the 14 v1 kinds. tests/test_hollow_cantor2.py:748.",
            "fix": "Run check_answers over every SPECS row (the stubs once WP-31 lands), or state that it is vacuous until the kinds go live."
        },
        {
            "kind": "minor",
            "problem": "Junk snapshots raise instead of reading as defaults, although the docstring promises 'every key optional; a value a woman or device lacks reads as its default'. One bad saved record stops every decision of the hive.",
            "evidence": "Probe probes3.py (log runs/wp06-v/logs/032842_3577_probes3.log): allocate(None) AttributeError at alloc.py:1574; a non-string ask (3) AttributeError at :1491 (ask.startswith) in allocate and exits; a None roster group TypeError at :1951; an unhashable nid TypeError at :999; a list as an appointment's kind or dev TypeError at :1613.",
            "fix": "Guard the types: snap None -> {}, ask through str(), skip non-list roster groups, and skip unhashable nids, kinds and ids."
        },
        {
            "kind": "minor",
            "problem": "A held minor or man is let go ('not ours') only when her record names a device: a held woman failing target_ok whose dev is missing is never released by the allocator.",
            "evidence": "alloc.py:1484-1486 requires c.get('dev') is not None. Probe P7: a 17-year-old holding at the shelfward with dev None -> no move. G4 should make this unreachable.",
            "fix": "Let go any held woman who fails target_ok whatever her dev (dest None), and test it."
        },
        {
            "kind": "minor",
            "problem": "view()'s docstring says 'short' lists 'kinds wanted with no place filled', but the code lists every wanted kind (want >= 0.3) with any free place.",
            "evidence": "alloc.py:2104 against :2135. Probe Q6: deck 2 orrery staffed [1, 2] is listed as short.",
            "fix": "Align the docstring with the code, or the code with the docstring."
        }
    ],
    "checked_ok": [
        "7/7 commits signed (one gpgsig each); every message says what and why and ends with the two attribution lines",
        "owncheck --base feec39f --head fp/wp06 --allow runs/wp06/allow.txt: CLEAN (3 new files); no .pyc touched; worktree clean",
        "fp/wp06 merges without conflict into the current factory tip 8214747; on the merged tree (scratch, --no-commit) test_hollow_cantor2.py --pure, test_hollow_registry.py, test_hollow_words.py and test_hollow_economy.py all pass",
        "the acceptance suite through hrun wp06-v light: 161 ok, 0 FAIL on seeds 20261218, 31, 4242, 909, 123457 and 77, 0.57-0.6 s (< 3 s)",
        "A3 adults only: target_ok on every pick (needs, exits with 'not ours', appointments, re-assignment, renewal, rosters _keep and pool, place_one, fit); verifier mutations v01-v04 that remove each check are caught",
        "need_vector checked formula by formula against ECONOMY 5.2; wants against 5.3; constants against Appendix A",
        "F1(1)/F1(4) relaxation bounds: only the hive's own droughts, never while a tag lasts, never below rested-lite (energy 0.5, strain 0.4, no draw in 24 gh, False out of the world), never a roster's sleeping group, never the Heart",
        "F1(2) holds for the needs (frozen), exits (rest, recovery or holding only), place_one (holding) and the rosters' pool when the snapshot carries now",
        "F2 ANSWERS: 'to crowned labour', 're-graded sooner' and 'berths before niches' removed; the rests are filtered by exposure profile; check_answers refuses a crowned or harsher destination, a fit above 1, more trust and unknown fields",
        "determinism and purity: same seed and snapshot in any order give the same moves; the global random is untouched; no clock or file; kindspec's roll reads 1.0 without an rng; a clean interpreter loads only kindspec and its rows",
        "the compiled gates equal kindspec.test (audit 3.4) on 10,000 seeded rule x woman pairs and every model entry gate",
        "the builder's 23 mutations re-run in the verifier's scratch (out/wp06-v/mutb): 23/23 caught",
        "the model registry: the Lavage and the Thorn draw no water; the Heart's entry is the full gate (rested, fed, warm, nerve >= 0.5, held 48 h); slots, decks and halls spot-checked against integration 2.1; crowned = stepmill, galley, loom, dynamo",
        "content boundaries: every string of alloc.py, tests/data/registry47_model.json and doc_delta.md read - nothing sexual or reproductive, no nudity or wetness, no minor near a device, no gore",
        "A12 on the builder's own snapshot through hrun light: CPU median 2.05-2.29 ms (one run 2.95-3.07 ms)"
    ],
    "tests": [
        {"name": "hrun wp06-v light 120 tests/test_hollow_cantor2.py --pure [seeds 20261218, 31, 4242, 909, 123457, 77]", "result": "rc=0 each; 161 ok, 0 FAIL; 0.57-0.6 s; A12 CPU median 2.11-2.29 ms"},
        {"name": "hrun wp06-v light 300 tests/test_hollow_registry.py", "result": "rc=0, 0 FAIL"},
        {"name": "hrun wp06-v light 300 tests/test_hollow_words.py", "result": "rc=0, 0 failures"},
        {"name": "merged tree factory 8214747 + fp/wp06 (--no-commit): cantor2 --pure, registry, words, economy", "result": "rc=0 each, 0 FAIL"},
        {"name": "owncheck.py --base feec39f --head fp/wp06 --allow runs/wp06/allow.txt", "result": "CLEAN (3 files)"},
        {"name": "git cat-file -p <sha> | grep -c gpgsig over factory..fp/wp06", "result": "7/7 signed"},
        {"name": "builder's mutation runner re-run (runs/wp06/verify/mutate_builder_copy.py -> out/wp06-v/mutb)", "result": "23/23 caught"},
        {"name": "verifier mutations runs/wp06/verify/mutate_v.py (20)", "result": "9 caught (v01-v05, v08, v10-v12); v17 caught only by an A12 timing flake; survivors with meaning v06, v07, v09, v13, v14, v15, v18, v19; v16, v20 equivalent"},
        {"name": "runs/wp06/verify/probes.py P1-P9", "result": "P1, P2, P3, P4, P5, P6, P7 confirmed as findings; P8 documented behaviour; P9 no difference"},
        {"name": "runs/wp06/verify/probes2.py Q1-Q7", "result": "Q1, Q2, Q4, Q6, Q7 confirmed; Q3 renewal in place (a note); Q5 correct (the exit rule fired)"},
        {"name": "runs/wp06/verify/probes3.py (junk inputs)", "result": "5 of 10 inputs raise (alloc.py:1574, 1491, 1951, 999, 1613)"},
        {"name": "runs/wp06/verify/probes4.py R1-R3", "result": "confirmed: done -> orrery (harvest), cradle not rested -> orrery, echo done -> galvanic / stepmill (crowned) with the rosters running; tagged -> no rest fallback"},
        {"name": "runs/wp06/verify/a12_probe.py (hrun light, load 1.4-1.6)", "result": "builder 2.05-2.29 ms (one run 2.95-3.07); builder_rested 3.05-3.17 OVER; harsh 4.13-4.25 OVER; harsh 12-move budget 4.13-4.29 OVER; harsh with Somnarium 3.74-3.84 OVER; harsh no droughts 4.10-4.12 OVER"}
    ],
    "notes": "Verified on a fresh detached worktree (.claude/worktrees/v-wp06 at fp/wp06 06c5c3b, removed afterwards). Every run went through hrun as wp06-v; the logs are in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp06-v/logs/. The probes and mutation runners are in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp06/verify/ (progress.md records each step). The verdict text is /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp06/verdict.md. The mechanics are clean (signatures, ownership, merge, suites green), but three boundary findings need the builder: place_one('returned') puts a recaptured escapee on crowned labour or a draw (F2); a tagged kind-named or self swap adds a held woman (F1(2)); ledger readings ignore F-10's confidence. _done_to misroutes finished Echo, Memory and Cradle women into draws or crowned labour with no want and leaves them held past end_t under a tag. A12 exceeds 3 ms (3.05-4.3 ms) once the weighed women pass their gates. rosters(now=) breaks the tagged cap. Four safety guards have no failing test. Notes for WP-22: renewal in place chains back-to-back sessions bounded only by the entry gate (5.4's stay; R3's '8 gh -> niche' is not honoured), so set moved_t on a renewal and decide whether distressing kinds rest between sessions; economy.needs and alloc.need_vector implement 5.2 twice; A12 on the real registry should follow the fix for A12."
}

with open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp06/verdict.json", "w", encoding="utf-8") as f:
    json.dump(V, f, indent=1, ensure_ascii=True)
print(json.dumps(V, ensure_ascii=True))
