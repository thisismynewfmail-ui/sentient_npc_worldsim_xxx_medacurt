# WP-30 part one: working notes (checklist; the shared task list is the coordinator's)
Base: factory-next f43b66c (Dec 23); merged 4bf2378 (wp31s stubs) at 6725e32. Worktree .claude/worktrees/fp-wp30, branch fp/wp30.

## Checklist
- [x] coordinator_notes.md, plan 0-0.4 / 4 / 5 / 9 / App A,C / WP-30, decisions.md
- [x] (code) reports: wp15, wp16, wp17, wp21a, wp22, wp25, wp13, wp14, wp05/econz, wp18, wp08, wp24
- [x] (code) code: manager, hooks, beat2, background, economy, logistics, growth, cantor, alloc, devices, hive_gen2, found, route, interact, society, actions, player.js
- [ ] neighbours' hunks: nopreg (manager restore), wp31s (_record2, reserved)
## Routed items (1-18)
- [x] (code) 1 _hive_beat dispatch, v1 frozen; due(), staggered
- [x] (code) 2 _found v2 -> init_eco; load tops up; Devices st0 top-up
- [x] (code) 3 logi.beat / after_beat
- [x] (code) 4 _prefill / first_station: v1 kindspec.prefill_fav + first_station_v1; v2 alloc.place_one
- [x] 5 messages levels / bud / moves (one empty list at the end): U7; the world half's told counts
- [x] (code) 6 on_block_broken -> growth.on_block_broken
- [x] (code) 7 unload/shutdown: economy.forget(), background tables
- [x] (code) 8 sm["hl"] at taking / prefill / old save
- [x] (code) 9 strip/_stow owner; open['conn']; vault takes booked at once; refresh flag
- [x] (code) 10 background.move chained swap
- [x] (code) 11 admin power op
- [x] (code) 12 hooks.snapshot tend / called / band
- [x] 13 escaped pops med.band; the scar line goes: U5
- [x] 14 a pursuer under 18 stops at the pad: U9
- [x] (code) 15 route.py skips a dead hive
- [x] (code, Node check U12) 16 browser pickDevice - one browser check left
- [x] 17 belt speed: U7 (levels carry logistics.belt_speed)
- [x] 18 Devices generation counter: NOT worth it (scope_probe.py, 120..: large hive, 133 devices, 41 women: 0.28 reads outside a scope a tick, 0.015 ms of a tick of 22.9 ms; none of them in the device round)
- [ ] world test part one; test_hive_gen2 reserved view
- [ ] play it on the real server
- [ ] acceptance, owncheck, report.md, doc_delta.md, builder_report.json
