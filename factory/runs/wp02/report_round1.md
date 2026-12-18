# WP-02 Generator v2, part 2 - builder's report

Branch `factory-gen`, worktree `/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-gen`.
Base for the ownership check and the sweep: `factory` merge-base **2ace123** (wave 0, merged in at 8e1be7f; `factory`
itself is now at 5444a31 with WP-03/WP-04, not merged here - MG1 merges `factory-gen` into it).

**State at the close (02:04 UTC):** every change committed and signed (last 3f92fb7), worktree clean, owncheck CLEAN (34 files), merges into `factory` without conflict. Runs still queued on lane 23 when this was written: test_hollow.py and test_hollow_captive_mind.py at 3f92fb7, and the sweep's tail (work_devices, creative, ufo, hive_gen, smoke_server, test_creative, test_map_creative, holds, body_devices, aliens 4242) - they stop when this builder returns (lane 23 had been held for 6+ minutes by another package's browser run waiting on `browser.lock`); the verifier should run them: `chain4.sh <tag> "tests/test_hollow.py" "tests/test_hollow_captive_mind.py" ...` from `runs/wp02/`, or hrun directly.

Two builders: the first (cut off by usage limits / container restarts) wrote everything up to acfa351; the second (this
report's author, resuming at acfa351) reviewed that work, finished it (69ec8d4 .. the last commit) and ran the sweep.

How every run was made: heavy runs through `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp02/hrun23` (the
plan's `hrun` with lane 23 only, as the coordinator asked: `taskset -c 2,3`, `heavy23.lock`, `timeout -k 30`,
`PYTHONDONTWRITEBYTECODE=1 python3 -B`, per-package `TMPDIR`); light and Node runs through the plan's own
`plan/bin/hrun wp02 light`. Chains: `runs/wp02/chain4.sh` (this worktree), `chain3.sh` (the base tree),
`lchain.sh` (light). Every log is in `runs/wp02/logs/` (`<HHMMSS>_<pid>_<suite>.log`), one line each in
`logs/summary.txt` and the chain's `chain_<tag>.txt`. The base tree for the sweep is
`runs/wp02/base_2ace123/` (2ace123 as files). Lane 23 was shared with other agents' runs throughout (their
`timeout 2400` jobs queue on it too), so wall times include waits; the times below are the suites' own.

## 1. What the package delivers (plan.md WP-02; layout.md 16-21, 22.2 steps 5-10)

| item | where | commits |
|---|---|---|
| generator v2 (the three-deck factory), its dense stamp, the v1 freeze and pin | `hive_gen2.py`, `hive2/*`, `stamp.py`, `tests/test_hive_gen2.py`, `test_hive_v1_pin.py`, `tests/data/hive_gen_v1.sha1` | e28eeef, abdd9bc, 3b605a5 (part 1) |
| new hives grow from v2, the plan dispatched on `hive["gen"]` (old saves keep v1) | `manager.py` | b1c0d85 |
| routing: the portal graph, `plan_route`, legs and budgets, `LegWalk`, `route_time`, `legs()`, `nearest_door`, the cache and bad pairs | `route.py`, `hive2/graph.py`, `tests/test_hollow_route.py` | 2546ba9, f483d42, aabf6c0, 1a2d801 |
| siting v2 over the whole extent, the cover sweep, F6's guard and reasons | `site.py`, `tests/test_hollow_site2.py` | f506ac1 |
| founding as a job (`found.FoundJob`) in the Hollow's own worker process, F6 through it, the restore at load from the worker | `found.py`, `manager.py` | 8c34db0, 7a46f3b, aabf6c0, 69ec8d4 |
| integration K-1: `BASE["somnarium"] = (2, 3, 5)`, `GROW["somnarium"] = 0`, its proof in the matrix | `hive2/table.py`, `tests/test_hive_gen2.py` | 3147250, 0ebc535 |
| audit C1(b): no route into a hive for a walker under 18 (and no plain search in its place); never a minor activated inside | `route.py`, `manager.py`, `town_watch.py`, `tests/test_hollow_route.py`, `tests/test_hollow.py` | f483d42, acfa351 |
| audit 3.4 (founding): the pool path, never the thread fallback, and the meta round-tripping through pickle | `found.py`, `tests/test_hollow.py` | 7a46f3b, aabf6c0 |
| every walker on the router (layout.md 19.4) | `alien_actions.py` (HollowAction.route/far_go: every caste's walk; HollowPatrol per deck), `captive_mind.py` (escape, short walks), `holds.py` (crowned walk, the thrall's bolt), `town_watch.py` (rescuers, kin searching) | 2546ba9, a6b9a74, 313fec0, aabf6c0, acfa351, 1a2d801 |
| deck-aware activation (the 88 cap kept), `inside()` by room boxes, the radii | `manager.py` | 8c34db0, a6b9a74 |
| the walks' time limits stretched to their routes; one Keeper a captive; Sentinels on their own deck; the doors rule; a haul to the nearest gullet | `alien_actions.py`, `alien_mind.py`, `holds.py`, `manager.py` | a6b9a74, 313fec0, aabf6c0, 6507ec4, 0c36fb2 |
| a free Keeper's choice of the Cantor's orders in a v2 hive (age, deck, need) | `alien_mind.py` | be19104 |
| the tow tether's hard limit kept on a ledge; a captive's escape re-plans a lost leg below the surface, a seal-door between holds her | `holds.py`, `captive_mind.py` | 5ac38ce, a739151, 3f92fb7 |
| docs: files table, founding, "The factory below", the suites | `docs/hollow.md`, `docs/testing.md` | b1c0d85, 313fec0, d48859c, 6507ec4, e4c9b72, b79d879, 1d25025 |

## 2. The resume: review of the first builder's work, and what was finished

Reviewed (read in full: the diffs of 3147250..acfa351 and the run logs in `runs/wp02/logs/` and `dbg*/`):
* K-1, C1(b), founding/restore/pickling, activation/inside/radii, the doors warden, the Keepers' claims, Sentinels'
  decks, the haul to a gullet: kept as they are (each read against layout.md 17-20 and the audit rows; `door_occupied`
  covers the player, the warden never shuts a slack door, `shutdown()` retires the worker).
* The two out-of-package edits of the interrupted WIP (8c34db0: `hooks.py` cage_blame's radius, `logistics.py`'s watch
  radius and belt sweep) had been reverted in ded23b1, whose message promised the patches in this report - they were
  not there; they are now: `runs/wp02/handoff_hooks_logistics.patch` (section 6).

Finished in this session:
1. **69ec8d4 - a driven session founds in fixed ticks.** Founding's budgets (4 ms of siting a tick; the worker waited on
   only in the tick's idle time) also applied to a session ticked by its caller (every world suite: `s.stop()` then
   `s._tick()`), so a hive grew ~500 ticks after the roll began (`dbg3/roll.py`, `logs/003340_21730_roll.log`: 494
   ticks for the first) - after the 600 a suite waits on a busy machine (`test_hollow_captive_mind`: "the world grew
   hives (0)", `logs/000922_7425_...`), and on a different tick every run, so the rest of the world (the clock, the
   Cantor's orders, who stood where) differed run to run. `found.driven(s)` (Session.running false): a job runs as
   far as it goes each tick and waits for its worker (up to 120 s), a far hive's restore is waited for, the stamp queue
   is done in the tick. The worker process is still used (audit 3.4's check reads `('build', 'kept:process')`,
   `('compile', 'process')`); the game's own loop keeps every budget of layout.md 17.4.
2. **1a2d801 - the captive's short walks** (layout.md 19.4's last row): to a bowl, to the woman beside her, away from
   one of them, to someone from outside: her plain search with its own budget inside her segment or the next
   (`route.near_segs`), leg by leg as a called walk (never through a door) farther (`LegWalk.go_short`); v1 hives as
   before. (Called walks of the Carillon/ECONOMY do not exist yet: their packages call `go_route(who=CALLED)`.)
3. **be19104 - the Keepers' orders in a v2 hive** (see section 5, finding A).
4. **b79d879 - docs** for 1-3.
5. **5ac38ce - the tow tether's hard limit on a ledge** (section 5, finding E): test_hollow_holds red once.
6. **a739151 - a captive's escape re-plans a lost leg; a seal-door between holds her** (section 5, finding F):
   test_hollow.py's deck-3 escape red once.
7. **1d25025 - docs** for 5-6.
8. **3f92fb7 - the escape's re-plan and its door search only below the surface** (finding F: a739151's re-plan ran on
   the surface too and sent her to pound on the gate's own door 6 m short of its inside).

## 3. Acceptance (plan.md WP-02 "Acceptance"; LAYOUT 21)

| check | command | result |
|---|---|---|
| `test_hive_v1_pin.py` unchanged and green | `hrun wp02 light 600 tests/test_hive_v1_pin.py` | rc 0, 2 s: "v1 frozen: 34 pinned digests match" (`012318_10122`); also on the would-be merge with `factory` (`012909_12273`) |
| `test_hive_gen2.py`: 30 plans < 90 s, counts = the table with K-1, the Somnarium's sixth row stand reached, D7 rails, no duck spot | `hrun23 wp02 heavy 1500 tests/test_hive_gen2.py` | rc 0: "all v2 blueprint checks passed (30 plans, 59.7 s)" on two cores (`014855_18998`; the first builder's 71.7 s, `234821_2220`); K-1 is its check (m) |
| `test_hollow_route.py` (< 40 s; the 17.9-year-old) | `hrun wp02 light 600 tests/test_hollow_route.py` | rc 0, 7 s, 66 checks (`012325_10207`): 101/159/197 stands reached leg by leg, worst leg 291/562/716 nodes; the 17.9-year-old 0 of 101/159/197 (18.0: all), only the way out from deck 3; near_segs 308/36/3072 .. 346/50/3072 pairs |
| `test_hollow_site2.py` (< 5 s) | `hrun wp02 light 600 tests/test_hollow_site2.py` | rc 0, 1.2 s, 34 checks (`012332_10289`) |
| `test_hollow.py` (v2 end to end; a gen-1 save restores and stamps exactly as before; the pickling check) | `hrun23 wp02 heavy 1500 tests/test_hollow.py` | see the sweep's row (section 4): all 75 checks ok at 69ec8d4 (105 s) incl. "the v1 hive restores as v1 ... its stamp is exactly what it was" and "audit 3.4: ... pickled both ways" / "round-trips through pickle"; the escape checks then red once each and fixed (finding F) |
| `test_hive_gen.py` unchanged (not in this package's diff) | `hrun23 wp02 heavy 1500 tests/test_hive_gen.py` | queued at the report's close, not reached (lane 23 held by another package's browser run waiting on `browser.lock`) (`hive_gen.py` and `test_hive_gen.py` are untouched by this branch; `test_hive_v1_pin.py` pins v1's whole output: ok) |
| mutation: C1(b)'s route guards off (`runs/wp02/mut_c1b`, `if False and lg and minor(who)`, `if True or not minor(who)`) | `hrun wp02 light 300 tests/test_hollow_route.py` in the mutant | 3 FAILED (one per size: "a 17.9-year-old walker gets no route into the hive"), `logs/005049_32225_test_hollow_route.log` |


## 4. The Hollow sweep (plan 4.3) on this branch against 2ace123

Suites of 4.3 that exist in this phase (the others - registry, words, panel_math, panel, economy, logistics, growth,
cantor2, background, minds2, kind, balance, tools, factory_client, biomech, standins, decks, chores, panel_client,
plan_msg, castes2, floor2, controls_fuzz, framework2, saves, factory_world, shaders - do not exist at 2ace123 or on
this branch; registry, words and panel_math exist on `factory` and were run on the would-be merge, below). Branch:
this worktree at the commit named; base: `runs/wp02/base_2ace123`. Log names are `runs/wp02/logs/<name>.log`.

**Light and Node** (unlocked, `plan/bin/hrun wp02 light`):

| suite | branch | base 2ace123 |
|---|---|---|
| test_hollow_lines.py | ok (012317_10100) | ok (011342_7270) |
| test_hive_v1_pin.py | ok, 34 digests (012318_10122) | - (part 1's new file) |
| test_hollow_safety.py --unit | ok (012320_10163) | ok (011713_8123) |
| test_hollow_work_devices.py --unit | ok (012324_10185) | ok (012048_9260) |
| test_hollow_route.py / test_hollow_site2.py | ok 7 s / ok 1.2 s | - (new files) |
| test_hollow_devices.py (Node) | ok (012333_10315) | ok (012048_9278) |
| test_hollow_people.py --no-browser | ok (012334_10344) | ok (012049_9303) |
| test_hollow_ufo_client.py | ok (012335_10380) | ok (012050_9341) |
| test_hud.py --no-browser | ok (012336_10418) | ok (012051_9366) |

On the would-be merge with `factory` 5444a31 (`git merge-tree --write-tree factory factory-gen`: no conflict - tree
a9b437c at be19104/b79d879, extracted to `out/wp02/merged_a9b437c`; at the last commit 3f92fb7 tree e43b9b8, no conflict either): test_hollow_registry ok, test_hollow_panel_math ok,
test_hollow_words ok (66 server files, 106 docs files: no forbidden word in this package's strings or docs),
test_hive_v1_pin ok, test_hollow_route --quick ok, test_hollow_site2 ok (`chain_merged.txt`).

**Heavy** (lane 23, `hrun23 wp02 heavy`):

| suite | branch (this session's runs, in order; the code at each run's start) | base 2ace123 |
|---|---|---|
| test_hollow.py | ok 105 s (01:10, 69ec8d4); FAIL 1 (01:46: the deck-3 escape - finding F); FAIL 1 (01:52, a739151: the slack-door run to the gate - finding F); at 3f92fb7 queued at the report's close, not reached (lane 23 held by another package's browser run waiting on `browser.lock`) | ok 51 s (012613_11365) |
| test_hollow_aliens.py 4242 | ok (01:04, the first builder's code); FAIL 4 (01:12: the Mask's lure (b) - finding D); FAIL 3 (01:23: section 5 at dusk - finding B); with the proposed test line ok (01:38, dbg4/aliens_day5.py); the sweep's last run of 4242 queued at the report's close, not reached (lane 23 held by another package's browser run waiting on `browser.lock`) | ok (00:32, the first builder's run: 003217_21183) |
| test_hollow_aliens.py (777) | FAIL 4 (01:07, v1's order rule: the order never taken - finding A); FAIL 5 (01:51, be19104: taken, not done; section 10's freed captive not chased - finding A) | FAIL 1 ("a Keeper fed the pen", 012057_9436) |
| test_hollow_captive_mind.py | ok (01:04); FAIL 1 (01:31: a lone deck-3 Dynamo walker kept "walk" - finding C); ok (dbg4/cm.py, 01:36); the run at a739151/3f92fb7 queued at the report's close, not reached (lane 23 held by another package's browser run waiting on `browser.lock`) | ok (013618_14631) |
| test_hollow_town_watch.py | ok 23 s (01:09); ok (01:32) - "a Mask by night: watching it they grow suspicious, look by look" ok both | ok (015042_19638) |
| test_hollow_holds.py | FAIL 1 (01:35: 5.96 m on a ledge - finding E); ok 54 s, ok 49 s (01:46, 01:49, 5ac38ce: 5.69 m) | ok (013933_16780) |
| test_hollow_body_devices.py | ok (01:39, 013903_16689) | ok 41 s (013207_13559) |
| test_hive_gen2.py | ok, 30 plans 59.7 s (014855_18998) | - (new) |
| test_hollow_work_devices.py | queued at the report's close, not reached (lane 23 held by another package's browser run waiting on `browser.lock`) (its --unit part ok) | ok (013337_13913) |
| test_hollow_safety.py | ok (015653_22686) | (its --unit part ok; the world part not run) |
| test_hollow_creative.py | queued at the report's close, not reached (lane 23 held by another package's browser run waiting on `browser.lock`) | ok (014710_18300) |
| test_hollow_ufo.py | queued at the report's close, not reached (lane 23 held by another package's browser run waiting on `browser.lock`) | ok (015256_20805) |
| test_hive_gen.py, smoke_server.py, test_creative.py, test_map_creative.py | queued at the report's close, not reached (lane 23 held by another package's browser run waiting on `browser.lock`) | test_hive_gen queued at the report's close, not reached (lane 23 held by another package's browser run waiting on `browser.lock`); the others not reached |

**Browser** (`test_hollow_people.py`, `test_display_stand.py`, `test_hud.py` with their browser parts): not run in this session - lane 23 was queued with heavy runs to the end and `browser.lock` was held by other agents' runs; WP-02's diff touches no client file (`web/`), and none of the three founds a hive (their `--no-browser` parts ran: ok above). Left to the verifier, one at a time.

## 5. Findings while finishing, and deviations

**A. test_hollow_aliens.py, default seed 777, section 2 (a Keeper carries out an order).** The world's v2 hive h2
(medium, archive) has v1's crew: three Keepers. Instrumented (`dbg4/keeper.py`, a copy of the test cut after section 2
printing the Keepers and the orders every 20 s; logs `011132_6013_keeper.log`, `011545_7699_keeper.log`,
`011942_8885_keeper.log`): at the test's order (t=313) the three Keepers were leading five gallery orders given at
t=250; read (310), voice kept (340), drained (400, 400) and rested (522, 586) orders followed. A fetch and a lead take
~100 s each in a v2 hive (from deck 1 to a deck-2 frame the route climbs to the courtyard and down again), so the
three carry ~1.5 orders a minute where the Cantor gives ~4. With v1's rule (the nearest captive first) the test's order
was never taken in 300 s (`010705_4093_test_hollow_aliens.log`). With be19104 (in a v2 hive: +30 m a deck between,
-1 m a second waited, the vital floor's first, a gallery order last) it is taken at t=532 and led; with -2 m a second it
is taken at t=403 - and still not done by the test's end at t=613: her cradle was filled meanwhile and she was led on
to a Memory Loom up on deck 1 (`011942_8885_keeper.log`). No order rule fixes a throughput gap of 2.5x; the crews per
deck and the Throatway's handoffs that close it are castes v2's (ECONOMY 6.4: Keepers 6/9/12; WP-23, wired by WP-30).
be19104 is kept (no order waits for good; the vital floor's first). **This check stays red on the default seed until
castes v2**; seed 4242 (a large hive, four Keepers) passes it every run. The sweep's run of 777 on the final code
(`015142_19970_test_hollow_aliens.log`): the order taken by n992 and led - and, as above, not done by the end - and,
in section 10, the captive the player frees is not chased ("one of the hive went after her with a sting (a None)"):
all three Keepers were in the middle of orders, and a Keeper on an order (`HollowOrder`, a `HollowLead`) is not
interruptible, even in its fetch, which alone takes ~100 s in a v2 hive (in the 01:07 and the base runs one Keeper
happened to be free and took her back). Same cause: the medium hive's three Keepers never have a free hand. Not
changed here (letting a Keeper's fetch be interrupted is a castes decision: WP-23).

**B. test_hollow_aliens.py 4242, section 5 (a Sentinel and the player inside the walls) - red in some runs (00:52, 01:23:
"a screech (0)", "a Sentinel fights the intruder", the alarm 0.00 -> 0.98).** The cause is the clock, not the hive: the
test sets 11:00 once at the start; section 2's order takes ~5400 ticks in a v2 hive (v1: well under 2000), so section 5
starts at 18:00-19:00 - dusk - where v1 left it in the early afternoon. Instrumented (`dbg4/sent.py`, the test cut
after section 5, printing the Sentinels, the hostile creatures and the deaths every 5 s): with PYTHONHASHSEED 12 at
18:54 a ghoul (c151) and then two more and a night stalker come at the walls and the Sentinel the player was set before
fights the ghoul ("It strikes at the Choir."; `013530_14388_sent.log`); with 11 at 18:02 the dusk light slows its sight
and it notices the player only after ~25 s (`013209_13578_sent.log`). In the red runs the creatures killed hive units
(each death +0.5 alarm - hooks.py: the 0.98; in 00:52's run every Reaper was dead, the test's IndexError) and the
Sentinels fought them, not the player. The test turns the night's creatures off only from section 7 on. The fix is the
test's (WP-23's file, not this package's): set the hour before section 5 as sections 7 and 8 set theirs -
`set_hour(s, 11.0)` before "# 5. a Sentinel and the player inside the walls" - proposed and tried in a scratch copy
(`dbg4/aliens_day5.py`, the test with that one line): with PYTHONHASHSEED 12 - the run whose dusk brought the ghouls -
**all checks passed** (156 s; the screech, the fight and the blow at once; `logs/013846_16620_aliens_day5.log`).

**C. test_hollow_captive_mind.py, "every held captive changes modes in 30 s"** - red in 1 of 4 runs on this branch
(01:31, a crowned Dynamo walker alone on deck 3 held "walk" the whole 30 s; earlier the coordinator's "lone deck-3 loom
worker"). Instrumented (`dbg4/cm.py`, the suite's world section printing every held captive in the world: deck,
room, horizontal distance, the penalised distance of layout.md 20.4, the modes seen, the nearest aliens; logs
`013628_14809_cm.log` and the next): of the 16 held in the world with the player at the hive's centre on deck 1, 3 are
on deck 1, 7 on deck 2 and 6 on deck 3 - the deck-3 workers (two crowned Dynamo walkers in the Coil Hall, two crowned
loom workers in the Loom Hall) have no one within 27-50 m. A crowned worker's "walk"/"work" scores 0.4 + 0.5 quell +
0.3 grip (about 1.05 with a fresh crown) and loses 0.3 + 0.2 a renewal when due (every 6-14 s): with no fear jump, no
one near, nobody from outside in sight (the sharp changes that re-score in a v1 hive, where every machine is round the
player), she keeps walking two renewals and more - 30 s - unless her own despair or will is high. It is the captive
mind doing what it should for a lone, crowned, unfrightened worker; the check's 30 s assumed v1's compact hive, where
the player stands among every device. Layout.md 20.4's literal cut (penalised distance < 72) would keep the deck-3
workers out of the world, but also all but 3 of the 16 (the suite then fails "people held in its devices come into
the world (>= 8)"), so it is no fix. The fix is the suite's (WP-08 -> WP-24's file): ask the change of those near the
player (its deck, or within ~30 m), or watch 60 s. Not changed here: captive_mind.py's mode tuning is shared with v1
hives and WP-08 is editing the file now.

**D. Other intermittent reds seen once.** test_hollow_aliens 4242 section 8(b) at 01:12 (the Mask led the willing woman
but gave the lure up; she still followed it at 23:48, past the Masks' evening) - in a town 160 m from the hive, where no
WP-02 code runs but the castes' walks, whose routes fall back to the plain search when both ends are outside a hive;
not reproduced since. The base tree (2ace123, v1 hives) is not green either on the default seed: "a Keeper fed the pen"
FAILED there (`012057_9436_test_hollow_aliens.log`).

**E. test_hollow_holds.py, "led behind the walking holder she is never more than the cord and its slack away"** - red
once on this branch (5.96 m, the Reaper 3.8 m above her; `013553_14451_test_hollow_holds.log`), green at 00:50 and on
the base. The test walks the Reaper over the land round the hive's compound; a v2 hive is sited elsewhere than v1's,
and this walk climbs a ledge where every point of the holder's trail was embedded for her at a step's edge, so the
clamp (`holds._clamp`) left her at her last good place until SNAP_FAR (12 m). 5ac38ce: after the pull (unchanged,
now `_clamp_pull`), more than 0.3 m past the hard limit (length + CLAMP_SLACK, measured flat - which a working pull
never exceeds) she is set just behind the holder (`_snap_behind`, as when it jumps). Since: green 2 of 2 (5.69 m at
the same ledge both runs: `014648_18201`, `014950_19300`).

**F. test_hollow.py, "a captive loose on deck 3 makes for the gate and ... pounds on the first one between"** - red
once (`014614_18053_test_hollow.log`: her escape ended after 1 s at the deck-3 stand). A leg of her route came back
"stuck", the escape went to its door phase with no door in reach, and the gate's own doors - opened minutes before by
the walker of the check above - read as not sealed, so she took the gate for open and ran "home", which ended the
escape. a739151: in a v2 hive a lost leg re-plans her way from where she stands (twice at most), and below the surface
"sealed" is also a seal-door shut between her and the gate (no route for a keyless walker). Its next run
(`015255_20781`): the deck-3 check ok (at the door after 23.5 s) - and the slack-door run red: her last leg to the
gate's inside came back "stuck" on the surface, the new re-plan found no route there (the router leaves surface-to-
surface walks to her own search), took the gate's own door for "the first door between" and sent her to pound on it
6 m short. 3f92fb7: the re-plan and the `nearest_door` search only below the surface. Its run (test_hollow.py at 3f92fb7) is queued at the report's close, not reached (lane 23 held by another package's browser run waiting on `browser.lock`): the surface behaviour it restores is the one test_hollow.py passed with twice (01:10, and the first builder's 00:47).

**Deviations from the plan, with reasons.**
1. `found.driven` (69ec8d4) is not in layout.md 17.4: a session ticked by its caller (tests, tools) waits for its worker
   instead of keeping the game loop's budgets, so founding is deterministic in ticks; the real loop is unchanged.
2. Activation by deck (a6b9a74, first builder) orders the hive's people by the deck penalty within ACTIVE_R and keeps
   the cap, instead of layout.md 20.4's literal "d (penalised) < 72" cut: until the tile-borne stand-ins (decision
   5(b), WP-18/19/20) draw an occupant who is not in the world, a cut would leave a held woman on a deck below the
   player undrawn and out of the Keepers' reach; a hive that fills the world leaves out the far decks first (the
   layout's intent), and test_hollow.py proves both. The Keepers and Sentinels count no decks.
3. be19104 (the Keepers' order rule in a v2 hive) is a mind change outside the layout, for A.
4. Heavy runs on lane 23 only (the coordinator's instruction): `runs/wp02/hrun23` is the plan's hrun with lane 01
   skipped.

## 6. Hand-offs (outside WP-02's files)

* `sentient/hollow/hooks.py` (WP-08 in flight, then WP-20/21/30): `cage_blame` reads `H.hive_at(n.pos, pad=16.0)` (the
  hive's reach + 16: v1 60 as before, a v2 hive its farthest hall's + 16) instead of `r=60.0` (layout.md 20.3).
* `sentient/hollow/logistics.py` (WP-15): the watch radius `max(96, r + 30)` and the belt sweep per belt line (v2 belt
  lines lie on decks 2 and 3, far from the surface centre the v1 sweep of 60 looks round).
* Both as a patch: `runs/wp02/handoff_hooks_logistics.patch` (the WIP's own diff, 8c34db0); no suite of the sweep
  fails without them.

## 7. Notes for the verifier and the coordinator

* **Proposed test changes for the files' owners (not made here; each needs the coordinator's word):**
  1. `tests/test_hollow_aliens.py` (WP-23): `set_hour(s, 11.0)` before "# 5. a Sentinel and the player inside the
     walls" (as sections 7 and 8 set theirs) - finding B; tried in `dbg4/aliens_day5.py`: all checks passed with the
     hash seed whose dusk had brought the ghouls.
  2. `tests/test_hollow_captive_mind.py` (WP-08 -> WP-24), `sec_world`: ask "changes modes in 30 s" of the held
     captives on the player's deck or within ~30 m (or watch 60 s) - finding C.
  3. The default seed's Keeper-order check (finding A) needs castes v2's crews, not a test change.
* **Mutations to re-run** (plan 4.2): C1(b)'s route guards (`runs/wp02/mut_c1b`: 3 FAILED, one a size); not done:
  `manager._minor_inside` returning False (test_hollow.py's "someone of 2.5 inside the hive is never brought into the
  world there" should go red), and `found.driven` returning False (the suites' roll then takes ~500 ticks again:
  `dbg3/roll.py` prints it).
* **Determinism**: with 69ec8d4 a world suite's founding is tick-exact, but the world suites are still not run-to-run
  deterministic: Python's string hashing is salted per process (`hash(n.id)` in alien_mind's guard spots, set orders),
  chunks come from worker processes as they come. `PYTHONHASHSEED=<n>` fixes the first (the dbg4 runs used 11, 12, 21).
* **Lane 23 was shared** with other agents' runs (their `timeout 2400` world suites and a browser run holding lane 23
  while waiting for `browser.lock`), so the wall times in `summary.txt` include long waits; the suites' own times are in
  their logs' last lines.
* **Old scratch**: `runs/wp02/dbg*/` are instrumented copies of suites (each imports the worktree by absolute path);
  `chain*.sh`, `lchain.sh`, `hrun23` are the run scripts; `base_2ace123/` and `mut_c1b/` are trees for the sweep and
  the mutation; `out/wp02/merged_a9b437c/` is the would-be merge with `factory`.
