# Layout v2: the Hollow's factory - generator, siting, stamping, routing, activation (implementation-grade)

Owner: LAYOUT. Binding inputs: `decisions.md` (request, content boundaries, decisions, amendments), `selection.md` /
`selection.json` (the 33 kinds, decks, halls, the doctrine x size table), `architecture_brief.md` and the maps. Repository
read only at `6405742`; every `file:line` below is at that commit (`git show 6405742:<path>`). HEAD has since moved
(`d00232b`: wave-0 fixes and these designs; `manager.py` gains 18 lines after :548, `hive_gen.py` takes `PEN_ROOM`,
`devices.py` / `holds.py` grew), so re-anchor line numbers when porting; the v1 pin (21.1) is recorded at the commit
that adds v2.

This design is backed by a **working reference prototype** (scratch, never in the repo):
`/tmp/claude-0/s/700943689241/scratchpad/factory/sys/proto/` (about 3,300 lines of Python: dense grid, carving, the three
decks, every kind's placement, lights, seal-doors, and the walk proofs re-implemented over the dense plan). Every number
in this document marked **(measured)** was produced by it on this machine. Section 24 says how to run it. Implementers
port it into `sentient/hollow/hive_gen2.py` (and the modules of section 22) and keep its proofs as the v2 test.

---------------------------------------------------------------------------------------------------------------------

## 0. Summary

* **Generator v2** (`hive_gen2.build_hive2`) builds the unchanged surface compound (v1's own code, from the frozen
  `hive_gen.py`) plus three decks below it: floors at local -15 / -26 / -37 (feet -14 / -25 / -36), deepest cell -39,
  every deck joined to the next by **two stair towers** (switchbacks stacked through all three decks: the West Tower
  beside the column, the South-East Tower) and to the surface by the Maw's ramp (turned under the hood) and the Masks'
  Stair.
* **The Vital Column** (axis at the core's exact centre, local (30.0, 30.0), so `rotate_xz` keeps it in place) is an open
  core 10 across from deck 3's floor to deck 1's dome (33 blocks of open air), wrapped on every deck by a 3-wide landing
  ring with a grated inner edge and a 2-high rail; the Choir Lung hangs in its deck-1 section, the Inmost Heart in the
  deck-2/3 section, the Palate's gut coils in its bottom.
* **Deck 1, the Fold**, is a dense warren under the compound (it must keep land cover): Breath Hall (the column's
  landing), Flight Works under the pad, Atelier of Faces under the quarters with the Vault Hall as a mezzanine, the
  Intake Hall with the Fold station under the Surface Lock, the Lavage lane, the domed Intake Hub with the Carousel and
  the Tally's count-room, the domed Paddock under a light-shaft, a window between them, the Catacomb (two Shelf Ward
  galleries joined by the Bell-Well, tiers on catwalks), the Keepers' Hall, the racks and deep pens beyond.
  **Decks 2 and 3** use a cross plan: four spokes from the column to a ribbed **Long Throat ring** (r 26..30), sector
  halls beyond it (deck 2: Choir Crown N, Sanguine Hall E, Recovery Wing S, Warm Gallery + Root Hall W; deck 3: Loom
  Hall N, Coil Hall E, Night Ward + Deep Rock S, Galley + Well Halls W), the Mill Hall, the deck quarters and the gut
  annex in the inner quadrants.
* **Sizes (measured extents of every defined cell):** small **98 x 91**, medium **116 x 103**, large **121 x 103**
  (v1: 72 x 72). Devices built: small 120-132, medium 180-189, large 234-246 (v1 55-120); captive slots (harvest)
  127 / 213 / 301. Every size builds exactly the binding table's kinds (small 24, medium 29-31, large 33 new kinds).
* **Proved on all 30 hives** (3 sizes x 5 doctrines x 2 seeds), with nav.py's own moves and tests/walkcheck.py's moves over
  the dense plan: every open cell lined on six faces (0 failures), no hop anywhere, no duck spot, no trapped cell,
  every edge with a fall of 2 or more railed (0 open edges, nobody standing on a rail), nav and walkcheck
  reach the same cells, every device stand / walk-in anchor / pen / portal end reachable and with a way back, the
  compound sealed without the key, every walked cell lit >= 5 by the browser's flood, deterministic (two builds
  identical), counts equal to the table for every kind. With the seal-doors locked a keyless walker from deck 3 roams
  the underground (decks 3, 2 and 1 by the open column: 8,316 cells small, 12,700 large) but never reaches the surface;
  with them forced (sap slack) she reaches the gate's inside **(measured)**.
* **Runtime routing** goes leg by leg over the plan's portal graph (165-181 segments, 478-508 portals): gate -> 17-20
  device stands on every deck costs at most 372 nodes in any leg (route sums 119-577) against 2,512-24,573 nodes for one
  direct search; escapes deck 3 -> gate at most 40 a leg **(measured, real PathSearch)**. A room-only graph left a
  2,403-node leg in the Catacomb: that is why rooms longer than 24, rings, levels and flights are split into segments.
* **Storage and stamping:** the large plan has 155,570 defined cells; dense storage over its tight box is **2.4 MB**
  (v1's dict-of-tuples for the same plan: 31.5 MB); compiled per-chunk column runs are 50 chunks / 17,758 runs / 4.3 MB;
  applying the worst chunk takes **0.12 ms** by slice assignment (v1 1.3-1.5 ms) **(all measured)**. The plan's blocks are
  dropped after compiling; builds and compiles run in a worker; stamping of loaded chunks is a budgeted queue.
* **v1 is frozen**: `hive_gen.py` and `compile_hive` stay byte-for-byte as they are (a sha1 pin test), dispatched on
  `hive.get("gen", 1)`; v2 (`hive_gen2.py`, `compile_hive2`) is for new hives only.

---------------------------------------------------------------------------------------------------------------------

## 1. Inputs, ownership, and the interfaces this design assumes

LAYOUT owns: generator v2, siting v2, stamping/memory, runtime routing, deck-aware activation, bounds/inside/radii, their
tests. It needs from (and gives to) the other designs exactly these interfaces:

| from | what LAYOUT assumes | what LAYOUT provides |
|---|---|---|
| ECONOMY & MINDS (the `KindSpec` registry) | `KINDS2[kind]` gives `slots`, `holds`, `capacity`, `pose`, `body_at(dev, slot)`; `body_at` reads `dev["sc"][slot]` = `[x, y, z, f]` (world, set by `Devices.make` from the spec) and adds its own pose offset; multi-slot moving kinds (carousel, lavage, drover) read `dev["path"]`/`dev["wheel"]`/`dev["hub"]` and their phase | the per-kind geometry table (section 8): block shape, anchor, stand, `sc`, `fp`, `path`, extras; counts per size x doctrine (`table.count`) and slot capacities (`table.cap`) |
| ECONOMY (logistics v2) | belts/gullets/vaults/tanks are positions; logistics sweeps items per belt line, routes goods by capsule from each gullet's dock to the Vault Hall | `plan["belts"]`, `["gullets"]`, `["vaults"]`, `["tanks"]`, `["tubes"]` (section 13) |
| ECONOMY (sap) | the sap level decides whether a sap door holds | `plan["doors"]` with `sap: True/False` per door; routing reads door state (section 19) |
| ECONOMY (crews) | the crew per deck (Keepers, Wrights, Drones, Sentinels) | rest-niche slots per deck (surface 30, deck 1 12, deck 2 10, deck 3 8) and posts (section 12) |
| ECONOMY (growth) | the Cantor picks a kind and a growth slot; Wrights grow it | `plan["alcoves"]` (growth slots) with stable ids and kind classes; the compile path for grown devices (section 13.3) |
| CONTROLS | the panel opens within 7 m of the anchor (`devices.py:1061`) | every anchor is within 7 m (3D) of a standing cell of its kind's stand area; hanging/overhead kinds have a floor console anchor (section 8.1) |
| CLIENT | per-kind `at`/`low` and models; deck culling; stand-ins | `dev["fp"]` (the box the model may occupy), `dev["sc"]`, `tile["g"]`, the plan message (decks, wells, portals, halls, runs, stations) (section 20.6) |

### 1.1 Names and shapes the other designs asked LAYOUT for (adopted here)

The ECONOMY & MINDS, CONTROLS and CLIENT designs (same folder) name what they read from LAYOUT. This design adopts their
names and shapes; where an earlier section of this document uses another name, the adopted one below is the one to
implement.

| asked by | asked for | adopted as |
|---|---|---|
| ECONOMY | deck ids `1, 2, 3` in `plan["decks"]`, `dev["deck"]`; `H.deck_of(hive, pos) -> 0..3` (0 = the surface) | **adopted**: decks are the integers 0 (surface), 1, 2, 3 in every plan field, record, message and API. This document writes `d1`/`d2`/`d3` for reading (the prototype's strings map one to one) |
| ECONOMY | `dev["hall"]` = the room key | every spec carries `hall` (the room key; v1's `room` kept, the same value) |
| ECONOMY | `plan["alcoves"] = [{"id", "deck", "hall", "kinds", "a", "f", "stand", "cells"}]` (dormant shells) | the growth slots of 13.3 are published under that name and shape (`cells` = the shell's interior; a slot-type alcove, e.g. an empty frame bay, also carries its full `spec`) |
| ECONOMY | `plan["gullets"] = [{"deck", "a"}]`, `plan["stations"]` | `gullets` as 13.1 (`deck`, `a`, `s`, `dock`); `plan["stations"] = [{"dev", "deck", "name", "dock", "stand", "run"}]` from 8.4's list (`run` = its trachea run, 13.5) |
| ECONOMY | `H.legs(hive, from_cell, to_cell) -> [{"kind": "walk"\|"capsule"\|"stair", "from", "to", "deck", "est_s"}]` | a thin adapter over `plan_route` (19.2): consecutive walk legs on one deck merge into one entry, flights become `"stair"`, capsule legs pass through, `est_s` from `route_time` per entry; `who` defaults to a Keeper's (`key`, `capsule`) |
| ECONOMY | `H.grow_device(hive, alcove_id, kind) -> dev or None` | the grown-device path of 13.3 under that name |
| ECONOMY | crew homes per deck (Keepers spread by held slots, Wrights by machines, Drones a gullet each + the Vault Hall, Sentinels a Long Throat each + the seal-door groups) | rest niches per deck: surface 30, deck 1 12, deck 2 10, deck 3 8 (60 for the largest crew, 46); `plan["rest"]` entries carry `deck`; ECONOMY assigns homes deck by deck and a deck whose niches are full overflows to the next deck up (one walk up the column) |
| ECONOMY | the plan reads `KindSpec.place` (`counts`, `plus`) and caps by geometry, recording the built count | `table.py` is generated from `KindSpec.place` (8.3's numbers are the selection's, equal to ECONOMY's R8); the plan records `plan["counts"] = {kind: built}`; the v2 test fails when a count exceeds a hall's `cap` |
| ECONOMY | `hive_gen_v1.py` frozen | `hive_gen.py` itself is v1, frozen and pinned (16, 21.1): no rename |
| CLIENT (I-1) | the plan message `{t:'hollow', kind:'plan', hive, gen:2, rot, ext, surf, decks:[{id, y0, y1}], wells, portals, halls, runs, stations}` on join and within 220 m | sent exactly so (20.6): `wells` = the Vital Column's core per deck span and the Paddock's light-shaft; `portals` from the graph (a box per portal); `halls` = the plan's rooms; `runs` = the tubes (13.5, `type` from CLIENT's conduit table); `stations` = `plan["stations"]` (`dev`, `run`, `s`) |
| CLIENT (I-2) | each kind's anchor, shape and drawn cells as CLIENT's table 6.0 | the anchors, shapes and `fp` of 8.2 are what the plan reserves; CLIENT draws inside `fp` (where its table 6.0 differs, 8.2's cells win and table 6.0 is aligned to them) |
| CLIENT (I-3) | `tile.g` geometry params set at founding | from the spec: censer `h` = `hang` - `a`; carillon `c` = `peal` - `a`; lung `land` = 0 (the anchor stands on the landing), `R` = `RL`; inmost `win` = the console's facing `f`; ignition `sp` = the spire shaft's top - `a.y`; palate `chute` = 1 on the fold nearest the gut annex's door, `seg` = the fold's index (0, 1, 2 at bearings 90, 180, 0) |
| CONTROLS | console cells for big, hanging and overhead devices, each within reach of a standing cell, listed in the plan and copied into `hive["consoles"][cell] = dev_id`; `dev["deck"]`; the Shelf Ward tier's room; `dev["var"]` | `plan["consoles"] = [{"cell", "dev", "stand"}]`, indexed by `Devices.index_hive`: the Censer's chain-pull console and the Carillon's drum (their floor anchors); the Choir Lung's six thrones (anchor + sockets); the Inmost Heart's anchor on deck 2's ring and a `hollow_socket` console on deck 3's ring (the free ring cell nearest bearing 330 by `common.column_station`'s rule); each Shelf Ward gallery's grille board, a socket in the gallery's end wall under the far bridge ((4, -14, -1) north, (4, -14, 61) south; stands one cell in); each Throatway station's switchboard, a socket in the wall beside its dock (stand = the station's stand). The console is the `hollow_socket` block (no new block): its `hpart` tile names the device. `dev["hall"]` gives a tier's gallery; `dev["var"]` where the hall varies the device (lavage `long`/`short`, ignition `inner`/`outer`, galley and stepmill the hull/drum index, shelfward the tier, palate the fold, throatway the station's name). Not prototyped: the v2 test checks every console's stand is reached and within 7 m |

Content boundaries in this area: no layout element harms anyone (no lava, no drop over 3 reachable by nav, rails on every
drop, no traps); pens and grilles hold only through the device framework (`target_ok`); nothing in names, room labels or
comments uses the vocabulary the word scans forbid (`tests/test_hollow.py:43-45`): room names in section 15 were checked
against it.

---------------------------------------------------------------------------------------------------------------------

## 2. Frame, decks, extents, depth

### 2.1 The local frame (as v1, extended)

* Core `x, z` 0..59 (`W = D = 60`, gate in the north wall), skirt 6 (`-6..65`), surface deck `y 0`, feet `y 1` - all as
  v1 (`hive_gen.py:5-8`). The plan keeps `"w": 60, "d": 60, "skirt": 6` so `stamp.transform` (`stamp.py:55-66`) maps it
  exactly as v1: local x 30 -> world `hive.x`.
* **The axis** of the column is the continuous point (30.0, 30.0) - the core's centre, the fixed point of `rotate_xz`
  (`build/blueprint.py:40-47` rotates about it for `w == d == 60`). Cells are discs/rings of cell centres `(x + 0.5,
  z + 0.5)` round it, so every rotation of the hive maps the column onto itself.
* Bearings in this document: angle from +x (east) toward +z (south): 0 = east, 90 = south, 180 = west, 270 = north.

### 2.2 Decks

```python
DECKS2 = (
    {"id": "d1", "name": "The Fold",            "floor": -15, "feet": -14, "top": -4,  "band": (-15, -3)},
    {"id": "d2", "name": "The Sanguine Works",  "floor": -26, "feet": -25, "top": -16, "band": (-26, -15)},
    {"id": "d3", "name": "The Engine Deck",     "floor": -37, "feet": -36, "top": -27, "band": (-38, -26)},
)
Y_MIN2, Y_MAX2 = -39, 20          # deepest cell -39: world >= 12 at the lowest sited floor (51); top unchanged (v1 +9)
```

* `top` = the highest interior cell a deck's halls may have. Deck 1's halls rise to -4 only inside the core (the stamp's
  column fill covers -7..-1 there); in the skirt band (`-6..65` minus the core) to -6 (the skirt's fill reaches -4 at its
  outer ring, `hive_gen.py:219-223`); **beyond the skirt deck-1 halls are at most 6 high (interior top -9)** and
  cover-checked at siting (section 18.4). Decks 2 and 3 are deep enough that only the cover check applies.
* One slab separates decks: a deck-2 hall's ceiling lining at -15 is deck 1's floor; the carve rule (first lining wins,
  a lining never replaces a defined cell) makes shared slabs automatically.
* Deepest cells: deck 3's floor lining -37, `under` blocks and the deck-3 grate's underside -38. Nothing at -39 or below
  is written (the generator asserts it).

### 2.3 Extents per size (measured)

| size | every defined cell (x, z local) | across | deck 1 interior | deck 2 interior | deck 3 interior | defined cells |
|---|---|---|---|---|---|---|
| small | -19..78, -17..73 | 98 x 91 | -18..62, 2..62 | -16..77, -13..72 | -17..77, -16..70 | 108,353 |
| medium | -28..87, -21..81 | 116 x 103 | -26..62, 0..62 | -27..86, -19..79 | -24..85, -19..80 | 147,084 |
| large | -33..87, -21..81 | 121 x 103 | -26..62, 0..62 | -32..86, -19..79 | -24..85, -19..80 | 155,570 |

The extent is not centred on the axis (the ramp and the quarters fix the east; the Catacomb the west). The generator
computes `extent` from the dense grid (section 15); siting, bounds and radii read it, never a constant.

### 2.4 Why these numbers fit the world

* Lava at world y <= 9 (`terrain2.py:359-360`): deepest cell -39 at floor >= 51 -> world >= 12.
* Water band 42-47 sits beside decks 1-2 of a low site: the exact water sweep (18.3) rejects any river, lake or sea column
  within the extent + 8.
* The top: surface structures unchanged (max +9); siting refuses `oy > 105` (`oy + 20 <= 125`).
* Caves and caverns (y 6..58): every open cell is lined on six faces and a final seal pass (14.4) closes any non-opaque
  cell's undefined neighbour, so a cave can never open into a hall; floors over caverns are ordinary blocks.

---------------------------------------------------------------------------------------------------------------------

## 3. The skeleton (every size)

### 3.1 The Vital Column

| part | definition (cells whose centre is within r of (30.0, 30.0)) | y |
|---|---|---|
| core (the open well) | r <= `RC` = 4.75 (medium/large), 3.1 (small): 10 / 6 across | open from -36 (deck 3 feet) to the dome: -6 + round(2 * sqrt(1 - (d/RL)^2)) |
| landing ring | `RC` < r <= `RL` = 7.75 (medium/large), 6.1 (small): 3 wide / 3 wide | per deck: feet .. top (deck 1: rises to -7..-5, the Breath Hall's dome; decks 2, 3: to the deck's top) |
| walls | the six-face lining of the core and the rings: bone (core), carapace ribbed every 1/16 turn (rings) | - |
| inner edge | every ring cell face-adjacent to the core: floor block GRATE (see-through), DECK under it where undefined | feet - 1 |
| rail | every core cell face-adjacent to the ring: BARS at feet and feet + 1 (2 high: the core is a drop of 11-22) | feet, feet + 1 |
| doors | four openings in each ring's outer wall: N, E, S, W (the spokes overlap the wall, 4 wide: x or z 28..31) | per deck |

* **Lung** (deck 1): the model hangs in the core between -12 and -5 (`fp` [25, -12, 25, 34, -5, 34]); its six throne
  sockets stand on the deck-1 ring against the outer wall at bearings 30 + 60k (the 90 and 270 thrones flank the S and N
  doors, beside the spokes' 4-wide mouths), each facing the core; throne 0 is the anchor (chair). Two vine bays (3 x 3, flesh-knot ceiling at -8) open off the ring at bearings
  225 and 45; the vines hang at -9 over their stands.
* **Inmost Heart** (deck 2): the model fills the core from -31 to -22 (`fp` [26, -31, 26, 33, -22, 33], `hub`
  [30, -27, 30]); the console anchor (cube) stands on the deck-2 ring at (35, -25, 29), facing west into the core, its
  stand (36, -25, 29): within 7 m of the heart's centre. Its bulk drops into deck 3's section; deck 3's landing looks up
  into it.
* **Palate gut** (deck 3): the core's floor inside the rail (unreachable by design, rendered `?` in the plans) is the gut
  bed; the client draws the coiled gut there. The Palate folds (1/2/3) are chairs on the deck-3 ring at bearings 90, 180,
  0, backs to the rail, facing out.
* **The Spine** (Throatway trunk) runs down inside the core at bearing 315 (north-east): a dock cell replaces the rail
  at the core-edge cell nearest that bearing on decks 2 and 3 (`common.column_station`): its rail removed, a DECK floor
  under it, rails added on its core-side neighbours, the stand = the face-adjacent ring cell. Deck 1's Spine station is
  the Fold station in the Intake Hall (4.4); the tube runs from there along the Intake Hall's ceiling and the east
  spoke into the core at 315.
* **Ganglion trunk** runs in the core at bearing 225; the relay niches are 2-cell niches in the ring's outer wall at
  bearings 315 (deck 1), 225 (deck 2), 135 (deck 3) (`common.ganglion_niche`: anchor (stool) just outside the ring,
  stand the ring cell beside it).
* **Mains in the column**: the line shaft (Mill Hall -> core at bearing 45), the sap main (Galley Hall -> core at 180),
  the water main (Well Hall -> core at 160), the heat main (Coil Hall -> the Heart), the conduit trunk (Coil Hall -> core
  at 20): client-drawn polylines (13.5) inside the core's void along its wall, never across a landing's walkway.

### 3.2 The stair towers (two runs between every pair of decks)

A **switchback** (`Hive2.switchback`, prototype `gen2.py`) from feet `yt` down `n_a + n_b`:

```
flight A: 3 wide (x0..x0+2), steps b = 0..n_a-1 along +z (sign +1), stairs at yt-1-b facing NORTH (the way up)
mid landing: b = n_a..n_a+2, 7 wide (x0..x0+6), feet yt-n_a
flight B: 3 wide (x0+4..x0+6), steps j = 0..n_b-1 at b = n_a-1-j, stairs at yt-n_a-1-j facing SOUTH
top landing: b = -3..-1 at x0..x0+2 (feet yt);  bottom landing: b = bb-2..bb at x0+4..x0+6 (feet yt-n_a-n_b),
             bb = n_a-1-n_b;  exits: top at b = -4 (x0..x0+2), bottom at b = bb-3 (x0+4..x0+6)
air: 4 high over every step and landing (3 is the minimum: 2.75 headroom over the lower cell of every step)
lining: one carve_spans volume (the wall between the flights is one shared lining column); a DECK under every tread
```

| tower | deck 1 -> 2 | deck 2 -> 3 | where it meets the decks |
|---|---|---|---|
| **West Tower** ("the column's stair") | `switchback(x0=13, z0=37, yt=-14, 6, 5)` | `switchback(13, 37, -25, 6, 5)`, stacked under it | deck 1: top landing (13..15, 34..36) from the west strip (13..19, 32..35); deck 2: the first flight's bottom landing (17..19, 35..37) and the second's top landing (13..15, 34..36) joined by a doorway at x 16, z 35..36, both opening north into the tower corridor (13..19, 31..34) -> west spoke; deck 3: bottom landing (17..19, 35..37) -> corridor (17..19, 31..34) -> west spoke |
| **South-East Tower** | `switchback(58, 51, -14, 6, 5)` | `switchback(58, 51, -25, 6, 5)` | deck 1: top landing (58..60, 48..50) from the Hub/Lavage link (57..60, 44..48); deck 2: landings joined at x 61, z 49..50 -> corridor (56..64, 44..48) -> (50..56, 44..47) -> the ring; deck 3: bottom landing (62..64, 49..51) -> corridor (50..64, 44..48) -> the ring |

Both towers stay clear of the Long Throat ring (the West Tower's farthest cell is r 25.5 < 26; the South-East Tower's
nearest r 32.1 > 30.5), measured on the prototype. The surface joins deck 1 by:

* **The Maw's ramp, turned** (`ramp2`): six steps south under the unchanged hood (x 53..55, z 30..35, stairs at y 0..-5
  facing NORTH, exactly v1's first six steps so `maw_hood` fits), a landing (x 53..55, z 36..38, feet -5), nine steps
  west (x 52..44, z 36..38, stairs at -6..-14 facing EAST), a walled foot landing (x 42..43, z 36..38) on deck 1, then the
  vestibule. Portal `ramp`: top (54, 1, 30), bottom (43, -14, 37).
* **The Masks' Stair**: `switchback(38, 7, 1, 8, 7)` from the courtyard (top landing x 38..40, z 4..6, feet 1) to deck 1
  (bottom landing x 42..44, z 5..7, feet -14) and the Atelier's door (x 45..46, z 5..7). Its above-ground part is
  enclosed in a bone **hut** (x 36..42, z 3..15, walls 5 high, carapace roof at 6, doorway in the west wall at z 4..6,
  y 1..4): every exposed top is two or more above the courtyard.

### 3.3 Decks 2 and 3: spokes, the Long Throat ring, sectors

* **Spokes** (4 wide, 5 high, ribbed every 3): N `box(28, 2, 31, 23)`, S `box(28, 36, 31, 57)`, E `box(36, 28, 57, 31)`,
  W `box(2, 28, 23, 31)` at the deck's feet. They are the Long Throats proper: Vigil pairs, the wing stations, the deck's
  traffic.
* **The ring** (`annulus(30, 30, 26, 30)`): a barrel vault 5 high at its walls and 7 on its centre line, ribbed every
  1/16 turn, flesh patches 50/1024. It crosses every spoke (loops everywhere: no dead ends on the trunk), and it is the
  deck's patrol loop.
* **Sectors**: the four sector halls lie beyond the ring (r > 31) on the spokes' axes; the four inner quadrants (r 9..25,
  between spokes) hold the towers, the Mill Hall, the gut annex, the deck quarters, the Cognition Vault's approach.
* Deck 1 has spokes but no ring: its land-cover limit keeps its tall halls under the core, so its circulation runs through
  the halls (section 4.11).

---------------------------------------------------------------------------------------------------------------------

## 4. Deck 1 - The Fold (feet -14)

Every room below is a `carve_spans` volume with its exact primitive (prototype `deck1.py`); `box(x0, z0, x1, z1, y0,
y1)` interiors are inclusive; `vault(..., h_side, h_mid, axis)` = barrel vault along axis (interior top y0 + h_side - 1 at
the walls, y0 + h_mid - 1 on the centre line); `dome(cx, cz, r, y0, h_wall, h_dome)`.

### 4.1 The Breath Hall (the column's deck-1 landing)

Spokes: `spoke1_n box(28, 17, 31, 23, -14, -9)` to the Flight Works; `spoke1_e box(36, 28, 41, 31)` to the Intake Hall
and vestibule; `spoke1_s box(28, 36, 31, 43)` to the Paddock; `spoke1_w box(9, 28, 23, 31)` to the Bell-Well (the
Catacomb's middle). The Lung (3.1), two vine bays, the Ganglion relay (bearing 315), a Consoler alcove beside the Lung's
ring (bearing 135, 6.2), Vigils in the west and south spokes' walls.

### 4.2 The Flight Works (under the pad)

`dome(28.5, 12.5, 8, -14, 6, 3)` (top -6 at the centre), ribs every 1/16 turn, flesh 40. The spire's foot is a socket at
(28, -14, 12); its lined shaft `box(27, 11, 29, 13, -5, -1)` rises to the pad's deck at y 0 (no opening to the sky).
**Spark Gallery**: pedestals (sockets; pedestal 0 = the anchor, stool) at (26, 10) E, (30, 10) W, (26, 14) E, (30, 14) W;
stand (28, -14, 17); `fp` [25, -14, 9, 31, -1, 15]; a second Spark Gallery (large transport) on the outer square (24, 12)
E, (32, 12) W, (28, 8) S, (28, 16) N, stand (25, -14, 15).

### 4.3 The Atelier of Faces and the Vault Hall (under the quarters)

* `atelier = vault(46, 2, 58, 20, -14, 8, 9, axis="z")`, rib 4, flesh 120; door from the Masks' Stair `box(45, 5, 46, 7,
  -14, -11)` (a seal-door at x 45, 9.2).
* **The Vault Hall** is a mezzanine: DECK slab at -9 over x 54..58, z 2..12 (feet -8), a 2-high rail along x 54; its stair
  a walled run down the east wall: `run([[(x, 13 + i) for x in 56..58] for i in 0..5], yt=-8, NORTH, carve=False)`,
  solid bone under every step, a bone wall at x 55 from -14 to -6 beside it. Vaults (chests, facing W) on its east wall
  at (58, -8, z), z = 3..10 (small, 8) or 3..12 (medium, large: 10); the deck-1 gullet at its north end (58, -8, 2), its
  goods dock (57, -8, 2) (where capsules from every deck's gullet unload).
* Under the mezzanine (5 high): the **Lexicon Well** chair at (56, -14, 10) facing W under the chute (`chute` [56, -9, 10],
  client-drawn through the slab), stand (54, -14, 10); **Mimic Glass** booths at (55, -14, z) facing E for z = 3, 5, 7
  (count 0-3), a GLASS pane at (56, -14..-12, z), the Mask's seat cell (57, -14, z) behind it (`mask_seat`).
* Along the west wall: Memory Loom chair(s) at (47, -14, 5) and (47, -14, 8) facing E (stands x 48), Echo Cistern carpet
  (47, -14, 12) E, Skin Vat cube (47, -14, 16) E (`fp` [46, -14, 15, 48, -11, 17]; moved here from the surface quarters).
* Display stands (the study gallery; v1's room rule: 3x3 clear at body height, three clear over the plate): (51, -14, z)
  for z = 4, 8, 12, 16 and in the Intake Hall at (42, -14, 24), (42, -14, 28) - counts 2/3/4 (+2 archive) fill them in
  that order.

### 4.4 The Intake Hall, the Fold station and the Lavage lane

* `intake = vault(40, 22, 56, 33, -14, 9, 10, axis="x")`; the Surface Lock's shaft `box(54, 23, 55, 24, -6, -1)` drops into
  its north-east corner (the courtyard deck at y 0 stays solid over it; the Surface Lock station stands on it at
  (54, 1, 24)).
* **The Fold station**: throatway dock (carpet) at (54, -14, 24) facing W, stand (53, -14, 24), `fp` [54, -14, 23, 55,
  -11, 24]: the deck-1 Spine station.
* **The Lavage Colonnade** (the Intake Lane): `lavage_lane = vault(58, 24, 62, 45, -14, 6, 7, axis="z")` (skirt band),
  joined to the Intake Hall by `box(57, 24, 58, 26)`; the moving floor is x 60; rib pillars (bone, y -14..-9) at x 59 and
  61 for z = 28, 30, ..., 42 (8 arches); walkways x 58 and 62. Anchor (carpet) (60, -14, 25) facing S, stand (58, -14, 25),
  `path` = [(60, -14, z) for z in 25..44], `fp` [59, -14, 26, 61, -9, 44]. A second, short colonnade (large) at the south
  gallery's head: path (4, -14, 37..45), pillars at x 3 and 5 for z 38..44 even.

### 4.5 The vestibule and the ramp's foot

`vestibule = box(36, 32, 41, 41, -14, -8)`; `ramp_foot = box(42, 36, 43, 38, -14, -11)` (walled: its seal-door at x 42 is
not beside the ramp's last step - 9.3, rule D2). The vestibule joins the Intake Hall (z 32-33), the east spoke (x 36),
the Hub (`box(46, 40, 50, 44)`) and holds the first Vigil (niche at (35, -14, 39) facing E).

### 4.6 The Intake Hub and the Tally's count-room

* `hub = dome(48.5, 50.5, 8, -14, 6, 4)` (top -5); links: vestibule `box(46, 40, 50, 44)`, Lavage lane `box(56, 45, 60,
  47)`.
* **Grading Carousel**: the wheel's plinth = sockets on every cell with centre within 3.5 of (48.5, 50.5); the hub axle
  (anchor, cube) at (48, -14, 50) facing N; stand (48, -14, 45); six cradle-plate positions `sc` at r 2.6 every 60 deg
  (the wheel turns them: `wheel` [48.5, -14, 50.5, 3.5]); `fp` [44, -14, 46, 52, -6, 54].
* **Out-gates** (`gates`, cells at r 6.2 on the rim): ward 180 (west, toward the vestibule and the Catacomb), quiet 225,
  atelier 270 (north, to the vestibule -> Intake -> Atelier), rest 315, works 45, blood 135. In medium/large the blood
  (135) and works (45) gates are Throatway docks cut into the rim (`spots.hub_dock`: anchor at r 8.4, stand at r 6.6).
* **Tally Spindle**: `tally_room = box(46, 58, 50, 62, -14, -6)` (a high niche south of the hub, flesh 200); anchor (cube)
  (48, -14, 61) facing N, stand (48, -14, 59), `fp` [47, -14, 60, 49, -7, 62].
* A Consoler alcove `box(54, 43, 55, 44)` (bench (55, -14, 43) W, stand (54, -14, 44)).

### 4.7 The Paddock and its light-shaft

`paddock = dome(30.0, 50.0, 8, -14, 6, 4)`; the light-shaft `box(29, 49, 30, 50, -5, -1)` up to a 2x2 GRATE set into the
courtyard deck at (29..30, 0, 49..50) (walkable; snow lies on the grate, never in the shaft). **The window**: GLASS at x
38..40, z 48..52, y -12..-10 through the walls between the Paddock and the Hub, framed in bone. **Drover's Ring**: the
track = cells with centre r 3.5..4.5 round (30, 50) (`path`); a ring of bars (1 high) at r 5.5..6.5 except x 29..30
(two gates, N and S); the console (cube anchor) (30, -14, 43) facing S, stand (30, -14, 42); `hub` [30, -7, 50] (the
hanging shoulder socket under the shaft); `fp` [26, -9, 46, 33, -6, 53] (the arms sweep above head height).

### 4.8 The Catacomb: the Shelf Wards and the Bell-Well

* Galleries: `shelf_n = vault(-1, 0, 9, 24, -14, 8, 9, axis="z")`, `shelf_s = vault(-1, 36, 9, 60, ...)` (small builds the
  south gallery only); the Bell-Well `union(dome(4.5, 30, 6, -14, 9, 0), box(-1, 24, 9, 36, -14, -6))` joins their
  heads (the box makes every catwalk strip meet the well).
* **Tiers**: niches 1 wide, 2 high, 2 deep, cut into both walls (west x -3..-2, east x 10..11) at z = 6, 8, ..., 24
  (north) and 36, 38, ..., 54 (south), at three levels: feet -14, -11, -8 (large: 3 levels; small/medium: 2). Each
  shelfward device = one wall's row of 10 niches at one level: anchor = the 5th niche's inner cell (carpet), `sc` = the
  10 inner cells (x -2 or 10) facing the aisle, stand = the catwalk/floor cell in front of the 5th niche, `fp` = the 20
  niche cells. Tier slots: north 2 walls x levels + south 2 x levels; built in order south-west, south-east, north-west,
  north-east per level (count 2/4/6 (+2 transport in medium/large); small transport 2).
* **Catwalks**: DECK slabs at -12 (tier 2) and -9 (tier 3) over x -1..1 and 7..9 for the gallery's whole length; the
  walkway is x -1..0 and 8..9 (2 wide); x 1 and x 7 carry the rail (bars at the catwalk's feet level: 1 high at tier 2,
  2 high at tier 3). Under the tier-2 slab the floor strips are 2 high (walkable). **Bridges** across the far ends
  (z 0..1 north, 59..60 south) at each level; the bridge's open edge is railed except where the aisle run arrives.
* **Runs**: floor -> tier 2: `run([[(x, z) for x in 3..5] for z in (2, 3, 4)], yt=-11, NORTH, carve=False)` (north) and
  the mirror at z 58, 57, 56 facing SOUTH; tier 2 -> tier 3 (large): the same on the west strip (x -1..0) with yt -8,
  the tier-3 slab left off those cells and the next one (headroom 2.75 over the run's foot), a 2-high rail at x 1.
* **The Bell-Well**: balconies at -12 (tier 2) and -9 (tier 3) over every well cell farther than 2.6 from (4.5, 30.0); a
  2-high rail on cells 1.6..2.6; the 5x5 middle open for the peal. Deck 1's rails step (after the west wing's carve)
  rails every balcony edge that meets open air with no floor under it - over the galleries' aisles (z 23 and 37, x 2..6),
  the dome's rim and the west corridor's mouth (x -2), the west spoke's mouth (x 10) - 1 high at tier 2, 2 high at tier 3.
  The aisle runs' middle step (2 above the aisle) has 1-high rails on both sides (x 2 and 6), and tier 3's edge over the
  tier-2 run's foot (x -1..0, z 5 / 55) a 1-high rail (D7). **Calling Carillon**: the score-drum console (cube) on
  the well floor (4, -14, 30) facing N, stand (4, -14, 32), `peal` [4.5, -8, 30.0], `fp` [3, -10, 29, 5, -7, 31].
* **Lull Censers**: chain-pull consoles (cube) on the floor at (2, -14, 46) (south) and (2, -14, 22) (north), stands at
  x 3; the censer hangs over the aisle (`hang` [4, -8, 50] / [4, -8, 14]); a third over the deep pens (-11, -14, 37) W
  (`hang` [-16, -11, 34]).
* Consoler alcoves at the gallery heads in the west spoke: `box(14, 26, 15, 27)` (bench (14, -14, 26) S, stand
  (14, -14, 28)) and `box(21, 32, 22, 33)` (bench (21, -14, 33) N, stand (21, -14, 31)).
* A Throatway dock (transport) at the well's west wall (-2, -14, 33) E; a Ganglion knot (choir large) in the south
  gallery's east wall at (10, -14, 57) W.

### 4.9 The west wing: Transport Racks and deep pens (low: 6 high, beyond the skirt)

* `corr1_racks = box(wx, 27, -2, 31, -14, -10)` from the Bell-Well's west side (wx = -14; small -8); links north
  `box(wx, 24, wx + 2, 28)` and south `box(wx, 30, wx + 2, 34)`.
* `racks = box(-26, 8, -9, 23, -14, -9)` (small `box(-18, 8, -5, 23)`): v1's rack recipe (`hive_gen.py:568-595`) moved by
  (dx, dz) = (-30, -33) (small -22): rows A/B/C, three tiers of carpets in a bone lattice, the CONDUIT bar in the floor
  under each pod's foot; rack B's backing wall is left open where the north link enters (rule D5).
* `pens_d1 = box(-23, 33, -10, 39, -14, -11)` (small `box(-16, 33, -5, 39)`): v1's `under_pens` moved by (-46, -16)
  (small -38): pens of 3x3 cells, bars three high, locked seal-doors facing N (2/3/3).

### 4.10 The Keepers' Hall and the west strip

`keepers_hall = box(13, 3, 20, 21, -14, -10)` (flesh 140) with 12 rest niches (carpets) at x 13 (facing E) and x 20
(facing W), z = 4, 7, ..., 19; `keepers_link = box(15, 21, 18, 28, -14, -11)` to the west spoke. The west strip
`box(13, 32, 19, 35, -14, -10)` leads from the west spoke to the West Tower's top (its seal-door row at z 33).

### 4.11 Deck 1's circulation (no ring)

Loops: column -> E spoke -> Intake Hall -> Lavage lane -> Hub -> vestibule -> column; column -> S spoke -> Paddock (its
door to the Hub is the window: glass, not a way) -> S spoke; column -> W spoke -> Bell-Well -> galleries (both ends
reachable: the well and the far-end bridges) -> catwalks -> well; W spoke -> Keepers' Hall; W spoke -> west strip ->
West Tower; Hub -> South-East Tower. The Long Throat I (Vigil pairs, the stations) is the W spoke + E spoke + the
Intake/Lavage line.

---------------------------------------------------------------------------------------------------------------------

## 5. Deck 2 - The Sanguine Works (feet -25)

Skeleton: spokes, the ring, the Inmost Heart's console on the landing (3.1), the Spine station (bearing 315), the Ganglion
relay (bearing 225), the West Tower's two landings and corridor (`tower_w_d2 box(13, 31, 19, 34)`), the South-East
Tower's corridor (`tower_se_d2 box(56, 44, 64, 48)` + `box(50, 44, 56, 47)` to the ring). Prototype `deck2.py`.

### 5.1 The Sanguine Hall (east sector) and its side halls

* `sanguine = vault(62, 8, 77, z1, -25, 9, 10, axis="z")`, rib 3, flesh 90; `z1 = 11 + 3*n + 3` with `n = max(cap(frame),
  (4*cap(orrery) + 2) // 3)`: large 50, medium 44, small 32. Joined to the east spoke by `box(57, 28, 62, 31)`.
* **The belt** runs along x 74 from z 10 to z1 - 2 flowing SOUTH into **the deck-2 gullet** (74, -25, z1 - 1) (goods dock
  (74, -25, z1)). **Harvest Frames** (v1's frame, turned): carpets at (75, -25, z), z = 11, 14, 17, ... facing WEST over
  the belt, stands (76, -25, z) in the Keepers' lane (x 76..77, open at both ends round the belt's ends); feed pipes
  (CONDUIT, y -25..-23) at x 75 between frames; `fp` [75, -24, z, 75, -22, z] (the gland over her).
* **The orrery catwalk**: DECK slab at -21 over x 62..66 for the hall's length (feet -20), a 2-high rail along x 66;
  end bridges (slab at -21 over x 67..70, z z0..z0+1 and z1-1..z1, 2-high rails at x 71); two 5-step runs up to it
  (`run(x 67..69, z0+2..z0+6, yt=-20, NORTH)` and the mirror at the south end), 1-high rails on their open side at x 70
  and, under the slab's edge, a 1-high rail at (66, -23, z0+5) / (66, -23, z1-5): the only 2-high opening on the west
  side, beside the step 2 above the floor (D7).
  **Haem Orreries** under it: couch-back socket (63, -25, z) + anchor carpet (64, -25, z) facing EAST, stand (65, -25, z),
  `fp` [62, -24, z-1, 65, -22, z+1] (the three rings), z = 12, 16, 20, ... (the catwalk is the overlook: the rings turn
  under the walkers' feet).
* **The Mill Gallery** (medium/large) behind the lane: `vault(79, 12, 86, 25, -25, 5, 6, axis="z")`, door `box(77, 17, 79,
  19)`; **Clot Spinnerets** (carpets) at (80, z) facing E for z = 13, 16, 19, 22 and (85, z) facing W for z = 14, 17,
  stands one cell into the aisle, `fp` [x, -24, z-1, x, -22, z+1] (the spindles either side). Small: two spinnerets
  against the hall's north wall at (64/67, -25, 11) facing S.
* **The Lower Ward** (medium/large): `vault(79, 28, 86, 44, -25, 5, 6, axis="z")`, door `box(77, 33, 79, 35)`; **Ichor
  Bellows** beds head to head across the aisle x 82..83: heads (carpet anchors) at (81, z) facing W and (84, z) facing
  E for z = 29, 31, ..., 43, foot cells x 80 / 85 over a CONDUIT bar in the floor (nobody walks through a bed), stands
  (x, -25, z+1) between beds. Small: beds along the hall's south end (63..69, -25, z1-1) facing S.
* **The Mending Hall** (the aliens' rest, drinking ichor): `box(64, -4, 77, 5, -25, -21)`, door `box(68, 5, 71, 8)`;
  10 rest niches at x = 65, 68, ..., 77 on z -3 (facing S) and z 4 (facing N): the deck-2 quarters.
* A Ganglion knot (large / choir) in the hall's west wall (61, -25, 18) E; a Throatway dock (transport) at (61, -25, 36) E.

### 5.2 The Recovery Wing (south sector)

* `recovery = vault(6, 62, x1, z1, -25, 7, 8, axis="x")` with `x1 = 10 + 14*o + (0 if o == 3 else 6)`, `o = cap(orchard)`:
  large 52, medium 44, small 30; `z1` 76 (small 72); joined to the south spoke by `box(28, 57, 31, 62)`.
* **Replenishment Orchards**: trunks (sockets) at (16/30/44, -25, 69) (small z 67); six couches at r 2.6 round the trunk
  at bearings 30 + 60k, each facing the trunk (couch 0 = the anchor, chair; the rest sockets); stand (cx + 4, -25, z);
  `fp` [cx-3, -25, z-3, cx+3, -21, z+3].
* **The Mending Row**: arbour alcoves `box(a-1, 77, a+2, 79)` cut into the south wall at a = 10, 22, 36, 48 (as many as
  fit in the wing); the patient's board: head (carpet anchor) (a, -25, 79) facing N, foot over a CONDUIT bar at
  (a, 78); the healer's slot (a+1, -25, 78) facing W; stand (a+1, -25, 77); `fp` [a-1, -25, 77, a+1, -22, 79] (the
  arch of finger-bones). Small: the boards inside the wing at z 72/71.
* **Hush Cradles** (v1's recipe at this deck): anchors (chain) at (x, -20, 63) under a bone stalk (x, -19, 63) from the
  ceiling, stands under them at (x, -25, 63), x = 9, 13, 40, 44, 48 in order.
* The wing station (medium/large): a dock `niche` at (24, -25, 61) facing S (stand (24, -25, 62)); a Consoler alcove
  `box(8, 60, 9, 61)` (bench (8, -25, 60) S, stand (8, -25, 62)).

### 5.3 The Warm Gallery and the Root Hall (west sector)

* `warm_gallery = vault(-16, 21, -2, 38, -25, 7, 8, axis="x")`, flesh 110, joined to the west spoke by `box(-2, 28, 2,
  31)`; its floor veined with RESIN where (x + z) % 5 == 0 (ember light 3; a DECK under each). **Fever Thorns**: trunk
  sockets beside chairs: trees at (-12, 24), (-6, 24), (-12, 35), (-6, 35), (-9, 29), (-15, 29) (cap order); the trunk at
  z-1 (northern trees, z < 30) or z+1; the chair (anchor) faces away from the trunk; stand (x+1, -25, z); `fp` the canopy
  [x-2, -22, ..., x+2, -19, ...].
* **The Root Hall**: large `dome(-24.5, 29.5, 7, -25, 6, 2)`, medium `dome(-21, 29.5, 5.5, ...)`, door `box(-18, 27, -16,
  32)`; **Root Bloom** trough-beds: heads at (bx, 26) and (bx, 33) facing E (bx = int(cx) - 3) and (bx+3, 25) N /
  (bx+3, 34) S, feet over CONDUIT bars, stands one cell east; **two growth alcoves** `box(gx-1, ..., gx+1, ...)` branching
  north and south from the dome (13.3). Small: no dome - two beds at the gallery's far end (-14, -25, 24/35).

### 5.4 The Choir Crown (north sector)

* Large/medium: `choir_crown = union(dome(30, -8.5, 11, -25, 7, 3), box(18, -16, 41, -5, -25, -19))`; small:
  `union(dome(30, -5, 8, ...), box(21, -12, 38, -2, ...))`; joined to the north spoke by `box(28, -4, 31, 3)` with the
  **Crown's seal-door** across it at z -3 (small: just outside the box).
* **The organ facade**: alcoves cut one cell into the north wall (z = box.z0 - 1: -17; small -13) at x = 21, 24, ..., 39
  (within the box; cap 3/6/7); a CONDUIT pipe column behind each alcove (z - 1, y -25..-17) between bone; Choir Organ
  carpets in the alcoves facing S, stands one cell south.
* **The Cantor's dais** (nexus) at (30, -25, -8) facing N (small -5), stand one south; four bone pillars at (27/33,
  nz -/+ 3) to the ceiling.
* **The Cognition Vault**: `dome(11, -9, 5.5, -25, 5, 2)`, door `box(15, -10, box.x0, -8)`; six **Reckoning Lattice**
  thrones at r 3.1 every 60 deg facing the centre (throne at bearing 180 = the anchor, chair; others sockets); a socket at
  the centre (10, -25, -10) under the glyph sphere (`fp` [8, -23, -12, 13, -21, -7]); stand (6, -25, -9).
* **Murmur Conduit** alcoves `box(mx, z, mx+2, z+1)` off the east end (mx = box.x1 + 1; z = box.z0 + 4, +9, +0): the cowl
  seat (stool) at (mx+2, -25, z) facing W, stand (mx, -25, z).

### 5.5 Inner quadrants and diagonals (deck 2)

NE: the Mending Hall's approach; SW: the West Tower; SE: the South-East Tower's corridor; NW: the Cognition Vault's
approach. Growth alcoves: the Root Hall's two (5.3). Vigil pairs on the spokes (12.1).

---------------------------------------------------------------------------------------------------------------------

## 6. Deck 3 - The Engine Deck (feet -36)

Skeleton as deck 2 (spokes, ring, Spine station at 315, Ganglion relay at 135, the towers' feet: `tower_w_d3 box(17, 31,
19, 34)`, `tower_se_d3 box(50, 44, 64, 48)`). Prototype `deck3.py`.

### 6.1 The column's foot and the gut annex

Palate folds on the ring (3.1). `gut_annex = box(37, 37, 46, 46, -36, -30)` (flesh 260), door `box(33, 33, 38, 38)` off
the landing's south-east: two Nutrient Vines hang from flesh knots (40, -29, 40) and (44, -29, 44) (anchors at -30,
stands under them); the food chute from the Vault Hall ends here (13.5).

### 6.2 The Coil Hall (east sector)

* Medium/large: `coil_hall = vault(62, 4, 85, 43, -36, 9, 10, axis="z")`; small `vault(62, 15, 77, 36, ...)`; joined to the
  east spoke by `box(57, 28, 62, 31)`.
* **Galvanic Strings**: string slots (x, z_start, facing) = (84, 6, W), (63, 6, E), (84, 25, W), (63, 25, E) (small
  (76, 17, W), (63, 17, E)); eight stools at (x, z_start + 2k) facing the hall (seat 0 = anchor, the rest sockets), the
  brine troughs in front (client), the voltaic pile a socket at (x, -36, z_start + 17); stand (x + 2*dx, -36, z_start + 8);
  `fp` [min(x, x+dx), -36, z_start-1, max(x, x+dx), -34, z_start+15].
* **Lumen Dynamos** (v1's wheel): axles (cube anchors) at (73, -33, 13) and (73, -33, 33) (small (69, -33, 26)); walkers
  (x-1..x+1, -36, z); stand (x, -36, z-4); the wheel's 7x7x7 volume reserved (`fp`).
* A Throatway dock at (61, -36, 34) E (large); a Ganglion knot in the north wall (73, -36, z0-1) S (choir large).

### 6.3 The Loom Hall, the Atelier of Hands, the Wrights' Studio (north sector)

* `loom_hall = vault(8, z0, x1, -5, -36, 8, 9, axis="x")`, z0 = -20 (small -16), x1 = max(loom x) + 5 (looms at x = 13,
  16, 19, 22, 25, 34, 37, 40, 43, 46 up to cap 5/8/10 -> x1 30 / 45 / 51); joined to the north spoke by `box(28, -5, 31,
  2)`. **The wall of pipes** at z0 (CONDUIT on even x, bone on odd, 7 high); desks = CONDUIT bars (axis x) at
  (x, -36, z0+1); **Labor Loom** stools at (x, -36, z0+2) facing NORTH (toward the desk), stands (x, -36, z0+3) (v1's
  recipe turned to face north).
* **The parts belt** along z -12 from x1 - 7 flowing WEST into **the deck-3 gullet** (9, -36, -12), dock (8, -36, -12).
* **The Atelier of Hands**: `box(ax0, -16, ax0+4, -10, -36, -32)` with ax0 = x1 + 2, door `box(ax0-1, -9, ax0, -7)`; a wall
  of dark GLASS at x ax0-1, z -16..-11, y -35..-33 on a bone sill: she sees the looms, the loom workers see her;
  **Mirror Hands** bench (stool) (ax0+1, -36, -13) facing W, stand (ax0+2, -36, -11).
* **The Wrights' Studio** (medium/large): `box(0, -18, 6, -8, -36, -31)`, door `box(6, -11, 8, -9)`; the pale resin slab
  (RESIN at x 1..3, z -18, y -36..-34); the **Mind's-Eye Lathe** chair (2, -36, -15) facing N toward the slab, stand
  (3, -36, -14); crown racks = sockets at (6, -36, z), z = -17, -15, -13, -11.

### 6.4 The Galley Hall and the Well Hall (west sector)

* `galley_hall = vault(gx0, 6, -3, z1, -36, 8, 9, axis="x")`: gx0 -24 (small -17), z1 21 (one hull) or 27 (large: two
  hulls); joined to the west spoke by `box(-3, 28, 2, 31)` and to the Well Hall by `box(-8, 21, -5, 33)`. **The Galley**:
  per hull (keel z = 13, 23): the keel = sockets x kx0..kx1 (-21..-10; small -15..-6) on z; benches (stools) at
  x = -20, -18, -16, -14 (small -14..-8) on z-2 and z+2, all facing WEST (aft); bench 0 = anchor; stand
  (bxs[-1] + 2, -36, z-3); `drum` [kx0-1, -34, z]; `fp` [kx0-1, -36, z-2, kx1+1, -33, z+2].
* `well_hall = vault(gx0, 34, -3, 34 + 6*cap(yoke) + 3, -36, 8, 9, axis="x")`; doors `box(-3, 40, 6, 43)`,
  `box(6, 37, 9, 43)` to the ring. **Twin Yokes** at z = 38, 44, 50 (cap order): the skull pivot (cube anchor)
  (px, -36, z) facing N with px = -14 (small -10); the beam's sweep (px-5..px+5, except px) filled with sockets (a
  trough nobody stands in); the two women's cells `sc` (px-6, z) facing E and (px+6, z) facing W; stand (px, -36, z-2);
  the cisterns of bladders along the walls (`tanks`, 13.4).
* A Ganglion knot in the Galley Hall's north wall (-10, -36, 5) S (large).

### 6.5 The Night Ward and the Deep Rock (south sector)

* `night_ward = vault(6, 62, 27, zr, -36, 7, 8, axis="x")`, zr 80 / 74 / 68 by cap(somnarium) (> 4 / > 2 / else);
  `deep_rock = vault(33, 62, 54, zc, ...)`, zc 80 (cap(cocoon) > 4) else 70; joined by `box(26, 64, 34, 67)` and to the
  south spoke by `box(28, 57, 31, 62)`.
* **Somnarium** rows at (9, 65), (18, 65), (9, 71), (18, 71), (9, 77), (18, 77): four beds at x0 + 2k (heads at z, the
  anchor = bed 0's head, carpet; feet over CONDUIT bars at z+1), stand (x0+1, -36, z-1), `fp` the canopy [x0, -36, z,
  x0+6, -33, z+1].
* **Lithic Cocoons** (v1's recipe): carpets on a RESIN root (y -37, DECK under) at (37/42/47/52, 66), (37/42/47, 74),
  facing N, stands one north.

### 6.6 Inner quadrants (deck 3)

NE: **the Mill Hall** `box(36, 12, 47, 24, -36, -30)`, door `box(33, 21, 37, 25)` to the landing: **the Endless Stair**'s
drum = sockets x 39..45, z 17..18 (a second drum z 21..22 in labour hives), the six climbers' cells (39..44, -36, 16)
facing S (`sc`), the axle end (cube anchor) (45, -36, 17) facing W, stand (42, -36, 14) (second (42, -36, 20)); `shaft`
polyline (38, -34, 18) -> (35, -34, 18) -> the column (the line shaft). NW: **the deck-3 quarters** `box(12, 12, 22, 21,
-36, -32)` (8 rest niches at x 13..19 odd, z 12 facing S / z 21 facing N), door `box(22, 15, 28, 18)` to the north spoke.
SE: the gut annex. SW: the West Tower.

---------------------------------------------------------------------------------------------------------------------

## 7. The surface (essentially unchanged)

v1's `outer_wall`, `pad`, `surface_pens`, `vine_gantry`, `maw_hood`, `maw` run unchanged (inherited from the frozen
`hive_gen._Hive`, writing through the dense adapters, 14.2). Changes, all tested by the same walk proofs:

| change | cells | why |
|---|---|---|
| the quarters without the Skin Vat | v1's `quarters` minus the `skinvat` device (rest niches as v1, 30 slots) | the vat moves to the Atelier of Faces |
| the Masks' Stair hut | x 36..42, z 3..15, walls 5 high, roof at 6, doorway x 36..37, z 4..6 | the second way down (3.2) |
| the Surface Lock station | Throatway dock (carpet) (54, 1, 24) facing S over the lined shaft | the Maw hands newcomers to the Spine |
| the light-shaft grate | GRATE at (29..30, 0, 49..50) | the Paddock's daylight |
| Vigils | free-standing glass at (27, 1, 3) (inside the gate) and (35, 1, 12) (the pad's east side) | the gate's and the pad's watch |
| patrol | v1's PATROL with (42, 1, 14) moved to (43, 1, 14) (the hut) | the hut stands there |
| the ramp | first six steps identical to v1 under the hood, then turned (3.2) | the hood fits unchanged |

---------------------------------------------------------------------------------------------------------------------

## 8. Device placement

### 8.1 Rules every placement keeps

* **The spec v2** (`_dev`, prototype `gen2.py`): `{"id": "kind:n", "kind", "deck", "a": [x, y, z], "f", "slots", "stand",
  "room", "sc": [[x, y, z, f], ...] (multi-slot or off-anchor bodies), "fp": [x0, y0, z0, x1, y1, z1] (the box the
  browser may draw into - every cell reserved), "path" / "walk" / "wheel" / "hub" / "hang" / "gates" / extras}`. The
  anchor block is `hdev_<kind>` with meta = f; its tile is v1's exact shape (`{"type": "hdev", "kind", "dev", "v": 1,
  "f", "occ": [None] * slots, "pw": 1.0, "st": {}, "cfg": {}}`). `Devices.make` transforms `sc`, `path`, `walk`,
  `wheel`, `hub`, `hang`, `fp`, `gates` exactly as it transforms `a` (points) and `f` (`(f + rot) & 3`); `fp` boxes are
  re-normalised (min/max) after rotation.
* **Sockets**: every non-anchor seat, bed back, pedestal, plate, keel, trough or drum cell is a `hollow_socket` (new
  structural block, shape `stool` 10/16, solid, `furniture="hdev"`, never a hop target, not standable, a wall to
  walkcheck) carrying a tile `{"type": "hpart", "dev": "<hid>:kind:n"}` so a click on it can open the device's panel
  (CONTROLS routes `use_block` on the tag `hollow_socket` to that device). Nobody walks through a held woman's seat.
* **Bed feet**: a lying/reclined kind's foot cell has a CONDUIT bar (axis along the bed) in the floor block under it
  (0.69 high: not standable to nav; walkcheck may support on it, so a foot cell is never the only way between two
  walkable areas - rule D5).
* **Walk-in anchors** (people are put by being walked onto them: carpet shape): frame, cocoon, organ, echo, maw, rest,
  nexus (v1) plus shelfward, lavage, orrery, spinneret, bellows, bloom, arbour, somnarium, throatway, vigil. The v2 test
  adds these to `WALK_IN`; every walk-in anchor and every stand is a reachable standing cell with a way back.
* **Panel reach** (`devices.py:1061`, 7 m to open): every anchor is within 7 m (3D) of its stand. Hanging and overhead
  devices (censer, carillon's peal, drover's hub, the lung, the heart, the spire) have their anchor on the floor or the
  landing (a console) and their model at `hang` / `hub` / `fp`.
* **Counts**: `count(kind, size, doctrine)` (8.3) devices are built; halls are laid out for `cap(kind, size)` slots (the
  largest count any doctrine builds at that size + `GROW` empty slots); unbuilt slots are growth slots (13.3) with their
  structure (sockets, foot bars, alcoves) already in place.

### 8.2 The per-kind table

Shape = the K1 block shape. Coordinates are local (large plan); section numbers give the size variants.

| kind | shape | deck / room | anchor, facing | stand | slot cells `sc` / extras | `fp` / clearance | s / m / l (PLUS m+l) | cap s/m/l |
|---|---|---|---|---|---|---|---|---|
| carousel | cube (axle) | 1 hub | (48,-14,50) N | (48,-14,45) | 6 plates at r 2.6 every 60 deg (turning: `wheel`), plinth sockets r <= 3.5; `gates` 6 rim cells | [44,-14,46,52,-6,54] | 1/1/1 | 1 |
| tally | cube | 1 tally_room | (48,-14,61) N | (48,-14,59) | 0 slots | [47,-14,60,49,-7,62] | 1/1/1 | 1 |
| shelfward | carpet | 1 shelf_n/s | 5th niche's inner cell, facing the aisle | catwalk/floor cell in front | 10 inner niche cells; `tier`, `wall` | the 20 niche cells | 2/4/6 (transport +2) | 4/8/10 |
| censer | cube (console) | 1 galleries, pens | (2,-14,46) E; (2,-14,22) E; (-11,-14,37) W | x 3 / x -12 | 0 slots; `hang` over the aisle | 3x3x3 round `hang` | 1/2/2 (harvest, transport +1) | 1/3/3 |
| carillon | cube (drum) | 1 bell_well | (4,-14,30) N | (4,-14,32) | 0 slots; `peal` [4.5,-8,30] | [3,-10,29,5,-7,31] | s named / 1 / 1 | 1 |
| lavage | carpet | 1 lavage_lane (2nd: shelf_s head) | (60,-14,25) S | (58,-14,25) | `path` (60,-14,25..44); pillars x 59/61 | [59,-14,26,61,-9,44] | s named / 1 / 2 | 1/1/2 |
| drover | cube (console) | 1 paddock | (30,-14,43) S | (30,-14,42) | `path` the track r 3.5..4.5; `hub` [30,-7,50]; rail r 5.5..6.5 | [26,-9,46,33,-6,53] | s named / 1 / 1 | 1 |
| consoler | stool (bench) | 1 hub, landing, spoke1_w x2, intake; 2 recovery | bench in a 2x2 alcove | alcove front | 1 slot; the effigy beside her (client) | the alcove | s named(2) / 3 / 4 (harvest +1, choir +2) | 2/5/6 |
| mimic | stool | 1 atelier (under the mezzanine) | (55,-14,3/5/7) E | (54,-14,z) | `mask_seat` (57,-14,z); GLASS pane x 56 | [55,-14,z,57,-12,z] | s named / m named / 2 (archive +1) | 1/2/3 |
| lexicon | chair | 1 atelier | (56,-14,10) W | (54,-14,10) | `chute` [56,-9,10] | [55,-14,10,57,-10,10] | s/m named, l 1 | 1 |
| ignition | stool (pedestal) | 1 flight_works | (26,-14,10) E | (28,-14,17) | 4 pedestals (26,10)E (30,10)W (26,14)E (30,14)W; `spire` | [25,-14,9,31,-1,15] | 1/1/1 (transport l +1: outer square) | 1/1/2 |
| lung | chair (throne) | 1 landing_d1 | throne 0 at bearing 30 | ring cell in front | 6 thrones, bearings 30+60k, facing the core; `hub` [30,-9,30] | [25,-12,25,34,-5,34] | 1/1/1 | 1 |
| orrery | carpet (couch) | 2 sanguine | (64,-25,z) E, z=12,16,.. | (65,-25,z) | couch back socket (63,-25,z) | [62,-24,z-1,65,-22,z+1] under the catwalk | 1/2/3 (harvest +2) | 2/5/6 |
| spinneret | carpet | 2 mill_gallery | (80,-25,13..22 step 3) E; (85,-25,14/17) W | +-1 x | - | [x,-24,z-1,x,-22,z+1] | 1/2/2 (harvest +1) | 2/4/4 |
| thorn | chair | 2 warm_gallery | tree cells (-12,24) (-6,24) (-12,35) (-6,35) (-9,29) (-15,29), facing away from the trunk | (x+1,-25,z) | trunk socket at z-+1 | canopy 5x3x4 | 1/2/3 (harvest +2, transport +1) | 2/5/6 |
| bellows | carpet (head) | 2 lower_ward | (81,-25,z) W / (84,-25,z) E, z=29..43 odd | (x,-25,z+1) | foot bar x 80 / 85 | head+foot x 3 high | 2/3/4 (harvest +2) | 4/7/8 |
| bloom | carpet (head) | 2 root_hall | (bx,26)E (bx,33)E (bx+3,25)N (bx+3,34)S | one east | foot bar | bed x 4 high | 1/1/2 (harvest +1) | 2/3/4 |
| orchard | chair (couch 0) | 2 recovery | couch at bearing 30 round trunk (16/30/44, 69) | (cx+4,-25,69) | 6 couches r 2.6 every 60 deg facing the trunk | [cx-3,-25,66,cx+3,-21,72] | 1/1/2 (harvest +1) | 1/2/3 |
| arbour | carpet (board head) | 2 recovery (Mending Row) | (a,-25,79) N | (a+1,-25,77) | healer (a+1,-25,78) W; foot bar (a,78) | the alcove 3x3x4 | 1/1/2 (labor +1) | 2/3/4 |
| inmost | cube (console) | 2 landing_d2 | (35,-25,29) W | (36,-25,29) | `hub` [30,-27,30] (her body in the heart) | [26,-31,26,33,-22,33] in the core | 1/1/1 | 1 |
| lattice | chair (throne) | 2 cognition_vault | throne at bearing 180 | (6,-25,-9) | 6 thrones r 3.1 facing in; centre socket (10,-25,-10) | sphere [8,-23,-12,13,-21,-7] | s/m named, l 1 | 1 |
| murmur | stool (cowl seat) | 2 choir_crown alcoves | (mx+2,-25,z) W | (mx,-25,z) | speaking-veins `tubes` | the alcove | s/m named, l 2 (choir +1) | 1/2/3 |
| galvanic | stool | 3 coil_hall | seat 0 of a string | (x+2dx,-36,z0+8) | 8 seats (x, z0+2k); pile socket (x,-36,z0+17) | [.., z0-1 .. z0+15] | 1/1/2 (labor +1) | 2/3/4 |
| stepmill | cube (axle end) | 3 mill_hall | (45,-36,17) W | (42,-36,14) | 6 climbers (39..44,-36,16) S; drum sockets; `shaft` | [38,-36,15,46,-33,19] | 1/1/1 (labor +1: 2nd drum) | 1/2/2 |
| galley | stool (bench 0) | 3 galley_hall | (-20,-36,11) W | (-12,-36,10) | 8 benches x -20..-14 on z 11, 15, facing W; keel sockets; `drum` | [-22,-36,11,-9,-33,15] | 1/1/1 (labor l +1) | 1/1/2 |
| yoke | cube (pivot) | 3 well_hall | (-14,-36,z) N, z=38/44/50 | (-14,-36,z-2) | ends (-20,z)E (-8,z)W; trough sockets | [-20,-36,z-1,-8,-33,z+1] | 1/2/2 (labor +1) | 1/3/3 |
| palate | chair | 3 landing_d3 | ring cells at bearings 90, 180, 0, backs to the rail | ring cell outward | `gut` [30,-36,30] | 1x3 | 1/2/3 | 1/2/3 |
| somnarium | carpet (bed 0 head) | 3 night_ward | (x0,-36,z) S | (x0+1,-36,z-1) | 4 heads x0+2k; foot bars z+1 | [x0,-36,z,x0+6,-33,z+1] | 1/2/3 (labor +1) | 2/4/5 |
| mindseye | chair | 3 wright_studio | (2,-36,-15) N | (3,-36,-14) | resin slab x 1..3, z -18 | [1,-36,-17,3,-33,-16] | m named, l 1 | 0/1/1 |
| mirrorhands | stool | 3 atelier_hands | (ax0+1,-36,-13) W | (ax0+2,-36,-11) | dark glass wall x ax0-1 | [ax0,-35,-14,ax0,-34,-12] | s/m named, l 1 | 1 |
| throatway | carpet (dock) | stations (8.4) | the dock cell | the cell it opens to | capsule; `station` name | the dock (2x2 niche) | 4/6/8 (transport +2) | 4/8/10 |
| vigil | carpet | Vigil spots (8.4) | the niche cell, facing the corridor | the corridor cell | glass cylinder (client) | 1x1x3 | 6/10/14 (archive +4) | 6/14/18 |
| ganglion | stool | relays + knots (8.4) | the niche seat | the landing / hall cell | trunk `tubes` | the niche | s choir 3 / 3 / 5 (choir +2) | 3/5/7 |
| berth | carpet | 1 racks | v1's rack recipe | v1 | 3 tiers | v1 | v1 RACKS / RACKS_TRANSPORT | v1 |
| frame | carpet | 2 sanguine | (75,-25,z) W, z=11,14,.. | (76,-25,z) | gland over her | [75,-24,z,75,-22,z] | 4/6/8 (harvest +2) | 6/10/12 |
| cocoon | carpet on resin | 3 deep_rock | (37/42/47/52,66), (37/42/47,74) N | one north | resin root | 2 over | 2/3/4 (harvest +2) | 3/6/7 |
| loom | stool | 3 loom_hall | (x,-36,z0+2) N | (x,-36,z0+3) | desk bar (x,z0+1) | 2 over the desk | 3/4/6 (labor +2) | 5/8/10 |
| memory | chair | 1 atelier | (47,-14,5), (47,-14,8) E | x 48 | - | - | 1/1/1 (archive +1) | 1/2/2 |
| cradle | chain | 2 recovery | (x,-20,63) under a bone stalk | (x,-25,63) | hangs 5 over the floor | the column under it | 2/3/4 | 3/4/5 |
| organ | carpet | 2 choir_crown | alcove (x,-25,-17) S | (x,-25,-16) | pipe behind | - | 3/4/5 (choir +2) | 3/6/7 |
| dynamo | cube (axle) | 3 coil_hall | (73,-33,13/33) S | (73,-36,z-4) | `walk` 3 cells under | 7x7x7 wheel | 1/1/1 (labor +1) | 1/2/2 |
| maw | carpet | surface | v1 (54,1,29) S | v1 | - | v1 | 1 | 1 |
| vine | chain | surface gantry; d1 bays; d3 gut annex | under a flesh knot | under it | - | the column under it | 5 | 5 |
| echo | carpet | 1 atelier | (47,-14,12) E | (48,-14,12) | - | - | 1 | 1 |
| skinvat | cube | 1 atelier | (47,-14,16) E | (49,-14,16) | - | [46,-14,15,48,-11,17] | 1 | 1 |
| rest | carpet | quarters (surface), keepers_hall, mending_hall, quarters_d3 | niche in the wall | one in | - | - | crew per deck (12.4) | 30/12/10/8 |
| nexus | carpet | 2 choir_crown | (30,-25,-8) N | (30,-25,-7) | - | pillars round | 1 | 1 |
| stand (display) | plate | 1 atelier, intake | (51,-14,4/8/12/16), (42,-14,24/28) | z+1 | v1 room rule | 3x3x4 | 2/3/4 (archive +2) | 6 |
| pen | bars + seal-door | surface; 1 pens_d1 | v1 recipe | outside cell | 3 | cells | v1 pen_up / pen_down | v1 |

### 8.3 The doctrine x size table (binding; prototype `table.py`, the v2 blueprint test checks it)

```python
TIER_A = (throatway vigil lung inmost carousel tally shelfward censer ignition orrery spinneret thorn bellows bloom orchard
          arbour galvanic stepmill galley yoke palate somnarium)                          # every hive
TIER_B = (carillon drover lavage ganglion)                                               # medium, large; small if named
TIER_C = (murmur consoler lattice mimic lexicon mindseye mirrorhands)                    # named (medium), all (large)
NAMES  = harvest: lavage consoler murmur mindseye | labor: drover mirrorhands mindseye murmur
         archive: lattice mimic lexicon mindseye mirrorhands | transport: carillon lexicon mimic consoler
         choir: murmur ganglion consoler lattice          (a small hive builds tier A + its first two names)
count(kind, size, doctrine) = 0 if not builds(...) else BASE[kind][size] + (PLUS[doctrine][kind] if size != "small")
PLUS (medium and large): harvest orrery+2 thorn+2 bellows+2 spinneret+1 bloom+1 orchard+1 censer+1 consoler+1 frame+2
     cocoon+2 | labor galvanic+1 stepmill+1 galley+1(large) yoke+1 somnarium+1 arbour+1 loom+2 dynamo+1 | archive vigil+4
     mimic+1 stand+2 memory+1 | transport throatway+2 shelfward+2 ignition+1(large) censer+1 thorn+1 | choir ganglion+2
     consoler+2 murmur+1 organ+2
cap(kind, size) = max over doctrines of count + GROW[kind]  (GROW: frame 2, bellows 2, loom 2, shelfward 2, the other
                  row kinds 1, orchard/yoke/organ/palate 0)
```

Result (checked on all 30 hives): small 24 new kinds, medium 29 / 29 / 31 / 29 / 29 (harvest, labor, archive, transport,
choir), large 33; every new kind is built by some hive; every large hive builds all 47 kinds. v2 applies a doctrine's
PLUS to medium and large only (v1 applied old kinds' PLUS to all sizes: v2 changes this for the old kinds too, so the
table is one rule).

### 8.4 Kinds spread through the factory (global priority lists; prototype `spots.py`)

Built in list order up to `count(kind, size, doctrine)`; every list is long enough for the largest count.

* **Vigil Lanterns** (pairs; 6/10/14/18 fall on pair boundaries): gate (27,1,3) E; vestibule niche (35,-14,39) E | deck 2
  north spoke (27,-25,12) E + (32,-25,12) W | deck 3 the same | deck 1 west spoke (20,-14,27) S + (20,-14,32) N | deck 2
  south spoke (27/32,-25,48) | deck 3 south spoke | deck 1 south spoke (27/32,-14,40) | deck 2 east spoke (48,-25,27) S +
  (48,-25,32) N | deck 3 east spoke | pad (35,1,12) W | deck 2 west spoke (12,-25,27/32) | deck 3 west spoke. Each is a 1x1
  niche, 3 high, cut into the corridor wall; the stand is the corridor cell in front.
* **Throatway stations**: Surface Lock (54,1,24) S | Fold station (54,-14,24) W | deck-2 Spine (core edge at 315) | deck-3
  Spine | Recovery Wing dock (24,-25,61) S | Hub blood gate (rim at 135) | Hub works gate (rim at 45) | Coil Hall
  (61,-36,34) E | Sanguine Hall (61,-25,36) E | Catacomb (-2,-14,33) E. (small 4 = the Spine and its two ends; medium 6;
  transport +2.)
* **Ganglion**: relays on the deck-1, -2, -3 landings (bearings 315, 225, 135) | knots: Sanguine Hall (61,-25,18) E,
  Galley Hall (-10,-36,5) S, the south Shelf Ward gallery (10,-14,57) W, the Coil Hall's north wall (73,-36,z0-1) S.
* **Consolers**: Hub alcove | beside the Lung's ring (bearing 135) | north gallery head | south gallery head | Recovery
  Wing | Intake Hall `box(41, 20, 42, 21)`.
* **Lull Censers**: south gallery | north gallery | deep pens (those rooms that exist at the size).
* Second Lavage (large): the south gallery's head. Second Spark Gallery (large transport): the outer square.

### 8.5 New blocks (K1; append only)

Append to `HOLLOW_DEVICE_DEFS` (ids from 485, in this order - the selection's table order), shapes from 8.2:

```
("carousel","Grading Carousel","cube",(40,46,42),6) ("tally","Tally Spindle","cube",(70,90,80),7)
("shelfward","Shelf Ward Tier","carpet",(40,34,32),3) ("censer","Lull Censer","cube",(60,50,70),4)
("carillon","Calling Carillon","cube",(190,180,160),4) ("lavage","Lavage Colonnade","carpet",(36,44,42),4)
("drover","Drover's Ring","cube",(180,170,150),4) ("consoler","Consoler","stool",(196,132,64),5)
("mimic","Mimic Glass","stool",(40,60,58),4) ("lexicon","Lexicon Well","chair",(170,160,140),4)
("ignition","Spark Gallery","stool",(196,150,70),5) ("lung","Choir Lung","chair",(120,110,110),5)
("orrery","Haem Orrery","carpet",(46,70,56),5) ("spinneret","Clot Spinneret","carpet",(150,110,100),4)
("thorn","Fever Thorn","chair",(40,34,30),5) ("bellows","Ichor Bellows","carpet",(60,80,60),4)
("bloom","Root Bloom","carpet",(120,140,110),5) ("orchard","Replenishment Orchard","chair",(160,150,130),4)
("arbour","Mending Arbour","carpet",(200,170,110),5) ("inmost","Inmost Heart","cube",(110,30,40),6)
("lattice","Reckoning Lattice","chair",(190,184,164),6) ("murmur","Murmur Conduit","stool",(150,120,130),3)
("galvanic","Galvanic String","stool",(40,60,50),5) ("stepmill","Endless Stair","cube",(50,46,44),4)
("galley","Galley","stool",(60,44,36),4) ("yoke","Twin Yoke","cube",(190,180,160),4)
("palate","Palate","chair",(110,90,80),4) ("somnarium","Somnarium","carpet",(50,50,70),4)
("mindseye","Mind's-Eye Lathe","chair",(210,200,180),5) ("mirrorhands","Mirror Hands","stool",(50,60,70),4)
("throatway","Throatway Station","carpet",(196,132,44),5) ("vigil","Vigil Lantern","carpet",(46,96,66),6)
("ganglion","Ganglion","stool",(200,200,210),5)
```

then, after the `HOLLOW_DEVICE` loop: `HOLLOW_SOCKET = _hv(_add("hollow_socket", "Hollow Socket", shape="stool",
pass="cutout", hardness=6, tool="pickaxe", mat="metal", light=2, color=(36, 40, 38), furniture="hdev", tags=["hollow",
"alien", "hollow_socket"]))`. Labels avoid every word the scans forbid. The block-id test (`test_hollow_devices.py:533-536`)
and the K1-K5 ordering of the brief (2.0) apply: blocks, server kinds, browser kinds and the v2 blueprint land together.

---------------------------------------------------------------------------------------------------------------------

## 9. Walkability: the rules the plan keeps (and the traps the prototype found)

nav.py's rules (`ai/nav.py:21-26`, `:158-200`, `:493-656`) and walkcheck's (`tests/walkcheck.py`) are the law; the
generator keeps these design rules (D) and the v2 test proves them (section 21):

| rule | the plan does | found by the prototype / why |
|---|---|---|
| D1 headroom | every floor 2 clear (feet + head); every step 3 clear over its lower cell (recipe: 4); landings 3-4; catwalks 2 clear under the next slab | nav: `rise + 1.8 - 0.05` over the lower cell |
| D2 doors | seal-doors (both halves, `DOOR_LOCKED`) only on level floor; a door row spans its corridor; **never face-adjacent to a walking surface at the door's upper-half level** | the ramp's foot: nav stood on top of the door beside the last step (its top is 1.0); the door moved into a walled foot landing |
| D3 rails | **bars collide 1.0 high, not 1.5** (`blocks.py:1003-1013`: pane `h = 1.0`): rails are 1 high where the drop is 2-3 (tier-2 catwalks, run sides), **2 high** where the drop is 4 or more (the column's core, the Bell-Well's middle, tier 3, the mezzanine, the orrery catwalk); a rail's top cell is standable, so no walkable cell at the rail-top level is face-adjacent to it unless a slab covers it (headroom < 1.45) | the maps said 1.5; the player can jump a 1-high rail (apex ~1.25), not a 2-high one |
| D4 no hop | no plain cube whose top is one above a walked floor with room over it: walls rise two or more above any floor beside them; a stair's mouth above ground is enclosed (the hut); a stair inside a hall stands on solid fill or between walls (the mezzanine's run) | the mezzanine's first run had 1-high side walls: six hops |
| D5 foot bars | a bed foot over a CONDUIT bar (0.69) is not standable to nav but supports walkcheck: never let foot cells be the only way between two walkable areas (rack backings open where a link enters) | small transport racks: walkcheck walked through the pods, nav could not |
| D6 stairs | face the way up, never diagonal, straight runs, flat landings >= 3 deep; switchbacks for every level change > 3 | nav: rise <= 1, stairs facing the move |
| D7 drops | every open edge a walker or the player could step off (an opening 2 high beside a walked cell) with a fall of 2 or more is railed on its air side - 1 high for 2-3, 2 high for 4+ - stair runs' open sides included; a fall of 1 is a step. Each deck's builder ends with a **rails step after its last carve** (a later carve can open air under an earlier balcony) | the D7 check (`rail_check.py`) found the Bell-Well balconies' rims (over the galleries' aisles, the dome's rim, the west corridor's and the spoke's mouths: falls 3 and 6), tier 3's edge over the run's foot, the aisle runs' and the orrery catwalk runs' middle steps (falls 2): fixed; now 0 open edges and 0 walked cells on bars, all 15 doctrine x size plans |
| D8 lining | six faces of every open cell + the four horizontal neighbours of every floor-row lining cell (so stairs, grates, slabs set in a floor are enclosed) + **the seal pass**; edge lining is never applied to ceiling rows | edge-lining ceilings rebuilt the very blocks v1 pops at the hood (`hive_gen.py:395-396`): 32 hops on the hood |
| D9 band guard | a builder writes only inside its deck's band (+-2) and the cells it carved; `Grid.set` asserts it in tests | a deck-2 rail formula (written for the large hall) wrote bars into deck 3's floor in small hives |
| D10 the sky | shafts never open to the sky (the Surface Lock shaft and the spire shaft end under the surface deck); the light-shaft ends in a walkable grate; v1's snow rule (3 clear over open-sky walkable cells) unchanged | `weather.py:720-745` |
| D11 unreachable floors | allowed (the gut bed inside the column's rails), never targets | rendered `?` |
| D12 reserved | device `fp`, `sc`, stands, paths, the wheel volumes, tubes: no veins, no lamps (except floor nodes under walkways), no spawn points | v1's `reserved` |

---------------------------------------------------------------------------------------------------------------------

## 10. Form, materials, sightlines and the descent (making it stunning)

### 10.1 Shapes

Every hall is one of: a **barrel vault** along its long axis (galleries, the Sanguine/Coil/Loom/Galley/Well halls, the
Intake Hall, the Night Ward, the Deep Rock, the Lavage lane: 7-10 high at the centre line, 1-2 lower at the walls), a
**dome** on a round plan (the Flight Works, the Hub, the Paddock, the Bell-Well, the Root Hall, the Cognition Vault, the
Choir Crown's dome over its box), an **annulus** with a vault (the Long Throat rings) or a **box** (spokes, links,
quarters, alcoves). Ribs: bone every 3-5 cells along walls, every 1/16 turn round domes and rings; flesh patches by
salted integer noise (40-300 per 1024 by room); floors DECK with ember RESIN veining in the Warm Gallery; grated inner
edges on every landing.

### 10.2 Materials and mood per room

| room | wall / ceiling / flesh | light mood (block light + client) |
|---|---|---|
| column landings | carapace ribbed / dome flesh / - | lumen nodes in the floor; the core glows from the Lung's breath pulse (client) |
| Catacomb galleries, Bell-Well | carapace, bone ribs every 2 / deck / 80 | niche lamps from tier lighting (client), floor nodes on the catwalks |
| Intake Hall, Hub, Paddock | carapace / deck / 40-60 | the Paddock's daylight shaft; the Hub's tally glow across it |
| Atelier, Vault Hall | carapace / deck / 120 | veins on the walls; the glass booths |
| Sanguine Hall | carapace, bone every 3 / deck / 90 | feed pipes (conduit light 6) in the frame row; red veins (client) |
| Warm Gallery, Root Hall | carapace / deck / 110-160 | ember resin floor (light 3) |
| Choir Crown, Cognition Vault | carapace, bone every 5 / deck / 90 | the organ's conduit pipes (light 6) up the facade |
| Coil Hall | carapace / deck / 40 | green arcs (client), dynamo axle light 8 |
| Galley, Well, Loom, Night, Deep | carapace / deck / 30-120 | wet green (Well), dim (Night Ward), conduit wall (Loom) |

### 10.3 Sightlines (designed, and visible in the plans)

1. **The descent**: the hood, six steps, the turn on the landing, nine steps west, the foot door - and the first thing in
   front of the vestibule is the column's east door: the Lung breathing in the core, the Heart eleven blocks below,
   the gut's glow at the bottom (33 blocks of open well), rails and grates all round.
2. **The Intake Hall's ceiling**: capsules drop out of the Surface Lock's shaft and race west along the ceiling into the
   column.
3. **The Paddock**: the only daylight, a shoulder socket of bone swinging six arms under it; the Hub watches through the
   window.
4. **The Catacomb**: a vaulted gallery 25 long and 9 high, tiers of faces at grilles on both walls on two or three levels,
   catwalks with rails, the censer swinging over the aisle; the Bell-Well's two balconies round the open middle where
   the peal hangs.
5. **The Vault Hall** over the Atelier: ossuary shelves above, the chute falling to the Lexicon's tray.
6. **The Sanguine Hall's catwalk**: walking over the orreries' turning rings, the frames over the belt, gems sliding
   south to the gullet.
7. **The Choir Crown**: a dome over the Cantor's dais, the organ facade's pipes rising out of the alcoves.
8. **Deck 3's Coil Hall**: a 10-high vault, two dynamo wheels, a string of eight seats down each wall; the Loom Hall's
   wall of pipes and the dark glass of the Atelier of Hands; the Galley's two banks round the keel; the yoke beams
   rocking over the cisterns.
9. **From every landing**: the column - the Lung above (deck 1), the Heart (deck 2/3), the gut (deck 3). The heartbeat
   (client sound) is louder toward the centre: nobody is lost.

### 10.4 Colour-coded veins (exported `tubes`, drawn by the client)

Clear tracheae (Throatways), pale nerve with sparks (Ganglion trunk), black optic stalks (Vigils -> trunk), amber sap
(Galley -> sap doors, grilles, irises), ember heat (Coil Hall -> the Heart -> every deck), water (Well Hall -> column),
the line shaft (Mill Hall -> column -> every deck's machines), conduit (Coil Hall -> column), the Murmur's speaking
veins (Crown -> holding halls). Routes in 13.5.

### 10.5 What the seed varies (and what it never does)

Varies (dressing only): the lining's flesh patches (v1's salted `_noise`; flesh, carapace and bone are all opaque cubes,
so walking and light never change), the gallery taste (v1's `gallery_cfg`), the veins' colour phase (client). With the
site and the rotation (siting's own seed) that is what makes two hives of one doctrine and size differ. Never: the
skeleton, rooms, stairs, doors, rails, slots (a hall fills its first `count` slots in its fixed order, the rest become
growth alcoves), devices, lamps. So the walk proof of one seed holds for every seed: the prototype's matrix builds two
seeds per doctrine x size and their walks are cell-for-cell identical (`matrix.py`); the v2 test keeps that check
(a seed that changed a walk would be a bug). Doctrine and size are what vary the halls.

---------------------------------------------------------------------------------------------------------------------

## 11. Lighting

1. **Room lattice**: in every room's floor (decks only), `(x + 7z) % 25 == 0` -> a LAMP (light 12) replaces a DECK floor
   block with air above that is not reserved, else the first of its four neighbours that qualifies (v1's
   `_floor_lamp`).
2. **Ceiling lamps** where `x % 6 == 3 and z % 6 == 3` (choir 4): the first DECK/FLESH/CARAPACE ceiling cell above air.
3. **Veins** (light 10) at feet + 3 on opaque cube walls where `(x + z) % 5 == 2` (choir 3), not on reserved cells.
4. **Coverage pass** (no flood, deterministic): for each walkable feet level, seed distances 0 for cells with a node under
   them or a node beside them at head height, `k - 1` for a node `k` (2..4) above; BFS (4-neighbour) over that level's
   walkable cells; every cell farther than 5 gets a node in its floor (DECK -> LAMP) or, failing that, in a wall beside
   it at y + 1. **(measured, `light_all.py`)** 0.03-0.05 s; it adds 189-196 / 234-240 / 282-295 nodes (small / medium /
   large); afterwards the browser's flood leaves **0** walkable cells under 5 on every doctrine x size (seed 77's
   geometry is seed 1234's).
5. Device blocks add their own light (8.5). The Vigils' light (6-14) is server-side state read by perception
   (ECONOMY/MINDS), not block light.

---------------------------------------------------------------------------------------------------------------------

## 12. People: spawn points, patrols, posts, quarters

### 12.1 Spawn points

Candidates: walkable cells on the main floors (surface feet 1, deck feet -14, -25, -36) with all four neighbours
walkable, not reserved (nor the cell under), not on the pad, not in rooms of kind stair/shaft/alcove. Shuffled by
`Random(hash64(seed, "hollow2:spawn"))`, picked per level with Manhattan gaps 6, 4, 3, 2, 1 (cells on another level never
conflict). Want: 12 on the surface + 12 per deck = 48. Export `spawn` (flat, v1 meaning) and `spawn_by_deck`. Used for
Sentinels' homes, thralls' waiting spots (`holds.py:1381-1389`: nearest by 3D distance already), the crew's fallback.

### 12.2 Patrols

* surface: v1's PATROL with (42, 1, 14) -> (43, 1, 14);
* deck 1: vestibule (38, -14, 36) -> Intake Hall (48, -14, 28) -> Lavage lane (62, -14, 44) -> Hub (48, -14, 44) ->
  Breath Hall S (30, -14, 37) -> west spoke (16, -14, 30) -> Bell-Well (4, -14, 33) -> west spoke -> Breath Hall N
  (30, -14, 22) -> Flight Works (28, -14, 18) -> back;
* decks 2, 3: the ring at bearings 22.5 + 45k, r 28 (eight cells), then each spoke's midpoint.
Export `patrols: {"surface": [...], "d1": [...], "d2": [...], "d3": [...]}`; `HollowPatrol` (`alien_actions.py:1108-1121`)
walks its deck's list through the router (19).

### 12.3 Posts

`posts: [{"k", "deck", "p", "f", "room"}]`: Sentinel - the gate's inside, every tower exit (deck side of each seal-door
row), the ramp's foot, the Crown's door, the Bell-Well; Keeper - the Hub's loading stand, the Fold station, every
landing's Spine station, the Recovery Wing, the Night Ward; Wright - the Coil Hall, the Wrights' Studio, the Mill Hall,
the Galley Hall; Drone - every gullet's dock. Guard posts in `alien_mind.py:406-414` read them per deck.

### 12.4 Quarters (rest niches)

Slots: surface quarters 30 (v1), deck 1 Keepers' Hall 12, deck 2 Mending Hall 10 (drinking ichor), deck 3 quarters 8.
Built: the crew homed on each deck (ECONOMY's per-deck crew table), capped by the deck's slots; until that table lands,
the surface builds `sum(CREW[size])` (v1) and the decks all their slots.

---------------------------------------------------------------------------------------------------------------------

## 13. Growth slots, tanks, belts, gullets, vaults, tubes and mains

### 13.1 Belts and gullets

`belt_lines`: deck 2 `belt_d2` (x 74 from z 10 to z1-2, flowing SOUTH, into `gullet_d2` (74, -25, z1-1), dock
(74, -25, z1)); deck 3 `belt_d3` (z -12 from x1-7 down to x 10, flowing WEST, into `gullet_d3` (9, -36, -12), dock
(8, -36, -12)). Deck 1's `gullet_d1` (58, -8, 2) on the Vault Hall mezzanine (dock (57, -8, 2)) receives every deck's goods
capsules; a vault (58, -8, 3) stands beside it (v1's "a vault beside the gullet"). `a["belts"]` keeps v1's flat format
(all lines' cells concatenated: `logistics.drop_on_line` finds the nearest within 6); `a["gullet"]` = `gullet_d1`; ECONOMY's
logistics v2 sweeps items per line (each line's AABB + 4, 3D) instead of 60 m round the surface centre (`logistics.py:116`).

### 13.2 Vaults

(58, -8, z) on the mezzanine's east wall (chests facing W): z = 3..10 in small (8), 3..12 in medium and large (10);
overflow goes to `vault_q` as today (`logistics.py:46-50`).

### 13.3 Growth slots (reserved alcoves)

* Every unbuilt slot of a laid-out cap is a growth slot with its full spec (kind fixed): e.g. an empty frame alcove, an
  orrery couch, a bellows bed, a Shelf Ward tier, a string slot, a Somnarium row, a cocoon root.
* Dedicated alcoves for any one-slot kind whose `fp` fits 3 x 3 x 4: the Root Hall's two (deck 2, 5.3, medium/large)
  and the **ring alcoves**: on decks 2 and 3, a 3 x 3 x 4 shell centred at r 31.5 on bearings 67.5, 157.5, 247.5, 337.5,
  joined to the ring by a 1-wide, 3-high link stepping inward along the bearing (r 31.5 -> 28.5); a bearing whose shell
  would open into another room at the deck's feet level is skipped (deterministic). **(measured)** deck 2 builds all
  four, deck 3 three. Until a device grows there the shell is empty and walkable; the client draws a dormant bud.
* `plan["alcoves"] = [{"id", "deck", "hall", "kinds": [...], "spec": {...} | None, "a", "f", "stand", "fp", "cells"}]`
  (ECONOMY's name, 1.1); ids are stable (`grow:<kind>:<slot index>` or `grow:alcove:<deck>:<n>`).
* **Grown devices compile into the stamp**: `hive["grown"] = [{"slot": id, "kind": k, "t": time}]`; `build_hive2(...,
  grown=hive["grown"])` places them (anchor, sockets, foot bars) deterministically; untouched chunks get them from the
  stamp, touched chunks from tracked `World.set` writes made by the growth job (cause `("npc", wright_id)`); the record
  from `Devices.make(spec)` then `index_hive` (`devices.py:283-295`). Capped per hive by ECONOMY.

### 13.4 Tanks (reserved volumes the client fills)

2 x 2 plinths of sockets against hall walls (3 high reserved over them; nobody walks into them, so no dead-end nooks):
cistern - the Well Hall's north-west corner (gx0..gx0+1, z 35..36); sap - the Galley Hall's north-west corner
(gx0..gx0+1, z 7..8); haem bank - the Sanguine Hall's south-west corner under the catwalk (62..63, z1-3..z1-2); gel crop -
the gut annex (45..46, 37..38); serum rack - the Warm Gallery's north-west corner (-15..-14, 22..23); resin store - the
Recovery Wing's north-west corner (7..8, 63..64). `plan["tanks"] = [{"id", "kind", "deck", "box"}]`. **(measured)** all six
placed in every size and doctrine. (The ichor tank, the charge store and the brine of the logistics design live on the
Lower Ward's beds, the Spark Gallery and the Galvanic pile's sockets: no extra plinths.)

### 13.5 Tubes and mains (`plan["tubes"]`, client-drawn, reserved)

`{"id", "kind", "pts": [[x, y, z] cell centres, local], "r"}`; rules: in corridors at y = feet + 4 along the north or
west wall; in halls at the vault's side height - 1; in the column on its bearing at r = RC - 0.75, vertical between
the decks' bands. Routes: **spine** Surface Lock (54.5, 1, 24.5) -> shaft -> Fold dock -> Intake Hall ceiling west ->
east spoke -> core at 315 -> down to the deck-2 and deck-3 docks; **branches** each wing station -> its spoke ->
the core; **ganglion trunk** the dais -> north spoke -> core at 225 -> every deck (relays, knots); **line shaft** the Mill
Hall drum (38, -34, 18) -> core at 45 -> up to deck 1 (branches to the Carousel, the Drover, the Lavage floor, the Spark
belt, both belts); **sap** Galley Hall -> west spoke -> core at 180 -> branches to every sap door, the Shelf Ward grilles,
the stations; **water** Well Hall -> ring -> core at 160; **heat** Coil Hall -> east spoke -> the Heart -> every deck;
**conduit** Coil Hall -> core at 20; **speaking** Crown -> north spoke -> core -> the Catacomb, the pens, the Sanguine
Hall, the labour halls; **optic** each Vigil -> corridor ceiling -> the nearest trunk point; **chute** Vault Hall
(56, -9, 10) -> the Lexicon's tray; **haem** the Sanguine Hall's frame row and the orreries -> east spoke -> the Heart;
**ichor** the Lower Ward's bellows -> the Mending Hall; **plasma** the Mill Gallery's spinnerets -> the Sanguine Hall.

Each run's `type` (CLIENT's conduit table, 3.9 of its design): spine and branches and the chute `trachea`, ganglion
`nerve`, line shaft `shaft`, sap `sap`, water `water`, heat `heat`, conduit `power`, speaking `speak`, optic `optic`,
haem `haem`, ichor `ichor`, plasma `plasma`. Tubes are specified here, not prototyped: they are polylines with no blocks,
so they change no walk and no light; the v2 test (21.2 k) checks their points stay out of every walked cell's headroom.

---------------------------------------------------------------------------------------------------------------------

## 14. The deterministic algorithm, its primitives and the module API

### 14.1 Build order (`hive_gen2.build_hive2`)

```python
def build_hive2(seed, doctrine="harvest", size="medium", grown=(), blocks=True):
    h = Hive2(seed, doctrine, size)            # Grid over EXTENT_BOX[size] + 2 (a tight static box per size)
    h.surface_floor()                          # v1
    h.ramp2(); h.masks_stair(); h.lock_shaft() # the surface's ways down (3.2) - before any hall (their linings first)
    h.column()                                 # core, landing rings, rails, grates (3.1)
    deck1(h); deck2(h); deck3(h)               # rooms, each room's structures and devices (4-6), then the deck's
                                               # rails step after its last carve (D7)
    h.surface()                                # v1's surface methods (from hive_gen.py) + the v2 additions (7)
    h.spots()                                  # 8.4 lists, the Keepers' Hall, seal-doors, ring alcoves, tanks
    h.grow(grown)                              # grown devices into their growth slots (13.3)
    h.seal()                                   # 14.4: the six-face guarantee
    R = h.walk()                               # nav's own moves from the gate with the key (the v2 test's nav_reach)
    h.lights(); h.light_cover(R)               # 11 (the coverage pass works on R's levels)
    h.people(R)                                # spawn points, patrols, posts (12)
    h.graph(R)                                 # rooms -> segments, portals, links, zones, visibility (19.1)
    return h.plan(blocks)                      # 15; blocks=False returns the meta only (no grid) for routing at load
```

Order matters exactly as in v1 (`hive_gen.py:724-745`): a carve always turns its interior to AIR and never lines a
defined cell, so every volume is carved before the structures and devices inside it; doors and rails come after the
carves that would erase them; light needs final blocks; spawn needs `reserved` complete; the graph needs everything.
Determinism: integer noise salted with `hash64(seed, "hollow:hive:lining")` (v1), every choice from
`random.Random(hash64(seed, "hollow2:<purpose>"))`, dict insertion order, never a set iterated into output.
**(measured)** carving, devices, rails, seal and lamps: small 0.22 s, medium 0.30 s, large 0.33 s; the walk 0.47-0.56 s;
the coverage pass 0.03-0.05 s; so a full build takes 0.75-0.95 s, always in the worker (17.4).

### 14.2 The dense grid

```python
UNDEF = 0xFFFF                                  # the land's own (never written by the stamp)
class Grid:                                     # local box x0..x1, z0..z1, y0..y1
    ids  = array("H", [UNDEF]) * (nx * nz * ny) # 2 B a cell
    meta = bytearray(nx * nz * ny)              # 1 B a cell
    idx(x, y, z) = ((x - x0) * nz + (z - z0)) * ny + (y - y0)      # a column's y-run is contiguous
    get(x,y,z) -> bid | None ; get_meta ; defined ; set(x,y,z,bid,meta) (raises outside the box; in tests also outside
                                                                          the current builder's deck band +-2: D9)
```

`BView`/`OpenView` adapters give v1's frozen surface methods their `self.b[p] = (bid, meta)`, `get`, `in`, `pop` and
`self.open` (a cell is "open" iff its id is AIR) unchanged. Box per size (static, from the extents + 2): small
x -21..80, z -19..75; medium x -30..89, z -23..83; large x -35..89, z -23..83; y -40..20. Large: 125 x 107 x 61 = 816k cells
= 2.4 MB.

### 14.3 `carve_spans(name, spans, deck, floor=DECK, ceil=DECK, wall=CARAPACE, rib, flesh, centre, kind)`

`spans = {(x, z): (y0, y1)}` (any shape): (1) every interior cell becomes AIR (meta 0); (2) for every interior column:
its floor cell (x, y0-1, z) and ceiling cell (x, y1+1, z) get `floor` / `ceil` if UNDEF; every horizontal face neighbour of
an interior cell that is UNDEF gets `wall` (bone where the rib rule hits: along the wall's axis every `rib`, or every
`2*pi/32 * max(1, rib//2)` round `centre`; flesh where `noise < flesh`); (3) the four horizontal neighbours of every
floor-row cell get `wall` if UNDEF (encloses stairs/grates/slabs set in a floor); (4) `rooms[name] = {deck, box, kind}`.
Shapes: `box`, `vault(x0, z0, x1, z1, y0, h_side, h_mid, axis)`, `dome(cx, cz, r, y0, h_wall, h_dome)`, `annulus(cx, cz,
r0, r1, y0, h_side, h_mid)`, `disc_cells(cx, cz, r)`, `union`. Structures: `run(cells, yt, f_up, carve)`,
`switchback(name, x0, z0, yt, n_a, n_b)`, `rail(x, y, z, high)`, `socket`, `foot_pipe(x, y, z, axis)`, v1's `door`.
Exact code: prototype `grid.py` and `gen2.py`.

### 14.4 The seal pass

After everything is placed: for every cell below y 0 that is not an opaque cube (AIR, stairs, grates, glass, conduits,
bars, doors, devices, sockets...), every UNDEF face neighbour becomes BONE - except cells in the core's column fill
(local -7..-1 inside x, z 0..59), which the stamp's columns define. Makes the lining rule hold by construction (the test
still checks it). **(measured)** adds a few hundred cells; 0 lining failures on 30 hives.

---------------------------------------------------------------------------------------------------------------------

## 15. The v2 plan schema

`build_hive2` returns (JSON-friendly except `grid`, `tiles`, the `columns` function):

```python
{
 "gen": 2, "w": 60, "d": 60, "skirt": 6, "seed": int, "doctrine": str, "size": str,
 "box": [x0, y0, z0, x1, y1, z1],                  # the grid's box (local)
 "grid": Grid | None,                              # None once compiled (17)
 "columns": callable (x, z) -> (fill_to, clear_from, top) | None   # v1's core+skirt rule (hive_gen.py:215-224)
 "tiles": {(x, y, z): tile},                       # hdev (anchors), hpart (sockets), chest (vaults, gullets), display
 "extent": [x0, z0, x1, z1],                       # every defined cell (2.3)
 "decks": [{"id": 1|2|3, "name", "floor", "feet", "top", "band": [lo, hi]}],   # deck ids are ints everywhere (1.1)
 "rooms": {name: {"deck", "kind", "box": [x0, y0, z0, x1, y1, z1], "floors": [feet levels], "segs": [[x0, z0, x1, z1]...],
                  "sees": [room names]}},          # kind: hall|corridor|spoke|throat|landing|stair|shaft|quarters|
                                                   #       mezzanine|alcove|yard
 "portals": [{"id", "kind": "open"|"door"|"stair"|"ramp"|"run"|"capsule", "a": room, "b": room,
              "cells": [[x, y, z]...], "door": door id | None, "steps": int, "len": float}],
 "links": [[room_a, room_b, [x, y, z]]],           # one cell per open portal (17.7 of map_layout)
 "doors": [{"id", "deck", "cells": [[x, y, z]...], "f", "sap": bool, "role": "gate"|"pen"|"tower"|"ramp"|"stair"|"crown"}],
 "devices": [spec v2 (8.1)...], "pens": [v1 records + "deck"],
 "belts": [[x, y, z, f]...], "belt_lines": [{"id", "deck", "cells", "gullet"}],
 "gullet": [x, y, z], "gullets": [{"id", "deck", "a", "s", "dock"}], "vaults": [[x, y, z]...],
 "tanks": [{"id", "kind", "deck", "box"}], "tubes": [{"id", "kind", "pts", "r"}],
 "alcoves": [{"id", "deck", "hall", "kinds", "spec", "a", "f", "stand", "fp", "cells"}],   # growth slots (13.3, 1.1)
 "stations": [{"dev", "deck", "name", "dock", "stand", "run"}], "counts": {kind: built},
 "consoles": [{"cell", "dev", "stand"}],            # CONTROLS' console cells (1.1)
 "pad": [28, 1, 12], "gate": {...v1}, "ramp": {"top": [54, 1, 30], "bottom": [43, -14, 37]},
 "nexus": [x, y, z], "rest": [[x, y, z]...], "skinvat": [x, y, z],
 "spawn": [[x, y, z]...], "spawn_by_deck": {deck: [...]}, "patrol": [...surface], "patrols": {deck: [...]},
 "posts": [{"k", "deck", "p", "f", "room"}],
 "zones": [{"deck", "box": [x0, z0, x1, z1], "y": [lo, hi]}],
 "capacity": int, "gallery_cfg": dict, "anchors": [...],          # v1 meanings; anchors gain the v2 kinds
 "stats": {"cells": int, "open": int, "build_s": float}
}
```

`hive["a"]` (world) gains: `belt_lines`, `gullets`, `decks`, `portals`/`rooms` are **not** copied into the record (derived
from the plan meta at load: never saved, so a fixed v2 generator stays the single source); `doors` are copied (the sap
state per door is runtime: `hive["doors"] = {door_id: {"slack": bool, "forced": t}}`). v1 keys keep their v1 meaning so
every v1 reader works: `gate_out/gate_in/gate_doors`, `pad`, `ramp_top/ramp_bottom` (the turned ramp's ends), `nexus`,
`skinvat`, `rest`, `patrol` (surface), `spawn`, `vaults`, `gullet` (deck 1's), `belts` (all lines), `rooms` (now every
room, world AABBs).

---------------------------------------------------------------------------------------------------------------------

## 16. Versioning and old saves

* `hive_gen.py` stays **exactly** as it is: it is v1. A new test pins it: the sha1 of the sorted `(cell, bid, meta)` and
  tiles of `build_hive(seed, d, s)` for seeds 1234 and 77 over all doctrines and sizes is recorded once in
  `tests/data/hive_gen_v1.sha1`; any change fails. `tests/test_hive_gen.py` keeps passing unchanged.
* `hive_gen2.py` is new; it imports v1's surface methods (`outer_wall`, `pad`, `surface_pens`, `vine_gantry`,
  `maw_hood`, `maw`, `pen`, `door`, `gallery_cfg`) by subclassing `hive_gen._Hive` with the dense adapters.
* `manager._found` writes `hive["gen"] = 2` for every new hive (rolled, F6, UFO-founded); `_plan(hive)` dispatches:
  `build_hive(...)` if `hive.get("gen", 1) == 1` else `build_hive2(seed, doctrine, size, grown=hive.get("grown", ()))`;
  `_republish` calls `compile_hive` (v1, unchanged) or `compile_hive2`. Old saves keep their v1 hives untouched: records,
  touched chunks, re-stamped untouched chunks - all v1.
* `HOLLOW_DEVICE_DEFS` stays append-only (8.5); v1 hives never contain new kinds.
* Every v2-only hive field is initialised in `_found` and read with `.get(k, default)`: `gen`, `zones`, `r`,
  `escaped_r`, `half`, `grown`, `doors`, `extent`.

---------------------------------------------------------------------------------------------------------------------

## 17. Compile and stamping (memory, time, off the critical path)

### 17.1 `compile_hive2(hive, plan) -> {(cx, cz): ChunkWrites}`

* `ChunkWrites` gains `runs: [(index, ids: array("H"), meta: bytes)]` (v1's `cells` list stays for v1 hives; `apply`
  handles both).
* Columns and the blight ring exactly as v1 (core + skirt only; `stamp.py:92-108`).
* Runs: for every grid column with a defined cell, `(X, Z) = to_world(x, 0, z)`; split the column's id slice at UNDEF
  cells into runs; each run -> `(((X & 15) << 4 | (Z & 15)) * 128 + Y0, ids[j0:j1], meta')` where `meta'` rotates
  facing/axis shapes by `rot` through a precomputed `FACING[bid]` table and `rotate_meta` (`world_meta` for veins);
  world Y outside 0..127 clipped (never happens: -39 + 51 = 12).
* Tiles as v1 (hdev `dev` prefixed with `"<hid>:"`, chest `plot`, display face turned) plus `hpart` tiles prefixed alike.
* **(measured, large)** 155,570 defined cells -> 50 chunks, 17,758 runs, ~1.2 MB payload, 4.3 MB traced; naive
  per-cell run scanning 0.99-1.08 s. Target <= 0.35 s: track each column's `[ymin, ymax]` and a has-holes flag while
  carving (most columns are one run), skip empty columns, split runs with `ids.tobytes().find(b"\xff\xff")`. It runs in
  the worker anyway (17.3).

### 17.2 `apply` for runs

`c.ids[i0:i0 + n] = run_ids; c.meta[i0:i0 + n] = run_meta` (C-speed slice assignment), then: for every chunk tile whose
index falls in a run on a non-air cell and whose type is flower/buried/chest/station, drop it (v1 `stamp.py:174-182`,
done by scanning the chunk's tile keys once - tiles are few); tiles; spawn records in `box`; heightmap; version;
`structures.append("hive:" + hid)`. **(measured)** worst chunk (8,033 cells, 549 runs) 0.12 ms (v1 1.3-1.5 ms).

### 17.3 Memory and when the plan is dropped

| per large hive | today (v1, 36.5k cells) | v2 dense (155k cells, measured) |
|---|---|---|
| blueprint | 7.5 MB (dict of tuples) | 2.4 MB grid (31.5 MB if stored like v1) |
| compiled writes | 4.7 MB | 4.3 MB runs |
| kept for the session | both (12 MB) | writes + plan meta (110 KB pickled): **~4.5 MB**; the grid, tiles and columns are dropped after compile (`plan["grid"] = None`) |

Six large hives: ~28 MB (v1 at 3-5x size would have been 126 + 61 MB per hive, `map_layout.md` 15).

### 17.4 Off the critical path

* **Founding** is a job (`FoundJob`) stepped in `HollowManager.step` with a 4 ms budget per tick:
  1. assign `hid`, `seed`, doctrine, size; submit `hive_gen2.build_meta_and_cover(seed, doctrine, size)` to the worker
     (the world's chunk pool when it is a process pool - pure, picklable inputs; else a daemon thread): it builds the plan
     and returns the meta + the cover map (18.4) + the extent (**(measured)** large: 110 KB pickled - 242 devices, 80
     rooms, 100 portal pairs with 2,022 cells, 3,864 cover columns - 1.3 ms to unpickle);
  2. siting on the game thread in slices (18): <= 2 ms per tick;
  3. submit `compile_hive2(hive_geom, seed, doctrine, size)` (the worker rebuilds or reuses the plan; returns writes);
  4. on the game thread: the hive record, `Devices.make` for every spec, `index_hive`, `Stamper.publish`, people,
     prefill (<= 5 ms; prefill and people are spread over two ticks);
  5. `StampQueue` (below) for the loaded chunks.
* **Load** (`restore`): v2 hives get their plan meta from the worker, nearest hive first; until a hive's meta arrives its
  people out of the world run as today (the background needs no plan), walkers in the world fall back to plain `go`
  (19.5), and its chunks are stamped by the safety net when the writes are published.
* **StampQueue**: `Stamper.stamp_loaded(keys)` no longer stamps everything at once: keys go into a queue sorted by
  distance to the player and are processed in `step` with a 3 ms budget per tick (clone + apply + swap: ~1-2 ms a chunk;
  `stamp.py:279-328` per chunk unchanged). A chunk the player is standing in is stamped first.
* **F6 "Hive here"**: the same job; the hive grows within 1-2 s instead of one blocking call.

---------------------------------------------------------------------------------------------------------------------

## 18. Siting v2 and the F6 guard

### 18.1 What the plan gives siting

`build_meta_and_cover(seed, doctrine, size)` (worker) returns `extent` (local), `half2` = the largest offset of the
extent from (30, 30) (small 49, medium 58, large 63), and the **cover map**: for every grid column (x, z) outside the
core + skirt (x or z < -6 or > 65) that holds a defined cell below y 0, `c(x, z)` = the highest such cell's local y (the top
lining). The core and skirt need no cover check: there `stamp.apply` first writes v1's column rule whatever the land is
(`hive_gen.py:215-224`, `stamp.py:141-157`: a seven-block solid band, core local -7..-1, skirt ring r -7 - r//2 ..
-1 - r//2, the cleared air above) and then the plan's cells over it. **(measured, `cover_core.py`, `cover_band.py`)**:
outside the core + skirt the highest plan cell is local -8 on every size (the deck-1 wings' top lining); inside, the band
plus the plan's own solid cells (the compound's deck at 0) put at least three solid blocks over every column's highest
plan cell, except 140 columns that open to the surface by design (the Masks' Stair, the ramp, the lock shaft, the
Paddock's light-shaft, the gate's apron) and 15 columns of the Masks' Stair's and the ramp's own upper flights (two).

### 18.2 The candidate loop (game thread, sliced at 2 ms a tick)

As v1 `_choose` (`site.py:79-146`) with these changes, per candidate (x, z) and rot (the gate away from the town, as v1):
1. distance from the town `t.r + uniform(near_min, near_max) + half2`; inside the map with margin `half2 + 48`;
2. towns: `hypot > (t.r * 1.6 + half2 + 30) * town_pad`; hives: centres `> max(320, half2 + other.half2 + 64)`;
   the player: `> 160 + half2` (not for admin/F6);
3. land samples from the cached `LandMap` (0.2 us warm, 24 us cold **(measured)**) over the **rotated extent** at step 8:
   reject water or a bridge anywhere; reject roads within the core + skirt rect (v1's rule, now exact in 18.3);
4. slope and height: over the core's samples (the compound is levelled, as v1): `hi - lo <= slope`; floor
   `y = median`; **`51 <= y <= 105`**;
5. v1's flags at the core's five points; `_chunks_free` over the rotated extent + the 14-block blight ring;
6. `seen_from` for the compound only (top `y + HIVE_TOP`, half 36: the factory below is invisible);
7. score as v1; keep the best six candidates.

### 18.3 Exact feature checks (best candidate first, until one passes)

With the world rect `Rw` = the rotated extent + 8 and `wm._seg_index` cells covering it (`worldmap.py:191-220`,
`worldmap2.py:323-337`):
* **rivers**: for every river segment, `segment_rect_distance(a, b, Rw) < w + 14` (width plus the widest bank) -> reject;
* **lakes**: v1 maps - `lake` entries with `dist(centre, Rw) < r + 8`; v2 maps - any `wm.lake_cells` grid cell whose square
  meets `Rw` -> reject;
* **roads**: `segment_rect_distance < w + 6` to the core + skirt rect -> reject (roads over the deep wings are allowed:
  the cover check guarantees the rock);
* **lost-age sites**: `site` entries with `dist(centre, Rw) < r * 1.65 + 8` -> reject; other hives' extents `+ 16` -> reject.

### 18.4 The exact cover sweep (the halls never breach)

For every cover column (x, z) (rotated into the world) call `wm.column(X, Z)` (15 us localized, 115 us random
**(measured)**): reject if `info["water"]`, a volcanic or ocean biome, a height `< SEA + 1`, or
**`h < oy + c(x, z) + 3`** (three natural blocks over the top lining). Large: 3,864 cover columns **(measured)** -> ~0.06 s
at 15 us a column, run in 2 ms slices (~30 ticks); the candidate passes or the next one is tried. Each column has its own
limit: over the deck-1 wings (top lining -8) the land may lie 5 below the compound's floor; over deck 2 or 3 alone,
correspondingly deeper.

### 18.5 The F6 guard ("Hive here", `manager.py:347-355`)

`at = (x, z)`: `y = round(lm.column(x, z)[0])` as v1, a random rot, then the same physical checks: `51 <= y <= 105`
("height"), 18.3 rivers/lakes/sites ("water"/"site"), other hives' extents ("hive"), 18.4 ("cover"), chunks touched or
saved over the extent ("changed", as today `manager.py:425-435`). No town spacing (the admin's choice). Refusals set
`self.refused` to the reason and the F6 panel shows it ("No hive could grow here: the land is too low for its decks").

---------------------------------------------------------------------------------------------------------------------

## 19. Runtime routing (the portal graph, legs, budgets, the API every walker uses)

### 19.1 The graph (`sentient/hollow/route.py`, built in the worker with the plan meta)

* **Segments**: every room's walkable cells, split so no segment is longer than 24: a room longer than 24 along its long
  axis into ceil(L / 24) equal pieces; rings (`throat_*`) into 16 arcs of 22.5 deg; landings into 8 arcs; cells whose
  feet are more than one above the room's floor into one segment per level (catwalks, balconies, the mezzanine); each
  connected run of stair cells (a flight) is one segment; the surface yard into four quadrants; connector cells outside
  every room join the segment the BFS reaches them from. Segment id: `"<room>#<piece>[^<level>]"`, `"flight<n>"`.
* **Portals**: a BFS over the plan's walkable cells with **nav's own move rule** (the v2 test's `nav_reach`, 0.6 s on a
  large plan **(measured)**, done in the worker) records every move between two segments; the portal = the median of
  those boundary cells on the second segment's side (`cells` keeps them all). Kinds: `open`, `door` (a door cell on the
  move: `door` id, key needed), `stair` (between a flight and a landing/floor), `capsule` (station to station, not walked,
  cost = ECONOMY's trip time). **(measured, `route_measure2.py`, the graph exactly as specified here)**: 165-181
  segments (16-19 flights) and 478-508 directed portals per hive, every reachable cell assigned; the BFS takes 0.47-0.56 s.
* **Lookup** `seg_at(hive, pos)`: every segment keeps boxes (a room: its box and its rule; a flight or a connector: the
  few small boxes the worker derives from the BFS's assignment); a per-deck 8 x 8 spatial hash of those boxes ->
  candidates, smallest first -> the segmentation rule (offset, angle or level) -> segment id; no per-cell tables.

### 19.2 Planning (`plan_route(H, hive, frm, to, who) -> [Leg] | None`)

```python
Leg = (cell, near, max_nodes, kind)          # kind: "walk" | "door" | "capsule"
who = {"key": bool, "slack_ok": bool, "capsule": bool, "mode": str}
```
Dijkstra over portal points: edges between portals sharing a segment, cost = euclid x 1.1 (+1.5 a door, +1.4 a stair
step); a keyless walker never uses a locked door unless `slack_ok` and the door is slack (`hive["doors"][id]["slack"]`,
ECONOMY's sap < 0.25) - then the leg is kind `"door"` (she forces it: the door's own action); capsule edges only for
`capsule=True`. The last leg goes to the goal with the caller's `near`. Per-leg budget: `max_nodes = clamp(60 * (|dx| +
|dz| + 2 * |dy|) + 200, 400, 3000)`. **(measured, real `nav.PathSearch` per leg; small/medium/large, four doctrines)**:
from the gate to 17-20 device stands on every deck: 10-32 legs, at most 372 nodes in any leg (typically under 60), a
route's sum 119-577 nodes, against 2,512-24,573 nodes for one direct `PathSearch` (the old 6,000 budget fails for every
deck-2 and deck-3 stand and the far deck-1 halls); escapes from every deck-3 stand to the gate: 23-31 legs, at most 40
nodes a leg; no leg exceeded its formula budget. With the world's 500 path nodes a tick (`npcs.py:71`) a leg is found
in the tick it starts, and the walker chains legs without a pause (19.3), so thirty legs read as one walk. Cache:
`(seg_from, seg_to, key, slack_ok, capsule) -> portal ids`, 512 entries LRU per hive, cleared when a door's slack state
changes or a portal cell is broken.

### 19.3 The leg walker

`HollowAction.route` (`alien_actions.py:863-907`) keeps its contract (`self.via`, `max_nodes` per leg, `move()` popping
legs on arrival); `_ramp_legs` becomes `route.plan_route(...)` when `hive.get("gen", 1) == 2` (v1 hives keep
`_ramp_legs`). For actions outside `HollowAction` (captives', crowns', the town watch's), a mixin:

```python
class LegWalk:                                   # put before the Action base in the MRO
    def go_route(self, npc, ctx, goal, near=1.2, run=False, who=None, fallback_nodes=6000) -> bool
        # plan; no plan/meta -> self.go(npc, ctx, goal, near, run, fallback_nodes); else go to legs[0], keep the rest
    def move(self, npc, ctx, dt)
        # super().move; on "arrived" with legs left: a "capsule" leg returns "capsule" (the caller hands over), a "door"
        # leg returns "door" (the caller forces or pounds), else go() to the next leg in the same tick ("stuck" if it
        # fails at once). Intermediate legs use near 1.5 and keep the walker's speed (no stop, no idle frame).
```

### 19.4 Every walker

| walker | today | v2 (gen-2 hives) |
|---|---|---|
| aliens: `HollowAction.route` (~26 calls), `far_go`, `HollowPatrol` | `_ramp_legs` (two levels) | `plan_route(who={"key": True})`; patrol per deck (12.2) |
| Keepers' leads (`HollowLead`) | route | + `capsule: True` when ECONOMY's order crosses decks or walks > 40; the capsule leg is the order's handoff |
| captive escape (`captive_mind.py:2933`) | `go(gate_in, 6000)` | `go_route(gate_in, who={"key": False, "slack_ok": True})`; no route -> the nearest seal-door she can reach (the ramp's foot, the Masks' foot or a tower door: the column stays open, so she can climb to deck 1) and she pounds it, hope falls: today's gate behaviour moved inward |
| captive short walks (EatGel 700, Comfort 500, Pace 300, Hail 900, Flee 2000) | `go` | unchanged inside her segment or the next; else `go_route` |
| called walks (Carillon, ECONOMY/MINDS) | - | `go_route(who={"key": False, "slack_ok": False})`; a call whose route needs a door is not made |
| crowned workers (`holds.py:1552`) | `go(goal, 6000)` | `go_route(who={"key": True})` (a gripping crown is a key, `hooks.door_key`) |
| the thrall's bolt (`holds.py:1666-1668`) | `go(gate_out, 4000)` if < 90 m | `go_route` to her deck's nearest stair portal (`slack_ok`), the gate only from deck 1 or the surface |
| rescuers (`town_watch.py:1312-1437`) | `go(goal, 2000-6000)` | `go_route(who={"key": carries_sigil, "slack_ok": True})` |

### 19.5 Fallbacks and out of the world

No meta yet (load) or no route: plain `go` with the caller's old budget. Three consecutive failures of a leg between two
segments mark the pair bad for 90 clock s (as the crown's seat rule). `route_time(H, hive, frm, to, who)` = the legs'
lengths / walking speed (1.35 m/s led, 2.3 running) + capsule legs: the background completes an order after that time
(selection 7.1: the watched and the unwatched hive agree).

---------------------------------------------------------------------------------------------------------------------

## 20. Deck-aware activation, bounds, inside, radii, the client's geometry

### 20.1 Decks and zones

`H.deck_of(hive, pos) -> 0..3`: `yl = pos.y - hive.y`; `yl >= -3` 0 (the surface), `>= -15` 1, `>= -26` 2, else 3.
`hive["zones"]` (world, written by `_found`): `{"deck": 0, "box": core AABB, "y": [oy - 3, oy + 20]}` and one per deck:
`{"deck": 1..3, "box": that deck's interior AABB (2.3), "y": band}`.

### 20.2 `inside(hive, pos, pad=0)` (`manager.py:139-143`)

Gen-2: true iff `pos` is in the surface zone (x, z within the core AABB +- pad, y within its band) or inside some room's
box (world; x, z +- pad; y from the room's floor - 1 to its top + 1), found through the same per-deck spatial hash of
boxes `seg_at` uses (19.1); gen-1: v1. So the land over the deep wings is **not** inside, even where it dips toward
deck 1's band (the cover check allows 5 below the floor): intruder logic (`alien_mind.py:116`, `:1221`), escapes
(`captive_mind.py:2441`, `:2906`), the home teleport (`alien_mind.py:957`) all read it unchanged. The deck zones (20.1)
stay for coarse readers; `hive["bounds"]` = their union AABB (horizontal readers).

### 20.3 Radii

`hive["r"]` = the farthest walkable cell's horizontal distance from the centre + 4: small 63, medium 66, large 66 (from
58.1 / 61.1 / 61.5 **(measured)**). `hive_at(pos, r=None)` uses `hive.get("r", HIVE_R)`; the broken-block alarm radius
`r + 8` (`manager.py:1444`), `cage_blame` `r + 16` (`hooks.py:350`), the hive list and places `"r"`; `hive["escaped_r"] =
max(140, r + 60)`; logistics' watch radius `max(96, r + 30)`; `hive["half"]` = half2 (18.1) for siting and the travel-spot
fallback.

### 20.4 Deck-aware activation (`manager._activation`, `:1134-1157`; the 88 cap kept)

For each hive person with a valid position: `d_h` = horizontal distance to the player; if the person's segment's room is
in `sees(player's room)` or on the player's deck: `d = d_h`, else `d = d_h + 40 * |deck index difference|` (the surface
counts as index 0). Candidates with `d < ACTIVE_R` (72), nearest first, up to `MAX_ACTIVE + HIVE_EXTRA` (88). `sees`
(plan, per room): every landing sees the other landings and the core (the column is open); the Bell-Well and both
galleries; the Sanguine Hall and its catwalk; the Paddock and the Hub (the window); the Loom Hall and the Atelier of
Hands (the glass); the courtyard and the Paddock (the light-shaft). So a player on deck 1's landing sees the Heart's
woman and the pacers; one in the Coil Hall does not pull the Catacomb's sleepers into the world. The near-beat radius
(220, horizontal) is unchanged.

### 20.5 Other layout readers

`travel_spot` (gate_out), the UFO pad (`a["pad"]`), display stands facing south (`gallery.py:37`): unchanged. Guard posts
(`alien_mind.py:406-414`) read `posts`. `H.level`/`H.waypoints` (no callers) are deleted with the v2 router.

### 20.6 The client's geometry (the plan message, CLIENT's I-1)

Sent per gen-2 hive on join and when the player first comes within 220 m (never for v1 hives), world coordinates:
`{t: 'hollow', kind: 'plan', hive, gen: 2, rot, ext: [x0, z0, x1, z1], surf: oy, decks: [{id: 1..3, y0: feet, y1: the
deck's highest ceiling}], wells: [{id: 'column', box, decks: [1, 2, 3]}, {id: 'light', box, decks: [1]}], portals: [{id,
box, a, b}], halls: [{id: room key, name, deck, box}], runs: [{id, type, deck, r, pts}], stations: [{dev, run, s}]}` -
for deck culling, the cutaway, the conduits and the capsules (CLIENT). Built from the plan meta by `manager` (a few tens
of KB a hive; the 110 KB meta of 17.4 holds it with room to spare).

---------------------------------------------------------------------------------------------------------------------

## 21. Tests

All in the repo's style (`tests/test_hive_gen.py`: a script, `FAILS` counter, `check(cond, key, what)`, `main()` returns
1/0, `python tests/<name>.py`). The walkers are the v1 test's own (`nav_reach` with the box as a parameter,
`back_reach`, `walkcheck_reach`, `light_map`), moved into `tests/hivewalk.py` so the v1 and v2 tests share them (the v1
test imports them back unchanged in behaviour). The prototype's `walk.py` is exactly that move.

### 21.1 v1 stays proved and pinned

* `tests/test_hive_gen.py`: untouched; it keeps building v1 through `hive_gen.build_hive` and passing.
* `tests/test_hive_v1_pin.py` (~3 s): sha1 over v1's output - sorted `(cell, bid, meta)`, tiles and device records
  (JSON, sorted keys) of `build_hive(seed, d, s)` for seeds 1234 and 77 x 5 doctrines x 3 sizes, and over
  `compile_hive(hive, plan)` for one hive at rot 0..3 - compared with `tests/data/hive_gen_v1.sha1`, written once at the
  commit that adds v2. Any change to v1's generator or stamp fails it.

### 21.2 `tests/test_hive_gen2.py` - the v2 blueprint (the prototype's `check.py` + `matrix.py`, ~60 s)

The matrix: 3 sizes x 5 doctrines x seeds (1234, 77) = 30 plans. For every plan:

| # | check | prototype result |
|---|---|---|
| a | `build_hive2` twice: identical grids (ids, meta arrays), tiles, meta (JSON-equal); a full build < 1.5 s | identical; 0.75-0.95 s |
| b | header `gen 2, w 60, d 60, skirt 6, seed, doctrine, size`; everything but `grid`/`tiles`/`columns` JSON-serialisable | - |
| c | extent: every defined cell inside `EXTENT_BOX[size]`; `plan["extent"]` = the tight box of defined cells (small -19..78 x -17..73, medium -28..87 x -21..81, large -33..87 x -21..81); y in [-39, 20]; every room inside its deck's band; outside the core + skirt no defined cell above -8 (the cover contract, 18.1) | holds |
| d | static (v1's `check_static` extended): every id real; tiles on blocks that take them; every anchor holds its block and an `hdev` tile matching its record; ids unique; `capacity` = slots of keeping devices; **per-kind counts == `table.count(kind, size, doctrine)` for the 33 new kinds and the v1 kinds**, slots per spec, fixtures 0 slots; every `fp` inside its room and holding no walked cell; every `sc` cell inside `fp` or on a standing cell; every anchor and every `plan["consoles"]` cell within 7 m (3D) of a reached standing cell (the panel distance, CONTROLS); `alcoves`, `stations`, `counts` consistent with the devices; display stands as v1 | counts exact on all 30 |
| e | lining: every open cell below 0 has six defined neighbours or neighbours the column rule writes (the land's own never touches an open cell) | 96,268 open cells (large), 0 bad |
| f | the walk (seed 1234 in full; seed 77's reach set must equal seed 1234's, dressing only): `nav_reach` from the gate's outside with the key over the grid's box; `back_reach`; walkcheck's reach; targets = every device stand, walk-in anchor and `walk` cell, pen inside/outside, vaults, gullets and docks, gate, pad, portal ends, posts, patrol points, spawn points of every deck, growth slots' stands, rest niches, the nexus: each a standing cell, reached, with a way back; no trapped cell; no hop; no nav-only or walkcheck-only cell (display plates excepted) | 29,675-34,105 cells per plan; device, pen, vault, gullet, gate, pad and portal targets all hold (posts, patrols, spawns and growth stands are added targets) |
| g | declared levels: every reached cell below 0 lies in a named room at one of its `floors` or stands on stairs (every carve is named: connectors are `kind: corridor` rooms; the prototype leaves 517 connector cells unnamed and the port names them) | 13,156 underground cells (large) |
| h | D7 rails: no reached cell has a 2-high opening beside it with a fall of 2 or more; no reached cell stands on bars; no duck spot (every reached cell has `nav.STAND_H` headroom) | 0, 0 and 0, all 15 doctrine x size (`rail_check.py --all`, `duck_check.py`) |
| i | keys and doors: without the key nothing inside the walls is reached from the gate; with the seal-doors locked no surface cell is reached from any deck-3 stand; with every interior door forced (air) the gate's inside is reached from every deck-3 stand; every pen with its door locked holds its captive (v1) | keyless from the gate: nothing inside the walls (all 30); from two deck-3 stands each in small and large: locked 8,316-12,700 cells, none above ground; forced: the gate reached. Pens: the v1 check, new here |
| j | light: the browser's flood (`light_map`) from the plan's emitters: no reached cell under 5 | 0 dark on all 30 |
| k | logistics geometry: every belt line runs cell to cell in flow order into its gullet, air over every belt cell; a vault beside deck 1's gullet (the others send by capsule); every gullet's stand and dock standing cells; tank boxes hold no walked cell and are lined; tube points never in a walked cell's 3-high headroom; growth alcoves carved, lined, `fp` empty | vaults, gullets, docks and growth stands reached (in f); the flow-order, tank and tube checks are new |
| l | the walk per deck is printed (cells per deck and level, nav and walkcheck seconds) | - |

Plus, once: unknown doctrine/size default as v1; `blocks=False` returns the same meta as `blocks=True` minus the grid.

### 21.3 `tests/test_hollow_route.py` - the portal graph and the legs (~25 s)

One plan per size (seed 1234; harvest and archive, which builds the most Tier C kinds):
* the graph: every reached cell maps to exactly one segment and `seg_at` agrees with the BFS assignment on every one of
  them; no segment longer than 24; with the key every segment is reachable from the gate's;
* routing per deck with **real `nav.PathSearch`** over the plan's world (the test's `World`): from the gate's outside to
  every device stand: every leg is found within its formula budget and the last leg ends at the stand; escapes
  (`key False, slack_ok True`, every door slack) from every deck-3 stand to the gate's inside: same; with the doors
  locked and not slack: `plan_route` returns None (the walker's fallback picks the nearest reachable seal-door); capsule
  legs appear only with `capsule True`; a called walk (`slack_ok False`) never crosses a door;
  prototype: 10-32 legs, worst leg 372 nodes, escape legs <= 40, 0 over budget;
* the cache: the same query twice returns the same legs from the cache; a door's slack change clears it.

A live walk (headless world, as `tests/test_hollow.py` builds one): a v2 hive founded with F6's job on test land; an
alien walks from the gate to a deck-3 stand by `HollowAction.route` and arrives within 120 s of game time; a captive with
the doors slack escapes to the gate; with the doors locked she ends at a seal-door; the path nodes expanded per tick never
exceed the world's 500.

### 21.4 `tests/test_hollow_site2.py` - siting (~5 s)

Synthetic `LandMap`/`WorldMap` stand-ins (columns from functions, segment lists by hand): flat land at 64 -> a site;
the floor at 50 -> refused "height"; a river 10 blocks beyond the core but across a deep wing -> refused "water"; a road
over a deep wing only -> accepted; a valley under a deck-1 wing (land below `oy + c + 3`) -> refused "cover"; a lost-age
site within `r * 1.65 + 8` of the extent -> "site"; two hives: centres at least `max(320, half_a + half_b + 64)` apart and
extents 16 apart; the F6 guard: each refusal reason, and acceptance where the rolled siting would refuse for a town.

### 21.5 End to end (`tests/test_hollow.py`, extended)

With hives now v2: the stamp puts every deck's device anchors and seal-doors into chunks generated afresh and into chunks
loaded when the hive was founded (through `StampQueue`); people come into the world on all decks (spawn per deck);
`inside()` per deck and the land over a wing not inside; activation keeps the 88 cap and prefers the player's deck and
the rooms it sees; save and reload keeps `gen 2`, re-derives the plan meta and does not restamp; a hive recorded as
gen 1 (an old save) restores and stamps exactly as before; F6 refuses with its reasons.

### 21.6 Running time

Prototype equivalents: the matrix (build, lining, both walks, keyless, counts) over 30 plans 51 s; the light flood
0.3-0.5 s a plan; the rail and headroom scans reuse the walk's cells (well under a second a plan); routing for one plan
6 s (20 routes with every leg searched); one plan's full check with light 2.7 s. Target: `test_hive_gen2.py` under 90 s
(rails, headroom and light on seed 1234 only: seed 77's geometry is identical), `test_hollow_route.py` under 40 s.

---------------------------------------------------------------------------------------------------------------------

## 22. File plan and order of work

### 22.1 Files

| file | change (owner LAYOUT unless noted) |
|---|---|
| `sentient/hollow/hive_gen.py`, `stamp.compile_hive` | unchanged (v1, pinned by 21.1) |
| `sentient/hollow/hive_gen2.py` (new, the public face) | `build_hive2`, `build_meta_and_cover`, `EXTENT_BOX`, `KIND_SHAPE`; imports the package below |
| `sentient/hollow/hive2/` (new package, ~2,600 lines ported from the prototype) | `grid.py` (Grid, views, shapes), `build.py` (Hive2: carve_spans, rails, runs, switchbacks, ramp2, masks_stair, lock_shaft, column, seal, lights, light_cover, walk, people), `deck1.py`, `deck2.py`, `deck3.py`, `common.py` (ring, spokes, niches, stations), `spots.py` (8.4 lists, doors, alcoves, tanks), `table.py` (8.3; ECONOMY reads it too), `graph.py` (segments, portals, links, zones, `sees`) |
| `sentient/hollow/stamp.py` | `compile_hive2` (column runs), `apply` gains the runs branch, `StampQueue`; v1 code paths untouched |
| `sentient/hollow/site.py` | `choose_site2` (18.2-18.4, sliced), `check_here2` (18.5); v1 `_choose` stays for nothing but its tests (siting runs only for new hives) |
| `sentient/hollow/route.py` (new) | `seg_at`, `plan_route`, the cache, `route_time`, the `LegWalk` mixin (19) |
| `sentient/hollow/manager.py` | `FoundJob`, `gen` dispatch (`_plan`, `_republish`, restore), meta at load from the worker, `deck_of`, zones / `inside` / `r` / `escaped_r` / `half`, deck-aware `_activation`, the plan message (16, 17.4, 20) |
| `sentient/hollow/alien_actions.py` | `route` -> `plan_route` for gen 2; patrols per deck (12.2, 19.4) |
| `sentient/hollow/captive_mind.py`, `holds.py`, `town_watch.py` | the walkers' call sites (19.4) |
| `sentient/world/blocks.py` | the K1 blocks and `hollow_socket` (8.5), append-only |
| `sentient/hollow/devices.py`, `kinds2` | ECONOMY / CONTROLS: read spec v2's `sc`, `fp`, `path`, `wheel`, `hub` (1) |
| `web/js/` | CLIENT: the plan message, deck culling, conduits (20.6) |
| `tests/hivewalk.py`, `test_hive_v1_pin.py`, `test_hive_gen2.py`, `test_hollow_route.py`, `test_hollow_site2.py`, `test_hollow.py` | 21 |
| `docs/hollow.md` | a "The factory below" section: decks, halls, the plans of Appendix A, how routing works |

### 22.2 Order of work (each step lands with its tests green)

1. Blocks K1 + `hollow_socket` (append-only): everything after needs their ids.
2. `tests/hivewalk.py` (the v1 test's walkers, moved) and `test_hive_v1_pin.py`: v1 frozen before anything moves.
3. `hive2` skeleton: grid, `carve_spans`, seal, column, towers, ramp2, Masks' Stair, lock shaft, the surface; walk;
   `test_hive_gen2.py` checks a, b, c, e, f, h, i, j on the skeleton (the prototype's `build_skeleton` stage).
4. Decks 1, 2, 3 with their devices (8.2) and the table (8.3), one deck per change; checks d, g, k.
5. Lights and the coverage pass, people, graph; `route.py` and `test_hollow_route.py` (static part).
6. `compile_hive2`, runs in `apply`, `StampQueue`, `FoundJob`; the manager's `gen` dispatch, restore with meta at load,
   F6 through the job (the stamping budgets of 17 measured in the test).
7. Siting v2 and `test_hollow_site2.py`.
8. Zones, `inside`, radii, deck-aware activation, the plan message.
9. The walkers' call sites; the live route test.
10. `test_hollow.py` end to end; docs.

Steps 3-5 need from ECONOMY only `KINDS2[kind]["slots"]` (until it lands, `table.py` carries the prototype's `SLOTS2`);
step 6 needs nothing from others; CLIENT can start on the plan message once step 8's shape (20.6, its own I-1) is
merged.

---------------------------------------------------------------------------------------------------------------------

## 23. Appendix A: ASCII plans (medium and large, every deck)

The prototype's renders (`plans.py`) of seed 1234, doctrine harvest (another doctrine changes only how many of a hall's
slots are filled: 8.3). Local coordinates, before the hive's rotation: x across (a `|` on the ruler every 10), z down
(the gate's side, z -1, at the top: north is up). Each deck's floor plan shows what a walker meets at the deck's feet
level; after it, each upper walking level of that deck (tiers, balconies, the mezzanine, catwalks, tower landings) is
rendered on its own, cropped to where it is walked.

Legend:

| char | meaning |
|---|---|
| `.` | a standing cell at this level (`:` over a grate, `,` over resin, `=` a belt) |
| `?` | a standing cell nobody reaches (D11: the gut bed in the column's foot, a rail's top) |
| `#` | solid (lining, walls, fill, slabs); blank: the land's own rock, never written |
| `\|` | bars (rails 1 or 2 high, pen bars) |
| `D` | a door (seal-doors, pen doors) |
| `^ > v <` | stairs at this level; the arrow points the way up (`^` north / up the page, `>` east) |
| `o` | open air with no floor under it (the column's core, shafts, the space beside a catwalk) |
| `~` `+` `/` | air here, a walkway above within 7 (`~` a deck, slab or grate floor, `+` another floor, `/` stairs) |
| `_` | air over something that is not a floor (a device's top) |
| `'` | a non-solid fixture (veins, wall lamps, chains) |
| `%` `!` `G` `V` | glass, conduit (pipes, the bed foot bars), gullet, vault |
| devices (anchor and slot cells) | `C` carousel, `T` tally, `n` shelfward, `c` censer, `B` carillon, `L` lavage, `R` drover, `k` consoler, `m` mimic, `x` lexicon, `I` ignition, `U` lung, `O` orrery, `s` spinneret, `t` thorn, `b` bellows, `w` bloom, `h` orchard, `a` arbour, `H` inmost, `l` lattice, `u` murmur, `g` galvanic, `M` stepmill, `y` galley, `Y` yoke, `p` palate, `z` somnarium, `e` mindseye, `i` mirrorhands, `@` throatway, `1` vigil, `N` ganglion; v1: `r` berth, `F` frame, `K` cocoon, `W` loom, `Q` memory, `d` cradle, `8` organ, `Z` dynamo, `A` maw, `j` vine, `E` echo, `S` skinvat, `q` rest niche, `X` nexus, `&` display stand, `P` pen |

### A.1 Medium (seed 1234, harvest)

```
=== medium d1 (feet -14): x -27..63 (columns), z -1..63 (rows)
            |         |         |         |         |         |         |         |         |   
  -1                           ###########
   0                          #...........#
   1                          #...........#                                   #############
   2                          #...........#  ########                        #.............#
   3                          #....///....# #........#      #                #.............#
   4                          #....^^^....# #q......q#   ###.###          ####.....&.......#
   5                         ##...........###........# ##.......##       #...D.Q...........#
   6                        #.n...........n.#........##...........#      #...D.............#
   7  ##################     ##...........###q......q#.............#     #...D.............#
   8 #.#######..........#   #.n...........n.#........#.............#     #vvv#.....&.......#
   9 #.#r#r#r#r#........#    ##...........###.......................#     ####.............#
  10 #.#+#+#+#+#........#   #.n...........n.#q......q.....I...I.....#        #.............#
  11 #..................#    ##...........###.......................#        #.............#
  12 #..................#   #.n...........n.#...............#........#       #.E...&.......#
  13 #..................#    ##...........###q......q...............#        #.........#####
  14 #..................#   #.n...........n.#.............I...I.....#        #.........#####
  15 #..................#    ##...........###.......................#        #.........#####
  16 #..................#   #.n...........n.#q......q#.............#         #.S.......#####
  17 #..................#    ##...........###........#.............#         #.........#///#
  18 #..................#   #.n...........n.#........##...........#          #.........#^^^#
  19 #..................#    ##...........###q......q# ##.......##           #.............#
  20 #..................#   #.n...........n.#........#   ###....#            #.............#
  21 #.#+#+#+#+#........#    ##...........###........####  #....#       ###################
  22 #.#r#r#r#r#........#   #.n...c.......n.###....###...###..U.#####  #.................#
  23 #.#########........#    ##...........##  #....# #.j.#..........N# #.................######
  24  ############...###    #.n...........n.# #....# #......::::.....# #.......................#
  25             #...#       ##...........##  #....#  ##...:||||:....# #....................L..#
  26             #...##########...........#  #k....## #U..:|oooo|:..U# #.......................#
  27             #........................####.....#1##..:|oooooo|:..###.................#.....#
  28             #......................................:|oooooooo|:.....................#.#.#.#
  29             #......................................:|oooooooo|:.....................#.....#
  30             #..................B...................:|oooooooo|:.....................#.#.#.#
  31             #......................................:|oooooooo|:.....................#.....#
  32     #########...##########...........###.......1....:|oooooo|:......................#.#.#.#
  33    #..............#      #...........# #DDD....#k.U..:|oooo|:..U....................#.....#
  34    #..............#      #...........# #.......###....:||||:.........################.#.#.#
  35    #||D||||D|||D||#     ##...........###.......# #.....::::..........###            #.....#
  36    #|,,,||,,,|,,,|#    #...............#...####  ##..........#.j.....D.>#           #.#.#.#
  37    #|,P,||,P,|,Pc|#     ##...........###^^^#      #####..U.###.......D.>#           #.....#
  38    #|,,,||,,,|,,,|#    #...............#ooo#          #....#  #......D.>#           #.#.#.#
  39    #||||||||||||||#     ##...........###ooo#          #....# #1......### #####      #.....#
  40     ##############     #...............#ooo#          #....#  #......#  #.....#     #.#.#.#
  41                         ##...........#######          #....#  #......#  #.....#     #.....#
  42                        #...............####         ##......## ######   #.....#  ## #.#.#.#
  43                         ##...........##            #.....R....#       ##.......##.k##.....#
  44                        #...............#          #...||..||...#     #.............#......#
  45                         ##...........##          #..||......||..#   #.............#.......#
  46                        #.....c.........#         #..|........|..#   #.............#.....##
  47                         ##...........##         #..|..........|..# #......###...........#
  48                        #...............#        #..|..........|..# #.....#####.....##DDD#
  49                         ##...........##         #..|..........|..# #....#######....##...#
  50                        #...............#        #..|..........|..##.....###C###.....#...#
  51                         ##...........##         #..|..........|..# #....#######....##^^^#
  52                        #...............#        #..|..........|..# #.....#####.....##ooo#
  53                         ##...........##          #..|........|..#  #......###......##ooo#
  54                        #...............#         #..||......||..#   #.............# #ooo#
  55                         ##...........##           #...||..||...#    #.............# #####
  56                          #....vvv....#             #..........#     #@...........#   ###
  57                          #....///....#              ##......##       ###.......##
  58                          #...........#                ######            #.....#
  59                          #...........#                                  #.....#
  60                          #...........#                                  #.....#
  61                           ###########                                   #..T..#
  62                                                                         #.....#
  63                                                                          #####

=== medium d1 upper level (feet -8, 42 walked cells): x 40..60, z 0..40
     |         |         |
   0 
   1       #############
   2      #oooooooo|...G#
   3      #oooooooo|...V#
   4      #oooooooo|...V#
   5      #oooooooo|...V#
   6      #oooooooo|...V#
   7      #oooooooo|...V#
   8   ####oooooooo|...V#
   9  #####oooooooo|...V#
  10  #ooo#oooooooo|...V#
  11  #ooo#oooooooo|...V#
  12  #ooo#oooooooo|...V#
  13  #vvv#ooooooooo#^^^#
  14 ##vvv#ooooooooo#ooo#
  15 ######ooooooooo#ooo#
  16 ######ooooooooo#ooo#
  17 ######ooooooooo#ooo#
  18 ######ooooooooo#ooo#
  19      #ooooooooooooo#
  20      #ooooooooooooo#
  21 ###################
  22 ooooooooooooooooo#
  23 ooooooooooooooooo####
  24 ooooooooooooooooo##oo
  25 ooooooooooooooooo##oo
  26 ooooooooooooooooo##oo
  27 ooooooooooooooooo##oo
  28 ooooooooooooooooo##_o
  29 ooooooooooooooooo##oo
  30 ooooooooooooooooo##_o
  31 ooooooooooooooooo##oo
  32 ooooooooooooo///o##_o
  33 ooooooooooooo///o##oo
  34 oo#################_o
  35 oo#  ######      ##oo
  36 oo# ##ooo>>#     ##_o
  37 oo# ##ooo>>#     ##oo
  38 oo# ##ooo>>#     ##_o
  39 oo#  ######      ##oo
  40 oo#  #######     ##_o

=== medium d1 upper level (feet -11, 432 walked cells): x -5..60, z -2..62
          |         |         |         |         |         |         |
  -2 
  -1     ###########
   0    #...........#
   1    #...........#                                   #############
   2    #..||^^^||..#  ########                        #oooo'oooo'~~o#
   3    #..|?ooo?|..# #o'oooo'o#      #                #ooooooooo~~~o#
   4    #..|ooooo|..# #'ooooooo#   ###'###          ####ooooooooo~~~'#
   5   ##..|ooooo|..###oooooooo# ##oo'oooo##       #ooooooooooooo~~~o#
   6  #....|ooooo|....#oooooooo##ooooooooooo#      #ooooooooooooo~~+o#
   7   ##..|ooooo|..###ooooooo'#ooooooooooooo#     #ooooooooooooo~~~o#
   8  #....|ooooo|....#oooooooo#oooooooooooo'#     #ooo#ooooooooo~~~o#
   9   ##..|ooooo|..###'oooooooooooooooooooooo#    #ooo#ooooooooo~~~'#
  10  #....|ooooo|....#ooooooooooooooooooooooo#    #vvv#ooooooooo+~~o#
  11   ##..|ooooo|..###ooooooooooooooooooooooo#    #vvv#'oooooooo~~~o#
  12  #....|ooooo|....#oooooooooooooooooooooooo#    ####ooooooooo'~~o#
  13   ##..|ooooo|..###ooooooooooooooooooooooo#        #oooooooo'#####
  14  #....|ooooo|....#'oooooooooooooooooooooo#        #ooooooooo#//'#
  15   ##..|ooooo|..###ooooooooooooooooooooooo#        #ooooooooo#^^^#
  16  #....|ooooo|....#oooooooo#ooooooooooooo#         #ooooooooo#^^^#
  17   ##..|ooooo|..###ooooooo'#ooooooooooooo#         #ooooooooo#ooo#
  18  #....|ooooo|....#oooooooo##o'ooooooooo#          #oooooooo'#ooo#
  19   ##..|ooooo|..###'ooooooo# ##ooooooo##           #oooooooooooo'#
  20  #....|ooooo|....#oooooooo#   ###oooo#            #o'oooo'oooo'o#
  21   ##..|ooooo|..###oooooooo####  #ooo'#       ###################
  22  #....|ooooo|....###'ooo###ooo###oooo#####  #'oooo'oooo'oooo'o#
  23   ##..|||||||..##  #oooo# #oj'#oooooooo#### #ooooooooooooooooo####
  24  #....|.....|....# #ooo'# #o'ooooooooooo### #oooooooooooooooooo'oo
  25   ##...........##  #oooo#  ##oooooooooooo## #ooooooooooooooooooooo
  26 ####...........#  ##oooo## #ooooooooooooo'# #ooooooooooooooooooooo
  27 'oo|.....|.....#####'ooo####oooooooooooooo###'oooooooooooooooo#ooo
  28 ooo|...||o||...|ooo'oooo'ooooooooooooooooooo'ooooooooooooooooo#o#o
  29 ooo|...|ooo|...|oooooooooooooooooooooooooooooooooooooooooooooo#'oo
  30 ooo|...|ooo|...|oooooooooooooooooooooooooooooooooooooooooooooo#o#o
  31 o'o|...||o||...|'ooooooooo'oooooooooooooooooooooooooooooooooo'#ooo
  32 ####.....|.....###ooooooo###oooooooooooooooooooooooooooooooooo#o#o
  33    #...........# #oooooo'###ooooooooooooooooooooo'oooo'oooo'oo#ooo
  34    #...........# #'oooooo####oooooooooooooooooo################'#o
  35   ##...........###oooo'oo# ###ooooooooooooooooo######         #ooo
  36  #....|.....|....#ooo####  ####'ooooooo#ojooooooooo>>#        #o#o
  37   ##..|||||||..###ooo#      #####oooo###'oooooooooo>>#        #ooo
  38  #....|ooooo|....#####          #oooo#  #oooooooooo>>#        #o#o
  39   ##..|ooooo|..## ###           #'ooo# ##oooooo#########      #'oo
  40  #....|ooooo|....#              #oooo#  #oooooo#  #ooooo#     #o#o
  41   ##..|ooooo|..##               #ooo'#  #'oooo'#  #ooooo#     #ooo
  42  #....|ooooo|....#            ##oooooo## ######   #oooo'#  ## #o#o
  43   ##..|ooooo|..##            #ooooooooo'#       ##ooooooo######ooo
  44  #....|ooooo|....#          #oooooooooooo#     #'ooooooooo'###oooo
  45   ##..|ooooo|..##          #oooooooooooooo#   #'oooooooooooo#ooooo
  46  #....|ooooo|....#         #ooooooooooooo'#   #ooooooooooooo#'oooo
  47   ##..|ooooo|..##         #oooooooooooooooo###oooooooooooooo'ooooo
  48  #....|ooooo|....#        #oooooooooooooooo%%%ooooooooooooooo##ooo
  49   ##..|ooooo|..##         #oooooooooooooooo%%%ooooooooooooooo##ooo
  50  #....|ooooo|....#        #'ooooooooooooooo%%%oooooooooooooooo#ooo
  51   ##..|ooooo|..##         #oooooooooooooooo%%%ooooooooooooooo##ooo
  52  #....|ooooo|....#        #oooooooooooooooo%%%oooooooooooooo'#####
  53   ##..|ooooo|..##          #oooooooooooooo####ooooooooooooooo# ###
  54  #....|ooooo|....#         #'ooooooooooooo#   #ooooooooooooo#
  55   ##..|ooooo|..##           #oooooooooooo#    #'oooooooooooo#
  56    #..|ooooo|..#             #o'oooooooo#     ##ooooooooooo#
  57    #..|?ooo?|..#              ##ooo'oo##       ###'oooooo##
  58    #..||vvv||..#                ######            #ooooo#
  59    #...........#                                  #ooooo#
  60    #...........#                                  #ooooo#
  61     ###########                                   #'oooo#
  62                                                   #oooo'#

=== medium d2 (feet -25): x -28..87 (columns), z -20..80 (rows)
             |         |         |         |         |         |         |         |         |         |         |       
 -20                                                      ##########
 -19                                                  #  #..........##
 -18                                                 #!##!..!..!..!..!#
 -17                                               ###8..8..8..8.......####
 -16                                              #........................#
 -15                                              #........................#
 -14                                              #........................#
 -13                                              #........................###
 -12                                              #..........................u#
 -11                                              #.........#.....#...........#
 -10                                              #........................###
  -9                                              #........................#
  -8                                              #............X...........#
  -7                                              #........................#
  -6                                              #........................#
  -5                                              #.........#.....#........#                     ##############
  -4                                               ##....................##                     #..............#
  -3                                                 #.......DDDD.......#                       #.q..q..q..q..q#
  -2                                             ###  #................#                        #..............#
  -1                                            #...# #................#                        #..............#
   0                                            #...# ###............###                        #..............#
   1                                            #...##..................###                     #..............#
   2                                             ##........................##                   #..............#
   3                                           ##............................##                 #..............#
   4                                          #...........###....###...........#                #.q..q..q..q..q####
   5                                        ##........####  #....#  ####........##              #..............####
   6                                       #........##      #....#      ##........#              ####....##########
   7                                      #.......##        #....#        ##.......#           ######....##########
   8                                     #......##          #....#          ##......#         #................####
   9                                    #......#            #....#            #......#        #................####
  10                                   #......#             #....#             #......#       #............=...####
  11                                  #......#              #....#              #......#      #............=F..#########
  12                                  #.....#              #1....1#              #.....#      #.#O.........=!..#........#
  13                                 #.....#                #....#                #.....#     #.....///....=!..#.s......#
  14                                #.....#                 #....#                 #.....#    #.....^^^+...=F..#........#
  15                                #....#                  #....#                  #....# ####............=!..#........#
  16                               #.....#                  #....#                  #.....#...#.#O.........=!..#.s......#
  17                               #....#                   #....#                   #....#...#............=F...........#
  18                              #.....#                   #....#                   #........#............=!...........#
  19                              #....#                    #....#                    #....####............=!....s......#
  20             ###############  #....#                    #....#                    #....#  #.#O.........=F..#........#
  21       ###  #...............##....#                     #....#                     #....# #............=!..#........#
  22      #...# #.##.,....,.....##....#                 #####....##                    #....# #............=!..#........#
  23      #...# #.##,#...,.#..,.##....#                ##..........#                   #....# #............=F..#........#
  24    ##....###..,.t..,..t.,..##....#                #.....::::...#                  #....# #.#O.........=!..#........#
  25   #........#.,....,....,...#....#                 #....:||||:...#                  #....##............=!..#........#
  26  #._w............,....,....#....#                 #...:|ooo|@:...#                 #....##............=F..#########
  27  #..............,....,.....#....###################..:|ooooo||:..###################....##............=!..#########
  28  #.............,....,....,..........................:|oooooooo|:......................................=!..#........#
  29 #.............,....,....,...........................:|oooooooo|H......................................=F..#._b.....#
  30  #...........,....,....,............................:|oooooooo|:......................................=!..#........#
  31  #...............,....,.............................:|oooooooo|:......................................=!..#._b.....#
  32  #..............,....,.....#....#########DDD.DDD###..:|oooooo|:..###################....##............=F..#........#
  33   #_w......#...,....,....,.#....#       #.......# #...:|oooo|:...#                 #....##............=!...._b.....#
  34    ##....###..,....,....,..#....#       #.......#  #...:||||:...#                  #....##............=!...........#
  35      #...# #.,..t.,...t,...##....#      #.......#   #...::::...#                  #....# #............=....._b.....#
  36      #...# #....#,....#....##....#      #.......#    #........#                   #....# #............=!..#........#
  37      #...# #....,....,.....##....#      #^^^#...#     ##....##                    #....# #............=!..#._b.....#
  38       ###  #...............##....#      #ooo#vvv#      #....#                     #....# #.....vvv+...=...#........#
  39             ###############  #....#     #ooo####       #....#                    #....#  #.....///....=!..#........#
  40                            ###....#     #ooo#          #....#                    #....#  #............=!..#........#
  41                           #........#    #####          #....#                   #.....#  ###..........=...#........#
  42                           #...#....#     ###           #....#                   #....#   ###..........=...#........#
  43                           #...#.....#                  #....#                 ##.....#####............G...#........#
  44                            ### #....#                  #....#                #.....D......................#........#
  45                                #.....#                 #....#                #.....D.........############# ########
  46                                 #.....#                #....#                #.....D.........#
  47                                  #.....#               #....#               #......D.........#
  48                                  #......#             #1....1#             #......##.........#
  49                                   #......#             #....#             #......#  ##.......#
  50                                    #......#            #....#            #......#    #.......#
  51                                     #......##          #....#          ##......#     #^^^#...#
  52                                      #.......##        #....#        ##.......#      #ooo#vvv#
  53                                       #........##      #....#      ##........#       #ooo####
  54                                        ##........####  #....#  ####........##        #ooo#
  55                                          #...........###....###...........#          #####
  56                                           ##............................##            ###
  57                                             ##........................##
  58                                               ###..................##...#
  59                                                  ####..........#### #...#
  60                                                    #####....###     #...#
  61                                   #################.@###....#############
  62                                  #.......................................#
  63                                  #.##d...d..........................d....#
  64                                  #.##....................................#
  65                                  #.......................................#
  66                                  #..........h.............h..............#
  67                                  #.......................................#
  68                                  #........h...h.........h...h............#
  69                                  #..........#.............#..............#
  70                                  #........h...h.........h...h............#
  71                                  #.......................................#
  72                                  #..........h.............h..............#
  73                                  #.......................................#
  74                                  #.......................................#
  75                                  #.......................................#
  76                                  #.......................................#
  77                                   ###....########....##########....######
  78                                     #._a.#      #....#        #....#
  79                                     #.a..#      #....#        #....#
  80                                      ####        ####          ####

=== medium d2 upper level (feet -20, 222 walked cells): x 11..72, z 6..61
              |         |         |         |         |         |  
   6 #o~~~~~###      ######      ###~~~+~~##              #########
   7 ooq~~### q      ######        ###~+~~~##           ###########
   8 ~o~~##          ######          ##o~~~~~&         #.........|o
   9 oo+#            ######            #~~~~~~#        #.........|o
  10 ~#q      q     I###I##             ##~~~~##       #....|^^^|oo
  11 ##              ######              ##~~~~##      #....|ooo?oo
  12 #               ######              E##~&~~#      #....|oooooo
  13   q      q      ######                #~~~~~#     #....|oooooo
  14                I###I##                 #~+~~##    #....|oooooo
  15                 ######                  #~~~o#    #....|oooooo
  16   q      q      ######              S   ##~~o######....|oooooo
  17                 ######                   #~~oo#####....|oooooo
  18                 ######                   ##~o/#####....|oooooo
  19   q      q      ######                    #~~~~#  #....|oooooo
  20                 ######                    #~~~~#  #....|oooooo
  21                 ######                     #ooo## #....|oooooo
  22                ##+~U~##                    #~~oo# #....|oooooo
  23               #~~~~~~~~# N                 #~~oo# #....|oooooo
  24              #~~~~~~~+~~#                  ##~+~# #....|oooooo
  25             #~+~~oooo~~~~#                  #~+~#L#....|oooooo
  26    k       #U~~~oooooo~~~U#                 #~+~~##....|oooooo
  27 #########1##~~~oooooooo~~+###################~o~~##....|oooooo
  28 ###########~~~oooooooooo~~~##################~o~o##....|oooooo
  29 ###########++~oooooooooo~~~##################~o~~##....|oooooo
  30 ###########~~~oooooooooo~~~##################~o~o##....|oooooo
  31 ###########~~~oooooooooo~~~##################~o+~##....|oooooo
  32 #########1##~~~oooooooo~~~###################~o~o##....|oooooo
  33   ####### k#U~~~oooooo~~~U#                 #+o~~##....|oooooo
  34   #######   #~~~~oooo~~~~#                  #oo~###....|oooooo
  35   ### ###    #~~~~~~~~~~#                  ##oo~# #....|oooooo
  36   ### ###     #~~~~+~~~#                   #ooo~# #....|oooooo
  37   ### ###      ##~~U~##                    #ooo~# #....|oooooo
  38      #####      ######                     #ooo## #....|oooooo
  39      #ooo#      ######  1                 #oooo#  #....|oooooo
  40      #ooo#      ######                    #oooo#  #....|oooooo
  41   ####ooo#      ######                   ##ooo##  #....|ooo?oo
  42  #^^^#vvv#      ######                   #oooo#   #....|vvv|oo
  43  #.......#      ###R##                  ##o~k##   #.........|o
  44  #.......#      ######                 ##~~+~######.........|o
  45  #.......#      ######                 #~~~~##################
  46   #######       ######                #~~~+~##########
  47 #               ######               ##~~~~###########
  48 ##              ######              ##oo~~## #########
  49 o##             ######             ##oooo##    ### ###
  50 ~oo#            ######            #ooCooo#     ### ###
  51 oooo##          ######          ##oooooo#      ### ###
  52 ~oooo###        ######        ###~~ooo##          #####
  53 #oooooo###      ######      ###~~~~~o##           #ooo#
  54 ##oooooooo####  ######  ####ooo~~~~~##            #ooo#
  55   ##ooooooooo############oooooo~~~##           ####ooo#
  56    ###oooooooo~~~~~~~~+~ooooooo@###           #^^^#vvv#
  57      ###oooooooo+~~~~~oooooooo###             #.......#
  58        ####oooooooooooooooo######             #.......#
  59           #####oooooooo#####  ###             #.......#
  60               ##########      ###              #######
  61 ##################################   T

=== medium d3 (feet -36): x -25..86 (columns), z -21..81 (rows)
          |         |         |         |         |         |         |         |         |         |         |      
 -21                                  ######################################
 -20                                 #!#!#!#!#!#!#!#!#!#!#!#!#!#!#!#!#!#!#!##
 -19                          ########.....!..!..!..!.......................#
 -18                         #.###...#.....W..W..W..W.......................#
 -17                         #......##......................................######
 -16                         #.......#......................................#.....#
 -15                         #..e...##......................................#.....#
 -14                         #.......#......................................#.....#
 -13                         #......##......................................#.....#
 -12                         #.......#.G=============================.......#.....#
 -11                         #......#.......................................#.....#
 -10                         #..............................................#.....#
  -9                         #................................................####
  -8                         #.......#........................................#
  -7                          ########........................................#
  -6                                 #......................................##
  -5                                 #......................................#
  -4                                  ####################....##############
  -3                                                     #....#
  -2                                          ###        #....#
  -1                                         #...#     ###....###
   0                                         #...# ####..........####
   1                                         #...##..................###
   2                                          ##........................##
   3                                        ##............................##                ########################
   4                                       #...........###....###...........#              #........................#
   5  ######################             ##........####  #....#  ####........##            #........................#
   6 #......................#           #........##      #....#      ##........#           #......................g.#
   7 ###....................#          #.......##        #....#        ##.......#          #........................#
   8 ###....................#         #......##          #....#          ##......#         #......................g.#
   9 #......................#        #......#            #....#            #......#        #........................#
  10 #......................#       #......#             #....#             #......#       #......................g.#
  11 #....y.y.y.y...........#      #......###########    #....#   ############......#      #........................#
  12 #......................#      #.....#.q.q.q.q...#  #......# #............#.....#      #......................g.#
  13 #...############.......#     #.....##...........#   #....#  #............##.....#     #...........Z............#
  14 #......................#    #.....# #...........#####....#  #............# #.....#    #......................g.#
  15 #....y.y.y.y...........#    #....#  #....................#  #............#  #....# ####........................#
  16 #......................#   #.....#  #....................#  #...MMMMMM...#  #.....#...#......................g.#
  17 #......................#   #....#   #....................#  #...######M..#   #....#...#........................#
  18 #......................#  #.....#   #....................#  #...#######..#   #........#......................g.#
  19 #......................#  #....#    #...........#####....#  #............#    #....####........................#
  20 #......................#  #....#    #...........#   #....####............#    #....#  #......................g.#
  21 #......................# #....#     #.q.q.q.q...#   #....#...............#     #....# #........................#
  22  ################....##  #....#      ###########   ##....#...............#     #....# #........................#
  23                 #....#   #....#                   #......................#     #....# #......................#.#
  24                 #....#   #....#                  #...::::................#     #....# #........................#
  25                 #....#  #....#                  #...:||||:.....##########       #....##........................#
  26                 #....#  #....#                 #...:|???|.:...#                 #....##........................#
  27                 #....####....###################..:|?????||:..###################....##........................#
  28                 #....#...........................:|????????|:..................................................#
  29                 #....#...........................:|????????|:..................................................#
  30                 #....#...........................p|????????|:..................................................#
  31                 #....#...........................:|????????|:..................................................#
  32                 #....####....#############DDD###..:|??????|:..###################....##........................#
  33  ################....## #....#           #...# #...:|????|:.....#               #....##........................#
  34 #......................##....#           #...# #....:||||:......#               #....##........................#
  35 ###....................# #....#          #...# #.....::p:.......#              #....# #........................#
  36 ###....................# #....#####      #...# #N...............########       #....# #........................#
  37 #......................# #....#....#     #...#  #####....#............###      #....# #........................#
  38 #....Y#####Y#####Y.....# #....#....#     #vvv#      #....#............###      #....# #........................#
  39 #......................####........#      ###       #....#####..........#     #....#  #........................#
  40 #..................................#                #....#   #...j......#     #....#  #........................#
  41 #..................................#                #....#   #..........#    #.....#  #........................#
  42 #..................................#                #....#   #..........#    #....#   #........................#
  43 #..................................#                #....#   #..........#  ##.....#####........................#
  44 #....Y#####Y#####Y.....######....##                 #....#   #.......j..# #.....D.........#####################
  45 #......................#    #.....#                 #....#   #..........# #.....D.........#
  46 #......................#     #.....#                #....#   #..........# #.....D.........#
  47 #......................#      #.....#               #....#    ########## #......D.........#
  48 #......................#      #......#              #....#              #.......D.........#
  49 #......................#       #......#             #....#             #......#########...#
  50 #......................#        #......#            #....#            #......#        #...#
  51 #......................#         #......##          #....#          ##......#         #...#
  52 #......................#          #.......##        #....#        ##.......#          #vvv#
  53 #......................#           #........##      #....#      ##........#            ###
  54 #......................#            ##........####  #....#  ####........##
  55 #......................#              #...........###....###...........#
  56  ######################                ##............................##
  57                                          ##........................##
  58                                            ###..................##...#
  59                                               ####..........#### #...#
  60                                                   ###....###     #...#
  61                                ######################....#######################
  62                               #..........................#......................#
  63                               #......................#####......................#
  64                               #.................................................#
  65                               #...z.z.z.z..z.z.z.z..............................#
  66                               #..._._._._.._._._._............K....K....K....K..#
  67                               #.................................................#
  68                               #......................#####......................#
  69                               #......................#   #......................#
  70                               #......................#   #......................#
  71                               #......................#   #......................#
  72                               #......................#   #......................#
  73                               #......................#   #......................#
  74                               #......................#   #....K.................#
  75                                ######################    #......................#
  76                                                          #......................#
  77                                                          #......................#
  78                                                          #......................#
  79                                                          #......................#
  80                                                          #......................#
  81                                                           ######################

=== medium d3 upper level (feet -31, 48 walked cells): x 11..66, z 40..61
              |         |         |         |         |      
  40      #ooo#      ######   #ooojoooooo#     #~~~~#  #~~~~~
  41   ####ooo#      ######   #oooooooooo#    ##~~~##  #oo+~~
  42  #^^^#vvv#      ######   #oooooooooo#    #~~~+#   #oo~~~
  43  #.......#      ######   #oooooooooo#   ##~~~##   #+++~~
  44  #.......#      ######   #ooooooojoo#  ##~~~~###########
  45  #.......#      ######   #oooooooooo#  #~~~~##########
  46   #######       ######   #oooooooooo# #~~~+~##########
  47 #               ######    ########## ##~~~~###########
  48 ##              1####1              ##~~~~############
  49 ~##             ######             ##~~~~##        ###
  50 ~~~#            ######            #~~~~+~#         ###
  51 ~~~~##          ######          ##~~~~~~#          ###
  52 +~~~~###        ######        ###~~~~~##          #####
  53 #~~~~~~###      ######      ###~~~~~~##           #ooo#
  54 ##~~~~~~~~####  ######  ####~~~~~~~+##            #ooo#
  55   ##+~~~~~~+~############~~~~+~~~~##           ####ooo#
  56    ###~~~~~~~~~~~~~~~~+~~~~~~~~~###           #^^^#vvv#
  57      ###+~~~~~~+~~~~~~~~~~~~~~###             #.......#
  58        ####~~~~~~~~~~~~~~~+######             #.......#
  59           #####~~~~+~~~#####  ###             #.......#
  60               ##########      ###              #######
  61 #############@##############################

```

### A.2 Large (seed 1234, harvest)

```
=== large d1 (feet -14): x -27..63 (columns), z -1..63 (rows)
            |         |         |         |         |         |         |         |         |   
  -1                           ###########
   0                          #...........#
   1                          #...........#                                   #############
   2                          #...........#  ########                        #.............#
   3                          #....///....# #........#      #                #.........m%..#
   4                          #....^^^....# #q......q#   ###.###          ####.....&.......#
   5                         ##...........###........# ##.......##       #...D.Q.......m%..#
   6                        #.n...........n.#........##...........#      #...D.............#
   7  ##################     ##...........###q......q#.............#     #...D.............#
   8 #.#######..........#   #.n...........n.#........#.............#     #vvv#.....&.......#
   9 #.#r#r#r#r#........#    ##...........###.......................#     ####.............#
  10 #.#+#+#+#+#........#   #.n...........n.#q......q.....I...I.....#        #..........x..#
  11 #..................#    ##...........###.......................#        #.............#
  12 #..................#   #.n...........n.#...............#........#       #.E...&.......#
  13 #..................#    ##...........###q......q...............#        #.........#####
  14 #..................#   #.n...........n.#.............I...I.....#        #.........#####
  15 #.#+#+#+#+#........#    ##...........###.......................#        #.........#####
  16 #.#r#r#r#r#........#   #.n...........n.#q......q#.............#         #.S...&...#####
  17 #.#########........#    ##...........###........#.............#         #.........#///#
  18 #..................#   #.n...........n.#........##...........#          #.........#^^^#
  19 #..................#    ##...........###q......q# ##.......##           #.............#
  20 #..................#   #.n...........n.#........#   ###....#            #.............#
  21 #.#+#+#+#+#........#    ##...........###........####  #....#       ###################
  22 #.#r#r#r#r#........#   #.n...c.......n.###....###...###..U.#####  #.................#
  23 #.#########........#    ##...........##  #....# #.j.#..........N# #.................######
  24  ############...###    #.n...........n.# #....# #......::::.....# #.......................#
  25             #...#       ##...........##  #....#  ##...:||||:....# #....................L..#
  26             #...##########...........#  #k....## #U..:|oooo|:..U# #.......................#
  27             #........................####.....#1##..:|oooooo|:..###.................#.....#
  28             #......................................:|oooooooo|:.....................#.#.#.#
  29             #......................................:|oooooooo|:.....................#.....#
  30             #..................B...................:|oooooooo|:.....................#.#.#.#
  31             #......................................:|oooooooo|:.....................#.....#
  32     #########...##########...........###.......1....:|oooooo|:......................#.#.#.#
  33    #..............#      #...........# #DDD....#k.U..:|oooo|:..U....................#.....#
  34    #..............#      #...........# #.......###....:||||:.........################.#.#.#
  35    #||D||||D|||D||#     ##...........###.......# #.....::::..........###            #.....#
  36    #|,,,||,,,|,,,|#    #...............#...####  ##..........#.j.....D.>#           #.#.#.#
  37    #|,P,||,P,|,Pc|#     ##.....L.....###^^^#      #####..U.###.......D.>#           #.....#
  38    #|,,,||,,,|,,,|#    #......#.#......#ooo#          #....#  #......D.>#           #.#.#.#
  39    #||||||||||||||#     ##...........###ooo#          #....# #1......### #####      #.....#
  40     ##############     #......#.#......#ooo#         #1....1# #......#  #.....#     #.#.#.#
  41                         ##...........#######          #....#  #......#  #.....#     #.....#
  42                        #......#.#......####         ##......## ######   #.....#  ## #.#.#.#
  43                         ##...........##            #.....R....#       ##.......##.k##.....#
  44                        #......#.#......#          #...||..||...#     #.............#......#
  45                         ##...........##          #..||......||..#   #.............#.......#
  46                        #.....c.........#         #..|........|..#   #.............#.....##
  47                         ##...........##         #..|..........|..# #......###...........#
  48                        #...............#        #..|..........|..# #.....#####.....##DDD#
  49                         ##...........##         #..|..........|..# #....#######....##...#
  50                        #...............#        #..|..........|..##.....###C###.....#...#
  51                         ##...........##         #..|..........|..# #....#######....##^^^#
  52                        #...............#        #..|..........|..# #.....#####.....##ooo#
  53                         ##...........##          #..|........|..#  #......###......##ooo#
  54                        #...............#         #..||......||..#   #.............# #ooo#
  55                         ##...........##           #...||..||...#    #.............# #####
  56                          #....vvv....#             #..........#     #@...........@#  ###
  57                          #....///....#              ##......##       ###.......###
  58                          #...........#                ######            #.....#
  59                          #...........#                                  #.....#
  60                          #...........#                                  #.....#
  61                           ###########                                   #..T..#
  62                                                                         #.....#
  63                                                                          #####

=== large d1 upper level (feet -8, 447 walked cells): x -5..60, z -2..62
          |         |         |         |         |         |         |
  -2 
  -1     ###########
   0    #...........#
   1    #...........#                                   #############
   2    #^^|||||||..#                                  #oooooooo|...G#
   3    #oo|ooooo|..#  ########       #                #oooooooo|...V#
   4    #oo?ooooo|..#  ########    #######             #oooooooo|...V#
   5   ##|||ooooo|..## ########  ##ooooooo##           #oooooooo|...V#
   6  #....|ooooo|....######### #ooooooooooo#          #oooooooo|...V#
   7   ##..|ooooo|..## #########ooooooooooooo#         #oooooooo|...V#
   8  #....|ooooo|....##########ooooooooooooo#      ####oooooooo|...V#
   9   ##..|ooooo|..## ########ooooooooooooooo#    #####oooooooo|...V#
  10  #....|ooooo|....#########ooooooooooooooo#    #ooo#oooooooo|...V#
  11   ##..|ooooo|..## ########ooooooooooooooo#    #ooo#oooooooo|...V#
  12  #....|ooooo|....#########ooooooooooooooo##   #ooo#oooooooo|...V#
  13   ##..|ooooo|..## ########ooooooooooooooo#    #vvv#ooooooooo#^^^#
  14  #....|ooooo|....#########ooooooooooooooo# ####vvv#ooooooooo#ooo#
  15   ##..|ooooo|..## ########ooooooooooooooo##########ooooooooo#ooo#
  16  #....|ooooo|....##########ooooooooooooo# #########ooooooooo#ooo#
  17   ##..|ooooo|..## #########ooooooooooooo# #########ooooooooo#ooo#
  18  #....|ooooo|....######### #ooooooooooo#   ########ooooooooo#ooo#
  19   ##..|ooooo|..## ########  ##ooooooo##           #ooooooooooooo#
  20  #....|ooooo|....#########    ########            #ooooooooooooo#
  21   ##..|ooooo|..## ######## ###  ######       ###################
  22  #....|ooooo|....#        #######oooo##     #ooooooooooooooooo#
  23   ##..|||||||..##         ##j##oooooooo#    #ooooooooooooooooo####
  24  #....|.....|....#        ####oooooooooo#   #ooooooooooooooooo##oo
  25   ##...........##          ##oooooooooooo#  #ooooooooooooooooo##oo
  26    #...........#           #oooooooooooooo# #ooooooooooooooooo##oo
  27 ####.....|.....#############oooooooooooooo###ooooooooooooooooo##oo
  28 ####...||o||...############oooooooooooooooo##ooooooooooooooooo##_o
  29 ####...|ooo|...############oooooooooooooooo##ooooooooooooooooo##oo
  30 ####...|ooo|...############oooooooooooooooo##ooooooooooooooooo##_o
  31 ####...||o||...############oooooooooooooooo##ooooooooooooooooo##oo
  32    #.....|.....#############oooooooooooooooooooooooooooooo///o##_o
  33    #...........#  #######  #oooooooooooooooooooooooooooooo///o##oo
  34    #...........#  #######   #oooooooooooooooooo#################_o
  35   ##...........## #######    #oooooooooo#oooooo#  ######      ##oo
  36  #....|.....|....#            #oooooooo##jooooo# ##ooo>>#     ##_o
  37   ##..|||||||..##              ##oooo####oooooo# ##ooo>>#     ##oo
  38  #....|ooooo|....#              ######  #oooooo# ##ooo>>#     ##_o
  39   ##..|ooooo|..##               ######  #oooooo#  ######      ##oo
  40  #....|ooooo|....#              ######  #oooooo#  #######     ##_o
  41   ##..|ooooo|..##               ######  #oooooo#  #######     ##oo
  42  #....|ooooo|....#            ##oooooo## ######   #######     ##_o
  43   ##..|ooooo|..##            #oooooooooo#       ##ooooooo##   ##oo
  44  #....|ooooo|....#          #oooooooooooo#     #ooooooooooo#  ##oo
  45   ##..|ooooo|..##          #oooooooooooooo#   #ooooooooooooo####oo
  46  #....|ooooo|....#         #oooooooooooooo#   #ooooooooooooo######
  47   ##..|ooooo|..##         #oooooooooooooooo###ooooooooooooooo#####
  48  #....|ooooo|....#        #oooooooooooooooo###ooooooooooooooo# ###
  49   ##..|ooooo|..##         #oooooooooooooooo###ooooooooooooooo#
  50  #....|ooooo|....#        #oooooooooooooooo###ooooooooooooooo##
  51   ##..|ooooo|..##         #oooooooooooooooo###ooooooooooooooo#
  52  #....|ooooo|....#        #oooooooooooooooo###ooooooooooooooo#
  53   ##..|ooooo|..##          #oooooooooooooo####ooooooooooooooo#
  54  #....|ooooo|....#         #oooooooooooooo#   #ooooooooooooo#
  55   ##|||ooooo|..##           #oooooooooooo#    #ooooooooooooo#
  56    #oo?ooooo|..#             #oooooooooo#      #ooooooooooo#
  57    #oo|ooooo|..#              ##oooooo##        ##ooooooo##
  58    #vv|||||||..#                ######            #ooooo#
  59    #...........#                                  #ooooo#
  60    #...........#                                  #ooooo#
  61     ###########                                   #ooooo#
  62                                                   #ooooo#

=== large d1 upper level (feet -11, 424 walked cells): x -5..60, z -2..62
          |         |         |         |         |         |         |
  -2 
  -1     ###########
   0    #...........#
   1    #...........#                                   #############
   2    #..||^^^||..#  ########                        #oooo'oooo'~~o#
   3    #'/|?ooo?|..# #o'oooo'o#      #                #ooooooooo~?~o#
   4    #^^|ooooo|..# #'ooooooo#   ###'###          ####ooooooooo~~~'#
   5   ##..|ooooo|..###oooooooo# ##oo'oooo##       #ooooooooooooo~?~o#
   6  #....|ooooo|....#oooooooo##ooooooooooo#      #ooooooooooooo~~+o#
   7   ##..|ooooo|..###ooooooo'#ooooooooooooo#     #ooooooooooooo~~~o#
   8  #....|ooooo|....#oooooooo#oooooooooooo'#     #ooo#ooooooooo~~~o#
   9   ##..|ooooo|..###'oooooooooooooooooooooo#    #ooo#ooooooooo~~~'#
  10  #....|ooooo|....#ooooooooooooooooooooooo#    #vvv#ooooooooo+~~o#
  11   ##..|ooooo|..###ooooooooooooooooooooooo#    #vvv#'oooooooo~~~o#
  12  #....|ooooo|....#oooooooooooooooooooooooo#    ####ooooooooo'~~o#
  13   ##..|ooooo|..###ooooooooooooooooooooooo#        #oooooooo'#####
  14  #....|ooooo|....#'oooooooooooooooooooooo#        #ooooooooo#//'#
  15   ##..|ooooo|..###ooooooooooooooooooooooo#        #ooooooooo#^^^#
  16  #....|ooooo|....#oooooooo#ooooooooooooo#         #ooooooooo#^^^#
  17   ##..|ooooo|..###ooooooo'#ooooooooooooo#         #ooooooooo#ooo#
  18  #....|ooooo|....#oooooooo##o'ooooooooo#          #oooooooo'#ooo#
  19   ##..|ooooo|..###'ooooooo# ##ooooooo##           #oooooooooooo'#
  20  #....|ooooo|....#oooooooo#   ###oooo#            #o'oooo'oooo'o#
  21   ##..|ooooo|..###oooooooo####  #ooo'#       ###################
  22  #....|ooooo|....###'ooo###ooo###oooo#####  #'oooo'oooo'oooo'o#
  23   ##..|||||||..##  #oooo# #oj'#oooooooo#### #ooooooooooooooooo####
  24  #....|.....|....# #ooo'# #o'ooooooooooo### #oooooooooooooooooo'oo
  25   ##...........##  #oooo#  ##oooooooooooo## #ooooooooooooooooooooo
  26 ####...........#  ##oooo## #ooooooooooooo'# #ooooooooooooooooooooo
  27 'oo|.....|.....#####'ooo####oooooooooooooo###'oooooooooooooooo#ooo
  28 ooo|...||o||...|ooo'oooo'ooooooooooooooooooo'ooooooooooooooooo#o#o
  29 ooo|...|ooo|...|oooooooooooooooooooooooooooooooooooooooooooooo#'oo
  30 ooo|...|ooo|...|oooooooooooooooooooooooooooooooooooooooooooooo#o#o
  31 o'o|...||o||...|'ooooooooo'oooooooooooooooooooooooooooooooooo'#ooo
  32 ####.....|.....###ooooooo###oooooooooooooooooooooooooooooooooo#o#o
  33    #...........# #oooooo'###ooooooooooooooooooooo'oooo'oooo'oo#ooo
  34    #...........# #'oooooo####oooooooooooooooooo################'#o
  35   ##...........###oooo'oo# ###ooooooooooooooooo######         #ooo
  36  #....|.....|....#ooo####  ####'ooooooo#ojooooooooo>>#        #o#o
  37   ##..|||||||..###ooo#      #####oooo###'oooooooooo>>#        #ooo
  38  #....|o#o#o|....#####          #oooo#  #oooooooooo>>#        #o#o
  39   ##..|ooooo|..## ###           #'ooo# ##oooooo#########      #'oo
  40  #....|'#o#o|....#             ##oooo## #oooooo#  #ooooo#     #o#o
  41   ##..|ooooo|..##               #ooo'#  #'oooo'#  #ooooo#     #ooo
  42  #....|o#o#o|....#            ##oooooo## ######   #oooo'#  ## #o#o
  43   ##..|ooooo|..##            #ooooooooo'#       ##ooooooo######ooo
  44  #....|o#o#o|....#          #oooooooooooo#     #'ooooooooo'###oooo
  45   ##..|ooooo|..##          #oooooooooooooo#   #'oooooooooooo#ooooo
  46  #....|ooooo|....#         #ooooooooooooo'#   #ooooooooooooo#'oooo
  47   ##..|ooooo|..##         #oooooooooooooooo###oooooooooooooo'ooooo
  48  #....|ooooo|....#        #oooooooooooooooo%%%ooooooooooooooo##ooo
  49   ##..|ooooo|..##         #oooooooooooooooo%%%ooooooooooooooo##ooo
  50  #....|ooooo|....#        #'ooooooooooooooo%%%oooooooooooooooo#ooo
  51   ##..|ooooo|..##         #oooooooooooooooo%%%ooooooooooooooo##ooo
  52  #....|ooooo|....#        #oooooooooooooooo%%%oooooooooooooo'#####
  53   ##..|ooooo|..##          #oooooooooooooo####ooooooooooooooo# ###
  54  #....|ooooo|....#         #'ooooooooooooo#   #ooooooooooooo#
  55   ##..|ooooo|..##           #oooooooooooo#    #'oooooooooooo#
  56    #vv|ooooo|..#             #o'oooooooo#     ##ooooooooooo##
  57    #//|?ooo?|..#              ##ooo'oo##       ###'oooooo###
  58    #..||vvv||..#                ######            #ooooo#
  59    #...........#                                  #ooooo#
  60    #...........#                                  #ooooo#
  61     ###########                                   #'oooo#
  62                                                   #oooo'#

=== large d2 (feet -25): x -33..87 (columns), z -20..80 (rows)
        |         |         |         |         |         |         |         |         |         |         |         |       
 -20                                                           ##########
 -19                                                       #  #..........##  #
 -18                                                      #!##!..!..!..!..!##!#
 -17                                                    ###8..8..8..8..8....#.##
 -16                                                   #........................#
 -15                                          ######   #........................#
 -14                                         #......#  #........................#
 -13                                        #........# #........................###
 -12                                       #...l..l...##..........................u#
 -11                                       #..........##.........#.....#...........#
 -10                                       #....#...............................###
  -9                                       #.l......l...........................#
  -8                                       #........................X...........###
  -7                                       #...l..l...##..........................u#
  -6                                        #........# #...........................#
  -5                                         #......#  #.........#.....#........###                   ##############
  -4                                          ######    ##....................##                     #..............#
  -3                                                      #.......DDDD.......#                       #.q..q..q..q..q#
  -2                                                  ###  #................#                        #..............#
  -1                                                 #...# #................#                        #..............#
   0                                                 #...# ###............###                        #..............#
   1                                                 #...##..................###                     #..............#
   2                                                  ##........................##                   #..............#
   3                                                ##............................##                 #..............#
   4                                               #...........###....###...........#                #.q..q..q..q..q####
   5                                             ##........####  #....#  ####........##              #..............####
   6                                            #........##      #....#      ##........#              ####....##########
   7                                           #.......##        #....#        ##.......#           ######....##########
   8                                          #......##          #....#          ##......#         #................####
   9                                         #......#            #....#            #......#        #................####
  10                                        #......#             #....#             #......#       #............=...####
  11                                       #......#              #....#              #......#      #............=F..#########
  12                                       #.....#              #1....1#              #.....#      #.#O.........=!..#........#
  13                                      #.....#                #....#                #.....#     #.....///....=!..#.s......#
  14                                     #.....#                 #....#                 #.....#    #.....^^^+...=F..#........#
  15                                     #....#                  #....#                  #....# ####............=!..#........#
  16                                    #.....#                  #....#                  #.....#...#.#O.........=!..#.s......#
  17                                    #....#                   #....#                   #....#...#............=F...........#
  18                                   #.....#                   #....#                   #........N............=!...........#
  19         ###                       #....#                    #....#                    #....###.............=!....s......#
  20        #...#     ###############  #....#                    #....#                    #....#  #.#O.........=F..#........#
  21        #...#    #...............##....#                     #....#                     #....# #............=!..#........#
  22      ###...#    #.##.,....,.....##....#                 #####....##                    #....# #............=!..#........#
  23     #.......#   #.##,#...,.#..,.##....#                ##..........#                   #....# #............=F..#........#
  24    #.........#  #..,.t..,..t.,..##....#                #.....::::...#                  #....# #.#O.........=!..#........#
  25   #......w....# #.,....,....,...#....#                 #....:||||:...#                  #....##............=!..#........#
  26  #..._w.._.....##.....,....,....#....#                 #...:|ooo|@:...#                 #....##............=F..#########
  27  #...................,....,.....#....###################..:|ooooo||:..###################....##............=!..#########
  28  #..................,...#,....,..........................:|oooooooo|:...........................#O.........=!..#........#
  29 #..................,....t....,...........................:|oooooooo|H......................................=F..#._b.....#
  30  #................,....,....,............................:|oooooooo|:......................................=!..#........#
  31  #....................,....,.............................:|oooooooo|:......................................=!..#._b.....#
  32  #...................,....,.....#....#########DDD.DDD###..:|oooooo|:..###################....##............=F..#........#
  33   #.._w.......###...,....,....,.#....#       #.......# #...:|oooo|:...#                 #....##............=!...._b.....#
  34    #.........#  #..,....,....,..#....#       #.......#  #...:||||:...#                  #....##............=!...........#
  35     #.......#   #.,..t.,...t,...##....#      #.......#   #...::::...#                  #....# #............=F...._b.....#
  36      ###...#    #....#,....#....##....#      #.......#    #........#                   #....# #............=!..#........#
  37        #...#    #....,....,.....##....#      #^^^#...#     ##....##                    #....# #............=!..#._b.....#
  38        #...#    #...............##....#      #ooo#vvv#      #....#                     #....# #............=F..#........#
  39         ###      ###############  #....#     #ooo####       #....#                    #....#  #............=!..#._b.....#
  40                                 ###....#     #ooo#          #....#                    #....#  #............=!..#........#
  41                                #........#    #####          #....#                   #.....#  #............=...#........#
  42                                #...#....#     ###           #....#                   #....#   #............=!..#........#
  43                                #...#.....#                  #....#                 ##.....#####............=!..#........#
  44                                 ### #....#                  #....#                #.....D...........vvv+...=...#........#
  45                                     #.....#                 #....#                #.....D...........///....=!..#########
  46                                      #.....#                #....#                #.....D..................=!..#
  47                                       #.....#               #....#               #......D......##..........=...#
  48                                       #......#             #1....1#             #......##......##..........=...#
  49                                        #......#             #....#             #......#  ##................G...#
  50                                         #......#            #....#            #......#    #....................#
  51                                          #......##          #....#          ##......#     #^^^#...#############
  52                                           #.......##        #....#        ##.......#      #ooo#vvv#
  53                                            #........##      #....#      ##........#       #ooo####
  54                                             ##........####  #....#  ####........##        #ooo#
  55                                               #...........###....###...........#          #####
  56                                                ##............................##            ###
  57                                                  ##........................##
  58                                                    ###..................##...#
  59                                          ##           ####..........#### #...#
  60                                         #k.#            #####....###     #...#
  61                                        ##..#############.@###....#####################
  62                                       #...............................................#
  63                                       #.##d...d..........................d...d........#
  64                                       #.##............................................#
  65                                       #...............................................#
  66                                       #..........h.............h.............h........#
  67                                       #...............................................#
  68                                       #........h...h.........h...h.........h...h......#
  69                                       #..........#.............#.............#........#
  70                                       #........h...h.........h...h.........h...h......#
  71                                       #...............................................#
  72                                       #..........h.............h.............h........#
  73                                       #...............................................#
  74                                       #...............................................#
  75                                       #...............................................#
  76                                       #...............................................#
  77                                        ###....########....##########....########....##
  78                                          #._a.#      #._a.#        #....#      #....#
  79                                          #.a..#      #.a..#        #....#      #....#
  80                                           ####        ####          ####        ####

=== large d2 upper level (feet -20, 246 walked cells): x 11..72, z 6..61
              |         |         |         |         |         |  
   6 #o~~~~~###      ######      ###~~~+~~##              #########
   7 ooq~~### q      ######        ###~+~~~##           ###########
   8 ~o~~##          ######          ##o~~~~~&         #.........|o
   9 oo+#            ######            #~~~~~~#        #.........|o
  10 ~#q      q     I###I##             ##~~~~##  x    #....|^^^|oo
  11 ##              ######              ##~~~~##      #....|ooo?oo
  12 #               ######              E##~&~~#      #....|oooooo
  13   q      q      ######                #~~~~~#     #....|oooooo
  14                I###I##                 #~+~~##    #....|oooooo
  15                 ######                  #~~~o#    #....|oooooo
  16   q      q      ######              S   &#~~o######....|oooooo
  17                 ######                   #~~oo#####....|oooooo
  18                 ######                   ##~o/#####....|oooooo
  19   q      q      ######                    #~~~~#  #....|oooooo
  20                 ######                    #~~~~#  #....|oooooo
  21                 ######                     #ooo## #....|oooooo
  22                ##+~U~##                    #~~oo# #....|oooooo
  23               #~~~~~~~~# N                 #~~oo# #....|oooooo
  24              #~~~~~~~+~~#                  ##~+~# #....|oooooo
  25             #~+~~oooo~~~~#                  #~+~#L#....|oooooo
  26    k       #U~~~oooooo~~~U#                 #~+~~##....|oooooo
  27 #########1##~~~oooooooo~~+###################~o~~##....|oooooo
  28 ###########~~~oooooooooo~~~##################~o~o##....|oooooo
  29 ###########++~oooooooooo~~~##################~o~~##....|oooooo
  30 ###########~~~oooooooooo~~~##################~o~o##....|oooooo
  31 ###########~~~oooooooooo~~~##################~o+~##....|oooooo
  32 #########1##~~~oooooooo~~~###################~o~o##....|oooooo
  33   ####### k#U~~~oooooo~~~U#                 #+o~~##....|oooooo
  34   #######   #~~~~oooo~~~~#                  #oo~###....|oooooo
  35   ### ###    #~~~~~~~~~~#                  ##oo~# #....|oooooo
  36   ### ###     #~~~~+~~~#                   #ooo~# #....|oooooo
  37   ### ###      ##~~U~##                    #ooo~# #....|oooooo
  38      #####      ######                     #ooo## #....|oooooo
  39      #ooo#      ######  1                 #oooo#  #....|oooooo
  40      #ooo#      1####1                    #oooo#  #....|oooooo
  41   ####ooo#      ######                   ##ooo##  #....|oooooo
  42  #^^^#vvv#      ######                   #oooo#   #....|oooooo
  43  #.......#      ###R##                  ##o~k##   #....|oooooo
  44  #.......#      ######                 ##~~+~######....|oooooo
  45  #.......#      ######                 #~~~~#######....|oooooo
  46   #######       ######                #~~~+~#######....|oooooo
  47 #               ######               ##~~~~########....|ooo?oo
  48 ##              ######              ##oo~~## ######....|vvv|oo
  49 o##             ######             ##oooo##    ####.........|o
  50 ~oo#            ######            #ooCooo#     ####.........|o
  51 oooo##          ######          ##oooooo#      ### ###########
  52 ~oooo###        ######        ###~~ooo##          #####
  53 #oooooo###      ######      ###~~~~~o##           #ooo#
  54 ##oooooooo####  ######  ####ooo~~~~~##            #ooo#
  55   ##ooooooooo############oooooo~~~##           ####ooo#
  56    ###oooooooo~~~~~~~~+~ooooooo@###        @  #^^^#vvv#
  57      ###oooooooo+~~~~~oooooooo###             #.......#
  58        ####oooooooooooooooo######             #.......#
  59           #####oooooooo#####  ###             #.......#
  60               ##########      ###              #######
  61 #####################################T####

=== large d3 (feet -36): x -25..86 (columns), z -21..81 (rows)
          |         |         |         |         |         |         |         |         |         |         |      
 -21                                  ############################################
 -20                                 #!#!#!#!#!#!#!#!#!#!#!#!#!#!#!#!#!#!#!#!#!#!##
 -19                          ########.....!..!..!..!..!........!.................#
 -18                         #.###...#.....W..W..W..W..W........W.................#
 -17                         #......##............................................######
 -16                         #.......#............................................#.....#
 -15                         #..e...##............................................#.....#
 -14                         #.......#............................................#.....#
 -13                         #......##............................................#.i...#
 -12                         #.......#.G===================================.......#.....#
 -11                         #......#.............................................#.....#
 -10                         #....................................................#.....#
  -9                         #......................................................####
  -8                         #.......#..............................................#
  -7                          ########..............................................#
  -6                                 #............................................##
  -5                                 #............................................#
  -4                                  ####################....####################
  -3                                                     #....#
  -2                                          ###        #....#
  -1                                         #...#     ###....###
   0                                         #...# ####..........####
   1                                         #...##..................###
   2                                          ##........................##
   3                                        ##............................##                ########################
   4               ##                      #...........###....###...........#              #........................#
   5  #############.N#######             ##........####  #....#  ####........##            #........................#
   6 #......................#           #........##      #....#      ##........#           #.g....................g.#
   7 ###....................#          #.......##        #....#        ##.......#          #........................#
   8 ###....................#         #......##          #....#          ##......#         #.g....................g.#
   9 #......................#        #......#            #....#            #......#        #........................#
  10 #......................#       #......#             #....#             #......#       #.g....................g.#
  11 #....y.y.y.y...........#      #......###########    #....#   ############......#      #........................#
  12 #......................#      #.....#.q.q.q.q...#  #......# #............#.....#      #.g....................g.#
  13 #...############.......#     #.....##...........#   #....#  #............##.....#     #...........Z............#
  14 #......................#    #.....# #...........#####....#  #............# #.....#    #.g....................g.#
  15 #....y.y.y.y...........#    #....#  #....................#  #............#  #....# ####........................#
  16 #......................#   #.....#  #....................#  #...MMMMMM...#  #.....#...#.g....................g.#
  17 #......................#   #....#   #....................#  #...######M..#   #....#...#........................#
  18 #......................#  #.....#   #....................#  #...#######..#   #........#.g....................g.#
  19 #......................#  #....#    #...........#####....#  #............#    #....####........................#
  20 #......................#  #....#    #...........#   #....####............#    #....#  #.g....................g.#
  21 #......#.#.#...........# #....#     #.q.q.q.q...#   #....#...............#     #....# #........................#
  22 #......................# #....#      ###########   ##....#...............#     #....# #........................#
  23 #...############.......# #....#                   #......................#     #....# #.#....................#.#
  24 #......................# #....#                  #...::::................#     #....# #........................#
  25 #....#.#.#.#...........##....#                  #...:||||:.....##########       #....##........................#
  26 #......................##....#                 #...:|???|.:...#                 #....##........................#
  27 #......................##....###################..:|?????||:..###################....##........................#
  28  ################....#...........................:|????????|:..................................................#
  29                 #....#...........................:|????????|:..................................................#
  30                 #....#...........................p|????????|p..................................................#
  31                 #....#...........................:|????????|:..................................................#
  32                 #....####....#############DDD###..:|??????|:..###################....##........................#
  33  ################....## #....#           #...# #...:|????|:.....#               #....##........................#
  34 #......................##....#           #...# #....:||||:......#               #....#@........................#
  35 ###....................# #....#          #...# #.....::p:.......#              #....##.........................#
  36 ###....................# #....#####      #...# #N...............########       #....# #........................#
  37 #......................# #....#....#     #...#  #####....#............###      #....# #........................#
  38 #....Y#####Y#####Y.....# #....#....#     #vvv#      #....#............###      #....# #........................#
  39 #......................####........#      ###       #....#####..........#     #....#  #........................#
  40 #..................................#                #....#   #...j......#     #....#  #........................#
  41 #..................................#                #....#   #..........#    #.....#  #........................#
  42 #..................................#                #....#   #..........#    #....#   #........................#
  43 #..................................#                #....#   #..........#  ##.....#####........................#
  44 #....Y#####Y#####Y.....######....##                 #....#   #.......j..# #.....D.........#####################
  45 #......................#    #.....#                 #....#   #..........# #.....D.........#
  46 #......................#     #.....#                #....#   #..........# #.....D.........#
  47 #......................#      #.....#               #....#    ########## #......D.........#
  48 #......................#      #......#             #......#             #.......D.........#
  49 #......................#       #......#             #....#             #......#########...#
  50 #......................#        #......#            #....#            #......#        #...#
  51 #......................#         #......##          #....#          ##......#         #...#
  52 #......................#          #.......##        #....#        ##.......#          #vvv#
  53 #......................#           #........##      #....#      ##........#            ###
  54 #......................#            ##........####  #....#  ####........##
  55 #......................#              #...........###....###...........#
  56  ######################                ##............................##
  57                                          ##........................##
  58                                            ###..................##...#
  59                                               ####..........#### #...#
  60                                                   ###....###     #...#
  61                                ######################....#######################
  62                               #..........................#......................#
  63                               #......................#####......................#
  64                               #.................................................#
  65                               #...z.z.z.z..z.z.z.z..............................#
  66                               #..._._._._.._._._._............K....K....K....K..#
  67                               #.................................................#
  68                               #......................#####......................#
  69                               #......................#   #......................#
  70                               #......................#   #......................#
  71                               #...z.z.z.z............#   #......................#
  72                               #..._._._._............#   #......................#
  73                               #......................#   #......................#
  74                               #......................#   #....K....K............#
  75                               #......................#   #......................#
  76                               #......................#   #......................#
  77                               #......................#   #......................#
  78                               #......................#   #......................#
  79                               #......................#   #......................#
  80                               #......................#   #......................#
  81                                ######################     ######################

=== large d3 upper level (feet -31, 48 walked cells): x 11..66, z 40..61
              |         |         |         |         |      
  40      #ooo#      ######   #ooojoooooo#     #~~~~#  #~~~~~
  41   ####ooo#      ######   #oooooooooo#    ##~~~##  #~+~~~
  42  #^^^#vvv#      ######   #oooooooooo#    #~~~+#   #~~~~~
  43  #.......#      ######   #oooooooooo#   ##~~~##   #+++~~
  44  #.......#      ######   #ooooooojoo#  ##~~~~###########
  45  #.......#      ######   #oooooooooo#  #~~~~##########
  46   #######       ######   #oooooooooo# #~~~+~##########
  47 #               ######    ########## ##~~~~###########
  48 ##              1####1              ##~~~~############
  49 ~##             ######             ##~~~~##        ###
  50 ~~~#            ######            #~~~~+~#         ###
  51 ~~~~##          ######          ##~~~~~~#          ###
  52 +~~~~###        ######        ###~~~~~##          #####
  53 #~~~~~~###      ######      ###~~~~~~##           #ooo#
  54 ##~~~~~~~~####  ######  ####~~~~~~~+##            #ooo#
  55   ##+~~~~~~+~############~~~~+~~~~##           ####ooo#
  56    ###~~~~~~~~~~~~~~~~+~~~~~~~~~###           #^^^#vvv#
  57      ###+~~~~~~+~~~~~~~~~~~~~~###             #.......#
  58        ####~~~~~~~~~~~~~~~+######             #.......#
  59           #####~~~~+~~~#####  ###             #.......#
  60               ##########      ###              #######
  61 #############@##############################

```

The small plans are in `/tmp/claude-0/s/700943689241/scratchpad/factory/sys/plans_small.txt` (same renderer).

---------------------------------------------------------------------------------------------------------------------

## 24. Appendix B: the reference prototype

Scratch, never imported by the repository: `/tmp/claude-0/s/700943689241/scratchpad/factory/sys/proto/`. It imports the
repository read-only (`grid.py` puts the repo on `sys.path`) and writes nothing there. Run any of it as

```
cd /home/user/sentient_npc_worldsim_xxx_medacurt
PYTHONDONTWRITEBYTECODE=1 python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/sys/proto/<script>.py [args]
```

| file | what it is |
|---|---|
| `grid.py` | the dense grid (`array('H')` ids, `bytearray` meta, UNDEF = the land's own), v1 adapters, shapes (box, disc, dome, annulus, vault, union, minus) |
| `gen2.py` | `Hive2` over v1's `_Hive`: `carve_spans`, `solid_undef`, `rail`, `run`, `switchback`, `ramp2`, `keepers_stair` (the Masks' Stair), `surface_lock_shaft`, `column`, the surface, `KIND_SHAPE`, `GLYPH`, `SLOTS2`, `_dev`, `socket`, `seal`, `lights`, `light_cover_bfs` |
| `common.py` | the Long Throat ring, spokes, Vigil and Ganglion niches, Spine stations |
| `deck1.py`, `deck2.py`, `deck3.py` | the decks' rooms, structures, devices, and deck 1's rails step (`balcony_rails`) |
| `spots.py` | the global kinds (8.4), the Keepers' Hall, seal-doors, ring alcoves (growth), tanks |
| `table.py` | the doctrine x size table (`count`, `cap`, tiers) |
| `walk.py` | `World` (plan + column rule + rock), `nav_reach`, `back_reach`, `wc_reach`, `light_map` |
| `render.py`, `plans.py` | the ASCII renderer; `plans.py medium large small` writes `../plans_<size>.txt` |
| `check.py [size] [decks]` | build + lining + walks + light + the plans of one hive (`check.py large 123`: 2.7 s) |
| `matrix.py` | the 30-plan matrix (51 s) |
| `rail_check.py [sizes] [-v] [--all]`, `duck_check.py` | rule D7 over the reached cells; headroom (no duck spots) |
| `route_measure2.py [size] [doctrine]` | the portal graph of 19.1 and per-leg `PathSearch` costs (6 s) |
| `escape_check.py` | keyless confinement and forced doors |
| `light_all.py` | the coverage pass and the browser's flood on every doctrine x size (11) |
| `compile_measure.py`, `meta_size.py`, `facts.py`, `radius_spawn.py`, `cover_core.py`, `cover_band.py`, `support_tally.py`, `levels_tally.py`, `ext.py` | the measurements quoted in 2.3, 12, 17, 18.1, 20.3 and 21 |
