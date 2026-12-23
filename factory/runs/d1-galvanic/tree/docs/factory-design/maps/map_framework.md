# Map: the Hollow device framework (server side)

Repository `/home/user/sentient_npc_worldsim_xxx_medacurt`, branch `claude/bold-tesla-5qkxg2` at `6405742`. Every path below
is relative to the repository root and every `file:line` is at that commit. Read-only survey. Where this map says
"verified", the claim was checked by importing the code (`PYTHONDONTWRITEBYTECODE=1`) rather than only by reading it.

Contents
1. Vocabulary, units, threads
2. Files and load order
3. Hard rules and where the code enforces them
4. Blocks (ids 452-484)
5. The device record (and the blueprint spec it comes from)
6. The `Kind` contract: attributes, hooks, extension methods
7. Occupancy: put / put_record / transfer / _let_go / release / release_record, and the three mirrored records
8. The tick path (in the world, coming back, in the background)
9. Power
10. The panel and its message protocol
11. Tiles: tile / touch / push / _on_chunk (and a gap: chunk payloads drop `hdev` tiles)
12. Breaking a device
13. Persistence
14. Body fields the devices act on (`sentient/life/body.py`)
15. `med` fields, the blood clock, drift, the Cantor's thresholds
16. The captive mind's interface with devices
17. Holds that meet devices: the crown, the tether, `CROWNED`
18. Logistics (belts, gullet, vaults) and the gallery (display stands)
19. The fourteen kinds, one by one
20. Where the rest of the hive names device kinds (every place a new kind must be wired in)
21. How to add a new kind: the checklist, and a worked example
22. Pitfalls and invariants
23. Constants quick reference

---------------------------------------------------------------------------------------------------------------------

## 1. Vocabulary, units, threads

| name | what | where |
|---|---|---|
| `H` | the `HollowManager` (`session.hollow`) | `sentient/hollow/manager.py:63` |
| `hive` | a hive record dict, `H.hives[hid]` (saved in `hollow.json`) | created `manager.py:368-376` |
| `dev` | a device record dict, `hive["devices"][dev_id]` | `devices.py:352-378` |
| `k`, kind | the singleton `Kind` instance, `devices.KINDS[kind]` | `devices.py:53-59` |
| `n` | an NPC object in the world (`n.d` its record dict, `n.body` a `life.body.Body`, `n.mind`) | `sentient/life/npc.py` |
| `nid` | an NPC id | |
| `sm` | the NPC index entry, `H.s.npcs.index[nid]` (always in memory, saved) | |
| `ah` | `n.d["ahold"]`, the hold record (saved with her) | built `devices.py:473-475`, `538-539` |
| `rt` | `n.ahold_rt`, the hold's runtime dict (never saved) | `devices.py:818-824` |
| `med` | the captive's lasting body state: `n.d["med"]` in the world, `sm["med"]` out of it | section 15 |
| `cm` | `n.hollow_cm`, the captive mind's transient state (never saved) | `captive_mind.py:300-307` |

Units (get these right or every rate is wrong):
* `now` in every hook is `H.now()` = `s.clock.t`, **clock seconds**. `GAME_HOUR = 50.0` clock s, `GAME_DAY = 1200.0`
  (`sentient/life/memory.py:47-48`). At `clock.scale == 1` a game day is 20 real minutes (`sentient/sim/clock.py:9`); the
  admin can raise `clock.scale`.
* `dt` in `update_held` and actions is **real seconds** (0.05 per tick, 20 Hz). `dtc` in `Kind.tick/bg/work/catch_up` is
  **clock seconds**. `s.tick_n * 0.05` is real time (used for real-time floors: `_ready()` in dev_loom/dev_organ/dev_echo/
  dev_dynamo, the Maw's phases, `PUSH_MIN`).
* Rates in the kinds are "per game hour": `h = dtc / GAME_HOUR`.

Threads: everything in this map runs on the game thread. Browser messages are queued (`session.on_message`,
`sentient/sim/session.py:494-495`) and handled by `Session._handle` (`session.py:509-521`) on the game thread; the only
other-thread entry is `HollowManager.http_get` (`manager.py:1276-1301`), which only reads.

## 2. Files and load order

| file | lines | role |
|---|---|---|
| `sentient/hollow/devices.py` | 1237 | the framework: `Kind` (99-206), `Held` action (210-246), `Devices` (250-1218), `load_kinds` (1222-1237, called at import 1237) |
| `sentient/hollow/dev_basic.py` | 234 | every kind's bones (label, noun, pose, slots, flags, `body_at`, `touches`), registered first |
| `sentient/hollow/dev_cradle.py` | 446 | the Hush Cradle **and** the shared body bookkeeping (blood clock, drift, `since`, `shown`/`tell`, `every`, `sedate`...) lines 46-290 |
| `dev_berth.py` 139, `dev_frame.py` 443, `dev_cocoon.py` 251 | | the other three "body" kinds (import helpers from dev_cradle) |
| `dev_loom.py` 257, `dev_memory.py` 428, `dev_organ.py` 186, `dev_dynamo.py` 227, `dev_maw.py` 213, `dev_echo.py` 222, `dev_vine.py` 94, `dev_fixtures.py` 209 | | labour/mind kinds and fixtures (skinvat, rest, nexus) |
| `sentient/hollow/holds.py` | 2387 | tow tether + thrall crown (the *mobile* holds; `Tethered`, `Crowned`), `update_carried` |
| `sentient/hollow/logistics.py` | 143 | belts, gullet, vaults (`H.logi`) |
| `sentient/hollow/gallery.py` | 333 | the hive's NPC Display Stands (not devices: `n.d["display"]`) |
| `sentient/hollow/manager.py` | 1454 | founding, the beat (power, reach, `devices.work`), take/strip/mark/unhook, first_station, persistence |
| `sentient/hollow/hooks.py` | 512 | where npcs/brain/snapshot/percept/menu reach the Hollow |
| `sentient/hollow/captive_mind.py` | 3132 | the mind of anyone in any device (modes, events, will, lines) |
| `sentient/hollow/cantor.py` | 587 | stock rotation by `med` thresholds, staffing, missions |
| `sentient/hollow/hive_gen.py` | 779 | blueprint: where devices go (`_Hive.device`, `build`) |
| `sentient/hollow/stamp.py` | 328 | blueprint into chunks (incl. the initial `hdev` tiles) |
| `sentient/world/blocks.py` | | Hollow blocks 762-848 |
| `sentient/life/body.py` | 614 | physiology the devices act on |

Load order (`devices.load_kinds`, `devices.py:1222-1234`): `dev_basic` first (registers every basic kind), then every
`dev_*.py` in the package directory, **sorted by file name**, each registering its full kind *over* the basic one
(`KINDS[cls.kind] = cls()`, `devices.py:56-59`). A module that fails to import is reported and the basic kind stays.
Consequences: (a) a new module must be named `dev_<something>.py` to be loaded at all; (b) any `dev_*.py` is imported, so
helper modules must not use that prefix unless importing them is harmless (dev_cradle is both); (c) `dev_cradle.py`
defines its helpers *before* `from .devices import register` (`dev_cradle.py:292-296`) so the circular import works
whichever module is imported first; (d) the docs say "thirteen kinds" - that is the 13 `dev_*` modules; there are **14
registered kinds** (verified): berth, cocoon, cradle, dynamo, echo, frame, loom, maw, memory, nexus, organ, rest,
skinvat, vine.

## 3. Hard rules and where the code enforces them

| rule | enforced at |
|---|---|
| Adult women only | `hollow/__init__.py:13-14` (`TARGET_SEX="f"`, `ADULT=18.0`), `target_ok` `:62-67`. Device entry: `devices._refuse` `:445-446` ("not an adult woman"), `put_record` `:516-517`; every held update `devices._update_held` `:841-842` (release `"admin"`); tether `holds.py:919`, `1204-1205`; crown `holds.py:1728`, `1885-1886`; gallery `gallery.py:194`, `232-233`; lures `dev_memory.read_kin` `:201`; `manager.take` `:700`, `abduct_record` `:740`, `_prefill` `:513`, `ufo_check` `:1394`. Test: `tests/test_hollow.py:151`, `:270-279`. |
| Items, never clothing | `manager.strip` `:592-632` (skips item keys starting `"cloth:"`; takes the wallet), `units.strip_items` `:147-166`. Called at every device entry (`devices._put` `:471`, `why="device"`), the Maw (`dev_maw.py:80`), tether (`holds.py:949`), crown (`holds.py:1749`), `take` (`manager.py:703`). |
| Intimate parts never touched | `body.PARTS` 6th field (`body.py:27-42`: chest, pelvis, buttocks are intimate) -> `devices._INTIMATE` `:47-51`; a kind's `touches` are filtered at `devices.py:879-883` (unknown part names count as intimate). **Not filtered**: a kind's direct `b.sense(...)` or `b.parts[p]["pain"]` writes (loom head `dev_loom.py:116-122`, maw left hand `dev_maw.py:114-117`, organ neck `dev_organ.py:96-99`, dynamo feet/shins `dev_dynamo.py:105-113`, memory head `dev_memory.py:316-318`, crown pulse head `holds.py:1297-1301`). A new kind must keep to non-intimate parts by itself. |
| Neutral poses | the pose is one fixed name per kind (`Kind.pose`), sent as `hold.k` (`devices.py:997`); the browser's `holdPose` switch (`web/js/hollow/poses.js:91-248`, unknown k -> standing, arms at the sides). Docs table `docs/hollow.md:114-135`. |
| Player panel: no lever that starts/intensifies harm | Convention only, per kind: today `free` (framework, `devices.py:1101-1104`), `halt` (`dev_frame.py:407-428`), `jam` (`dev_dynamo.py:157-194`). Restart levers are alien-only methods (`Frame.restart` `dev_frame.py:378-391`; `Dynamo.unjam` refuses the player id `dev_dynamo.py:209-210`). **`on_message` does not check the action name against `actions()`** (`devices.py:1157-1168`): any string reaches `Kind.act`, so `act` must refuse everything not player-safe. Tests: `test_hollow_body_devices.py:428-439` (halt only, "increase" refused, Wright restarts), `test_hollow_work_devices.py:506-518`. |
| No device kills | per kind: `STOP_LOSS = 0.32` blood loss (`dev_cradle.py:48`; the body dies past 0.5, `body.py:275`), `BONE_FLOOR = 0.6`, energy floors (`DRAIN_FLOOR = 0.05` loom/dynamo), the cradle never knocks out, the frame faints at most every 2 h. Fed kinds hold hunger/thirst <= `FED_MAX = 0.45` and starve/dehyd <= 0.2 (`devices.py:951-955`). **The framework does not prevent death**: `_body` `:958-961` calls `npcs._death` when `Body.tick` returns `"death"`. Unfed kinds (loom, dynamo) rely on the Cantor rotating them out at strain >= 0.85 (`cantor.py:205-206`), which needs a free cradle/berth (see pitfall 14). |
| Nothing sexual | `tests/test_hollow.py:43-46` scans every non-docstring string literal of every `sentient/hollow/*.py` for `sex, sexual, naked, nude, nudity, breast, nipple, genital, erotic, aroused, arousal, orgasm, lust, seduc, undress, strip her, lewd, fondl, grope, rape, molest, intercourse, breed, pregnan, womb, ovar, fertil, lingerie, panties, thong` (word-start match: "breeding", "fertilizer", "seduce" all fail; pure identifiers like `"pregnant"` as a key are skipped). `tests/test_hollow_lines.py:254` scans the line tables. Rules text: `docs/hollow.md:16-29`, `captive_lines.py:19-24`. |
| Creative mode (F4) | `hollow.player_hidden` (`__init__.py:52-59`): the Maw does not twitch at the player (`dev_maw.py:197-198`), breaking hive blocks raises no alarm (`manager.py:1445`). |

## 4. Blocks (`sentient/world/blocks.py`, ids 452-484)

Hollow section `blocks.py:762-848`. Materials and machines 452-470: carapace 452, bone 453, flesh 454, resin 455, deck 456,
grate 457, glass 458, lamp 459, vein 460, conduit 461, bars 462, door 463, spines 464, stairs 465, slab 466, pad 467,
**belt 468** (cube, `furniture="conveyor"`, meta & 3 = the way it carries), **gullet 469** (cube, container 9),
**vault 470** (chest shape, container 27, `furniture="hollow_vault"`).

Device anchors 471-484 (verified ids) from `HOLLOW_DEVICE_DEFS` (`blocks.py:823-839`), built by the loop `:842-848`:

| id | kind | label | shape | light |
|---|---|---|---|---|
| 471 | berth | Transport Rack Berth | carpet | 4 |
| 472 | frame | Harvest Frame | carpet | 5 |
| 473 | cocoon | Lithic Cocoon Root | carpet | 4 |
| 474 | loom | Labor Loom Seat | stool | 3 |
| 475 | memory | Memory Loom | chair | 5 |
| 476 | cradle | Hush Cradle Cord | chain (solid False) | 6 |
| 477 | organ | Choir Organ Alcove | carpet | 6 |
| 478 | dynamo | Lumen Dynamo Axle | cube | 8 |
| 479 | maw | Sorting Maw | carpet | 5 |
| 480 | vine | Nutrient Vine | chain (solid False) | 5 |
| 481 | echo | Echo Cistern | carpet | 5 |
| 482 | skinvat | Skin Vat | cube | 7 |
| 483 | rest | Rest Niche | carpet | 3 |
| 484 | nexus | Cantor's Dais | carpet | 9 |

Every device block: name `"hdev_" + kind`, `pass="cutout"`, `tex={"top": "hdev_top:<kind>", "side": "hdev_side:<kind>",
"bottom": "hollow_deck"}`, hardness 6, tool pickaxe, mat metal, `furniture="hdev"`, tags
`["hollow", "alien", "device", "hollow_device", kind]`, value 25; `"chain"` shapes get `solid=False`.
Maps: `B.HOLLOW_DEVICE[kind] -> id`, `B.DEVICE_KIND[id] -> kind`, `B.HOLLOW_BLOCKS` (every Hollow id).

Rules for new device blocks:
* Ids are positional (`_add` takes `len(BLOCKS)`, `blocks.py:39-40`) and chunks store raw uint16 ids
  (`assert NUM_BLOCKS < 65535`, `:851`; `NUM_BLOCKS` is 485 today, verified). **Append only**: add new tuples at the end of
  `HOLLOW_DEVICE_DEFS` (they become 485, 486, ...); never insert, reorder or rename (saved worlds would turn into other
  blocks). Nothing else may be appended to `BLOCKS` between now and then without the same care.
* "Only existing shapes, so the server and the browser collide alike" (`blocks.py:764`). Shapes in use for devices:
  carpet, stool, chair, chain (non-solid, hangs from a solid cube above), cube.
* The browser gets the registry from `blocks.client_registry()` (`blocks.py:1037-1049`); the textures `hdev_top:<kind>` /
  `hdev_side:<kind>` fall back to a generic plate (`web/js/textures.js:4352-4378`, `hdevPlate`) until a sigil is added to
  `HDEV_SIGIL` (`textures.js:4273+`).
* Any block tagged `hollow_device` opens the device panel when used (`sentient/sim/interact.py:311-312`).
* `manager.on_block_broken` routes any id in `B.DEVICE_KIND` to `devices.on_block_broken` (`manager.py:1441-1443`).
* The browser test requires a client-side kind for **every** `hdev_` block (`tests/test_hollow_devices.py:533-536`), and
  the blueprint test requires **every** kind in `B.HOLLOW_DEVICE` to be built in every doctrine x size hive
  (`tests/test_hive_gen.py:294-296`, loops `:559-564`).

## 5. The device record

### 5.1 The blueprint spec (`hive_gen.py`)

`_Hive.device(kind, a, f, stand, room, **extra)` (`hive_gen.py:201-213`) puts the anchor block (meta = f), writes the
initial tile and appends the spec, reserving `a` and `stand` (kept clear of veins and spawn points):

```python
did = self._next(kind)                                   # "frame:3" (hive_gen.py:197-199)
slots = SLOTS.get(kind, 1)                               # SLOTS = {"dynamo": 3, "pen": 3}  (hive_gen.py:50)
self.put(x, y, z, B.HOLLOW_DEVICE[kind], f)
self.tiles[(x, y, z)] = {"type": "hdev", "kind": kind, "dev": did, "v": 1, "f": f, "occ": [None] * slots, "pw": 1.0,
                         "st": {}, "cfg": {}}
d = {"id": did, "kind": kind, "a": [x, y, z], "f": f, "slots": slots, "stand": list(stand), "room": room}
d.update(extra)                                          # e.g. walk=[[x,y,z]*3] for the dynamo
```
`stamp.compile_hive` (`stamp.py:118-137`) rotates the tile's `f` by the hive's `rot` and prefixes `dev` with `"<hid>:"`.
The blueprint test pins this exact tile shape (`tests/test_hive_gen.py:303-308`: `st == {}`, `cfg == {}`, `v == 1`, `pw == 1.0`).

### 5.2 `Devices.make(hive, spec, to_world, rot)` (`devices.py:352-378`)

Called once per spec when a hive is founded (`manager._found` `:411-419`; specs of kind `"stand"` go to `hive["stands"]`,
`"pen"` and unknown kinds are skipped). The record (world coordinates, saved in `hollow.json`):

```
{"id": "h1:frame:3",          # "<hive id>:<spec id>"
 "kind": "frame",
 "a": [x, y, z],              # the anchor cell
 "f": 0..3,                   # (spec f + rot) & 3; B.DIRS = [(0,-1),(1,0),(0,1),(-1,0)] = N, E, S, W
 "stand": [x, y, z],          # where a Keeper/Wright/rescuer stands to work it; released people are set down near it
 "room": "hall",              # a key of hive["a"]["rooms"] (the blueprint test requires it to exist)
 "slots": n,                  # spec["slots"]  (Kind.slots is only the fallback when a spec has none)
 "occ": [nid | None] * n,
 "body": [[x, y, z, yaw]] * n,# default holding positions: Kind.body_at(dev, i) with n=None, or the "walk" cells
 "walk": [[x, y, z], ...],    # only when the spec has walk cells (the dynamo's walkers)
 "cfg": {}, "st": Kind.st0(dev), "on": True, "v": 1, "out": 0, "t": <clock time founded>}
```
Note `st0` is called **before** `body`/`walk` are set (`devices.py:366-370`).

Keys the kinds add later (all saved with the hive): frame `proc` {who, ml, done, t0, pend, fill, halt_t},
`held_t` [[nid, t] | None per slot] (`dev_cradle.since`, also berth/cocoon/cradle), `shown` {last told st values}
(`dev_cradle.shown`); loom `prog` [float per slot], `made`, `tray_t`; memory/echo `sess` [dict | None per slot]; organ
`chord_t`; skinvat `mask`, `mask_t`; the framework's `broken` (on_block_broken). `out` is an output counter that also seeds
gem/geode rolls.

Two different "on"s: `dev["on"]` = intact/enabled (False once broken; the tile's `pw` is 0 then;
`dev_cradle.dev_on(dev)` = `on and not broken`), versus `dev["st"]["on"]` = the kind's own shown state (frame drawing,
cradle vapour, berth field, loom working, memory reading, echo active).

### 5.3 Lookups (`Devices`, `devices.py:250-349`)

`where` (dev id -> hive id), `by_cell` (anchor -> dev id), `by_chunk` ((cx, cz) -> [dev ids]) are rebuilt by
`index_hive(hive)` (`:283-295`) at founding and restore; **a device added at runtime must call `index_hive` again**.
`get(dev_id) -> (hive, dev)`; `at(cell)` matches the anchor **or the anchor just below** (a click on its top, `:315-319`);
`devices_of(hive, kind=None, room=None)`; `free_slot(dev)`; `occupants(dev) -> [(slot, nid)]`; `capacity(hive)` = sum of
slots of kinds with `holds and capacity` (`:340-346`); `held_count(hive)`.

## 6. The `Kind` contract

### 6.1 Class attributes (`devices.py:102-121`, plus two read with `getattr`)

| attribute | default | meaning / who reads it |
|---|---|---|
| `kind` | `"base"` | registry key; must equal the block's kind |
| `label` | `"Hollow device"` | panel title (`panel_spec` `:1114`) |
| `noun` | `"the device"` | words: release notice `:718-719`, `manager.on_freed` log `:864`, `captive_mind._noun` `:355-357`, cantor log `:133`, alien lines `{device}` |
| `describe` | `""` | the panel's one line (`:1114`) |
| `slots` | 1 | fallback slot count only (blueprint specs always carry `slots`, see pitfall 6) |
| `pose` | `"frame"` | snapshot `hold.k` (`:997`) and fx `hollow_hold.k` (`:501`); also `sitting` flag for poses loom/memory and `working` for loom/wheel (`:865-866`); unconscious anim unless pose in berth/cradle/beam (`:927`) |
| `free_label` | `"Unfasten her"` | the panel's and the NPC menu's free label (`:1104`, `hooks.menu` `:491`) |
| `free_s` | 2.0 | **unused** anywhere (rescuers take 6-11 s, `town_watch.py:1435`; the panel's free is instant) |
| `stasis` | False | body frozen in `_body` `:940-945` while hive power > 0.05 and dev on; slower looks `:871`; pregnancy timers shifted at release `:659-667`, `:750-756`; the mind's "fog" (`captive_mind.py:712`) |
| `fed` | True | hunger/thirst held <= 0.45, starve/dehyd <= 0.2 (`:951-955`) |
| `holds` | True | False = a fixture: refuses everyone (`:441-442`), no free actions, skipped by power_fail and capacity |
| `capacity` | True | counts toward `Devices.capacity` (prefill size, `cantor._capacity_left`) |
| `draw` | 0.0 | power needed per occupant (`manager.py:1048-1049`) |
| `warmth` | 0.9 | env warmth = max(outfit, warmth) (`:947`) |
| `exertion` | 0.08 | env exertion for `Body.tick` (hunger, thirst, energy, heart rate) (`:948`) |
| `conscious_floor` | 0.0 | **dormant**: `:956-957` checks `rt["faint"]`, which nothing sets |
| `touches` | `()` | `(part, kind, intensity)`; one is felt every 3-7 clock s while conscious, x U(0.7, 1.15), data `{"hollow": kind}` (`:879-883`) |
| `needs_power` | (absent: `getattr` default True) | `power_fail` releases occupants (`:1211`). Only cocoon sets False |
| `med_drift` | (absent: default False) | True: the hive beat does not drift this occupant's `med` (`manager.py:1113-1115`); the kind must drift every med field itself (frame/cocoon/cradle/berth do) |

### 6.2 Hooks: signature, caller, timing, contract

Almost every call is wrapped in `try/except` with `errors.report(...)`, so a failing hook never stops the hive. The
exceptions: `st0` and `body_at` inside `Devices.make` are unguarded - an exception there aborts the founding of the
whole hive (`found_hive` reports and returns None, `manager.py:337-341`); `clean_cfg` (and the `fields` it calls) for an
`hdev_cfg` is unguarded in `on_message` (`devices.py:1150-1156`; contained only by `Session._tick`'s per-message
`errors.report`, `session.py:418-421`); `fields` and `vitals` inside `panel_spec` fall back silently (no report).

| hook | called from | when | returns / contract |
|---|---|---|---|
| `body_at(dev, slot, n=None)` | `make` `:376` (n=None, cached in `dev["body"]`); `_slot_pos` `:570-580` (with n at `put`; on exception falls back to `dev["body"]`; with n=None, `put_record`, uses `dev["body"]`) | founding; each put | `([x, y, z], yaw)`. Default: anchor centre, y + 0.0625, `yaw_of(f)`. Yaw convention: a model faces -z at yaw 0; `yaw_of(f) = atan2(-dx, -dz)` (`:66-69`) |
| `st0(dev)` | `make` `:366`; tests call it with a bare `{"slots": n}` (`test_hollow_work_devices.py:173`) | founding | the initial `dev["st"]`. Must not need any other dev key |
| `on_enter(H, hive, dev, slot, n, ah, now)` | `_put` `:487-490` (after occ, index mirror, pin, crown) | put **in the world** only | set up `ah` fields and the body. **Not called for `put_record`** (out of the world): per-slot state must be created lazily (`since()`, `_sess()` patterns) |
| `tick(H, hive, dev, slot, n, ah, dtc, now)` | `_update_held` `:893-901` | about once a real second per occupant in the world; `dtc` = real seconds accumulated x `clock.scale` | list of event words for the captive mind (None is fine). After it the framework mirrors `n.d["med"]` to `sm["med"]` (`:902-905`), runs `captive_mind.tick(..., evs)` (`:907`) and sets `ah["last"] = now` (`:910`) |
| `catch_up(H, hive, dev, slot, n, ah, dtc, now)` | `_update_held` `:846-857` | first full update after she comes into the world, only if `now - ah["last"] > 25` clock s; then `captive_mind.on_return` | settle the body to what `bg` did. Default copies `sm["med"]` into `n.d["med"]` (`:143-148`) |
| `bg(H, hive, dev, slot, nid, sm, dtc, now)` | `Devices.work` `:1041-1052` | each hive beat, per occupant **not** in the world | work on `sm["med"]` only; cheap; no record reads (memory/echo/maw load the record once at completion). Dead/missing occupants are cleared before (`:1045-1048`) |
| `work(H, hive, dev, dtc, now)` | `Devices.work` `:1037-1038` from `manager._hive_beat` `:1068` | each hive beat, for **every** device (empty, broken or not) | True when the shown state changed -> `touch(dev)` (deferred push). Must handle `dtc` up to a game day (closed form or sub-steps) |
| `on_free(H, hive, dev, slot, nid, n, by, how)` | **only** `_let_go` `:636-641` | in-world releases and transfers (`how` = freed, rescued, power, gone, death, escape, transfer, admin, intake, capture) after `occ[slot]` is cleared | leftovers (gland blood, geodes drop, sessions end). **Not called** by `release_record` or by `put_record`'s cleanup of an old device (pitfall 3) |
| `actions(H, hive, dev, viewer)` | `panel_spec` `:1105-1108` | each panel send | `[{"a", "label", "slot", "enabled", "why"}]` appended after the framework's `free` per occupied slot |
| `act(H, hive, dev, a, slot, by, conn)` | `on_message` `:1165-1168` | `hdev_act` with any `a != "free"` | True when handled (return value ignored; the panel is re-sent anyway). `by` = player id, `conn` for notices. Must refuse every action that is not player-safe |
| `fields(H, hive, dev)` | `panel_spec` `:1110`; **`clean_cfg` `:180` with `(None, None, {"cfg": cur})`** | panel send; every `hdev_cfg` | cosmetic settings `[{"k", "type": "range"|"check"|"color", "label", "value", "min", "max", "step"}]`; must not touch `H`/`hive` |
| `clean_cfg(raw, cur)` | `on_message` `:1150-1156` | `hdev_cfg` | default (`:177-198`): keys from `fields()` only; range -> float, NaN refused, clamped `min..max` (default 0..1), rounded to 3; check -> bool; color -> `#rrggbb` lowercased; other `cur` keys kept |
| `vitals(H, dev, slot, n, sm)` | `panel_spec` `:1095-1098` (**exceptions swallowed silently**) | panel send | dict merged into the occupant's `vit`; `n` None when she is out of the world (`sm` is then her index entry) |
| `snap(H, dev, slot, n, ah)` | `Devices.snap` `:1000-1004` | every snapshot (10 Hz) per held person | dict merged into `hold`; keep it cheap |

### 6.3 Kind extension methods (found by name, called by the aliens and the holds)

`alien_actions.kind_ext(kind, *names)` (`alien_actions.py:158-169`) returns a callable attribute of the registered kind;
`ext(modname, *names)` (`:147-156`) a module-level function; `call(fn, *args)` (`:172-178`) runs it guarded. Each
extension exists as a method plus a module-level shorthand (`k = KINDS.get(kind); return k.fn(...) if isinstance(k, Cls)
else <safe default>`):

| extension | used by |
|---|---|
| `Frame.restart(H, hive, dev, by=None, push=True)` | `HollowTend` job "restart" (`alien_actions.py:2053-2061`, chosen in `alien_mind._wright` `:516-521`), and `Frame.work` itself unseen after 3 h |
| `Dynamo.unjam(H, hive, dev, by)` / `dev_dynamo.unjam` | HollowTend "unjam" (`:2062-2069`) |
| `Cocoon.ripe(dev)` / `dev_cocoon.ripe`, `Cocoon.crack(H, hive, dev, by=None, push=True)` | `_wright` `:522-529`, HollowTend "crack" `:2070-2073` |
| `Loom.collect(H, hive, dev)` / `dev_loom.collect` | HollowTend "collect" `:2074-2078` (items into the unit's haul) and `alien_mind.py:612-613` |
| `Maw.intake(H, hive, dev, n, by)` / `dev_maw.intake` | `HollowLead._maw` (`alien_actions.py:1716-1740`) |
| `Vine.serve(H, hive, dev, n)`, `Vine.bowl(H, hive, dev)` | `holds._serve` `:1439-1459` (crowned workers), `HollowFeed` (`alien_actions.py:1915+`) |
| `SkinVat.start`, `Rest.rest`, `Nexus.speak` | `alien_actions.skin_start` `:563-566`, `:2298`, `:1046` |

Note: HollowTend's `_do` hard-codes the frame/dynamo/cocoon/loom module names (`alien_actions.py:2051-2078`) and
`_wright` hard-codes which kinds produce jobs (`alien_mind.py:513-535`). A new kind that the Wright should tend needs its
own branches there (or a generalisation: `kind_ext(dev["kind"], job)`).

## 7. Occupancy and the three mirrored records

### 7.1 The invariant

While she is held, all three agree, and only `devices.py` mutates them (its docstring, `devices.py:6-7`; plus
`manager._heal` at load `:251-283` and `manager.activate` `:1171-1179`):

* her record: `n.d["ahold"] = {"dev", "kind", "slot", "by", "hive", "t", "last", "how", "at": [x,y,z], "yaw", "m"}` (+ the
  kind's keys, + the mind's `fl` once-flags and will keys) and `n.d["taken"]["stage"] == "held"`;
* the device: `dev["occ"][slot] == nid`;
* the index: `sm["ax"] == "captive"`, `sm["pinned"] == True`, `sm["taken"] == {..., "hive", "stage": "held", "dev", "slot"}`,
  `sm["pos"] == ah["at"]`, `sm["pos_valid"]`, `sm["wallet"] == 0.0`, `sm["med"] == dict(n.d["med"])`
  (`_mirror` `:582-597`; `_taken_mirror` `:72-84` keeps `read`, `voice`, `town`, `how`, `t` from the record, drops
  `dev`, `slot`, `pen`, `stand`, then sets `hive`, `stage` and the new `dev`/`slot`).

`ah` keys by kind: frame `vv_t`, `evt` (`every()` stamps), `fainted`, `gem_ev`; cradle `deep`, `deep_on`; berth `woke`;
maw `mw` {t0 (real s), ph 0..4, done}; loom `eff`, `resist`, `pulse_t`; memory `read`, `dazed`, `shield`, `sh_t`, `got`
{home, kin, map}; echo `voice_p`, `silence`; organ `break`, `brk_t`, `br_t`; dynamo `walking`, `spent`; captive mind
`m` (mode), `fl` (list, max 24), and the will values `resist`/`shield`/`break`/`silence`.

The abduction record (`manager.mark_taken` `:655-668`): `n.d["taken"] = {"hive", "by", "t", "how", "from", "town",
"mark", "stage", "items", "known"}` (+ `read`, `voice`, `dev`, `slot`, `pen`, `stand`); stages: `taken`, `held`, `loose`,
`pen`, `gallery`, `ufo`. `mark_taken` also creates `n.d["med"]` (`{"plasma": 0, "bone": 1, "hush": 0, "strain": 0,
"hoarse": 0, "memgap": [], "mark": False}`) and appends her to `hive["captives"]` (+ `stats.taken`).

### 7.2 `put(n, dev_id, slot=None, by=None, how="keeper", quiet=False)` -> None | refusal (`devices.py:428-502`)

Wrapper returns `"error"` on an exception. `_put` in order:
1. `slot = free_slot(dev)` when None.
2. `_refuse` (`:437-453`): `"no such device"`, `"it holds nobody"` (no kind / `holds` False), `"dead"`,
   `"not an adult woman"`, `"held elsewhere"` (display stand / capsule), `"full"` (no slot), `"taken"` (slot is someone else's).
3. Already held -> `transfer(...)`.
4. `H.unhook(n, keep_crown=kind in CROWNED)` (`manager.py:670-685`): tether off quietly (`why="device"`), beam popped,
   crown off quietly unless kept.
5. The brain's current action finished (`interrupted=True`): an Eat puts its food back before the strip.
6. `H.strip(n, by, why="device")`.
7. Position: `_slot_pos(k, dev, slot, n)`.
8. `n.d["ahold"] = ah`; `H.mark_taken(n.d, hive, by, how=how, stage="held")`.
9. `dev["occ"][slot] = n.id`; `_mirror`; `n.ahold_rt = None`; `_pin`.
10. Kind in `CROWNED` and no crown -> `holds.crown_on(H, n, hive, by)`.
11. `k.on_enter(...)`.
12. `held.add(n.id)`; `npcs.engaged.pop(n.id)`.
13. `captive_mind.on_enter(H, n, hive, dev, k, by, how)`.
14. `brain.switch(Held(first=True))`.
15. `touch(dev, now=True)`; unless `quiet`, broadcast `{"t": "fx", "kind": "hollow_hold", "id", "pos", "k": k.pose}`.

### 7.3 `put_record(nid, dev_id, slot=None, by=None, how="keeper")` (`:504-568`) - out of the world

In the world -> `put`. Otherwise: checks (`dead`, `not an adult woman` from the index's sex/age, `full`, `taken`,
`no record`, `held elsewhere`); an old `ahold` -> the old device's `occ` cleared + touch (**no `on_free`**); items
stripped from the record and deposited (`why="intake"`); `rec["ahold"]` with the same fields; tether popped; crown popped
unless the kind is in `CROWNED`, where a crown record is created (`{"hive", "by", "t", "grip": 0.85, "task": {"k":
"device", "dev"}, "will": 0.0}`); `mark_taken`; `rec["med"] = sm["med"]`; position/yaw; a pregnancy timer gets
`paused` stamped; `mgr._write(rec)`; occ; index (`ax`, `pinned`, `pos`, `wallet`, taken mirror, med; `travel`, `resume`,
`exp` popped); `_note_loose`; `touch(dev)`. No `on_enter`, no mind call: she meets the device on activation (`_rt`
first, `catch_up` if away, `captive_mind.on_return`).

### 7.4 `transfer(n, dev_id, slot=None, by=None)` (`:599-621`)

A no-op for the same device and slot. The refusal is checked **before** letting go (with `ahold` popped for the check),
then `_let_go(n, "transfer", by)` (so `on_free(how="transfer")`), `captive_mind.on_transfer`, `_put(..., how=<old how>,
quiet=True)`. Used by `dev_maw.onward` (`dev_maw.py:131`) and by `put` when she is already held. Keepers instead
`release(her, "transfer")` at the old device, tether her, walk, then `put` at the new one
(`alien_actions.py:1421-1426`, `1697-1698`).

### 7.5 `_let_go(n, why, by=None)` -> the old ah (`:624-668`)

Pops `ahold`, `held.discard`, `ahold_rt = None`; clears `occ[slot]` if it is hers; `k.on_free(..., how=why)`;
`touch(dev, now=True)`; index taken -> `stage "loose"`, `dev`/`slot` dropped, `pinned` dropped; the record's taken ->
`stage "loose"` (+ `dev`/`slot` dropped) **unless why == "transfer"**; for a stasis kind a paused pregnancy timer is moved
on by the time held.

### 7.6 `release(n, why, by=None, conn=None, spot=None)` (`:670-719`)

`why`: freed (the player), rescued (anyone else), power, gone (device broken/missing), death, escape, transfer, admin,
intake, capture. `_release`: `_let_go`; brain finished; pose None; unless death: `_set_down` (`:776-793`: spot, then
`dev["stand"]`, then `ah["at"]`; `nav.nearest_standable` within 3; feet at surface + 0.01), not collapsed/sitting/
sleeping, vel 0; `SIT.mark`; `n.d["placed"] = {"t", "by", "how": "hollow", "from"}`; kind in `CROWNED` and why freed/
rescued with a crown on -> `holds.crown_off(..., "prised")`; unless death -> `captive_mind.on_release` (which returns
early for transfer/death and does little for capture); `npcs.sync_record`; fx `hollow_free {id, why, pos}`; freed/rescued
with a `conn` -> notify `"<first> is free of <noun>."`. On an exception the wrapper pops `ahold` and `held` (pitfall 2).

### 7.7 `release_record(nid, why, by=None)` (`:721-774`)

In the world -> `release`. Otherwise: `rec["ahold"]` popped; `occ` cleared + touch (**no `on_free`**); position = the
stand (+0.5, +0.01, +0.5) or `at`; `placed`; taken stage loose; `rec["med"] = sm["med"]`; pregnancy shift for stasis;
`captive_mind.on_release_record` (memory, scar, belief); write; index taken loose, `pinned` dropped, pos; `_note_loose`.
**No crown handling** (pitfall 4).

### 7.8 Who frees whom

`free_slot_by(hive, dev, slot, by, conn=None)` (`:1172-1189`): why = `"freed"` if `by` is the player else `"rescued"`;
`release` or `release_record`; then `H.on_freed(hive, nid, by, dev)` (`manager.py:861-869`: alarm +0.35, `stats.freed`,
log, `alien_mind.on_alarm("freed")`). Callers: the panel's `free` (`devices.py:1162-1163`), the NPC menu
(`npcs.py:6045-6046` -> `manager.free_person` `:908-917`), the town's rescuers (`town_watch.HollowFree`,
`town_watch.py:1416-1471`, 6-11 s of noisy work at the stand, only with no alien about).
Death: `npcs._death` -> `hooks.on_death` (`hooks.py:363-418`) -> `release(n, "death")`. Creative capsule:
`manager.on_capture` (`:947-963`) -> `release(n, "capture")`. Power: `power_fail` (section 9). Broken: section 12.

## 8. The tick path

### 8.1 Order inside one server tick (`session._tick`, `sentient/sim/session.py:410-475`, 20 Hz)

`clock.advance(dt)` -> the player's body -> `entities.step` -> subsystems in list order
`[weather, townreg, economy, npcs, creatures, director, interact, explorers, travel, displays, hollow]`
(`session.py:181-197`, loop `:456-460`) -> `blocks` outbox -> every 2nd tick the entity snapshot (`hold`) -> every 10th the
HUD.
* `npcs.step` (`sentient/sim/npcs.py:1007-1060`): every active NPC -> `_update_npc_inner` -> a held one
  (`n.d["ahold"]`) goes to `hollow.devices.update_held(n, dt, gh, now)` (`npcs.py:1156-1157`; a Display Stand's own
  hold is checked first `:1154-1155`, a beam/sling next `:1158-1159`).
* `hollow.step` (`manager.py:966-1034`): `devices.step(dt)`, ships, `logi.step`, `holds.step`, town watch - every tick;
  then **once per real second**: activation, visits, first sight, news, and for each hive its beat when due:
  near the player (< 220 blocks) every `NEAR_EVERY = 1` clock s (in practice once per real second, `dtc` = the clock
  time since), far every `FAR_EVERY = 20` clock s; `dtc = min(GAME_DAY, now - last)`; the first beat after a load only
  stamps the time.

### 8.2 `update_held(n, dt, gh, now)` (`devices.py:796-816`)

Ten times a second per held person: a parity bit (`hash(n.id) & 1`) splits the held across alternate ticks; on the
off-tick the dt is accumulated (`rt["dt"]`) and she is only pinned. The full update runs in `try`; `finally` pins her.

### 8.3 `_update_held(n, dt, now)` (`:826-935`), in order

1. Validity: no device / slot out of range -> `release("gone")`; `occ[slot]` someone else's -> `release("gone")`,
   empty -> reclaimed; the anchor's block (if loaded) is not `B.HOLLOW_DEVICE[kind]` -> `release("gone")`;
   `not target_ok` -> `release("admin")`.
2. `rt = _rt(...)` (defaults `{"acc", "t0", "first": False, "mode": "enter", "mode_t", "next_line", "sg": 0, "sa": 0,
   "ey": 1, "look_t", "ev": []}`); `held.add`.
3. First update after activation: `away = now - ah["last"]`; > 25 clock s -> `k.catch_up(..., away, now)` then
   `captive_mind.on_return`.
4. `_body(...)` then `_pin(...)`.
5. `n.mind.decay(dt)`; every 5 clock s needs and intents tick with flags `threat, ordered, sitting (pose loom/memory),
   working (pose loom/wheel), sleeping/private/leisure/cold/wet False`.
6. Senses, when conscious and due: every `max(3.0 if stasis else 1.2, perceive_mod)` clock s `_perceive`,
   `SOCIETY.update_company`, `observe` every 2.5.
7. `touches`: one every 3-7 clock s while conscious (intimate/unknown parts skipped).
8. Pending sensations (conscious): pain/impact/hit also go through `npcs._feel`; every one goes to
   `captive_mind.on_touch` (flinch, fear of an alien's touch, hope at a human hand).
9. One-second cadence: `rt["acc"] += dt`; at >= 1 real s: `dtc = acc * clock.scale`; `evs = k.tick(...)`;
   `sm["med"] = dict(n.d["med"])`; `captive_mind.tick(H, n, hive, dev, k, ah, rt, dtc, now, evs)`; `ah["last"] = now`.
10. The brain (conscious): engaged with the player -> looks at them; decides every 1.2-2.5 s (or on interrupt); if the
    current action is not `Held` and she is still held -> switch to `Held`; `br.step`. Unconscious: `rt` mode `"limp"`,
    sg 0, ey 0, sa -> 1, `anim = "unconscious"` unless the pose is berth/cradle/beam.
11. Expression from the mind, then `captive_mind.face`; speech bubbles expire after 6 s.

### 8.4 `_body` (`:937-965`)

* Stasis kind, hive power > 0.05, dev on: **no `Body.tick`**; pain recomputed from the parts, `collapsed = False`,
  `unconscious = consciousness < 0.25`.
* Otherwise: `env = HIVE_ENV` (`{"temp_c": 19.0, "sheltered": True, "wet": 0.0, "raining": False}`, `:45`) + `warmth =
  max(outfit warmth, k.warmth)` + `exertion = k.exertion`; `b.tick(dt*scale, env, dt*scale/50)`; temperature clamped
  35.9..37.7; fed kinds clamp hunger/thirst <= 0.45 and starve/dehyd <= 0.2; body events: `death` -> `npcs._death(...)`,
  `faint` -> `rt["ev"]` (read by `captive_mind.tick`), `vomit` -> fx `vomit`.

`_pin` (`:967-981`): position = `ah["at"]`, vel 0, on_ground, no fall, no crouch/duck/sit/sleep, yaw = `ah["yaw"]`,
`pose = "hold"`.

### 8.5 The `Held` action and the brain gate

`Held` (`devices.py:210-246`): name `"hollow_held"`, group `"safety"`, `interruptible = False`, `ahold_ok = True`; `step`
calls `Devices.step_action` -> `captive_mind.step` (struggle/sag/eyes and the gaze; never moves the body).
`hooks.brain` (`hooks.py:42-50`) offers only `Held` to a held person; `hooks.switch_ok` (`:89-99`) refuses every action
without `ahold_ok` while she is held; `hooks.resumable` (`:102-103`).

### 8.6 The snapshot

`hooks.snapshot` (`hooks.py:203-209`) -> `e["hold"] = Devices.snap(n)` (`devices.py:991-1005`):
`{"k": pose, "m": rt["mode"], "sg", "sa", "ey" (0..1), "at": dev["a"], "f": dev["f"], "s": slot}` + `k.snap(...)`;
`e["pose"] = "hold"`, `e["held"] = None`. Also `e["crown"] = [grip, pulse]` when crowned and `e["mark"]` 1/2 (`:224-229`).
The NPC's own `p`/`yaw` carry the body's position.

### 8.7 Coming into the world

`manager._activation` (`:1134-1157`): hive people (`sm["ax"]` set) within 72 blocks, nearest first, up to `MAX_ACTIVE`
(48, `npcs.py:67`) + `HIVE_EXTRA` (40). `activate` (`:1159-1194`): her record's `ahold` -> if the device's slot is
someone else's the hold is **dropped**, else reclaimed, pinned, `held.add`; then `alien_mind.on_activate` /
`holds.on_activate`. Her first `_update_held` does `catch_up` + `on_return` (step 3 above).

### 8.8 The background

`manager._hive_beat` (`:1036-1131`): 1 power, 2 reach, 3 alarm decay (`dtc/600`), **4 `devices.work(hive, dtc, now)`**,
5 cantor missions + `alien_mind.bg_hive`, 6 the Cantor's decision every 30 clock s, 7 the gallery stocked (near, every
30 s), 8 for every captive: if her current device's kind has no `med_drift`, `dev_cradle.drift` her `med` (in the world
`OUT_BODY` on `n.d["med"]`, bone from her body, then mirrored; out of the world `OUT` on `sm["med"]`); a loose captive
beyond `ESCAPED_R = 140` escapes.
`Devices.work` (`devices.py:1028-1052`): for each device `k.work` (True -> `touch`); then each occupant not in the world:
index missing/dead -> slot cleared, else `k.bg(...)`.

### 8.9 `Devices.step(dt)` (`:1008-1026`)

Every tick: dirty devices pushed once their last push is >= `PUSH_MIN = 1.2` real s old. Once a real second: open
panels whose device is gone or whose anchor centre is > `PANEL_R = 9` m from the player get `hdev_close`; held ids no
longer in the world are forgotten.

### 8.10 Timing cheat sheet

| what | cadence |
|---|---|
| server tick | 20 Hz real |
| held person's full update / pin | 10 Hz (pin every tick) |
| `Kind.tick` (in world) | ~1 Hz real, `dtc = acc x scale` |
| `captive_mind.tick` | right after `Kind.tick` |
| touches | every 3-7 **clock** s (pitfall 15: at a fast clock nearly every update) |
| looks (perception) | every 1.2 (3.0 stasis) clock s |
| hive beat -> `Kind.work`, `Kind.bg` | near: ~1 Hz real (`dtc` = clock delta); far: every 20 clock s; capped at a game day |
| Cantor decisions | every 30 clock s |
| tile push | >= 1.2 real s apart per device (`touch(now=True)` immediate) |
| panel distance check / refresh | 1 Hz real; refresh also on every push of that device |
| entity snapshot (`hold`) | 10 Hz |

## 9. Power

`manager._hive_beat` step 1 (`:1037-1060`):
* `made` = for each dynamo not jammed or broken: `0.35 * min(occupants, round(st.spin / 0.25))` (the walkers on their feet).
* `need` = `0.02 + sum(k.draw * occupants)` over occupied devices (draws: memory 0.03, frame 0.02, berth 0.01, maw 0.01,
  echo 0.01, cocoon/cradle/loom 0.005, organ/dynamo 0).
* `made < need` and `lumen > 0`: lumen covers the gap (`made = need`) and `max(1, ceil((need-made)*dtc/600))` lumen is
  burnt with chance `min(1, dtc/120)`.
* `power += (made - need) * dtc / 300`, clamped 0..1. Crossing **down through 0.05** -> log + `devices.power_fail(hive)`
  (`devices.py:1206-1218`): every device whose kind `holds` and `needs_power` releases all occupants with `"power"`.
* lumen is made by frame gems (+1 each, `dev_frame.py:370`); a new hive starts with 12 (`manager.py:374`).
* reach (step 2, `:1061-1064`): target `clamp(0.25 + 0.15 * organ voices)` if the hive has a Cantor else 0.1, eased by
  `dtc/200`; read by the crowns (`holds._crown_grip` `:1312-1320`) and ship range.

Per-kind thresholds: frame pumps 0 at <= 0.1, full from 0.3 (`dev_frame.py:81`, `:152`); cradle vapour >= 0.1
(`dev_cradle.py:313`); berth mist off below 0.15, back from 0.2 (`dev_berth.py:33-34`) while the framework's stasis needs
> 0.05 (`devices.py:940`) - so between 0.05 and 0.15 the body stays frozen but she wakes inside; loom/memory/echo/skinvat
`_power = clamp(power / 0.2)`; crowns go slack at <= 0.05 (`holds.py:73`, `:1888`) and their grip scales by
`clamp(power/0.3)` below 0.3; the tile's `pw` is the hive's power (0 when the device is off) - the browser dims with it.

## 10. The panel and its message protocol

Browser -> server (handled by `manager.on_message` `:1327-1334` -> `devices.on_message` `:1127-1170`, which returns True
when it handled the message; a malformed `pos` is swallowed):

| message | handling |
|---|---|
| `{"t": "hdev_open", "pos": [x,y,z]}` | `open_panel` (`:1055-1065`): the device at `pos` or the cell above an anchor; the player within `USE_R + 1 = 7` m of the anchor centre, else notify `"Step closer to it."`; `panels[id(conn)] = [conn, anchor]`; panel sent |
| `{"t": "hdev_act", "pos", "a", "slot"}` | player within `PANEL_R = 9` m and alive (else ignored silently); `a == "free"` -> `free_slot_by(hive, dev, slot, player.id, conn)`; else `k.act(H, hive, dev, a, slot, player.id, conn)`; then the panel is re-sent (`refresh`) |
| `{"t": "hdev_cfg", "pos", "cfg": {...}, "final": bool}` | `cfg = k.clean_cfg(raw, dev["cfg"])`; if changed `dev["cfg"] = cfg` and `touch(dev, now=final)` |
| `{"t": "hdev_close", "pos"}` | `panels.pop(id(conn))` |

Other entry points: using any `hollow_device` block (`interact.py:311-312`), the NPC menu's "Device" (`npcs.py:6047-6052`,
opens the panel at her device's anchor), the NPC menu's "free" (`npcs.py:6045-6046`). The NPC menu for a held captive is
`["talk", "free", "device", "thoughts", "inventory", "favorite", "insult", "attack"]` with labels `{"free":
k.free_label, "device": "Device"}` (`hooks.menu` `:484-491`); touches and gifts are refused while held (`npcs.py:6054-6057`).

Server -> browser:
* the panel, `panel_spec(hive, dev, viewer)` (`devices.py:1067-1116`), sent by `send_panel` (`:1118-1125`, `"refresh":
  True` after the first) on open, after every act/free, and on every push of that device (`:409-411`):
  ```
  {"t": "hdev_open", "pos", "kind", "label", "describe", "dev", "hive": <hive name>,
   "occ": [None | {"slot", "id", "name", "mode", "words", "vit": {...}}],
   "st", "cfg", "pw", "actions": [{"a", "label", "slot", "enabled", "why"}], "fields": [...], "v"}
  ```
  `vit` in the world: `{"hp": body.health(), "blood": blood/blood_max, "fear", "conscious", "plasma": 1 - med.plasma
  (what is left, not the deficit), "bone", "hush", "energy"}` + `k.vitals(...)`; out of the world `hp/blood/fear/
  conscious/energy` are None, `plasma/bone/hush` come from `sm["med"]`, `mode "far"`, `words "beyond your sight"`.
  `mode` = `rt["mode"]` (= `hold.m`), `words` = `captive_mind.mode_words(n, mode)` (`captive_mind.py:1911-1920`:
  `WORDS[(kind, mode)]`, then `PLAIN_WORDS`). Actions: one `{"a": "free", "label": k.free_label, "slot", "enabled": True,
  "why": None}` per occupied slot when the kind holds, then `k.actions(...)`.
* `{"t": "hdev_state", "pos", "tile"}` (broadcast to every browser on a push, `:408`).
* `{"t": "hdev_close", "pos"}` (`:1022`).
* notices (`{"t": "notify", "kind": "info", "text"}`): `"Step closer to it."`, `"<first> is free of <noun>."`, the
  kinds' own (frame halt `dev_frame.py:425`, dynamo jam `dev_dynamo.py:191-193`).
* fx (broadcast): `hollow_hold {id, pos, k}`, `hollow_free {id, why, pos}`, and the kinds' (section 19).

What the browser does with it (`web/js/hollow/devpanel.js`): generic meters hp/blood/fear/conscious, one per-kind meter
from `OWN` (`devpanel.js:46-50`: frame plasma, cocoon bone, cradle hush, loom/dynamo energy), generic buttons for every
action (icon by name: free/halt/jam/other, `free` needs a second click within 3 s), generic controls for field types
`color`/`range`/`check` (`devpanel.js:250-285`), per-kind state rows in `_state()` (`devpanel.js:145-178`, default none).
No other field types exist (`clean_cfg` knows only these three).

## 11. Tiles: tile / touch / push / _on_chunk

* `tile(hive, dev)` (`devices.py:381-384`): `{"type": "hdev", "kind", "dev", "v", "f", "occ", "pw", "st", "cfg"}`;
  `pw = round(clamp(hive power), 2)` if `dev["on"]` else 0.
* `touch(dev, now=False)` (`:386-392`): `v += 1`; `now` -> `push` at once, else into `dirty` (pushed by `step` once
  `PUSH_MIN` has passed).
* `push(dev_id)` (`:394-411`): removes it from `dirty`, stamps the time; only if the anchor is loaded **and** still the
  device's block: `world.update_tile(..., notify=False)` (the chunk becomes touched: saved with the tile), broadcast
  `hdev_state`, re-send open panels on that cell. Otherwise it returns quietly (the state reaches the chunk when it loads).
* `_on_chunk(ch)` (`:413-425`, registered on `session.chunk_hooks` at `:266`): for each device anchored in a chunk that
  just arrived on the server, push when the stored tile is not `hdev` or its `v`/`occ` differ from the record.
* Kind helpers: `dev_cradle.shown(dev, steps)` (`dev_cradle.py:239-255`; remembers in `dev["shown"]` what was last told and
  answers True when a `st` key moved by its step, 0 = any change) and `tell(H, dev, steps, now=False)` (`:258-264`; for
  ticks, which have no return value for this). Use the same `steps` in `tick` and `work`.

**Gap (verified):** `sentient/world/chunk.py:31-55` `client_tile` has no `"hdev"` branch, so `Chunk.to_client`
(`chunk.py:158-171`) never sends `hdev` tiles to browsers (`client_tile({"type": "hdev", ...})` returns None). The
browser expects them (`web/js/hollow/devices.js:1776-1814` reads `c.tiles` and otherwise draws "devices with no tile yet
(drawn empty)"). The only path to a browser is `hdev_state`, sent when the server pushes (a state change, or the server
loading the chunk). A device whose state never changes after a browser loads its chunk (an idle berth at full fog, an
empty cradle, rest niches, the dais) stays drawn empty/default; occupants are still posed from the entity snapshot. The
docs claim the opposite (`docs/hollow.md:143` "client_tile passes it on"). Fix candidates: an `hdev` branch in
`client_tile` returning a copy of the tile; and/or pushing every nearby device's tile to a browser that joins.

## 12. Breaking a device

`devices.on_block_broken(x, y, z, bid, meta, tile, cause)` (`:1192-1204`) acts only when the broken cell is the anchor:
every occupant released with `"gone"` (`release` / `release_record`), `dev["on"] = False`, `dev["broken"] = True`,
`touch(now=True)`. The record stays in `hive["devices"]`; placing the block again does not revive it (kinds and the Cantor
check `broken` / `dev_on`). `_update_held` also releases `"gone"` when the anchor block id changes (`:838-840`).
`manager.on_block_broken` (`:1441-1451`) adds the alarm when the player breaks hive blocks (0.25 for doors/bars, 0.03
otherwise; none in creative) and `alien_mind.on_alarm("noise")`.

## 13. Persistence

* Hive records, devices included: `hollow.json` (`manager.save` `:189-207` -> `persist.writer.write_json`, serialised
  at the call with `json.dumps(default=_fallback)` (`sentient/persist/writer.py:39-53`): sets/tuples become lists, any
  other object becomes null with one printed warning). So device and hold state must be plain JSON: **string dict keys
  only** (int keys come back as strings), lists not tuples, no objects.
* Restore (`:209-249`): hives loaded, stamps republished (blueprints rebuilt from the seed, never saved),
  `devices.index_hive` per hive, then `_heal` (`:251-283`): an index entry "held in dev X" that X does not name -> loose;
  every device occupant -> `ax`, `pinned`, taken `{stage held, dev, slot}`; dead/missing occupants freed.
* Per captive: the NPC record (`ahold`, `taken`, `med`, `crown`, `tether`, `hollow_scar`, `hollow_off`, `placed`...) and
  the index (`ax`, `pinned`, `taken` mirror, `med`, `pos`, `tow`, `hcaste` for aliens).
* Runtime only (lost on reload, by design): `n.ahold_rt`, `n.hollow_cm`, `n.crown_rt`, `n.tow_rt`, `Devices.panels/
  dirty/pushed/held`, module-level throttles (`dev_organ._chord_rt`, `dev_maw._twitch`).
* Chunk tiles: re-stamped from the blueprint on fresh generation (v 1, empty st); pushed tiles make the chunk touched and
  saved; `_on_chunk` reconciles `v`/`occ` on load.
* `Kind` instances are singletons shared by every device of the kind: never keep per-device state on `self`.

## 14. Body fields the devices act on (`sentient/life/body.py`)

`Body.__init__` `:56-110`; `tick(dt, env, game_hours)` `:385-571` with `dt` in clock seconds when called by `_body`.

| field | range / units | dynamics (per game hour `gh` unless noted) | devices that touch it |
|---|---|---|---|
| `blood`, `blood_max` | ml; `blood_max = 70 * mass` | regen `0.02 * blood_max` per gh when nothing bleeds; `blood_loss` property `1 - blood/blood_max` (`:121-123`); shock classes at 0.15/0.30/0.40; consciousness -6 x (loss - 0.3); **death past 0.5** (`:275`) | frame (draw, gland), memory (30 ml nosebleed) |
| `bone` / `bone_density()` | 0.6..1 (`:113-119`) | +0.05 a game day by itself (`:534-535`); below 1 fractures likelier: `dmg > 0.35*max*bone`, chance `min(0.95, 0.55/bone)` (`:206-210`) | cocoon (leach), cradle (+0.01/h) |
| `energy` | 0..1 | -0.045 x (1 + 0.8 exertion) x (1 - 0.6 stim); 0 -> `collapsed` (recovers +0.14/gh to 0.3); consciousness -0.6 at <= 0.02, -0.8 collapsed | frame, cocoon, loom, dynamo (drain), cradle (+0.098/h) |
| `hunger`, `thirst` | 0 sated .. 1 | hunger +0.028 x (1+exertion); thirst +0.04 x (1 + exertion + heat); at full: `starve` +gh/200, `dehyd` +gh/40 (death at 1: about 40 game hours at full thirst) | fed kinds clamp to 0.45; frame/cocoon/organ/dynamo add thirst; cradle eases to 0.25; vine `consume` |
| `pain` | 0..1 | recomputed each tick: sum(part pain)/3 + 0.15 per fracture (+ temperature) x (1 - 0.7 sed) x (1 - 0.35 adrenaline); part pain decays 0.002/s unless fractured; consciousness drops above 0.85 | kinds set part pain floors (forearms, feet, neck, head, hand) |
| `parts[p]` | `{"hp", "max", "bleed", "frac", "pain", "dressed", "infect", "burn"}` | hp mends 0.03 x max x (0.5 + immune) /gh (x0.3 fractured, not while bleeding) | cradle mends faster; memory/loom/organ/dynamo/maw pain |
| `sedation` | 0..1 from `effects` | `effects` = `[name, magnitude, remaining clock s]`; strongest `"sedation"` wins; consciousness -0.8 x sed; pain damped | cradle (0.7, 0.95 deep, 0.5 linger), frame faint (0.97 x 25 s), crown prised (0.4 x 60) |
| `consciousness`, `unconscious` | 0..1, < 0.25 out | rises 0.05/s toward its target; events `faint` / `wake` | berth sets it directly; frame faints |
| `nausea` | 0..1 | -0.004/s; > 0.85 may vomit (event) | frame (vasovagal floor), cocoon (hypercalcaemia floor) |
| `temp` | C | heat balance; **clamped 35.9..37.7 in the halls** (`devices.py:950`) | warmth/exertion via env |
| `collapsed` | bool | see energy | dynamo `spent` logic reads it |
| `sensations` | list of events | `sense(part, kind, intensity, source, data)` (`:161-172`); felt = intensity x nerve density x consciousness; carries `intimate` | `touches`, direct `sense` calls |
| `immune`, `cold_stress`, `hr`, `sys_bp`, `spo2` | | | read by minds/vitals |
| `pregnant` | dict or None | timers paused/shifted only for stasis kinds (`devices.py:551-553`, `:658-667`, `:749-756`) | berth |

`Body.consume(food=...)` (`:297-360`): hunger `-nutrition*0.035`, thirst `-hydration*0.025`. `Body.health()` (`:129-132`)
is the panel's `hp`.

## 15. `med`, the blood clock, drift, the Cantor's thresholds

`med` lives in `n.d["med"]` in the world (mirrored to `sm["med"]` every second by `_update_held`) and in `sm["med"]`
out of it (written by `bg`). Shared bookkeeping in `dev_cradle.py:29-38` and `:46-290`.

| key | meaning | raised by | recovers | Cantor (`cantor._stock`, `cantor.py:185-233`) |
|---|---|---|---|---|
| `plasma` | plasma deficit 0..1 | frame: `+1.7 * ml / (0.55 * blood_max)` | -0.25/day anywhere, -0.75/day in a cradle | frame -> cradle/berth at >= 0.55; cradle "rested" < 0.12; `_rested` <= 0.25; gallery < 0.2 |
| `bone` | 0.6..1 | cocoon -0.03/h to 0.6 | +0.05/day; cradle +0.01/h extra | cocoon -> cradle/berth at <= 0.72; rested > 0.85; `_rested` >= 0.8; gallery > 0.8 |
| `hush` | conditioning 0..1 | cradle +0.04/h | -0.15/day | rested needs >= 0.35; `first_station` sends anyone with hush < 0.3 to a cradle first (`manager.py:850-851`); the mind's `quell = 0.8*hush + sed` |
| `strain` | 0..1 | loom +0.05/h, dynamo +0.07/h (x3 when exhausted) | -0.2/day; cradle -0.6/day | loom/dynamo -> cradle/berth at >= 0.85; rested < 0.2; `_rested` <= 0.3; gallery < 0.3 |
| `hoarse` | 0..1 | organ +0.06/h | -0.2/day; cradle -0.6/day | organ -> cradle/berth at >= 0.85; rested < 0.3; gallery < 0.5 |
| `memgap` | `[{"who", "until"}]` | memory loom (1-3 days per name) | expires | |
| `mark` | True / "scar" | maw | becomes "scar" on escape (`manager.py:886-887`) | |
| `voice` | True | echo | never | echo -> doctrine's wants once set |
| `bl`, `bl_t`, `bmax`, `mt`, `draw` | the blood clock: loss `bl` at clock time `bl_t`, full volume, last write, ml drawn while away | frame (`bg`), `mirror()` in body kinds' ticks | `blood_now()` subtracts `REGEN = 0.02`/h since `bl_t` (`dev_cradle.py:116-121`); stasis moves `bl_t` on | |

`drift(med, hours, rates=None)` (`dev_cradle.py:98-113`): moves each listed key straight toward its bound; a falling rate
never creates a missing key. `OUT = {"plasma": -0.25, "strain": -0.2, "hoarse": -0.2, "hush": -0.15, "bone": 0.05}` per
game day (`:52`), `OUT_BODY` = OUT without bone (in the world `Body.tick` moves the bone itself, `:53`);
`IN_CRADLE`/`IN_CRADLE_BODY` (`:314-315`). Who drifts: `med_drift` kinds themselves (frame/cocoon in tick and bg, cradle,
berth: nothing moves), everyone else by the hive beat step 8 (`manager.py:1096-1126`). **A new `med` key not in `OUT`
never recovers** unless something drifts it (pitfall 13).

`settle(H, n, now, away, regen=True)` (`:146-176`) and `fresher(H, n, med)` (`:179-187`): back in the world, the index's
newer `med` (by `mt`) is copied in and the blood is set from the clock (never past `STOP_LOSS` or the loss she had).
`since(dev, slot, nid, now)` (`:190-201`): per-slot start time keyed by nid (`dev["held_t"]`). `every(ah, key, now, gap)`
(`:267-275`): clock-time rate limit for event words (`ah["evt"]`). `sedate`/`unsedate` (`:278-289`): keep one sedation
effect of a given magnitude alive. `unseen(H, dev)` (> 80 m from the player), `has_caste(H, hive, caste)`, `near_player`,
`fx(H, msg, pos)` (broadcast only within 128 m).

The Cantor's other levers (`cantor.py`): `DOCTRINE_WANTS` (`:148-154`) where rested stock goes; `_staff` (`:236-255`)
fills dynamo slots while power < 0.95 or lumen < 8, looms in a labour hive (25% elsewhere); `_rested` (`:258-282`) picks
workers from berths/cradles/pens out of the world; `_order` (`:116-133`): out of the world -> `put_record` at once; in
the world -> an order `{"id", "to": dev_id, "why", "t"}` in `hive["orders"]` for a Keeper, or `holds.crown_task` for a
crowned woman going to a loom/dynamo/vine. `_orders` (`:157-182`) and `alien_mind._bg_orders` (`:1048-1088`) carry out
orders for people who left the world.

## 16. The captive mind's interface with devices

Calls from `devices.py` (all guarded): `on_enter` (`:494`), `on_transfer` (`:618`), `on_release` (`:711`),
`on_release_record` (`:758`), `on_return` (`:855`), `on_touch` (`:890`), `tick` (`:907`), `face` (`:931`), `step`
(`:989`), `mode_words` (`:1088`). (The devices.py docstring mentions `captive_mind.on_event`; no such function exists -
events arrive as the `events` argument of `captive_mind.tick`, `captive_mind.py:1140-1182`.)

Per-kind tables in `captive_mind.py` a new kind should get (everything falls back to neutral if absent):

| table | line | role |
|---|---|---|
| `KIND_MODES[kind]` | 187-198 | the modes she can be in (fallback `NEUTRAL` 199) |
| `_kind_scores` branch | 767-836 | scores each mode from the drives `_drives` (738-764) and the device's `st` |
| `SPEC[mode]` | 142-185 | `(hold.m, struggle, sag, eyes, line gap, gaze, call)`; `hold.m` must be a documented mode (`tests/test_hollow_captive_mind.py:55-57` `DOC_MODES`) |
| `EVENTS[word]` | 213-245 | what an event word does: forced mode + seconds, line key, feelings, a once-per-hold memory. Words not in `EVENTS` do nothing (except `work`: a 10% thought) - e.g. the organ's `hum`/`breathless`/`break`, the dynamo's `walk`, the memory's `shield`/`read`, the echo's `silence`/`voice` are informational |
| `EV_KEY`, `EV_MODE` | 246-248 | per-(kind, event) overrides |
| `WORDS[(kind, mode)]` | 251-280 | panel words (`PLAIN_WORDS` 281-292 fallback) |
| `PAINS[kind]` | 957 | the discomfort she names; `_feelings` per-kind branches 903-915 |
| `P_DEVICE[kind]` | 1924-1950 | the language-model persona sentence |
| `LINE_KIND` | 200 | line-table prefix (`dynamo` -> `wheel`) |
| `_will` | 1221-1233 | the will channel (below) |
| `_step`, `_face` specials | 1280, 1295-1308, 1402-1403 | dynamo walks, berth slow motion, memory eyes open, cradle eyes half shut |

The will channel (mind -> device): `_will` writes into `ah` while she is in the mode, 0..1 =
`clamp(0.25 + 0.4 will + 0.15 courage + 0.2 stub - 0.4 quell - 0.3 tired - 0.2 ex)`, else decays x0.6 per tick:
`ah["resist"]` (loom: the crown punishes; **dynamo: written, never read** by `dev_dynamo`), `ah["shield"]` (memory reads
up to 70% slower), `ah["break"]` (organ breaks the chord), `ah["silence"]` (echo keeps her voice slower, may suppress a
forced line).

Lines: `captive_lines.LINES["<kind>.<mode>"]` and `"<kind>.enter"` as `(plain, strong)` pairs, `THOUGHTS[...]`; the tests
require >= 4 pairs per key and >= 3 thoughts, for the keys listed in `tests/test_hollow_lines.py:46-58` (`DEVICE_MODES`,
hard-coded in the test). Captive-mind test: every mode of every `KIND_MODES` kind must be reachable
(`test_hollow_captive_mind.py:433-461`, scenarios in `scen()` `:304+`).

## 17. Holds that meet devices: the crown, the tether, `CROWNED`

* `CROWNED = ("loom", "dynamo")` (`devices.py:52`): `_put` keeps the crown (`:467`) and clamps one on if missing
  (`:481-486`); `put_record` creates a crown record (`:541-545`); `_release` prises it off when she is freed/rescued from
  one (`:702-708`). Leaving for any other kind: `unhook` takes it off quietly.
* `holds.Crowned` (`holds.py:1466-1711`) walks a crowned woman (not held) to `crown["task"]`: a free loom seat or wheel
  place (`_work_devs` `:1352-1368`: looms first, the wheel first when power < 0.6; skips broken, off, jammed, recently
  unreachable), the vine when hunger or thirst > 0.6 (portions until <= 0.35, max 5), or a spot to wait; at the device it
  calls `H.devices.put(npc, dev, by=crown["by"], how="crown")` (`:1567-1574`). `crown_task(H, n, task, hold=None)`
  (`:1907-1928`) is the Cantor's/Keeper's order. In a device the crown's will is not grown (`_crown_step` returns at
  `:1893-1894`) but its grip still tracks power/reach, and power <= 0.05 or a dead Cantor makes it go slack
  (`:1887-1891`).
* Tether: `_put` takes it off quietly (`unhook`); `holds._tether_step` drops a tether if she is in a device
  (`:1206-1208`); `tether_on` refuses anyone held (`:922-923`). `holds.QUIET` (`:74`) lists the silent reasons.
* `Tethered`/`Crowned` carry `tether_ok`/`crown_ok`, `ahold_ok = False`; `hooks.switch_ok` lets a hold's own actions run.

## 18. Logistics and the gallery

`Logistics` (`logistics.py`, `H.logi`):
* `store(hive, items)` (`:40-50`): into the hive's vaults in `hive["a"]["vaults"]` order (only loaded vault chunks; a
  chest tile `{"type": "chest", "inv": 27 slots, "owner": None, "plot": "hive:<id>"}` is made if missing,
  `:52-76`), the rest into `hive["vault_q"]` (max `Q_MAX = 400` stacks, oldest dropped); `flush` every 5 real s
  (`:135-143`). `H.deposit(hive, items, money, why)` = `_stow` -> `store` (`manager.py:638-653`).
* `drop_on_line(hive, item, near)` (`:84-102`): if the player is within `WATCH_R = 96` of the hive and the nearest belt
  (metric `dx^2 + dz^2 + 4 dy^2`) is within 36 and still a belt block -> an item entity on top of it (owner
  `"hive:<id>"`, pickup delay 3 s); else `store`.
* `step(dt)` (`:104-133`): for hives within 136 of the player, every item entity **within 60 of the hive centre**: on a
  belt -> velocity 1.1 b/s along `meta & 3`, centred; on the gullet (or near `hive["a"]["gullet"]`) -> removed, stored,
  fx `hollow_gulp`. One gullet per hive. `hooks.item_ok` (`hooks.py:357-359`) keeps hive-owned items from being picked up.

Gallery (`gallery.py`): the hive's NPC Display Stands (`sim/display.py`) - **not devices**: a woman on a stand has
`n.d["display"]` (exclusive with `ahold`; `_refuse` says "held elsewhere"), taken stage `gallery`, and takes no device
capacity. `stock(H, hive)` (`:149-208`) leaves orders `{"id", "to": "stand:x,y,z", "why": "gallery", "t"}` for rested
captives from berths or pens (`_rested` `:100-109`); `place(H, hive, n, cell, by)` (`:211-291`) releases her device with
`"transfer"`, takes the tether off (`"stand"`), and calls `DisplayStands.enter_active(n, cell, by, cfg=variation(...),
how="hollow")`, which cleans the settings and checks the room and the pose envelope (`display_cfg.clean_cfg`); on refusal
she is put back. `study(H, hive, wright, cell)` (`:294-333`) adjusts a stand through `DisplayStands._apply_cfg`, as the
player's stand panel does. This is the reference for "intricate player controls like the NPC Display Stand": its panel
and envelope live in `sentient/sim/display.py` and `sentient/sim/display_cfg.py`.

## 19. The fourteen kinds

Each line below: identity (dev_basic) - state - body and mind per tick - outputs - panel - special hooks. Rates per game
hour unless marked; `h = dtc / 50`.

**berth** - Transport Rack stasis pod (`dev_basic.py:22-41`, `dev_berth.py`). Pose `berth` (supine; body_at: head at the
anchor, feet toward A+d: `c + d*(0.5 - 0.22*height)`, y + 0.12, yaw `atan2(dx, dz)`), stasis, draw 0.01, free "Open the
pod" (3 s), touches five pressures (forearms 0.3, shins 0.25, head 0.2), `needs_power` True, `med_drift` True.
`st0 = {"fog": cfg fog or 0.6, "on": True}`; `field()` (`:49-60`) turns the mist off below power 0.15 and on again from
0.2, `st.fog` = cfg fog or faded with power. Tick: the framework freezes the body; consciousness drifts to 0.55 (-0.01
/clock s from above, +0.004 from below unless pain >= 0.5); mist off -> event `wake` once and consciousness climbs to 0.95
at 0.03/s; `mirror(med)`; `tell({"on": 0, "fog": 0.05})`. bg: `med.bl_t = now` (time stands still for her blood).
catch_up: `settle(regen=False)`, consciousness 0.55. No output (the hive's store: at each Cantor decision every berth
occupant has a 15% chance of being sent on when a destination is free - the unread to the memory loom, the rest where the
doctrine wants stock, `cantor.py:214-217`; the gallery and the wheel's staffing draw from here too). Panel: free only; fields
`fog` (range 0..1, step 0.05) and `glow` (color); vitals `{"stasis", "since"}` (game hours); snap `{"fog"}`.

**frame** - Harvest Frame + Lumen Gland (`dev_basic.py:44-55`, `dev_frame.py`). Pose `frame` (upright, default
body_at), draw 0.02, free "Unclamp her" (2.5 s), touches forearm pain 0.35, hands 0.4, back/feet 0.3; `med_drift`,
`needs_power`. `st0 = {"gem": 0.0, "gk": None, "flow": 0.0, "on": True}`; `dev["proc"]` = the session `{who, ml, done,
t0, pend, fill, halt_t}`. Plasmapheresis in sub-steps of <= 10 clock s: rate 5 ml/clock s (x1.2 harvest doctrine), x
`clamp((power - 0.1)/0.2)`, slowing past 0.2 blood loss to 20% at 0.32 where it stops (`STOP_LOSS`), half below
consciousness 0.8, none below 0.3; the gland holds up to 350 ml of her blood while the pumps run (counted in her loss;
rinsed back at the session's end, on halt, power loss, or a transfer; left in the gland if she is pulled out any other
way). A session is 800 ml or deficit 0.6 (margin 0.005); resumes when the deficit falls below 0.15. Each ml: deficit
`+1.7/(0.55 blood_max)`, thirst +0.0002, energy -0.0001; loss > 0.18 holds nausea >= 0.15 + 2(loss-0.18); vasovagal
faint chance `0.3 (loss-0.2)/0.12` per game hour, at most every 2 h (sedation 0.97 for 25 s). Events: `tingle` (~1/min,
>= 30 s), `dizzy` (> 0.18, >= 45 s), `cold` (> 0.25, >= 90 s), `faint`, `gem`. Output: every 250 ml of plasma a gem -
`st.gem` grows 0..1, `st.gk` chosen by `pick_gem` (quality `1 - 0.8 deficit - 1.5 loss`; quartz commonly, diamond ~1-3%,
existing item keys only, seeded by dev id and `out`); `_drop` (`:356-376`): `H.logi.drop_on_line(hive, item, near=a)`,
`out` +1, `stats.gems` +1, `hive.lumen` +1, fx `hollow_gem {pos, k}`, her next tick hears `gem`. bg runs the same draw on
the blood clock (`med.draw` accumulates); catch_up `settle(regen=True)`. work: rinse away for an occupant moved out
unseen, gem growth from `pend`, a halted frame restarted by a Wright when unseen for 3 game hours. Panel: `halt` ("Halt
the draw": `st.on` False, alarm +0.05, notice); restart is the hive's (`Frame.restart`); field `glow`; vitals
`{"plasma_ml", "deficit", "flow"}`; snap `{"flow", "gem"}`. Cantor: rotated out at deficit >= 0.55.

**cocoon** - Lithic Cocoon (`dev_basic.py:58-71`, `dev_cocoon.py`). Pose `cocoon`, draw 0.005, warmth 1.2, free "Cut
her out" (8 s), touches seven pressures/cold (back 0.5, upper arms and thighs 0.4, neck 0.35, abdomen cold 0.3),
`needs_power` False (the resin holds; power failure frees nobody), `med_drift`. `st0 = {"grow": 0.0, "cr": 0}`. Tick:
bone -0.03/h to 0.6; hypercalcaemia `x = (1-bone)/0.25`: nausea >= 0.35x, thirst +0.03x/h, energy -0.012x/h;
`drift(OUT_BODY)`; event `crack` after a crack. bg: `med.bone` the same. work: `st.grow` 0 -> 1 over 48 held hours (a
third as fast once her bone is at the floor; the shell keeps it between women), `cr = min(9, int(grow*10))`; a Wright
cracks a full shell by itself when unseen. `ripe(dev)` = grow >= 0.95; `crack(H, hive, dev, by=None, push=True)` gives
1-4 gems by growth from 0.5 (emerald/sapphire/ruby, diamond 4% -> ~17%) into the vaults (`logi.store`), resets growth,
`stats.geodes`, fx `hollow_crack`. on_free (not transfer): ripe geodes fall as item entities at the stand for whoever
cut her out. Panel: free only; vitals `{"bone", "growth"}`; snap `{"grow", "cr"}`. Cantor: out at bone <= 0.72.

**cradle** - Hush Cradle (`dev_basic.py:111-125`, `dev_cradle.py:318-446`). Pose `cradle` (curled, hanging: body at
anchor y - 3.6), draw 0.005, exertion 0.03, warmth 1.3, free "Cut her down" (3 s), touches back 0.2, upper arm cold 0.2,
thigh 0.2; `needs_power`, `med_drift`. `st0 = {"on": True, "pulse": 0.0}`; vapour on while dev on and power >= 0.1.
on_enter: a frantic woman (fear > 0.7) gets sedation 0.95 for her first 40 clock s, everyone 0.7 refreshed 30 s. Tick:
deep window -> `wake` once when it ends; energy +0.098/h; parts mend `0.015 x max x (0.5 + immune)`/h (a third when
fractured; not while bleeding); hunger/thirst ease toward 0.25 at 0.1/h; bone +0.01/h; `drift(IN_CRADLE_BODY)` (plasma
-0.75/day, strain/hoarse -0.6/day, hush +0.96/day); vapour off -> `OUT_BODY`. `st.pulse` 0.95 deep / 0.55 / 0.15 off.
catch_up mends at both rates, caps hunger/thirst 0.35, keeps her drowsy. on_free: sedation 0.5 lingers 60-120 s. Panel:
free only; vitals `{"sedation"}`; snap `{"pulse"}`. The hive's recovery station: `first_station` sends hush < 0.3 here
first; the Cantor moves rested women (plasma < 0.12, bone > 0.85, strain < 0.2, hoarse < 0.3, hush >= 0.35) on.

**loom** - Labor Loom (`dev_basic.py:74-91`, `dev_loom.py`). Pose `loom` (seated, y + 0.625), **fed False**, draw
0.005, exertion 0.3, free "Draw her arms free" (3 s), touches forearms/hands grab 0.45-0.5, neck pain 0.25; in `CROWNED`.
`st0 = {"tray": 0, "on": False}`. Tick (powered `clamp(power/0.2) > 0`, not out cold): strain +0.05/h (x3 when energy <
0.15), energy -0.04/h down to 0.05; forearm pain >= 0.08 + 0.45 strain; `ah["resist"]` (from her mind) -> the crown
pulses (>= 8 clock s and >= 4 real s apart: crown pulse 1.0, head pain >= 0.5, fx `hollow_pulse`, event `pulse`);
`ah["eff"]` = 1 (0.5 slumped) x (0.4 resisting); events `work`/`slump`/`pulse`. bg: strain only. catch_up: copies med,
drains energy, raises thirst/hunger (capped 0.8). work: per-slot `dev["prog"]` += eff x power x h (out of the world eff =
1 - 0.5 strain); a part per whole hour into `st.tray` (max 4); a full tray or one 3 game hours old goes to the vaults
(`logi.store`; `neural_silk` 0.45, `chitin_plate` 0.35, `lumen_cell` 0.2; `hive.parts`, `stats.parts`).
`collect(H, hive, dev)` hands the tray to a Drone/Wright. Panel: free only (she stays crowned unless freed, when the
crown is prised off); vitals `{"strain", "made"}`. Cantor: out at strain >= 0.85; staffed in labour hives.

**memory** - Memory Loom (`dev_basic.py:94-108`, `dev_memory.py`). Pose `memory` (seated reclined, y + 0.5), draw 0.03,
free "Lift the halo" (2 s), touches head pain 0.45, head pressure 0.4, neck 0.3. `st0 = {"on": False, "img": []}`;
`dev["sess"][slot] = {"nid", "p", "k", "t", "kin", "done", "after", "map"}`. Tick: progress `p += power x (1 - 0.7
shield) x h / 1.0` (a session is a game hour unshielded); `ah["dazed"]` past 0.05; `shield` event every 12 s while
shield > 0.3; thresholds: home 0.15 (`H.learn_town`), places 0.40 (towns she knows, landmarks/discoveries into
`hive["known_places"]`, an explorer guild's map), kin 0.65 (lure profiles in `hive["lures"]` - only living adult women
of her town the hive does not already have, `target_ok` + no `ax`), face 0.85 (`hive["faces"]` +1); events
`taken_home`, `taken_map`, `taken_kin`, `taken_face`, then `read` (record and index `taken.read`); after-effects (also
when lifted early past 0.05): `med.memgap` 1-3 days per name, head pain >= 0.45, a 30 ml nosebleed, fx `hollow_bleed`.
bg: the same with shield 0.25; home from the index; the record is loaded once at the end. work: `st.on`, `st.img` (what
the light cloud shows). Panel: free only; vitals `{"read"}`. Cantor: read -> the doctrine's wants; unread berth
occupants are sent here.

**organ** - Choir Organ alcove (`dev_basic.py:128-138`, `dev_organ.py`). Pose `organ` (upright), draw 0, free "Unfasten
her" (4 s), touches back 0.5, neck pressure 0.45, neck pain 0.3. `st0 = {"hum": 0.0, "n": 0, "brk": 0.0}` (the same on
every alcove: one chord). Tick (conscious): hoarse +0.06/h, thirst +0.04/h, neck pain >= 0.06 + 0.35 hoarse;
`ah["break"]` -> the chord breaks (>= 10 clock s and 5 real s apart: `st.brk` +0.6, alarm +0.05, fx `hollow_chord`
broken, noise `chorus`); else `hum`, and `breathless` sometimes. bg: hoarse. work: `st.hum` eases to voices/slots
(tau 6 s), `brk` heals over 30 s; the lead alcove (lowest id) sounds the chord every 20 clock s (>= 10 real s) when the
player is within 120 (noise + fx). on_free (freed/rescued): `alien_mind.on_alarm("chord")`. The manager's reach comes
from the voices (section 9). Panel: free only; vitals `{"hoarse"}`. Cantor: out at hoarse >= 0.85.

**dynamo** - Lumen Dynamo (`dev_basic.py:140-163`, `dev_dynamo.py`). Pose `wheel`, **3 slots**, **fed False**,
exertion 0.55, draw 0, free "Step her off the wheel" (2 s), touches feet pain 0.35, shins 0.3; body_at = the blueprint's
walker cells (`dev["walk"]`) or along the axle at -0.9/0/+0.9, y - 3.0; in `CROWNED`. `st0 = {"spin": 0.0, "n": 0,
"jam": False}`. Tick: energy < 0.08 -> `ah["spent"]` (event `collapse`) until 0.35; walking unless down or jammed;
strain +0.07/h (x3 when energy < 0.15) while walking or hanging spent in a turning wheel; energy -0.06/h to 0.05,
thirst +0.02/h; stumble chance `(0.006 + 0.03 strain + 0.05 if energy < 0.3) x dtc` (>= 6 real s apart; shin pain
0.25); foot pain >= 0.1 + 0.4 strain; events `walk`, `stumble`, `collapse`. bg: strain unless jammed. work: spin eases to
0.25 rad/s per walker on her feet (tau 8 s), 0 jammed. The manager makes 0.35 power per walker on her feet. Panel: `jam`
("Jam the axle": spin 0, fx `hollow_crack`, alarm +0.1, noise `bang`, `alien_mind.on_alarm("noise")`); `unjam` reaches
`act` but refuses the player; vitals `{"strain"}`; snap `{"sp": spin x 2.4 / 1.2}` while she walks. Cantor: staffs it
while power < 0.95 or lumen < 8; out at strain >= 0.85.

**maw** - Sorting Maw (`dev_basic.py:166-178`, `dev_maw.py`). Pose `maw`, `capacity` False, draw 0.01, free "Pull her
out" (1.5 s), touches six grabs/tickle/touch. `st0 = {"busy": False}`. `intake(H, hive, dev, n, by)` = `put(...,
how="intake")` ("busy" if another is in it). Tick by **real** seconds (`ah["mw"]`): 0 s fx `hollow_maw` + `feelers`; 2 s
the strip (`why="maw"`) and the scan (an explorer's town learned); 4 s the mark (`med.mark`, `taken.mark`, left hand
pain >= 0.6, fx `hollow_mark`) + `mark`; 6 s `through`; 8 s moved on by the tick if the beat has not. `onward`: to
`H.first_station(hive, n)` by `transfer`, else released (`"intake"`) with a pen order for a Keeper. bg: mark, first
station by `put_record`, else a pen. work: moves on finished occupants; twitches at the player walking under the arch.

**echo** - Echo Cistern (`dev_basic.py:181-191`, `dev_echo.py`). Pose `echo` (kneeling), draw 0.01, free "Lift the
bell" (2.5 s), touches neck pain 0.45, neck pressure 0.4, shins 0.3. `st0 = {"on": False}`; `dev["sess"][slot] =
{"nid", "p", "t", "say_t", "done"}`. Tick: progress `power x (1 - 0.7 silence) x h / 1.0`; every `30 x (1 + silence)`
clock s (>= 8 real s) a forced line (`captive_lines` `"echo.speak"` naming a loved one) - or, holding silence > 0.5, a
`silence` event with chance `0.6 silence`; at 1.0: `med.voice`, `taken.voice` (record, index), every lure profile read
from her marked `voice: true`; events `speak`, `silence`, `voice`. bg: the same with silence 0.25, the record written
once. work: `st.on` while a session runs. Panel: free only; vitals `{"voice"}`. Cantor: voice kept -> the doctrine's
wants.

**vine** - Nutrient Vine (`dev_basic.py:194-207`, `dev_vine.py`). A fixture (`holds` False, `capacity` False, slots 0 -
but blueprint specs give it 1 slot). `st0 = {"pods": 1.0}`; work refills over 2 game hours. `serve(H, hive, dev, n)`:
pods >= 0.2 -> `n.body.consume(food=hollow_gel)` (item values), pods -0.2; `bowl(H, hive, dev)` -> a `hollow_gel` item
for a pen, pods -0.2. Used by `holds._serve` (crowned workers) and `HollowFeed` (Keepers, pens).

**skinvat**, **rest**, **nexus** - fixtures in `dev_fixtures.py`. Skin vat `st0 {"grow": 0.0}`; `start(H, hive, dev,
mask_nid)` uses one `hive["faces"]`, grows over a game day (x power), then `units.remask` for the Mask (new name and face
of the nearest town's culture; fx `hollow_mask`, `npc_look`). Rest niche: `rest(H, n, dtc)` mends one of the Hollow
standing within 2.5 of a niche (0.25 part hp/h, bleeding, blood 0.05/h). Dais: `st0 {"glyphs": 0.0}`; `speak(H, hive,
dev, on)` lights the ring.

## 20. Where the rest of the hive names device kinds

The kind registry is the `KINDS` dict, but behaviour that *uses* kinds is spread over these places - each must learn a
new kind or the kind sits unused:

| place | what is kind-specific |
|---|---|
| `manager._prefill` `:497-498` | `fav` kinds per doctrine (prefill order) |
| `manager.first_station` `:844-858` | intake order: cradle (hush < 0.3), then per doctrine |
| `manager._hive_beat` `:1044-1047`, `:1062` | dynamo makes power; organ voices make reach |
| `cantor.DOCTRINE_WANTS` `:148-154`; `_stock` `:199-217`; `_staff` `:236-255`; `_rested` `:258-282`; `_order` `:120` | rotation thresholds, staffing, worker sources, crown tasks |
| `holds._work_devs` `:1352-1368`, `_task_ok` `:1390-1404`, `_assign` `:1407-1436` | which devices a crown walks her to |
| `alien_mind._wright` `:501-553`, `alien_actions.HollowTend._do` `:2051-2086`, `HollowLead` `:1334+`, `HollowFeed` | Wright chores; Keepers' moves; feeding |
| `gallery._stock` `:198`, `_rested` `:100-109` | gallery sources and fitness |
| `town_watch` percept `held` (`hooks.percept` `:274-276`), `HollowFree` | witnesses, rescuers (any kind, automatic) |
| `hive_gen` `:49-88` + builders `:447-609` + `build` `:724-769` | `CAPTIVE_KINDS`, `SLOTS`, `COUNTS`, `PLUS`, `CAP`, slot coordinate tables, placement |
| `captive_mind` tables (section 16), `captive_lines`, `alien_lines` (`{device}` noun) | the mind |
| browser: `web/js/hollow/devices.js` `KIND` (`:582`, `DEVICE_KINDS` `:1577`), `poses.js` `holdPose`, `devpanel.js` `OWN` / `_state`, `textures.js` `HDEV_SIGIL`, `fx.js` | visuals, pose, panel |
| `docs/hollow.md` | blocks, hold.k table, tile `st`, panel actions, kinds table, modes |
| tests | see the checklist |

## 21. How to add a new kind

### 21.1 The checklist

Server, in this order:
1. **Block** - append `(kind, label, shape, colour, light)` at the **end** of `HOLLOW_DEVICE_DEFS` (`blocks.py:823-839`).
   Existing shape only. New id = 485 + index.
2. **Bones** - a class in `dev_basic.py` (`@register`, subclass of `Kind`): `kind`, `label`, `noun`, `describe`, `pose`,
   `slots`, `touches` (non-intimate parts only), `free_label`, `free_s`, `draw`, `warmth`, `exertion`, `fed`, `stasis`,
   `holds`/`capacity` for fixtures, `body_at` if not upright on the anchor. (Keeping the bones here means the kind still
   exists if its procedure module fails to import - `load_kinds` keeps the basic kind.)
3. **Procedure** - `sentient/hollow/dev_<kind>.py` (file name must start `dev_`): a subclass registered over the bones
   with `needs_power`, `med_drift`, `st0`, `on_enter`, `tick`, `catch_up`, `bg`, `work`, `on_free`, panel hooks,
   `vitals`, `snap`, extension methods + module shorthands. Rules: closed-form or sub-stepped rates (dtc up to a day);
   caps that never kill; real-time floors for chatty events; per-device state on `dev`, per-occupant state on `ah`
   (JSON-safe), per-slot state keyed by nid (`since`, `_sess` patterns); `tell`/`shown` with the same steps in tick and
   work; `act` refuses everything but player-safe verbs; `fields` safe with `H=None`.
4. **med** - a new lasting field: add its recovery to `dev_cradle.OUT` and `IN_CRADLE` (`:52`, `:314`; the `*_BODY` dicts
   follow), its threshold to `cantor._stock`, to the cradle's "rested" test, `cantor._rested`, `gallery._rested`; show it
   in `vitals`.
5. **Blueprint** - in `hive_gen.py`: a slot table, `COUNTS`/`PLUS`/`CAP` entries, `SLOTS` if not 1, `CAPTIVE_KINDS` if
   it holds stock, a builder calling `self.device(kind, a, f, stand, room)` (+ `reserve` of cells its visuals need), the
   builder called from `build()`. Every doctrine x size must build >= 1 (test). Stand: a standing cell reachable from
   the gate and back; a hanging device needs a solid cube above and its stand under it; carpets people walk onto go in
   the test's `WALK_IN` (`test_hive_gen.py:419`). Below the surface every open cell must be lined.
6. **Hive use** - `first_station` / `DOCTRINE_WANTS` / `_prefill` fav (who gets put in), `cantor._stock` (when she is
   taken out), `alien_mind._wright` + `HollowTend._do` (if the hive tends it: restart, collect...), `holds._work_devs` and
   `CROWNED` (if crown-driven labour), power `draw`.
7. **Logistics** - outputs via `H.logi.drop_on_line(hive, item, near=dev["a"])` (watched on the belt) or
   `H.logi.store(hive, items)` (vaults), counters in `hive["stats"]` / `hive["lumen"]`/`hive["parts"]`, an fx. Items must
   exist in `sentient/items/items.py` (`I.ITEMS`).
8. **Mind** - `captive_mind`: `KIND_MODES`, a `_kind_scores` branch, any new `SPEC` mode (its `hold.m` documented),
   `EVENTS` for event words that should matter, `WORDS`, `PAINS`, `P_DEVICE`, `_will` if the mind pushes back;
   `captive_lines`: `"<kind>.enter"` and `"<kind>.<mode>"` (>= 4 pairs), `THOUGHTS` (>= 3).
9. **Browser** - `devices.js` `KIND[kind]` (required by the test), a `poses.js` case if no existing pose fits (unknown =
   standing), `devpanel.js` `OWN`/`_state`, `textures.js` `HDEV_SIGIL[kind]`, `fx.js` for new fx.
10. **Docs** - `docs/hollow.md`: blocks list, `hold.k` table, tile `st`, panel actions, device kinds table, modes.
11. **Tests** - a unit section with the fakes of `tests/test_hollow_work_devices.py:46-223` (`fake_h`, `hive_rec`,
    `dev_rec`, `person`, `hold`, `run_ticks`); update `tests/test_hollow_lines.py` `DEVICE_MODES`; check
    `tests/test_hollow_captive_mind.py` reaches every new mode (`scen` may need a case); `test_hive_gen.py`,
    `test_hollow_devices.py`, `test_hollow.py` (word scan) run as they are.

### 21.2 Worked example: a minimal kind modelled on the frame and the organ

An illustrative kind, "the Ichor Still" (`still`): a seated woman under a ribbed hood; a warm mist draws a salt-sweat
that the still distils into lumen cells. It shows every contract point: a capped, recoverable `med` field, closed-form
rates, background and catch-up, an output to the belt, a halt lever (the only player action), an alien restart, a
cosmetic field, vitals, snap, an event the mind understands. It stays inside every rule (adults only via the framework,
non-intimate parts, never kills, no harm lever). Names and numbers are placeholders for the designers.

`sentient/world/blocks.py`, last line of `HOLLOW_DEVICE_DEFS`:
```python
    ("still",   "Ichor Still Hood",        "chair",  (60, 90, 70),    5),
```

`sentient/hollow/dev_basic.py` (bones):
```python
@register
class Still(Kind):
    kind = "still"
    label = "Ichor Still"
    noun = "the ichor still"
    describe = "A ribbed hood of chitin over a seated woman; a warm mist draws a salt-sweat from her skin, distilled into lumen."
    pose = "memory"                 # an existing seated pose until the browser has its own
    touches = (("l_forearm", "pressure", 0.3), ("r_forearm", "pressure", 0.3), ("neck", "pressure", 0.25),
               ("back", "pressure", 0.3))
    free_label = "Lift the hood"
    free_s = 2.5
    draw = 0.01
    warmth = 1.3
    exertion = 0.05

    def body_at(self, dev, slot, n=None):
        cx, ay, cz = _c(dev)
        return [cx, ay + 0.5, cz], yaw_of(dev.get("f", 0))
```

`sentient/hollow/dev_cradle.py` (recovery for the new field):
```python
OUT = {"plasma": -0.25, "strain": -0.2, "hoarse": -0.2, "hush": -0.15, "bone": 0.05, "salt": -0.3}
IN_CRADLE = {..., "salt": -0.9}
```

`sentient/hollow/dev_still.py` (procedure):
```python
"""The Ichor Still (docs/hollow.md "still"): ... rates per game hour; st {"on", "flow", "salt"}; panel: halt only."""
from ..core import errors
from ..core.rng import clamp
from ..items import items as I
from ..life.memory import GAME_HOUR
from . import HOLLOW_GREEN
from .devices import register, KINDS
from . import dev_basic
from .dev_cradle import (OUT, OUT_BODY, f_, med_of, sm_med, drift, stamp, fresher, since, shown, tell, every, dev_on,
                         power_of, occupied, unseen, has_caste, fx)

SALT_H = 0.05        # med.salt a game hour at full power ...
SALT_CAP = 0.7       # ... never past this: the still stops drawing (it never kills)
THIRST_H = 0.06      # thirst a game hour (fed: the framework keeps it under FED_MAX)
TIRE_H = 0.02        # energy a game hour ...
TIRE_FLOOR = 0.1     # ... never below this from the still
PER_CELL = 0.1       # med.salt drawn to one lumen cell
HALT_WAIT = 3.0 * GAME_HOUR
STEPS = {"on": 0, "flow": 0.1, "salt": 0.05}       # what is worth telling the browsers (tick and work alike)


def _rate(hive, dev):
    if not dev_on(dev) or not (dev.get("st") or {}).get("on", True):
        return 0.0
    return clamp((power_of(hive) - 0.1) / 0.2)


@register
class Still(dev_basic.Still):
    needs_power = True           # power_fail lifts the hood
    med_drift = True             # it drifts every other med field itself (as the frame does)

    def st0(self, dev):
        return {"on": True, "flow": 0.0, "salt": 0.0}        # (tests pass a bare {"slots": n})

    def _draw(self, med, h, rate):
        salt = f_(med.get("salt"))
        got = min(max(0.0, SALT_CAP - salt), SALT_H * rate * h)       # closed form: a day in one step is exact
        med["salt"] = round(salt + got, 6)
        return got

    def _pend(self, dev, got):
        p = dev.setdefault("proc", {})
        p["pend"] = round(f_(p.get("pend")) + got / PER_CELL, 6)

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        since(dev, slot, n.id, f_(ah.get("t", now), now))
        med_of(n).setdefault("salt", 0.0)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if not n.alive or not n.d.get("ahold"):
            return []
        med = med_of(n)
        if fresher(H, n, med):                                   # the background ran on the index meanwhile
            med.update((H.s.npcs.index.get(n.id) or {}).get("med") or {})
        b = n.body
        h = max(0.0, f_(dtc)) / GAME_HOUR
        rate = _rate(hive, dev)
        got = self._draw(med, h, rate)
        drift(med, h, OUT_BODY)          # every field (salt too) recovers at the outside rate all the while, as the
        stamp(med, now)                  # frame's plasma does: salt settles a hair under the cap and keeps trickling
        evs = []
        if got > 0:
            b.thirst = min(1.0, b.thirst + THIRST_H * rate * h)
            if b.energy > TIRE_FLOOR:
                b.energy = max(TIRE_FLOOR, b.energy - TIRE_H * rate * h)
            neck = b.parts.get("neck")                            # (never an intimate part)
            if neck is not None and neck["pain"] < 0.05 + 0.2 * med["salt"]:
                neck["pain"] = 0.05 + 0.2 * med["salt"]
            self._pend(dev, got)
            if med["salt"] > 0.4 and every(ah, "dizzy", now, 60.0):
                evs.append("dizzy")                               # (a word captive_mind.EVENTS knows)
        st = dev.setdefault("st", {})
        st["flow"] = round(rate, 2) if got > 0 else 0.0
        st["salt"] = round(f_(med.get("salt")), 2)
        tell(H, dev, STEPS)
        return evs

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        sm = H.s.npcs.index.get(n.id) or {}
        if isinstance(sm.get("med"), dict):
            med_of(n).update(sm["med"])

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med = sm_med(sm)
        since(dev, slot, nid, now)
        h = max(0.0, f_(dtc)) / GAME_HOUR
        got = self._draw(med, h, _rate(hive, dev))
        drift(med, h, OUT)
        stamp(med, now)
        if got > 0:
            self._pend(dev, got)

    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        p = dev.setdefault("proc", {})
        k = int(f_(p.get("pend")))
        if k > 0:
            p["pend"] = round(f_(p["pend"]) - k, 6)
            for _ in range(k):
                self._drop(H, hive, dev)
        if not occupied(dev):
            st["flow"] = 0.0
        if not st.get("on", True) and dev_on(dev) and now - f_(p.get("halt_t"), now) >= HALT_WAIT \
                and unseen(H, dev) and has_caste(H, hive, "wright"):
            self.restart(H, hive, dev, None, push=False)          # nobody watching: the hive's Wright starts it again
        return shown(dev, STEPS)

    def _drop(self, H, hive, dev):
        item = I.make("lumen_cell")
        try:
            if H.logi is not None:
                H.logi.drop_on_line(hive, item, near=list(dev["a"]))
            else:
                H.deposit(hive, [item], 0.0, why="still")
        except Exception:
            errors.report("the Ichor Still: a cell to the line", who=dev.get("id"))
        dev["out"] = int(dev.get("out", 0) or 0) + 1
        hive["lumen"] = int(hive.get("lumen", 0) or 0) + 1
        a = dev["a"]
        pos = [a[0] + 0.5, a[1] + 1.8, a[2] + 0.5]
        fx(H, {"t": "fx", "kind": "hollow_still", "pos": pos}, pos)

    def restart(self, H, hive, dev, by=None, push=True):
        """The hive's Wright starts a halted still again - never the player."""
        st = dev.setdefault("st", {})
        if st.get("on", True) or not dev_on(dev):
            return False
        st["on"] = True
        dev.setdefault("proc", {}).pop("halt_t", None)
        if push:
            H.devices.touch(dev, now=True)
        return True

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        ht = dev.get("held_t")
        if isinstance(ht, list) and 0 <= slot < len(ht):
            ht[slot] = None
        dev.setdefault("st", {})["flow"] = 0.0

    def actions(self, H, hive, dev, viewer):
        on = bool((dev.get("st") or {}).get("on", True))
        return [{"a": "halt", "label": "Halt the still", "slot": 0, "enabled": on,
                 "why": None if on else "The still is stopped."}]

    def act(self, H, hive, dev, a, slot, by, conn):
        if a != "halt":                     # the only player verb: it stops; nothing starts or adds harm
            return False
        st = dev.setdefault("st", {})
        if not st.get("on", True):
            return True
        st["on"] = False
        st["flow"] = 0.0
        dev.setdefault("proc", {})["halt_t"] = round(H.now(), 1)
        hive["alarm"] = round(clamp(f_(hive.get("alarm")) + 0.05), 4)
        H.devices.touch(dev, now=True)
        if conn is not None:
            H.s.send(conn, {"t": "notify", "kind": "info", "text": "The mist thins under the hood and stops."})
        return True

    def fields(self, H, hive, dev):         # (clean_cfg calls this with H=None, hive=None)
        return [{"k": "glow", "type": "color", "label": "Hood glow",
                 "value": ((dev or {}).get("cfg") or {}).get("glow", HOLLOW_GREEN)}]

    def vitals(self, H, dev, slot, n, sm):
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        return {"salt": round(clamp(f_(med.get("salt"))), 2)}

    def snap(self, H, dev, slot, n, ah):
        return {"flow": round(clamp(f_((dev.get("st") or {}).get("flow"))), 2)}


def restart(H, hive, dev, by=None):
    """Module-level shorthand for alien_mind (as Frame.restart)."""
    k = KINDS.get("still")
    return k.restart(H, hive, dev, by) if isinstance(k, Still) else False
```

The rest of the wiring for this example:
* `cantor._stock`: `elif kind == "still" and med.get("salt", 0.0) >= 0.6: to, why = ("cradle", "berth"), "drained"`;
  the cradle's rested condition `and med.get("salt", 0.0) < 0.15`; `cantor._rested` and `gallery._rested` likewise;
  add `"still"` to a doctrine's `DOCTRINE_WANTS`, `first_station` order and `_prefill` fav.
* `alien_mind._wright`: a `"restart"` job when `st.on` is False and someone is in it; `HollowTend._do` must find
  `kind_ext(dev["kind"], "restart")` (today it hard-codes the frame).
* `hive_gen`: `STILL_XZ = (...)`, `COUNTS["still"] = (1, 2, 3)`, `CAP`, `CAPTIVE_KINDS += ("still",)`, a builder in a
  hall with each stand reachable, called from `build()`.
* `captive_mind`: `KIND_MODES["still"] = ("endure", "struggle", "plead", "dizzy", "watch", "despair")`, a `_kind_scores`
  branch (reuse the frame's shape: dizzy from `c["salt"]`-like weakness), `WORDS[("still", m)]`, `PAINS["still"]`,
  `P_DEVICE["still"]`; `captive_lines`: `"still.enter"`, `"still.<mode>"`, thoughts.
* Browser: `KIND.still` in `devices.js`, `OWN.still = ['salt', 'Salt', '#c8e0ff', 'parched', (v) => v > 0.55]`, a
  `_state` row, a sigil; `hollow_still` in `fx.js` (unknown fx are ignored meanwhile).
* Tests: with the work-devices fakes - a game day in one `bg` step equals 1200 one-second steps; salt never exceeds
  0.7; thirst stays under 0.45 (+ one tick's worth, see pitfall 26) through the framework's `_body`; `act("halt")` stops
  it, `act("anything")` is False, `restart(...)` by the hive only; `clean_cfg({"glow": "#AABBCC", "x": 1}, {}) ==
  {"glow": "#aabbcc"}`; `set(vitals) == {"salt"}`, `set(snap) == {"flow"}`; cells reach the line/vaults and
  `hive["lumen"]` counts them.

Validation of this example (done for this map, on a scratch **copy** of `sentient/` with the four edits above, never in
the repository; harness `/tmp/claude-0/s/700943689241/scratchpad/factory/harness/check_still.py`): 24/24 checks pass -
block id 485 and `DEVICE_KIND`, the full kind registered over the bones, `st0` on a bare dict, `Devices.make`, 20 game
hours of `Devices._body` + `tick` a real second at a time (salt 0.6997, never past 0.7; thirst max 0.451; `dizzy`
events; neck pain), 9 cells to the line counted in `lumen`/`out` (the cap plus what drift lets it draw again), a big
`bg` step equal to many small ones, recovery outside and in a cradle, halt / refusal / hive restart / unseen restart,
`clean_cfg`, vitals/snap, `Devices.panel_spec` end to end (`actions == ["free", "halt"]`, `vit.salt`), the hive
record JSON-safe, the word scan clean. Building every doctrine x size hive from that copy confirms the blueprint test
constraint: the unplaced kind `still` is missing from all 15 hives (`test_hive_gen.py:294-296` would fail until
`hive_gen` places it).

## 22. Pitfalls and invariants

1. **The three mirrored records** (`ahold` / `dev["occ"]` / index `taken`) must only change through `devices.py`.
   Writing one by hand desynchronises them; `_heal` only repairs at load.
2. **A failed release can leave a stale `occ`**: `release()`'s exception path pops `ahold` but not the slot
   (`devices.py:676-679`); `Devices.work` then runs `bg` on a woman who is not held, and `_heal` re-marks her held
   at the next load. Keep `on_free`/`on_release` paths exception-free.
3. **`on_free` is not universal**: `release_record` (`:721-774`) and `put_record`'s cleanup of her old device
   (`:529-533`) skip it. Per-slot state must be self-healing - keyed by nid and checked in `work`/`tick` (frame:
   `rinse_away` for a vanished occupant `dev_frame.py:321-323`; memory/echo `_sess` restart when nid changes).
4. **Crowns outside the world**: `release_record` has no crown handling, so a woman freed from a loom/wheel while out
   of the world (the panel shows far occupants and offers `free`) keeps `rec["crown"]`; on activation `holds.on_activate`
   walks her back to work.
5. **The player's action names are not validated** against `actions()` (`devices.py:1157-1168`), nor `enabled`. `act`
   is the gate.
6. **`Kind.slots` is ignored for blueprint devices**: `make` uses `spec["slots"]` and hive_gen gives
   `SLOTS.get(kind, 1)` - fixtures get 1 slot although `Kind.slots == 0` (verified). Add multi-slot kinds to
   `hive_gen.SLOTS`.
7. **`st0` runs on partial dicts** (no `body`/`walk` at `make`; tests pass `{"slots": n}`) and, with `body_at`, is
   **unguarded at `make`: one exception aborts the founding of the whole hive**; **`fields` runs with `H=None,
   hive=None`** (`clean_cfg`); **`vitals` errors are swallowed silently**.
8. **Units**: `dt` real vs `dtc`/`now` clock. Kind rates per game hour of clock time; event spam floors need real time
   (`_ready` with `s.tick_n * 0.05`), since at a high `clock.scale` a 1-real-second tick is many clock seconds.
9. **Large steps**: `work`/`bg` may get `dtc` up to a game day (far beats, sleeping, clock jumps). Closed form
   (`drift`) or sub-steps (`dev_frame.SUB = 10`); test "a day in one step equals many small ones"
   (`test_hollow_body_devices.py:639-644`).
10. **Persistence is JSON**: string keys, lists, plain values; nothing on the `Kind` singleton; runtime-only state in
    `n.ahold_rt`/module dicts is lost on reload by design.
11. **Return within 25 clock s** of leaving the world: no `catch_up`, and the first tick overwrites `sm["med"]` with the
    record's older `med` unless the kind checks `fresher()` (body kinds do; loom/organ/dynamo/echo lose < 25 s).
12. **Power failure is edge-triggered**: `power_fail` runs only when power crosses 0.05 downward (`manager.py:1058-1060`);
    `first_station` and `cantor._free_dev` do not check power, so someone put in while it is already failed stays held.
13. **New `med` keys never recover** unless added to `OUT`/`IN_CRADLE` (or drifted by the kind), and the Cantor never
    rotates on them unless `_stock` learns the threshold - i.e. a new procedure would accumulate forever.
14. **"No device kills" is not enforced by the framework**: unfed kinds (loom, dynamo) raise thirst to full in ~10-16
    game hours of work; full thirst kills after ~40 more (`body.py:515-516`) unless the Cantor's rotation (strain >= 0.85)
    finds a free cradle/berth (`_free_dev` returns None when none is free). Out of the world `catch_up` caps thirst at
    0.8 (no death there). Every new kind needs caps and a guaranteed way out.
15. **Clock-time throttles at a fast clock**: touches (3-7 clock s) and `every()` gaps shrink in real time as
    `clock.scale` grows; a touch then fires on nearly every 10 Hz update (`devices.py:879-883`).
16. **Intimate parts**: only `touches` are filtered. Direct `sense()` and part-pain writes must use non-intimate parts
    (chest, pelvis, buttocks are intimate; abdomen is not).
17. **Word scan**: every string literal in `sentient/hollow/*.py` (not docstrings) is scanned (`test_hollow.py:43-46`);
    "farm/factory" vocabulary such as breed, fertil-, womb, ovar-, pregnan- is forbidden outright.
18. **Two "on"s** (`dev["on"]` vs `st["on"]`) and **two "power" notions** (the hive's power gate in the framework's
    stasis vs each kind's own thresholds) - check both where a kind can stop.
19. **Chunk payloads drop `hdev` tiles** (section 11): new kinds that rarely change state will look empty to a browser
    that loads the chunk after the last push.
20. **Broadcast scope**: `push` broadcasts `hdev_state` to every browser; `dev_cradle.fx` limits fx to 128 m but
    several kinds call `app.broadcast` directly (`dev_maw._fx`, dynamo jam, organ break). With 30+ busy kinds, keep
    `shown` steps coarse.
21. **Dormant/unused fields**: `free_s` (unused), `conscious_floor` (dormant), the dynamo ignores `ah["resist"]`, event
    words outside `captive_mind.EVENTS` do nothing - wire them deliberately if the design relies on them.
22. **Release while out of the world sets her at the stand** (`release_record` `:741-743`): a stand must be a real
    standing cell, not inside the device.
23. **Transfer keeps the record's `taken.stage == "held"`** with the old dev/slot while the index says loose
    (`_let_go` `:653-657`); a Keeper's `release(..., "transfer")` + walk leaves that stale until the next `put`.
24. **Logistics geometry assumptions**: items move only within 60 of the hive centre (`logistics.py:116`), one gullet
    per hive, `drop_on_line` needs a belt within 6 of the device and the player within 96 of the hive; a vast multi-level
    factory needs these generalised. Related hive-level assumptions outside this map: `manager.level`/`waypoints`
    (one ramp, `manager.py:145-160`), `HIVE_R = 44`, `HALF = 34`, activation radius 72 and the active cap 48 + 40.
25. **Tests that pin today's shape**: blueprint tile shape (`test_hive_gen.py:303-308`), every block kind built in every
    hive (`:294-296`), a browser kind per block (`test_hollow_devices.py:533-536`), the line keys list
    (`test_hollow_lines.py:46-58`), every mode reachable (`test_hollow_captive_mind.py:433-461`), `hold.m` within
    `DOC_MODES`.
26. **`FED_MAX` is applied before `Kind.tick`**: `_body` clamps hunger/thirst (`devices.py:951-955`) and only then does
    the one-second `tick` run (`:893-901`), so thirst a kind adds in `tick` overshoots 0.45 by up to one tick's worth
    until the next update (seen: 0.451). Harmless; tests should allow it, and a kind must not read "thirst > FED_MAX" as
    a fault.
27. **Cap plus drift**: a `med_drift` kind that drifts its own field with `OUT_BODY` (as the frame does with plasma)
    holds it just under the cap and keeps drawing the drift's worth; outputs counted from what is drawn keep coming
    while she is at the cap. Leave the field out of the in-device drift if the cap should end the yield.

## 23. Constants quick reference

| constant | value | file:line |
|---|---|---|
| `ADULT`, `TARGET_SEX` | 18.0, "f" | `hollow/__init__.py:13-14` |
| `PANEL_R`, `USE_R` | 9.0 m (close / act), 6.0 m (+1 at open) | `devices.py:42-43` |
| `PUSH_MIN` | 1.2 real s | `devices.py:44` |
| `HIVE_ENV` | 19 C, sheltered, dry | `devices.py:45` |
| `FED_MAX` | 0.45 | `devices.py:46` |
| `CROWNED` | ("loom", "dynamo") | `devices.py:52` |
| `REGEN`, `STOP_LOSS`, `BONE_FLOOR`, `BMAX0`, `UNSEEN_R` | 0.02/h, 0.32, 0.6, 4000 ml, 80 m | `dev_cradle.py:47-51` |
| `OUT` | plasma -0.25, strain -0.2, hoarse -0.2, hush -0.15, bone +0.05 per game day | `dev_cradle.py:52` |
| `NEAR_EVERY`, `FAR_EVERY`, `CANTOR_EVERY` | 1, 20, 30 clock s | `manager.py:44-46` |
| `ACTIVE_R`, `HIVE_EXTRA`, `MAX_ACTIVE` | 72, 40, 48 | `manager.py:38-39`, `npcs.py:67` |
| `ESCAPED_R`, `HIVE_R`, `HALF` | 140, 44, 34 | `manager.py:41-43` |
| `GAME_HOUR`, `GAME_DAY` | 50, 1200 clock s | `life/memory.py:47-48` |
| logistics `BELT_SPEED`, `WATCH_R`, `Q_MAX` | 1.1 b/s, 96, 400 | `logistics.py:22-24` |
| crown `GRIP0`, `POWER_FAIL`, `CROWN_PACE` | 0.85, 0.05, 1.35 m/s | `holds.py:71-73`, `:70` |
