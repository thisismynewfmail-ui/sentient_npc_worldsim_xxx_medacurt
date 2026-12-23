# Coordinator notes: WP-30 Wiring and world tests (FRAME, I-E), part one

**Binding, read first:** runs/wp30/from_coordinator_dec23.md (what the coordinator's trial of 6108e34a showed: the red suites and the empty looms to cure at the root), then last_steps.md, notes.md, from_integ.md.

## Your base is the integration preview (read this first)
`factory-next` = the trunk `factory` + the current heads of the packages still in their last checks (WP-21a, WP-22, WP-16, WP-24, WP-25, WP-26, v1img,
WP-27, WP-14's births fix). Their verifiers may still change details (small repairs on their own branches): build against
their interfaces, not against accidents of their code.
- The coordinator merges finished work into `factory-next` as it lands. Before your final acceptance runs: `git merge --no-ff factory-next` into your branch if it
  moved since (a merge, signed; never a rebase), resolve, re-run what the merge touched.
- Run owncheck with `--base factory-next`.
- A failure that comes from another package's code: prove it on factory-next itself, write it into `F/runs/<your id>/needs.md` (file, function, reproduction,
  the fix you propose) and into your report, and go on. Do not fix it in their files. (`F` = /tmp/claude-0/s/700943689241/scratchpad/factory; the package `integ` reconciles the preview's cross-package
  failures: read F/runs/integ/notes.md if it exists.)

## Your brief
WP-30, PART ONE: the wiring. You make the factory LIVE: everything built so far is called from the game. Today `HollowManager._hive_beat` still runs v1's beat for
every hive, `_found` / `_people` / `_prefill` are v1 style, no v2 hive has a ledger, so in the real game the v2 economy, logistics, growth, the Cantor v2 and the
levels/moves/bud messages are silent. Part two (a later package, `wp30b`: the castes' crews v2, the chore index, `tend`/`called`, the recovery wing, the world
tests at full size) follows WP-23 and WP-28, which are being built beside you right now: leave clean seams for it, and wire what they already
offer if `runs/wp23/interface.md` / `runs/wp28/interface.md` exist by the time you get there.

You are the one owner of `manager.py` and `hooks.py` now (nopreg has a small hunk in manager.py's restore only; wp31s one condition in `_record2` and hive_gen2's
`reserved`: look at their branches and take the same line so the merges stay clean). Files: sentient/hollow/manager.py, hooks.py, hive_gen2.py (`reserved`),
background.py (only the hand-offs below), sentient/sim/interact.py and web/js/player.js (only the hand-offs below; they have no other owner),
tests/test_hollow_factory_world.py (new), tests/test_hive_gen2.py (the reserved view).

Everything routed to you (check each off in your report, with the test that proves it):
1. `_hive_beat` dispatches on `gen`: v1 frozen verbatim as `_hive_beat_v1` (test_hive_v1_pin and the v1 recordings stay green); gen 2 -> `beat2.run`, beaten when
   `background.due(H, hive, now, last)` says so (its tiers' cadences: near / far / remote), staggered over ticks so three hives never beat in the same one.
2. `_found` v2 -> `economy.init_eco(hive, plan)`; a v2 hive of an existing save without `eco` gets one on load (its stocks from its size and doctrine, once),
   never a crash; `Devices` records of older saves topped up (st0).
3. After each v2 beat: `self.logi.beat(hive, now)` if logistics needs it there (read logistics.py: what it says about its callers), then
   `self.logi.after_beat(hive)` at once (runs/wp15/report.md: `looted_short` stays empty with the call - the world test proves it).
4. `_prefill` and `first_station`: v1 -> `kindspec.prefill_fav` / `first_station_v1` with the entry gates (behaviour unchanged); v2 -> `alloc.place_one`.
5. The messages: `levels` flows as soon as a hive has its ledger (WP-14 wired the loop; WP-25 draws it: check it end to end), `bud` through growth's `send_bud`,
   `moves` from `background.moves_msg` near a player - and one EMPTY moves list when the moves end (the client keeps walkers until then).
6. `on_block_broken`: a v2 hive's broken non-device blocks -> `growth.on_block_broken` (runs/wp16/doc_delta.md 3).
7. World unload / shutdown: `economy.forget()`, and clear background's per-hive tables (`_IOQ`, `_BUD`, `_ORD`, `LAST`); a hive caught up after a long gap goes through
   the background's own catch-up, not through thousands of beats.
8. `sm["hl"]` (the look cache the crowd draws from) written at taking, at prefill, and for the held women of an old save (runs/wp13/report.md 254, 305).
9. `strip` / `_stow` pass the person: `hoard_add(hive, items, why, owner=nid, frm=...)`; `interact.open_container` records `p.open['conn'] = conn['id']` (logistics
   honours it); a take from a hive's vault is booked with logistics at the moment it is taken (an identity thing can never be taken twice in one batch of
   messages: runs/wp15/report.md 384, 410, 423); a refresh flag so only an OPEN window refreshes.
10. `background.move` reserves the slot whose occupant has a pending move out (a chained swap: runs/wp22/repair notes) - never two women for one place.
11. The admin `power` op (G-14: the tour's dark shots) under the same rule as the other admin ops.
12. `hooks.snapshot`: `band` exists; send `tend` / `called` when the state exists (WP-23 sets it) at no cost when it does not.
13. `escaped` pops `med.band` and the old "scar" line goes (runs/wp08/report.md 'Residue').
14. A pursuer under 18 stops at a hive's pad (society.py deliver_report -> ai/actions.py Pursue: use route.py's guard from the manager's side).
15. route.py skips a dead hive (growth never lets a hive die with a woman in it): the hunk is yours if it is one condition.
16. The browser's device picking (tall and hanging devices): `web/js/player.js` `_target` calls `g.hollow.pickDevice({origin, direction}, 7)` when the block ray hits
    nothing interactive within 6 m, keeps it as `devPick`, and the use path sends `use_block` at its position (exact text: runs/wp25/report.md section 5;
    runs/wp18/doc_delta.md note 6). Node check + one browser check.
17. The levels' `belt` speed: `logistics.belt_speed(hive)`.
18. `Devices.make` / `remove` / a record replaced bump a generation counter if `economy.scope` offers to use one (runs/econz/report.md row 7) - only if it is cheap.

World test part one (`tests/test_hollow_factory_world.py`, heavy lane, <= 5 min): a small and a large v2 hive with the 14 v1 kinds live, founded through the real
path in a headless world, 2 game days at 40x with a player moving over the decks: the ledger settles (stocks inside their bands, no line dead without
its fallback), the messages arrive (levels, bud, moves, plan), a growth completes in an alcove, watched and unwatched twins of a hive agree (staffing within
10 %, stocks within 15 %), beats inside B6's budget (near <= 8 ms max with three v2 hives close together, far <= 12 ms; measured in CPU time), a save and
reload in the middle, `errors._seen` empty, nobody dead, no hard mark held. Then play it: found one through the F6 path on the real server
(`tests/smoke_server.py` shows how), fly over it, open panels, break a wall, loot a vault, leave for a day and come back.
If the live v2 economy misbehaves in a real world (it has never run there before!), find out why: that is the point of this package. Small wrong numbers in
economy.py / cantor.py / logistics.py go to the owner through needs.md with your measurement; a wiring fault is yours.

## Common
 Known reds that are NOT yours (compare with the factory tip at your base before reporting a failure): test_hollow_aliens.py seed 777 sections 2 and 5 and seed 4242 section 8 with some hash seeds (WP-23; 777 section 2, the Keeper's order, tipped by the coordinator's every-kind-in-every-hive decision - runs/wp14/report.md section 1), test_hollow_captive_mind.py's 30 s mode check (WP-24); test_hollow_plan_msg.py's sec_place stamp-queue check (intermittent, under re-verification); test_display_stand.py's guard and wall checks under load (seen on the base too; its browser half crashes in this container for lack of memory on every tree); test_hollow_capsule_place.py (main's own test: fails on main itself). Other packages build in parallel on their own branches: edit only your files. Containers here restart (the disk survives): commit each working step at once (signed), keep runs/%(id)s/report.md current as you go. Heavy world suites through hrun heavy (two lanes, machine-wide) and browser runs one at a time under the browser lock (software WebGL here is slow and memory-hungry); never run more than one heavy suite at a time yourself. Emergence matters (the owner: 'ALL BEHAVIORS MUST BE EMERGENT AND ALL FINE-TUNED TO BE PERFECTLY ORGANIC AND EMERGENT AND DYNAMIC AND SYNERGISTIC ... SENTIENT MEANS SENTIENT'): causes visible and chained, nothing scripted, teleported or faked. Content boundaries (decisions.md) override everything.
