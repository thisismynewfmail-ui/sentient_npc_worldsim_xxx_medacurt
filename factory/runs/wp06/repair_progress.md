# WP-06 repair progress (survives container restarts)
- base of repair: fp/wp06 @ 06c5c3b (worktree .claude/worktrees/fp-wp06)
- step 1 DONE: read alloc.py, tests, ECONOMY 5.x/8.x, integration F-1/F-3/F-10, CONTROLS 4.1.1, audit F1/F2/F3.
  Re-ran the verifier's probes through hrun wp06 light on 06c5c3b (logs runs/wp06/logs/034355_10181_probes.log,
  034402_10265_probes2.log, 034402_10287_probes3.log, 034402_10309_probes4.log): P1a-c, P2a-c, P3, P3b, P4, P5a-c,
  P6, P7, Q1, Q2, Q4, Q6, Q7, R1 (tagged), R2, R3, R3b all CONFIRMED -> findings 1-4, 6, 8-10, 12-15 real.
  A12: out/wp06/repair/prof.py: builder 2.14 ms, harsh 4.25 ms, harsh+somnarium 3.82 ms (CPU medians) -> finding 5 real.
  Profile (harsh): base_fits+apt_value+hist ~50 %, gates (clause/fvals/_read) ~15 %, best_of ~7 %, decision init ~6 %.
- plan: commit A = boundary 1-3 + tests; commit B = bugs 4, 6, 7 + tests; commit C = minors 8-15; commit D = A12.
- step 2 DONE: commit 1ab9ee9 (signed): findings 1 (place_one rest), 2 (swaps one in for one out; self-swap refused),
  3 (F-10 on readings + mean). 16 new checks fail on 06c5c3b (scratch out/wp06/repair/before), pass after; probes
  P1/P2/P5 no longer reproduce. Finding 8's _appt_ok (min_h, roster) is already in _appointments (tests pending).
- step 3 DONE: commit cde5261 (signed): findings 4 (_done_to rest, _with_rest, no shift-kind exit dest while rosters
  run), 6 (shift_targets(snap, now)), 7 (guards() tests: v07/v13/v14/v15 now CAUGHT via out/wp06/repair/mutate_r.py),
  9 (rosters name the mover via _post). 11 checks fail on 1ab9ee9. Junk guards partly in (devices, groups, nids, cc).
- next: findings 8, 10, 11, 12, 13, 14, 15 (commit C), then A12 (commit D).
- step 4 DONE: commit 284a077 (signed): findings 8 (_appt_ok), 10 (eased to rest), 11 (gap tests), 12 (live F2
  skip message), 13 (junk guards + junk fuzz; out/wp06/repair/junkhunt.py clean over 150 seeds), 14 (let go
  whatever record), 15 (view docstring). Mutants v06 v09 v17 v18 v18b v19 r08a r08b r10 r14 CAUGHT.
- next: A12 (finding 5): real worst case in the test + speed (commit D). Then mutation sweep, acceptance, report.
- step 5 (A12 speed) commits 2c3464f + 0d804dd (signed): column arithmetic, NaN clause sums, lazy means,
  stuck movers leave the greedy at once. Same moves as 284a077 on 240 seeded decisions (out/wp06/repair/eq/equiv.py).
  A/B (out/wp06/repair/eq/ab.py): harsh ~2.2 ms (from 4.25), harsh_somn ~2.0, builder ~1.95, harsh_b60 ~2.55.
- next: A12 test = real worst case (every weighed woman passes, with/without Somnarium, budget 24), median of
  rounds; maybe more speed (gates ~0.6 ms, columns ~0.4 ms, setup/exits ~0.3 ms).
- step 6: commit (A12 test real worst case + dense fits/bits/pointers). Through hrun light: worst 2.24-2.41 ms,
  worst+Somnarium 2.05-2.22 ms. Next: mutation sweep (out/wp06/repair/mutants.py: update patterns), builder's 23 +
  verifier's 20 mutants adapted, acceptance runs, owncheck, report.md, doc_delta.md, repair_report.json.
- step 7: commit aa52fe0 (signed): mutation-gap tests (v03, v16, v18b, v20), dead ledger readers removed.
  Next: full mutation sweep record, acceptance x5 via hrun, registry + words, owncheck, report.md, doc_delta, json.
- step 8: final acceptance on aa52fe0 (13 suite runs via hrun light: 12 pass, 1 A12 fail under a burst), probes rerun
  (P1-P7, Q1, Q2, Q7, R1-R3 gone), a12_probe_r all PASS, mutation sweep 62/64 (2 equivalent), owncheck CLEAN, merge
  into factory d530d6f clean + 4 suites pass on the merged tree. report.md + doc_delta.md updated. Next: json + return.
- step 9: aaa9bde (A12 interleaved) committed signed; 8 runs on it 0 FAIL; report.md final. Next: repair_report.json + return.
