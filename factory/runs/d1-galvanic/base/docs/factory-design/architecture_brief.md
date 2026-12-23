# Architecture brief: the Hollow's underground as a vast multi-deck factory (30+ new device kinds)

Repository `/home/user/sentient_npc_worldsim_xxx_medacurt`, branch `claude/bold-tesla-5qkxg2` at `6405742` (read only; the
working tree was clean when this was written). Every `file:line` is at that commit; paths are relative to the repository.

This brief merges six maps in this folder. Wherever they disagreed, and for every high-stakes claim used here, the code was
read again; those points are marked **(verified)** and listed in section 7.1 and appendix A. For depth, go to the map:

| map | open it for |
|---|---|
| `map_layout.md` | hive_gen internals (carve, lining, build order), the current layout piece by piece, slot tables, light/spawn, nav rules, the walk proofs, the stamp pipeline, siting, scaling recipes (stair run, catwalk, room, pen) |
| `map_framework.md` | the `Kind` contract and every hook, occupancy and the three mirrored records, the tick path, power, the panel protocol, tiles, persistence, body/`med` tables, the 14 kinds one by one, the "Ichor Still" server example (24/24 checks on a scratch copy) |
| `map_client.md` | devices.js internals, materials and shaders, the `KIND` contract, the held person's poses joint by joint, ropes, the panel, fx/audio, textures, client cost, the "Spine Harp" client example (run in Node: 5 draws) |
| `map_minds.md` | the Cantor, the castes, orders, polled service, the captive mind's formulas, events, will channels, lines, interactions, the minds' side of the Ichor Still, a per-kind mind-contract proposal |
| `map_tests.md` | every suite and its run time, the stand-in patterns, the world pattern, the Node harnesses, the walk proofs, galleries and tour, the 16 doc places, the "Lacrimal Still" test example, flaky checks |
| `map_economy.md` | every hive field (writers, readers), the beat, the economy ledger and loops, measured budgets (server, network, client), the content boundaries as code, recipes |

Conventions: `H` = `HollowManager` (`session.hollow`); `hive`, `dev` = records; `k` = the `Kind` singleton; `n` = an NPC in
the world, `sm` = its index mirror (`npcs.index[nid]`) out of it; `ah` = `n.d["ahold"]`; `rt` = `n.ahold_rt`; `cm` =
`n.hollow_cm`. Time: `dt` = real seconds; `dtc`/`now` = clock seconds; `GAME_HOUR` = 50 and `GAME_DAY` = 1200 clock s
(`sentient/life/memory.py:47-48`). "In the world" = a live NPC (`npcs.active`); "out of the world" = record + index only.

---------------------------------------------------------------------------------------------------------------------

## 0. The ten things that will cause mistakes

1. **Old saves.** The blueprint is never saved: every load rebuilds it from `(seed, doctrine, size)` (`manager._plan`
   `manager.py:285-291`, `_republish` `:293-297`, called by `restore` `:209-233`) **(verified)** and re-stamps it onto every
   untouched chunk, while the hive record (devices, pens, anchors, bounds) and touched chunks keep the old layout. Any
   change to `build_hive`'s output gives old hives a hybrid. Freeze today's generator as v1 and dispatch on a new
   `hive["gen"]` (missing = 1).
2. **Hive chunks are saved almost at once and never re-stamped.** `Devices.push` calls `World.update_tile`, which sets
   `c.touched = True` (`sentient/sim/world.py:270-287`) **(verified)**; `Devices._on_chunk` pushes every device whose stored
   tile has another `v` or `occ` (`devices.py:413-425`) **(verified)** - every occupied one; NPCs opening seal-doors make
   tracked `World.set` edits (`sim/world.py:302-324`). A stamp mistake that ships is frozen into players' saves.
3. **The panel has no allow-list.** `Devices.on_message` sends any action string except `"free"` to `Kind.act`
   (`devices.py:1157-1168`) **(verified)**; a missing `slot` becomes 0. Each kind's `act()` is the only thing that
   keeps a harmful verb from the player.
4. **"No device kills" is not a framework rule.** `_body` turns a body `death` event into `npcs._death`
   (`devices.py:958-961`) **(verified)**. `fed = False` kinds (loom, dynamo: `dev_basic.py:85`, `:151`) are never fed
   while held - the crown's step returns while she is in a device (`holds.py:1893-1894`) **(verified)** - and only the
   Cantor's strain rotation (which needs a free cradle or berth) ends the shift.
5. **Runtime routing knows two levels and one ramp.** `HollowAction._ramp_legs` (`alien_actions.py:874-895`: "deep" = below
   `hive.y - 4` *and* inside the bounds + 2) **(verified)**; captives, crowns and rescuers use plain `go()` with fixed
   budgets (6000, 4000, 2000, 900, 700, 500, 300 nodes); the world spends 500 path nodes a tick for everyone
   (`npcs.PATH_BUDGET`, `sentient/sim/npcs.py:71`) **(verified)**; gate -> cradle already costs 10,460 nodes today.
6. **The blueprint test pins today's shape** - every `hdev_*` kind built in every one of 30 hives
   (`tests/test_hive_gen.py:295-296`) and reachable cells only at `y in (1, -14)` (`:477`) **(both verified)**, plus `w == 60`,
   `BOX = (-10, 69)`, two spawn levels, a fixed light box (full list in 4.2, row T).
7. **The world is 128 high.** Sited floors are at world y >= 51 (`site.py:115` rejects `lo <= 50`) **(verified)**; cave
   cells at y <= 9 are lava (`world/terrain2.py:359-360`); the stamp silently drops cells outside 0..127. Keep every
   blueprint cell at world >= 12, i.e. local >= -39.
8. **Only 88 people live at once** (`MAX_ACTIVE` 48 + `HIVE_EXTRA` 40), nearest first by **horizontal** distance within 72
   (`manager.py:1134-1157`) **(verified)**. The rest are records: no mind, no events, no lines, and the browser draws
   their device empty (it animates only occupants present in the snapshot, which carries people within 72 m in 3D,
   `sim/npcs.py:5636-5637` **(verified)**).
9. **The word scan.** Every string literal in `sentient/hollow/*.py` is scanned for `sex, sexual, naked, nude, nudity, breast,
   nipple, genital, erotic, aroused, arousal, orgasm, lust, seduc, undress, strip her, lewd, fondl, grope, rape, molest,
   intercourse, breed, pregnan, womb, ovar, fertil, lingerie, panties, thong` (`tests/test_hollow.py:43-45`) **(verified)**;
   lines also ban `thigh(s), buttock(s), bosom, groin`, "girl/lass/maiden" (`tests/test_hollow_lines.py:87-91`). A "human
   farm" theme must never reach for reproductive vocabulary - in names, labels, `describe`, lines, logs or client text.
10. **Running Python writes into the repo.** 148 `.pyc` files are tracked **(verified)**: always
    `PYTHONDONTWRITEBYTECODE=1 python3 -B` (`python3 -I` ignores the variable - two map runs had to restore files).
    `tools/hollow_tour.mjs`, `tools/hollow_ui_shots.mjs`, `tools/shots.mjs` and `tools/dump_registry.py` default their output
    into the repo: always pass `--data/--out`/a path.

---------------------------------------------------------------------------------------------------------------------

## 1. The system in one page

```
FOUND (once, game thread)                                     LOAD (every session)
manager._found (manager.py:343-445)                           manager.restore (:209-249)
  site.choose_site -> {x, z, y, rot}  (or the F6 "at" path)     per hive: _plan -> build_hive(seed, doctrine, size)
  plan = build_hive(seed, doctrine, size) (hive_gen.py:772)     _republish -> compile_hive -> Stamper.publish
  to_world, rot = transform(hive, plan) (stamp.py:55)           devices.index_hive ; _heal (:251-283)
  hive record (:368-376), bounds (:380-386), a{} (:390-410)
  devices: Devices.make per spec (devices.py:352-378)
  writes = compile_hive (stamp.py:75) -> publish -> stamp_loaded
  _people (crew 12/19/25) ; _prefill (20-40% of capacity)
STAMP  World.prepare hook Stamper._prepare (stamp.py:251), first in the list, on every fresh untouched chunk;
       Stamper._on_chunk (safety net) ; Devices._on_chunk (tile reconcile -> push -> chunk touched)
RUN    20 Hz session._tick: npcs.step (each NPC) -> a held captive: devices.update_held (10 Hz; Kind.tick and
       captive_mind.tick once a real second) ; an alien: Brain.decide every 1.2-2.5 s over alien_mind.candidates
       HollowManager.step (manager.py:966-1034) every tick: devices.step (pushes), ships, logistics, holds, town watch;
       once a real second: _activation (88 cap), visits, news, and per hive _hive_beat (manager.py:1036-1131):
       power -> reach -> alarm decay -> devices.work (Kind.work all; Kind.bg occupants out of the world) -> missions ->
       aliens out of the world -> the Cantor (every 30 clock s: _orders, _stock, _staff, _missions) -> gallery ->
       med drift -> escapes.     near (< 220 horizontal): beat every ~1-2 real s; far: every 20 clock s
DRAW   tile {"type":"hdev", kind, dev, v, f, occ, pw, st, cfg} -> broadcast hdev_state (>= 1.2 s apart per device) ->
       DeviceVisuals.onState -> KIND[kind].build/frame (web/js/hollow/devices.js); her body from the snapshot's
       hold {k, m, sg, sa, ey, at, f, s} -> poses.holdPose (poses.js:91); ropes tether.js; effects fx.js
CONTROL use a hollow_device block / NPC menu "Device" -> hdev_open (<= 7 m) -> panel_spec -> devpanel.js
       hdev_act (<= 9 m): "free" -> free_slot_by ; anything else -> Kind.act ; hdev_cfg -> Kind.clean_cfg (cosmetic)
PERSIST hollow.json (hive records incl. devices; JSON only) ; NPC records + index (ahold, taken, med, crown) ;
       touched chunks with their tiles. Never saved: the plan, ahold_rt, hollow_cm, claims, panels, throttles.
TEST   plain scripts: stand-in hives (ms) ; one real 2048 world (10-12 s) ; Node runs of web/js (< 4 s) ;
       blueprint proofs (nav BFS + walkcheck + PathSearch) ; Chromium/SwiftShader galleries and a live tour
```

**Generated.** `build_hive` (pure, deterministic, 35-42 ms) lays a 60x60 core plus a 6-block skirt: the surface compound (a
2-thick wall with the gate in local north, the pad, surface pens, quarters with rest niches, the Sorting Maw under a hood)
and a 15-step ramp (x 53..55) down to **one** deck, floor blocks at local -15 (feet -14), 19 named rooms (hall, organ,
gallery, cradles, racks, memory, echo, spine, pens, vestibule, corridors). `carve()` makes every volume (its interior
always becomes air; a lining never replaces anything; first lining wins; order matters - `build` `hive_gen.py:724-745`).
Devices come from slot tables (`FRAME_X`, `LOOM_X`, ... `hive_gen.py:61-72`) by `COUNTS[kind][size] + PLUS[doctrine]`
capped by `CAP` (`:52-91`); each `_Hive.device(kind, a, f, stand, room, **extra)` (`:201-212`) puts the anchor block
`hdev_<kind>` (meta = facing), an `hdev` tile and a spec `{"id": "kind:n", kind, a, f, slots, stand, room, ...}`.

**Placed and stamped.** `_found` rotates the plan into the world (`stamp.transform`, centred only for a square footprint),
makes `hive["bounds"]` = the **core's** AABB, copies anchors into `hive["a"]`, makes one device record per spec
(`Devices.make`; kinds without a registered `Kind` are silently skipped, `manager.py:416-417`), compiles per-chunk writes
(columns: the core levelled, the skirt terraced; a 14-block blight ring; every cell; every tile) and publishes them.
`apply` writes raw arrays (no `World.set`, no listeners, not touched) and marks `structures += ["hive:<hid>"]`.

**Peopled.** The crew (castes: Cantor, Keepers, Wrights, Drones, Sentinels, Reapers, Seekers, Pilots, Masks; 12/19/25 by
size) and a prefill of 20-40% of capacity: adult women (`target_ok`), items stripped (never clothing), spread over
every kind (the doctrine's twice as often) in states from 0.5-12 days held.

**Run.** Devices act on the body and on `med` (`plasma`, `bone`, `hush`, `strain`, `hoarse`, `memgap`, `mark`, `voice`,
the blood clock) in the world (`Kind.tick`) and on the index mirror out of it (`Kind.bg`, closed form). The Cantor rotates
women by `med` thresholds and staffs the wheel/looms; Keepers carry orders in the world (tether + walk + `put`), the
background moves people instantly out of it (`put_record`). Wrights restart/crack/unjam/collect, Drones haul, Sentinels
guard. The captive mind scores modes from drives and context, reacts to device event words, writes will flags the
device reads, speaks lines.

**Drawn.** A device is drawn iff its block `hdev_<kind>` exists and `KIND[kind]` exists in devices.js; visuals built within
64 m, attachments to 48, hidden past 72, freed 3 s past 80. Occupants are found by the snapshot's `hold.at` (the anchor
cell), sorted by `hold.s`.

**Controlled.** The panel shows the hive's power, per occupant health/blood/fear/consciousness + the kind's own meter,
the server's actions (`free` per occupied slot + the kind's: today only `halt` on the frame and `jam` on the dynamo) and
cosmetic fields (`color`/`range`/`check`). The NPC Display Stand's panel (`web/js/displaymenu.js`) is the model the owner
wants: controls built once, sections, notes, presets, a comfort gauge from shared pure maths.

**Tested.** 14 Hollow suites (~6.5 min in all; the four Node/table suites < 4 s); blueprint proofs on 30 builds; four
registries compared (block, server kind, browser kind, blueprint); content rules partly guarded (section 3.6).

---------------------------------------------------------------------------------------------------------------------

## 2. The contract a new device kind must satisfy (one checklist)

Worked examples that exercise every point: `map_framework.md` 21.2 (server, "Ichor Still"), `map_minds.md` 14.2 (its
minds side), `map_client.md` 17 ("Spine Harp"), `map_tests.md` 9.6 (a unit section). They are illustrations, not designs;
note that the framework's still offers `halt` with `"slot": 0` while the harp uses `slot: None` - use `None` for a
device-level verb (2.4 C5).

### 2.0 Order of work (the registries the tests compare)

Land K1-K5 together: the moment the block exists, `test_hollow_devices.py:533-536` fails until the browser kind exists and
`test_hive_gen.py:295-296` fails until every hive builds it.

| # | edit | where | noticed by |
|---|---|---|---|
| K1 | the anchor block | append `(kind, Label, shape, (r,g,b), light)` at the **end** of `HOLLOW_DEVICE_DEFS` (`sentient/world/blocks.py:823-838`) | `test_hollow_devices.py:533-536`, `test_hive_gen.py:295-296`, `test_hud.py:265-266` |
| K2 | the bones | `@register class X(Kind)` in `sentient/hollow/dev_basic.py` (pattern `:22-60`) | `test_hollow.py:149-150` |
| K3 | the procedure | `sentient/hollow/dev_<kind>.py` (the file name must start `dev_`; `load_kinds` imports every `dev_*.py` in the package, sorted, `devices.py:1222-1237`; a failed import is reported and the bones stay) | `t_load` in `test_hollow_body_devices.py:275-286` (add it) |
| K4 | the browser kind | `KIND.<kind>` in `web/js/hollow/devices.js`, before `DEVICE_KINDS` (`:1577`) | `test_hollow_devices.py` sections 1-2 |
| K5 | the blueprint | a builder in `sentient/hollow/hive_gen.py` (2.3) | `test_hive_gen.py` |
| K6 | the pose | `HOLD_KINDS` and a `holdPose` case in `web/js/hollow/poses.js` (`:23`, `:91`) | `test_hollow_people.py` |
| K7 | the mind | `captive_mind.py` tables (2.5) | `test_hollow_captive_mind.py` |
| K8 | the lines | `captive_lines.py`; `DEVICE_MODES[kind]` in `tests/test_hollow_lines.py:46-58` | `test_hollow_lines.py` |
| K9 | the panel tables | `devpanel.js` `DESC` (`:18`), `MODE_WORDS` (`:35`), `OWN` (`:46`) | `test_hollow_devices.py` panel section |
| K10 | the sigil | `HDEV_SIGIL[kind]` (`web/js/textures.js:4273`; non-carpet shapes also `P.hdev_top`/`P.hdev_side` `:4352`/`:4380`) | nothing fails: a missing sigil silently becomes the rest niche's (`:4341`) |
| K11 | the hive's use of it | cantor / manager / alien_mind / alien_actions / holds (2.2) | world suites; `test_hollow_aliens.py:317-320` for a new action name |
| K12 | the docs | `docs/hollow.md`, `docs/client.md`, `docs/testing.md`, `docs/README.md` (2.7) | only `DOC_MODES` (a hand copy) |

### 2.1 Server: the block, the bones, the procedure

**K1 block rules.** Ids are positional and chunks store raw uint16 ids (`NUM_BLOCKS` is 485, `blocks.py:850-851`): append
only, never insert, reorder or rename; new kinds get 485, 486, ... Only existing shapes ("so the server and the browser
collide alike", `blocks.py:764`): `carpet` (a 1/16 socket people are walked onto), `stool`/`chair` (seats; solid; a wall
to walkcheck), `chain` (non-solid; hangs from a solid cube above), `cube` (an axle or vat; `furniture="hdev"` means it is
never a hop target). `light` feeds the dark-cell proof. The loop (`:840-848`) gives every device block `furniture="hdev"`,
tags `["hollow","alien","device","hollow_device",kind]` (the tag opens the panel on use, `sim/interact.py:311-312`) and
textures `hdev_top:<kind>`/`hdev_side:<kind>`. Broken anchors route through `manager.on_block_broken`
(`manager.py:1441-1451`) to `devices.on_block_broken` (`devices.py:1192-1204`): occupants released `"gone"`, `on` False,
`broken` True **forever** (nothing clears it).

**K2/K3 `Kind` attributes** (`devices.py:99-121`; two more read with `getattr`):

| attribute | default | meaning, who reads it |
|---|---|---|
| `kind` | "base" | registry key = the block's kind |
| `label`, `noun`, `describe` | | panel title; words in notices, logs, lines (`{device}`), the mind; the panel line (the browser shows its own `DESC` instead) |
| `slots` | 1 | **fallback only**: the blueprint's `SLOTS` decides (`hive_gen.py:50`); multi-slot kinds go there |
| `pose` | "frame" | the snapshot's `hold.k` -> the browser's `holdPose`; also the `sitting` (loom, memory) and `working` (loom, wheel) flags (`devices.py:865-866`) and the unconscious anim (not for berth/cradle/beam) |
| `free_label` | "Unfasten her" | panel and NPC-menu label of `free` |
| `free_s` | 2.0 | **unused anywhere** **(verified)** |
| `stasis` | False | body frozen while hive power > 0.05 and the device is on (`_body` `:940-945`); slower senses; pregnancy timers shifted |
| `fed` | True | hunger/thirst held <= 0.45, starve/dehyd <= 0.2 (`:951-955`) - keep True unless the kind has a feeding path |
| `holds`, `capacity` | True, True | False/False = a fixture: refuses everyone; not counted in capacity |
| `draw` | 0.0 | power per occupied slot (`manager.py:1048-1049`) |
| `warmth`, `exertion` | 0.9, 0.08 | env for `Body.tick` (hunger, thirst, energy, heart rate) |
| `conscious_floor` | 0.0 | **unused** (no kind sets it); if set > 0 it holds always, because the escape `rt["faint"]` is never set (`devices.py:956-957`) **(verified)** |
| `touches` | () | `(part, kind, intensity)`; one felt every 3-7 clock s; intimate or unknown parts dropped (`:879-883`) |
| `needs_power` | True (getattr) | `power_fail` releases occupants (`:1206-1218`) **(verified)**; only the cocoon is False |
| `med_drift` | False (getattr) | True: the beat does not drift her `med` (`manager.py:1113-1115`); the kind must drift every field itself |

**K3 hooks** (exact signatures; almost all guarded by `try/except` + `errors.report`):

| hook | caller, when | contract |
|---|---|---|
| `body_at(dev, slot, n=None) -> ([x,y,z], yaw)` | `Devices.make` at founding (cached in `dev["body"]`), each `put` | yaw: a model faces -z at 0, `yaw_of(f)`. **Unguarded at make**: an exception aborts the whole founding (`found_hive` returns None, `manager.py:334-341`) **(verified)** |
| `st0(dev)` | `make` (before `body`/`walk` exist), tests with a bare `{"slots": n}` | the initial `dev["st"]`; must need no other key; **unguarded at make** |
| `on_enter(H, hive, dev, slot, n, ah, now)` | `_put` in the world only | set up `ah` and the body. **Not called by `put_record`**: per-slot state must be lazy (`since()`, `_sess()`) |
| `tick(H, hive, dev, slot, n, ah, dtc, now) -> [words]` | ~1 Hz real per occupant in the world; `dtc` = real s x `clock.scale` | return event words for her mind; the framework then mirrors `n.d["med"]` to `sm["med"]` and runs `captive_mind.tick` |
| `catch_up(H, hive, dev, slot, n, ah, dtc, now)` | her first update back, if away > 25 clock s | settle the body to what `bg` did (default copies `sm["med"]`) |
| `bg(H, hive, dev, slot, nid, sm, dtc, now)` | each hive beat, per occupant out of the world | `sm["med"]` only, closed form, no record loads (or one at a session's end) |
| `work(H, hive, dev, dtc, now) -> bool` | each hive beat, **every** device (empty, broken or not) | True when the shown state moved (-> `touch`); `dtc` up to a game day |
| `on_free(H, hive, dev, slot, nid, n, by, how)` | **only** `_let_go` (in-world releases and transfers) | leftovers. **Not called** by `release_record` nor by `put_record`'s cleanup of her old device: per-slot state must self-heal (keyed by nid) |
| `actions(H, hive, dev, viewer)` | every panel send | `[{"a","label","slot","enabled","why"}]` after the framework's `free` per occupied slot (`:1104`) |
| `act(H, hive, dev, a, slot, by, conn) -> bool` | any `hdev_act` but `free` | **must refuse every verb that is not player-safe** (3.6) |
| `fields(H, hive, dev)` | panel send; **`clean_cfg` with `H=None, hive=None, dev={"cfg": cur}`** | cosmetic only: `color`, `range`, `check` |
| `clean_cfg(raw, cur)` | every `hdev_cfg` (unguarded inside `on_message`) | default: declared keys only, ranges clamped and rounded, colours `#rrggbb` |
| `vitals(H, dev, slot, n, sm)` | panel send (**exceptions swallowed silently**) | merged into the occupant's `vit`; `n` None out of the world |
| `snap(H, dev, slot, n, ah)` | every snapshot (10 Hz) per held person | merged into `hold`; keep it tiny (a held captive is ~510 B of `ents` already) |

**K3 rules every procedure keeps** (each broken once already somewhere):
* Units: rates per game hour of **clock** time (`h = dtc / GAME_HOUR`); chatty events need a **real-time** floor on
  `H.s.tick_n * 0.05` (as `_ready` in dev_loom/organ/echo/dynamo), proven with a 60x clock.
* Closed form or sub-steps (`dev_frame.SUB = 10`): a 1200 s step must land where 1200 one-second steps do.
* JSON only on records (string keys, lists, plain values); nothing on the `Kind` singleton; runtime-only state in `rt`.
* Shown state: `dev_cradle.shown(dev, steps)` / `tell(H, dev, steps)` with the **same** steps in `tick` and `work`
  (`dev_cradle.py:239-264`); every push touches the chunk and is broadcast to every browser - keep steps coarse.
* `fresher()` in `tick` if the background may have written newer `med` (returning within 25 s skips `catch_up`).
* Effects via `dev_cradle.fx` (only within 128 m, `:229`), not `app.broadcast`; a word for her mind on an output via an
  `ah["<x>_ev"]` flag read on her next tick (frame `gem_ev`, cocoon `crack_ev`).
* Extension methods for hive-only operations (`restart`, `crack`, `collect`, `unjam`, ...) as a method plus a module
  shorthand (`k = KINDS.get(kind); return k.fn(...) if isinstance(k, Cls) else <safe default>`).

**K3 `med` fields.** A new lasting field must recover: add it to `dev_cradle.OUT` (`:52`) and `IN_CRADLE` (`:314`) (the
`*_BODY` dicts derive from them), give `cantor._stock` an exit threshold, add it to the cradle's "rested" test
(`cantor.py:207-208`), `cantor._rested` (`:271`) and `gallery._rested` (`gallery.py:105-107`), read it in the mind's
`_context` (`captive_mind.py:661-721`) and show it in `vitals`. Otherwise it accumulates forever and nobody rotates on it.

**K3 safety.** Hard caps and floors (`STOP_LOSS` 0.32 blood loss, death is at 0.5; `BONE_FLOOR` 0.6; `DRAIN_FLOOR` 0.05
energy), slowing toward them; `fed = True` unless a feeding path exists; direct `b.parts[p]["pain"]`/`b.sense(...)` writes
only on non-intimate parts (head, neck, back, abdomen, arms, forearms, hands, thighs, shins, feet), guarded with
`devices._INTIMATE.get(part, True)`; a guaranteed way out (needs_power and/or a Cantor exit rule that does not depend on
a free cradle).

**K3 outputs.** `H.logi.drop_on_line(hive, item, near=dev["a"])` (rides the belt when the player is within 96, else
straight to the vaults), `H.logi.store(hive, items)`, `H.deposit(...)`; **existing item keys only** (`sentient/items/
items.py` `I.ITEMS`); counters in `hive["stats"]`; any hive resource it feeds (as the frame's gem -> `hive["lumen"] += 1`).

### 2.2 The hive's use of it (who puts her in, when she comes out, who tends it)

| decision | site | add | trap |
|---|---|---|---|
| where rested stock goes | `cantor.DOCTRINE_WANTS` (`cantor.py:148-154`) | the kind where a doctrine wants it | a kind may appear twice (preference) |
| intake | `manager.first_station` (`manager.py:844-858`, order `:852-853`) | the kind in a doctrine's list | it ignores every `med` field but `hush` (a drained woman can be put back to work) |
| prefill | `_prefill` `fav` (`manager.py:497-498`) | the doctrine's favourites | changes the capacity/prefill bounds `test_hollow.py:189-206` checks |
| exit | `cantor._stock` branch (`cantor.py:199-217`) | `elif kind == "x" and <med test>: to, why = (...), "<why>"` | **parenthesise compound tests**: the memory branch's missing brackets is a live bug (7.3) |
| rested / fit | `cantor.py:207-208`, `_rested` `:258-282`, `gallery._rested` | the new field's limit | |
| staffing (labour) | `cantor._staff` (`:236-255`) | the kind in `want` under a hive need | staffed only from women **out of the world** |
| crowned labour | `devices.CROWNED` (`devices.py:52`), `cantor._order` (`cantor.py:120`), `holds._work_devs` (`holds.py:1352-1368`), `_task_ok` (`:1390-1404`), `_assign` (`:1407-1436`), `update_held` flags (`devices.py:865-866`), `captive_mind` kind lists (`:200`, `:708`, `:911`, `:2144`), `tether.js` crown cables (`:157`) | the kind in each | `fed` and the vine (the crown never feeds her in a device) |
| chores | `alien_mind._wright` (`:501-555`), `_drone` (`:601-633`), `_keeper` (`:426-472`) | a polled predicate + a job tuple `(weight, dev, job)`; claim `"dev:<id>"` | the job text is keyed by job, not kind (`alien_mind.py:544-545`) |
| doing a chore | `HollowTend` (`alien_actions.py:1991-2093`): durations `:2009-2010`, anim `:2044`, effect `_do` `:2051-2093` | dispatch by `kind_ext(dev["kind"], job)` | `_do("restart")` calls **the frame's** `restart` on whatever device it is given **(verified)** - on another kind it would write a frame `proc` into it; `call()` returns `(True, result)`, so "done" means "did not raise" |
| unseen chores | the kind's `work` | `if unseen(H, dev) and has_caste(H, hive, "wright")` (as `dev_frame.py:337-339`) | without it a chore left while the player walks away waits for a Wright in the world (the jam has none today) |
| power | `Kind.draw`; `_hive_beat` step 1 | a draw per occupant | the power cliff (5.1) |
| alarms | `hive["alarm"] += x`, `alien_mind.on_alarm(H, hive, why, nid, by, pos)` (`:905-930`) | for acts of the player or people | raise through `on_alarm` with `by=` so creative mode stays silent |

### 2.3 The blueprint

1. A slot table `X_XZ` (coordinates, in fill order), `COUNTS["x"] = (s, m, l)`, `PLUS[doctrine]["x"]`, `CAP["x"] =
   len(X_XZ)` (`hive_gen.py:52-91`); `SLOTS["x"]` if it holds more than one (`:50`); `"x"` in `CAPTIVE_KINDS` (`:49`) if it
   keeps stock (two capacity sources must stay in step: the blueprint's and `Devices.capacity`, `devices.py:340-346`).
2. A builder method called from `build()` after `halls()` (every volume carved) and before `light()` (`:724-745`): per built
   slot its structure, `self.device("x", a, f, stand, room, **extra)` and `self.reserve(...)` of **every cell the
   browser draws into**; its `room` must be a named carve (`rooms`).
3. Walkability: the stand is a standing cell reachable from the gate and back (nav and walkcheck); a kind people are
   walked onto goes in `WALK_IN` (`tests/test_hive_gen.py:419`); a hanging device under a solid cube with its stand under
   it; a multi-slot kind publishes its walked cells like the dynamo's `walk`; give it its own room check (as the dynamo
   `:349-355` and the berth `:364-368`).
4. Light: add new rooms to the hard-coded lists in `light()` (`:622-623`, `:646`); >= 5 on every walked underground cell.
5. Lining: every non-opaque cell at y <= 0 has all six neighbours defined (`check_lining`, `test_hive_gen.py:401-416`).
6. The every-kind rule (`:295-296`): give the kind a count >= 1 in every doctrine x size, or replace the rule by an
   explicit per-doctrine table (4.2 row T).

### 2.4 Client

**C1 `KIND.<kind>`** (`devices.js:578-582`): `at` (required: the device's middle in local metres - distance, LOD, light,
sound), `low` (lowest local y for hanging/pit devices: the F6 cutaway), `ownGlow`, `parts()` (static geometry merged once
per kind and material; material keys `chitin, bone, flesh, metal, sinew, throat, resin` or `'glow'`; uvs in metres), `build(D,
dev, v)` (living parts; parent to `v.grp`, a pivot, or `v.att` for world-space attachments), `frame(D, dev, v, f)`.
Local frame: origin the anchor cell's floor centre, `-z` = the facing, `+x` right, metres.
**C2 frame rules**: no `new` of materials/geometries/textures (tested: zero allocations while animating); per-device values
only in a mesh's `userData.dv` (taken by reference; never write `material.uniforms`); every glow through `toward(cur,
want, 0.2)` - the test fails a change > 0.25 a frame under `uI`/`uGlowI`/`uInner` or an additive instance colour
(worst today 0.207: little headroom); pulses <= 2 Hz +-22% (`DP.pulseWave`), faltering via `DP.flickerAt`; integrate
with `f.dt` (far devices animate every third frame, dt up to 0.3); init new smoothed keys (`dev.sm` has a fixed set,
`devices.js:1735`, verified); `f.occ` is dense and sorted by `hold.s`, holds only people within 72 m of the player; hide
attachments when `!m`; set `instanceMatrix/instanceColor.needsUpdate`. Sound: an entry **inside** the `const SOUNDING =
{...}` literal (`:2380`); persistent nodes in `d.snd`.
**C3 pose** (`poses.js`): a `case '<pose>'` in `holdPose` (`:91-262`) built from `stand/seat/arms`, moved by `sg`/`sa`/`t`/`ph`,
**neutral** (legs together, arms at sides/crossed/forward; nothing spread); add to `HOLD_KINDS` (`:23`), `HEAD` (`:69`) if
the device holds the head; a lying pose in **three** places (`LYING` `:25`, `entities.js:856`, `game.js:576`); `holdGroup`
(`:267`) must reset to exact zeros on a null hold; `holdSpeed` (`:291`) if she walks in place. Unknown pose = standing.
New `hold.m` modes: `MODES` (`:32-65`) + docs + the test copy `DOC_MODES` - prefer mapping onto the 32 existing ones.
**C4 ropes** (`tether.js`): a selection case, a `RANGE` entry (`:23`), a method making chains once; `_dev(h)` (`:480`)
offsets must match devices.js constants (as `GLAND_C`, `HALO_C`).
**C5 panel** (`devpanel.js`): `DESC[kind]` (the server's `describe` is ignored), a `_state()` row (`:145`), `OWN[kind] =
[vit key, label, colour, warning, test]` (`:46`) matching a server `vitals` key, `MODE_WORDS` for new modes, an icon per new
verb in `_actions` (`:230`). Actions with a slot number go into that occupant's block: use `slot: None` for device-level
verbs (the server coerces it to 0 for `act`).
**C6 effects**: a branch in `HollowFx._onFx` (`fx.js:392`), `HEAR` (`:278`), `_sound` (`:480`), an `audio.js` helper; or a new
`DeviceVisuals.onFx` (the hub calls `onFx` on every part that has one; devices.js has none). Unknown `hollow_*` fx are
ignored silently.
**C7 textures/icons**: `HDEV_SIGIL[kind]`; an `icons.js` icon if a menu shows one (`tests/test_hud.py:243-245`).
**C8 picking**: device meshes are not pickable; only the anchor block's box is (a carpet is 1/16 high, a chain 1/16 wide)
and a woman standing on the anchor takes the click (her menu has "Device"). Big, hanging or overhead devices need an
aimable console block or client-side bounds picking that sends `use_block` for the anchor.
**C9 harness limits**: new modules in `web/js/hollow/`, named `[a-z_]+.js`, importing `from 'three'` (single quotes); the
Node test's `personModel` has no ankle/foot/hip-front joints - add any joint a device hangs on (`test_hollow_devices.py:154-174`).

### 2.5 The captive's mind and lines

| item | where (`captive_mind.py`) | rule |
|---|---|---|
| modes | `KIND_MODES[kind]` (`:187`; missing -> `NEUTRAL` `:199`) | 4-7 modes; every one has a `SPEC` row |
| new mode | `SPEC[m]` (`:142-185`) `(hold.m, sg, sa, ey, line gap, gaze, shout)`; classes `RESISTING/URGENT/QUIET` (`:201-203`); `_face` lists; `on_touch` resisting fallbacks; `_step` specials; `PLAIN_WORDS` (`:281`) | `hold.m` must be one of the 32 documented modes |
| context | `_context` (`:661-721`) | read the kind's `med` field into `c`; fold it into `tired`/`weak` if it tires her |
| scores | a `_kind_scores` branch (`:767-836`) on the drives `d` (`_drives` `:738-764`) and `c` | |
| events | `EVENTS[word]` (`:213-245`), `EV_KEY`/`EV_MODE` (`:246-248`) | words not in `EVENTS` do **nothing** (`_event` `:1067-1073`); a forced mode applies only if the kind has it |
| will | the `_will` table (`:1221-1233`) **and** the device reading `ah[flag]` (+ a background constant like `dev_memory.BG_SHIELD`) | an unread flag is theatre (the dynamo's `resist`, verified) |
| feelings | `_feelings` branch (`:896-954`), `PAINS[kind]` (`:957`) | |
| words | `WORDS[(kind, mode)]` (`:251-280`) | shown in the panel |
| persona | `P_DEVICE[kind]` (`:1924-1950`), `_p_body` branch (`:2125-2154`) | no rating rule (`rating.persona_rule` must never reach Hollow personas) |
| line prefix | `LINE_KIND` (`:200`) | |
| speaking for her | a device that makes her speak must set `_cm(n)["line_t"] = now` | else the mind speaks over it (the Echo Cistern does, 7.3) |

Lines (`captive_lines.py`): `"<kind>.enter"`, `"<kind>.<mode>"` for every mode with a line gap and every event key: >= 4
`(plain, strong)` pairs, unique, <= 110 characters, plain pre-modern speech, only `{name} {rel} {full} {first} {town}
{captor} {kin} {device} {job}`; `THOUGHTS` >= 3 per key; the forbidden lists of 0.9. The castes need nothing
(`choir_assign {device}` uses the noun).

### 2.6 Tests

Per suite (edit lists from `map_tests.md` section 1.1 and 9):

| suite | edit for a new kind |
|---|---|
| `test_hollow_devices.py` (Node, 0.5 s) | `ST[kind]` (`:149-151`), placement branch if it hangs or has several slots (`:193-200`), joints in `personModel`, the panel spec if it has its own meter/actions; **re-lay the kinds in a grid** - today `x = 2 + 3*i` (verified) puts ~45 kinds over 134 m, past `FREE_R` 80, so far kinds are silently unchecked or rebuilt mid-sweep |
| `test_hollow_body_devices.py` / `test_hollow_work_devices.py` (or a new `test_hollow_<group>_devices.py`) | a unit section (U1-U9 below); `t_load` module list (`:279`); `t_background` kinds (`:631-632`); `MINE` (`test_hollow_work_devices.py:31-32`); a smoke-world panel section |
| `test_hollow_captive_mind.py` | `scen()` cases (`:304-429`) so every mode is reached; forced-event kinds (`:418`); `sec_events` (`:517-521`); `sec_lines` (`:474`); `DOC_MODES` (`:55-57`) for a new `hold.m` |
| `test_hollow_lines.py` | `DEVICE_MODES[kind] = ["enter", modes..., events...]` (`:46-58`) |
| `test_hive_gen.py` | `WALK_IN` (`:419`), per-kind room checks (`:346-368`), PathSearch goals (`:538`), deep list (`:503`) |
| `test_hollow.py` | the kind list (`:149-150`); capacity bounds (`:189-206`) |
| `test_hollow_people.py` | a `pose('<k>', ...)` per distinct look with numeric checks (`:126-172`, `:442-484`); `H.lying` if it lies |
| `test_hollow_ufo_client.py` | rope keys and object-name counts (`:503-543`); fx kinds and sound helpers (`:556-597`) |
| `test_hollow_aliens.py` | caste `want` action names (`:317-320`) for a new job |
| `test_hollow_creative.py` | a survival + creative pair for any reaction to the player (Maw twitch `:553-567`) |

Unit proofs per kind (stand-in hive, a real `make_npc` woman): U1 registered over the bones, `st0` documented; U2 only the
documented body fields move, at the documented rates (compare against a **halted twin**; deep-copy `Body.to_json()`, it
returns live dicts); U3 **never kills** from the worst start for two game days at scale 20; U4 every event word appears
and reaches her mind; U5 outputs are existing items, counted, delivered, with their fx; U6 `actions()` exact, the safe
lever works, **every other verb returns False and changes nothing**, hive-only operations refuse the player; U7 `snap`/
`vitals` key sets; U8 `bg` closed form (one 1200 s step = 1200 one-second steps within 0.01) and `catch_up` agreement; U9
record I/O only at a session's end. Browser proofs C1-C8 (`map_tests.md` 9.3).

Guard tests to add **once** before 30 kinds (`map_tests.md` 9.4; suggested home `tests/test_hollow_kinds.py`, < 2 s):
G1 every `touches` part known and non-intimate; G2 every holding kind's offered verbs within the safe set and a list of
harmful verbs (`start, restart, resume, unjam, increase, more, faster, harder, tighten, intensify, pulse, punish, draw,
drain, on, go, ""`) refused by `act` with `st` unchanged; G3 no-kill worst case for every holding kind; G4 a 17.9-year-old
woman and a man refused by `put` and `put_record` for every new kind; G5 items not clothes after entry; G6 the word scan
extended to subfolders, `web/js/hollow/*.js` string literals and `docs/hollow.md`; G7 docs sync (`DOC_MODES` parsed from the
docs; every kind has `P_DEVICE`, `PAINS`, `"<kind>.enter"`, a docs row); G8 registry sync (block kinds = server kinds,
poses known, `CAPTIVE_KINDS` kinds have `capacity`); G9 a numeric neutral-pose envelope.

Pictures before "done": `tools/hollow_devices_gallery.mjs --kinds <kind>,panel` (needs `ST`, **`VIEW` and `DETAIL`** - without
them the whole run throws), `tools/hollow_people_gallery.mjs --only holds` (a `HOLDS` row), the ufo gallery for ropes,
`tools/hollow_tour.mjs --only <kind>` (a `CAM` entry; it may show the device empty while its captive is not activated),
`tools/hollow_ui_shots.mjs` for the atlas. Read every PNG.

### 2.7 Docs (the 16 places, `map_tests.md` 8)

`docs/hollow.md` (the server/browser contract, "field names here are exact", `:13-14`): the kind count (`:43`; also
`docs/README.md:22`, the docstrings `devices.py:25`, `dev_basic.py:1`), Blocks (`:55-74`, the id range in the heading),
`hold.k` table (`:114-131`), `hold.m` list (`:133-135`, = `DOC_MODES`), device tiles and `st` keys (`:137-149`), what the
browser draws (`:151-179`), the panel (`:181-190`), effects (`:201-210`), founding (`:261-262`), the kinds table
(`:769-792`), the caste that tends it (`:594-626`), the captive's mind will keys (`:800-816`); `docs/client.md` sigils
(`:510-530`), icons (`:534-537`), people and machines (`:566-581`); `docs/testing.md` suite rows (`:23-36`).

### 2.8 Every place that names a device kind today (the "~15 sites")

`manager._prefill` fav (`:497-498`), `first_station` (`:844-858`), `_hive_beat` (dynamo power `:1044-1047`, organ voices
`:1062`); `cantor.DOCTRINE_WANTS` (`:148-154`), `_stock` (`:199-217`), `_staff` (`:236-255`), `_rested` (`:258-282`), `_order`
(`:120`); `holds._work_devs`/`_task_ok`/`_assign`; `alien_mind._wright`/`_drone`/`_keeper`; `alien_actions.HollowTend._do`,
`HollowLead`, `HollowFeed`; `gallery._rested`/`_stock`; `hive_gen` tables and builders; `devices.CROWNED`, `update_held` flags;
`captive_mind` tables (2.5) and kind lists (`:200`, `:708`, `:911`, `:2144`); `captive_lines`; browser `KIND`, `holdPose`,
`DESC/OWN/_state`, `HDEV_SIGIL`, `fx.js`, `tether.js:157`; docs; tests (2.6). Thirty kinds x these sites is the main
source of "wired but never used" mistakes.

### 2.9 Proposed (not in the code): a per-kind contract read with `getattr`

From `map_minds.md` 14.4, extended with the server-side lessons above. Each optional, default `None`, so the 14 existing
kinds keep working through today's tables:

```python
class Kind:                       # devices.py
    modes = None; line_kind = None; pains = None; persona = None; words = None   # captive_mind tables
    will = None                   # {mode: ah flag} - the device must read the flag
    events = None                 # {word: EVENTS-shaped tuple}
    safe_verbs = ("halt",)        # the framework accepts hdev_act only for offered, enabled verbs in this set
    def scores(self, c, d, cm, now): ...            # _kind_scores branch
    def feel(self, n, c, w, now): ...               # _feelings branch
    def body_text(self, n, med): ...                # _p_body branch
    def rotate(self, H, hive, dev, slot, nid, med, taken): ...   # -> (to kinds, why) or None (cantor._stock)
    def rested(self, med): ...                      # joins the cradle test, cantor._rested, gallery._rested
    def service(self, H, hive, dev, now): ...       # -> [(weight, job, caste)] (replaces _wright/_drone branches)
    def do_service(self, H, hive, dev, job, by): ...   # -> bool (replaces HollowTend._do branches)
    def vital_floor(self, n): ...                   # framework: ease or release before any body limit (3.6)
```

---------------------------------------------------------------------------------------------------------------------

## 3. Constraints

### 3.1 The world

| fact | value / rule | anchor |
|---|---|---|
| height | y 0..127 (`H = 128`); `World.set` refuses y < 1; the stamp silently drops cells outside 0..127 and **can overwrite bedrock** at y 0 | `world/chunk.py:21`, `sim/world.py:303`, `stamp.py:111-112, :120-121` |
| sea | first land level `SEA = 48`, sea water top `WATER = 47`; land <= 118 | `world/worldmap.py:14-16`, `:131-148` |
| floor of a sited hive | world y >= 51 (`lo <= 50` rejected; y = the median sample) **(verified)**; no upper check, yet `oy + Y_MAX` must stay <= 127 | `site.py:115` |
| admin F6 "Hive here" | any height, even under the sea; no slope, water or town check; refused only if a written chunk is touched or saved | `manager.py:347-355`, `:425-435` |
| caves | worm caves y 6..58; caverns 16% of 96x96 regions, y 7..35; ravines; geodes 12..40 | `world/terrain2.py:239-426` |
| **lava** | any cave cell carved at **y <= 9** is lava; volcanic surface pools are not in `info` | `terrain2.py:359-360`, `:584-605` |
| depth budget | deepest blueprint cell (linings, `under` blocks, sumps) >= world 10, better 12 -> **local >= -39** at floor 51; deck pitch 11 (floors -15, -26, -37; `under` at -38 -> world 13) or raise the site minimum (`lo > 54` allows -42) | `map_layout.md` 17.1 |
| top | the topmost hall's ceiling <= local -3 (the column fill is -7..-1) | |
| caves vs water | caves stop 4 below a water column's ground and 8 below a town column - **the stamp does not**; rivers/lakes sit at 42-47, right over the upper decks | `terrain2.py:346-351` |
| water | flows only after a tracked edit next to it; a wall broken beside water floods a hall | `sim/interact.py:152-165` |
| snow | up to 4 layers on every open-sky top: keep 3 clear blocks over every open-sky walkable cell; any shaft or atrium open to the sky gets snow at its bottom | `weather.py:720-745` |
| land shaping | only core + skirt columns are shaped (core levelled, skirt terraced, ring r keeps the land's own within about +-r/2 of the floor); beyond, the land is whatever it is - an underground wing past the walls has the natural land as its roof (a valley can expose a lining) | `hive_gen.py:215-224`, `stamp.py:144-157` |
| chunks | 16 x 16 x 128; `ChunkWrites` per (hive, chunk), never edited after publish (read on other threads); a chunk is stamped only if untouched and not marked `hive:<hid>`; `from_save` does not restore `structures` | `stamp.py:41-52`, `:251-264` |
| touched | set by tracked `World.set` (player/NPC edits, doors), `set_tile`, `update_tile` (every device push) **(verified)**; causes `("weather", "hollow")` are untracked: **not saved, regenerated from the plan at the next load, and they do not wake water** | `sim/world.py:19-27`, `:265-326` |
| site checks | sparse: water/road/slope every `max(6, half//3)` blocks, 5-point flags, line of sight to the centre only; exact checks exist in the world map's segment index | `site.py:100-131`, `worldmap.py:191-220` |
| spacing | hives >= 320 apart (centres); town clearance `t.r*1.6 + half + 30`; map margin `half + 48`; >= `160 + half` from the player | `site.py:79-146` |

Consequence for runtime growth: a block placed at run time with cause `("hollow", ...)` vanishes at the next load
unless the chunk was touched for another reason (then it stays, but the plan no longer agrees). Any "growing" factory
must keep its growth in the hive record and compile it into the stamp, or use tracked edits deliberately.

### 3.2 Navigation and walkability

Body (`ai/nav.py:21-26`): half-width 0.3, `STAND_H` 1.8, `DUCK_H` 1.45, `STEP` 0.6, `HOP_V` 8.1.

* **Standing cell**: feet cell with a box only if it starts at the floor and tops <= 0.6 (carpet 1/16, slab 0.5, plate 3/16,
  snow); else the block below tops in [0.85, 1.0] (cubes, stairs, chests, chairs); tops > 1.0 (fences, walls, **bars 1.5**)
  are never stood on; headroom >= 1.8 to stand (1.45 duck).
* **Moves** (`PathSearch.step` `:493-656`): 8 directions; the neighbour tries `y, y+1, y-1, y-2, y-3` and takes the
  **first** standable; a rise > 0.6 only up to 1.0, never diagonal, onto stairs facing the move or a **hop** onto a plain
  cube (not furniture/container/station); drops to -3.2 (`< -1.2` is a "drop"); going up needs `rise + 1.8 - 0.05`
  headroom - **three clear blocks over the lower cell of every step**; diagonals need both side cells standable and no
  rise; locked doors need a key (any Hollow, a crowned thrall gripped, a sigil bearer).
* **Blueprint rules** (`hive_gen.py:19-21`, enforced by `test_hive_gen.py`): a floor with two clear blocks over it, three over
  every step; stairs face the way up; walls on both sides of stair runs; **no hop anywhere** (no plain cube one block
  above a walked floor with room over it; devices, belts, vaults are safe; deck/bone/carapace/flesh/lamp are not);
  **BARS rails** wherever a 1-3 block drop is possible (walkcheck drops at most 2); no duck spots, no 3-block drops (nav
  and walkcheck would disagree); seal-doors (two locked halves) on level floor; pens' doors in bar walls; the lining rule
  (every non-opaque cell at y <= 0 has six defined neighbours); every walked cell lit (>= 5 below, >= 4 above).
* **Proofs**: nav's moves re-implemented as a BFS (`test_hive_gen.py:110-171`) with the reverse graph; `tests/walkcheck.py`
  (4-neighbour, stairs, drops <= 2, no keys: every door passable, a display plate is a wall); real `nav.PathSearch` from the
  gate (400k nodes). Keep both walkers and their agreement check (`:512-515`).
* **Recipes**: a stair run between decks (`map_layout.md` R4, generalising `ramp()` `hive_gen.py:385-398`), a catwalk over a
  lane/devices/belt (R5, `catwalks()` `:422-445`), a room and its corridor (R3: the corridor's interior overlaps both
  walls by one row), a pen (R6).
* **Runtime**: `H.inside(hive, pos, pad)` = the core's AABB (`manager.py:139-143`) **(verified)**; `H.level` (y-5) and
  `H.waypoints` (`:145-160`) have **no callers** **(verified)**; the live router is `route`/`_ramp_legs`
  (`alien_actions.py:863-895`, y-4 and inside+2) **(verified)**; budgets: Crowned 6000 (`holds.py:1552`), HollowEscape 6000
  (`captive_mind.py:2933`), town watch 6000 (`town_watch.py:1396`) and 4000 (`:1437`), HollowFlee 2000, HollowHail 900,
  HollowEatGel 700, HollowComfort 500, HollowPace 300, HollowSubdue 1500/4000, the crown's bolt 4000 within 90 m of `gate_out`
  (`holds.py:1666-1668`); three failures mark a crown's seat `bad` for 90 s. An occupied Display Stand's column is
  impassable to every walker (`npcs.py:4099-4104`).

### 3.3 Determinism

* The blueprint is pure: seeded from `hash64(seed, "<purpose>")` (never `hash()` of a string - salted per process), integer
  `_noise`, never set iteration for output, dict insertion order; the test builds every hive twice and compares.
* The Cantor's rng is `Random(hash64(hive["seed"], "cantor", int(now // 30)))`, but `_free_dev` shuffles with the global
  `random` (`cantor.py:139`): allocation is not reproducible.
* `update_held`'s parity uses `hash(n.id) & 1` (process-salted; harmless).
* Tests: seeded `random`, `zlib.crc32` for strings, fake clocks in Node; LLM off.
* Client: looks seeded per device (`seeded(seed)`, `hashKey(key)`); `Math.random` only for positions, never brightness.
  Two women with the same leg length move in step in identical devices (`m.holdPh` from `B.legLen`, `poses.js:97`): seed
  per person if a row must look unsynchronised.

### 3.4 Performance budgets (measured by the maps on this machine)

| budget | today | at 3-5x with 30+ kinds | verdict |
|---|---|---|---|
| server tick (50 ms at 20 Hz), player inside a large hive, 55 people | 11.9 ms avg, 55 ms max | ~16 ms avg (bounded by the 88-people cap) | ok on average; spikes already reach the limit |
| per person per tick | alien 0.12-0.30 ms; held captive 0.057 ms; loose/penned 0.30 ms | | tests enforce < 1 ms per alien, < 0.25 ms per held captive |
| near `_hive_beat` | 0.70 ms (`devices.work` 0.40) | 2-4 ms | spread it |
| far `_hive_beat` (record I/O on the game thread) | 3.6 ms avg, **14.7 ms max** | ~15 avg, **45-70 max** | **exceeds a tick**: amortise (device-work cursor, I/O queue) |
| `cantor.decide` | 0.24 near / 3.2 far | 1-15 ms | cap its I/O |
| network near a hive | 305 KB/s (`ents` 97%: held ~510 B, alien ~407 B per entry at 10 Hz) | ~450 KB/s + `hdev_state` | fine locally; `hdev_state` and most fx go to every browser |
| `hollow.json` | 118 KB for 3 hives (a large hive 41.5 KB, devices 31.7 KB) | 100-200 KB a hive, ~1 MB for 6 | ok; trim saved runtime (`dev["shown"]`), bound `known_places`, `lures` |
| blueprint memory | ~12 MB per hive (36.5k cells: plan 7.5 + writes 4.7) | probe of 4 decks 140x140 with today's `carve`: **126 + 61 MB per hive** (up to 6 hives) | dense arrays, drop the plan after compiling |
| blueprint time | build 35-42 ms (test asserts < 0.5 s), compile 21-31 ms, 49 chunks | carve 0.30 s, compile 0.34 s, 165+ chunks | build off the game thread or lazily |
| client draws per device | 3-13, mean 7.2; dynamo 21.8k triangles | | cap a new kind at ~6 near, ~3 far |
| client draws per person | 15-20 (+ ropes: needles 10 per memory loom) | | |
| a large hive in range | 99 devices: 705 draws, 489k triangles, 0.40 ms CPU a frame | **2,000-3,500 draws**, 1.5-2.5 M triangles | **too many**: instancing across devices, deck culling, real LOD, build budget |
| test suites | all Hollow suites ~6.5 min; Node/table < 4 s; `test_hive_gen.py` 40-48 s | ~10x walkable cells | split: full static matrix, walks on one seed per size, PathSearch in legs |

Client levers that exist: built within 64 m (3D), attachments to 48, hidden past 72, freed past 80; far devices animate every
third frame; one merged geometry per kind and material; `APPLY` per draw. Missing: a per-frame build budget (the first
device of each kind merges its static parts - 30 new kinds seen together is a hitch), instancing across devices, deck
culling (the F6 `cutAt` exists), per-kind LOD radii.

### 3.5 Persistence and old saves

* `hollow.json` is written with `json.dumps(default=_fallback)`: sets/tuples become lists, other objects null with a
  warning (`persist/writer.py:39-53`). Device and hold state: string keys, lists, plain values.
* Load: hives restored as saved, plans rebuilt from the seed, stamps republished, lookups rebuilt (`index_hive`), then
  `_heal` (device occupancy is the truth; index flags rebuilt; dead/missing occupants freed).
* **Old hives cannot be upgraded**: their device records, pens, anchors and bounds are in world coordinates of the old plan,
  their touched chunks hold the old blocks. Freeze `hive_gen.py` as `hive_gen_v1.py` (and v1 `compile_hive` semantics);
  `_found` writes `hive["gen"] = 2`; `_plan` dispatches on `hive.get("gen", 1)`; keep `test_hive_gen.py` for v1 and add a v2
  test. An in-place upgrade would mean moving every occupant and rebuilding the records - not worth it.
* New hive fields: initialise in `_found` **and** read with `.get(k, default)` everywhere (old saves lack them).
* New block ids append-only (K1). New device kinds never appear in old hives (their records are fixed).
* Runtime-only by design: `n.ahold_rt`, `n.hollow_cm` (hope, line spacing - lost on reload), claims, panels, module
  throttles; once-per-hold memories survive in `ah["fl"]`.
* A device added at run time must call `Devices.index_hive` again (`devices.py:283-295`).

### 3.6 Content boundaries as code

| rule | enforced at | not enforced (the duty of new code) |
|---|---|---|
| adult women only | `hollow.target_ok` (`TARGET_SEX "f"`, `ADULT 18.0`, `hollow/__init__.py:13-14`, `:62-67`); device entry `Devices._refuse` (`devices.py:437-453`) and `put_record` (`:516-517`); every held update releases "admin" (`:841-842`); taking (`manager.take` `:700`, `abduct_record` `:740`, `_prefill` `:513`, ships, F6); tether, crown, gallery, lures (`dev_memory.read_kin`), `_look`, `stun`, `HollowSubdue`, `HollowLead.begin`, `cantor._pick_victim`. Tests: `test_hollow.py:253-280` | any **new selection path** (a new intake, a "pick a donor" step, a mission) must call `target_ok`; any new harm path against a non-captive must check `minor()` (`alien_actions.py:294-302`) |
| items, never clothing | `units.strip_items` (`units.py:147-166`) and `manager.strip` (`:592-632`, skips `cloth:`) at every entry and take | never write `outfit`, wardrobe or `cloth:*` |
| intimate parts never touched (chest, pelvis, buttocks; `life/body.py:27-42`) | `Kind.touches` filtered (`devices.py:882`, unknown parts count as intimate) | **direct** `b.parts[p]["pain"]` / `b.sense()` writes are not filtered: non-intimate parts only, guarded; attachments in the browser only to head, face, throat, scalp, forearms, wrists, ankles, shoulder tops, back |
| nothing sexual | the word scans: `test_hollow.py:43-45` + `scan_words` `:114-129` (string literals of **top-level** `sentient/hollow/*.py` only) **(verified)**; `test_hollow_lines.py:87-95`; `test_hollow_captive_mind.py:51-53` (adds intimate, lovers, kiss, bedroom, virgin, caress, sensual, crotch, groin); `NO_FACE` faces; persona without rating rule | client strings (`DESC`, `MODE_WORDS`, labels), docs and subpackages are **not scanned** - apply the same lists by hand (G6) |
| neutral poses | one fixed pose per kind (`Kind.pose` -> `holdPose`; unknown = standing); `test_hollow_people.py` per-pose numbers | every new `holdPose` case keeps legs together, arms at sides/crossed/forward (G9) |
| the panel never starts or intensifies harm | per kind only: frame `act` accepts `halt` (`dev_frame.py:411-428`), dynamo `jam` (+ `unjam` refused for the player and non-hive, `dev_dynamo.py:162-216`) **(verified)**; `Frame.restart` has **no** `by` check - it is safe only because `act` never routes to it **(verified)**; tests `test_hollow_body_devices.py:428-439`, `test_hollow_work_devices.py:506-518` | **no framework allow-list** (`devices.py:1157-1168`); the client renders any action/field. Player verbs may only free, stop, slow/ease, open, vent, rinse or sabotage; never start, restart, raise a rate, lengthen a hold or move anyone into a device; fields cosmetic only. Add the framework guard (offered + enabled + safe set) before 30 kinds |
| no device kills | per kind: `STOP_LOSS` 0.32 (`dev_cradle.py:48`), `BONE_FLOOR` 0.6 (`:49`), `DRAIN_FLOOR` 0.05, `FED_MAX` 0.45 for fed kinds (`devices.py:46`, `:951-955`); release valves `power_fail`, death frees the device, freeing | the framework kills on a body death event (`devices.py:958-961`); unfed held workers reach full thirst in ~10-16 game hours and dehydrate ~40 later unless rotated (needs a free cradle/berth). Add a framework vital floor (ease or release to a cradle/vine before dehyd, starve or blood loss limits) |
| creative mode (F4) | `hollow.player_hidden` (`__init__.py:52-59`) in `_look`, `on_alarm` (returns for `by = player`), screeches, the Maw's twitch, `on_block_broken` | any new reaction to the player goes through `player_hidden` or `on_alarm(..., by=player)` |
| the light rule (photosensitivity) | devices.js header; `test_hollow_devices.py` glow-step check (<= 0.25 a frame) | every glow via `toward(..., 0.2)`, pulses <= 2 Hz +-22% |
| mature setting | only picks the strong word of a `(plain, strong)` pair (`rating.mature`) | never branch content on it |

---------------------------------------------------------------------------------------------------------------------

## 4. Scaling the hive into a factory several times larger on several decks

### 4.1 The envelope the world allows

* **Decks**: floor blocks at local -15, -26, -37 (feet -14, -25, -36; halls up to 9-10 high; one slab can be a hall's ceiling
  and the next deck's floor); deepest cell -38 = world 13 at the lowest sited floor (51). A fourth deck needs the site
  minimum raised. Every deck joined to the ramp/vestibule by >= 2 stair runs (a jammed door or broken stair otherwise makes
  a pocket).
* **Footprint**: keep `W == D` (`transform` is centred only for a square footprint at rot 1/3). Growing under the 60x60
  courtyard first needs no siting change; growing to 100-160 across changes `HALF`, bounds, site checks and ~170-200 chunks
  per hive.
* **Surface**: the compound, gate (local north), pad, pens, quarters, Maw and the ramp's mouth can stay exactly as they
  are (they pass every test); `travel_spot`, the UFO pad and the site's `rot` assume the gate in the local north wall.

### 4.2 What must change, layer by layer

| row | area | today (anchor) | change | tests that pin it |
|---|---|---|---|---|
| G | generator | `W = D = 60`, `SKIRT 6`, `Y_MIN/Y_MAX -21/20`, `DEEP -15` (`hive_gen.py:31-35`); slot tables, `PATROL`, `GATE_X`, `CATWALK_X` (`:61-75`); `_Hive.bid` (`:142-152`); `spawn_points` (`:696-721`, y in (1, -14), x/z 3..56); room lists in `light()` (`:622-623`, `:646`) | a v2 module; per-deck tables; plan keys `gen`, `extent [x0,z0,x1,z1]`, `decks [{id, floor, feet, ceil}]`, `portals [{id, top, bottom, from, to}]` (the ramp is one), `links [[room_a, room_b, cell]]`, rooms per deck; lights per room automatically; spawn points per deck; dense storage (`array('H')` ids + `bytearray` meta over the extent, ~3 B a cell) and per-chunk column-slice compile | T |
| V | versioning | `_plan` (`manager.py:285-291`) | dispatch on `hive.get("gen", 1)`; v1 frozen | v1 test kept |
| S | siting | `choose_site(..., half)` (`site.py:68-76`), `_choose` (`:79-146`), `HALF = 34` (`manager.py:41`, already 2 short of the true 36) **(verified)**, `HIVE_TOP` (`site.py:17`), the F6 path (`manager.py:347-355`) | `HALF` from the plan's extent; exact water/road/site distances from `worldmap` segments (`:191-220`); a land-over-underground check over the extent (ceiling + margin); min/max floor height (also for F6); `_chunks_free` over the extent | `test_hollow.py:393-481` (F6 chunk window, crew activity) |
| P | stamping and memory | `compile_hive` (`stamp.py:75-138`), `HollowManager.plans`, `Stamper.hives` kept all session; `stamp_loaded` stamps every loaded chunk on the game thread | dense compile; drop the plan's blocks/columns/tiles after compiling; build at load off the game thread or lazily before view distance | `build_hive < 0.5 s` (`test_hive_gen.py:584`) |
| B | bounds and inside | core AABB (`manager.py:380-386`, `:139-143`); aliens out of the world sent home when outside `bounds` (`alien_mind.py:957-963`); captive "loose" logic, alarms, escapes | `bounds` from the plan's extent (every walkable cell, every deck) | `test_hollow_ufo.py:375` |
| R | routing | `_ramp_legs`/`route` (`alien_actions.py:863-895`); `level`/`waypoints` unused (`manager.py:145-160`) | deck index from y; a portal graph; legs per room/stair run with per-leg budgets; keep `route`'s contract (`self.via`, `max_nodes` per leg) | `test_hollow_holds.py:493` (`ramp_bottom`) |
| W | captives', crowns' and rescuers' walks | plain `go()` budgets (3.2) | the same legs (escape to the gate, crown to its seat and the vine, rescuers to a stand, the bolt) | world suites |
| D | radii | `HIVE_R 44`, `ESCAPED_R 140` (`manager.py:42-43`); alarm radius `HIVE_R + 8` (`:1444`); `cage_blame r = 60` (`hooks.py:350`); logistics `WATCH_R 96` and an item sweep **60 in 3D** round the surface centre, one gullet (`logistics.py:23`, `:115-116`), nearest belt within 6 (`:84-102`); gallery stands all face local S (`gallery.py:37`, `:60-63`); guard posts (`alien_mind.py:406-414`); `PATROL` (`hive_gen.py:74`) | all from the plan: reach > the farthest walkable cell, `ESCAPED_R >= HALF + 40`; several belt lines need several gullets in logistics; per-stand facing | |
| A | activation and snapshots | horizontal 72 m, nearest first, cap 88 (`manager.py:1134-1157`) **(verified)**; near beat by horizontal distance < 220 (`:1021`); snapshots 3D 72 m (`npcs.py:5636-5637`) | weight vertical distance / prefer the player's deck and what the player can see; keep the cap | `test_hollow.py:393-481` |
| O | out-of-world occupants on screen | the browser animates only occupants in the snapshot; a device whose occupant is not live looks empty | a tile-borne occupancy look (e.g. `st` carries a body-less "occupied" state the visuals can show) or a cheap stand-in figure; at least `client_tile` must carry `hdev` tiles (7.3) | |
| M | minds' throughput | 2-4 Keepers; one order per captive; orders stale after a game day; the watched hive never empties pens or staffs by order (`cantor.py:229`, `_rested` `:267/279`) | more Keepers or conveyors of people (racks, tubes) as devices; per-deck Keepers; staffing and pen moves also in the world; orders with a condition-aware fallback | `test_hollow_aliens.py` |
| F | framework v2 | no verb allow-list (`devices.py:1157-1168`); no vital floor (`_body` `:937-965`); `on_free` skipped by `release_record` and `put_record`'s cleanup; `release_record` never takes a crown off; per-kind tables in ~15 sites | the guard; the vital floor; `on_free` on every release path; crown cleanup out of the world; the per-kind contract (2.9); kind indexes in `Devices` (by kind, by "needs a chore") so castes do not scan every device every decision | new guard tests G1-G9 |
| C | client | `client_tile` drops `hdev` (`chunk.py:31-55`) **(verified)**; `on_join` sends only the hive list (`manager.py:1250-1251`) **(verified)**; global LOD radii; no build budget; no instancing across devices; panel rebuilds controls on every refresh (`devpanel.js:94-112`) **(verified)** | the `hdev` branch (or a join push); per-kind radii and `at`; a build budget; instancing for repeated kinds; deck culling; panel v2 built once per spec signature, updated in place (see 6.3) | `test_hollow_devices.py` |
| E | economy and server load | far beat record I/O; three device scans per beat; power balance O(devices) | a device-work cursor (round robin, per-device `dt`), an I/O queue with a cap per beat, incremental power sums at 400+ devices | `bench`-style probes |
| T | tests | `test_hive_gen.py`: `BOX = (-10, 69)` (`:53`), bounds (`:252-254`), terrace formula and column count (`:269-272`), every kind in every hive (`:295-296`), spawn >= 30 / spread >= 30 / **exactly two y levels** (`:320-325`), dynamo volume y -14..-7 (`:352-354`), berth foot at -14 (`:367`), `WALK_IN` (`:419`), `y in (1, -14)` (`:477`), sealed `2..W-3` (`:480`), deep list (`:502-509`), comparison window `-2..W+1` (`:510`), light box `(-8,-22,-8)..(67,12,67)` (`:518`), header `w == d == 60, skirt 6` (`:570-571`), `< 0.5 s` (`:584`); `test_hollow_devices.py` line layout | generalise from the plan (floors from `decks`, boxes from `extent`, one spawn point per deck at least, a per-doctrine kind table, the device's own floor for per-kind checks); a v2 test; a grid in the client test | |

### 4.3 Risks, ranked

| rank | risk | likelihood / impact | evidence | mitigation |
|---|---|---|---|---|
| 1 | old saves corrupted by a changed generator | certain if unversioned / severe, permanent in players' saves | 0.1; touched chunks never re-stamped | v1 frozen, `hive["gen"]`, v2 for new hives only |
| 2 | a content boundary slips through one of 30 new kinds (a harmful panel verb, a death, an intimate part written directly, a banned word in a label or client string) | high / severe | no framework allow-list; no framework no-kill floor; `touches` the only filter; client/docs unscanned | framework guard + vital floor + G1-G9 before the first new kind |
| 3 | navigation fails at depth (aliens stuck, captives' escapes and crowns' walks failing, Keepers' orders going stale) - no test exercises runtime routing on decks | high / high | 0.5; 10,460 nodes today; 500 a tick for the world | plan portals + legs everywhere a walk starts; a runtime routing test per deck |
| 4 | client and server cost (2-3.5k draws; far beats > 50 ms; 187 MB per hive with naive carve) | high / high | 3.4 | instancing, deck culling, build budget; amortised beats; dense blueprint |
| 5 | the factory looks empty: most occupants out of the world, their devices drawn empty; panels of far devices show "beyond your sight" | high / high for "stunning" | 0.8; the tour already shows empty devices | deck-aware activation; tile-borne occupancy looks; `client_tile` fix |
| 6 | per-kind wiring missed (kinds never rotated, never staffed, `med` never recovering, events dropped, will flags unread) | high / medium | 2.8; dead words and theatre flags exist today | per-kind contract (2.9), registry-sync guard (G8), the checklist |
| 7 | world fit (lava at <= 9, caverns 7-35, water band 42-47 above the decks, lining exposed under valleys beyond the walls, F6 at any height) | medium / high | 3.1 | depth budget, exact water checks, land-over-underground check, F6 guard |
| 8 | power cliff: 30+ kinds drawing power; when lumen runs out `power_fail` releases every powered device at once | medium / medium | 5.1 | a draw budget, graded responses, not a single cliff |
| 9 | test suite cost and brittleness (constants, 30-hive every-kind matrix, client layout) | certain / medium | row T | generalise; split; per-doctrine table |
| 10 | panel v2 regressions (drag replaced, two-click free disarmed by refreshes) | medium / medium | `devpanel.js:94-112` | build once, update in place |

---------------------------------------------------------------------------------------------------------------------

## 5. The economy today and the gaps a synergistic factory must fill

### 5.1 The ledger and the formulas

| resource | made by | spent by | read by (behaviour) |
|---|---|---|---|
| power 0..1 | Lumen Dynamo: 0.35 per walker on her feet (`manager.py:1044-1047`); lumen covers any deficit | `need = 0.02 + sum(draw x occupied slots)` (draws: memory 0.03, frame 0.02, berth/maw/echo 0.01, cocoon/cradle/loom 0.005, organ/dynamo/fixtures 0) | every kind's rate thresholds; `power_fail` at the 0.05 crossing; crown grip; Wright restart gate (> 0.15); wheel-first staffing (< 0.6 crowns, < 0.95 Cantor) |
| lumen (int, starts 12) | +1 per frame gem (`dev_frame.py:370`) | ~1 per ~120 clock s of **any** deficit | the deficit; the Cantor staffs the wheel at < 8 |
| gems, geodes, parts (items) | frame (a gem per 250 ml), cocoon (1-4 per crack after up to 48 held hours), loom (a part per seat-hour) | **nothing** | vaults; `stats`; `hive["parts"]` (write-only) |
| money, stolen items | strips, hauls | **nothing** | vaults, `hive["money"]` (write-only) |
| gel | Nutrient Vine pods, refill over 2 game h, free | a meal or a bowl (0.2 pod) | pens' and crowned workers' hunger |
| faces | +1 per Memory Loom session | the skin vat (a Mask's new face) | Masks' lure missions |
| known towns, lures (+voice) | Seekers, Memory Loom, the Maw's scan, Echo Cistern | | mission targets, a Mask's lure story |
| `known_places` | Memory Loom | **nothing** | |
| reach 0..1 | Choir Organ voices: want `0.25 + 0.15 x voices` with a living Cantor, else 0.1 | succession -0.2 | ship range `400 + 1600 x reach`, beam/raid odds, ships need > 0.35, crown grip |
| alarm 0..1 | freed +0.35, rescue +0.35, escape +0.2, screech +0.3, halt +0.05, jam +0.1, broken chord +0.05, a death +0.5, broken blocks | decays 1/600 per clock s | **only two screech gates** (minds react to alarm *events*, `on_alarm`) |
| stock (captives) | missions (ships, raids, lures), prefill | escapes, rescues, deaths | `capacity_left > 0` gates takings |
| condition (`med`) | devices wear it | the cradle (x3), outside drift | Cantor rotation |

```python
# manager.py:1037-1060 (verified)
made = sum(0.35 * min(occupants, round(st.spin / 0.25)) for each dynamo not jammed and not broken)
need = 0.02 + sum(Kind.draw * occupied slots)
if made < need and lumen > 0:
    burn = min(lumen, max(1, ceil((need - made) * dtc / 600)))
    if dtc >= 1 and random() < min(1, dtc / 120): lumen -= burn
    made = need                                   # covered in full whether the burn happened or not
power = clamp(power + (made - need) * dtc / 300)  # falls only once the lumen is gone; power_fail at the 0.05 crossing
reach += (want - reach) * min(1, dtc / 200);  alarm = max(0, alarm - dtc / 600)
```

Worked balance (a large labour hive, measured): need 0.18; four walkers make 1.4: power pinned at 1.0. One walker covers
the whole hive; with no walker and no lumen power falls from 1.0 to 0.05 in ~32 game hours.

### 5.2 The loops that exist

frame plasma -> gem -> lumen -> covers deficits -> power -> every rate; dynamo walkers -> power; organ voices -> reach ->
ships, raids, crown grip -> takings -> stock; Memory Loom -> known towns (missions), lures and faces (Masks) -> takings;
Echo Cistern -> voiced lures; cradle -> rested stock -> every device; the Cantor's rotation every 30 s ties wear to
recovery. Resistance has economic weight in a few places: resisting at the loom slows parts, shielding slows the Memory
Loom (fewer lures/faces later), silence slows the Echo Cistern, breaking the chord raises the alarm.

### 5.3 Dead ends, traps and bugs (all from the code)

* No sinks: gems, geodes, parts, money, stolen items end in vaults the hive never reads; `parts`, `money`, `stats`,
  `known_places` are written and never read by a decision **(verified)**.
* Lumen is a nearly free battery: any deficit covered in full while lumen > 0; the burn ignores the deficit's size and is
  step-size dependent (a 1200 s step burns 1 where sixty 20 s steps burn ~10).
* Power is rarely scarce (one walker covers a large hive); organ, dynamo, fixtures, ships, missions, skin vat draw nothing.
* The hive never repairs (`broken` is never cleared **(verified)**), never builds, never dies (`hive["dead"]` is never set
  True for a hive **(verified)**); reach decays only by succession; the doctrine is fixed at founding.
* Rotation and chores are hard-coded per kind name; `since` (time in a device) is computed and unused (`cantor.py:196`).
* Pen capacity has **three** values: 2 per pen in `_prefill` and in the test's bounds (`manager.py:478`,
  `test_hollow.py:189`), 3 in the blueprint and for Keepers (`SLOTS["pen"]`, `PEN_ROOM` `alien_actions.py:40`), 9 (every
  cell) in `_capacity_left`, which gates takings (`cantor.py:285-288`) **(all verified)** - so takings continue while
  Keepers find the pens full.
* No power check at entry; `power_fail` fires only on the downward crossing (someone put in afterwards stays held; a
  crown put on below 0.05 is taken off again each second).
* Unfed held workers (0.4).
* The Cantor's memory branch bug (7.3).

### 5.4 What a synergistic factory economy must add (and where it attaches)

1. **Inputs between devices**: a hive-side stock (`hive["stock"][key]`, saved with the hive, read with defaults) or a vault
   read (does not exist); producers keep the tray-on-device pattern (loom `st.tray`, `collect`) so a carrier chore moves
   goods; consumers draw in their `work()`. Attach: `Kind.work`, `logistics.store`, a new read API in `logistics.py`.
2. **Real scarcity**: a power budget the new kinds' draws actually press on (and consumers that are not free: ships,
   missions, the skin vat, the Memory Loom); a lumen burn proportional to the deficit; graded brown-outs per deck instead
   of one hive-wide cliff. Attach: `_hive_beat` step 1, `Kind.draw`, `power_fail`.
3. **Needs that drive priorities**: the Cantor reading shortages (stock of a product, power, lumen, reach, alarm, capacity)
   to rotate, staff, raid or slow; per-captive history (who resists where, time in device) feeding where she goes next.
   Attach: `cantor.decide`, `_stock`, `_staff`, `_missions`; per-captive notes on the index mirror (JSON).
4. **Alarm with consequences**: the level gating patrols, Keeper behaviour, sealing decks, slowing missions - not only two
   screeches. Attach: `alien_mind` caste functions, `on_alarm`.
5. **Maintenance and decay**: wear and repair of devices (a Wright job that clears a fault; `broken` today is forever),
   so player sabotage has a recoverable cost and Wrights have rounds. Attach: `Kind.work` fault state, `service` contract.
6. **Logistics geometry**: several belt lines and gullets per deck; the 60-block 3D sweep and the 96 watch radius from
   the plan; people-moving devices (racks, conveyors) to relieve Keeper throughput. Attach: `logistics.py:84-143`.
7. **Feeding and recovery as part of the chain**: gel production with inputs, a feeding path for unfed labour, recovery
   stations whose capacity bounds the whole cycle (today only cradles/berths). Attach: `fed`, `holds._assign`,
   `dev_vine`, the Cantor's exits.
8. **Every new resource end to end**: initialise in `_found`, default on read, a writer, a reader that changes behaviour,
   `manager.debug` (`:1303-1325`), JSON only, closed form over `dtc`, the same result in the background, I/O counted.

---------------------------------------------------------------------------------------------------------------------

## 6. Emergent and scripted behaviour, and what that means for new devices

### 6.1 Emergent today (decided from what a mind knows, no script)

* **The captive**: every second a competition of scored modes from her temperament (tags, stats, values), her body (pain,
  energy, sedation, consciousness, blood loss, temperature), her device's toll (`med`), time held, hope, and the company
  (which caste is near and whether it is doing something to her, kin and townswomen held nearby, someone from outside),
  with noise, hysteresis, variety and wear-out (`captive_mind.py:661-884`). Two women in the same device differ and change
  over days.
* **Closed loops** through devices: resisting the loom -> slower hands -> crown pulse -> will knocked back; shielding ->
  slower reading -> fewer lures and faces; silence at the cistern -> weaker lures; breaking the chord -> alarm; the
  cradle's hush accumulates -> less resistance, less hope; hope flares at a human face and ebbs with the days; the scar
  outlives the hold (flashbacks).
* **The castes** choose from drives (each unit its own), perception (`_look`), polled device states, claims and alarms;
  brains learn per-unit habits (`ai/brain.py:589-660`).
* **The hive**: the Cantor rotates on `med` and the hive's needs (power, lumen, capacity, known towns); the economy's
  loops (5.2); rescue chains (a call for help -> a guard -> a rescue intent -> noisy work at the stand -> a Sentinel
  converges) and the tether's moods setting a Keeper's pace.

### 6.2 Scripted or hard-coded today

* Per-kind `if/elif` chains in ~15 sites (2.8); fixed thresholds and chances (rotation limits, berth 15%, pens 30%,
  looms 25%); doctrine lists; time in a device never weighed.
* **The hive never reacts to a captive as a person**: no alien reads her mode, fear, will or health beyond `med`; nobody
  calms a frantic woman, answers a plea, moves a breaking voice or remembers who fights; only the loom's crown punishes,
  mechanically.
* Devices never ask; minds poll. Event words a mind does not know are dropped (dead today: organ `hum`, `breathless`,
  `break`; dynamo `walk`; memory `shield`, `read`; echo `silence`, `voice`); will flags written and never read (the
  dynamo's `resist`, the memory's `dazed`) **(verified)**.
* Captives never act together, free one another or share what they learned; the watched and unwatched hive follow
  different rules (pens, staffing, instant moves out of the world); lines are table picks by mode/event.
* The level of alarm, `parts`, `money` drive nothing.

### 6.3 Design rules for new devices (so "sentient means sentient")

1. **State, not timers.** A device's effect is a closed-form function of continuous state (`med` fields, `st`, the hive's
   power/resources, her will flags); every phase change that matters to anyone is an event word in `EVENTS` or visible
   in `st` for the castes to poll.
2. **Her will must bite.** Every new resisting mode writes a flag the device **reads** (with a background constant for
   out of the world), and the result is visible to others (`st`, output, alarm) - no theatre.
3. **The castes must perceive her.** Open the unused signals to alien decisions: `ah["m"]` (her mode), the will flags,
   fear, `cm.hope`, `hollow_scar`, time in a device, per-captive history. A Keeper who quiets a panicking woman, moves a
   woman who keeps breaking the chord, or reports a resister to the Cantor is emergent if it is a scored candidate from
   what the alien sees - the content rules still apply (no kill, non-intimate parts, neutral poses, nothing sexual).
4. **Service by contract, not branches**: `service()`/`do_service()` (2.9) so Wright/Drone/Keeper candidates come from the
   device; claims `"dev:<id>"`; an unseen fallback in `work` for every chore.
5. **Background equivalence**: everything a device does in the world has a `bg` counterpart (closed form, index-only);
   the hive must behave the same whether the player watches - including pens and staffing, which today differ.
6. **Interactions between captives** are a gap worth filling with devices that put women within sight/earshot of each
   other (whisper, comfort, shared knowledge), through the existing `fel` percepts and `_people`.
7. **Rates of speech and effects**: one routine line in the world per 1.2 s (`_VOICE`); real-time floors for anything a
   fast clock would spam; a device that speaks for her sets `line_t`.
8. **Player controls like the Display Stand's** must stay inside the harm rule: rich *cosmetic* controls (colours, mist,
   glow, hum volume, sway, light; presets; live notes and gauges computed by shared pure maths as `display_pose.js` <->
   `display_cfg.py`) and *protective one-way levers* (halt, ease to a floor, vent, rinse, open, jam/sabotage, free) with
   reasons when disabled. Each new field type needs server `clean_cfg` support; each lever raises the alarm through
   `on_alarm(..., by=player)` so the hive answers and creative mode stays silent.
9. **Aliens at work are drawn**: `anim: "work"` has no case in `person.js` (`alien_actions.py:1955`, `:2044`) - operator
   animations (tending, loading, probing) need server anim names and person.js cases.

---------------------------------------------------------------------------------------------------------------------

## 7. Open questions, and where the maps disagree

### 7.1 Disagreements settled against the code

| topic | the maps | the code | so |
|---|---|---|---|
| panel open distance | client map: 6 m (`USE_R`); framework/tests/layout: 7 m | `open_panel` refuses beyond `USE_R + 1.0` = **7 m** (`devices.py:1061`); acts/cfg within `PANEL_R` 9 m (`:1147`) **(verified)** | 7 m to open, 9 m to act; the browser closes at 9 m |
| `client_tile` lines | `chunk.py:31-53` vs `:31-55` | the function spans `:31-55` and has no `hdev` branch **(verified)** | the gap is real; docs/hollow.md:143 is wrong |
| the Cantor's memory branch | economy: a bug (verified by a script); framework/minds: describe it as intended ("read -> the doctrine's wants") | `elif kind == "memory" and (sm...read) or (n is not None and (n.d...read))` parses as `(kind == "memory" and A) or B` (`cantor.py:210`) **(verified)**: any read woman in the world, in any device whose earlier branch did not match (a frame below 0.55, a cradle not yet rested, a berth, an echo...), gets a "read" order every 30 s | a bug; fix with brackets before adding kinds |
| near beat cadence | framework: ~once per real second; economy: measured 0.5-1 Hz | a real-time gate of 1.0 s (`tick_n * 0.05`) **and** a clock gate `now - last < 1.0` with floats (`manager.py:998-1029`) **(verified)**: at scale 1 about half the near beats slip a second | 1-2 real s; harmless because rates are closed form; never assume exactly 1 s |
| the Cantor's cadence | minds: every 30 clock s; economy: 40 s far | checked only inside a beat (`manager.py:1080-1087`) **(verified)**: 30 s near, 40 s far (beats every 20 s) | |
| pen capacity | economy: two definitions; layout: two sources of truth; tests: "2 per surface pen" | **three** values: 2 per pen (`_prefill` `manager.py:478` and the test `test_hollow.py:189`, every pen, not only surface ones), 3 (`SLOTS["pen"]`, `PEN_ROOM`), 9 = every cell (`_capacity_left` `cantor.py:288`) **(verified)** | decide one meaning before the factory adds pens |
| `Frame.restart` "alien-only" | framework/economy: alien-only; tests: trusts its callers | no `by` check (`dev_frame.py:378-391`); safe only because `act` accepts only `halt` (`:411-413`) **(verified)**; `HollowTend._do("restart")` hard-codes `dev_frame.restart` for any device (`alien_actions.py:2053-2061`) **(verified)** | new hive-only methods should check `by` (defence in depth) and the Tend dispatch must go by kind |
| `conscious_floor` | framework: "dormant" | no kind sets it; if > 0 the floor applies always because `rt["faint"]` is never set (`devices.py:956-957`) **(verified)** | a device using it would also stop her fainting |
| `H.waypoints`/`H.level` | minds: part of the routing that assumes one ramp; layout: no callers | no callers outside `manager.py` **(verified)**; live routing is `route`/`_ramp_legs` with a different threshold (y-4 and inside+2 vs y-5) | generalise `route`; `waypoints` can be replaced |
| activation and snapshots | "within 72 m" (minds), "horizontal only" (economy) | activation horizontal (`manager.py:1150`), snapshots 3D (`npcs.py:5636-5637`) **(verified)** | people on other decks are activated as if beside the player but may fall outside the snapshot |
| Echo Cistern double speech | minds: likely | `dev_echo.tick` calls `npcs.say` (`dev_echo.py:115-125`), which never sets the mind's `line_t` (`npcs.py:4781-4786`); the `speak` event then lets `_event` say an `echo.speak` line when `_can_say` (`captive_mind.py:426-427`, `:1116-1117`) **(verified by reading)** | two lines in the same second (the second overwrites the bubble); fix with `line_t` |
| the frame's panel meter | client map: inverted | `OWN.frame = ['plasma', 'Plasma deficit', ..., v > 0.6]` (`devpanel.js:47`) while the server sends `plasma = 1 - deficit` (`devices.py:1084`) and the true deficit as `vit.deficit` (`dev_frame.py:438`) **(verified)**; the label is pinned by `test_hollow_devices.py:600` | switch the key to `deficit`, keep the label |
| HALF | layout: 2 short of 36 | `HALF = 34` "(footprint 60 + skirt 6, halved, plus a margin)" counts the skirt once; the reach is 30 + 6 = 36 (+14 blight) **(verified)** | derive from the plan |
| the kind count | docs: "thirteen"; framework: 14 registered | 14 entries in `HOLLOW_DEVICE_DEFS` and 14 `KIND` entries in devices.js; 13 `dev_*` modules **(verified)** | the docs count modules |
| lumen burn arithmetic | economy: a 1200 s beat burns 1 where "twenty 20-s beats" burn ~10 | burn chance `min(1, dtc/120)`, amount `max(1, ceil(deficit x dtc / 600))` (`manager.py:1050-1054`) **(verified)**: 1200 s is sixty 20 s beats at 1/6 each, ~10 burns of 1; one 1200 s beat burns `ceil(2 x deficit)`, i.e. 1 for any deficit under 0.5 | the ~10 is right ("twenty" is a slip); the step-size dependence is real |
| run times | `test_hive_gen.py` 47.7 s vs 40.1 s | machine noise | |

### 7.2 Docs that disagree with the code (fix with the factory work)

* `docs/hollow.md:143` "`client_tile` passes it on" - it does not.
* `docs/hollow.md:808` "`ah["resist"]` (the loom and the wheel: the crown punishes)" - `dev_dynamo.py` never reads `resist`.
* `docs/hollow.md:812` "dazed after the Memory Loom" - `ah["dazed"]` is set (`dev_memory.py:257`, `:307`) and never read on
  release.
* `dev_loom.py:129` comment assumes the crown walks a held worker to the vine - the crown's step returns while she is held.
* `devices.py` docstring mentions `captive_mind.on_event` - no such function; events arrive as `captive_mind.tick`'s argument.

### 7.3 Pre-existing bugs worth fixing first (each is small; each gets worse with 30 kinds)

1. The Cantor's memory branch precedence (`cantor.py:210`).
2. `client_tile` has no `hdev` branch (`chunk.py:31-55`); nothing pushes device states to a joining browser.
3. The panel rebuilds every control on every refresh (`devpanel.js:94-112`), disarming the two-click free and replacing a
   dragged slider; the server re-sends the panel on every push of that device (`devices.py:408-411`).
4. The frame's panel meter shows the remaining plasma as the deficit (`devpanel.js:47`).
5. The Echo Cistern speaks twice (`dev_echo.py:115-125` + `captive_mind.py:1116-1117`).
6. `HollowTend._do("restart")` is frame-only (`alien_actions.py:2053-2061`).
7. `release_record` skips `on_free` and the crown; `put_record`'s cleanup skips `on_free` (`devices.py:504-568`, `:721-774`).
8. Three pen capacities (5.3).
9. The flaky crown check `test_hollow_people.py:500` (random glow phase `web/js/person.js:797`).

### 7.4 Open questions for the design (not settled by code)

1. **Extend or replace?** The owner asks to expand "the current laboratory". Old hives cannot be safely upgraded (3.5):
   is the factory for new hives only, or is a migration (evacuate, rebuild records, re-stamp untouched chunks) wanted?
2. **Size**: grow under the 60x60 courtyard only (no siting change, ~3 decks) or 100-160 across (siting, bounds, chunk
   counts)? Raise the site minimum for a fourth deck?
3. **Which kinds does every hive build?** All ~45 in every doctrine x size (footprint cost) or a per-doctrine table
   (and a test that checks the table)?
4. **The safe-verb list** for the framework guard: free, halt, ease, vent, rinse, open, jam... - which, and how does an
   "ease" lever bound itself (to a floor, never above the current rate)?
5. **Out-of-world occupants on screen**: tile-borne occupancy looks, stand-in figures, or a higher activation budget near
   the player's deck?
6. **Panel v2 protocol**: which new field types (enum/radio, swatches, sections, notes, presets) and their server
   `clean_cfg`; per-kind gauges from shared pure maths?
7. **The economy's consumers**: what consumes gems, parts, cells, money; new resources; should hives repair, grow, die?
8. **New items** for outputs (only existing keys are allowed today: adding items means `items.py`, sprites, tests).
9. **New `hold.m` modes and poses**: each costs docs + `DOC_MODES` + `MODES` + a pose case + tests; how many new looks?
10. **A framework vital floor**: release to a cradle or ease the device - which, and at what thresholds?
11. **Keeper throughput**: more Keepers per deck, or devices that move people (racks, conveyors) as part of the factory?
12. **Fix the pre-existing bugs (7.3) first** or alongside? (They touch the same code the factory changes.)

---------------------------------------------------------------------------------------------------------------------

## Appendix A. What was re-read in the code for this brief (all at 6405742)

`devices.py:38-56` (constants, `CROWNED`, `_INTIMATE`), `:352-378` (`make`), `:380-425` (`tile`, `touch`, `push`,
`_on_chunk`), `:937-965` (`_body`), `:1053-1070` (`open_panel`), `:1078-1100` (`vit`), `:1127-1170` (`on_message`),
`:1206-1218` (`power_fail`), `:721-775` (`release_record`: no crown, no `on_free`); `chunk.py:25-60`; `sim/world.py:265-326`;
`manager.py:36-52`, `:133-162`, `:209-235`, `:285-298`, `:330-342`, `:474-520`, `:966-1131`, `:1134-1160`, `:1250-1264`;
`cantor.py:185-233`, `:283-292`; `hive_gen.py:28-72`, `:282-312`, grep of section anchors; `site.py:115`; `npcs.py:63-73`,
`:4781-4797`, `:5630-5642`; `hooks.py:200-212`; `alien_actions.py:128-180`, `:860-898`, `:2048-2096`; `alien_mind.py:501-556`;
`dev_frame.py:376-440`; `dev_dynamo.py:155-216` (and no `resist` anywhere in it); `dev_echo.py:100-135`; `dev_loom.py:124-134`;
`holds.py:1880-1898`; `captive_mind.py:426-448`, `:1066-1122`, table anchors; `dev_basic.py` flags; `blocks.py:818-852`;
`devpanel.js:44-52`, `:92-114`; `devices.js:1729-1740`, `KIND` count, `DEVICE_KINDS`; `poses.js`, `textures.js`, `fx.js`,
`tether.js` anchors; `tests/test_hollow.py:40-48`, `:112-131`, `:186-208`; `tests/test_hive_gen.py:290-300`, `:470-482`;
`tests/test_hollow_devices.py:190-201`, `:600`; `docs/hollow.md:137-150`, `:800-816`; `git ls-files` (148 tracked `.pyc`).
No Python was run for this brief.

## Appendix B. Constants quick reference

| constant | value | where |
|---|---|---|
| `ADULT`, `TARGET_SEX` | 18.0, "f" | `hollow/__init__.py:13-14` |
| `PANEL_R`, `USE_R` | 9.0 (act, close), 6.0 (+1 to open) | `devices.py:42-43` |
| `PUSH_MIN`, `FED_MAX`, `CROWNED` | 1.2 real s, 0.45, ("loom", "dynamo") | `devices.py:44-52` |
| `STOP_LOSS`, `BONE_FLOOR` | 0.32, 0.6 | `dev_cradle.py:48-49` |
| `OUT` (per game day) | plasma -0.25, strain -0.2, hoarse -0.2, hush -0.15, bone +0.05 | `dev_cradle.py:52` |
| `IN_CRADLE` | plasma -0.75, strain -0.6, hoarse -0.6, hush up, bone up | `dev_cradle.py:314` |
| `ACTIVE_R`, `HIVE_EXTRA`, `MAX_ACTIVE` | 72 (horizontal), 40, 48 | `manager.py:38-39`, `npcs.py:67` |
| `HALF`, `HIVE_R`, `ESCAPED_R` | 34, 44, 140 | `manager.py:41-43` |
| `CANTOR_EVERY`, `FAR_EVERY`, `NEAR_EVERY`, near radius | 30, 20, 1 clock s; 220 (horizontal) | `manager.py:44-46`, `:1021` |
| `PREFILL`, crews | 0.20-0.40; 12/19/25 | `manager.py:51`, `hollow/__init__.py:31-35` |
| `PATH_BUDGET`, `SITU_BUDGET` | 500, 260 per tick | `npcs.py:71-72` |
| snapshot radius | 72 m (3D) | `npcs.py:5636-5637` |
| `GAME_HOUR`, `GAME_DAY` | 50, 1200 clock s | `life/memory.py:47-48` |
| blueprint | `W = D = 60`, `SKIRT 6`, `Y_MIN/Y_MAX -21/20`, `DEEP -15`, `SLOTS {dynamo 3, pen 3}` | `hive_gen.py:31-35`, `:50` |
| `PEN_ROOM` | 3 | `alien_actions.py:40` |
| client LOD | build 64, free 80, attachments 48, hidden 72 (3D to `at`) | `devices.js:26-29` |
| logistics | belt 1.1 b/s, `WATCH_R` 96, `Q_MAX` 400, sweep 60 (3D) | `logistics.py:22-24`, `:116` |
| crown | `CROWN_PACE` 1.35 m/s, `GRIP0` 0.85, `POWER_FAIL` 0.05 | `holds.py:70-73` |
| nav | half-width 0.3, `STAND_H` 1.8, `DUCK_H` 1.45, `STEP` 0.6 | `ai/nav.py:21-26` |
| world | `H` 128, `SEA` 48, `WATER` 47, site floor >= 51, lava <= 9 | `chunk.py:21`, `worldmap.py:14-16`, `site.py:115`, `terrain2.py:359-360` |
