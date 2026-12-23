# WP15R3 checklist (the builder's own)

- [x] the four findings confirmed on 3756b6c with the checker's probes
- [x] finding 2 (3df66fb), finding 4 (8a4b2f7), finding 1's checks (4b06cb4), finding 3's text (8087cd1, 1ae1e25)
- [x] found on the way: a routed stone out of the mix (c15f9ec, its own commit)
- [x] the residual on the game's own code: r3_real_path 093555_20677, r3_real_break 094750_19457
- [x] the third way in: a vault broken open (r3_broken_vault 094303_10710)
- [x] runs/wp15/report.md corrected with dated notes (backup: out/wp15r3/wp15_report_before.md); doc_delta.md
- [x] suite on 1ae1e25's content: 137 ok, only the wall clock red (095514_24381)
- [x] hash seeds 1, 77, 4242 on 8087cd1: 136 ok each, only the wall clock red
- [x] wall clock A/B: the base tree fails it too at this load; CPU 1.37 -> 1.43 s (094521_32435)
- [x] econz rc 0 (093226_32429); economy: only its wall clock (093210_30450) -> timed rerun queued
- [ ] background: B6's two CPU guards + wall clock red under load (093649_26602) -> timed rerun queued
- [ ] test_hollow.py, test_hollow_creative.py (heavy, queued since 09:44)
- [ ] the hand-off patch on the game's own code (r3_wired, plain and wired) -> copy it to runs/wp15r3/
- [ ] my fuzz: the invariant corrected (trace 094844_26315: a reserve rise with every vault shut is by design), teeth
- [ ] mutations: all lists (heavy); fuzzes at size; cf4, cf7, cf8 on the final code
- [ ] owncheck, gpgsig + attribution on every commit, no .pyc, clean worktree, factory moved?
- [ ] report.md final, builder_report.json, StructuredOutput once

Chains (mine, background): run_accept.sh (byp0luuc2), run_after.sh (bltyq52ri, waits for "acceptance chain done"),
run_wired.sh (bmlxbty2n), run_fuzz_teeth.sh (bq83w7804).
