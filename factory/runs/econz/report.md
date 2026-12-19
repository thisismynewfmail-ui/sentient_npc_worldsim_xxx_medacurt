# WP-ECONZ - the economy closer of phase I-C: the background tiers at their design cadences (ECON) - builder's report

Branch `fp/econz` (worktree `.claude/worktrees/fp-econz`), base `factory` @ `683a3f2`. Python always
`PYTHONDONTWRITEBYTECODE=1 python3 -B`; every suite and tool through `hrun econz ...`; outputs and probes under
`/tmp/claude-0/s/700943689241/scratchpad/factory/{out,runs}/econz/`.

## Status log (kept current; containers restart)

* 03:47 read: the coordinator's note (this package's section), runs/wp17 report + verdict, runs/wp05 report, runs/wp15
  hand-offs, ECONOMY 2.4-2.6 and 9.1-9.6, audit D3/D6, integration P-2, decisions.md, plan 0-0.4/4/5/9/App A/C.
  allow.txt written (economy.py, beat2.py, background.py, the two suites, tests/test_hollow_econz*.py; hollowstand.py and
  hivetwin.py only for a real bug).
* 03:51 baseline on 683a3f2: `hrun econz light 300 tests/test_hollow_background.py` rc 0, ALL OK, 16 s, 5 XFAIL
  (EQ 120 s: stocks 1.66 / staffing 1.13; B-EQ 120 s: 3.75 / 2.51, 13 places elsewhere, deck 2 failed; B3 whole beat
  (WP-21/22); D6 past the reserve 120 s 2.40 gh, one-day 17.08 gh); B6 near 2.29/3.29 ms, far 4.12/5.22, remote-as-run
  4.38/5.64, 120 s 7.10/7.55.
* 04:40 probes (`out/econz/probe/series.py`, `exp_order.py`): EQ at 120 s loses its first beat's generation (the
  settle reads st.spin = 0 the hive was founded with for 2.4 gh: cells 9.76 vs 15.66) and later sees the wheel stop a
  beat late; B-EQ at 120 s goes release/fail at other times (one device a beat, the trunk's 1 gh, the dark beat).
  A prepass that works the power makers first fixes the start (0.19) but samples the wheel at the window's end;
  the cursor first gives 1.03. Decision: the beat's timeline in closed form - background.ready() lands the due moves
  at their ETAs and works the power makers through the beat sampling their generation per step; the settle's power
  is an event loop over the window (band crossings, FAILED, RELEASE paced in time, the reserve running out, the trunk
  and the wheel's climb, dark-deck moves at fail_t + grace), each release and move at its time with its places
  worked to it (background.work_to / put_at), as landings are. The staffing in the suite is measured by the ledger's
  occupancy integral (a beat's end count over-counts a mid-beat landing by up to a beat).
