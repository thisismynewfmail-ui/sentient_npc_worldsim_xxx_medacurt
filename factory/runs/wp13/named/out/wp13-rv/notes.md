# WP-13 re-verify notes (rv)
Started 2026-12-19. Output dir: /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv
Findings to check: F1 (ghost look on freed place), F2 (held woman no look until moved), F3 (wired rules not proved: MB1,4,6,7,9 + saves by-construction)
Repair commits: c9944fa e835158 88ba693 2aecf38 (on fp/wp13); merge f5c259a into factory
## Progress
- [ ] read plan/decisions/package section
- [ ] worktree rv-wp13 created
- [x] worktree /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13 at factory 3756b6c (detached)
- post-merge edits to wp13 files: 5ae8ec6 (coordinator integration: R-11 prefill compare w/o band/mark + banded check; standins stand-in make()), d978d2d/c17a569 (mainline: Devices.place_from_capsule -> put)
## Code read (trunk 3756b6c)
- repair c9944fa: _leftovers clears look if occ[slot] None or ==nid; state() publishes lk only where occ set, clears ghost on free place (mutates record); _update_held first-touch writes live look (if differs) + touch
- callers of _leftovers: devices put_record move, _let_go, release_record, work(); manager._heal (413); background.work_one (388) - all free occ first
- occ writes outside _leftovers: manager.activate (1704) re-fills occ for held woman (no look; first touch writes it); _act_kept fallback (2780) bare None after release()
- TILE_V2 False on trunk; chunk.hdev_tile has fixed fields; hand-off patch NOT applied -> browser never receives lk/g (chunk payloads, hdev_state push, send_states all go via tile()/hdev_tile). Devices.state only called by tile().
- client devices.js _fromTile: dev.lk=t.lk or NONE; dev.g=t.g or G0; _place uses g.ax minus K.origin; seatOf uses g.sc else K.seats. standins: g.sc else kind seats else v1 body_at
- Dynamo: make() uses walk cells (moved by _spec_v2 cell()) -> body; Dynamo.body_at uses dev.walk else fallback (-0.9,0,0.9) along DIRS[(f+1)&3], y-3
## Results so far (trunk 3756b6c)
- owncheck 76526d4..2aecf38 CLEAN 60 files; repair range 1f1b076..2aecf38 CLEAN 4 files (devices.py, framework2, registry, saves); 4 repair commits signed + attribution
- p1_ghost_look trunk: GHOSTS [] (a_heal, a2_heal_gone, b_bare, c_background_work_one, d_devices_work all clean)
- p6_inworld_look trunk: look written at first touch (NO LOOK False)
- registry rc0 (2.3s), framework2 rc0 (1.2s; background-cursor check ACTIVE), saves heavy rc0 17 checks 10.3s
- pd_walkers: 68 dynamo records (v1 hive_gen s/m/l x harvest/labor, v2 deck3 s/m/l x 2, rot0-3, facings 0-3), 204 slots: body/g.sc == walk cells, live put on same cell, fallback never used; M0 save dynamo g.sc names its walk cells, g.ax [0,-3,0] == client K.origin [0,-3,0]. Pre-existing (v1, unchanged): fallback order mirrored vs walk (slot0 at +0.9 along DIRS[f+3]) and +-0.9 vs +-1; client standins seat uses walk order.
- Browser receives NO lk/g today: TILE_V2 False, chunk.hdev_tile fixed fields, hand-off patch not applied; Devices.state only via tile(). pw (deck bank) IS in chunk fields -> live.
- consoles: Devices.at resolves by_console/hpart, but interact.use_block routes only 'hollow_device'-tagged blocks -> no client path to console cells yet (WP-21 residue, not this pkg's file)
- JUNK unit probe (pb_junk_unit): trunk vs base 76526d4:
  * body entry ["x",0,0,0]: trunk tile()/state() RAISE in geometry (devices.py:1418) -> push/release/send_states abort; base OK  => REGRESSION (new)
  * hive consoles=5/True: trunk index_hive RAISE in _consoles (devices.py:1244); index_hive unguarded in manager.restore -> load fails? base OK => REGRESSION (new) [verify w/ full load pb_junk_load.py]
  * a floats, ah.last None, ah.slot str: raise at both (pre-existing)
  * looks/g/proc/p/locks/sab/st/sc/walk junk: all OK
- mutations on trunk: mut_repair 13/13 CAUGHT; mut_v3 3/3; builder mut_fw2 11/11 (+ known TypeError artifact), mut_r11 5/5
- MY mutations mut_rv.py: MISSED MX1 (_leftovers clears slot 0), MX2 (state cache fill from occ[0]), MX3 (no push at first touch), MX4 (first touch writes slot 0), MX5 (put writes slot 0), MX6 (put_record writes slot 0), MX7 (_look_slot never grows short list), MX12 (no _leftovers in _let_go: masked by state() clearing on push); CAUGHT MX8 bg, MX9 heal, MX10 local walk, MX11 dynamo fallback, MX13 release_record
  => looks tested only on 1-place devices (berth/frame). Behaviour itself correct: pc_multislot.py 70 checks 0 bad (dynamo 3 places + 6-place stand-in; put/put_record/transfer/release/release_record/heal/work/bg/bare/move/first touch/cache fill)
- registry seeds 1,5,7,99,31337,424242,8 all 0 fails; p2_v1_parity 55 ok 0 BAD; p7 look rng never moves global; p4 v1 records 1400 identical base vs trunk (records+tiles)
- light suites all rc0: captive_mind --no-world, devices(Node), safety --unit, work_devices --unit, panel --unit, economy, lines, words, hive_v1_pin, people --no-browser, panel_math, standins, factory_client, background, cantor2, logistics
- pe_tile_client: 2940 device tiles (v2 s/m/l x harvest/choir x rot0-3 + v1 large x4) JSON-clean, g.sc/ax client shapes OK, lk grammar OK, pw in [0,1]; hand-off hdev_tile copy == push tile; patch applies cleanly (git apply --check)
- heavy chain started (bg biohvzzpb): waits pa_roundtrip, then pb_junk_load, test_hollow, safety, body, work, holds, aliens -> out/wp13-rv/chain_heavy.out
- 12:10 killed my own stuck pa_roundtrip/chain (waiting lane 23 behind wp27 tour); restarted chain_heavy.sh with waitlane (bg bbhju3ibt): pa_roundtrip, pb_junk_load, test_hollow, safety, body, work, holds, aliens
- pd_walkers extended: client V1_STANDINS.dynamo.seat == server body for all 204 slots (all facings)
- mut_band (coordinator's 5ae8ec6 R-11 change): never-banded and banded+marked both CAUGHT -> not a weakening
- merge f5c259a tree == git merge-tree(ad2652b, 2aecf38): clean auto-merge, no manual resolution
- repair diff strings: only test text ("dead woman", "spread" var) - no boundary issue; words suite rc0
- latent seam (note only): manager.grow_device (WP-14) calls devices.index_hive BEFORE adding the grown device's consoles -> by_console stale till reload; today unreachable (only live v1 kinds grow; consoles only on factory kinds: lung, shelfward, carillon, inmost, throatway, censer)
- consoles: client use path routes only hollow_device-tagged blocks -> console cells never reach open_panel yet (WP-21 residue)
## Draft verdict (pending heavy): F1 fixed root; F2 fixed in world (out-of-world hand-off ok); F3 listed rules proved BUT new minor: looks slot index unproved on multi-place devices (MX1/2/4/5/6); new bug/minor: junk records (body entry -> tile raise; consoles junk -> index_hive raise, load fails?) pending full load
## Heavy results
- pa_roundtrip (12:22, 16 s): S1 16/16 held in world with look (live==look), no ghosts; disk after save1: occ/looks/end_t persisted, no runtime keys, v2 keys saved [looks, proc]; hl on disk 16/16; load2-before-tick 0 diffs (place, look, lk, hl, end_t, crown, med, body vitals); load2 after 10 s only drift (device procedures running); session2 no ghosts, nobody let go; load3-before-tick 0 diffs; errors {} => focus 1 round trip OK
- pb_junk_load trunk (12:22, 36 s): control: load ok, join 41/50 hdev_state, 16 held, errors {}; v2junk: same as control (looks/g/proc/p/locks/sab/hl junk tolerated); body junk (h1:frame:2 body[0]=["x",0,0,0]): load ok BUT join sent 14/50 (send_states aborted at the junk device), 4x TypeError devices.py:1418 geometry; consoles=5: LOAD FAILED 'int' object is not iterable (devices.py:1244 _consoles via index_hive in manager.restore)
- queued base run pb_junk_load_base.py (control body consoles) at 76526d4 after the chain (bg b36zbyouf)
- test_hollow rc0 153s (ALL OK 149s); safety rc0 63s; body_devices rc0 30s
- postverdict.md drafted at runs/wp13/postverdict.md (placeholders BASE_FULL_LOAD, SUITES_TABLE)
- work_devices rc0 21s; holds rc0 51s; aliens rc1 206s 4 fails: s2 cradle order x3 (Keeper leads to h2:memory:1) + s8 "held again (loose)" -> known residual class; chain_aliens.sh (bg b2pjapkqj) runs trunk vs base at PYTHONHASHSEED 0,1,2 -> out/wp13-rv/chain_aliens.out
- pb_junk_load_base (base 76526d4, trunk's fixture): control/body/consoles ALL "load ok; join 41/50; reported {}" => trunk's body (14/50 + TypeErrors) and consoles (LOAD FAILED) are REGRESSIONS of WP-20
- aliens trunk PYTHONHASHSEED=0: rc1, 1 fail "a Keeper fed the pen" (keeper n990 hollow_feed pen:1 not done in time) - the builder saw this one at hash 2 on fp/wp13 too
- aliens BASE 76526d4 PYTHONHASHSEED=0: rc1, 4 fails = s2 cradle order x3 + s8 held again (identical to my trunk random-hash run) => pre-existing at base
- aliens trunk PYTHONHASHSEED=1: rc0, 0 fails (138 s)
- aliens BASE seed1: rc1 7 fails (s2 cradle x3, s3 screech/fight/strike x3, s10 pen fed); TRUNK seed2: rc1 7 fails (s2 cradle x3, s8 Mask lure x4: Mask mingling, never leads her out)
