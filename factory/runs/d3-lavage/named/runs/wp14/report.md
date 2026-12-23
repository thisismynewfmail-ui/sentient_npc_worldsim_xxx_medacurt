# WP-14 Generator v2 completion (GEN, I-C) - builder's report

Branch `fp/wp14` (worktree `/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp14`), from `factory` at
76526d4. Every run through `plan/bin/hrun wp14 ...`; logs in `runs/wp14/logs/` (`<HHMMSS>_<pid>_<suite>.log`), one line a
run in `logs/summary.txt`; heavy chains `runs/wp14/chain2.sh` .. `chain6.sh`, `chain_mut.sh` (chain5: the acceptance suites once more on the final code; chain6: the rest of the 4.3 heavy sweep). Probes and
mutation copies in `/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp14/` (`probe/`, `mut/`). Heavy runs waited
long for a lane at times (six packages shared the two lanes).

## 0. Work list and state

| # | item | state | commits |
|---|---|---|---|
| 1 | allow.txt, report skeleton | done | - |
| 2 | PD-1 (coordinator decision): every v2 hive builds all 33 new kinds, every size and doctrine | done, proved, mutation red | ff8b355, 116f62b |
| 3 | manager.py `escaped`: the band comes off, no scar written (WP-08 residue); intake and prefill banded, never a glyph | done, proved, mutation red | abb77fa |
| 4 | the plan message (LAYOUT 20.6, P-1/3.3) on join and within 220 m; `bud` on 0.05 steps; `levels` with it | done, proved | abb77fa, 745ab33 |
| 5 | consoles map (N-4, G-15); `place_blocks` + `hive["edits"]` + `_on_chunk` (G-19); `hive["grown"]` (N-17); `H.grow_device` | done, proved | abb77fa |
| 6 | G-14 API: `/api/hollow/plan?hive=`, `/api/hollow/activate?nid=`, `hollow_admin hive_found {size, doctrine, here}`, admin only | done, proved | abb77fa, 116f62b |
| 7 | audit C1(a): adult intents (rescue, fight, pursuit, search near a hive); kin under 18 search clear of the extent + margin | done, proved, mutation red | dfcd395, 7c25dde |
| 8 | audit C1(c): followers under 18 stop short of a hive and wait at its gate | done, proved, mutation red | dfcd395 |
| 9 | tests: test_hollow_plan_msg.py (new), town_watch (C1 section), route (C1(c) rows), hive_gen2 (PD-1 rows) | done | abb77fa .. bbef637 |
| 10 | acceptance runs, owncheck, doc_delta.md, builder_report.json | done (section 1) | |
| - | audit 2 #10's server part (map markers keep their `y`) | **not done**: the marker's `y` is dropped in `sim/travel.py` (`set_marker`), not a WP-14 file - see 3.9 | - |

## 1. Commands and results

All from the worktree root through `/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp14 <mode> <timeout>`.

**Acceptance (plan WP-14) on the final code:**

| command | result | log |
|---|---|---|
| `hrun wp14 heavy 1500 tests/test_hollow_plan_msg.py` | **ALL OK**, ~18 s of test (157 s with the lane wait): the plan message 27 518 bytes (165 halls, 6 portals, 4 wells, 23 runs, 6 stations, 6 tanks, 48 buds), every field, world coordinates checked against Devices.make's anchors, stations' `s` = the run's nearest point to each dock, words rules over every hall name; sent once on join and once within 220 m, never for the v1 hive; all 33 kinds in the founded medium harvest hive; the consoles map (0 of 22 planned today: every console is a new kind's; all 22 mapped with stand-in records); grow_device of memory / frame / organ slots in a loaded, a saved-unloaded and a never-saved chunk (record, block, tile, Devices.at, hdev_state; queued then made by `_on_chunk`; the published stamp equals a plan rebuilt with `grown`, 0 chunks differ); refusals; place_blocks loaded (cause ('npc', a Wright)) and saved-unloaded; 21 bud messages for 0 -> 1 in 0.01 steps; a queued growth's 0.37 -> 0.35 in the buds; plan then levels on a join with the ledger; the API: 403 / 403 / 200 / 404, activate 403, pending, then ok; through the HTTP server 403 / 200; hollow_admin from a never-joined socket refused, hive_found small/choir started; the Maw's band | `045252_20724`; final code (after bbef637 and the minor_hive prefilter): `051058_32699` ALL OK |
| `hrun wp14 heavy 1800 tests/test_hollow_town_watch.py` | **ALL OK**, 41 s - with the new section "adults only, everywhere a hive touches": a guard of 17.9 who sees a woman held in a Memory Loom takes no rescue intent (0), 18.0 does (1); a minor's old rescue intent dropped, never offered, HollowFree refuses; the grown guard offered the rescue (1.26); 17.9 never fights one of them, 18.0 does; a pursuit of 17.9 ends at the hive's pad; a kin of 15's search clear of every hive; a place at the hive's gate drawn back toward the town; an intent naming the gate drawn back at the candidate; her search's goals clear, no step toward a hive; a follower of 15 held 6.1 m from the gate spot, never inside; a grown follower not held; from 224 m away the catch-up brings her to the gate spot (0.0 m), never inside; with the player out again she follows (6.1 m) | `050252_28301`; final code: `051018_32346` ALL OK |
| `hrun wp14 light 300 tests/test_hollow_route.py` | **ALL OK**, 9 s - incl. the new C1(c) rows on small, medium and large (7 targets each: halls on every deck and the courtyard; near / far / in / grown / out cases; the gate spot 9.0 m out, clear) | `043956_13203`; final code: `050819_31475` ALL OK (8 s) |
| `hrun wp14 heavy 900 tests/test_hive_gen2.py` | **all v2 blueprint checks passed (30 plans)**, 65 s; every plan 33 of the 33 new kinds; small 133-145 devices, medium 186-194, large 236-248; the PD-1 table row | `045532_22793` (and `041957_32358`, 69 s, before the seed-77 check was split) |
| `hrun wp14 heavy 1800 tests/test_hollow.py` | **ALL OK**, 157 s (105 checks) | `045202_20014`; final code: `051116_461` ALL OK (132 s) |
| `hrun wp14 heavy 1800 tests/test_hollow_creative.py` | **ALL OK**, 47 s | `045445_22377`; final code: `051328_1929` ok (38 s) |
| `hrun wp14 light 300 tests/test_hive_v1_pin.py` | ok, 34 pinned digests (v1 untouched) | `041957_32364`; final code: `055025_20820` ok |

**Light suites** (each < 5 s, all rc 0): test_hollow_registry, test_hollow_words (after the "West Strip" fix: `044444_15897`),
test_hollow_lines, test_hollow_economy, test_hollow_safety --unit, test_hollow_work_devices --unit,
test_hollow_captive_mind --no-world, test_hollow_panel --unit, test_hollow_panel_math, test_hollow_site2.

**Probes**: `out/wp14/probe/pd1_probe.py` (every size x doctrine built strict: all 33, counts as the table, the small extent
at z -19 before EXTENT_BOX grew: `041851_31521`); `out/wp14/probe/plan_msg_probe.py` (the message on three stand-in plans at
three turns: 19.8-31.0 KB, 0.7-1.2 ms: `043922_13095`).

**Mutations** (plan 4.2; scratch copies under `out/wp14/mut/`, never the worktree):

| mutation | suite | result |
|---|---|---|
| `route.follow_hold` returns None (C1(c) off) | test_hollow_route.py | red: 3 FAILs, one a size (`044633_17453`) |
| `table.builds` drops tier C below large (PD-1 off) | test_hive_gen2.py --quick --jobs=1 | red: PD-1 per plan x2, the table x1, seed 77 (`044648_17589`) |
| `_guard` and the rescue intent back to 16 (C1(a) off) | test_hollow_town_watch.py | red: "a guard is grown", "a guard of 17.9 ... takes no rescue intent (1)" (`050354_29166`) |
| `escaped` writes the scar again and leaves the band on | test_hollow_plan_msg.py | red: the band still on, the glyph turned to "scar" (`050435_29567`) |

**Regression suites** (chain4: the base game's party/follow paths my edits to npcs.py and actions.py touch, and the
Hollow's world suites near my files) - all rc 0: smoke_server (13 s, `050454_29749`), test_collar (27 s, `050507_29945`),
test_fast_travel (34 s, `050534_30151`), test_explorers (29 s, `050608_30403`), test_captivity (33 s, `050637_30603`),
test_hollow_holds (52 s, `050710_30812`), test_hollow_ufo (48 s, `050802_31367`), test_hollow_safety (65 s,
`050850_31821`), test_hollow_captive_mind (21 s, `050955_32204`). chain6 (the rest of plan 4.3's heavy sweep, on the final code): test_hollow_body_devices (28 s, `051410_2492`), test_hollow_work_devices (22 s, `051438_2687`), test_hive_gen (49 s, `051500_3069`), test_creative (18 s, `051549_3683`), test_map_creative (39 s, `051607_4093`) - all rc 0; test_hollow_aliens: see below.

**test_hollow_aliens.py** (WP-23's suite; the coordinator's known residuals: 777 section 5, 4242 section 8) - one red that
PD-1 brings out, traced with controlled runs (scratch trees `out/wp14/base_76526d4` = `git archive 76526d4`,
`out/wp14/mut/branch_nopd1` = the branch with table.py of 76526d4, `out/wp14/mut/base_pd1` = the base with the branch's
table.py and hive_gen2.py):

| seed | tree | result | log |
|---|---|---|---|
| 777 | branch (final code) | FAIL 3, section 2 only (the Keeper's order: taken at t 531 of a test that ends at t 613, fetched and led; the test's cradle filled first by one of the Cantor's own moves, so the Keeper re-leads her toward a Memory Loom - the test's "wherever there was room" - and the budget runs out); sections 3-12 ok, section 5 included | `051646_4450` |
| 777 | branch again | the same (FAIL 3, section 2; taken at t 526.6) | `052016_6647` |
| 777 | base 76526d4 | all checks passed (section 2 done after 5540 of its 6000 ticks) | `052016_6634` |
| 777 | branch, PD-1 reverted | section 2 ok (5620 ticks); FAIL 2 in section 5 (the known residual: the screech, the alarm) | `053816_14246` |
| 777 | base + PD-1 only | FAIL 3, section 2 - as on the branch (taken at t 528.6) | `053816_14259` |
| 4242 | branch (final code) | section 2 ok (5500 ticks); FAIL 4 in section 8 (the known residual: the Mask's lure) | `054457_17341` |

Reading: PD-1 alone flips 777's section 2; nothing else of WP-14 does. A medium plan with PD-1 differs from one
without it only by the four tier-C kinds it now builds in halls that were there (777 and 1234 x 5 doctrines: 165 rooms
both ways, every frame, cradle and memory loom in the same cell, the portal graph the same; +4 devices, -4 alcoves, +4
anchors and reserved bays - `out/wp14/probe/medium_plans_cmp.py`, `medium_plan_dump.py`, logs `053412_11876`,
`053423_12035`), and those four have no device record (devices.KINDS holds the 14 v1 kinds), so no capacity, order or
route reads them. The run's course diverges all the same (how was not traced: any change of the early timing re-rolls
this run, and the small hives' plans change too), and at 777 the Cantor's own move takes the test's cradle first. This is
WP-02's finding A: the 777 order needs 5450-5620 of the test's 6000 ticks (the Keepers' throughput is castes v2's -
ECONOMY 6.4, WP-23), and when section 2 is quick enough section 5 starts at dusk and fails instead (finding B). Proposed
for WP-23 (the test's owner): a section 2 budget that holds a v2 hive's order with one re-lead (say 9000 ticks), or the
test's cradle kept from the Cantor's moves, and `set_hour(s, 11.0)` before section 5 (WP-02's proposal).

**owncheck** (`--base 76526d4 --head HEAD --allow runs/wp14/allow.txt`): CLEAN (see the final line in section 5).

## 2. What was built (by the plan's "Implements" line)

* **PD-1, the coordinator's decision** (`hive2/table.py`): `builds()` is true for every kind of the table; the tier
  gating (`NAMES`) is gone - size changes BASE, a doctrine its PLUS, nothing changes which kinds exist. Counts per hive:
  small 133-145 devices (was 24 new kinds; now 33), medium 186-194, large 236-248, every plan all 33. The only cap that
  moved is the small Mind's-Eye Lathe (0 -> 1): the Wrights' Studio is now carved in small hives, which takes the small
  extent from z -17 to z -19 - `hive_gen2.EXTENT_BOX["small"]` z0 -18 -> -20 (siting checks the real extent; `half_of`
  stays 50). Every walkability proof of `test_hive_gen2.py` holds (30 plans). `test_hive_v1_pin.py` untouched, green.
* **The plan message** (`manager.plan_msg`): decks (world feet and the deck's highest ceiling), wells (column from
  `plan["column"]["box"]`, light = `light_shaft`, bell = `bell_well`, spire = `spire_shaft`), portals (= `plan["stairs"]`:
  the ramp and the Masks' Stair 0-1, the four stair runs 1-2 and 2-3, their rooms' boxes; `a`/`b` are the decks they join,
  which is what CLIENT 3.7's culling adds to `see`), halls (every room - 128-181 - with `name`, `deck`, `kind`, `box`),
  runs (the plan's tubes; `type` = the tube's kind, `deck` its first point's, plus `decks`), stations (`s` from
  `_along`: metres to the run's point nearest the dock - the vein runs at the ceiling, 4-6 m over the dock), tanks
  (all six), buds (every alcove not in `hive["grown"]`, `gr` from an `eco["growth"]["queue"]` entry naming its `slot` or
  `alcove`, quantised to 0.05). 20-31 KB a hive, ~1 ms to build. Sent on join (every v2 hive's, to that browser) and
  broadcast once a second when the player is within 220 m of a v2 hive the browsers have not had since their join;
  `plan_msg` is None for a v1 hive. The levels message follows the plan and goes out every 2 real s near a hive when it
  changed - only when the hive has `eco` (WP-05's ledger is not wired into the manager yet, so today it never does).
* **`send_bud(hive, alcove_id, gr)`**: one message per 0.05 step crossed (the first call sends its step), nothing for a v1
  hive.
* **The consoles map** (`_consoles_of`): `"x,y,z"` -> `"hid:dev"` for the consoles of devices in the record - set at the end
  of `_make_record` (the devices exist then), healed for an older v2 save (`_heal2`, on `_republish` and on a restore from
  the worker), extended by `grow_device`. Every console in today's plans belongs to a new kind with no device record yet,
  so the real map is empty now; the test checks the map's shape on every planned console with stand-in records.
* **`place_blocks`, `hive["edits"]`, `_on_chunk`** (G-19): loaded chunk -> `World.set(..., ("npc", by))` now (`by` a Wright
  of the hive by default - `_wright_of`); unloaded and saved (its file, or a pending write) -> queued (<= 256; overflow
  reported and the oldest dropped); unloaded and never saved -> nothing (the stamp). The manager's chunk hook is
  registered between the stamp's and the devices' (`Stamper` then `_on_chunk` then `Devices`), so a queued write lands
  after the stamp's safety net and before the tile push; it writes only where the world does not hold the block already,
  which also covers a chunk generated in the instant before a re-publish.
* **`grow_device`**: validates (v2, meta here, the slot free, the kind the slot's or one a shell takes, a kind with a
  device and a block), appends to `hive["grown"]`, moves the alcove into the meta's devices (`grown_spec` shared with
  `hive_gen2._grow`), makes the record and its consoles, extends the published stamp (`_stamp_more`: new `ChunkWrites` per
  touched chunk, published whole - the test proves it equals compiling a plan rebuilt with `grown`), places the blocks
  and tiles through `place_blocks`, pushes the tile. It does not emit `hollow_grow` (integration 3.5: growth's, WP-16).
  `_grow` now grows a slot named twice once (it raised before).
* **The tools API** (G-14): `admin_ok(key, conn)`: the session key (`secrets.token_hex(16)`, written to
  `<world>/hollow_admin.key`) or, for a message, a joined connection. `GET /api/hollow/plan` (403 / 404 / the plan) and
  `GET /api/hollow/activate` (403; `{ok, nid, active, pending, pos, hold}` - `pending` when her chunk was not loaded:
  `npcs.activate` only asked for it). `hollow_admin` refused (a notify) for a socket that never joined; `hive_found`
  takes `size` and `doctrine`.
* **The Maw's band** (WP-08's residue): `escaped` pops `med["band"]` from her record and the index's mirror and writes no
  scar (an older glyph stays `True` and fades within three game days by `dev_cradle.mark_glows`); `intake_record` and the
  prefill band through `dev_maw.band_record` (record and index) instead of setting `mark`.
* **C1(a)** (`town_watch.py`): `_guard` adult; `hollow_rescue` intent adult; `_c_rescue` drops a minor's; `HollowFree`
  refuses a minor; `_go_fight` refuses anyone under 18 (it switches the brain directly, past every candidate filter); `ai/actions.py` `Pursue` ends the chase (and drops the intent) when a pursuer under 18's quarry is inside a hive + MINOR_PAD (society.py's report delivery gives any guard a pursue intent, a reported Mask included);
  `minor_clear` (outside every living hive's extent box and its reach, + 24 m - the same margin as `hooks.MINOR_PAD`) and
  `minor_spot` (from the place back toward the town's middle in 6 m steps, else None: she stays home) at `_tell`, at
  `_c_search` (an older intent, a hive grown since) and in `HollowSearch` (`start` and every goal of `_next`). The intent
  list is iterated on a copy in `candidates`.
* **C1(c)** (`route.py`, `sim/npcs.py`, `ai/actions.py`): `follow_hold(H, n, pos)` - None for an adult or a place clear of
  every hive + MINOR_PAD; else her own spot if it is clear and within 48 m (`WAIT_R`) of the hive's gate spot, else the
  gate spot (`gate_spot`: the gate's outside drawn out from the hive's centre until clear of inside + MINOR_PAD + 1.5, on
  the land where loaded, cached). `Follow.step` uses it as her target (she walks there and waits); the party catch-up
  brings a held follower to the gate spot only from beyond 48 m; `teleport_near` puts a minor at the gate spot instead
  of inside a hive (covers the Follow action's own catch-up and the party's; NOT fast travel's companions, which
  sim/travel.py sets down directly - corrected in the repair round, section 6: `npcs._minors_out` and the handoff patch).

## 3. Deviations from the plan, with reasons

1. **Shared docs not edited**: plan 4.6 lets WP-14 hold `docs/hollow.md`/`docs/testing.md`, but the coordinator's note
   says shared docs go through the closer unless the section says it owns them; the section's Files line says "Doc delta".
   Everything is in `doc_delta.md` (exact old/new text).
2. **The party/follower module** is not named in the plan: it is `sentient/sim/npcs.py` (`follow_target`'s party, the
   catch-up, `teleport_near`) and `sentient/ai/actions.py` (`Follow`); both in `allow.txt`. The rule itself lives in
   `route.py` (the minors' rules of C1(b) are there) behind `HollowManager.follow_hold`/`minor_place`.
3. **"Admin only" defined** (no admin concept exists in the game: every F6 op is open to the game's own browser): HTTP
   needs the session's key (kept in the world's folder for local tools); a `hollow_admin` message needs a joined
   connection or the key. Existing open endpoints (`hollow/devices`, `debug`, `hives`, `ufos`) unchanged.
4. **The consoles map lists only devices in the record** (a console of an unbuilt placement or of a kind without a
   device would name an id nothing resolves); today that is none (all consoles are new kinds'), filled as kinds go live
   and by `grow_device`.
5. **Plan message details**: `halls` carries every room (with its `kind`, so the client can filter) rather than a
   hall-only subset; `runs[].decks` added beside `deck` (a vein crossing decks); `portals` are the stair runs (CLIENT
   3.7's "stair runs"), not the plan's 962 segment portals. The plan message goes to every joining browser for every v2
   hive (not only near ones) - a few tens of KB a hive - so the per-deck map can show visited hives' decks.
6. **The growth queue's shape** (`eco["growth"]["queue"]` entries `{"slot" | "alcove", "gr"}`) is assumed for buds' `gr`
   until WP-16 defines it; `send_bud` is the live path.
7. **WP-08's residue widened**: besides `escaped`, the two other places in manager.py that set a glyph (the out-of-world
   intake and the prefill - listed in WP-08's residue table) now band through `dev_maw.band_record`.
8. **The pursuit**: C1(a)'s "fight" also reaches a guard through society.py (a reported Mask: `deliver_report` gives
   the guard a pursue intent whatever his age); society.py is not WP-14's, so the guard is in `ai/actions.py`'s `Pursue`
   (already in `allow.txt` for `Follow`): the chase ends at a hive's pad for a pursuer under 18.
9. **audit 2 #10's server part not done**: a map marker's `y` is overwritten with the land's height in
   `sim/travel.py` `set_marker` (and travel to the marker reads that `y` as its arrival height), a file no package lists
   and not in WP-14's list. Proposed for the coordinator (WP-25's map, or whoever takes travel.py): keep a finite `y` the
   browser sends for a marker inside a living v2 hive's extent (`H.hive_at` + below its surface), and let `_wild_target`
   use the land's height for a marker whose `y` is below it - so the browser can show the deck while travel still
   arrives on the surface.

10. **The `levels` message** (P-2) is in place beside the plan message although WP-30's line lists its cadence too: P-2
   sends it "once with the plan message", which is WP-14's, and the 2 s cadence is a few lines in the same loop
   (`_browser_step`). It reads `economy.levels_msg` and stays silent until a hive has `eco` - which WP-30's `_found` ->
   `init_eco` gives - so WP-30 only wires the ledger (or moves the loop, as it owns manager.py then).
11. **"Stop at the gate or the hood and wait"** is read as: she waits where she stands when that is clear of the hive
   (inside + MINOR_PAD, C1(b)'s pad) and within 48 m of the gate spot, else at the gate spot (the gate drawn out until it
   is clear of that pad) - never on the hood or in the gate itself, which lie inside the pad (one rule with C1(b)'s
   routing, so a young follower is never routed or teleported where she may not walk).

## 4. Mutations

See the table in section 1 (four mutations, each red: C1(c), PD-1, C1(a), the Maw's band).

## 5. Notes for the verifier and the coordinator

* **State at the close**: 13 commits on `fp/wp14` (ff8b355 .. 1669d5b), every one signed (`gpgsig`) and ending with both
  attribution lines; no `.pyc` in the diff; the worktree clean; owncheck CLEAN (12 files: manager.py, hive_gen2.py,
  hive2/__init__.py, hive2/table.py, route.py, town_watch.py, sim/npcs.py, ai/actions.py, and the four test files);
  `git merge-tree --write-tree factory HEAD` (factory 0f9b87e: WP-06, WP-12 and WP-17 merged meanwhile): clean.
* Residual reds (compare with factory 76526d4): test_hollow_aliens.py 4242 section 8 (seen here, `054457_17341`) and 777
  section 5 (seen with PD-1 reverted) - WP-23's; test_hollow_captive_mind.py's 30 s mode check (WP-24) - it passed in
  this package's runs. **New with PD-1: test_hollow_aliens.py 777 section 2** (the Keeper's order; 2 of 2 on the branch,
  1 of 1 on base + PD-1, 0 of 2 without PD-1) - the marginal race of WP-02's finding A tipped by the coordinator's PD-1
  decision, not a defect found in WP-14's code; the test and the castes are WP-23's (section 1 has the runs and a
  proposal). The coordinator may want WP-23 told before the I-C merge.
* The logistics.py and hooks.py hunks of `runs/wp02/handoff_hooks_logistics.patch` were left to WP-15 / WP-20.
* What to look at first: `manager.plan_msg` (world transforms of boxes and cell-centre points; stations' `_along`);
  `place_blocks` / `_on_chunk` (the hook order: `Stamper`, then the manager, then `Devices`); `grow_device` +
  `_stamp_more` (the test compares the published stamp with a full recompile of a plan rebuilt with `grown`: 0 chunks
  differ); `route.follow_hold` / `gate_spot`; `town_watch.minor_clear` / `minor_spot`.
* Known limits, by design or for later packages: the real consoles map is empty until a console's kind is live; the levels
  message waits for the ledger's wiring (WP-30); growth's queue shape is WP-16's; `hollow_grow` is growth's (WP-16).
* The test_hollow_town_watch follower checks allow her own fright: near the walls a young follower may hide or shelter
  (the generic brain) - what is checked is that her following never aims inside the hive's pad (follow_hold) and that she
  is never inside the hive itself (its compound or a hall).

## 6. Repair round (Dec 19): the verifier's five findings

Repair commits on `fp/wp14` (each signed, both attribution lines): `7b7d116` (findings 1, 2, 4: C1), `8226e14` (finding 5:
G-19), `dc27a8c` (a load-dependent flake of this package's own band check, found by the acceptance runs). Finding 3 is not
WP-14's to fix as the files stand (sim/travel.py is in no package's list): a ready patch is handed to the coordinator.
Every finding was confirmed first: code read at `1669d5b`, the verifier's probe logs at the same commit, and the new
checks run on the pre-repair code (tree `out/wp14/repair/before` = `git archive 1669d5b` + the new tests).

### 6.1 Findings, what was done, and the proof

1. **C1(c) fast travel (boundary) - confirmed, fixed.** `sim/travel.py` `_place_companions` sets `n.pos` straight onto
   `_spots_near(p.pos)` (`teleport_near` only when the spots run out); at a hive the player arrives before the gate, so a
   follower of 15 lands in the gate's recess (pad 0). Fix inside WP-14's files: `npcs._minors_out` runs every tick after
   the 1 Hz block and before anyone acts (before the Hollow's step and `_send_entities`): a party member under 18 who
   stands in a hive itself, or was set down (moved more than `YOUNG_JUMP` = 2 m since the last tick, or her first tick
   here) within its pad, is put at its gate spot (`HollowManager.minor_out`). A first version snapped back anyone in the
   pad while the player stood in one; the run `034700_11768` showed it trapping her at the gate (her way home ran along
   the wall: 5 snaps in 200 ticks), so a follower walking through the pad's edge on her own way is left alone (no walk of
   a minor's aims into it - finding 2). The root (travel's own placement) is in `handoff_travel.patch` (finding 3 below);
   with the backstop alone, travel's write of her position stands for the rest of the arrival tick only, in which no
   world system runs (the travel tick returns early) and nothing is sent. Report section 2's sentence and doc_delta item 3
   are corrected. Proof: `sec_minor_travel` (test_hollow_town_watch): fast travel with followers of 15 and 17 and one of
   30 - pre-repair tree RED (`035233_16074`: 10.0 / 9.2 m from the gate spot, the 15-year-old at [991.5, 55.0, 304.5]
   inside the hive with 'sleep'), repaired GREEN (`034941_13169`, `035529_17373`: at the gate spot from the first tick,
   never seen by the Hollow's step or the browsers in the hive or its pad, never in the hive for 200 ticks, never a goal
   in it or its pad; the one of 30 beside the player); mutation M1 (`_minors_out` off, tree mutA) RED (`035529_17347`).
2. **C1(a) noises (boundary) - confirmed, fixed.** `ai/brain.py` offers Investigate to guards by profession and to the
   curious with no age test, and `Action.go` had no minors' rule (only `LegWalk.go_route` had `route.minor_refused`).
   `Action.go` (WP-14's ai/actions.py) now asks the context (`NPCManager.minor_refused` -> `HollowManager.minor_refused`:
   under 18 and the goal inside a living hive + MINOR_PAD, a cheap distance test first) and refuses the walk; a long
   trip's waypoint is refused the same way; one already inside may still walk out. Covers Investigate, Wander, Hide,
   Flee, Follow, Pursue - every generic walk. Proof: `sec_minor_noise`: calls for help from the courtyard, the gate
   broken; a curious girl of 15 and a guard of 17 at the gate spot - pre-repair RED (`035233_16074`: Investigate starts
   for both, inside on 363 and 242 of 500 ticks), repaired GREEN (offered Investigate 23 and 24 times, never inside, no
   goal in the hive or its pad; the grown one inside on 394 ticks: the rule bars no one grown); M2 (`_minor_barred` off,
   tree mutB) RED (`035620_18138`).
3. **audit 2 #10's server part (minor) - confirmed not done; blocked on the files (plan defect).** `sim/travel.py`
   `set_marker` overwrites the browser's `y` with the land's height. The file is in no package's list (WP-14's and
   WP-25's Files lines omit it), so it is not edited here (plan 0.1 rule 2). Ready for the coordinator:
   `runs/wp14/handoff_travel.patch` (applies cleanly to `fp/wp14` and to the factory tip `4ea8086`, where travel.py is
   identical): `set_marker` keeps a finite `y` the browser sends for a place in a living v2 hive below its surface
   (`hive_at` + `deck_of >= 1`), else the land's height; `_wild_target` ends a journey to such a marker on the land; and
   `_place_companions` sends a companion under 18 whose spot is in a hive or its pad through `teleport_near` (the gate
   spot), the out-of-world party members too - the root of finding 1. Checked in a patched tree by
   `out/wp14/repair/probe/probe_travel_patch.py`: ALL OK (6.3). Whoever takes travel.py: apply the patch, add the probe's
   checks to a suite of the file's owner (or test_fast_travel), and the docs line for the marker's deck.
4. **Three guards without a test (minor) - confirmed, tests added.** (a) `teleport_near`'s redirect: asked for a
   courtyard cell, one of 15 lands at the gate spot (0.0 m, clear of the pad), a grown one where asked - M3 (tree mutC)
   RED (13.0 m from the gate spot, in the pad); (b) `_tell`'s own pull-back: with `_search_pos` giving the hive's gate for
   two calls, the kin of 15's intent is drawn back toward her town (clear), a grown kin's stays - M4 (tree mutA) RED;
   (c) the Follow action under the hold: from just before the gate its walk aims at the gate spot (0.0 m) - M5 (tree
   mutC) RED (goal None: it went after the player and the walk was refused); and calm (fear held down) the brain's Follow
   ran on 293 of 300 ticks, never a goal in the hive or its pad, never in it nor within its pad.
5. **Growth's block path races (minor) - confirmed, fixed.** (a) `place_blocks` -> `_stamp_first`: a loaded chunk still
   waiting for a published list (in the Stamper's queue, untouched, the hive's structure not in it) is stamped before the
   tracked write; (b) `_on_chunk` returns at once for a chunk no longer loaded, and an entry leaves `hive["edits"]` only
   once written or held (`_write_block`: 1 / 0 / -1); a write outside the world's height is skipped. Proof (test_hollow_
   plan_msg sec_place): the gone-chunk hook keeps the write and the next load makes it; place_blocks into a loaded,
   queued, unstamped chunk stamps it first (the hive's block in place: 455 where the land had 2) - pre-repair RED
   (`035512_17113`: 0 kept, block 0; the hive's block missing: 2), repaired GREEN (`034344_9856`, `035911_19738`), M6+M7
   (tree mutD) RED (`035754_18879`).

Also fixed (found by the acceptance runs): test_hollow_plan_msg's band check read the founding's seeded captives out of
the world, and on a loaded machine (three suites in parallel) all 21 of them had come into the world first - "(0)" in
three of four runs, the pre-repair tree included. Two go back out first when fewer than two are out (`dc27a8c`;
`035911_19738`: "2 of 21; 2 sent back out of the world first").

### 6.2 Deviations and limits

* sim/travel.py not edited (finding 3; finding 1's root): the patch waits for the coordinator's routing.
* A young follower walking along a hive's outer wall on her own way (home, away) is not barred from the 8 blocks round
  it: only goals and waypoints are (as C1(b)'s plain-search rule); `sec_minor_travel` counts those ticks (149 of 200 for
  the girl walking home along the wall in `034941_13169`). A path cost round the pad for minors is possible later if the
  coordinator wants the margin kept on passing walks too.
* The fast-travel and noise checks hold the scenario steady where the generic brain would wander off it (follow
  commitment after the road; fear held down for the curious girl, as the verifier's probe set it).

### 6.3 Runs (hrun wp14; logs in runs/wp14/logs; chains `out/wp14/repair/chain_repair1..3.sh`)

**Fails before, passes after** (the new checks; pre-repair tree `out/wp14/repair/before` = `git archive 1669d5b` + the
final tests):

| suite | pre-repair tree | repaired branch |
|---|---|---|
| test_hollow_town_watch | FAIL 4 (`035233_16074`): the two fast-travel checks (10.0 / 9.2 m from the gate spot; the 15-year-old inside the hive at [991.5, 55.0, 304.5]), the noise rule (Investigate starts for 15 and 17), the noise run (inside on 363 and 242 ticks) | ALL OK (`034941_13169`, `035529_17373`, ~50 s) |
| test_hollow_plan_msg | FAIL 3 (`035512_17113`): the gone-chunk write lost (0 kept), the waiting chunk never stamped (block 2), and the band flake (below) | ALL OK (`034344_9856`; final `035911_19738`, 17 s) |

**Mutations** (scratch trees `out/wp14/repair/mutA..mutD` = HEAD with the guard commented out; never the worktree):

| tree | guard(s) off | result |
|---|---|---|
| mutA | M1 `npcs._minors_out` (finding 1) + M4 `_tell`'s `minor_spot` (finding 4b) | RED x3 (`035529_17347`): both fast-travel checks; the `_tell` check (the place at the gate kept: clear False) |
| mutB | M2 `Action._minor_barred` (finding 2) | RED x2 (`035620_18138`): Investigate starts for 15 and 17; the girl inside on 407 ticks |
| mutC | M3 `teleport_near`'s redirect (4a) + M5 the Follow action's hold (4c) | RED x4 (`035703_18636`): teleport_near 13.0 m from the gate spot, in the pad; the Follow walk's goal None (it went after the player); with both off she was teleported into the courtyard (calm phase, catch-up) |
| mutD | M6 `_stamp_first` + M7 `_on_chunk` keeping unwritten entries (finding 5) | RED x2 (`035754_18879`): the gone chunk's write lost; the waiting chunk unstamped |

**Acceptance (plan WP-14) on the repaired branch** - all through hrun from the worktree:

| command | result |
|---|---|
| `hrun wp14 heavy 1800 tests/test_hollow_plan_msg.py` | ALL OK, 17 s (`035911_19738`; "2 of 21; 2 sent back out of the world first") |
| `hrun wp14 heavy 1800 tests/test_hollow_town_watch.py` | ALL OK, 50 s (`035529_17373`; also `034941_13169`) |
| `hrun wp14 light 300 tests/test_hollow_route.py` | ok, 8 s (`035235_16138`) |
| `hrun wp14 heavy 1800 tests/test_hive_gen2.py` | all v2 blueprint checks passed, 30 plans, 56 s of test (`035725_18752`) |
| `hrun wp14 heavy 2400 tests/test_hollow.py` | ALL OK (`040351_21965`) |
| `hrun wp14 heavy 1800 tests/test_hollow_creative.py` | ok (`040923_23722`) |
| `hrun wp14 light 300 tests/test_hive_v1_pin.py` | ok (`035233_16095`) |

**Touched suites** (npcs.py's party loop and every walk's context, ai/actions.py's `Action.go` for every walker):
smoke_server (`035516_17257`), test_fast_travel (`035625_18376`), test_collar (`040050_20697`), test_explorers
(`040116_20944`), test_captivity (`040144_21474`), test_town_safety (`040215_21629`), test_npc_life (`040409_22263`),
test_npc_awareness (`040516_22432`), test_hollow_holds (`040540_22522`), test_hollow_ufo (`040630_22931`),
test_hollow_safety (`040714_23081`), test_hollow_work_devices (`040833_23459`), test_hollow_body_devices
(`040855_23567`) - all rc 0; light: words, lines, registry, economy, safety --unit, work_devices --unit,
captive_mind --no-world, panel_math, site2 - all rc 0. Known reds, not this package's (as on the factory tip):
test_hollow_captive_mind's 30 s mode check (`040810_23364`, WP-24: one captive in a cocoon kept 'endure');
test_hollow_aliens 777 section 2 x3 (`040921_23691`, the Keeper's order - WP-02 finding A / WP-23, the verifier's base
run `031022_24854` red in the same sections; section 10 passed this time).

**The handoff patch** checked in a patched tree (`out/wp14/repair/travelcheck` = HEAD + `handoff_travel.patch`):
`probe_travel_patch.py` ALL OK (`040017_20293`): right after the journey, before any tick, the follower of 15 at the
gate spot (0.0 m, not in the hive or its pad); a marker on deck 2 of the v2 hive keeps y 29 (the land 54); far from a
hive, above the land or without a height -> the land's height; a journey to the deck marker aims at the land (54).

**Mechanical**: owncheck CLEAN (12 files, base 76526d4); every commit 76526d4..HEAD signed (gpgsig) with both attribution
lines; no `.pyc`; worktree clean; `git merge-tree` with the factory tip `29d15fa` clean.

## 7. Post-merge fix (Dec 19): the re-verifier's four findings (branch `fp/wp14-r2`)

Branch `fp/wp14-r2` (worktree `.claude/worktrees/fp-wp14-r2`) from the trunk `factory` at 380301b (WP-14 merged at ad2652b,
the travel hand-off 4ac9485 in it). Every run through `plan/bin/hrun wp14-r2 ...`; logs in `runs/wp14-r2/logs/`; probes,
chains, the pristine trunk tree and the mutation trees in `out/wp14-rv/fix/` (`notes.md` has the running log). Commits
(each signed, both attribution lines; only files of `allow.txt`): `489ee6d` (finding 1, the code), `bfc9224` (the town
watch suite: finding 1's checks, finding 3 (a)/(b), finding 4), `7016b02` (the plan message suite: finding 2, finding 3
(c)), `ecd2798` (the plan message suite: the last-wins check reads metas - a defect of my own first version, found by
running the new test on the trunk's code), `8b5c1c3` (the town watch suite: the new sections wait for their actors - a
run found three where five were wanted).

### 7.1 The findings, each confirmed first

1. **Boundary: minors who are not the player's followers are never moved out of a hive - CONFIRMED, FIXED.**
   Confirmed by reading (`npcs._minors_out` looked at `p.party` only; `NPCManager.activate` had no minors' rule) and by the
   re-verifier's own probe run again on the trunk's code (`probe_c1.py`, `070939_20947`): the townsgirl of 15 an F6 hive is
   founded round is inside on 1200 of 1200 ticks; a girl of 15 out of the world whose last place is in the courtyard comes
   into the world inside and stays (100 of 100); after a save and reload the townsgirl saved in a courtyard is inside on 282
   of 300 ticks - exactly the re-verifier's numbers. Fix (`489ee6d`, WP-14's `sim/npcs.py` and `hollow/manager.py`):
   * `npcs._minors_out` now looks at everyone under ADULT in the world, the party or not (the held - `ahold` - and the
     displayed keep their own rules: none of them can be under 18, target_ok and the field's and the collar's age rules).
     A cheap circle per living hive first (`HollowManager.minor_zones`: its reach + MINOR_PAD + 31 m, the same bound
     `route.minor_hive` uses), so a town's children far from every hive cost a tuple and a comparison. `placed` is as
     before (a move of more than 2 m since the last look, or her first look) - and a hive new since the last look counts
     everyone young within its pad as set down (it was founded round her). The brain's action is finished *before* she is
     moved (a sleeper's own stop puts her back by her bed - `Sleep.stop`), then `sleeping`/`sitting` are cleared and she is
     put at the hive's gate spot (`H.minor_out` -> `route.gate_spot`).
   * `HollowManager.step`: when a founding job grows a hive in the tick (`_found_step`/`_jobs_step`), `_minors_clear()`
     calls `npcs._minors_out()` at once - before the rest of the Hollow's step, the stamp queue's chunks, and the browsers
     see anyone there; `found_hive` (the job run to its end: tests, tools) does the same.
   * `NPCManager.activate`: for someone under ADULT, a place in a hive or its pad - her exact last place, a caller's `at`,
     her background life's spawn - goes through `H.minor_place` and becomes the hive's gate spot; `exact` is dropped, so
     nothing she was doing there (lying, sitting) is resumed at the gate.
   Proof: new sections of `test_hollow_town_watch.py` (`bfc9224`, `8b5c1c3`) - `sec_minor_out` (the backstop alone: a
   follower and a townsgirl of 15 set down in the Singing Ossuary's courtyard are at its gate spot after one tick, one of 30
   left), `sec_minor_founded` (an F6 hive grown round a wanderer of 15 where its compound rises, one of 15 in its pad
   outside the walls, a follower of 17.99 and one of 30: the young at its gate spot at the end of the very tick it grows,
   never seen in it or its pad by the browsers, never in it in 200 ticks; then a girl of 15 out of the world whose last
   place is in its courtyard brought into the world at its gate spot by `NPCManager.activate` before any tick) and
   `sec_minor_reload` (an old save with a townsgirl and a follower of 15 in a courtyard: after the reload both come into
   the world at the gate spot and are never inside in 400 ticks; one of 30 back where he was saved). **Fails before**:
   the trunk's code with the new tests (`out/wp14-rv/fix/before` = `git archive 380301b` + the tests) FAIL 6
   (`072705_27588`: the townsgirl 13.1 m from the gate spot in the courtyard; all three young of the founding still in it
   or its pad at the end of that tick and seen by the browsers, the wanderer inside after; the activation inside, 12.2 m
   from the gate spot; the reloaded townsgirl inside); **passes after** (`072408_26905`, and the runs in 7.3). The
   re-verifier's probe on the fixed branch: ALL OK (`073609_30964`: S1 the townsgirl never inside, the activation clear;
   S3 the party travel clear; S4 the reload clear). **Mutations** (scratch copies of the branch, `out/wp14-rv/fix/mut/`,
   built by `mkmut.py`; never the worktree), each red only where its guard is the one at work:

   | tree | guard(s) off | `test_hollow_town_watch.py` |
   |---|---|---|
   | T1 | mA `NPCManager.activate`'s redirect + mD travel's companion guard (`sim/travel.py`, finding 3) | RED x2 (`072856_28765`): the girl brought into the world in the courtyard (12.2 m from the gate spot); the companions set down in the pad (10.0 / 9.2 m) - everything else green: the backstop covers both at the first tick |
   | T2 | mC the founding tick's clearing + mE travel's out-of-world guard | RED x2 (`073013_29002`): the young still in the new hive or its pad at the end of its founding tick, seen by the browsers; the member out of the world turning up 7.5 m from the gate spot, in the pad |
   | T3 | mB `_minors_out` the party's only again (the trunk's rule) | RED x4 (`073127_29468`): the townsgirl left in the courtyard; the wanderer and the one in the pad left at the founding (the follower moved) - the reload stays green (the activation's redirect) |
   | T4 | mG a hive new since the last look does not count its pad as set down | RED x1 (`073239_29823`): the one of 15 in the pad outside the walls left there |
   | T5 | mF `_minors_out` off | RED x4 (`073355_30121`) |

2. **The intermittent sec_place check is a test defect, not a Stamper inconsistency - CONFIRMED (the re-verifier is right),
   FIXED in the test.** The re-verifier's probe run again (`071040_21507`): the Stamper's apply agrees with the published
   cells read last-wins in all 55 chunks (0 differ, no chunk with two hives' lists); the only chunk where the old choice
   fell back is (80, 95) - two solid cells, bone 453 over a Hush Cradle 476: the cell chosen was the bone one, the stamp laid
   bone there first (`_stamp_first`), and place_blocks rightly found it (`{now 0, queued 0, stamp 0}`, `_write_block`'s 0 =
   "the world holds it"); (80, 94) passes. Which chunk the old test took depended on how many were still unloaded
   (`cand[len(cand)//2]`). The Stamper's own order (`stamp.apply`: columns, blight, runs, then the cells in list order, so
   the last one for a cell wins) is the published order - WP-16's growth can rely on it. Fix (`7016b02`, `ecd2798`): the
   chunk is the first candidate in order; the written cell is another of the stamp's cells and the block written always
   differs from the stamp's there (bone, or resin over bone); two checks added - the stamped chunk holds every published
   cell read last-wins, block and meta (doors' meta excepted: the hive opens and shuts them), and a write of the block and
   meta the stamp laid finds them there (now 0). My first version of the second check wrote meta 0 - running the new test
   on the trunk's code caught it (`072837_28601`, chunk (76, 92) whose cell has a meta) and `ecd2798` writes the stamp's
   meta. Proof: `probe_place_all.py --new` (`073501_30605`) makes the fixed choice in **every** candidate chunk of that
   run, (80, 95) included: 13 of 13 written (now 1; (80, 95) gets resin 455 over the stamp's bone 453), every stamped chunk
   holding its published cells last-wins; the old choice on (80, 95) is the probe (C) run above (now 0). The suite: ALL OK
   in four runs of the final test on the branch (7.3) and on the trunk's code (`074355_924`, chunk (76, 92)) - the fix is
   the test's, so the trunk passes it too. (No published list of this hive repeats a
   cell with another block - `probe_place_all` reports none - so a first-wins Stamper would lay the same chunks; the new
   check guards that the stamped chunk is exactly its published cells, which is what growth builds on.)

3. **Each fast-travel guard and the backstop unproved on their own; the marker untested - CONFIRMED (the re-verifier's
   mutE/mutF: both ALL OK on the trunk), FIXED.** (a) `sec_minor_travel` reads the companions' places right after
   `s.travel.finish_now()`, before any world tick - travel's own placing (`_place_companions`) alone: the followers of 15
   and 17 at the gate spot (0.0 m), the one of 30 beside the player - and a party member of 15 out of the world whose
   record's place must turn up clear (it does: at the gate spot), then never inside once brought into the world. (b) The
   backstop alone: `sec_minor_out` (above) - a follower of 15 set down in the courtyard at the gate spot after one tick, no
   journey involved. Mutation proof in the table above: T1's mD and T2's mE turn the before-any-tick check red while the
   first-tick check stays green (the backstop), T5 turns the backstop's checks red while the travel checks stay green.
   (c) The marker: `test_fast_travel.py` and `test_map_creative.py` are not WP-14's files (allow.txt), so the checks went
   into `test_hollow_plan_msg.py` (`sec_marker`, the last section): a marker sent with a deck's height inside the v2 hive
   keeps it and the browsers are told (y 53 on deck 2, the land 79); far off, above the land, without a height, and below
   the land in the v1 hive each get the land's height; a journey to the deck marker aims at the land (target y 79) and ends
   on it (78.0, 30 m from the marker) - creative mode, the only mode that travels to a marker.

4. **The follower's last check - a pre-existing, load-dependent flake - CONFIRMED in the logs, made robust.** The old phase
   cleared her fear once and sampled one instant after 600 ticks (13.4 m in the re-verifier's `062102_4332`, 20.3 m in the
   builder's `045529_22744`). Now the phase is held as the calm phase is (fear down, not asleep, on every tick; her
   commitment to follow renewed), and the check waits until she has been within 8 m for 40 ticks on end (at most 1200),
   printing her action and place when it fails. The trigger could not be pinned down, as the re-verifier found:
   `probe_follow_scare.py` (`073538_30810`) put frights in on purpose (fear 0.95 at ticks 20, 220, 420) - the old phase
   still ended at 6.2 m (so a fright is not it), the new one at 6.1 m after 210 ticks, the new window without the hold at
   0.6 m (she fled for 296 ticks and came back); the change is to the test only, the follower's behaviour is the game's.
   Its runs on the branch: five, 6.1 m after 208 ticks each (7.3).

### 7.2 The travel hand-off (4ac9485) reviewed as part of the package

`_place_companions`: a companion under 18 whose ring spot is in a hive or its pad goes through `teleport_near(n, p.pos)`,
which itself sends her to the gate spot when the player's place is in one (else beside the player, clear); her age is
read before `_settle_companions` ages the party by the journey (17.999 -> 18.008 is sent to the gate once, harmlessly);
the party member out of the world has her record's place moved to the gate spot (`minor_place` reads the index's age).
`set_marker` keeps a finite `y` below the land only inside a gen-2 hive at deck >= 1 (`clean_marker` drops non-numbers);
`_wild_target` ends a marker journey on the land. Correct, and now each part has a test (7.1-3). One cosmetic remainder for
travel.py's owner: any integer deck `y` below the land inside a v2 hive is kept (`y = -1000` would show deck 3) - a clamp to
the deepest deck's floor would tidy it; nothing walks or arrives there.

### 7.3 Runs on the final code (`8b5c1c3`; `hrun wp14-r2`)

The code under test (`sentient/sim/npcs.py`, `sentient/hollow/manager.py`) is the same from `489ee6d` to `8b5c1c3`; later
commits touched the two test files only. Logs in `runs/wp14-r2/logs/`.

| suite | result |
|---|---|
| `test_hollow_plan_msg.py` (acceptance) | ALL OK x4 on the final test (`073749_31728`, `074416_1085`, `081811_15563` PYTHONHASHSEED=2, `081838_15738` PYTHONHASHSEED=1; chunks (76, 93) / (76, 92); 20-27 s) - and ALL OK on the trunk's code (`074355_924`) |
| `test_hollow_town_watch.py` (acceptance) | ALL OK x5 (`072408_26905`, `075108_3073`, `080542_9209`, `081533_14113` PYTHONHASHSEED=1, `081655_14956` PYTHONHASHSEED=2; 72-82 s; the follower's last phase 6.1 m after 208 ticks every time); FAIL 1 once (`074545_1882`, the founding section found three actors where it wanted five - fixed by `8b5c1c3`); on the trunk's code FAIL 6, exactly the new boundary checks (`072705_27588`, `081350_13221`) |
| `test_hollow_route.py` | ALL OK, 9 s (`074517_1516`) |
| `test_hive_gen2.py` | all v2 blueprint checks passed, 30 plans, 65 s (`074651_2100`) |
| `test_hollow.py` | ALL OK, 145 s (`074756_2282`) |
| `test_hollow_creative.py` | all checks passed, 41 s (`075025_2910`) |
| `test_hive_v1_pin.py` | 34 pinned digests match (`074526_1593`) |
| light: words, lines, registry, economy, panel_math, site2, safety --unit, work_devices --unit | all rc 0 (`074528_1626` .. `074545_1852`) |
| touched (the activation and the backstop for every walker; the founding tick): smoke_server, test_fast_travel, test_collar, test_explorers, test_captivity, test_npc_life, test_npc_awareness, test_hollow_holds, test_hollow_ufo, test_hollow_safety, test_hollow_work_devices, test_hollow_body_devices, test_hollow_saves, test_map_creative, test_creative, test_hive_gen, test_hollow_captive_mind | all rc 0 (`075220_3518` .. `080517_9081`; captive_mind's 30 s check passed this time) |
| `test_town_safety.py` | rc 0 twice (`081859_15869`; and the trunk's tree `082103_16263`), its raider scene red twice on the branch (`075459_4654`: no cry, so no shelter and no guard; `082311_16869`: no cry) - not this change: the suite's world has one hive, 454 m from Domona, whose minors' circle (104 m) reaches none of the town's people (`probe_waste_hives.py`, `082803_19145`), and neither guard draws on a random number |
| `test_hollow_aliens.py` | 4242: ALL OK (`081049_10619`). 777: FAIL 3 in section 2, the Keeper's order (`080704_9465`); the trunk's tree FAIL 2 in section 5, the screech (`082525_17731`) - the two sides of the known race (WP-02 finding A/B, WP-23's: when section 2 is slow it fails, when quick section 5 starts at dusk and fails); a second 777 run on the branch ALL OK (`083042_20260`) |
| probes | `probe_c1.py` (the re-verifier's): trunk 3 FAIL (`070939_20947`), branch ALL OK (`073609_30964`); `probe_place_all.py --new` 13 of 13 chunks written (`073501_30605`), `--old` 6 of 6 (`073521_30711`, (80, 95) not a candidate that run - its old choice is `071040_21507`'s now 0); `probe_follow_scare.py` (`073538_30810`); `probe_minors_cost2.py` (`083003_19956`): `_minors_out` 3.7 us a call in a town, 5.0 by a hive's gate, 38.5 us with ten young people placed round a hive (each asked), none of them moved |
| mechanical | owncheck CLEAN (4 files: npcs.py, manager.py, the two test files; base `factory` 380301b); 5 commits, each signed (`gpgsig`) and ending with both attribution lines; no `.pyc`; worktree clean; `factory` is an ancestor of the branch (it merges as a fast-forward) |

### 7.4 Deviations and notes

* The marker's checks are in `test_hollow_plan_msg.py`, not `test_fast_travel.py`/`test_map_creative.py` (not in WP-14's
  `allow.txt`); a copy there is the coordinator's to route if wanted.
* The founding test holds WP-02's `FoundJob` at its site (`job._record` replaced for the hold, F6 "Hive here" ground tried
  ring by ring as the re-verifier's probe does) - white-box on `found.py`'s phase names, which it does not edit.
* Where a minor is put: the hive's gate spot for everyone, as the re-verifier proposed (clear of the hive and its pad by
  construction, a place she can walk home from; no walk of hers aims back in). A girl walking through a pad's edge on her
  own way is still left to walk on (the accepted deviation 2 of the first repair).
* A hive just founded counts everyone under 18 within its pad as set down (the coordinator: never "left standing in a hive
  or its pad"); before, only the party's followers inside it were moved, at the next tick.
* Finding 4's trigger stays unknown; the test now tolerates a transient (a fright, a failed path) instead of sampling one
  instant.
* Growth API (coordinator focus 3): read again, unchanged - the re-verifier's robustness notes (grow_device marks the slot
  grown before `Devices.make`; `_stamp_more` silent without a published stamp; `send_bud` does not check the alcove id)
  are not defects today and WP-16 builds on the present behaviour; left as they are. The new last-wins check documents the
  stamp order growth's writes rely on.
* Seen while reading, not changed: a captive's paused pregnancy can come due after her release while she is loose in a
  hive (base game, beyond WP-14); a newborn would now be put at the gate spot by the backstop rather than left inside.
* `doc_delta.md` updated for the I-C closer: item 3 (the minors' rule: everyone under 18, the founding tick, the
  activation's redirect, fast travel's own placing), item 5 (the plan message row: the stamp's cells read last-wins, the
  marker section) and item 8 (the town watch row: the new sections; its time ~75 s).

## 8. Post-merge fix 2 (Dec 19): the town-watch flakes and births clear of hives (branch `fp/wp14r3`)

The coordinator's check of the post-merge fix (`runs/wp14/postcheck.md`: FAIL, 1 boundary, 3 minor) found the C1 code of
`fp/wp14-r2` right and four things left. Branch `fp/wp14r3` from `fp/wp14-r2`'s head `8b5c1c3` (worktree
`.claude/worktrees/fp-wp14r3`); every run through `plan/bin/hrun wp14r3`, one heavy run at a time; logs in
`runs/wp14r3/logs/`; the full account in `runs/wp14r3/report.md`. Commits (each signed, both attribution lines; only files
of `allow.txt` - `sentient/sim/npcs.py` and `tests/test_hollow_town_watch.py`): `1ac61a2` (npcs.py), `56095b9`, `3e94925`,
`ac9d026`, `ff7df47`, `3878d96`, `de54ee0` (the town watch suite). owncheck against `factory` 380301b: CLEAN.

1. **Finding 4 (test only), `sec_minors`' last check.** The checker's cause (far behind at a raw coordinate in the land,
   where a situation look made her "trapped"; the land round the player's "out" spot a hollow the enclosure look counts
   as a small room) - fixed: far behind is a place to stand on the open ground, and her shut-in belief is cleared on every
   tick of the final phase as her fear is. The branch's own runs then showed three more causes, each fixed at its root:
   the player's old spot lay beyond a ledge she could not get down (now open ground the game's own path search reaches
   from where she waits); on a winter's day she went off to warm herself (the cold held off, as her fear is); and at the
   gate spot, a dozen metres from the Hollow's own about the gate, she took fright and ran (the town watch's sight of
   them raises her fear within the tick, and Flee is never dropped half-way) - the fright is now cut short, with the
   brain's own cooldown. The check still proves what it did: `follow_hold` releases her, she comes after the player on
   Follow, she is never in the hive.
2. **N1 (test only), `sec_minor_founded`.** The girl out of the world comes from any town's records, the farthest town
   first (`away_one`), her age and last place set just before `NPCManager.activate`; the precondition stays loud. And a
   failure of the same section found in this branch's runs: the section set its actors' places and then ended what they
   were doing - the end of a sitting puts a sitter back at the seat's stand spot, so a girl of 15 was back on her bench
   in town (137-140 m off) when the hive grew. A probe printed the jump's stack. `stand_at` ends what someone is doing
   first (as `_minors_out` does), then sets the place, in every section that sets someone down.
3. **N2 (test only), `sec_minor_reload`.** The grown control is a man (a woman left in a courtyard across a save is the
   hive's to take); his index record (state, ax, taken, pos, pos_valid, sex, alive, resume, exp, loc) is printed in the
   failure message. With a man N2 came back once more - 46 m off, his index place by the Ossuary and `pos_valid` False,
   the way `sim/explorers.py` brings an expedition's member in beside its leader (read from that evidence; no probe caught
   it in the act): no one an expedition has, out or mustering, acts a part now, and in every run since the man is back
   where he was saved.
4. **N3 and the decision "No pregnancy and no birth anywhere in the Hollow" (boundary, `sim/npcs.py`, `1ac61a2`).** A due
   pregnancy waits while its mother stands in a hive or within `MINOR_PAD` of it - anyone, held or free - and comes at the
   five-second look once she is clear (`birth_waits` in `_update_npc`: the pregnancy stays on her); a birth queued for a
   mother standing there by another path (`sim/travel.py`'s arrival before a hive's gate, a background life's birth for a
   woman come into the world since, a step into the pad in the very tick) waits the same way, her pregnancy put back on
   her (`_birth_held` at the queue); `_birth` sets the child beside her mother only where that place is clear (else where
   `activate` put her). The per-hive circle first (`HollowManager.minor_zones`, as `_minors_out`), then
   `route.minor_hive`. Never taking a pregnant woman and the old save's let-go are another package's and untouched. New
   section `sec_birth_clear`: a due mother in the Singing Ossuary's courtyard has no birth while there, nor in its pad
   outside the walls; once she walks clear the child comes beside her, clear of every hive and pad, in that very tick;
   `_birth` for a mother in the courtyard leaves the child where `activate` put her.

**Acceptance on `de54ee0`:** `test_hollow_town_watch.py` ten in a row green (PYTHONHASHSEED 1-5, 7, 11, 13, unset twice;
72-92 s; the follower with the player after 145-190 ticks, every founding young at the gate spot, 0.0 m);
`test_hollow_plan_msg.py`, `test_hollow.py`, `test_npc_life.py`, `test_npc_states.py` (the base game's pregnancy and
birth), `test_hollow_route.py`, `test_hollow_creative.py`, `smoke_server.py` and the words suite all green. **Fails
before:** the base code with the final test FAIL 4, exactly the new section (`120301_4066`). **Mutations** (scratch
trees, never the worktree): the wait at the look off - RED x2 (queued in the courtyard and the pad; the queue's hold
still stops the birth); the wait at the queue off - RED x3 (a birth in the courtyard); the child's place off - RED x1
(the child at her mother's place inside); everything else green in each.

* Seen while reading, not changed (beyond this package): a birth from a town's background life merged for a mother who came
  into the world meanwhile, while her body still carries the pregnancy, can be born twice (once from the event, once at
  her own look); in a hive or its pad the hold now keeps only her own pregnancy.
* `runs/wp14r3/doc_delta.md` for the I-C closer (on top of WP-14's own): the town watch row of `docs/testing.md` (three
  fragments, its time ~90 s) and `docs/npc-mind.md`'s F6 paragraph (the birth never in a hive or within 8 blocks of it);
  nothing for `docs/hollow.md` (decisions: no Hollow text refers to pregnancy or birth).
