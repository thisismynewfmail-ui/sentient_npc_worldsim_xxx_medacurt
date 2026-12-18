# STATUS (coordinator)  -  trunk: factory @ 818aa45  -  merges in .claude/worktrees/factory-trunk

factory = 2ace123 + WP-01 + WP-07 (e814499) + WP-03 + WP-04 (5444a31) + WP-08 (62952b1) + WP-09 (feec39f) + WP-05 (818aa45)
MAINLINE claude/bold-tesla-5qkxg2 = e3ee924 (merge of factory 0f21b49 = 818aa45 + resume kit) PUSHED ~03:05 UTC Dec 18.
(earlier push: cb4a051 = factory feec39f, ~02:25 UTC)
Trunk quick suites at feec39f (02:15 UTC Dec 18): registry, words, panel_math, devices, lines, captive_mind --no-world,
work_devices --unit, safety --unit, people --no-browser, compat - all rc 0.

| pkg | lane | state | branch | notes |
|---|---|---|---|---|
| wp01 | DOC | MERGED e814499^ | fp/wp01 | words suite 0 fails |
| wp07 | CLIENT | MERGED e814499 | fp/wp07 | test_hud env-flaky (software GL) |
| wp03 | REG | MERGED 5444a31^ | fp/wp03 | verified FAIL -> repaired -> accepted |
| wp04 | PANEL | MERGED 5444a31 | fp/wp04 | verified FAIL -> repaired -> accepted (47 kinds) |
| wp08 | FRAME | MERGED 62952b1 | fp/wp08 a6b5f08 | verified FAIL (2 minor) -> repaired (echo describe/touches test; stand clamp captives-only + minors_barred) |
| wp09 | CLIENT | MERGED feec39f | fp/wp09 9930923 | verified FAIL (1 should + 3 nits) -> repaired (echo.struggle words; bench/look/heights tests) |
| wp02 | GEN | REPAIRING (wf wyf88fmmw; 8 findings) | factory-gen 3f92fb7 | MG1 after PASS/repair |
| wp05 | ECON | MERGED 818aa45 | fp/wp05 365907b | verified FAIL (5 MUST, 2 SHOULD, 3 minor) -> repaired (11 commits, 27/27 mutations caught) |
| wp10 | CLIENT | REPAIRING (wf wkwabn8qg; 7 findings) | fp/wp10 eb1bcd3 | quality bar: stunning |
| wp11 | PANEL | REPAIRING (wf wkwabn8qg; 12 findings) | fp/wp11 7c8f3a9 | |
| wp06 | ECON | BUILDING (wf wlb24cl01, run wf_6aa45899-d45) | fp/wp06 from feec39f | reads fp/wp05 ledger read-only |
| wp12 | CLIENT | BUILDING (wf wlb24cl01) | fp/wp12 from feec39f | reads fp/wp11 read-only; NPC stand panel is the reference |
| wp17 | ECON | BUILDING (wf wn9ycbusx, run wf_dcb70bd0-bcc) | fp/wp17 from 818aa45 | background sim |

## Running workflows (for recovery after a restart: plan/recover.sh, then journals, then restart plan/backup_loop.sh)
- wyf88fmmw  (WP-02 resume)            run wf_3e318ebe-e1e      -> verify running in v-wp02
- wkwabn8qg  (WP-10, WP-11)            run wf_d457ded4-e07      -> wp10 building; wp11 verify in v-wp11
- wlb24cl01  (WP-06, WP-12)            run wf_6aa45899-d45
- wn9ycbusx  (WP-17)                   run wf_dcb70bd0-bcc
- (done) wlshn3szd WP-05 -> merged; w8nbpas30 WP-08/09 -> merged

## Push routine (owner's request: push per wave, and survive a pause of days at a wave boundary)
1. plan/sync_kit.sh (refreshes docs/factory-build in the trunk worktree: README/RESUME, STATUS, kit, merged packages' reports)
2. commit docs/factory-build on factory (signed)  3. merge factory into mainline (--no-ff -S)  4. quick suites on mainline
5. signatures of every unpushed commit  6. push claude/bold-tesla-5qkxg2 (retry with backoff; never force).
Pushes: every verified phase (I-A..I-E) and device wave (D1..D6), Z, plus interim pushes of verified packages.
BACKUPS (owner approved Dec 18, 'Back up WIP branches'): plan/backup_loop.sh runs plan/backup_wip.sh every 15 min:
factory -> claude/bold-tesla-5qkxg2-wip/factory, factory-gen -> .../wp02, unmerged fp/<id> -> .../<id>; committed state
only, never forced, unsigned skipped; log runs/backup.log. Background task biypasd4b (2 h limit) - RESTART it when it
ends and after every container restart (after recover.sh). Never delete the backup branches without the owner.

## Next rounds
- After WP-02 verified: MG1 (merge factory-gen into factory; check test_hive_v1_pin, test_hollow heavy).
- WP-15 (logistics) after WP-11 merges (needs alarm.py). WP-16 after WP-14.
- I-A closes with WP-05 + WP-06 merged -> push I-A+ (mainline merge of factory).
- I-B closes with WP-10, WP-11, WP-12 merged -> push.
- I-C: WP-13+20 (FRAME, after MG1), WP-14 (GEN, after MG1; residues below), WP-15+16+17 (ECON, after 05; 16 after 14),
  WP-18 (CLIENT, after 09+10), WP-19 (CLIENT, after 09+10).

## Residues to route (from builders' reports)
- WP-08 -> WP-14 (manager.py owner): `escaped` still writes "scar" and should also pop med.band (runs/wp08/report.md "Residue").
- WP-09 -> WP-27 (gallery tool owner): tools/hollow_devices_gallery.mjs shows the echo occupant kneeling (stock animation) - must use the new seated echo pose.
- WP-09 -> (renderer owner, WP-18 or WP-19): the Memory Loom's halo ring sits inside the head for women of 1.72 m and taller (pre-existing; runs/wp09 probe_devices).
- Coordinator decision -> WP-14 (table): every v2 hive builds every one of the 33 new kinds at least once, in every size and doctrine.
