# WP-02 Generator v2, part 2 - verifier's verdict

**Verdict: FAIL** (4 MUST, 2 SHOULD, 2 NIT). The package's core is sound and well proved - K-1, audit C1(b) (both
mutations go red), audit 3.4, the v1 pin, the generator, routing, siting - but two behaviour bugs in the new code, a
flaky check in its own acceptance suite and an unreported red suite of the 4.3 sweep must be fixed first.

Verified: factory-gen at 3f92fb7 (3f92fb724ea8), fresh detached worktree `.claude/worktrees/v-wp02` (removed at the end).
Base 2ace123 (merge-base with `factory`; the builder's file copy `runs/wp02/base_2ace123` checked identical to
`git archive 2ace123` for every .py). Every run through `plan/bin/hrun` as `wp02-v` (heavy runs on lane 23 only:
`runs/wp02/verify/hrun23v` = the plan's hrun with lane 01 skipped, as the coordinator asked). Logs:
`/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp02-v/logs/` (names below are `<HHMMSS>_<pid>`). Probes:
`/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp02/verify/`.

## Written before running anything: what a cut corner would look like
1. C1(b) only on plan_route's legs, with a plain-search fallback that walks a minor in anyway; callers that never pass
   the walker's age; v1 hives / "no meta yet" left open.
2. `_minor_inside` present but no test would notice its removal.
3. Audit 3.4's check passing on the thread fallback, or comparing an object with itself.
4. `found.driven` a test-only branch the real loop can enter, or one hiding a budget bug of the real path.
5. K-1: the table changed but the sixth row's stand never walked; GROW not 0.
6. The second builder's mind changes (Keepers' order choice, the tether's hard limit, the escape's re-plan) changing v1
   behaviour unproved, or weakening a boundary (a teleport that drops her, a captive stuck at a door).
7. Sweep reds blamed on other packages without a base comparison; suites "not reached" left out of the verdict.

## Mechanical gates
- owncheck (`--base 2ace123 --head HEAD --allow runs/wp02/allow.txt`): CLEAN, 34 files. (`alien_mind.py` is WP-02's by
  Appendix A; `found.py`, `test_hive_v1_pin.py`, `tests/data/hive_gen_v1.sha1` are the package's new files.)
- All 29 commits 2ace123..3f92fb7 signed (`gpgsig`) and ending with both attribution lines.
- No .pyc in the diff; the worktree stayed clean through every run; `git merge-tree factory(5444a31) HEAD`: no
  conflict (tree e43b9b8).

## Runs (wp02-v)
| suite | result |
|---|---|
| test_hive_v1_pin.py | ok, 34 digests (020729_28211) |
| test_hive_gen2.py | ok, all v2 blueprint checks, 30 plans, 65.2 s suite time (022118_3505) - K-1 (m) included |
| test_hollow_route.py | ok, 66 checks, 7 s; the 17.9-year-old refused (020733_28272) |
| test_hollow_site2.py | ok (020732_28240) |
| test_hive_gen.py (unchanged) | ok, 51.8 s (022502_5141) |
| test_hollow.py | run 1 ALL OK, 75 checks, 109 s (020726_28173); **run 2 FAIL 1** (022631_5412) - finding 3 |
| test_hollow_captive_mind.py | ok twice (020918_28991, 022249_4455) |
| test_hollow_aliens.py 4242 | **run 1 FAIL 6** (section 8, the Mask's lure; 020945_29329); run 2 ALL OK (022003_2595) |
| test_hollow_aliens.py 4242 on BASE | **FAIL 3** (section 5, the Sentinel; the order took 1040 ticks, v1) (021659_575) |
| test_hollow_aliens.py (777) | FAIL 3 (section 2: the order taken and led, not done - the builder's finding A) (023319_7372) |
| test_hollow_town_watch.py | ok (021401_30987) |
| test_hollow_holds.py | ok (021652_475) |
| test_hollow_body_devices.py | ok (021814_1770) |
| test_hollow_work_devices.py | ok (021627_32593) |
| test_hollow_creative.py | ok (021717_873) |
| test_hollow_safety.py | ok (022723_5518) |
| test_hollow_ufo.py | **FAIL 5, twice** (022048_3094, 022724_5534) - finding 4; BASE: ALL OK (023126_6753) |
| smoke_server.py / test_creative.py / test_map_creative.py | ok (023036_6347 / 023139_6970 / 023240_7209) |
| light/Node: lines, safety --unit, work_devices --unit, devices, people --no-browser, ufo_client, hud --no-browser | all ok (0213xx) |
| would-be merge with factory (tree e43b9b8): registry, words, panel_math, v1_pin, site2, route | all ok (0213xx-0214xx) |
| browser suites (shaders, people, hud, display_stand) | not run: the diff has no web/ file and none of them founds a hive; their --no-browser parts pass |

Mutations (plan 4.2): `route.minor()` returning False -> test_hollow_route.py 3 FAILED, one a size (021318_30564);
`manager._minor_inside()` returning False -> test_hollow.py FAIL 1 "audit C1(b): someone of 2.5 inside the hive is
never brought into the world there" (021339_30631). Both guards are proved by their tests.

## Findings

### 1. MUST (bug) - a broken seal-door is no way out in a v2 hive
`route.HiveGraph._edge` (route.py:235) lets a walker without the key through a door portal only if
`slack(hive, door)` (route.py:228: `hive["doors"][id]["slack"]`); it never looks at the world. A door the player has
broken (hollow_door, hardness 9, pickaxe) still reads as shut; `nearest_door` (route.py:558) names it; below the
surface `HollowEscape._sealed` (captive_mind.py:2988) is True whenever plan_route is None. `route.doors_changed`
(route.py:483) is never called in the game (only by the route test), though layout.md 19.2 clears the cache "when a
door's slack state changes or a portal cell is broken", and v1's rule for the gate is "Broken, or never there: the way
out is open" (19.4: "today's gate behaviour moved inward"). docs/hollow.md says the cache "is cleared when a door's
state changes".
Evidence: `verify/probe_broken_door.py` (021339_30644): a medium labor v2 hive, every seal-door broken (68 door blocks
set to air, not slack): plan_route(CAPTIVE) None; nearest_door -> door:8, whose blocks are gone; the deck-3 captive's
escape ends at that empty doorway after 500 ticks with `hollow_gate` set (hope down, "their doors open only for them"),
47.4 m from the gate's inside, still on deck 3. The thrall's bolt and a keyless rescuer go through the same graph.
Fix: treat a door portal as open to everyone when none of its cells holds a hollow_door block, or it stands open and
unlocked (read `H.s.world` in `slack()`/`_edge`; key the cache on it or call `doors_changed` from
`HollowManager.on_block_broken` - and wherever a v2 door block changes); `nearest_door` and `_sealed` skip such doors;
a test: seal-doors broken, not slack -> the deck-3 captive reaches the gate.

### 2. MUST (bug; boundary 4's recovery order) - the vital floor's order is not first once others have waited
alien_mind.py:47-49 and :484: key = distance + 30 m a deck - 1 m a second waited + ORDER_CLASS ("failing" -600). But
`cantor.ask` renews a failing order's `t` every time the floor asks again (cantor.py:165, every 30 clock s), so its age
stays under 30 s while other orders age to GAME_DAY (1200 s) - an order waiting ~620 s or more outranks a fresh failing
one. The code comment and docs/hollow.md say "the vital floor's (failing) first".
Evidence: `verify/probe_order_rank.py` (021817_1805; `alien_mind._keeper` with stubs, v2 hive): a routine order 60 m
off vs a failing one 20 m off renewed 10 s ago: the Keeper takes the failing one at 0-600 s of waiting, the routine
one at 700, 900 and 1100 s. (v1's nearest-first would take the failing one.) With the throughput gap the report
itself measures (1.5 orders a minute against 4), such backlogs are the normal state of a medium v2 hive.
Fix: rank failing orders first unconditionally (a tuple key: class rank, then distance + deck - capped age), take the
age from a first-posted stamp `ask()` does not renew, cap the age term (e.g. 300 s); a unit test like the probe.

### 3. MUST (bug) - test_hollow.py, WP-02's own acceptance suite, is flaky at 3f92fb7
Run 2 (022631_5412): FAIL "... and with the world full but for 6 places, those are deck 3's ([(1, 'sentinel', True),
(1, 'reaper', True), (3, 'wright', True), ...])". The Reaper on deck 1 stood in a room deck 3's landing sees (the
landings see each other: layout 20.4), so it had no deck penalty (14.2 m, in the order's head) and rightly came in. The
check before it (tests/test_hollow.py:409-414) excludes `sees(landing_d3)`; this one (:425-431) does not.
Fix: accept those whose room is in `sees(landing_d3) | {landing_d3}` as the previous check does (or count the room
among the plain list's deck-3 people only).

### 4. MUST (bug) - test_hollow_ufo.py is red on the branch, green on the base; the builder never ran it there
Branch: the same 5 FAILs twice (022048_3094, 022724_5534): the F6 flight's states start 'docked' and end 'lift',
'cruise', 'docked' (no descend/unload), no browser snapshot, then "F6: a ship sets out for Harper Fischer" false and
sec_reload's TypeError (u None). Base: ALL OK (023126_6753). The report's "ufo ok (015256_20805)" is the base tree.
Cause (`verify/probe_ufo_live.py`, an instrumented copy; branch 023248_7272, base 023404_7570): the suite's world grows
2 v2 hives where v1 grew 3 (the roll's n is the same RNG draw, so the v2 roll fell one short); the F6 target's nearest
hive's dock is 803 m from the player (> ufo.LIVE_R 700): the ship is flown by time until it comes in range. On the base
the nearest dock is 309 m off.
Fix: triage with the coordinator - (a) whether a v2 roll may grow fewer hives than it announces ("The Hollow will grow
n hives"): if not, keep trying (the relaxed second look for every town, a smaller size) or log the shortfall; (b) the
suite's assumption of a hive within LIVE_R of the player (tests/test_hollow_ufo.py has no owner in the plan: the
coordinator's call), e.g. bring the player near the nearest hive's town before the F6 section.

### 5. SHOULD (minor) - test_hollow_aliens 4242 stays flaky, and report.md misstates why
Branch: FAIL 6 (section 8, the Mask's lure (a) and (b): the Mask never reaches the woman 22 m off by 18.9 h; then
mingles at 1.1 h while she follows it) and ALL OK; the builders' runs on this branch from 00:45 (004520, 005207,
010437, 011243, 012317): 2 pass, 3 fail. Base: FAIL 3
in section 5 (v1, the order done after 1040 ticks) - so finding B's "the v2 clock pushes section 5 to dusk" is not the
whole cause, and section 8 sets its own hour (17.1), so the proposed `set_hour` line cannot fix it; finding D ("seen
once, not reproduced") did reproduce (my run 1 and the builder's 011243). The coordinator's named v2 failures do pass
in both branch runs (the Keeper's lead into a deck-2 cradle; the freed captive chased and held again).
Fix: correct report.md; diagnose section 8 with PYTHONHASHSEED-pinned runs on both trees (the lure walks toward the
hive, whose v2 site differs from v1's) before handing it to WP-23 as the test's.

### 6. SHOULD (minor) - `found.driven` keys on Session.running, which Session.stop() clears mid-tick
found.py:82-88 (`running is False`) and DRIVEN_WAIT 120 s (found.py:35). `Session.stop()` (session.py:337-338) sets
running False from the app thread without the lock while the game thread may be inside `_tick`: the rest of that tick
runs the driven path - `_jobs_step` with no budget, `_wait`/`_restore_step` blocking up to 120 s on the worker while
holding the session lock, every queued chunk stamped at once - and `app.unload` then waits (join 5 s, lock 2 s, save
lock 15 s) and may "save anyway" mid-tick (session.py:295-299). Only when a founding or restore is in the worker at
quit, but the real loop is exactly what the flag promises to leave alone.
Fix: an explicit flag for caller-ticked sessions (e.g. `driven = threading.current_thread() is not sess.thread`, or a
`sess.driven` the tests and tools set).

### 7. NIT (minor) - the report and undeclared deviations
report.md's sweep left test_hollow and captive_mind at 3f92fb7, hive_gen, ufo, smoke_server, test_creative,
test_map_creative unrun on the branch (run here: see the table) and the browser suites unrun. Undeclared deviations:
the thrall's bolt runs for the gate (or the first door between) rather than "her deck's nearest stair portal"
(layout 19.4); the Keepers' capsule legs are not there (no Throatway yet: fine, but say so); `tools/hive_plans.py`
prints to stdout with no `--out` (plan 5.4 names it among the tools with an outside-the-repository `--out`).

### 8. NIT (minor) - test_hollow_route.py's C1(b) message hard-codes "0 of %d"
tests/test_hollow_route.py:199 prints "0 of %d stands below" whatever `given` is - under the minor() mutation (every
route given) the FAIL line still read "0 of 101". Use `len(given)`.

## Checked and fine
- K-1: `BASE["somnarium"] = (2, 3, 5)`, `GROW["somnarium"] = 0`, labor +1; test_hive_gen2's check (m) (counts, caps
  2/4/6, no growth slot, the sixth row's stand reached with a way back) green, 30 plans in 65 s.
- C1(b): plan_route refuses a goal inside (compound or any room, MINOR_PAD 8) and any leg inside unless she already
  stands inside (the way out only); `minor_refused` stops the plain-search fallback (LegWalk.go_route fills `age` from
  the walker); kin searching and rescuers go through go_route; `_activation`/`activate` never bring a minor in inside
  a hive. Both mutations red. (C1(a), the intents, is WP-14's.)
- Audit 3.4: test_hollow checks the roll's founding paths (`build` kept:process, `compile` process) and a restore from
  the worker process (`hollow_path == "process"`) equal to the load's own meta and writes, the meta round-tripping
  through pickle; `submit` labels the thread fallback "thread", which those checks would catch.
- v1 kept: hive_gen.py / test_hive_gen.py untouched and green, 34 pinned digests, the gen-1 restore-and-stamp check;
  the v1-path mind changes (one Keeper a captive, the claim kept fresh, the led captive drawn at L+0.9, the tether's
  hard limit) read as safe: `_snap_behind`/`_drag` put her on a standing cell and clear `fall_start`.
- Content boundaries (4.4): every new string and both docs read - nothing sexual or reproductive, no clothing, pose or
  player-verb change; the words suite green on the would-be merge; the seal-door warden never shuts a door on anyone
  (`door_occupied`) and leaves slack doors alone.
- The second builder's re-plan/escape fixes (a739151, 3f92fb7): test_hollow's escape checks green in both runs.

## Hand-offs as the builder listed them (not findings)
hooks.py `cage_blame` and logistics.py radii - `runs/wp02/handoff_hooks_logistics.patch`; the two proposed test
changes need the coordinator (the section-5 one is not sufficient, see 5).
