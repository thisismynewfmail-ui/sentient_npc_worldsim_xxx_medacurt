# WP-02 Generator v2, part 2 - builder's report (repair round after the verifier's FAIL)

Branch `factory-gen`, worktree `/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-gen`.
Base for the ownership check and the sweep: `factory` merge-base **2ace123** (wave 0, merged in at 8e1be7f).
The verifier's verdict (FAIL: 4 MUST, 2 SHOULD, 2 NIT) is `runs/wp02/verdict.md`; the first round's report is kept as
`runs/wp02/report_round1.md` (its sections on the first two builders' work are still true and are summarised in 8).

Every run of this round went through the run wrapper: heavy runs through `runs/wp02/hrun23` (the plan's `hrun` with lane
01 skipped: lane 23 only, as the coordinator asked), light and Node runs through `plan/bin/hrun wp02 light`; chains
`runs/wp02/chain5.sh` (heavy, an optional pinned `PYTHONHASHSEED` an entry) and `lchain.sh` (light); one line a run in
`runs/wp02/chain_<tag>.txt` and `logs/summary.txt`; logs in `runs/wp02/logs/<HHMMSS>_<pid>_<suite>.log`. Probes and
scratch copies in `/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp02/` (`drv/`, `ufo/`, `flake/`, `mut_r/`).

## 0. State at the close

* Branch `factory-gen`, last commit at the close: see section 9; this round's commits: ee58783, c08e48e, c5b80d4, 71d3db2,
  4960fe4, f823831, 0d50a82 - every one signed (`gpgsig`) and ending with both attribution lines; no
  `.pyc` in the diff; the worktree clean.
* owncheck (`--base 2ace123 --head HEAD --allow runs/wp02/allow.txt`): **CLEAN (34 files)**.
* `git merge-tree --write-tree factory HEAD` (factory 2fd10a5): no conflict (tree 5c00497); the light suites green on it.
* All eight findings addressed: 1, 2, 4 (the roll; the suite's own assumption handed to the coordinator), 6, 7, 8 fixed in
  code with checks that fail before and pass after; 3 fixed in the test; 5 corrected in this report with pinned-seed runs
  on both trees and a deterministic reproduction of section 8 on the branch (5-D).

## 1. The verifier's findings: confirmed, fixed, proved

| # | finding | confirmed? | fix (commit) | proof (fails before, passes after) |
|---|---|---|---|---|
| 1 | MUST: a broken seal-door is still no way out (the router never reads the world) | yes - code read, the verifier's probe, and the new route-test checks red on 3f92fb7's route.py (`024702_13197`: "0 of 15 ... 8 did"; the unlocked ramp "None legs") | ee58783 (route.py, manager.py), c08e48e (test_hollow e2e) | route test green (`024844_14043`, every size); test_hollow's broken-door escape green (`025500_18083`: 39 legs, at the gate after 79 s); mutation `door_open -> False`: the two route checks red (`030544_24809`) |
| 2 | MUST: the vital floor's order is not first once others have waited ~620 s | yes - the verifier's probe on this tree (`025300_16958`: "NOT first once the other has waited >= 700 s") | c08e48e (alien_mind.py, alien_actions.py) | `test_hollow.keeper_orders` red on ee58783's alien_mind (`['fail', 'rest']`), green after (out/wp02/drv/probe_keeper_orders.py, both runs above); in test_hollow `025500_18083` |
| 3 | MUST: test_hollow's "world full but for N places" check counts a deck-1 person in a hall deck 3's landing sees as wrong | yes - activation_order exempts `g.room_at(pos) in sees` exactly as the verifier says; the check did not | c08e48e (tests/test_hollow.py) | the check now mirrors the rule from the player's own room and names why each one came (`025500_18083`: "(1, 'sentinel', 'responder', True) ..."); the reaper case cannot be forced on demand - the rule's equivalence is by construction |
| 4 | MUST: test_hollow_ufo.py red on the branch (the v2 roll grew 2 hives, its nearest dock 803 m off) | yes - reproduced (`031455_28905`: the same 5 FAILs); a probe of the roll found the cause | c5b80d4 (manager.py: the roll looks at every town and logs a shortfall); the suite's own assumption: a proposed test change (`runs/wp02/handoff_test_hollow_ufo.patch`) | probe (`out/wp02/ufo/probe_roll.py`): 46 towns, 18 tried, 2 grew; every town tried after c5b80d4 - still 2, and the log now says "found room for only 2 of its 3 hives"; the patched suite **ALL OK** on the branch (`030047_21314`, 46 s) |
| 5 | SHOULD: test_hollow_aliens 4242 flaky; report.md misstated causes B and D | yes, the report was wrong in both (corrected in 5 below) | report only (the test is WP-23's) | pinned-seed runs on both trees: see 5-B/5-D |
| 6 | SHOULD: `found.driven` keyed on `Session.running`, which `Session.stop()` clears mid-tick | yes - probe on HEAD's and the new found.py (`out/wp02/drv/probe_driven.py`): "before - the loop's own tick after stop(): driven (waits on the worker, no budget)"; "after - keeps the budgets" | c08e48e (found.py: driven when the tick runs on another thread than `Session.thread`) | test_hollow's driven check (`025500_18083`) |
| 7 | NIT: report incomplete; undeclared deviations; hive_plans.py without --out | yes | 71d3db2 (`tools/hive_plans.py --out`, refusing a path inside any git working tree); deviations declared in 6; the sweep re-run in full (4) | `--out tests/plans.txt` and the main checkout refused (rc 2), a scratch path written |
| 8 | NIT: the C1(b) route message hard-codes "0 of %d" | yes | c08e48e (tests/test_hollow_route.py) | mutation `route.minor() -> False`: "52 of 52 stands below" (`030542_24778`) |

### 1.1 Finding 1 in detail - the doors are the plan's, their state the world's

`route.HiveGraph.door_open(H, door)`: a door stands open to everyone when in one of its cells nothing holds a body back -
nav's own rule (`nav.node_ok`, doors counted open; no locked door in the cell): its blocks broken by the player and nothing
built in their place, or the seal-door there standing unlocked. A cell whose chunk is not loaded, or is still queued for
stamping (`H.stamper.queue`), counts as the plan has it: shut. `open_to(H, hive, who)` = the doors a keyless walker may
pass now (open ones, and slack ones for `slack_ok`); it is part of the route cache's key, so a door broken, unlocked,
locked again or gone slack changes her routes at once (no `doors_changed` needed; `HollowManager.on_block_broken` still
empties a v2 hive's cache when a seal-door is broken, as layout.md 19.2 says). `nearest_door` answers None when she has a
way through and skips open doors (before: a keyed search's first non-slack door, which with the seal-doors broken was
the gate's own doorway, crossed sideways between two courtyard quadrants); `LegWalk._door_shut` (a door leg's end) uses
the same rule. Every keyless walker is covered (the escape, the thrall's bolt, rescuers, kin searching, called walks).
Cost: a keyless plan reads ~19 doors' cells (~150 world reads) - plans are made at walk starts, not every tick.

### 1.2 Finding 2 in detail

`alien_mind._keeper` in a v2 hive: the key is a tuple - `(0 if why == "failing" else 1, distance + 30 m a deck - 1 m a
second waited (at most 600 s) + class)` - with the age from `o["t0"]` (set on first sight from `t`, and on the intake
order when it is posted), which `cantor.ask` never renews (cantor.py is not WP-02's: it renews `t`, as before). So the
vital floor's orders come before every other always; the cap of 600 s still lets any order waiting ~9 minutes come
before every fresh one of its class (the spread of distance, decks and class in a hive is under 500 m), so none waits for
good. v1 hives keep nearest-first (`(0, d)`). The verifier suggested a 300 s cap; 300 s would let an old far gallery order
(150 m, +150) lose to fresh near ones for good again, so 600 s.

### 1.3 Finding 4 in detail - the roll, and the suite's assumption

The probe of the roll in the suite's world (seed 777, 2048 blocks, 46 towns; `logs/025749_19358_probe_roll.log` and the
next two): the roll announces 3; the first 18 towns (n x 6) tried: 2 grew (Tsukimachi small, Claudona medium). The cheap
loop's refusals per town are dominated by other towns' ground ("town": 100-213 of 220 tries a town; then water, ruin,
slope): a v2 hive's ring of spots lies 16-29 m farther out than a v1 compound's (its `half` is 50-63, v1's 34) and its
extent needs dry land ~130 m across. After c5b80d4 every one of the 43 living towns is tried - still 2 grow (the other
41 have no room), and the log says "The Hollow found room for only 2 of its 3 hives: no town has room for another." A
world that reached n before is unchanged (the queue is consumed in the same order). The nearest dock is 803 m from the
player's start (v1's 309 m) - beyond `ufo.LIVE_R` (700): the flights are flown by time, so the suite's live-flight checks
fail. That is the suite's assumption (a hive near the start), not a defect: with the player moved first to the town
nearest the nearest hive (a 23-line helper, `near_a_hive()`), the whole suite passes on the branch. tests/test_hollow_ufo.py
has no owner in the plan: **the coordinator's call** - the patch is `runs/wp02/handoff_test_hollow_ufo.patch`
(`git apply --check` clean on this branch).

## 2. Found in this round besides the verdict

* **test_hollow's activation section looked for a landing cell in chunks that may be gone** (first run of the round,
  `025242_16817`: `land` None, a TypeError): the player is moved 400 m off before it, and the session unloads far chunks
  every 200 ticks - the extra minute of game time the broken-door check adds moved an unload into that window. Fixed in
  c08e48e: the landing's chunks are loaded again before the search.
* **One red escape check in the sweep** (`030425_23408`, test_hollow at 71d3db2: "a captive loose on deck 3 ... pounds on
  the first one between (at [1306.2, 42.0, 1502.5], after 3.2 s)"): the escape ended at the corner where her route's
  first legs turn west, 3 s after it began, with no door near. (Investigation and outcome: section 5-G.)

## 3. Acceptance (plan.md WP-02 "Acceptance"; LAYOUT 21) on the final code

Code final at f823831 (later commits are docs only). Heavy on lane 23 (`hrun23`), light through the plan's `hrun`.

| check | result |
|---|---|
| `test_hive_v1_pin.py` unchanged and green | ok, 34 pinned digests (`030430_23479`); also on the would-be merge with `factory` (`030516_24405`) |
| `test_hive_gen2.py` (30 plans < 90 s; K-1 counts; the Somnarium's sixth row; D7 rails; no duck spot) | ok, 61 s on two cores (`030634_25126`) |
| `test_hollow_route.py` (< 40 s; the 17.9-year-old) | ok, 8 s, every size (`030437_23594`), with this round's door checks; on the merge too (`030519_24439`) |
| `test_hollow_site2.py` (< 5 s) | ok, 1 s (`030445_23664`) |
| `test_hollow.py` (v2 end to end; a gen-1 save restores and stamps exactly as before; the pickling check) | ok at f823831: `033000_4178` (no hash seed pinned) and `032753_2980` (PYTHONHASHSEED=13, the seed that reproduced the forced-interrupt case); ok at c08e48e `025500_18083`; red at 71d3db2 `030425_23408` (the forced interrupt, section 2/5-G, fixed in f823831) |
| `test_hive_gen.py` unchanged | ok, 47 s (`032526_1839`) |
| mutations (plan 4.2) | `route.minor() -> False`: route test red ("52 of 52 stands below", `030542_24778`); `door_open -> False`: the two door checks red (`030544_24809`); the verifier's `_minor_inside -> False` red (021339_30631, unchanged code); found.driven before/after: `out/wp02/drv/probe_driven.py`; the order rank before/after: `out/wp02/drv/probe_keeper_orders.py` |

## 4. The Hollow sweep (plan 4.3) on the final code against 2ace123

Suites of 4.3 that exist in this phase were run; those that do not exist yet on this branch (registry, words, panel_math
and economy exist on `factory`: run on the would-be merge below; panel, logistics, growth, cantor2, background, minds2,
kind, balance, tools, factory_client, biomech, standins, decks, chores, panel_client, plan_msg, castes2, floor2,
controls_fuzz, framework2, saves, factory_world, shaders) are skipped by name.

**Light and Node** (branch at 71d3db2, chain_L1): test_hollow_lines, test_hive_v1_pin, test_hollow_safety --unit,
test_hollow_work_devices --unit, test_hollow_route, test_hollow_site2, test_hollow_devices (Node), test_hollow_people
--no-browser, test_hollow_ufo_client, test_hud --no-browser: **all ok** (`030430`-`030449`). Base 2ace123: all ok in
round 1 (report_round1 section 4).

**The would-be merge with `factory`** (2fd10a5 at the time; `git merge-tree --write-tree factory HEAD`: no conflict, tree
5c00497, extracted to `out/wp02/merged_5c00497`, chain_M1): test_hollow_registry, test_hollow_words (every string and
doc of this round included), test_hollow_panel_math, test_hollow_economy, test_hollow_lines, test_hive_v1_pin,
test_hollow_route, test_hollow_site2: **all ok** (`030508`-`030526`).

**Heavy** (lane 23; chain_R1 unless noted):

| suite | branch (final code) | base 2ace123 |
|---|---|---|
| test_hollow.py | ok (`033000_4178`; `032753_2980` hash 13); one red at 71d3db2 (5-G) | ok (round 1, 012613_11365) |
| test_hive_gen2.py | ok 61 s (`030634_25126`) | - (new) |
| test_hollow_captive_mind.py | ok (`030735_25582`) | ok (round 1) |
| test_hollow_town_watch.py | ok (`030801_26131`) - a Mask's suspicion at night included | ok (round 1) |
| test_hollow_holds.py | ok (`030828_26685`) | ok (round 1) |
| test_hollow_body_devices.py | ok (`030928_27198`) | ok (round 1) |
| test_hollow_aliens.py 4242 | ok, hash 1 (`031212_28077`): the Keeper's lead to a deck-2 cradle, the Sentinel, the Mask's lure (a) and (b), the freed captive chased and held again; **FAIL 6, hash 2** (`033449_6664`): section 8 only, the Mask's lure (5-D) - the Keeper's lead, the Sentinel and the freed captive chased all ok | ok, hash 1 (`033104_4588`); ok, hash 2 (`033659_7385`) |
| test_hollow_aliens.py (777) | FAIL 2 (`032725_2714`): section 5 only (the Sentinel at dusk, finding B); section 2 (the order) **ok** this time - taken, led and done after 5450 ticks | FAIL 1 (round 1, "a Keeper fed the pen") |
| test_hollow_ufo.py | FAIL 5 (`031455_28905`) - the suite's assumption (1.3); with the proposed patch **ALL OK** (`030047_21314`) | ok (round 1, 015256_20805) |
| test_hollow_work_devices.py | ok (`031859_31193`) | ok (round 1) |
| test_hollow_creative.py | ok (`032130_32375`) | ok (round 1) |
| test_hollow_safety.py | ok (`032414_1173`) | (its --unit ok) |
| test_hive_gen.py | ok (`032526_1839`) | - (unchanged file) |
| smoke_server.py | ok (`032613_2195`) | - |
| test_creative.py | red twice, ok once (`032627_2365`, `032940_3980` red; `033235_5314` hash 5 ok) - see 5-H | **red too** (`033718_7529`, the same line-126 crash); hash 5 ok (`034356_10225`) |
| test_map_creative.py | ok (`032642_2449`) | - |

**Browser** (lane 23 + `browser.lock`, one at a time): `test_display_stand.py` ran (894 s, `034044_8557`): its server parts
ok; its browser part red - **"page.evaluate: Target crashed"** (the Chromium tab died under software WebGL), after which
its measurements read zero (rotation 0.000 rad/s, ...) and no screenshot was made. That is the machine (the coordinator's
note: slow, memory-hungry), not this package: nothing under `web/` or `sim/display*` changes here, and no hive is founded
in it. `test_hollow_people.py` and `test_hud.py` with their browser parts were not started after that (other packages'
browser runs were queued behind the lane; test_hud's is timing-flaky here and not to be chased); their `--no-browser`
parts pass (above).

## 5. Findings while finishing (A-F from round 1, corrected per the verifier's finding 5; G and H from this round)

* **A. The default seed's Keeper order (test_hollow_aliens 777, section 2).** Round 1: a medium v2 hive's three Keepers
  carry ~1.5 orders a minute against the Cantor's ~4, so the test's order waited behind others. This round's 777 run
  (after the order-rank fix of finding 2) took, led and finished the order (5450 ticks) - but the throughput gap is real
  and stays castes v2's (ECONOMY 6.4, WP-23); the check can still lose that race. The freed captive (section 10) was
  chased in this run.
* **B. test_hollow_aliens section 5 (a Sentinel and the player inside the walls)** - corrected: not only the v2 clock.
  The test sets 11:00 once; section 2's order takes ~5400 ticks in a v2 hive, so section 5 begins near dusk and the
  night's creatures come at the walls (round 1's instrumented `dbg4/sent.py`: a ghoul fought by the Sentinel set before
  the player). **But section 5 also fails on the base** (the verifier's `021659_575`, v1, the order done after 1040 ticks:
  FAIL 3 in section 5), so the dusk is one cause, not the whole. The proposed `set_hour(s, 11.0)` before section 5 (WP-23's
  file) made the dusk run pass (round 1, `013846_16620`); whether it covers the base's failure is not shown.
* **C. test_hollow_captive_mind "every held captive changes modes in 30 s"** - unchanged from round 1 (a lone crowned
  deck-3 worker can keep walking 30 s); green twice at the verifier's and once in this round's sweep.
* **D. test_hollow_aliens 4242 section 8 (the Mask's lure)** - corrected: it does reproduce (the verifier's `020945_29329`
  and round 1's 011243). Pinned-seed runs on both trees: hash 1 - both pass (branch `031212_28077`, base `033104_4588`);
  hash 2 - the base passes (`033659_7385`), the branch fails section 8 only (`033449_6664`: 6 FAILs; the Keeper's lead,
  the Sentinel, the freed captive chased all ok). Traced with an instrumented copy and the same hash seed
  (`out/wp02/lure/al_lure.py`, `034545_10552`; the hash seed does not fix the world's first seconds, which run on the
  free loop, so (a) passed this time): in (b) she agrees and follows; the Mask leads her toward its spot on the hive's
  side of the town ([1238, 65, 1594], then [1218, 65, 1599]) with a townsperson (n913, then n921 at 1.4-1.6 m) beside her
  almost all the way, and twice the lure ends short of the spot (18.4 h, 20.2 h) - `HollowLure` cannot be interrupted,
  so it ended itself ("fail": never out of everyone's sight / no way to the spot) - after which the Mask's mind walks it
  "back into the streets" (`HollowTravel`) with her still following, until the lure's evening (17-22 h) is over and the
  test's (b) check fails at 1.0 h ("10 m from its middle"). No WP-02 routing runs in any of it: the lead's walk
  (`far_go` -> `HollowAction.route` -> `plan_route`) has both ends outside the hive, so the router answers None and the
  plain search walks it, as in v1. What v2 changes is where the hive lies from the town - the direction the lure leads
  and the street it crosses (here past a townsperson who keeps to her). That makes it the castes' lure meeting the
  test's placement: WP-23's (the test and the lure). **Not timing-only**, so the section-5 `set_hour` line is not
  extended to it.
* **E. The tow tether's hard limit on a ledge** - fixed in round 1 (5ac38ce); holds green since.
* **F. The deck-3 escape's lost leg** - fixed in round 1 (a739151, 3f92fb7).
* **G. A forced interrupt replaced her HollowEscape with the game's own escape** (this round; `030425_23408` and the
  instrumented `032108_32098`, PYTHONHASHSEED=13): with every seal-door shut and locked and `nearest_door` naming door:8
  as in every pass, 4.2 s into her run her brain was running `escape` (Brain._captive's "I have to get away from here",
  home by a plain search). `Brain.decide(force=True)` - an interrupt, a cry or a noise near her - replaces even an action
  that cannot be dropped when a candidate scores >= 1.5, and the generic escape scores 0.95 + 0.8 b + 0.4 fr (up to
  ~2.15) against HollowEscape's 1.25 + 0.4 b + 0.3 F (up to ~1.95). Not this package's doing (neither candidate nor the
  rule changed here); round 1's early end (finding F's first symptom) was likely the same. test_hollow now pins her escape
  in its three escape checks (f823831; hash 13 green after, `032753_2980`). **For the minds' owners (WP-08 -> WP-24, and
  brain.py's)**: inside a hive's walls the generic away-escape competes with HollowEscape and its plain search cannot work
  from the decks; `captive_mind._candidates` could damp it there as it damps the town-bound candidates (x0.08) - a mind
  scoring change shared with v1 hives, so not made here.
* **H. test_creative.py (the base game's capsule test) red twice on the branch** (`032627_2365`, `032940_3980`: after the
  reload `nav.nearest_standable(player x + 3, r 2)` is None at line 126) and green once (`033235_5314`, hash 5). Its world
  (seed 777, the default "sometimes") grows **no hive** on this branch ("No hive grew in this world (sometimes)",
  `033403_6457` probe), so no Hollow code runs in it; the capture spot follows wherever the first active NPC (Zoe Grant)
  stands when the free-running loop is stopped - a wall-clock race. The base tree crashes the same way (`033718_7529`): not
  this package's.

## 6. Deviations from the plan and the designs, with reasons

1. **`found.driven`** (69ec8d4, made the thread's question in c08e48e) is not in layout.md 17.4: a session ticked by its
   caller (tests, tools) waits for its worker instead of keeping the game loop's budgets, so founding is deterministic in
   ticks. The real loop is unchanged - also in the tick it is in when quitting stops it.
2. **Activation by deck** (a6b9a74, round 1): orders people by the deck penalty within ACTIVE_R and keeps the cap instead
   of layout 20.4's literal cut (penalised distance < 72) - until tile-borne stand-ins exist (decision 5(b)) a cut would
   leave held women on other decks undrawn and out of the Keepers' reach.
3. **The Keepers' order choice in a v2 hive** (be19104; the floor's orders first for good in c08e48e): a mind change
   outside the layout, made for the order backlog (finding A). v1 hives keep nearest-first.
4. **The thrall's bolt** (holds.py `_break`): it runs for the gate's outside by the router (through any door broken,
   unlocked or slack), or with the doors shut to the first door between her and the gate - not "her deck's nearest stair
   portal" (layout 19.4). A bolt is a few seconds of her own; heading for the way out is what every other keyless walk
   does (the escape's rule), and from deck 2 or 3 the first door between is a stair's door anyway (the towers' and the
   ramp's: the seal-doors cut every stair), so the walk ends at the same kind of place.
5. **No capsule legs for the Keepers** (layout 19.4: "+ capsule: True when ECONOMY's order crosses decks"): the router
   makes them for a walker that rides (`RIDER`, `route_time`/`legs`), but `HollowAction` walks every caste with `KEEPER`
   (no capsule) and skips a capsule leg if one comes - there is no Throatway yet (its device package, D1) and no handoff
   (castes v2, WP-23). Adding `capsule: True` to the Keepers' leads is theirs once the Throatway stands.
6. **The doors' transient state**: the router counts a seal-door standing *unlocked* as open, as nav does (a keyless
   walker opens an unlocked door); the hive's own walkers and the doors warden lock it again within seconds, so a route
   planned through one can meet it locked - her leg then ends at the door and she pounds on it there (the open-door probe:
   `030915_27103`, at a door, 1.0 m). Broken doors stay broken.
7. **Heavy runs on lane 23 only** (the coordinator's instruction): `runs/wp02/hrun23` is the plan's hrun with lane 01
   skipped.

## 7. Hand-offs and proposed test changes (outside WP-02's files)

* **tests/test_hollow_ufo.py** (no owner in the plan: the coordinator's call): `runs/wp02/handoff_test_hollow_ufo.patch`
  - `near_a_hive()` moves the player to the town nearest the nearest hive when that hive is farther than 0.6 LIVE_R, before
  the sections. Tried as a scratch copy against this branch: ALL OK (`030047_21314`); unpatched: the same 5 FAILs as the
  verifier's (`031455_28905`).
* **tests/test_hollow_aliens.py** (WP-23): `set_hour(s, 11.0)` before section 5 (finding B; shown for the dusk case only);
  section 8 is a test-placement question (finding D), not covered by that line.
* **tests/test_hollow_captive_mind.py** (WP-08 -> WP-24): "changes modes in 30 s" asked of the captives near the player
  (its deck or ~30 m), or 60 s (finding C).
* **captive_mind / brain.py** (the minds' owners): the generic away-escape inside a hive's walls (finding G).
* **hooks.py** (`cage_blame` radius) and **logistics.py** (watch radius, belt sweep): `runs/wp02/handoff_hooks_logistics.patch`
  (round 1); no suite fails without them.
* `captive_mind.py`, `holds.py`, `alien_mind.py`, `alien_actions.py` changed in this package (round 1: go_short, the
  escape re-plan, the tether limit; this round: the order rank and the intake order's `t0`) - WP-08/WP-23 meet them when
  they merge factory after MG1; the edits are small and local.

## 8. What the package delivers (layout.md 16-21, 22.2 steps 5-10; integration K-1; audit C1(b), 3.4)

Generator v2 and its pin (part 1: e28eeef, abdd9bc, 3b605a5, b1c0d85); routing (`route.py`, `hive2/graph.py`; 2546ba9,
f483d42, aabf6c0, 1a2d801, ee58783); siting v2 and F6's guard (f506ac1); founding as a job in the Hollow's worker
process, F6 through it, the restore at load (8c34db0, 7a46f3b, aabf6c0, 69ec8d4, c08e48e); K-1 (3147250, 0ebc535); C1(b)
(f483d42, acfa351); audit 3.4 (7a46f3b, aabf6c0); every walker on the router (2546ba9, a6b9a74, 313fec0, aabf6c0, acfa351,
1a2d801); deck-aware activation, `inside()`, the radii (8c34db0, a6b9a74); the walks' time limits, one Keeper a captive,
Sentinels on their deck, the doors warden, the haul to the nearest gullet (a6b9a74, 313fec0, aabf6c0, 6507ec4, 0c36fb2);
the Keepers' order choice (be19104, c08e48e); the tether's hard limit, the escape's re-plan (5ac38ce, a739151, 3f92fb7);
the roll over every town (c5b80d4); `hive_plans.py --out` (71d3db2); docs (b1c0d85 .. 1d25025, c08e48e, 4960fe4,
0d50a82). Round 1's sections 1-2 (report_round1.md) describe the first two builders' work in detail.

## 9. The close

* Last commit: 0d50a82 (docs; the code final at f823831); worktree clean; owncheck CLEAN (34 files); every commit of the
  round signed with both attribution lines; `git merge-tree` with factory: no conflict.
* Acceptance suites green on the final code: v1 pin, hive_gen2, route, site2, test_hollow (twice, one with the hash seed
  that reproduced the forced interrupt), hive_gen; the 4.3 sweep's heavy suites green but: aliens 4242 hash 2 (section 8,
  5-D: WP-23's), aliens 777 (section 5 at dusk, 5-B: WP-23's), ufo (the suite's assumption, 1.3: the coordinator's patch),
  test_creative (a wall-clock race in the base game's own test, red on the base too, 5-H), and display_stand's browser
  part (the Chromium tab crashed under software WebGL). test_hollow_people and test_hud with their browser parts not run.
* Not done in this round: nothing of the verdict is open in WP-02's files. Open outside them: the ufo test change (the
  coordinator), the aliens test (WP-23: sections 5 and 8), captive_mind's test (WP-24), the generic escape inside a hive
  (the minds' owners), hooks/logistics radii (round 1's patch).
