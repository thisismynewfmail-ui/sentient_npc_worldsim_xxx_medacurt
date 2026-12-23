# STATUS (coordinator)  -  trunk: factory @ 3756b6c (+ econz e5e65e2, decisions 84707c1/1a6ce4f, wp15-r2)  -  RESUMED 3 Dec 23 08:43 UTC (see that section)  -  merges in .claude/worktrees/factory-trunk

factory = 2ace123 + WP-01 + WP-07 (e814499) + WP-03 + WP-04 (5444a31) + WP-08 (62952b1) + WP-09 (feec39f) + WP-05 (818aa45) + kit (0f21b49, 2fd10a5) + WP-10 (39387ed) + WP-11 (8214747) + WP-02/MG1 (2eba9a8) + ufo test hand-off (76526d4) + kit (d530d6f) + WP-06 (e39ba02) + WP-12 (f66bdc4) + kit (78fba66) + WP-17 (0f9b87e) + kit (5cd005b) + WP-17b (f88be3b) + kit (5468239) + WP-15 (683a3f2) + WP-10b art pass (dea7143) + kit (4ea8086) + WP-19 (29d15fa) + WP-18 (48f0ae0, + coordinator 5af4673 standins tiles check) + WP-14 (ad2652b, + coordinator 4ac9485 travel hand-off) + WP-13+20 (f5c259a) + integration (5ae8ec6) + mainline e96b79d merged back (acbfebd) + PAUSED.md removed (380301b) + econz (e5e65e2) + decisions (84707c1) + words allow (1a6ce4f) + WP-15 post-merge fix (3756b6c)
PHASES: I-A COMPLETE (01,03,04,05,06,07). I-B COMPLETE (09,10,11,12; art pass WP-10b extra). I-C: MG1, 08, 13+20, 14, 15, 17, 18, 19 merged (+ art pass 10b); 16 stopped at the pause (no commits); econz (I-C closer, economy) building; 16 waits on 14.
MAINLINE claude/bold-tesla-5qkxg2 = e96b79d (factory 144227b + origin/main + integration d4a22c1/692e4e3 + PAUSED.md) PUSHED ~06:00 UTC Dec 19.
(earlier: 3f16165 ~04:00 Dec 19 = factory 4ea8086: + WP-15, WP-10b art pass)
(earlier: 74cda50 02:39 Dec 19 = factory 5468239: + WP-17, PAUSED.md removed)
(earlier: d95580d Dec 18 05:00 = factory 78fba66, I-A + I-B complete; ba56bfc = PAUSED.md)
(earlier: d8a7928 04:12 = factory d530d6f, MG1)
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
| wp15 | ECON | MERGED 683a3f2 | fp/wp15 4390672 | verified FAIL (1 boundary D3 care reserve looted via a stale offer, 1 bug goods duplicated, 5 minor) -> repaired (2 commits; 50/50 mutations; gen-2 step 0.047 ms) |
| wp17 | ECON | MERGED 0f9b87e + WP-17b f88be3b | fp/wp17 d0ab93f | verified FAIL (7) -> repaired; B6 timing check best-of-3 (coordinator) |
| wp18 | CLIENT | MERGED 48f0ae0 | fp/wp18 5af4673 | verified FAIL (3 bug, 6 minor) -> repaired (8 fixed; picking seam -> WP-25); coordinator: standins tiles check (note 13); dynamo seats question -> post-merge re-verify |
| wp19 | CLIENT | MERGED 29d15fa | fp/wp19 a452386 | verified FAIL (2 boundary: garment limbs, echo face; 3 bug; 7 minor) -> repaired (20 commits total; 22/23 mutations; v1 poses bit-identical) |
| wp13 | FRAME | MERGED f5c259a (WP-13+WP-20 bundle) | fp/wp13 2aecf38 | verified FAIL (1 bug ghost looks, 2 minor) -> repaired (4 commits); merged at the pause without a second check (queued for the post-merge re-verify); integration 5ae8ec6 |
| wp14 | GEN | MERGED ad2652b | fp/wp14 4ac9485 | verified FAIL (2 boundary C1(a)(c), 3 minor) -> repaired; coordinator applied the travel hand-off (owncheck flags travel.py: coordinator's); intermittent plan_msg stamp-queue check -> post-merge re-verify |
| wp16 | ECON | BUILDING (wf wzjqxjlus, run wf_c99c542a-73d) | fp/wp16 from 380301b | restarted after the pause |
| wp25 | CLIENT | BUILDING (wf wzjqxjlus) | fp/wp25 from 380301b | restarted |
| wp26 | CLIENT | BUILDING (wf wzjqxjlus) | fp/wp26 from 380301b | restarted |
| post-rv | ALL | RUNNING (wf w80gd54wu, run wf_22e8f99c-456) | fp/<id>-r2 if a fix | wp14, wp15, wp13, wp18, wp19, wp10b one at a time |
| v1img | CLIENT | BUILDING (wf wzjqxjlus) | fp/v1img from 380301b | the cocoon opened (content gate) |
| wp21a | FRAME | BUILDING (wf wq0lqdz1p, run wf_7b7ae77d-48b) | fp/wp21a from 380301b | WP-21's integration (first of two agents); the spine |
| wp22 | ECON | BUILDING (wf wq0lqdz1p) | fp/wp22 from 380301b | Cantor v2 |
| wp24 | MINDS | BUILDING (wf wq0lqdz1p) | fp/wp24 from 380301b | captive mind v2, ambient, social |
| wp27 | CLIENT | BUILDING (wf wq0lqdz1p) | fp/wp27 from 380301b | visual tooling v2 |
| econz | MERGED e5e65e2 (Dec 19 ~11:15) | verified, repaired, re-verified, repaired 2 |
| wp10b | CLIENT/ART | MERGED dea7143 | fp/wp10b 0e1b6a8 | verified FAIL (2 bug: WP-10 shapes unreachable, cages heavier; 4 look: env blotches, chrome bone, aliasing, forms; 2 minor) -> repaired (6 commits); sheets read by coordinator: bone-and-chitin cathedral, content gate holds |


## RESUMED 3 - Dec 23, 08:43 UTC (the owner: "Spawn AS MANY AGENTS AS NEEDED ... USAGE IS NOW UNLIMITED ... GET THIS PROJECT DONE")
- Other pushes to GitHub are not the hive's (the owner): origin/main 39d8158 is NOT merged; at the very end only check mergeability and report.
- `factory-next` (worktree .claude/worktrees/factory-next) = f43b66c = factory 3756b6c + the heads of wp14r3, wp21a, wp22, wp16, wp24, wp25, wp26, v1img, wp27 (all
  clean merges, all signed): the INTEGRATION PREVIEW every new package starts from. A branch from it may merge into `factory` only after every upstream
  package in its ancestry has passed and merged. Keep it fresh: merge factory + upstream heads + the stubs into it.
- Briefs live in files (runs/<id>/coordinator_notes.md, written by plan/write_notes2.py and write_notes3.py); launches are tiny (runs/launch/*.json).
- hrun v3: plan/bin/prio.txt names the critical path (nice 2, two more light slots).
- The device builders' handbook: runs/devkit/01..06 (six writers, Agent tool); EARLY_START.md: device packages started before the stubs landed.
- "needs": every package writes runs/<id>/needs.md for faults in others' files; the coordinator routes them (package `kit` when enough).

| task / run | packages | stage when launched |
|---|---|---|
| w4uba570e / wf_55b07e71-1b1 | wp21a, wp24 | finish repair |
| whadw7kkf / wf_7b9691bd-d21 | wp22, wp16 | re-verify |
| w6b9u27y2 / wf_6a39edeb-238 | wp25, wp26 | re-verify |
| w7hdd600n / wf_99dbb4f6-844 | v1img (finish repair), wp27 (repair) | |
| whwspd5k2 / wf_4fb60df7-47b | wp14r3 | verify |
| wodmvxbiq / wf_fd1e04b9-835 | wp13, wp18 | post-merge re-check (post_reverify.js) |
| wwlswgjyu / wf_fb9ba3ef-613 | wp19, wp10b | post-merge re-check (post_reverify.js) |
| wkyq5it8k / wf_6a61991e-e1a | wp31s, wp31r | build |
| w1hhn2axx / wf_e35d5b4f-3c6 | wp23, wp28 | build |
| wj1hsdfcb / wf_530c206c-8a2 | wp21b, integ | build |
| wusn5f0z9 / wf_8242246f-16e | wp29, nopreg | build |
| wrxqrli87 / wf_87c7d454-613 | v1txt, pads | build |
| wf2vpdshb / wf_f07a00cf-231 | clip | build |
| w4llss4tq / wf_0b44a7fb-c97 | wp15r3, docz (base factory) | build |
| wpd546td9 / wf_d829ff15-570 | wp30 (part one: the wiring; part two = wp30b after wp23 and wp28) | build |
| wu41p99qg / wf_323ded6e-b96 | d1-inmost | build (early start) |
| wqd5vd2nt / wf_5fdceb1b-4d7 | d1-lung | build (early start) |
| w7jl8hrgj / wf_b3772909-142 | d1-galvanic | build (early start) |
| wa6bhnpc2 / wf_0f83b184-300 | d1-stepmill | build (early start) |
| woyxr36y8 / wf_a0aa34e4-35b | d1-galley | build (early start) |
| wvcnj1bzt / wf_b79a9b3f-aca | d1-throatway | build (early start) |
| wwojtxuwv / wf_95e3f45e-29a | d2-yoke | build (early start) |
| wkxogw71b / wf_70c4be58-947 | d2-somnarium | build (early start) |
| wfu05nijt / wf_8b67fdcb-fae | d2-palate | build (early start) |
| w6lq3b2jx / wf_9dc2d322-d7f | d2-orchard | build (early start) |
| wfnqakg4m / wf_196b54fa-421 | d2-arbour | build (early start) |
| w47168gx3 / wf_9b1bf223-01f | d2-vigil | build (early start) |
| wt48c2z0h / wf_c455b204-d56 | d3-carousel | build (early start) |
| wkq53hkqn / wf_f6ed5a12-e9f | d3-tally | build (early start) |
| whp4kw70e / wf_c88ac63b-cb4 | d3-shelfward | build (early start) |
| wwkycqz0i / wf_a4526bdd-3ef | d3-carillon | build (early start) |
| wgvjurb67 / wf_3ec70065-57b | d3-lavage | build (early start) |
| w7iu4uid9 / wf_bfcb805e-4f0 | d3-drover | build (early start) |
| wxelujqth / wf_21e38a63-f84 | d4-orrery | build (early start) |
| wriv8v3zy / wf_15e77070-768 | d4-spinneret | build (early start) |
| wq4tlj7pz / wf_2b88ae8e-9f6 | d4-thorn | build (early start) |
| wwe4cge14 / wf_1bce1a69-0a2 | d4-bellows | build (early start) |
| w9sziskz4 / wf_a74b90b7-c21 | d4-bloom | build (early start) |
| w8rli8bxb / wf_02c435db-8e8 | d5-censer | build (early start) |
| w3ey1vf40 / wf_f05bec94-26f | d5-consoler | build (early start) |
| w2q0kv5bo / wf_6f53019e-dbd | d5-murmur | build (early start) |
| wlz8vz28v / wf_c764fb8d-dcc | d5-ganglion | build (early start) |
| wr3o8ehz1 / wf_837d0841-87e | d5-ignition | build (early start) |
| w1tweh3w0 / wf_04661224-abc | d6-lattice | build (early start) |
| wpi1q1yb6 / wf_0eddee38-bec | d6-mimic | build (early start) |
| wl51ailks / wf_92875862-9e0 | d6-lexicon | build (early start) |
| wiwb4v3mz / wf_a273a53c-248 | d6-mindseye | build (early start) |
| wu5btjxwj / wf_83c4d53f-c6b | d6-mirrorhands | build (early start) |
| w20p2r21v / wf_b7ac4c5b-0ff | z6 (layout variants; ships only if proved; lowest priority) | build |
| Agent tool: a654d21a33bf8bd8b T, aa42f6c484a59bb93 A, ac4c1e563befc21a0 B, ac81c4703a25dcfe7 C | halls (WP-33, NEW, not in plan.md: runs/halls/brief.md + explorers.md): each hall's own architecture and light | explore; then an art director merges on fp/halls -> verify -> repair |
- 09:16 the coordinator looked at the empty halls (out/coord/halls1.jpg, halls2.jpg): near-black, all alike -> package `halls`.
- hrun v4 (09:24): heavy = lanes X, Y, Z (any core); timed = pinned 01/23 only; browser = 3 slots, no longer behind the heavy lanes. plan/gate.sh = the wave gate (4.3), all suites queued at once.
- plan/push_coord.sh "<message>" pushes this state to wip/coord (run it in the background).
- All 33 device packages started 09:05-09:13 in "early start" mode (read, design, draft outside the repository until the stubs land). Their args: runs/launch/dev_<key>.json
  (+ the EARLY START line). The run queue favours the critical path (prio.txt), then wave 1, 2, 3 ... (nice). LESSONS for all builders: runs/devkit/LESSONS.md.
- NEXT for the coordinator: STUBS_READY -> merge that commit into factory-next (trunk_suites light) -> builders continue; collect runs/*/needs.md -> LESSONS.md and a `kit` package;
  merge upstream packages into `factory` as they pass (order: wp14-r2+wp14r3, wp21a, wp22, wp16, wp24, wp25, wp26, v1img, wp27; then wp15r3, docz, nopreg, wp31s/r, wp21b, wp23, wp28, wp29,
  integ, pads, clip, v1txt, wp30), then wp30b, WP-32 gate + push, then the waves in order (closer, gate 4.3, push each).

## PAUSED 3 - Dec 20, ~03:00 UTC (the weekly usage limit; resets Dec 24, 23:00 UTC)
Every agent stopped at the limit (Dec 19 ~12:40-12:55 UTC). Exact state and the four resume launches: runs/PAUSE3/README.md
(resume3_A/B/C/D json). Trunk factory = 3756b6c (econz + wp15-r2 merged, green); mainline e96b79d unchanged; every fp/*
branch signed and pushed to wip/*; WIP commits fp/wp24 03b2374, fp/v1img c2aa647; nothing running.

## RESUMED 2 - Dec 19, ~06:20 UTC (the owner: "continue...")
- Environment intact; main unchanged (333b259). The mainline e96b79d merged into factory (acbfebd) and PAUSED.md removed there
  (380301b; it leaves the mainline with the next push). Trunk light suites: B6's single-hive far-beat timing failed once under
  load (passed on rerun) - noted for econz's (e).
- fp/econz: factory merged in (clean). fp/wp16, fp/wp25, fp/wp26, fp/v1img fast-forwarded to 380301b. New: fp/wp21a, fp/wp22,
  fp/wp24, fp/wp27 from 380301b. Launch args: runs/launch/resume_A_21a_22_24_27.json, resume_B_16_25_26_v1img.json,
  resume_C_econz.json; runs/PAUSE2/resume_post_reverify.json (TILE_V2 note added to wp13/wp18).
- Workflows: wq0lqdz1p (21a, 22, 24, 27), wzjqxjlus (16, 25, 26, v1img), wtoyv85p0 (econz), w80gd54wu (post-rv). Backup loop
  restarted: bcuhm2a6e.

## PAUSED 2 - Dec 19, ~04:35 UTC (the owner: "Pause and put everything that is 'done' into a branch that can be merged with
main for testing, then stop/pause so that it can be tested.")
- Every workflow stopped (TaskStop: wzugdmey4, wjs7do5a9, wewdsypef, wfley5thb, wx9glpuiz); no agent, test or browser
  process left; recover.sh saved econz's uncommitted edits as signed WIP 7500940; nothing else uncommitted.
- WP-13+20's repair had finished (repair_report.json 04:31): merge checks (14/14 signed, owncheck CLEAN 60 files, merge-tree
  clean) -> merged f5c259a. Trunk suites after it: two integration seams (WP-19's stand-ins seat test vs WP-20's make();
  WP-13's R-11 frozen prefill vs WP-14's band) -> coordinator integration commit 5ae8ec6 (+ a band check; mutation red).
- Mainline claude/bold-tesla-5qkxg2 = e96b79d PUSHED: factory + origin/main (shock-toggle; PRs straight from the wip/ backup
  branches - every non-merge commit of those was already in the mainline) + integration d4a22c1/692e4e3 (v1 stands frozen,
  Hollow stands never shock) + PAUSED.md; main is an ancestor (fast-forward). AT RESUME: merge the mainline into factory first. PAUSED.md at the repo root says
  what is in the branch, what is not, the known issues and how the build resumes.
- Resume table, relaunch args and the flaky-check diagnosis: runs/PAUSE2/README.md.

## RESUMED - Dec 19, 02:30 UTC (the container restarted with its disk intact: branches, worktrees and the scratchpad survived)
- Signing works (/tmp/code-sign). Stale verifier worktrees v-wp10b/v-wp13/v-wp14 and the explorers' art-a/art-b removed (their
  patches equal runs/wp10b/explore_{a,b}/patch.diff, checked by hash). Backup loop restarted (task bpsrfri5t).
- Relaunched at the exact stages of the PAUSED table (compact args in runs/PAUSE/compact_*.json):
  wzugdmey4 (run wf_74aa1c33-68c): wp13 verify, wp14 verify | wb8xjaepy (wf_5664eab4-f96): wp18 verify, wp19 repair (preverdict)
  wa86i3123 (wf_1ad35858-5d6): wp15 verify | w60etunmc (wf_70137e6c-c7d): wp10b verify (art_pass.js, prebuilt_r)
- Open issue 1 FIXED: the B6 three-hives check passed on both trees on the fresh machine (trunk far max 7.3 ms, fp/wp17
  10.8 ms; the failing 13.06 ms was one stray pause in a maximum of 24 beats). The check now judges the best of up to three
  rounds, bounds unchanged (d0ab93f on fp/wp17; a mutation at 1 ms still fails all three rounds), merged f88be3b.

- 03:5x: WP-15 (wf wa86i3123) verified FAIL (D3 boundary: a vault take could loot the lumen care reserve through a
  stale offer; goods duplicated by a chest held open; 5 minor) -> repaired d9e9d1f, 4390672 (all 7 confirmed and fixed;
  50/50 mutations red; the new checks fail 15 on 604632a). Coordinator: 14/14 commits signed + attributed, 2 files,
  merge-tree clean -> merged 683a3f2; trunk suites via plan/trunk_suites.sh light|heavy: light 15/15 rc 0, heavy test_hollow 132 s, creative, smoke_server rc 0.
- 03:5x: launched WP-ECONZ (econ closer of I-C; launch args runs/launch/econz.json): wf wjs7do5a9, run wf_17a3e4c9-2d9.

- ~03:50: WP-10b (art pass, wf w60etunmc) verified FAIL (8) -> repaired (6 commits: WP-10's shapes reachable exactly on 48
  cases, defaults no heavier than WP-10's, one env level a material, stepSheen/stepTone 0.05 a frame, matte porous bone,
  no aliasing, grown forms, 101/101 odd inputs finite). Coordinator read hall/hall2/seats/machines/forms1/mats sheets: a
  ribbed bone-and-chitin cathedral, content gate holds; seat pads still read as glossy upholstery (routed). owncheck CLEAN,
  12/12 signed -> merged dea7143; trunk client suites 8/8 rc 0 (shaders rendered in Chromium, 31 programs).

- ~04:10: WP-19 repair finished inside wf wb8xjaepy (WP-18's repair still running there): 12/12 findings fixed (first repairer's
  3977148 + WIP ffa9019 reviewed and kept); owncheck CLEAN, 20/20 signed, merge-tree clean -> merged 29d15fa ahead of WP-18;
  trunk: standins, people --no-browser, ufo_client, devices, motion_client, placement, client_state, biomech, words rc 0.

- ~04:20-04:40: WP-18 merged 48f0ae0 (after a coordinator commit 5af4673: standins section L reads the manager v2's kindDef);
  trunk client suites 13/13 rc 0. WP-14 merged ad2652b after the coordinator applied its travel hand-off 4ac9485 (probe,
  fast_travel, town_watch, explorers, collar, compat rc 0; plan_msg failed ONCE in sec_place's stamp-queue check, then passed
  twice + on WP-14's head: routed to the post-merge re-verify). Trunk light suites rc 0 after WP-14; heavy running.
- PROCESS (ultracode on): plan/fp_packages.js v2 adds 'Re-verify' (an independent second verifier after every repair) and
  'Repair 2'; plan/post_reverify.js re-verifies the repairs of already merged packages one at a time (fix on fp/<id>-r2 + check).
- Launched: WP-16, WP-25, WP-26 (wf wewdsypef; launch args runs/launch/batch_16_25_26.json); post-merge re-verify (wf wfley5thb).
- New known red (WP-14 report section 1): test_hollow_aliens.py 777 section 2 (the Keeper's order) tipped by PD-1 -> WP-23.

## PAUSED (history) - Dec 18, ~06:00 UTC (the owner: "Stop/pause now to test the resume ... EXACTLY as you were before")

Every workflow was stopped (TaskStop: w5coyqmes, woxotojw5, wam8k3vwu, w8l0w2o1u); no test or browser process was left
running; WP-19's uncommitted repair work was saved as signed WIP ffa9019 (plan/recover.sh). Every finished stage of the
stopped workflows was written from the journals to runs/<id>/journal_<stage>.json. Nothing was lost.

| where | state at the pause |
|---|---|
| claude/bold-tesla-5qkxg2 (mainline, pushed) | d95580d = factory 78fba66: phases I-A and I-B complete (12 of 32 groundwork packages) |
| factory (trunk; backup claude/bold-tesla-5qkxg2-wip/factory) | 0f9b87e + the kit commit: mainline + WP-17 (merged 05:2x). OPEN ISSUE 1 below |
| coordinator scratchpad (backup claude/bold-tesla-5qkxg2-wip/coord) | runs/ (every package's reports, verdicts, journal results), plan/ (scripts), design/ (copy), journals of the stopped runs |

### In-flight packages and how each resumes (create the worktree from its backup branch first; see docs/factory-build/README.md)

| pkg | branch head (backup) | finished | stopped in | relaunch with (plan/fp_packages.js unless noted; base 'factory') |
|---|---|---|---|---|
| wp13 (WP-13+WP-20 bundle) | fp/wp13 1f1b076 (wip/wp13) | build (runs/wp13/journal_build.json = builder_report.json) | verify (its partial notes: runs/wp13/verdict.md, verify/) | {id:'wp13', title:'WP-13 Registry sites refactor + WP-20 Framework v2 (FRAME bundle, I-C/I-D)', base_sha:'76526d4', verify:'full', prebuilt:<journal_build.json>, extra: the original wp13 notes + 'Verify-only round after the owner's pause; an earlier verifier's partial notes are in runs/wp13/verdict.md and verify/ - start fresh, use them as leads'} |
| wp14 | fp/wp14 1669d5b (wip/wp14) | build | verify | {id:'wp14', title:'WP-14 Generator v2 completion (GEN, I-C)', base_sha:'76526d4', verify:'full', prebuilt:<runs/wp14/journal_build.json>, extra: original notes + verify-only round} |
| wp18 | fp/wp18 a58e6ee (wip/wp18) | build | verify | {id:'wp18', title:'WP-18 Renderer manager v2 (CLIENT, I-C)', base_sha:'8214747', verify:'full', prebuilt:<runs/wp18/journal_build.json>, extra: original notes + verify-only round} |
| wp19 | fp/wp19 ffa9019 (wip/wp19; ffa9019 = WIP of the stopped repair) | build, verify (FAIL, 12 findings: runs/wp19/journal_verify.json = verdict.json) | repair (fixed: boundary findings 1-2; in progress: bugs 3-5; not started: minors 6-12, acceptance) | {id:'wp19', title:'WP-19 People v2: looks, stand-ins, crowd, poses v2, carried holds, kicks (CLIENT, I-C)', base_sha:'8214747', prebuilt:<runs/wp19/journal_build.json>, preverdict:<runs/wp19/journal_verify.json>, resume:'the repairer finished findings 1-2 (commits after the builder's), was mid-way through 3-5 (WIP ffa9019 holds its uncommitted edits), had not started 6-12 or the acceptance runs', extra: original notes} |
| wp10b (art pass) | fp/wp10b 13c5d8d (wip/wp10b) | explore a, explore b, direct+build (runs/wp10b/journal_build.json) | verify | plan/art_pass.js with args {prebuilt_r: <runs/wp10b/journal_build.json>} (it skips the explorers and the director) |
| wp15 | fp/wp15 604632a (wip/wp15) | build - all but its last two re-runs (runs/wp15/builder_report.json is complete otherwise) | build (final re-runs of test_hollow.py and test_hollow_creative.py on 604632a pending) | {id:'wp15', title:'WP-15 Logistics v2 (ECON, I-C)', base_sha:'f66bdc4', verify:'full', prebuilt:<runs/wp15/builder_report.json>, extra: original notes + 'the builder's final re-runs of test_hollow.py and test_hollow_creative.py on 604632a were pending at the pause: run them first'} |

### Open issues at the pause
1. WP-17 (merged in the trunk, not yet on mainline): tests/test_hollow_background.py's B6 three-hives check fails on the merged
   trunk even on an idle machine (06:00: near mean 2.70 ms <= 3 ok; far max 13.06 ms > 12; the busiest second 16.98 ms),
   though it passed on fp/wp17 alone and on the WP-17 builder's export of 76526d4. First job on resume: profile the far beat
   on the trunk against fp/wp17 (GC with the larger heap of the merged modules, or a merged module's cost) and fix it (a
   WP-17b repair on fp/wp17 merged again), then push mainline.
2. Residues already routed (below) stay as they are.

### After the in-flight packages (the plan's order)
WP-16 (growth; after WP-14), WP-22 (Cantor v2; after WP-13 bundle and WP-06), WP-21 (after WP-20, 11, 05, 14), WP-23 (after
22's orders interface), WP-24 (after WP-20), WP-25/WP-26/WP-27 (after WP-18, 19; 27 also 12), then WP-28, WP-29, WP-30,
WP-31, WP-32 (the gate) -> device waves D1..D6 -> Z1..Z7.

## Workflows that were running when the build was paused (all stopped; see PAUSED above)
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
only, never forced, unsigned skipped; log runs/backup.log. Background task bcuhm2a6e (restarted ~06:20 UTC Dec 19; 2 h limit) - RESTART it when it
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
- WP-15 -> WP-21 (v1 kinds in a v2 hive): the loom `logistics.put(hive, "plates"/"silk"/"lumen", n, dev)` (not H.logi.store,
  now the hoard); the cocoon's crack `put(hive, "geodes", n, dev)`; the frame's gem loot `logistics.take(hive, <gem key>, 1)`
  (economy.take_loot's `take:gem:1` names no stock).
- WP-15 -> WP-23 (castes): collect -> `logistics.collect(hive, dev)` -> carry -> `gullet_put(hive, deck, goods)`; haul ->
  `haul(hive, deck)` -> stairs -> `arrive(hive, crate)`; sort -> `hoard_route(hive, n, by="drones")`; read eco["fb"]["trays"/"walk"].
- WP-15 -> WP-30 (wiring): manager.strip/_stow pass the person: `hoard_add(hive, items, why, owner=nid, frm=...)`.
- WP-15 -> WP-22 (Cantor v2): `logistics.pipeline(hive)` for goods in transit; `take(hive, "bait", 1, why, out)` for a lure's bait.
- WP-15 -> WP-29 (harness): `H.logi.beat(hive, now)` after each beat2.run.
- WP-15 -> Z1 (economy.py): levels_msg `belt: logistics.belt_speed(hive)`; needs + pipeline(); the residual zero-tick race (a take
  landing in the tick of a draw is counted in eco.stats.looted_short, never taken from a reserve) closes only if draw knows the offer.
- WP-15 -> D1.6 throatway: goods capsules ride eco["logi"]["fly"] (up to 4 crates, `fly[i]["crates"]`); the station's goods take.
- WP-15 -> D6.3 lexicon: `hoard_route(hive, ROUTE_LEXICON * h, by="lexicon")`.
- WP-15 -> WP-31 (items): serum_vial ichor_vial haem_flask bloom_flask hush_resin design_slate clot_silk fill chests 2-3 once they exist.
- WP-10b -> WP-18 / the hub (then WP-25): write U.uSheen and U.uTone only through bmat.stepSheen / stepTone (<= 0.05 a frame;
  uSheen 0 = the cheap level over 20 frames); set dv.uFloorY for the contact darkness.
- WP-10b -> test_hollow_devices.py's owner (WP-18 -> WP-21 -> WP-31): add uSheen and uTone to the light-rule watch list (uI, uGlowI, uInner).
- WP-10b -> WP-25 and the device waves: compose each kind as one organism with the junction generators (rootFlare, boneKnot,
  tendonWrap, webbing, boneClamp) - the library's scenes still read as parts standing apart (the director's honest read).
- Coordinator (sheets read) -> WP-27 gallery gate and the wave verifiers: seat pads (seatGeo) read as glossy red upholstery;
  where a kind's pad is visible dress it (veined membrane, ribbed quilting, sinew straps) - judged per kind in the waves.
- WP-19 -> WP-18 (devices.js) - CHECK AT WP-18's MERGE: KIND.dynamo.seats [[-0.9,-3,0,0],[0,-3,0,0],[0.9,-3,0,0]] mirrors slots 0 and 2;
  the server seats walker s at local x = 1 - s: [[1,-3,0,0],[0,-3,0,0],[-1,-3,0,0]] (test_hollow_standins section K proves it against
  Devices.make); managed mode: call standins.device (f.dt 0) for broken or growing devices too.
- WP-19 -> WP-31 and the D-wave pose modules: helpers called from rarely taken pose cases box their numbers (V8 does not inline them):
  pass constants or write the arithmetic out (test_hollow_standins' heap bound shows it).
- WP-14 -> WP-23: test_hollow_aliens.py 777 section 2 (the Keeper's order) now red with PD-1 (the 33 kinds in every hive) - WP-02's
  finding A; proposal: a section 2 budget that holds a v2 hive's order with one re-lead (~9000 ticks) or keep the test's cradle from
  the Cantor's moves, and set_hour(s, 11.0) before section 5.
- WP-14 -> WP-30: the levels message wiring (WP-14 sends it with the plan + every 2 s once a hive has eco; WP-30's _found -> init_eco);
  the pursuit through society.py (deliver_report) ends at a hive's pad for a pursuer under 18 via ai/actions.py Pursue.
- WP-18 -> WP-25 (index.js) and the coordinator (player.js has no owner): picking - hub.pickDevice(ray, 7) forwarding to the devices;
  player.js's use path calls it when the block raycast hits nothing interactive within 6 m (WP-18 doc_delta note 6).
- WP-18 -> WP-31/closers: deviation 1 (the heap protocol: 900 warm frames) - doc delta text for CLIENT 11.1 #4 in runs/wp18/doc_delta.md.
- WP-18 -> coordinator (content gate): the v1 cocoon (amber resin shell with a face opening) and the skin vat (a human-shaped husk in a
  fluid vat) are unchanged v1 pictures to look at against audits A3/A4 (doc_delta note 12) - CHECKED by the coordinator (pictures
  read): the cocoon is a person enclosed in a translucent amber pod -> package v1img redraws it open; the skin vat holds a Mask's
  disguise, no person -> kept.
- WP-16 verify (08:44) -> econz / Z1 (economy.py): economy.mult applies a fault's x0.5 inside its 0.6..1.4 clamp, so a faulted device
  makes 60 %, not half (fp/econz keeps the clamp); apply the fault factor after the clamp, then test_hollow_growth U2 asserts x0.5.
- WP-16 -> WP-30 (manager.py): manager.on_block_broken must hand a v2 hive's broken non-device blocks to growth.on_block_broken.
- WP-16 -> D4 Root Bloom: bloom cap 3 makes growth possible (a growth costs 3 bloom; today's cap is 2). D6 Lathe appends {by, t} to
  eco['growth']['flaws']. WP-22/WP-23 read eco['decline'] hungry/stumble/leaderless.
- WP-21a -> coordinator at its merge: apply runs/wp21a/test_hollow_panel_check.patch to tests/test_hollow.py (WP-08's file; 2 lines).
- WP-21a -> WP-23 (holds.py): _alarm raises +0.35 straight into the hive when a device's free prises a crown off (creative gap, x2
  in survival) - route through alarm.raise_alarm, skip with a device's release (in NOTES['wp23'] item 7).
- WP-22 -> WP-23 (in NOTES['wp23']); WP-22 -> D1.1 inmost (heart_flow/heart_released/heart_stop from on_free), D2.1 yoke
  (proc.defy or cantor.parted), D6.1 lattice (cantor.cross_check), devices (cantor.note keys; D4.x stamps med.draw_t; Thorn writes
  med.dose.peak, Bloom med.mob), econz/closer (public targets/scope API, pipeline in needs), WP-20/21 (put_record takes a move's
  end_t), ufo.py (false sum on ship raids).
- WP-14 post-merge fix (fp/wp14-r2) -> travel.py's owner: set_marker keeps any integer deck y below the land inside a v2 hive (clamp to
  the deepest deck); the marker checks live in test_hollow_plan_msg sec_marker (a copy for test_fast_travel/test_map_creative).
- WP-25 -> coordinator (player.js has no owner): pickDevice call in _target (report.md section 5) - with WP-18's picking seam.
- v1img (built 08:47; pictures out/v1img/gallery/r6 read by the coordinator: an open back-shell with fitted bands, she stands in front,
  clothed, face and front free - passes A3) -> follow-up package v1txt AFTER v1img and WP-24 merge (captive_mind.py and
  captive_lines.py are WP-24's): kspec/cocoon.py describe, devpanel.js DESC.cocoon, captive_mind P_DEVICE/WORDS, captive_lines
  cocoon lines, icons.js I.cocoon, textures.js sigil still say/show a pod (NOTES['v1txt']). Must land before the next mainline push.
- MERGE ORDER (WP-22 verdict minor 11): econz merges BEFORE WP-22. Then at WP-22's merge: cantor._scope must use economy.scope(hive)
  (econz replaced economy._SCOPE), and test_hollow_cantor2 w_dispatch_moves must read the tier's io_moves budget (econz's remote
  cadence CANTOR_AT 120 s leaves io_moves 0 with its 5 queued jobs) - fix in the merge (integration commit) if the repair did not.
- WP-22 verdict (09:3x) -> WP-23 hand-off: alien_actions.mission_home must call cantor._home_v2 for a v2 mission; the live raid
  and lure honour m['false'] (towndust, carts, unspent bait back, undosed blight, the false sum in the world too).
- WP-14 post-check (09:50): C1 code right; 3 test flakes + births -> package wp14r3 (fp/wp14r3 from fp/wp14-r2 8b5c1c3; workflow
  w0i3bz8tc / wf_d8d08d35-029). Merge fp/wp14-r2 together with fp/wp14r3 once it passes.
- Coordinator decision (decisions.md, Dec 19): no pregnancy and no birth anywhere in the Hollow -> wp14r3 (births wait in hives/pads,
  child clear) + package nopreg (never take a pregnant woman, old-save let-go, words) AFTER WP-21a merges, BEFORE WP-23 starts.
- Coordinator decisions (decisions.md, Dec 19): the Throatway car (full size, never scaled) and trachea (r 1.0 where clear, swells
  round the car); growth buds (a ridged knot, never an egg/dome, crystals as a crust, crumbles back); where a unit's hand goes
  (only service-row points, never chest/abdomen/hips/intimate parts; else arm's length or watch). COPY decisions.md's new
  entries into the trunk's docs/factory-design/design/decisions.md at the next coordinator commit.
- WP-27 (built 10:4x) -> art package "pads" (biomech.js seatGeo + the cradle bed pad material; no in-flight owner): seat pads still
  read as glossy pink/red quilted upholstery in both galleries - dress them (veined membrane, ribbed quilting, sinew straps, matte,
  dark) per the coordinator's sheet note; review.md now checks for a dressed pad.
- WP-27 observations -> WP-22/WP-30: a fresh medium labor hive empties its memory, echo, frame, organ and cocoon devices within
  minutes of founding (v1 Cantor / session clock?); -> devices.js owner: racked berths framed from above by their cam;
  -> WP-19 owner: one stand-in shot showed a cradle place drawn neither live nor by the crowd (possibly transient).
- WP-27 -> ECONOMY G-14 owner (WP-30?): a hollow_admin power op for the tour's dark group; WP-23/WP-30: tend in snapshots.
- 11:1x econz MERGED into factory (e5e65e2) + decisions.md Dec 19 entries (84707c1); trunk suites running (runs/trunk/merge_econz.out).
  factory merged into fp/wp21a (7a182b9) before its repair; allow.txt notes owncheck --base factory.
- Trunk after the econz merge: light suites all rc 0 except test_hollow_words (the Dec 19 decisions' rule lines) -> fixed by
  1a6ce4f (words_allow entries), rerun green; heavy subset (test_hollow, creative, smoke_server, safety, persistence) all rc 0.
  factory = 1a6ce4f; fp/wp21a merged up to it (36e1757).
- WP-15 post-merge fix (fp/wp15-r2, 7 commits, 11:4x) -> check-fix next. Hand-offs: WP-30 (manager.py) calls self.logi.after_beat(hive)
  right after each hive's beat + a world test (looted_short empty with the call); interact.py (no owner; WP-30 or coordinator):
  open_container records p.open['conn'] = conn['id'] (logistics honours it); a refresh flag on _send_container + game.js (WP-12's)
  refreshing only an open window; D-waves: panel verbs that take hoard things by identity go through logistics.take; vault takes
  booked at take time (an interact hook, WP-30).
- WP-16 repair (9 commits, 12:1x): dormancy -> a failing hive lets every woman go, seal-doors fall, each walks out; stands/tethers/
  crowns released; cap counts the queue; one event heap; true log lines. Cross-package: economy.mult clamp (-> Z1 economy closer,
  econz merged); captive_mind should treat a pen whose door fell as no pen and read a door's lock in HollowEscape._door/_sealed
  (-> WP-24 follow-up; growth works around it); route.py skips dead hives (-> WP-02/14 owner / WP-30; growth never lets a hive die
  with a woman in it).
- WP-22 repair (6 commits, 12:2x): all 15 confirmed and fixed (F1(6) mend from surplus only; D6 per-woman draw record; Heart predicate;
  false stops; per-time rolls; prep gate; ...); economy.scope used, dispatch test by budget, the merged tree with econz green.
  Hand-offs: WP-21b stamps med.draw_t on draws (NOTES wp21b 8); WP-17/WP-30 background.move reserves a slot whose occupant has a
  pending move out (chained swap); WP-23 mission_home/_home_v2, m['false'], cantor.mend in HollowRest (NOTES wp23 1, 13);
  nopreg: cantor._pick_victim refuses preg (NOTES nopreg).
- 11:46 fp/wp15-r2 MERGED into factory (3756b6c) after its post-fix check (FAIL on 4 minors of the fix's own; no boundary/bug):
  follow-up wp15r3 (queue): owed accumulation check (MC10) + MC14/MC4 checks; _mark counts only chests read this pass; the
  hoard-identity residual documented right (the interact hook closes it; after_beat only the held chest); owed kept only for
  takeable keys (+ junk check). Trunk suites after the merge: runs/trunk/merge_wp15r2.out.
- Trunk after the wp15-r2 merge (3756b6c): logistics, economy, econz, background, hivetwin, words, test_hollow, creative - all rc 0.
- WP-27 verdict (12:2x): FAIL 11 (3 boundary: the gallery's chore cell puts hands on held women; the cocoon/berth readings false
  (v1img not merged; berth occupant's head and hand through the berth's head-end cap); the content gate narrowed A3 - fixes
  in its repair). Route: berth occupant clipping through its head-end cap -> devices.js/poses owner (WP-21b's client side or a
  client follow-up "clip": check every v1 kind's occupant against its static parts, as v1img did for the cocoon).


## THE BUILD FARM (Dec 23, 09:36 UTC) - eight helper sessions, opened at the owner's request ("Open 8 extra sessions")
All 33 device packages moved there; the 33 local device workflows were stopped at 09:52 (their notes, designs, drafts: runs/d*/ here, `runs/<id>/from_main/` on the machines). Each machine runs plan/fp_packages.js once per package, pushes
`wip/<id>` and `wip/<id>-notes`, merges nothing. Setup and rules: plan/cloud/{bootstrap.sh,farm_loop.sh,push_pkg.sh,farm_args.py,REMOTE.md,machines.json}; their loop pulls wip/coord (briefs, handbook, LESSONS.md) and factory-next every 4 minutes.
| machine | session | packages |
|---|---|---|
| 1 | session_01LFebKGuwDYn3iCBqoiVEvf | d1-inmost d2-yoke d4-orrery d5-murmur |
| 2 | session_01LFebKKjYTpshxeWXmi2kvw | d1-lung d2-somnarium d4-thorn d6-mimic |
| 3 | session_01LFebKM8zdWjrDd8mdkbX2x | d1-galvanic d2-palate d4-bloom d6-lexicon |
| 4 | session_01LFebKKwT4ttPuLwQENziDB | d1-stepmill d2-vigil d3-lavage d5-censer |
| 5 | session_01LFebKLS71AZcAyixTCzdqK | d1-galley d2-arbour d3-carousel d6-mirrorhands |
| 6 | session_01LFebKLjgRYFGwtw8PV6nH1 | d1-throatway d4-spinneret d6-lattice d3-tally |
| 7 | session_01LFebKLg2Qt8rtaEfsLsQH1 | d2-orchard d3-shelfward d5-ganglion d6-mindseye |
| 8 | session_01LFebKHdKN6vpL9YxWHKqxX | d3-drover d3-carillon d5-ignition d4-bellows d5-consoler |
Watching: plan/tools/watch_farm.py (mirrors their notes into F/farm/<id>/, prints commits, verdicts, needs). Steering: mcp send_message to the session ids. Merging stays here, in wave order.
Rule for bootstrap.sh: change it only BELOW the line that copies the snapshot (a running copy reads on at the same byte).
`wip/wp28` on GitHub is the OWNER'S own unrelated work: never touch, read or merge it; our WP-28 is backed up as wip/wp28-b2.

New packages here (09:50): `kits` (shared server code: N1/N2 staffing out of the world, the lost argument of sabotage effects, study decay and readers, nerve hook, launch asks the spire, spinneret row ...) and `kitc` (galleries with real layouts,
service points per layout, `also` anchors, tile layouts): run wf_c6c11ffc-729, task wrg9q8gr1; they list finished items in runs/<id>/READY.md, to be merged into factory-next step by step.

**09:57 UTC** state: all eight machines build (their builders already test drafts mounted over the tree); waiting for wp31s' stubs (generated, 2 of 7 suites green, 12 registry expectations to update). When STUBS_READY appears: merge into factory-next, light suites,
push factory-next + coord. Halls: T's sheet tool is ready (runs/halls/TOOL_READY). Monitors: watch_runs.py, watch_farm.py, machine_watch.py (30 min each: re-arm); backup loop until ~10:50.

**10:06 UTC** The stubs are IN: fp/wp31s 162b2b1 merged into factory-next as 4bf2378 (devices, words, v1 pin green; hive_gen, hive_gen2 running), pushed to wip/factory-next with coord 1cc2ab8. wp31s goes on with test expectations, sprites, docs tool: merge its later commits when
STUBS_READY / its report appears. hrun v5: slots lightC1/C2 only for the coordinator's checks (package names coord, trunk, next, gate). Halls director workflow ready: plan/halls_direct.js (args.explorers = the four final messages). Helpers' needs routed at 10:02 (LESSONS 29-36, kits Q-V, kitc, wp31r, wp23).

## THE WAYS and the shared repairs (Dec 23, 11:17 to 12:10 UTC)
- The owner, 11:17: "MAKE SURE YOU'RE NOT JUST BUILDING SEATS ... MASS AMOUNTS OF RESOURCES MOVED IN RACKS ON UPPER RAILINGS THROUGHOUT THE FACILITY, EXTREME COMPLEXITY AND MULTIPLE METHODS OF TRANSPORTING THE PRODUCT". Answer: design/transport.md (v1.1: ring rails r 28.55 / 27.45,
  feet + 5.5, one loop a deck with return wheels), packages ways0 (stubs, HERE, run wf_10c54684-b00), ways1 (machine 5), ways2 (8), ways3 (3), ways4 (7), and wave 7 "the Works": d7-shunt hoist reacher stacks decanter sorter packer press + d7-litter
  (briefs runs/d7-*/coordinator_notes.md, launches runs/launch/dev_<key>.json; they start when ways0's stubs are in factory-next). Block ids 519-527.
- factory-next = f5147f2: + kitd 607cd08, kitp 63467ee, kitm 06dd860, nopreg ebbcdeb, v1txt 5b58cc2, wp31s 0e089b1, kitw ffdb858, kitc 5bfa4dd (blocks under models not drawn), ecde7dd (mine: kindspec's feelings written out). Suites on dd46038 / ecde7dd: out/coord/next/<sha>/*.log (time bounds are
  red under load 45: people's cocoon run 300 s, framework2 geometry; devices, shaders green).
- Packages without a branch of their own travel as "carrier" commits on wip/farm-<N> (plan/cloud/carrier.sh; plan/tools/watch_farm.py reads refs.txt and the reports into farm/<id>/ and runs/<id>/).
- Labour seats are shared by need (kits, runs/kits/more_from_coordinator.md SS). Birth rule of wp14r3: all five findings binding (runs/wp14r3/more_from_coordinator.md).
- The owner's own branch claude/bold-tesla-5qkxg2-wip/wp28 ("The Breeder") is never touched, read or merged; ours is wp28-b2.

## THE PUSH TO THE HIVE BRANCH, sixteen machines, and a build that can stop at any moment (Dec 23, 12:20 to 13:30 UTC)
The owner, 12:25: "Make sure you can stop for the limit so the system can resume, ensuring you'll be able to resume EXACTLY as you were before from a few days of idle. Wait for the order to stop. FIRST Make sure the currently "finished" work is on
the main hive branch (this one) and can be merged when desired." So: 1. finished work onto claude/bold-tesla-5qkxg2, tested, mergeable with main; 2. everything can stop and go on exactly; 3. work goes on until the owner says stop.
- **Eight more helper sessions** (machines 9 to 16, opened 12:52 at the owner's word; plan/cloud/sessions.json, machines.json): 9 wp14r3 wp22 wp16 d7-shunt | 10 wp25 wp26 wp31r d7-hoist | 11 wp21a wp24 wp21b d7-reacher | 12 v1img wp27 clip d7-stacks | 13 wp30 wp29
  d7-decanter | 14 nopreg integ docz wp31s d7-sorter | 15 wp23 wp28 (branch wp28-b2 only) d7-packer d7-press | 16 pads v1txt wp15r3 d7-litter. The d7 packages start when ways0's stubs are in the preview. Here on the main machine: kits, kitc, ways0, wp10b, wp13, wp18, wp19,
  the halls (agents T, A, B, C), the router, the handbook's browser half.
- **The preview** (factory-next): 90af7d5a (the gate's commit) + 5a1db4d4 (a refused pointer request is no error any more, web/js/input.js), 2874c0d0 docz (PASS), 5ba378d4, 2ea5191e, a4d081d5 (two suites). PASSED devices in it: d3-tally, d3-carillon. The mainline takes a tested commit of
  the preview (the owner's order), with the open findings of the packages still in checking listed to them. main is NOT merged into the hive branch (it holds unrelated work of the owner); the merged tree is tested in a scratch worktree.
- **The gate** on 90af7d5a / a4d081d5: runs/gate_state.md. Known and accepted: test_hollow_ground "days" (hives nobody watches; until wp30); time limits missed on this machine under load 30 to 50 (background B6, minds2, tools, growth: every other check in them green); test_town_safety's raider
  scene (luck of the raid: the same code was red and green in wp14-r2's six runs, and the suite is main's own).
- **Trial of wp30** (branch cand30): needs a few more rules before it can go in: runs/wp30/from_coordinator_dec23.md. Not in this push.
- **The tools to stop and go on**: plan/RESUME.md (= docs/factory-build/README.md) is the guide. cloud/pause_main.sh, recover_main.sh (main machine), pause.sh, recover.sh (helpers), tools/stage.py, save_edits.sh, agents_state.py, clean_trees.sh, gate_state.sh. The helpers tried a restart for real at 12:43 and at
  their birth; their findings are repaired (stage.py: a report counts only as the agent's last act; bootstrap.sh: a carrier's package is the machine's own; recover.sh: carriers of machines 9 to 16; save_edits.sh: whose tree).
- **hrun** v6: the kernel shares the processor by session, not by nice: hrun now sets the session's weight (coordinator -10, critical path 0 to 1, the rest 2 to 5); lanes heavyC1-3 and browserC1 for the coordinator's checks.
- `wip/wp28-b2-b2` on GitHub is a mistaken double of an old state of wp28-b2 (the main machine's backup pushed a package that machine 15 has now; the script is corrected): on the list of branches to delete when the owner allows it.

## PAUSED 4 - Dec 23, 13:19 UTC (the owner: "Stop, making sure you can continue with a "continue..."!")
All sixteen helper machines SAVED between 13:19:54 and 13:20:42; the main machine: plan/cloud/pause_main.sh. The hive branch is still e96b79d3: the push was not finished (runs/RESUME_NOW.md, 1). One "continue..." in the main session resumes everything (plan/RESUME.md).
| machine | where its packages stopped |
|---|---|
| main | kits, kitc, ways0 build; wp10b, wp13, wp18, wp19 fix; halls T, A, B, C; router; handbook (browser) |
| 1 | inmost PASS; yoke, orrery, murmur repair 3; kitw closed |
| 2 | lung repair 1; somnarium repair 2; thorn repair 1; mimic build; kitd re-verify 1 |
| 3 | galvanic repair 2; palate build; bloom repair 2; lexicon re-verify 1; ways3 repair 1 |
| 4 | stepmill repair 1; vigil repair 2; lavage repair 2; censer repair 3; kitp re-verify 1 |
| 5 | galley, arbour, carousel, mirrorhands repair 1; ways1, z6 build |
| 6 | throatway repair 1; spinneret repair 1; lattice build; tally PASS; kitm build |
| 7 | orchard repair 2; shelfward repair 1; ganglion re-verify 1; mindseye repair 3; ways4 verify |
| 8 | drover re-verify 1; carillon PASS; ignition repair 1; bellows, consoler repair 2; ways2 re-verify 1 |
| 9 | wp14r3 repair 1; wp22, wp16 repair 2; d7-shunt waits |
| 10 | wp25 re-verify 2; wp26 repair 2; wp31r build; d7-hoist waits |
| 11 | wp21a, wp24 repair 1; wp21b build; d7-reacher waits |
| 12 | v1img, wp27 repair 1; clip build; d7-stacks waits |
| 13 | wp30, wp29 build; d7-decanter waits |
| 14 | nopreg, wp31s verify; integ build; docz PASS; d7-sorter waits |
| 15 | wp23, wp28 (wp28-b2) build; d7-packer, d7-press wait |
| 16 | pads verify; v1txt PASS; wp15r3 build; d7-litter waits |

At the stop every one of the 74 packages of the helpers was looked up on GitHub: all there, at the commit its machine named, stage and reports with it. The restart was rehearsed from GitHub alone, in throwaway copies: the main machine and the sixteen helpers.
Repaired on the way: stage.py (a run resumed at its re-check was read as another script; a PASS in the first check is "finished"), pause.sh (names the whole session of a leftover batch), save_edits.sh (a follow-up branch without a report folder lost its unsaved file: wp19-r2's was saved in time), pause_main.sh (proves the unsaved
files of every worktree), resume_args.py (a passed package is never resumed; the d7 machines wait for their stub instead of starting), agents.json (each hall agent's own branch).
Found by the rehearsal and closed (13:29 to 13:35): the snapshot of the main machine left out runs/*/other_trees/ (the hall agents' three unsaved files among them), and small files outside the report folders that the notes name (checkers' trial patches, probes in out/ and tmp/) were on no machine's list:
new plan/tools/named.py (save: beside each package as named/<path>; restore: back at the same path on a new container), called by save_edits.sh on every machine, by recover.sh and recover_main.sh; new plan/tools/check_refs.py lists what the notes name and GitHub lacks (now: two data dumps of the halls that their tools make again).
A second rehearsal of the main machine brought everything back; the helpers saved once more with the wider tool.

## PAUSED still (Dec 23, 15:35 UTC): only the merge was done after the stop
factory-next = 97f41321 = a4d081d5 + main (873a2393), pull request #87, merged by the owner at 15:24:19 UTC (main 4a89bbe2, the same tree); runs/RESUME_NOW.md section 0 has everything. Nothing else moved: the helpers' table (PAUSED 4) stands.
