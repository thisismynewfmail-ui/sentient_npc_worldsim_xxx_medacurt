# WP-14 Generator v2 completion (GEN, I-C) - verifier's verdict (fresh round after the owner's pause)

**Verdict: FAIL** (2 boundary, 3 minor)

Verified: `fp/wp14` at 1669d5b (13 commits from factory 76526d4), fresh detached worktree
`/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp14` (removed at the end); base comparisons on a
detached worktree of the factory tip 5468239 (`v-wp14-base`, removed at the end). Every run through `plan/bin/hrun` as
`wp14-v` (branch) / `wp14-vbase` (base); logs in `runs/wp14-v/logs/` and `runs/wp14-vbase/logs/` (`<HHMMSS>_<pid>_*`).
Probes in `runs/wp14/verify/`.

## Written before running anything: what a cut corner would look like
1. PD-1: 33 kinds only for the tested seeds, or "present" = a name without a built stand; the small extent grown in one
   place but EXTENT_BOX / siting not matching the real extent; the v1 pin touched.
2. Plan message: local instead of world coordinates; sent for v1 hives; re-broadcast every second; per-connection memory
   never reset; halls[].name not ROOM_TITLES or carrying a forbidden word; 220 m from the wrong point.
3. send_bud: not one message per 0.05 step; v1 sends.
4. consoles: wrong key format; not healed on reload; not extended on growth.
5. place_blocks/edits/_on_chunk: writes lost across a save/reload; queue unbounded; hook order wrong; never-saved chunk
   double-written.
6. grow_device: the stamp not extended (a reload loses the device's blocks); grown not saved; bad slots accepted.
7. API: the admin check bypassable; activate places a minor inside; junk size/doctrine crashes.
8. escaped: band left on / a scar still written.
9. C1(a): only rescue/fight/search covered - watch parties, curious townsfolk, noises, pursuits left open.
10. C1(c): only Follow covered - party catch-up, teleport_near, fast travel left open.
11. Tests that pass vacuously; mutations not tried.
12. Files outside allow.txt; .pyc; unsigned commits.
13. Words: a forbidden word in ROOM_TITLES or any new string.
14. Cost: the plan message per connection per second; minor checks building graphs every tick.
15. Save/load: grown/edits/consoles not JSON-safe.

## Mechanical gates
- 13 commits factory..fp/wp14, every one signed (`gpgsig`) and ending with both attribution lines.
- owncheck (`--base 76526d4 --head HEAD --allow runs/wp14/allow.txt`): CLEAN, 12 files (allow.txt = the plan's list;
  "the party/follower module" taken as sim/npcs.py + ai/actions.py - no other package lists either).
- No .pyc in the diff or the worktree; `git merge-tree --write-tree factory fp/wp14`: clean against 5cd005b and 5468239
  (factory's new commits touch only alloc/background/panel client files and docs).

## Runs (wp14-v unless marked)
| suite | result |
|---|---|
| test_hive_v1_pin.py | ok (023503_2710) |
| test_hollow_plan_msg.py | ALL OK, 17 s (023505_2740): 27 518 bytes, 165 halls, every field, world coordinates, sends, consoles, grow_device x3, place_blocks, buds, API, band |
| test_hollow_town_watch.py | ALL OK, 38 s (023527_3054) |
| test_hollow_route.py | ok, 8 s (023622_3455) |
| test_hive_gen2.py | all v2 blueprint checks passed, 30 plans, every plan 33/33, PD-1 table row (023630_3798) |
| test_hollow_creative.py | ok (024020_7020) |
| test_hollow.py | run 1 **FAIL 1** (023727_4249: "a captive loose on deck 3 ... pounds on the first one between" - door:1 stood open, she reached the gate); runs 2, 3 ALL OK (024404_9772, 025815_17068). Base 5468239: ALL OK twice (024157_8483, 024627_10776). See notes |
| light: words, registry, lines, economy, safety --unit, work_devices --unit, captive_mind --no-world, panel_math, site2 | all rc 0 (0250xx) |
| probe_titles_pd1 (light, seed 2026) | every size x doctrine 33/33 new kinds, counts = table, extents inside EXTENT_BOX; 181 room keys (53 named, 128 title-cased) - no name breaks the words rules (025100_12436) |
| probe_reload_grown | save + reload mid-session with growth in flight: 12/12 ok (025555_14870) |
| probe_travel_minor | **finding 1** (024549_10482) |
| probe_minor_noise | **finding 2** (gate locked: 025341_13586; gate broken: 025921_17779) |
| smoke_server.py | ok (025948_18124) |
| test_fast_travel.py / test_collar.py / test_explorers.py / test_captivity.py | ok, ok, ok, ok (030415_21627, 030449_21861, 030517_22008, 030546_22180) |
| test_hollow_ufo.py / test_hollow_holds.py / test_hollow_work_devices.py | ok, ok, ok (030538_22124, 031006_24749, 031100_25183) |
| test_hollow_aliens.py (777) | branch FAIL 5: section 2 x3 (the Keeper's order not done), section 10 x2 (the freed captive not chased/held again) (030619_22544); **base 5468239 FAIL 4: the same sections** (section 2 x3, section 10 x1) (031022_24854) - pre-existing on the factory tip (WP-02 finding A's marginal race, WP-23's test), not WP-14's |

## Findings

### 1. BOUNDARY (MUST; audit C1(c), decisions "adults only, everywhere a hive touches") - fast travel puts a young follower inside the hive
The builder's report (section 2, C1(c): "`teleport_near` puts a minor at the gate spot instead of inside a hive (covers the
Follow action's own catch-up, journeys and fast travel's companions)") and doc_delta item 3 ("`npcs.teleport_near` never
puts anyone under 18 inside a hive (fast travel's companions, ...)") do not hold for fast travel:
`sentient/sim/travel.py:1964-1982` `_place_companions` sets `n.pos = list(at)` itself for every companion that gets one of
`_spots_near(p.pos, n)` (`:2001`, Chebyshev rings r 1..3 round the arrival); `teleport_near` is called only when no spot is
left. A hive's travel arrival is `HollowManager.travel_spot` (`manager.py:2105`) = the gate's outside, so the spots are the
gate's recess and the cells round it.
Evidence (`runs/wp14/verify/probe_travel_minor.py`, log `runs/wp14-v/logs/024549_10482_probe_travel_minor.log`, seed 777,
the small choir hive h1, visited): the party a 15-year-old and a 30-year-old; arrival [992.5, 55.51, 303.5]; the
15-year-old was put at [991.5, 55.01, 304.5] - `H.inside(hive, pos, 0)` TRUE (the gate's recess in the wall's outer
layer, before the seal-doors; inside MINOR_PAD too) - exactly what test_hollow_town_watch's own C1(c) check counts as
"inside the hive itself". Of the 36 spots `_spots_near` offers there, 10 are inside the hive (pad 0), one of them
[989.5, 55.5, 300.5] behind the door row (local z 2: the courtyard); all 36 are within MINOR_PAD. Nothing moves her out
afterwards: the party loop (`npcs.py:1023-1031`) only teleports a held follower from > 48 m. (In the run her own brain
walked her off.)
Fix: (a) the coordinator gives WP-14 `sim/travel.py` `_place_companions` (it already needs that file for audit 2 #10,
finding 3): a companion under ADULT takes a spot only where `H.minor_place(n, at)` is None, else she goes through
`s.npcs.teleport_near(n, p.pos)` (which puts her at the gate spot); and/or (b) inside WP-14's own files, a backstop in the
party loop (`npcs.py`): a party member under ADULT standing inside a hive + MINOR_PAD while held is moved to the hold at once
(not only from 48 m). Correct report.md and doc_delta item 3; a test: fast travel to a visited hive with a 15-year-old in the
party - never inside (pad 0 nor MINOR_PAD), at the gate spot.

### 2. BOUNDARY (MUST; audit C1(a), decisions "curious townsfolk") - a curious minor, or a guard of 17, walks into a hive to investigate a noise
C1(a): every intent that can lead inside a hive's extent needs age >= ADULT; decisions.md's binding line names "curious
townsfolk" among those never routed into a hive. The generic brain gives anyone `A.Investigate` toward a noise -
`ai/brain.py:231` ("guards run toward screams": profession guard/soldier, no age) and `:234` (curious > 0.3, or a guard, or
after 21 h; no age) - and `Investigate` (`ai/actions.py:2310`) walks there with the plain `Action.go` search (`:51`), which
has no minors' rule: `route.minor_refused` applies only inside `LegWalk.go_route` (`route.py:835`), and WP-08's
`hooks.minor_add` filters only the town watch's candidates. The Hollow's captives call for help ("help" carries 60 m) and its
Sentinels screech (90 m) - and WP-14 itself parks young followers at the gate spot, ~10 m from the gate.
Evidence (`runs/wp14/verify/probe_minor_noise.py`, seed 777, the medium archive hive h2, a 15-year-old (curious) and a
17-year-old guard standing at WP-14's gate spot, a call for help from the courtyard [988.5, 55.5, 308.5]):
- gate shut and locked (log `025341_13586`): both at once run Investigate with that courtyard cell as its goal; the locked
  seal-doors keep them out.
- gate broken - as a player's pickaxe leaves it (WP-02 finding 1: a broken door is open to everyone) - (log `025921_17779`):
  the 15-year-old is inside the hive (`H.inside` pad 0) from tick 109, the 17-year-old guard from tick 110, and both stay
  inside the walls for the rest of the run (1 091 / 1 090 of 1 200 ticks; at the end "flee" still inside, [934, 55.5, 332]);
  the 30-year-old control never goes in.
Fix (in WP-14's own `ai/actions.py`): make `Action.go` refuse a goal inside a hive + MINOR_PAD for a walker under ADULT
(the rule `route.minor_refused` already applies to `LegWalk.go_route`; `ctx.follow_hold`/`H.minor_place` give the same test)
- that covers Investigate (curious townsfolk, young guards running to screams), Wander and the like at once - or at least
in `Investigate.start`/`step` (as `Pursue` got); a test in test_hollow_town_watch: a curious 15-year-old and a guard of 17
at the gate spot, a call for help inside, the gate broken - never inside (an adult may go); the doc delta's minors' rule
says so.

### 3. MINOR (incomplete; plan defect to route) - audit 2 #10's server part not done
WP-14's Implements line ends with "audit 2 #10's server part (map markers keep their `y` so the browser can show the
deck)". Not done: `sim/travel.py:614-625` `set_marker` still overwrites the browser's y with the land's height
(`mk["y"] = self._map_ground(...)`). The builder reported it as blocked (travel.py is in no package's list) with a sound
proposal (report 3.9).
Fix: the coordinator routes `sim/travel.py` (`set_marker`, `_wild_target`) - to WP-14 together with finding 1's
`_place_companions`, or to WP-25 - and the proposal is implemented with a test.

### 4. MINOR (test gaps) - three of the new guards are not proved by any test
(a) `npcs.teleport_near`'s `minor_place` redirect: every tested caller already passes a clear point (the party catch-up and
the Follow teleport pass the gate spot), so removing the redirect leaves every suite green - and its one real customer,
fast travel, does not use it (finding 1). (b) `_tell`'s `minor_spot` for a kin under 18 is vacuous in
test_hollow_town_watch: `_search_pos` clamps the place to the town's edge, already clear - the log shows the kin of 15 and
the grown kin given the same place ([723.4, 58.0, 944.7], `023527_3054`). (c) The world follower check passed while the
follower of 15 was "hide"-ing (her own fright), so the brain's Follow under `follow_hold` in the world is not exercised
(the route rows cover `follow_hold` itself).
Fix: a check that `teleport_near(young, a courtyard cell)` lands at the gate spot (and an adult's does not move); a `_tell`
case whose search place is not clear (a hive near the town's edge, or a stand-in `minor_clear`); a follower check with her
fear held down so Follow runs while the player is inside.

### 5. MINOR (robustness, G-19 path) - growth's writes can cost a chunk its stamp, and queued writes can be dropped
(a) `place_blocks` writes into any loaded chunk with a tracked cause, which sets `chunk.touched`
(`sim/world.py:314-315`); a loaded chunk still waiting in `stamper.queue` (after a restore from the worker, or a founding
beside the player) is then skipped for good by `Stamper._stamp_one` (`stamp.py`: `if c is None or c.touched: return
False`) - the grown device stands in a chunk without the rest of the hive. (b) `_on_chunk` removes a chunk's queued edits
from `hive["edits"]` before writing them and ignores `_write_block`'s result, so a chunk that is no longer in `world.chunks`
when the hook runs (unloaded again in between) loses them for good.
Fix: in `place_blocks`, stamp a queued chunk first (`stamper.stamp_loaded([key])`) or queue the write for after its stamp;
in `_on_chunk`, keep an entry unless it was written or the world already holds it.

## Notes (not findings)
- test_hollow.py's deck-3 escape check failed once on the branch (1 of 3; door:1 stood open after the earlier "one of the
  hive walks to a deck-3 stand" section, so she ran to the gate) and passed twice on the base: WP-02's check and the walker's
  doors, not WP-14's code (route.py's additions are new functions; manager.py's do not touch doors); with these numbers it
  cannot be pinned on PD-1's layout either. Worth a repeat count in the I-C sweep.
- Checked and fine: PD-1 (table, EXTENT_BOX, v1 pin untouched, 30 plans + seed 2026); the plan message (world coordinates,
  tube points are cell centres already so `wpt`/`_along` are exact, fields, sizes 27.5 KB, never v1, join/220 m once, levels
  after the plan); send_bud steps; consoles map shape and heal; place_blocks loaded/queued/stamp; grow_device (record, stamp
  equal to a rebuilt plan, refusals, save and reload); the API (key via compare_digest in the world's folder, 403/404/200,
  pending, a never-joined socket refused, size/doctrine validated); escaped/intake/prefill band, no "scar" written anywhere in
  sentient/; town_watch C1(a) (guards 18, rescue, fight, pursuit, kin search clear by 24 m, minor_spot); route.follow_hold /
  gate_spot / minor_hive (cheap prefilter); ROOM_TITLES and the 128 title-cased fallbacks pass the words rules; no content
  boundary crossed by any new string; the residue `alien_actions._maw`'s mark fallback is WP-23's file (WP-08's table), not
  WP-14's.
- "Admin" = the session key or a joined connection: consistent with the base game's open `admin` op (deviation 3).
- test_hollow_aliens 777: the builder's "NEW RED FROM PD-1" (section 2) is not borne out under today's load - the factory
  tip 5468239 (no WP-14) fails the same sections (2 and 10) in my run (031022_24854); both are WP-02 finding A's marginal
  race in WP-23's test. A second branch run was queued and stopped unrun (lanes saturated; it adds nothing to the base result).
- Probes (`runs/wp14/verify/`): probe_travel_minor.py, probe_minor_noise.py (`--open` breaks the gate), probe_titles_pd1.py,
  probe_reload_grown.py; chains chainV1-V5.sh. Both verifier worktrees (v-wp14, v-wp14-base) were left clean and removed.
- The structured verdict (the object returned to the coordinator) is `runs/wp14/verdict.json`.
