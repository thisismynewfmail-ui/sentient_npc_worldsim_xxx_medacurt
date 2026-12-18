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
  of inside a hive (covers the Follow action's own catch-up, journeys and fast travel's companions).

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
