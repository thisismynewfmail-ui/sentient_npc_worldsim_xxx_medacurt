# STATUS (coordinator)  -  trunk: factory @ f66bdc4  -  merges in .claude/worktrees/factory-trunk

factory = 2ace123 + WP-01 + WP-07 (e814499) + WP-03 + WP-04 (5444a31) + WP-08 (62952b1) + WP-09 (feec39f) + WP-05 (818aa45) + kit (0f21b49, 2fd10a5) + WP-10 (39387ed) + WP-11 (8214747) + WP-02/MG1 (2eba9a8) + ufo test hand-off (76526d4) + kit (d530d6f) + WP-06 (e39ba02) + WP-12 (f66bdc4)
PHASES: I-A COMPLETE (01,03,04,05,06,07). I-B COMPLETE (09,10,11,12; art pass WP-10b extra). I-C: MG1, 08 merged; 13+20, 14, 15, 17, 18, 19 in flight; 16 waits on 14.
MAINLINE claude/bold-tesla-5qkxg2 = d8a7928 (merge of factory d530d6f: + WP-10, WP-11, MG1, kit) PUSHED 04:12 UTC Dec 18.
(earlier: e3ee924 ~03:05 = factory 0f21b49)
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
| wp02 | GEN | MERGED 2eba9a8 (MG1) | factory-gen 0d50a82 | verified FAIL (4 MUST, 2 SHOULD, 2 NIT) -> repaired; trunk: light suites + heavy (ufo, test_hollow, hive_gen2, smoke, creative) all green |
| wp05 | ECON | MERGED 818aa45 | fp/wp05 365907b | verified FAIL (5 MUST, 2 SHOULD, 3 minor) -> repaired (11 commits, 27/27 mutations caught) |
| wp10 | CLIENT | MERGED 39387ed | fp/wp10 1e677e1 | verified FAIL (1 MUST car, 2 SHOULD, 4 NIT) -> repaired; coordinator: look not yet Giger-grade -> art pass WP-10b |
| wp11 | PANEL | MERGED 8214747 | fp/wp11 075853f | verified FAIL (3 MUST boundary, 1 MUST tests, 4 SHOULD, 4 NIT) -> repaired (10 commits) |
| wp06 | ECON | MERGED e39ba02 | fp/wp06 aaa9bde | verified FAIL (3 boundary, 4 bug, 8 minor) -> repaired (9 commits; 62/64 mutants caught, 2 equivalent) |
| wp12 | CLIENT | MERGED f66bdc4 | fp/wp12 6e80c43 | verified FAIL (1 light-rule, 10 minor) -> repaired (9 commits); shots read by coordinator: rich and readable |
| wp15 | ECON | BUILDING (wf w8l0w2o1u, run wf_06155184-2e5) | fp/wp15 from f66bdc4 | + WP-02's logistics radius hunk |
| wp17 | ECON | REPAIRING (wf wn9ycbusx, run wf_dcb70bd0-bcc; 7 findings) | fp/wp17 from 818aa45 | background sim |
| wp18 | CLIENT | BUILDING (wf woxotojw5, run wf_1c731085-0c2) | fp/wp18 from 8214747 | + residues: v1 cradle open (A3 gate), loom halo vs tall heads |
| wp19 | CLIENT | BUILDING (wf woxotojw5) | fp/wp19 from 8214747 | + residue: skirt hem on the car's low seat (with WP-26) |
| wp13 | FRAME | BUILDING bundle WP-13+WP-20 (wf w5coyqmes, run wf_2a4c52be-d5a) | fp/wp13 from 76526d4 | serial spine; + hooks.py radius hunk from WP-02 |
| wp14 | GEN | BUILDING (wf w5coyqmes) | fp/wp14 from 76526d4 | + all 33 kinds in every hive (coordinator decision), manager escaped->band, C1(a,c,d) |
| wp10b | CLIENT/ART | EXPLORING (wf wam8k3vwu, run wf_295b6c0e-a6a; script plan/art_pass.js) | fp/wp10b from 8214747; explorers in art-a, art-b (detached) | Giger art pass on biomech/bmat/textures; API-compatible for WP-18 |

## Running workflows (for recovery after a restart: plan/recover.sh, then journals, then restart plan/backup_loop.sh)
- wn9ycbusx  (WP-17)                   run wf_dcb70bd0-bcc
- woxotojw5  (WP-18, WP-19)            run wf_1c731085-0c2
- wam8k3vwu  (WP-10b art pass)         run wf_295b6c0e-a6a  (custom script: plan/art_pass.js)
- w5coyqmes  (WP-13+20, WP-14)         run wf_2a4c52be-d5a
- w8l0w2o1u  (WP-15)                   run wf_06155184-2e5
- (done) wlb24cl01 WP-06/12 -> merged
- (done) wyf88fmmw WP-02 -> merged (MG1)
- (done) wkwabn8qg WP-10/11 -> merged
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
- WP-15 (logistics): WP-11 merged (alarm.py) -> can start now (ECON lane; after WP-06's verify frees a slot). WP-16 after WP-14.
- I-A closes with WP-05 + WP-06 merged -> push I-A+ (mainline merge of factory).
- I-B closes with WP-10, WP-11, WP-12 merged -> push.
- I-C: WP-13+20 (FRAME, after MG1), WP-14 (GEN, after MG1; residues below), WP-15+16+17 (ECON, after 05; 16 after 14),
  WP-18 (CLIENT, after 09+10), WP-19 (CLIENT, after 09+10).

## Residues to route (from builders' reports)
- WP-02 -> WP-23 (tests/test_hollow_aliens.py): seed 777 section 5 (Keeper throughput / dusk: set_hour(s, 11.0) proposed), seed 4242 section 8 (Mask lure, PYTHONHASHSEED=2; base passes) - needs castes v2 crews per deck.
- WP-02 -> WP-24 (test_hollow_captive_mind.py): the 30 s mode check (a lone deck-3 worker may walk 30 s); and captive_mind: Brain._captive's generic away-escape can replace HollowEscape on a forced interrupt inside a hive.
- WP-02 -> WP-15 (logistics.py): the WATCH_R / sweeps hunk of runs/wp02/handoff_hooks_logistics.patch.
- WP-02 -> WP-20 (hooks.py): the cage_blame pad hunk of the same patch - ROUTED in WP-13+20's launch notes.
- WP-02 deviations to remember: activation orders by deck and keeps the 88 cap (no literal cut until stand-ins); the thrall's bolt runs for the gate; no Keeper capsule legs until D1.6/WP-23.
- WP-10 -> WP-18 (devices.js): the v1 Hush Cradle draws its occupant inside a membrane chrysalis (A3 picture gate: no person enclosed in a fleshy sac or pod) - ROUTED in WP-18's launch notes.
- WP-10 -> D1.6 throatway: the transit car's passR is 0.925 m; the iris must open to at least passR + 0.03 (runs/wp10/doc_delta.md 4).
- WP-10 -> WP-26 (person.js) / WP-19: long skirt hem through the car's floor on its 0.11 m seat - ROUTED to WP-19 (pose-side) and pending for WP-26.
- WP-11 -> WP-21 (devices.py): register() must demote with panel.harm_name(v, cls), not the bare harm_word.
- WP-11 -> WP-Z3: the monitor alone exceeds CONTROLS 6.5's 0.1 ms on multi-place kinds (measure on the real kinds).
- WP-27 (gallery tool): add 'no person enclosed in a fleshy sac or pod' to the picture gate (audit A3).
- WP-08 -> WP-14 (manager.py owner): `escaped` still writes "scar" and should also pop med.band (runs/wp08/report.md "Residue").
- WP-09 -> WP-27 (gallery tool owner): tools/hollow_devices_gallery.mjs shows the echo occupant kneeling (stock animation) - must use the new seated echo pose.
- WP-09 -> (renderer owner, WP-18 or WP-19): the Memory Loom's halo ring sits inside the head for women of 1.72 m and taller (pre-existing; runs/wp09 probe_devices).
- Coordinator decision -> WP-14 (table): every v2 hive builds every one of the 33 new kinds at least once, in every size and doctrine.
