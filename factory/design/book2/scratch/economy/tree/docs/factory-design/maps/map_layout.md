# The Hollow hive: layout, generation and placement in the world

A map for the designers and implementers who turn the hive's underground into a multi-deck factory.
Repository `/home/user/sentient_npc_worldsim_xxx_medacurt`, branch `claude/bold-tesla-5qkxg2` at `6405742` (read only).
Every `file:line` below is at that commit. "local" = blueprint coordinates; "world" = after `stamp.transform`.

Contents

0. The things that will bite (read first)
1. Files, call graph and data flow
2. Coordinate frames, rotation and the hive record
3. The blueprint dict (every key `build_hive` returns) and who reads it
4. `_Hive` internals: primitives, the lining rule, carving, build order
5. The land: columns, skirt, what the stamp fills and clears
6. The current layout, piece by piece (surface, ramp, halls, corridors, catwalks, devices)
7. Device slots: SIZES, COUNTS, PLUS, CAP and the `*_X` tables
8. Light, spawn points, patrol, rest niches
9. y limits and the world they live in (H, SEA, caves, lava, ore)
10. Footprint, HALF, HIVE_R, bounds and site choice
11. The stamp pipeline (compile -> ChunkWrites -> publish -> prepare / safety net / in-place)
12. Navigation rules the blueprint must satisfy (nav.py)
13. How walkability is proved (tests/test_hive_gen.py, tests/walkcheck.py)
14. Runtime code that depends on the layout
15. Performance (measured) and memory
16. Recipes ("how to add one more"), with worked examples from the existing code
17. Scaling to a multi-deck factory (100-160 across, 2-4 decks, down to ~-40): what changes, what breaks, how to stay walkable, deterministic and fast, and the risks
18. Content boundaries enforced in this area

---

## 0. The things that will bite (read first)

1. **Old saves will be corrupted by any change to `build_hive`'s output.** The blueprint is never saved; it is rebuilt
   from `(seed, doctrine, size)` on every load (`manager._plan` manager.py:285-291, called by `restore` :228-233 via
   `_republish` :293-297) and re-stamped onto every *untouched* chunk. The hive record in `hollow.json` keeps world
   coordinates from the *old* plan (devices, pens, stands, `a` anchors, bounds, chunks) and *touched* chunks are on disk
   with the *old* blocks. A changed generator gives old hives a hybrid of both. => Freeze today's generator (v1) and
   dispatch on a new `hive["gen"]` (missing = 1). See section 17.9.
2. **Hive chunks become touched (saved, never re-stamped) almost immediately.** `Devices._on_chunk` (devices.py:413-425)
   pushes every device whose record differs from the stamped tile (every prefilled one: `occ`), and `Devices.push`
   (:394-411) calls `World.update_tile` which sets `c.touched = True` (sim/world.py:270-287). NPCs passing seal-doors
   (`nav.Mover` world.set with cause `("npc", id)`, nav.py:867/880) touch too (`World.set` :302-324). Only lining-only
   chunks stay untouched.
3. **"Inside the hive" is the 60x60 core's AABB.** `hive["bounds"]` (manager.py:381-386) comes from the four *core*
   corners; `inside()` (:139-143) gates aliens' home-teleport out of the world (alien_mind.py:957), captive "loose"
   logic, escapes, alarms and many choices. Anything (an underground wing) outside `bounds` is "outside the hive".
   `HALF = 34` (manager.py:41) is *already* 2 short of the true reach (30 + skirt 6 = 36).
4. **Runtime navigation knows exactly two levels and one ramp.** `manager.level` (`pos[1] < y-5`, :145-147),
   `manager.waypoints` (:149-160), `alien_actions._ramp_legs` (`deep = y-4`, alien_actions.py:874-894); captive escape
   (`HollowEscape._away`, captive_mind.py:2933) calls `go(gate_in, max_nodes=6000)` with no legs at all. Today the
   gate -> cradle search costs 10,460 nodes (measured), and the world's path budget is 500 nodes per tick shared by
   everyone (`npcs.PATH_BUDGET`, npcs.py:71).
5. **The blueprint test hard-codes the 60x60, two-level shape** (`h["w"] == 60`, `BOX = (-10, 69)`, `y in (1, -14)`,
   exactly two spawn levels, a fixed light box, and *every registered device kind built in every doctrine x size*).
   Section 13.3 lists every such constant.
6. **The stamp silently drops cells outside world y 0..127** (stamp.py:111-112, :120-121) and *will* overwrite bedrock at
   y 0. Sited hives have floor y >= 51 (site.py:115), so local -40 is world 11; caves carved at y <= 9 are lava
   (terrain2.py:359-360). The admin path `at` (manager.py:347-355) takes any height, even under the sea.
7. **Memory.** A dict-of-tuples blueprint costs ~206 B per cell and the compiled writes ~129 B per cell, both kept for the
   session (`HollowManager.plans`, `Stamper.hives`). Today 36.5k cells ~ 12 MB per hive. A 4-deck 140x140 probe built
   with today's `carve`: 578k cells -> **126 MB + 61 MB per hive** (up to 6 hives on "always").
8. **`carve()` always overwrites its interior with AIR and never lines over an existing block** -> order matters: carve
   every volume first, then structures and devices, then light, then spawn points (`build`, hive_gen.py:724-745).
9. **Lining rule:** every blueprint cell at y <= 0 that is not an opaque cube must have all six neighbours specified by
   the blueprint (`check_lining`, test_hive_gen.py:401-416). The stamp's column fill covers only local y -7..-1 of the
   core (and a little more in the skirt): everything deeper is lined by blueprint blocks or it fails.
10. **Site checks are sparse.** Water/road/slope samples every `max(6, half//3)` blocks (11 today; 30 at half 90), the
    site/lava/ice/water/road flags at only 5 points, line of sight only to the centre (site.py:100-131).

---

## 1. Files, call graph and data flow

| file | role |
|---|---|
| `sentient/hollow/hive_gen.py` (779 lines) | the blueprint: `build_hive(seed, doctrine, size) -> dict` (pure, deterministic) |
| `sentient/hollow/stamp.py` (328) | `transform`, `world_meta`, `compile_hive -> {(cx,cz): ChunkWrites}`, `apply`, `clone`, `Stamper` |
| `sentient/hollow/site.py` (146) | `choose_site`, `_choose`, `seen_from`, `_eyes`, `_chunks_free` |
| `sentient/hollow/manager.py` (1454) | `HollowManager`: `_found`, `found_hive`, `_plan`, `_republish`, `restore`, `inside`, `level`, `waypoints`, `travel_spot`... |
| `sentient/hollow/devices.py` | `Devices.make(hive, spec, to_world, rot)` (:352-378) turns a blueprint device spec into a record; `index_hive`, `_on_chunk`, `push` |
| `sentient/world/chunk.py` (228) | `CS=16`, `H=128`, index `((lx<<4)|lz)*H + y`, `Chunk` fields (`touched`, `structures`, `spawns`, `version`) |
| `sentient/sim/world.py` (376) | `UNTRACKED=("weather","hollow")` :19, `untracked()` :24, `World.prepare` hooks :48/:173-179, `request` :90, `_done` :152, `set` :302, `update_tile` :270, `save` :337, `unload_far` :348, nav cache :194-206 |
| `sentient/world/worldmap.py` | `H=128` :14, `SEA=48` :15, `WATER=47` :16, `column()` :223-333 (height <= H-6), `base_height` <= 118 |
| `sentient/world/terrain2.py` | chunk generator v2: bedrock y0, deepslate to 14-17, caves/caverns/ravines/geodes :239-426, ores :429-453, `generate` :456-651 |
| `sentient/build/blueprint.py` | `rotate_xz` :40-47, `rotate_meta` :23-37, `_FACING_SHAPES`/`_AXIS_SHAPES` :17-20 |
| `sentient/ai/nav.py` (950) | walkability: `surface` :158, `headroom` :187, `column_clear` :319, `node_ok` :336, `PathSearch` :430-662, `Mover` :816 |
| `tests/test_hive_gen.py` (616) | proves the blueprint (nav's own moves, real PathSearch, walkcheck, lining, light) |
| `tests/walkcheck.py` (74) | the older, simpler walker shared with the building tests |
| `docs/hollow.md` | contract; "Founding" :244-262, "Persistence" :228-232/:757-762 |

Founding (game thread):

```
HollowManager.step -> _maybe_roll (once per world) -> _found_step -> found_hive(town, rng, doctrine, size, at, why)
  -> _found (manager.py:343-445)
     site = SITE.choose_site(s, town, rng, HALF, hives, avoid=(player x,z,160))     # or {"x","z","y","rot"} from `at`
     hive = {... "x","z","y","rot", "a": {} ...}                                    # :368-376
     plan = build_hive(seed, doctrine, size); self.plans[hid] = plan                # :377-378 (seed = hash64(world seed,"hive",hid) % 2e9)
     to_world, rot = transform(hive, plan)                                          # :379
     hive["bounds"] = AABB of the 4 core corners                                    # :380-386
     hive["a"][...] = world copies of plan anchors                                  # :390-410
     hive["devices"][id] = Devices.make(hive, spec, to_world, rot) for spec kinds in KINDS (not "stand", not "pen")  # :411-419
     hive["stands"] += world cells of "stand" specs                                 # :413-415
     hive["pens"] += world copies of plan["pens"]                                   # :420-423
     writes = compile_hive(hive, plan)                                              # :424
     (at: refuse if any written chunk is touched/saved -> self.refused="changed")    # :425-435
     self.hives[hid] = hive; devices.index_hive(hive)                               # :436-437
     stamper.publish(hid, writes); hive["chunks"] = sorted keys; stamper.stamp_loaded(keys)   # :438-440
     _people (crew at rest niches/spawn points) ; _prefill (20-40% capacity)        # :441-442
Load: restore -> for each hive: _republish (rebuild plan from seed, compile, publish) ; devices.index_hive    # :228-233
Chunk generated (pool callback thread): World._done -> World._prepare -> Stamper._prepare (inserted FIRST) -> apply
Chunk arrives (game thread): session chunk_hooks -> Stamper._on_chunk (safety net) -> Devices._on_chunk (tiles)
```

---

## 2. Coordinate frames, rotation and the hive record

**Local frame** (hive_gen.py:5-8): core `x 0..59` west->east, `z 0..59` north->south, the gate in the north wall
(local -z). `y` is relative to the compound's floor: the surface deck blocks are `y 0` (people stand at `y 1`), the
factory's floor blocks `y -15` (people stand at `-14`). Skirt: 6 more columns all round (`x,z in -6..65`).

**Transform** (stamp.py:55-66), the only local->world mapping (used by `_found`, `compile_hive`, `Devices.make`):

```python
rot = int(hive.get("rot", 0)) & 3
ox = int(hive["x"]) - w // 2 ; oz = int(hive["z"]) - d // 2 ; oy = int(hive["y"])
def to_world(x, y, z):
    rx, rz = rotate_xz(x, z, w, d, rot)          # build/blueprint.py:40-47
    return ox + rx, oy + y, oz + rz
```

`rotate_xz`: rot 0 `(x, z)`; rot 1 `(d-1-z, x)`; rot 2 `(w-1-x, d-1-z)`; rot 3 `(z, w-1-x)`. Linear, so it maps any
int (negative, beyond the core) correctly. It is only centred for a **square** footprint (`w == d`): with `w != d`,
rot 1/3 put the footprint off the hive's (x, z). Local (30, 30) maps to (x, z) at rot 0 and (x-1, z) at rot 1.

Facing rotation: a facing `f` (B.N=0 E=1 S=2 W=3, `B.DIRS = [(0,-1),(1,0),(0,1),(-1,0)]`) becomes `(f + rot) & 3`:

* block meta: `world_meta(bid, meta, rot)` (stamp.py:69-72) = `rotate_meta` (facing shapes, any block with
  `furniture` set - every `hdev_*`, belt "conveyor", vault "hollow_vault" - and stations get `+rot` on bits 0-1; pipes
  swap axis 1<->2 on odd rot; gates flip bit0) plus a special case for `hollow_vein` (shape vine is not rotated by
  `rotate_meta`).
* device records: `Devices.make` `f = (spec.f + rot) & 3`; tiles: `t["f"] = (f + rot) & 3` (stamp.py:124-125).
* belts in `a["belts"]`: 4th element `(f + rot) & 3` (manager.py:404).
* display stands: `cfg["face"] += 90 * rot` (stamp.py:131-136); gallery.py:60-63 assumes every stand faces local SOUTH
  (`STAND_F = B.S`, gallery.py:37).

**Hive record fields the layout feeds** (manager.py:368-376, :386, :390-423, :439):
`x, z` (centre), `y` (world y of the floor blocks), `rot`, `bounds = [x0, z0, x1, z1]` (core AABB, inclusive; `inside`
treats `x1+1` as the edge), `a` (world anchors, below), `devices` (records), `pens`, `stands` (world cells),
`chunks` (sorted chunk keys the stamp writes into).

`hive["a"]` keys (all world): `gate_out`, `gate_in`, `gate_doors` [2 cells], `pad`, `ramp_top`, `ramp_bottom`,
`nexus`, `skinvat`, `rest` [cells], `patrol` [cells], `spawn` [cells], `vaults` [cells], `gullet`, `belts`
[[x,y,z,f]], `rooms` {name: world AABB [x0,y0,z0,x1,y1,z1]} (written, read by nobody at runtime today).

---

## 3. The blueprint dict (`build_hive` -> `_Hive.build`, hive_gen.py:724-769)

```python
{"w": 60, "d": 60, "skirt": 6, "seed": int, "doctrine": str, "size": str,
 "blocks":  {(x,y,z): (bid, meta)},          # every cell the blueprint decides, AIR included (36.5k today)
 "columns": {(x,z): (fill_to, clear_from, top_bid)},   # land shaping, 72*72 = 5184 entries (section 5)
 "tiles":   {(x,y,z): tile},                 # hdev / display / chest tiles on their blocks
 "devices": [spec...],                       # every device, stand, pen, rest niche, fixture (order = build order)
 "pens":    [{"id","cells","door","outside","inside","surface"}],
 "belts":   [[x,y,z,f], ...] in flow order,  "gullet": [x,y,z],  "vaults": [[x,y,z], ...],
 "pad": [28,1,12],
 "gate": {"doors": [[29,1,1],[30,1,1]], "outside": [29,1,-1], "inside": [29,1,3]},
 "ramp": {"top": [54,1,30], "bottom": [54,-14,45]},
 "nexus": a of the nexus spec, "rest": [a of every rest spec], "skinvat": a of the skinvat spec,
 "patrol": [list(p) for p in PATROL], "spawn": [[x,y,z]...] (36),
 "rooms": {name: [x0,y0,z0,x1,y1,z1]} (interior boxes, 19 today),
 "capacity": sum of slots of CAPTIVE_KINDS specs, "gallery_cfg": cleaned display cfg,
 "anchors": [{"k","p","s","f",...}]}          # flat list for tests/tools
```

**Device spec** (`_Hive.device`, :201-212):

```python
d = {"id": "kind:n", "kind": kind, "a": [x,y,z], "f": f, "slots": SLOTS.get(kind, 1), "stand": [x,y,z], "room": room, **extra}
# + its anchor block  B.HOLLOW_DEVICE[kind] with meta f, and its tile:
tiles[a] = {"type": "hdev", "kind": kind, "dev": "kind:n", "v": 1, "f": f, "occ": [None]*slots, "pw": 1.0, "st": {}, "cfg": {}}
# + reserve(a, stand)
```

Extras today: dynamo `walk` (3 walker cells, read by `Devices.make` :368-375 and `Dynamo.body_at`); pens add `door`,
`inside`, `surface` (kind "pen", id "pen:n", made by `pen()` :282-309, not by `device()`); gallery stands are specs of
kind "stand" with a `display_stand` block and a `{"type": "display", ...}` tile (`gallery()` :533-548).

`compile_hive` rewrites a hdev tile's `dev` to `"<hid>:kind:n"` (stamp.py:126-128) and `Devices.make` makes the record id
`"%s:%s" % (hive["id"], spec["id"])` (devices.py:360) - they must agree. Chest tiles get `plot = "hive:<hid>"` (:129-130).

**Who reads which key**

| key | manager / runtime | tests only |
|---|---|---|
| `w, d, skirt` | `transform`, `compile_hive`, `_found` bounds | header check `w==60, d==60, skirt==6` |
| `blocks, columns, tiles` | `compile_hive` | everything |
| `devices` | `_found` -> `Devices.make` (only kinds in `devices.KINDS`; "stand" -> `hive["stands"]`; "pen" skipped) | |
| `pens` | `_found` -> `hive["pens"]` | shut-in test |
| `gate, pad, ramp, nexus, skinvat, rest, patrol, spawn, vaults, gullet, belts, rooms` | `_found` -> `hive["a"]` | targets |
| `capacity, gallery_cfg, anchors, seed, doctrine, size` | nobody | yes |

A spec whose `kind` has no registered `Kind` is **silently dropped** from the hive record (manager.py:416-417) though its
block and tile are stamped.

---

## 4. `_Hive` internals (hive_gen.py:112-212)

State: `b` {(x,y,z): (bid, meta)}; `open` (cells carved to air); `tiles`; `devices`; `pens`; `rooms`; `vaults`;
`reserved` (cells kept clear of veins and spawn points: devices, their stands, ways through, browser-drawn parts);
`counter` (per-kind ids); `anchors`; `salt = hash64(seed, "hollow:hive:lining") & 0xFFFF`.

Primitives:

* `put(x,y,z,bid,meta=0)` :128 - sets a cell; AIR adds it to `open`, anything else removes it.
* `fill(x0,y0,z0,x1,y1,z1,bid,meta)` :136 - inclusive box of `put`.
* `bid(x,y,z)` :142 - what will stand there once stamped: the blueprint's block, else inside the core AIR for
  `1 <= y <= Y_MAX`, DECK at -1, DIRT for -7..-2 (the column fill), else `None` (the land's own, unknown). Used by
  `standable` and `_floor_ok`. Must follow any new column rule.
* `under(x,y,z,bid=DECK)` :183 - a block at `y-1` if nothing is there (under stairs, a pipe, resin).
* `door(x,y,z,f)` :188 - two halves: `(SEAL, f | DOOR_LOCKED)` and `(SEAL, f | UPPER(16) | DOOR_LOCKED)` above.
* `reserve(*cells)` :193; `_next(kind)` :197 -> `"kind:n"`.
* `device(kind, a, f, stand, room, **extra)` :201 (above).

**The lining rule** - `carve(name, x0,y0,z0, x1,y1,z1, wall=CARAPACE, floor=DECK, ceil=DECK, rib=5, flesh=0)` :157-181:

```python
for x in range(x0-1, x1+2): for z in range(z0-1, z1+2): for y in range(y0-1, y1+2):
    if inside the box:  b[p] = (AIR, 0); open.add(p); continue          # the interior ALWAYS becomes air
    if p in open or p in b: continue                                    # a lining never closes or replaces anything
    m = floor if y == y0-1 else ceil if y == y1+1 else wall-with-ribs   # ribs: BONE where (z if x is a side wall else x) % rib == 0
    flesh patches: FLESH where _noise(x,y,z) < flesh (out of 1024)
    b[p] = (m, 0)
if name: rooms[name] = [x0,y0,z0,x1,y1,z1]
```

Consequences: two volumes that overlap by one cell open into each other (a corridor's interior over a hall's wall row
is a doorway); two volumes that only touch share one wall; carving after placing a structure deletes it; the first
volume to line a cell picks its material. `_noise` is a pure integer hash (deterministic).

**Build order** (`build`, :724-745) - and why:

1. `surface_floor` (deck at y 0 over the core), 2. `ramp` (its lining first so later halls join it), 3. `halls`
(every underground volume), 4. `catwalks` (stairs inside the carved corridors/hall), 5. `outer_wall`, 6. `pad`,
7. `surface_pens`, 8. `vine_gantry`, 9. `quarters`, 10. `maw_hood`, 11. `maw`, 12. `factory`, 13. `organ`,
14. `gallery`, 15. `cradles`, 16. `racks`, 17. `memory_echo`, 18. `under_pens`, 19. `light` (needs final blocks and
rooms), 20. `rooms["courtyard"] = [2, 1, 2, 57, 16, 57]`, 21. `spawn_points` (needs `reserved` complete), 22. the
dict, anchors last.

---

## 5. The land: columns, skirt, what the stamp fills and clears

`columns()` (:215-224):

```python
r = max(-x, x-(W-1), -z, z-(D-1), 0)                 # Chebyshev distance outside the core
out[(x,z)] = (-1, 1, DECK) if r == 0 else (-1 - r//2, 1 + r//2, COARSE)
```

`apply` (stamp.py:144-157) per column, in world y: dirt from `max(1, fill_to-6)` to `fill_to-1`, `top` at `fill_to`,
then every non-air cell from `max(1, clear_from)` to 127 cleared (tiles popped). So the core is levelled to the floor:
dirt `y-7..y-2`, deck `y-1`, (deck `y 0` from `surface_floor`), everything above `y+1` removed (trees, overhangs, a hill
cut vertically). The skirt is graded terraces: ring r keeps the land's own between `fill_to+1` and `clear_from-1`
(`r=6`: land's own from y-3 to y+3), so natural ground within 3 of the floor survives near the edge and anything higher
is cut. Beyond the skirt only the blight ring (14 blocks, stamp.py:31, :96-108, :158-173: plants die, grass ->
coarse dirt).

The gate path (outer_wall :262-268) writes x 28..31, z -6..-1, y -3..0 (COARSE, DECK under the gate's two columns at
y 0) with AIR 1..3 over it: the outside cell `(29, 1, -1)` is always standable.

Snow (weather.py:720-745): the weather's prepare hook runs after the stamp (the Stamper inserts itself first,
stamp.py:222-224) and lays snow layers on the top of open columns, up to `SNOW_MAX` = 4 layers (`h = meta/8 <= 0.5`) -
the surface stays walkable but every open-sky cell can rise by 0.5: that is why the gate's lintel and the surface pens'
door tops are three blocks up (hive_gen.py:253-255, :282-286). Underground, under a roof, no snow lies.

---

## 6. The current layout, piece by piece

Surface (feet at y 1):

| piece | method (line) | cells |
|---|---|---|
| deck | `surface_floor` :227 | (0..59, 0, 0..59) DECK |
| outer wall | `outer_wall` :232-269 | 2-thick ring x/z in {0,1,58,59}; height 6, pillars (every 6, BONE) 8, corners 9; spines y 7 on the outer face; lamps y 4 on the inner face where along%6==3 |
| gate | :256-261 | x 29,30: outer layer z=0 opened y 1..3; seal-doors at (x,1,1) facing N; AIR (x,3,1); BONE lintel (x,4..6,0..1); spines (x,7,1); bone gate frame pillars x 28, 31 |
| pad | `pad` :271-280 | x 22..34, z 6..18 PAD (carpet, light 10) at y 1; corner bone stubs (22/34, 1, 6/18) + lamps at y 2 |
| surface pens | `surface_pens` :311-314 | `count("pen_up")` pens, i-th at x 4..6, z 23+4i..25+4i, bars x 3..7 y 1..3, door (7,1,z0+1) facing E, AIR over the door, resin floor y 0 |
| vine gantry | `vine_gantry` :316-322 | bone post (12,1..5,32), arm (10..11,5,32), vine device (10,4,32) facing W, stand (10,1,32) |
| quarters | `quarters` :324-348 | walls x 44..56, z 4..22, y 1..5, roof y 6 (lamps), doorway x 44, z 12..13; rest niches (55,1,z) W z 5..21 then (45,1,z) E z 5..10,15..21 - `sum(CREW[size])` of the 30; skinvat (50,1,6) S |
| maw hood | `maw_hood` :350-382 | arch over (53..55, 1..4, 26..29), ribs at z 28/29, stepped shell over z 30..34 |
| maw | `maw` :608-609 | device (54,1,29) facing S, stand (54,1,28) |

The ramp (`ramp`, :385-398): 15 steps, 3 wide (x 53..55), step `i` at `z = 30+i`, interior AIR `y 1-i .. 4-i` (four
high), stairs at `y = -i` facing NORTH (ascending toward the maw), `under()` a deck under each; step 0's stairs are flush
with the courtyard deck (y 0), step 14's at y -14 (feet -13) and the vestibule floor (feet -14) is one down at z 45.
The lining cells at `(52..56, 1, 35)` are popped (a 1-high ledge on the courtyard would be a hop target).
`rooms["ramp"] = [53, -13, 30, 55, 4, 44]`, `rooms["maw"] = [53, 1, 26, 55, 4, 29]`, anchors `ramp_top (54,1,30)`,
`ramp_bottom (54,-14,45)`.

Underground volumes (`halls`, :401-420) - interior boxes, all floors at -15 (feet -14):

| room | x | y | z | notes |
|---|---|---|---|---|
| hall (the factory) | 6..50 | -14..-7 | 19..38 | flesh 60; z 19 is the frames' service lane |
| organ | 22..36 | -14..-4 | 3..16 | rib 4, flesh 90 |
| gallery | 40..55 | -14..-8 | 3..16 | rib 4 |
| cradles | 3..20 | -14..-4 | 3..16 | FLESH ceiling, flesh 200 |
| racks | 4..21 | -14..-9 | 41..56 | rib 6 |
| memory | 23..27 | -14..-10 | 41..47 | rib 3, flesh 300 |
| echo | 33..36 | -14..-10 | 41..47 | rib 3, flesh 300 |
| spine | 29..31 | -14..-10 | 39..48 | joins hall (wall z 39) and pens (wall z 48) |
| pens | 23..36 | -14..-11 | 49..55 | rib 0, flesh 120 |
| vestibule | 38..56 | -14..-8 | 41..56 | carved as 38..51 + an unnamed 52..56 x 45..56 |
| corridor_cradles | 6..8 | -14..-10 | 17..18 | cradles <-> hall (west of the belt) |
| corridor_organ | 28..30 | -14..-9 | 17..18 | organ <-> hall over a catwalk |
| corridor_gallery | 46..48 | -14..-9 | 17..18 | gallery <-> hall over a catwalk |
| corridor_racks | 12..14 | -14..-10 | 39..40 | hall <-> racks |
| corridor_vestibule | 44..46 | -14..-10 | 39..40 | hall <-> vestibule |
| doorways | 28 and 32 | -14..-12 | 44 | memory <-> spine <-> echo (1 wide, 3 high) |

Graph: ramp -> vestibule -> corridor_vestibule -> hall; hall -> corridor_racks -> racks; hall -> spine -> memory, echo,
pens; hall -> corridor_cradles -> cradles; hall <-catwalk-> corridor_organ -> organ; hall <-catwalk-> corridor_gallery
-> gallery. Shared walls that are *not* opened: racks|memory (x 22), echo/pens|vestibule (x 37).

Catwalks (`catwalks`, :422-445), for each x in `CATWALK_X = ((28,29,30),(46,47,48))` - the exact recipe for crossing a
2-high service lane, a row of devices and a belt:

```
z17: STAIRS S at y-14            (feet -13)         z18: DECK y-14, STAIRS S y-13 (feet -12)
z19: STAIRS S at y-12 (feet -11; the lane passes beneath at -14,-13)
z20: CONDUIT y-14,-13 (pipe axis y), GRATE y-12 (feet -11)
z21: STAIRS N at y-12 (feet -11) over the belt (belt y-14, air -13 for its items)
z22: DECK y-14, STAIRS N y-13 (feet -12)            z23: STAIRS N y-14 (feet -13) -> hall floor at z24
reserve the lane and the air over the belt; BARS rails at x = xs[0]-1 and xs[-1]+1, y -11, z 19..21
```

Factory hall (`factory`, :447-509): belt `(x, -14, 21)` facing E for x 9..48 -> gullet `(49,-14,21)` (chest tile,
container 9) -> vaults `(50,-14,z)` facing W for `VAULT_Z[:count]`, stand `(49,-14,z)` (z 21: `(49,-14,22)`); frame row
z 20: CONDUIT pillars `y -14..-12` at every x 9..48 that is neither a frame slot nor a catwalk; frames at
`FRAME_X[:n]` `(x,-14,20)` facing S, stand `(x,-14,19)`; reserved `(x,-13..-11,20)` for the gland. Wall of pipes z 38,
x 6..50, y -14..-8 (CONDUIT even x, BONE odd x) open at x 12..14, 29..31, 44..46 (the corridors); looms at
`LOOM_X[:n]` `(x,-14,36)` facing S, stand `(x,-14,35)`, desk = CONDUIT axis x at `(x,-14,37)`, reserved `(x,-13..-12,37)`.
Dynamo(s) at `DYNAMO_X[:n]`: axle `(ax,-11,29)` (cube anchor) facing S, stand `(ax,-14,25)`, `walk` = `(ax-1..ax+1, -14,
29)`, the wheel's space `x ax-3..ax+3, z 26..32, y -14..-8` reserved (radius 3.5 in the browser). Conduit column
`(27,-14..-10,29)` under a carapace cone; Nutrient Vine #2 hanging at `(30,-8,34)` from a flesh knot `(30,-7,34)`.

Organ (`organ`, :511-531): BONE facade x 22..36, z 3..4, y -14..-4; back rank CONDUIT at z 3 (x odd 23..35) up to
`-4 - |x-29|//2`; front rank over the alcoves at `ORGAN_X` z 4 (alcove AIR -14..-12, pipe -11 .. `-5 - |x-28|//2`);
organ devices `(x,-14,4)` facing S, stand `(x,-14,5)`; the Cantor's dais (nexus) `(29,-14,10)` facing N, stand
`(29,-14,11)`; four bone pillars `(27|31, -14..-4, 8|12)` with lamps at -9.

Gallery (`gallery`, :533-548): display stands at `STAND_XZ[:n]` `(x,-14,z)`, spec kind "stand", stand `(x,-14,z+1)`,
every slot's 3x3x4 (y -14..-11) reserved (the stand's own room rule).

Cradles/cocoons (`cradles`, :550-566): cradle stalk BONE `(x,-8..-4,6)`, anchor (chain, non-solid) `(x,-9,6)` facing S,
stand under it `(x,-14,6)`, column `(x,-14..-10,6)` reserved (the body hangs at anchor-3.6); cocoons at `COCOON_XZ[:n]`
`(x,-14,z)` facing N on RESIN at `(x,-15,z)` (with `under` deck at -16), stand `(x,-14,z-1)`.

Racks (`racks`, :568-595): per rack (A z 42 facing S, B z 55 facing N, C z 49 facing N; foot rows 43/54/48, backing
41/56/50, stand rows 44/53/47) `n` berth columns at `RACK_X[:n]`, three tiers `TIERS = (-14,-13,-12)` of carpet anchors
(each pod 2 cells long toward the foot row), BONE lattice between columns and at y -11, a backing wall, a CONDUIT axis x
at `(x,-15,zf)` (the floor of the foot row: its 0.69 top makes the foot cell unstandable, so nobody walks through a pod),
stand `(x,-14,zs)`.

Memory/echo (`memory_echo`, :597-602): memory looms (chair) `(25,-14,44|46)` facing E; echo `(34,-14,44)` facing W,
stand `(34,-14,43)`. Under pens (`under_pens`, :604-606): `count("pen_down")` of x0 in (24, 29, 33), cells x0..x0+2,
z 52..54, door `(door_x,-14,51)` facing N, resin floor -15 over deck -16, bars -14..-12 (1.5-high panes: nobody climbs
them; the pens room is four high).

---

## 7. Device slots: SIZES, COUNTS, PLUS, CAP and the `*_X` tables (hive_gen.py:30-93)

```python
SIZES = ("small", "medium", "large")
CAPTIVE_KINDS = ("berth","frame","cocoon","loom","memory","cradle","organ","dynamo","echo","stand","pen")   # :49
SLOTS = {"dynamo": 3, "pen": 3}                                       # every other device holds one
COUNTS = {"frame": (4,6,8), "cocoon": (2,3,4), "loom": (3,4,6), "organ": (3,4,5), "cradle": (2,3,4), "stand": (2,3,4),
          "memory": (1,1,1), "dynamo": (1,1,1), "vault": (6,8,10), "pen_up": (3,5,5), "pen_down": (2,3,3)}
PLUS = {"harvest": {"frame": 2, "cocoon": 2}, "labor": {"loom": 2, "dynamo": 1}, "archive": {"stand": 2, "memory": 1},
        "transport": {}, "choir": {"organ": 2}}
RACKS = {"small": (4,0,0), "medium": (4,4,0), "large": (4,4,4)}               # berth columns in racks A, B, C (x3 tiers)
RACKS_TRANSPORT = {"small": (4,4,0), "medium": (4,6,0), "large": (4,6,6)}
CAP = {kind: len(table)} ; pen_up 5 ; pen_down 3
def _count(kind, size, doctrine): return min(COUNTS[kind][SIZES.index(size)] + PLUS.get(doctrine,{}).get(kind,0), CAP[kind])
```

Slot tables, filled in order (`FRAME_X` :61 ten x's at z 20; `LOOM_X` :62 eight x's at z 36; `COCOON_XZ` :63 seven;
`CRADLE_X` :64 four at z 6; `ORGAN_X` :65 five at z 4; `STAND_XZ` :66 six; `MEMORY_XZ` :67 two; `DYNAMO_X` :68 (40, 16);
`VAULT_Z` :69 ten at x 50; `RACK_X` :70 seven; `TIERS` :71). Unbuilt slots keep their reserved cells and some of their
structure (an empty frame alcove, an organ alcove); others are simply not built (cradle stalks, cocoons, looms).
Fixed singletons: maw, echo, nexus, skinvat, vine x2, gullet. Rest niches: `sum(CREW[size].values())` (12/19/25,
hollow/__init__.py:31-35) of 30 slots.

Resulting hives (measured, seed 1234): small 55-65 devices, capacity 50-60; medium 83-88, capacity 77-82; large
108-120, capacity 96-108. Example harvest/medium: frames 8, cocoons 5, looms 4, organ 4, cradles 3, stands 3, memory 1,
dynamo 1 (3 slots), echo 1, berths 24, pens 5+3 (3 slots each), rest 19, vine 2, skinvat, nexus, maw = 86 specs,
capacity 80. Capacity counts are `CAPTIVE_KINDS` slots in the blueprint; the manager's own capacity is
`Kind.holds and Kind.capacity` (devices.py:340-346) - two sources of truth to keep in step.

The doctrine also steers the prefill (`fav`, manager.py:498-500) and the first station (`first_station`, :844-859).

---

## 8. Light, spawn points, patrol, rest niches

`light()` (:612-663), the browser floods block light from emitters (mesher_worker.js); the test wants >= 5 on every
walked underground cell and >= 4 on the surface:

* floor nodes (`LAMP`, light 12) on lattices whose Manhattan balls tile the plane: courtyard `(x + 9z) % 41 == 0` (<= 4
  from any cell), every named room `(x + 7z) % 25 == 0` at y DEEP (<= 3), placed by `_floor_lamp` on the point or a
  4-neighbour that is a plain DECK with AIR above (`_floor_ok`);
* pens: one LAMP over each underground pen (in its ceiling, y -10), one in the outer wall behind each surface pen;
* LAMPs in the factory's north wall `(x,-12,18)` every 6, in the ramp walls every 3rd step, one at the hood's lip;
* veins (`VEIN`, light 10, non-solid, meta = facing away from the wall) at `y0+3` on walls every 5 (choir: 3) if the
  wall behind is an opaque cube and the cell is open and not reserved (`_vein`);
* ceiling LAMPs where `x % 6 == 3 and z % 6 == 3` (choir 4) replacing a DECK/FLESH/CARAPACE ceiling over an open cell.
* The room-name lists at :622-623 and :646 are hard-coded: a new room gets no light until added.

`spawn_points(want=36)` (:696-721): candidates `x, z in 3..56`, `y in (1, -14)`, not reserved (nor the cell under), not
on the pad, `standable` there and in all four neighbours; shuffled by `Random(hash64(seed, "hollow:hive:spawn"))`, picked
with Manhattan gaps 6, 4, 3, 2, 1 (cells on another y never conflict). Used for sentinels' homes, thralls' waiting
spots (holds.py:1381-1389), the crew's fallback.

`PATROL` (:74-75): 15 fixed cells at y 1 round the courtyard, walked in order by `HollowPatrol` (alien_actions.py:1108-
1121) through `route()`.

---

## 9. y limits and the world they live in

```python
Y_MIN, Y_MAX = -21, 20     # hive_gen.py:33  "Nothing goes below y -21 or above y 20" (the test's bounds)
DEEP = -15                 # :34 the factory's floor blocks (people stand at -14)
TOP_Y = 16                 # :35 the courtyard room's top (columns clear on to Y_MAX)
```

Actually used today: blocks from local -16 (decks `under` resin/conduit at -15) to +9 (corner pillars), so the factory
sits 15-16 below the floor. Why it works: with a sited floor `y >= 51` the deepest block is world >= 35 - above the
lava zone, the deepslate and most caverns.

World facts (all generator v2, `sentient/world/terrain2.py`; v1 `terrain.py` is the same for caves/ores):

| fact | value | where |
|---|---|---|
| world height | `H = 128`, y 0..127; `World.set` refuses y < 1 | chunk.py:21, sim/world.py:303 |
| sea | `SEA = 48` first land level, `WATER = 47` top of sea water | worldmap.py:15-16 |
| land | `h = SEA + 0.6 + land*15 + hills(+-11) + ridges(<= 64)`, clamped to <= 118 and <= H-6 | worldmap.py:131-148, :325-327 |
| bedrock | y 0 bedrock, y 1 bedrock/deepslate, deepslate y 2..14-17 | terrain2.py:548-551 |
| worm caves | start y 10..58, wander down to >= 6, radius 1.1-3.4; cave mouths from the surface down to >= 8 | terrain2.py:249-296 |
| caverns | 16% of 96x96 regions: centre y 16..26, radii 12-20 x 6-9 x 12-20 (so world y 7..35) | :266-267 |
| ravines | 5% of regions: floor 8..24 below the surface, open to the sky | :297-313 |
| geodes | y 12..40, r 3-4.6 | :315-316, :412-426 |
| **lava** | any cave/cavern cell carved at **y <= 9 becomes LAVA**; volcanic surface pools; crater lava lakes (`info["lava"]`) | :359-360, :584-605 |
| caves vs water | carving stops 4 below a water column's ground and 8 below a town column | :346-351 |
| ores | coal 18-100, iron 6-66, copper 16-76, tin 16-62, gold 4-34, silver 4-42, gem 2-26, saltpeter 24-72, sulfur 4-28 | terrain2.py:49-53 |
| water flow | only water flows, only after a tracked edit next to it (`interact._on_block_change`, ignores "weather"/"hollow" causes) | sim/interact.py:152-165 |

So for a site at floor y = oy (>= 51): local `-40` is world `oy-40 >= 11`; the deepest blueprint cell must stay
**>= world 10** (lava at <= 9 sits right under it otherwise) and better >= 12. The top: `oy + Y_MAX <= 127` needs
`oy <= 107`; nothing limits `oy` from above in `choose_site` (only `lo > 50`), so a flat plateau at 110+ would lose the
wall tops (dropped silently).

---

## 10. Footprint, HALF, HIVE_R, bounds and site choice

Constants (manager.py:38-43): `ACTIVE_R = 72` (the hive's people come into the world within this of the player),
`HIVE_EXTRA = 40` (beyond `npcs.MAX_ACTIVE = 48`), `HALF = 34`, `HIVE_R = 44.0`, `ESCAPED_R = 140.0`;
`near` beat radius 220 (:1021); logistics `WATCH_R = 96` and an entity sweep of radius **60 in 3D** round the hive's
surface centre (logistics.py:23, :116).

* `HALF` is passed to `choose_site` as the footprint's half-size (`_found` :359) and is the fallback travel spot offset
  (:1265). The real reach is 30 + 6 = 36 (plus the 14-block blight).
* `HIVE_R` = "inside" by radius for `hive_at` (:133-137), the map/travel radius (`hive_list` :1240, `places` :1255), the
  alarm radius `HIVE_R + 8` for broken blocks (:1444), holds.py:2066.
* `bounds` (:381-386) = AABB of the 4 core corners; `inside(hive, pos, pad)` (:139-143) uses it.
* Other radii tied to the hive's size: `cage_blame` `r = 60` (hooks.py:350), the thrall's bolt `< 90` from `gate_out`
  (holds.py:1668), `ESCAPED_R` (a loose captive farther than this from the centre has got away, :1128-1131).

`choose_site(sess, town, rng, half, hives, tries=220, avoid)` (site.py:68-76) -> `{"x","z","y","rot","hidden","d"}`:
first pass `_choose(..., NEAR_MIN=110, NEAR_MAX=260, slope 9)`, then a wider one (`88..416`, slope 13, town pad 0.7).
`_choose` (:79-146), per try:

1. a random bearing; `dist = town.r + uniform(near_min, near_max) + half` from the town centre (so the footprint's
   edge is 110-260 beyond the town's edge);
2. inside the map with `margin = half + 48`;
3. away from every town: `hypot > (t.r*1.6 + half + 30) * town_pad`; from every hive: `> 320` (centre to centre);
   from the player: `> 160 + half` (`avoid`, not for admin/F6);
4. land samples `lm.column(x+dx, z+dz)` for `dx, dz in range(-half, half+1, step)`, `step = max(6, half//3)` (11 now:
   -34..32, 7x7 = 49 samples; each sample is a 4-block lattice point, routes.py:98-123): reject on water, a bridge, or a
   road within `half-4` of the centre;
5. slope: `max - min > slope` or `min <= 50` rejects; the floor `y` = the median sample;
6. flags at 5 points (centre and corners): `site` (lost-age sites), `lava`, `ice`, `water`, `road` (`wm.column`);
7. `_chunks_free(x-half, z-half, x+half, z+half)` (:52-65): no chunk loaded-and-touched, no chunk file on disk;
8. `seen_from(sess, lm, x, z, y + HIVE_TOP(11), half)` (:35-49): towns within `SEE_RANGE = 420` of their edge, eyes on
   the roofs and 36 points round the edge (`_eyes` :22-32), `line_of_sight(..., skip_end = min(24, 6 + half/2))` to the
   **centre point only**;
9. `rot` turns local north (the gate) away from the town (:132-137); score `100 if hidden` minus distance and slope
   terms; stop early once hidden after 30 tries.

Admin F6 "Hive here" (`at`, manager.py:347-355): `y = round(lm.column(x, z)[0])`, random rot, *no* slope, water,
height or town check; refused only if a written chunk is touched or saved (:425-435).

---

## 11. The stamp pipeline

`ChunkWrites` (stamp.py:41-52), one per (hive, chunk), never edited after publish (other threads read it):
`cols [(lx, lz, fill_to_y, clear_from_y, top_bid)]` (world y), `cells [(index, bid, meta)]` with
`index = (((X & 15) << 4) | (Z & 15)) * H + Y`, `tiles [(index, tile)]` (deep-copied, hid-prefixed), `blight [(lx, lz,
floor_y)]`, `box` (the footprint + blight: creature spawn records inside are dropped), `displays` (world cells of stands).

`compile_hive(hive, plan)` (:75-138): columns -> blight ring (Euclidean `<= BLIGHT_R` from the skirt rectangle) ->
every block (cells with world Y outside 0..127 skipped) -> every tile (dropped likewise). Today: 49 chunks, 36.5k cells,
5184 column entries, 4588 blight entries, 21-31 ms.

`apply(c, e)` (:141-194), raw writes into the chunk arrays (no `World.set`, no listeners, no fluid queue, no `touched`):
columns (fill/top/clear) -> blight -> cells (a non-air cell drops a stale flower/buried/chest/station tile) -> tiles (only
on non-air) -> spawn records in `box` dropped -> `recompute_heightmap` -> `version += 1` -> `structures.append("hive:"
+ hid)` (the idempotence mark).

`Stamper` (:214-328):

* `publish(hid, writes)` (:227-235): rebuilds `by_chunk {(cx,cz): [ChunkWrites]}` from all hives and swaps the
  reference (atomic for readers on other threads); `forget(hid)`; `chunks_of(hid)`.
* `_prepare(c)` (:251-264): the `World.prepare` hook, inserted at index 0 (before the weather's snow). Runs on whatever
  thread delivers a chunk (the pool's callback thread after generation, or `World.request` under the world lock for a
  saved chunk). Skips `c.touched` chunks and chunks already marked `"hive:<hid>"`.
* `_on_chunk(ch)` (:266-277): game-thread safety net for a chunk generated before the hive was published: stamps it in
  place through `stamp_loaded`.
* `stamp_loaded(keys)` (:279-328): for each loaded, untouched chunk: `clone` (:197-211), `apply` every missing hive,
  `version = old + 1 + n`, swap under `w.lock` only if the chunk object is unchanged, drop `payload_cache`,
  `nav_invalidate_chunk` (3x3 chunks), forget the weather's sync (`_synced`), register display stands
  (`displays._on_chunk`), broadcast `{"t": "chunks_refresh", "list": [...]}`.

Untracked and touched (sim/world.py:14-27): `UNTRACKED = ("weather", "hollow")`. The stamp never calls `World.set`, so
the "hollow" cause is in fact unused today; a future runtime edit with cause `("hollow", ...)` would not touch the chunk
(not saved, regenerated and re-stamped from the plan) and would not wake water. Everything else touches: player/NPC
edits, door opening, `set_tile`/`update_tile`. Touched chunks are saved (`save` :337-346, `unload_far` :348-372) and read
back with `touched = True` (`request` :102-112), never stamped again; `from_save` does not restore `structures`.

---

## 12. Navigation rules the blueprint must satisfy (`sentient/ai/nav.py`)

Constants (:21-26): body half-width `W_HALF 0.3`, `STAND_H 1.8`, `DUCK_H 1.45`, `STEP 0.6`, `HOP_V 8.1`.

**A standing cell** `(x, y, z)` (`surface` :158-184, `node_ok` :336-358):

* feet cell liquid -> no; feet cell with collision boxes: standable only if its top `<= 0.6` and it starts at the floor
  (carpet 1/16, slab-bottom 0.5, plate 3/16, snow <= 4 layers) -> `s = y + top`; any other block in the feet cell
  (stairs included) -> no;
* empty feet cell: the block below must have a top in `[0.85, 1.0]` -> `s = y - 1 + top` (cubes, stairs, chests 0.875,
  chairs 1.0, farmland); `top > 1.0` (fences, walls, **bars/panes 1.5**) -> never stood on;
* headroom (`headroom` :187-200, scans 4 cells, capped at 3.0) `>= 1.45` (a duck node), `>= 1.8` to stand.

Collision tops of hive blocks (blocks.py:906-1010): cube/deck/bone/carapace/flesh/lamp/belt/gullet 1.0; grate 1.0
(non-opaque); stairs 0.5 base + 1.0 step; carpet anchors (berth, frame, cocoon, organ, maw, echo, rest, nexus, pad) 1/16;
loom = stool 10/16 (neither floor nor walkable); memory = chair 0.5 seat + backrest to 1.0; cradle/vine = chain
(non-solid); dynamo/skinvat = cube; display stand = plate 3/16; vault = chest 14/16; conduit = pipe 5/16..11/16 (axis y:
a post; axis x/z: a bar 0.69 high - not standable on, not a floor under a feet cell); bars = pane 1.5; door = a thin panel
(open with `doors_open`); vein, spines = non-solid.

**Moves** (`PathSearch.step` :493-656), 8 directions; the neighbour column tries `ny` in `(y, y+1, y-1, y-2, y-3)` and
takes **only the first standable one**:

* rise `> 0.6`: only `<= 1.0`, never diagonal, and either onto **stairs facing the move** (`meta & 3 ==
  _FACE[(dx,dz)]`, not upside-down) or a **hop** onto a plain `cube`/`farmland` that is not furniture, a container or a
  station (flag "jump");
* rise `< -3.2` never; `< -1.2` is a "drop";
* going down: `column_clear(nx, nz, s_n, s_cur + need - 0.05)` - the lower column clear from its floor up to head height
  at the start (`need` 1.8, or 1.45 into a duck node);
* going up: `headroom(here) >= rise + need - 0.05` - **a one-block step needs 3 clear blocks over the lower cell**
  (1 + 1.8 - 0.05 = 2.75);
* diagonal: both side cells standable, `|rise| <= 0.1`;
* a door in the feet cell: needs `can_open_doors`, and if `meta & DOOR_LOCKED` the walker's key (`cost_fn.keys` ->
  `npcs.has_key` -> `hooks.door_key`: any Hollow, a crowned thrall the crown still grips, a `hive_sigil` bearer;
  hooks.py:323-341, npcs.py:3428-3440); +1.5 cost;
* lava under or at the feet -> never; ladders/scaffolds/swimming exist but the hive uses none.

`Mover` (:816-940) opens a door as it passes (unlocking it if it had the key) and closes/relocks it behind - each a
tracked `world.set` that touches the chunk.

What the blueprint docstring promises (hive_gen.py:19-21) and the code does: "a floor, two clear blocks overhead (three
over every step), stairs that face the way up, nothing a hop could climb onto a roof from, and seal-doors locked for
everyone but the hive's own people". In practice:

* a plain cube whose top is one block above a walked floor is a hop target unless it has < 1.45 clear over it, or the
  floor cell beside it has < 2.75 clear (the take-off needs `rise + 1.8 - 0.05`), or it is furniture / a container /
  a station / not a cube (devices `furniture="hdev"`, belt "conveyor", vault and gullet containers are never hop
  targets); walls, roofs and stubs reach at least two above any walked floor (the pad's corner stubs: bone + lamp);
  the test forbids any hop at all (test_hive_gen.py:475);
* every edge a walker could drop 1-3 off where walkcheck could not follow (it drops at most 2) gets a rail of BARS
  (catwalks :442-445);
* stair runs are walled on both sides (a level side step onto a stair top is a normal move; a side drop is a drop);
* doors on level floor, two halves, locked; pens' doors in bar walls; a 2-high doorway is fine underground (no rise).

---

## 13. How walkability is proved

### 13.1 tests/walkcheck.py (older, 4-neighbour)

`st(x,y,z)` = feet and head cells passable (air, non-solid, door, carpet, layer, gate) and support below (solid, not
door/carpet/layer/fence/wall/pane/gate). Moves: level to the 4 neighbours; up one only onto a stair whose facing equals
the move, with the cell two above the current feet passable; down 1 or 2 with the column passable. No headroom beyond 2,
no diagonals, no hops, drops <= 2.

### 13.2 tests/test_hive_gen.py

Stand-in `World` (:67-95): blueprint blocks, then columns (fill/air to `Y_MAX`), else STONE at y <= 0, air above (flat
land at the floor). No `nav_cache`, so `node_ok` is uncached.

* `main` (:553-612): every doctrine x size x seeds (1234, 77) built twice (identical), header check, JSON-friendly,
  `check_static`; seed 1234: `check_lining`, `check_walk` (light only for medium or harvest); PathSearch on harvest
  small/medium/large; `build_hive < 0.5 s`; gallery taste depends on the seed only; unknown doctrine/size default.
* `check_static` (:250-398): blocks inside `-SKIRT..W+SKIRT-1` and `Y_MIN..Y_MAX`; ids/meta valid; no upside-down stairs;
  every door locked with its other half; every column exactly the graded terrace; tiles only on blocks that take them;
  device ids unique; **every kind in `B.HOLLOW_DEVICE` built at least once in every hive**; every spec has id, kind, a, f,
  slots, stand, room and its room is in `rooms`; anchor block and hdev tile match; capacity == CAPTIVE_KINDS slots;
  anchors carry k/p/s/f; >= 30 spawn points, distinct, spread >= 30 in x and z, **exactly 2 y levels**; belts in flow
  order with air over them into the gullet; a vault beside the gullet; >= 4 vaults; the dynamo's wheel box empty and a
  walker per slot; cradles/vines hang under a solid cube with their stand under them and nothing between; a berth's foot
  cell empty and unstandable; veins face away from an opaque cube; pens locked with >= 4 cells; display stands with 3
  clear blocks over and nothing at body height round them, clean and neutral cfg (see section 18).
* `check_lining` (:401-416): every block at y <= 0 that is not an opaque cube has its six neighbours `defined`.
* `check_walk` (:453-530): `nav_reach` from `gate.outside` with the key (nav's own moves re-implemented, :110-171) and the
  reverse graph; every target (:422-445: device stands, walk-in anchors `WALK_IN = frame, cocoon, organ, echo, maw, rest,
  nexus` + stand plates, dynamo walkers, pen outside/inside, vault/gullet/gate/pad/ramp/patrol/spawn/walker anchors, the
  pad, ramp ends, gate inside, nexus, rest niches) standable, reachable and with a way back; no trapped cell in the core;
  **no hop anywhere**; **in the core every reachable cell has `y in (1, -14)` or stands on stairs/grate**; without the
  key nothing in `2..W-3` reachable; each pen shuts its captive in (nav and walkcheck with the door as bars); walkcheck
  reaches every target and, from the deep places, the gate; **nav and walkcheck reach the same cells** within
  `-2..W+1` (stand plates excepted); every walked core cell lit (>= 5 underground, >= 4 above).
* `check_pathsearch` (:533-550): real `nav.PathSearch` (max 400k nodes, `Keys` cost) from the gate to the nexus and the
  first device of ten kinds.

### 13.3 Constants in the tests that a bigger/multi-deck plan breaks

| where | assumption |
|---|---|
| test_hive_gen.py:53 | `BOX = (-10, 69)` walkers' x/z bounds |
| :252-254 | blocks inside `-SKIRT..W+SKIRT-1`, `Y_MIN..Y_MAX` |
| :269-272 | the exact terrace formula; `len(columns) == (W + 2*SKIRT)**2` |
| :295-296 | every registered `hdev_*` kind built in every doctrine x size |
| :320-325 | spawn >= 30, spread >= 30, exactly 2 y levels |
| :352-354 | the dynamo's wheel box y -14..-7 |
| :367 | berth foot cell at y -14 |
| :419 | `WALK_IN` kinds |
| :477 | `y in (1, -14)` or stairs/grate |
| :480 | sealed interior `2..W-3` |
| :502-509 | the deep-place list (kinds) |
| :510 | `near` box `-2..W+1` |
| :518 | light box `(-8,-22,-8)..(67,12,67)` |
| :570-571 | `w == 60, d == 60, skirt == 6` |
| :584 | `build_hive < 0.5 s` |

Other tests that lean on the layout: test_hollow.py:393-481 (F6 "Hive here": loads +-4 chunks round the hive and wants
>= 80% of its chunks among them, the player 44 blocks west, >= 70% of the crew active within `ACTIVE_R`),
test_hollow_captive_mind.py:920 (player at `hive y - 14` over the centre), test_hollow_holds.py:493 (`ramp_bottom`),
test_hollow_ufo.py:375 (`bounds` or pad +- 30).

---

## 14. Runtime code that depends on the layout

| what | where | assumption |
|---|---|---|
| `inside(hive, pos, pad)` | manager.py:139-143 | core AABB (`bounds`) |
| `level` | :145-147 | two levels: `pos[1] < hive.y - 5` is "under" |
| `waypoints` | :149-160 | one ramp, two levels (no callers today) |
| `_ramp_legs` / `route` | alien_actions.py:863-894 | two levels (`deep = y-4` and inside pad 2), legs through `ramp_top`/`ramp_bottom` |
| `far_go`, `HollowPatrol` and ~26 `route()` calls | alien_actions.py:910-960, :1108-1121, ... | budgets 600-5000 nodes |
| captive escape to the gate | captive_mind.py:2901-2933 | `go(gate_in, max_nodes=6000)`, no legs |
| thrall bolt to `gate_out` | holds.py:1666-1668 | `< 90` m, 4000 nodes |
| guard posts | alien_mind.py:406-414 | pens' outside cells and `gate_in` |
| out-of-world aliens sent home | alien_mind.py:957-963 | `inside(pad=4)` |
| belts moving items | logistics.py:116 | entities within **60 (3D)** of `(x, y, z)` (the surface centre) |
| one gullet | logistics.py:115 | `a["gullet"]` single |
| `drop_on_line` | logistics.py:84-102 | nearest belt within 6 blocks |
| ship dock / mooring | ufo.py:148-161 | `a["pad"]`; a second ship at centre + 15 |
| travel spot | manager.py:1258-1265 | `gate_out` |
| gallery facing | gallery.py:37, :60-63 | all stands face local S |
| device panel | devices.py:42-43, :1061, :1147 | opens within 7 m (3D) of the anchor, closes beyond 9 |
| activation | manager.py:1134-1157 | within `ACTIVE_R 72` of the player, at most `MAX_ACTIVE + HIVE_EXTRA = 88` active NPCs in all |
| display stand fields | npcs.py:4099-4104 (`path_cost`) | an occupied stand's column is impassable to every walker |

---

## 15. Performance (measured on this machine, seed 1234)

| step | today | 4-deck 140x140 probe (today's `carve`, 6x 20x20x6 halls + corridors per deck) |
|---|---|---|
| `build_hive` | 35-42 ms (test asserts < 0.5 s) | carve alone 0.30 s |
| blueprint cells | 36.5k (17.5k of them AIR) | 578k |
| `compile_hive` | 21-31 ms, 49 chunks | 0.34 s, 165 chunks (no columns/blight) |
| `apply` worst chunk | 1.3-1.5 ms (3,565 cells + 256 columns) | 1.1 ms (7,440 cells) |
| memory | plan 7.5 MB + writes 4.7 MB per hive | **126 MB + 61 MB per hive** |
| test_hive_gen.py | 47.7 s; nav_reach 0.36 s (8k walkable cells), walkcheck 0.1 s, PathSearch 3.3-4.2 s per size | ~10x the cells |
| PathSearch gate -> deep | 3.7k-10.5k nodes (cradle 10,460; frame 8,101; nexus 7,094) | many times more without legs |

Plans and compiled writes live for the session (`HollowManager.plans`, `Stamper.hives`), one build per hive at every
load (`restore`). `stamp_loaded` clones and stamps every loaded chunk on the game thread (an F6 hive at the view's
centre: all of them at once).

---

## 16. Recipes ("how to add one more")

### R1. One more slot of an existing kind (worked example: a 9th labor loom)

1. Append a slot to `LOOM_X` (hive_gen.py:62) at a free x on z 36 that is not under a corridor opening of the wall of
   pipes (x 12..14, 29..31, 44..46 at :481) and not inside a dynamo's reserved wheel box (x ax-3..ax+3, z 26..32).
2. `CAP["loom"]` follows `len(LOOM_X)` automatically (:87); raise `COUNTS["loom"]` or `PLUS` if a size or doctrine should
   build it.
3. The loom code (:484-487) places the seat `(x,-14,36)` facing S, its stand `(x,-14,35)`, the desk pipe `(x,-14,37)` and
   reserves the desk's air - nothing else to do. Run `PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hive_gen.py`.

### R2. One more device kind in the blueprint (worked from the Echo Cistern and the loom)

1. **Block**: append `("x", "Label", shape, (r,g,b), light)` to `HOLLOW_DEVICE_DEFS` (blocks.py:823-839) - append only,
   ids are saved in chunks; the browser gets the registry from `/api` (`B.client_registry()`, app.py:351). Choose the
   shape for nav: `carpet` (walked onto, 1/16), `stool`/`chair` (sat in, blocks the cell), `chain` (hangs, non-solid),
   `cube` (an axle/vat: never a hop target because `furniture="hdev"`).
2. **Kind**: `sentient/hollow/dev_x.py` with `@register class X(Kind): kind = "x"` (devices.py:56-59; auto-imported by
   `load_kinds` :1221-1237); `slots`, `holds`, `capacity`, `body_at` (where the body is: today's kinds use
   anchor centre, anchor - 3.6 (cradle), the walker cells (dynamo), along the facing (berth)).
3. **Blueprint**: a slot table `X_XZ`, `COUNTS["x"]`, `PLUS[...]["x"]`, `CAP["x"] = len(X_XZ)`; if it holds captives add
   `"x"` to `CAPTIVE_KINDS` (:49) and to `SLOTS` if it holds more than one; a method `def xs(self)` that, per built slot,
   builds its structure, calls `self.device("x", a, f, stand, room)` and reserves every cell the browser draws into
   (like `self.reserve((x, -13, z), (x, -12, z))` for the cocoon) - called from `build()` after `halls()` and before
   `light()`; its room must exist in `rooms` (named carve).
4. **Walk**: the stand must be a standing cell reachable from the gate and back (nav and walkcheck); if people are
   walked onto the anchor, add the kind to `WALK_IN` (test_hive_gen.py:419); give it its own static checks if it needs
   room (as the dynamo :349-355 and the berth :364-368).
5. **Test rule**: every registered kind must be built by every doctrine x size (test :295-296) - give it a small count
   >= 1, or change that rule deliberately.
6. **Runtime**: `_found` makes the record only for kinds in `KINDS` (manager.py:416); the browser needs a visual
   (web/js/hollow/devices.js) and the painters `hdev_top:x` / `hdev_side:x`.

### R3. One more room

```python
# (coordinates for a plan larger than today's 60x60 core; today everything must fit x, z 0..59)
self.carve("vats", 40, -14, 60, 60, -6, 80, rib=4, flesh=150)     # named -> rooms["vats"], interior box
self.carve("corridor_vats", 44, -14, 57, 46, -10, 59, rib=0)        # overlaps both walls by one row -> two doorways
```

The corridor's interior must cover the wall rows of both rooms (here z 57 = a hall's `z1+1` and z 59 = the vats'
`z0-1`), exactly as `corridor_racks` (z 39..40) opens the hall's wall z 39 and the racks' wall z 40.

Then: add "vats" (and the corridor) to the two room lists in `light()` (:622-623, :646); place devices after carving;
reserve their cells; check headroom (>= 2 over floors, >= 3 over any step), lining at y <= 0 is automatic; check that
`spawn_points` scans the new area (today x, z 3..56 only).

### R4. A stair run between two decks (generalising `ramp()`, :385-398)

Upper deck feet `yt` (floor blocks `yt-1`), lower deck feet `yt-N`, run descending south from `zt+1`:

```python
for i in range(N):                       # N = the decks' pitch; step 0 is flush with the upper floor
    z = zt + 1 + i
    self.carve(None, x0, yt - i, z, x1, yt - i + 3, z, rib=0)     # 4 high over every step (3 is the minimum)
    for x in range(x0, x1 + 1):
        self.put(x, yt - 1 - i, z, STAIRS, NORTH)                # facing = the way UP
        self.under(x, yt - 1 - i, z)
        self.reserve((x, yt - i, z))
# the lower floor (feet yt-N) continues at z = zt + 1 + N; record {"top": [xm, yt, zt+1], "bottom": [xm, yt-N, zt+1+N]}
```

Rules: walls on both sides (the carve's lining); no side opening except at the landings; nothing hop-able at the top
edge; >= 3 clear blocks over the lower cell of every step (4 is what the ramp has); landings flat and >= 3 cells; a
switchback = two such runs side by side with a walled landing (feet at the mid level) between; keep every step on the
same x range (no diagonal climbs).

### R5. A catwalk over a lane, a device row and a belt

Copy `catwalks()` (:422-445): three stairs up (S), a grate, stairs over the belt (N), three down; BARS rails on both
sides at the walking level over the open span; reserve the lane under it and the air over the belt.

### R6. A pen

`self.pen(x0, z0, x1, z1, y, door=(dx, y, dz), f, surface, room)` (:282-309): >= 4 cells, bars three high round it (the
door in the bar wall, facing out), resin floor (`under` a deck below ground), outside/inside cells for the door;
underground pens need a lamp over them (light :631-636); surface pens keep the door top open (snow).

---

## 17. Scaling to a multi-deck factory (2-4 decks, 100-160 across, down to ~-40)

### 17.1 A deck stack that fits the world

* With the site rule `lo > 50` the floor is at world >= 51; the deepest blueprint cell must stay >= world 10 (lava is
  generated at <= 9) - aim for >= 12. So **the deepest cell (floor linings, `under` blocks, sumps) at local >= -39**, or
  raise the site minimum (e.g. `lo > 54` lets you reach -42). Also cap the top: refuse `oy + top_local > 125`.
* A deck = floor blocks at `F`, feet at `F+1`; one shared slab can be the lower hall's ceiling and the upper deck's
  floor (carve skips cells already lined). Example with pitch 12: decks at floor -15, -27, -39 (feet -14, -26, -38),
  halls up to 9-10 high; the -39 floor's `under()` cells land at -40 (world 11 at oy 51) - so pitch 11 (-15, -26, -37)
  or a higher site minimum is the safer choice.
* The topmost hall's ceiling stays at or below local -3 (the column fill is -7..-1; the organ's ceiling is -3 today).
* Keep `W == D` (square) unless `transform` is fixed for rot 1/3.

### 17.2 Constants and code that change

| item | file:line | change |
|---|---|---|
| `W, D, SKIRT, Y_MIN, Y_MAX, DEEP, TOP_Y` | hive_gen.py:31-35 | per-deck table (`DECKS = (-15, -27, ...)`), extent, y range |
| every `*_X` / `*_XZ` table, `PATROL`, `GATE_X`, `CATWALK_X` | :61-75 | new coordinates per deck |
| `_Hive.bid` | :142-152 | the new column rule and extent |
| `spawn_points` | :696-721 | every deck's feet y, the new extent |
| `light` room lists | :622-623, :646 | every room (better: lamps per room automatically) |
| `HALF` | manager.py:41 | from the plan: `max(w, d)//2 + skirt + 1` plus any underground beyond the core |
| `HIVE_R`, `ESCAPED_R` | :42-43 | > the farthest walkable cell; `ESCAPED_R >= HALF + 40` |
| `bounds` | :380-386 | from a plan `extent` covering every walkable cell (surface and every deck) |
| `level`, `waypoints` | :145-160 | deck index from y; legs over a portal graph |
| `_ramp_legs` / `route` | alien_actions.py:874-894 | same |
| escape, bolt | captive_mind.py:2933, holds.py:1668 | legs to the gate; radius |
| `cage_blame r=60`, alarm `HIVE_R + 8` | hooks.py:350, manager.py:1444 | the new reach |
| logistics radius 60 (3D), single gullet | logistics.py:115-116 | cover every belt; several lines if wanted |
| gallery facing | gallery.py:37, :60-63 | per-stand facing if stands turn |
| site: `step`, flags, LOS | site.py:100-131 | dense/exact checks, LOS to several points, min/max height |
| `_found` `at` path | manager.py:347-355 | refuse too low/high ground |
| `HIVE_TOP` | site.py:17 | the tallest surface structure + margin |
| test constants | section 13.3 | from the plan |
| F6 test | test_hollow.py:393-481 | chunk window and crew-activity expectations |

### 17.3 Assumptions that break

* **HALF / site size:** the site's square, the town clearance (`t.r*1.6 + half + 30`), the map margin (`half + 48`), the
  hive spacing 320 (must exceed the two hives' reaches), the `avoid` ring and `_chunks_free` all take `half`. A
  footprint of 160 + skirt -> half ~ 87; with step `half//3 = 29` rivers, brooks and roads slip between samples.
* **bounds / inside:** anything walkable outside `bounds` is "outside" (section 0.3).
* **Chunk counts:** 49 today; a 172-wide footprint + 14 blight -> 13-14 chunks a side, ~170-200 chunks per hive; the
  F6 path stamps every loaded one on the game thread.
* **Underground beyond the walls:** columns shape only core + skirt; under the natural land beyond, the roof thickness
  is whatever the land is (a valley can expose lining). Either shape the land over the whole extent or reject sites
  where the land over any underground part is lower than its ceiling + a margin (sample `lm.column` over the extent).
* **The 128-high world:** section 17.1.
* **Ramps between decks:** runtime knows one ramp; the plan must export every stair run as a portal (top/bottom
  cells, the decks it joins) and the room graph with doorway cells.
* **Lining:** automatic via `carve`, but cost grows with volume; the six-face rule applies to every deck, stair shaft and
  sump. Pits/atria open between decks are lined like any volume; a deck edge over one needs rails (drops 1.2-3.2 are
  nav moves walkcheck does not make; > 3.2 is a wall to nav).
* **The gate:** keep it (lintel three up, the outside cell on the terrace path, locked seal-doors facing out, the
  sealed-without-key property). `travel_spot`, UFO pad and `site` rot all assume the gate in the local north wall.
* **Snow:** any open-to-sky shaft or atrium gets snow at its bottom; three clear blocks over every cell there.
* **Crew and activation:** 88 active NPCs at most; a factory with hundreds of occupied devices shows only the nearest.

### 17.4 Keeping every walkable place walkable

* Stay on two families of walking surface: deck floors (feet at each deck's level) and stairs/grates; generalise the
  test's `y in (1, -14)` to `y in feet levels`.
* Every step: 3+ clear above the lower cell; every floor: 2+ clear; every stair run walled; every catwalk railed; no
  1-high plain cube beside a walked floor (devices, belts, vaults are safe; deck/bone/carapace/flesh/lamp are not).
* Doors: locked seal-doors (both halves) only on level floor; the pens' doors in bar walls.
* No ducking places (walkcheck treats them as walls), no 3-block drops (nav reaches, walkcheck does not).
* Keep each deck's room graph connected by doorways, and every deck connected to the vestibule/ramp by >= 1 stair run
  (2 for redundancy: a jammed door or a broken stair makes a pocket otherwise).
* Export `portals` and a room graph so runtime searches go leg by leg (each leg within one room/corridor or one stair
  run): with 500 path nodes per tick for the whole world, a 10k-node search is 20+ ticks of everyone's budget.

### 17.5 Deterministic and fast

* Seed everything from `hash64(seed, "<purpose>")` (never `hash()` of a string, never iterate a `set` to make output);
  dict insertion order is deterministic.
* Store the blueprint densely: e.g. `array('H')` ids + `bytearray` meta over the extent's bounding box with a
  sentinel (e.g. 0xFFFF = "the land's own") - ~3 bytes per cell instead of ~335; compile per chunk as column slices
  (`Chunk.fill_column`-style slice assignment) instead of per-cell tuples. A 180x64x180 box is ~2.1M cells ~ 6.5 MB.
* Drop the plan's `blocks`/`columns`/`tiles` after compiling (only `_found` needs the specs, once).
* Build plans for old and new hives off the game thread at load, or lazily before the player comes within view
  distance (the safety net `_on_chunk` covers a chunk that arrives first, at the price of a visible pop).
* Split the blueprint test: full matrix static checks; nav/walkcheck/light walks on one seed per size; PathSearch on
  legs.

### 17.6 Risks

* **Caves and caverns:** at world 11-47 a factory meets worm caves (6..58) and caverns (7..35) often: lining seals them
  (keep `check_lining`); a 1-block floor over a cavern is fine for nav, a broken floor drops the player into it.
* **Lava:** keep every cell >= world 10 (better 12); the volcanic surface pools are not in `info` (only crater lakes
  are), so reject volcanic biomes or clear lava in the skirt; nav never steps on lava.
* **Water:** rivers/lakes sit in the 42-47 band right where the upper decks are; caves never breach water columns but
  the stamp does. A wall broken next to water floods a hall (water flows after tracked edits). Reject any river/lake
  within the extent + margin with an exact check (the world map's segment index: `wm._seg_index` /
  `features_near`, worldmap.py:191-220, lists every river, road, lake and site per 64-block cell, padded by river
  `w+30`, road `w+6`, lake `r+12`, site `r*1.35+4`; `seg_dist` against each segment gives the exact distance).
* **Ore:** the stamp overwrites ore inside the blueprint only; nothing else changes.
* **Roads, lost-age sites, wild structures:** sampled roads and the 5-point site flag miss things in a large footprint;
  wild structures (`terrain2._wild`) are not checked at all - a half-cut ruin at the edge.
* **Chunk borders:** each chunk is stamped independently and identically from the same per-chunk lists, so borders
  are seamless; a chunk touched before founding is never stamped (holes: site and `at` refuse such ground).
* **Saved/touched chunks:** a bigger footprint is less likely to be all untouched in a lived-in world; every hive
  chunk with a device or a door is soon saved.
* **Existing saves with old hives:** see 17.9.

### 17.7 Proposed v2 plan keys (backward compatible)

Keep every v1 key and its meaning (the manager and the minds read them). Add:

* `"gen": 2`
* `"extent": [x0, z0, x1, z1]` local, every walkable cell and every underground block -> `bounds`, HALF, site, tests;
* `"decks": [{"id": "d1", "floor": -15, "feet": -14, "ceil": -6}, ...]`;
* `"portals": [{"id": "ramp", "top": [..], "bottom": [..], "from": "surface", "to": "d1"}, ...]` (the ramp is one);
* `"links": [[room_a, room_b, [x, y, z] doorway cell], ...]` with `rooms` naming each room's deck;
* per-stand facing if stands turn; several belt lines only if logistics learns several gullets.

### 17.8 Where the expansion should not change the surface

The compound, gate, pad, pens, quarters, maw and the ramp's mouth can stay as they are (they pass every test): the
factory can grow under the courtyard first (the core is 60x60) and outward only with section 17.3's land check.

### 17.9 Old saves

* Copy today's `hive_gen.py` to a frozen module (e.g. `hive_gen_v1.py`) and never change it; new code in a new module.
* `_found` writes `hive["gen"] = 2`; `_plan` dispatches on `hive.get("gen", 1)`; `compile_hive` semantics for v1
  (columns, blight) must stay as they are too (or be versioned).
* Old hives keep everything: their records, their saved chunks, their re-stamped untouched chunks. An "upgrade" of an
  old hive is not possible without moving every occupant and rebuilding the records - don't.
* `HOLLOW_DEVICE_DEFS` stays append-only; keep `tests/test_hive_gen.py` for v1 and add a v2 test.

---

## 18. Content boundaries enforced in this area

* The gallery's taste (`gallery_cfg`, hive_gen.py:77-109) asks only for still, upright, neutral settings and goes
  through `display_cfg.clean_cfg`; the test checks `arm <= 0.25`, `leg <= 0.1`, `tilt == 0`, `0 <= hip <= 10`, `scan`,
  `strain < 0.15` and a clean cfg (test_hive_gen.py:380-398).
* Pens shut their captive in and the compound is sealed without the key (test :479-493); the blueprint itself never
  places a person - devices hold only adult women by the framework (`Devices._refuse`, devices.py:437-453,
  `target_ok`); no layout element harms anyone (the layout has no hazard: no lava, no drops over 3, no traps).
