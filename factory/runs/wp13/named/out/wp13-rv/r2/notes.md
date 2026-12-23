# WP-13 re-verify, round 2 (rv2; Dec 23) - my own notes
(the previous re-verifier's notes: ../notes.md, its draft: runs/wp13/postverdict.md; stopped by the usage limit)
Worktree: .claude/worktrees/rv-wp13 (detached at factory 3756b6c). Probes: out/wp13-rv/r2/. Logs: runs/wp13-rv/logs/.
## Checklist
- [x] focus.md, plan 0-0.4/4/5, WP-13/WP-20, decisions.md, verdict, repair report, builder report, previous notes read
- [ ] read every repair commit in full + merge
- [ ] rerun first verifier's probes and repairer's proofs
- [ ] attack: F1 looks, F2 first touch, F3 rules proved
- [ ] focus 1 save migrates; junk/partial records
- [ ] focus 2 every freeing path
- [ ] focus 3 wheel walkers vs client
- [ ] focus 4 tile v2 / deck power / consoles
- [ ] focus 5 registry + cantor v1
- [ ] confirm previous findings A (junk consoles / body frame crash) and B (slot index unproved)
- [ ] acceptance suites (wp13-rv)
- [ ] postverdict.md + postverdict.json, remove worktree
## Observations (08:55 UTC)
- trunk = 3756b6c, the SAME commit the previous re-verifier examined (its findings A, B stand to be confirmed by my own runs)
- package files after the merge changed only by 5ae8ec6 (registry: R-11 prefill compare without band/mark + banded check) and the mainline merge c17a569 (devices.place_from_capsule)
- 4 repair commits read whole: gpgsig + both attribution lines OK
- N1 (repair regression, test): 2aecf38 inserted gallery_rested BETWEEN "@guarded" and "def r1_r2_r10": gallery_rested is guarded twice, r1_r2_r10 lost its guard (tests/test_hollow_registry.py:838-878) -> an exception in R-1/R-2/R-10 now aborts the whole suite (R-11, accessors, strings... never run; hrun prints fails=0, rc=1). To prove by mutation.
- N2 (flake): test_hollow_registry on my first run at load ~5: rc=1, 2 fails, both wall-clock checks (R-11 < 1.5 s: 2.94; suite < 3 s: 5.38). Condition: CPU contention. Reproduce at rest vs under load, CPU time vs wall.
- chains running: r2/chain_heavy.out, r2/chain_light.out
## Evidence so far (09:00 UTC)
- light chain (load 14, after a container restart): registry rc=1 (2 wall-clock checks), economy rc=1 (its "< 3 s"), panel_math rc=1 ("< 5 s"), factory_client rc=1 (frame() ms), background rc=1 ("< 20 s": 53 s), cantor2 rc=1 (A12 ms x2, "< 3 s"); every other light suite rc=0. ALL red checks are wall-clock; no functional check red. Rerun when the load falls / timed lane.
- heavy so far: saves rc=0 (44 s), body_devices rc=0 (129 s), work_devices rc=0 (84 s)
- probes on trunk: p1 GHOSTS [], p6 look written, pc 70/0 bad, p2 0 BAD, p7 rc0, pd rc0, pe rc0
- N1 PROVED: attack/lost_guard.py (a row without its class, KINDS.pop("nexus")): trunk: main() CRASHED KeyError, 11 of 16 sections run, no summary line (log 085849_24149_lost_guard.log); at 1f1b076 (export r2/pre): all 15 sections run, "FAIL r1_r2_r10 ran (KeyError)", main() returned 1 (log 085913_25020_lost_guard.log)
- finding A's two breaks reproduced at unit level by my own fuzz (attack/fz_records.py): consoles=5 -> TypeError in _consoles; body [['x',0,0,0]] -> TypeError in geometry (join). Fuzz running on trunk and base: fz_trunk.json / fz_base.json
- N3 NEW (focus 3), attack/wheel_client.py (the browser's REAL hub + DeviceVisuals + Standins in Node, 68 dynamo records of v1 and v2 blueprints, all turns; log 090205_1191_wheel_client.log):
  * tile with g (Devices.state): every seat (figure and DeviceVisuals.seatOf) where the server holds the walker: 204/204, 0 off.
  * tile as sent TODAY (Devices.tile -> chunk.hdev_tile: TILE_V2 False, no g): places 0 and 2 of EVERY wheel drawn 1.9 m off, at the other end of the axle: 136 of 204 off.
  * cause: standins.js _seatOf order = tile g.sc -> KIND.seats -> V1_STANDINS.seat; WP-18's KIND.dynamo.seats [[-0.9,-3,0,0],[0..],[0.9..]] (devices.js) = the server's FALLBACK body_at (no walk cells), which no real blueprint uses; WP-19's repaired V1_STANDINS.dynamo.seat (walker cells) is shadowed. test_hollow_factory_client's server_geometry() makes the dynamo's sc from body_at WITHOUT walk cells, so it "agrees"; test_hollow_standins tests standinSpec('dynamo', null), never the hub's real def.
  * the previous re-verifier's sentence "the browser draws the wheel's stand-ins at its own seat table (which matches the server)" is therefore wrong: do not carry it over.
  * the other 9 v1 holding kinds: 216/216 both wires.
- 09:06 the WP-18 re-verifier proved N3 too (runs/wp18/rv/notes.md, own harness): same numbers (68 dynamos, slots 0 and 2 1.90 m off without g, 0 with g). WP-19's report asked for it ("Residue for other packages") and the coordinator's WP-18 focus (1) orders the fix there. So for me: a finding with the owner named (devices.js = WP-18's file; server_geometry() in test_hollow_factory_client.py), plus dev_basic's fallback (WP-13's file) that misled both suites.
- mut_rv rerun without the wall-clock checks = attack/mut_rv2.py (running, id brw8ddp9n); own additions MY1..MY6 (MY1 = body frame skip unproved: MISSED).
- chain_probes finished: mut_r11 5/5 caught for functional reasons; mut_band 2/2.
- 09:10 FUZZ done (attack/fz_records.py, 26,040 cases a tree: 38 device keys + 16 hive keys + 12 ahold keys + 6 index keys x 21 junk values x 15 ops; fz_diff.out). Raises on the trunk where the base (76526d4) does not (apart from WP-17's cursor, new):
    hive.consoles = 5 / -1 / True / 2.5 / nan -> index_hive (TypeError in _consoles) = the load
    dev.body = a number / True, or a frame with a non-number ([["x",0,0,0]]) -> join, chunk hook, push (TypeError in geometry); release reports it
    dev.occ with an id that is a list or dict -> state(): idx.get(nid) TypeError (join, chunk, push)
    dev.a = [1.5,2.5,'z'] / a list of lists -> geometry (chunk, push)
  185 cases raise at the base only (the trunk is better there), 716 raise in both (v1's own).
- 09:11 mut_rv2 (wall-clock checks left out): see the *_mut_rv2.log: MX1-MX7, MX12 MISSED again (finding B holds); caught MX8-11, MX13, MY4; own additions MISSED: MY1 (a short/None body frame skipped), MY2 (the re-occupation's push), MY3 (a saved g that is no dict), MY5 (a console of a device that is not the hive's).
- registry timing (attack/clock.py, log 090826_22896): the same work at load 17: CPU 2.2-3.5 s / wall 6.7-12.4 s for the suite, R-11 CPU 1.4-1.9 / wall 3.9-6.2: contention, no functional red.
- holds rc=0 304 s (090235_2572); safety rc=0 284 s (085751_22295). test_hollow started 09:09:21.
- r2/ho = the trunk with the chunk hand-off applied (scratch): chain_ho.out.
- 09:14 PARTIAL records (attack/fz_partial.py: 33 records - the M0 hive's kinds and today's v1 ones - every key missing, every list cut/grown/first entry None; 9,289 cases): on the trunk only a, id and kind missing raise (as at the base) and a body frame whose first number is None (new: geometry). Logs 091035_744 / 091212_8120.
- sc_shift.py: a body frame None or short is SKIPPED by geometry: the wheel's g.sc then has 2 entries for 3 places, place 0's seat = place 1's cell, ax moves 0.5 m.
- HAND-OFF applied in a scratch copy (r2/ho = trunk + handoff_chunk_hdev_tile.patch + TILE_V2 True): wheel_client: 0 of 204 seats off also with "today's" tile (log 090811_21753) -> landing the hand-off cures N3 on the wire; test_hollow_framework2 goes RED on it (091158_6999: its check "until chunk.hdev_tile copies lk and g..." asserts not D.TILE_V2) -> the hand-off commit must turn that check; devices, safety --unit, standins green.
- 09:20 r11_many: 60 more seeds (12+2 fixture hives each, 889 orders, 2,690 moves): 0 differences to the frozen v1 (log 090632_13986).
- deck_power2: 12 real v2 plans x 4 turns: 8,964 devices' pw == their deck's bank (surface = deck 1), 888 consoles found by their cell (88 buds' consoles name no device until grown), junk/partial eco never breaks a tile: 21,208 checks 0 bad (log 091615_1061).
- hand-off copy (r2/ho) suites: framework2 1 red (the TILE_V2 check), devices/safety --unit/standins/words green; factory_client and panel red only on wall-clock checks (0.21 ms, 0.44 ms at load 20).
- SEAM (manager.py, WP-14's): _restore_step heals a far hive's missing consoles (_heal2) AFTER restore() ran index_hive and never indexes again; grow_device indexes before adding the bud's consoles. attack/grow_console.py: far hive healed 22 consoles, indexed 0.
- 09:28 test_hollow rc=0, ALL OK (105 checks, 1,123 s at load 20+; 090921_27641). aliens started 09:28:04; chain_heavy2 (b7jrr430h) follows: pa_roundtrip, pb_junk_load (trunk + base), registry x3 timed, economy, panel_math, factory_client, background, cantor2 timed.
- A's reach, new (attack/junk_release.py, trunk vs base): a device with a junk/partial body frame - the player frees the woman in it: at the base she is set down, taken.stage loose; on the trunk release() dies in _let_go's push: occ freed, ahold gone, but she is NOT set down (moved 0 m) and stays taken.stage "held", placed None.
- N1 blame: 2aecf38 lines 839-876 inserted between 74362b6e's @guarded and def r1_r2_r10; AST: gallery_rested [guarded, guarded], r1_r2_r10 []: the only section of 15 without it.
- grow_console.py: a grown device's console (throatway buds, block registered in memory) is not found by Devices.at until the next index_hive (manager.grow_device indexes first).
- 09:49 test_hollow_aliens rc=0, 0 fails, 1,243 s (092804_8607). All seven world suites green on the trunk (my runs): saves, body_devices, work_devices, safety, holds, test_hollow, aliens.
- framework2 on 12 seeds x 12 hash seeds: 86 checks each, 0 fails (093005_19564).
- wheel_client with KIND.dynamo.seats = [[1,-3,0,0],[0,-3,0,0],[-1,-3,0,0]] in a scratch copy: 0 of 204 off without g (093226_32421).
- owncheck rerun: 76526d4..2aecf38 CLEAN (60), 1f1b076..2aecf38 CLEAN (4); 4/4 repair commits signed + attributed; factory still 3756b6c.
- 10:17 chain_heavy2 stopped by me while it queued (27 min for a heavy lane); split: chain_h.sh (heavy: pa_roundtrip, pb_junk_load trunk, base, saves in r2/ho) and chain_t.sh (timed: registry x3, economy, panel_math, factory_client, background, cantor2). Outputs chain_h.out / chain_t.out.
- draft: r2/postverdict_draft.md (placeholders JUNK_TRUNK, JUNK_BASE, ROUNDTRIP, SUITES_TABLE, TIMING_NOTE).
- 10:23 timed lanes (load 36-42 on 4 cores, chain_t.out): registry x3 rc=1 only on its two wall-clock checks (R-11 5.4/8.5/6.8 s against 1.5; suite 12.0/16.8/14.1 against 3); economy, panel_math, factory_client, background, cantor2 red only on time budgets (some on CPU time too: contention costs 40 %). No functional check red in any of my runs. The same commit at rest on Dec 19 (previous re-verifier): all rc 0 (registry 2.3 s).
- 10:59 pa_roundtrip done on the trunk (101626_12608: 0 differences before first tick on loads 2 and 3, 16/16, nobody let go). pb_junk_load queued since 10:27 (102746_15940); if it does not come: earlier logs at the same commit 122235_13479 (trunk) and 123200_17427 (base).
- WP-18's post-verdict (runs/wp18/postverdict.json) has the wheel finding with its own tested patch rv/fix/2_wheel_seats.patch: count once, point to it.
- factory-next 1418ad4 (export next/): findings 1 and 3 still stand there (junk_release, sc_shift, consoles probe run on it); finding 4 is mended there by 3da8272 (WP-31 put @guarded back over r1_r2_r10; gallery_rested is still guarded twice, harmless).  chunk.py copies lk on no branch; TILE_V2 False on all.
- NOW: trying the repair of finding 1 (and the looks test of finding 3) in a scratch copy r2/fixtry/ (nothing in the repo).
- 11:03 CORRECTION to finding 1: (c) "an occ entry that is a list or dict makes state() raise" is no regression of a load: attack/occ_heal.py: _heal (end of every load) raises on it at the BASE too (manager.py held[nid]), so v1 never got such a save through.  Move it from the finding to the notes.
- 11:05 stopped my own chain bt3jjldp2 (junk loads still queued) and queued chain_one.sh as ONE heavy run (junk loads on trunk, base, fixtry; saves suite on fixtry and ho) -> chain_one.out.  fixtry/ = 3756b6c + proposed repair of finding 1 (devices.py: _is_num, _frame, _consoles, geometry, state): junk_release, sc_shift, consoles probe all clean on it.
- 11:25 chain_one.sh done (110129_6143, one heavy lane): TRUNK consoles=5 LOAD FAILED 'int' object is not iterable; body junk: join sent 14, TypeError in geometry x4; BASE both load, nothing reported; PROPOSED REPAIR (fixtry) all three load, 41/50 sent, nothing reported; saves suite on fixtry rc 0. ("join sent 0" in the trunk's control and two base runs = chunks not in yet at load 45; the earlier logs have 41 there.)
- NEW: the hand-off patch turns TWO checks of this package's suites red, not one: framework2:156 (not D.TILE_V2) and saves:157-158 (the tile's key set): 110129_6143 last part.
- framework2 (110129_6246) and devices (110833_6244) green on fixtry.
- 11:38 proposals written (NOT applied anywhere but in the scratch copy fixtry/): fix/1_junk_records.patch (devices.py), fix/3_tests_framework2.patch (looks_places + junk_records), fix/4_registry_guard.patch, fix/all.patch: applies to 3756b6c; 1 and 3 apply to factory-next 1418ad4 with offsets, 4 is already there (3da8272).  The proposed tests on the trunk's code (fixred/): 4 red (consoles, frames, join, rescue).  mut_rv3 (the 9 missed mutations + 5 halves of the repair) queued in the light lane; chain_fixt.sh (10 seeds) next.
- CORRECTION: factory-next mends finding 4 wholly (one guard each).
- 11:42 fp/wp18-r2 at da18336 (WP-18's post-merge fixer; seats fixed in 08f028a): my wheel_client.py there: today's tile 0 of 204 off, with g 0 of 204, other kinds 0 of 216.  Finding 2 is wrong on the trunk, mended on that branch, not merged yet.
- fix/2_handoff_whole.patch = the hand-off + TILE_V2 True + the two checks it turns red (framework2:156, saves:157); framework2 green on it; saves queued (chain_ho2.out).
- 11:59 saves suite green on the whole hand-off (113853_20601).  postverdict_final.md written, open: FZFIX, MUTRV3, SEEDS (light runs still queued: mut_rv3 112702_13230, chain_fixt 113805_2884, fz_fix).  Then: json, copy both to runs/wp13/, delete base pre ho next fixtry fixred wp18r2, remove worktree rv-wp13, StructuredOutput.
- 12:12 fuzz sentence corrected (v: v1's own tile raises too; a, id, list in occ: load ends in both).  Safe versions of postverdict.md/.json are in runs/wp13/.  Waiting: chain_fix_all.sh (heavy, 120716_9443).
- 12:19 mut_rv3 run directly (2.2 s of CPU): 14 of 14 caught by the proposed tests (the nine the trunk's suites miss + five halves of the repair); the old looks section 0 red for each.  lp_seeds: looks_places green on 40 seeds.
