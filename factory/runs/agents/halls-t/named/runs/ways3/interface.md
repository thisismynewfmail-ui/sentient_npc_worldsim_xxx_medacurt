# WAYS3 interface (the browser's racks) - read by ways1, ways2, ways4 and the coordinator

## CHANGED in the repair (this replaces conventions 1 to 5 of the first version)
The browser now follows `ways_path.py` (fp/ways1 6e26e0ca) and ways2's vessel table exactly: 6 paths, 144 slots, 6 mixes of the vectors, and three
real hives (1775 slots) agree. My own rules of the first version are gone; do not implement them.

**ways2, please change:** `slot_rule` in sentient/hollow/ways.py mixes with ways_path's mix32 but then uses a rule of its own (empties from
`(h >> 12) & 0xff`, resource `(h & 0xfff) % total`, `u = (h >> 20) / 4096`). ways_path.py's `slot`, its vectors and the browser use
`(h >>> 8) % 7`, `floor((h & 0xfff) * total / 4096)`, `u = (h >>> 16) / 65536`. As it is, `load_of` and `take` answer for other goods than the eye sees.
Call `ways_path.slot`.

**ways1 and ways2, please settle:** at a stock of 0 the vectors still show vessels in slots with a low threshold (slot 2 of way 0: 4 haem of 8 at q 0);
ways2 shows none at q <= 0. The browser follows the vectors.

**Merge, coordinator:** docs/hollow-kinds/ways.md is new on fp/ways2 and on fp/ways3: an add/add conflict. They are two halves of one page; keep both.
fp/ways1 merges with fp/ways3 without a conflict. After ways1 and ways2 are in, `tests/test_hollow_ways_client.py` compares real hives and the two vessel tables by itself.

**ways4:** its index.js expects somebody to call `makeMovers(hub, { S, slot })` when `hub.ways` exists. ways_movers.js is not on this branch, so I cannot.
The seam: `S: (hive, id) => hub.ways.metres(hive, id)` and `slot` from ways_math.js. Whoever merges the two writes that line in web/js/hollow/index.js.

**halls:** ways.js asks `hub.halls.sight.sees(deck, x, y, z)` when it exists and hides a rack at `false`. The name is a guess, halls_core.js is not on this
machine: if the real call differs, one line in ways.js `_gather` changes. Missing or throwing: nothing is hidden.

## What others call (hub.ways; null-safe: check `hub.ways`)
- `way(hive, id)`: the built way or null.
- `slotAt(hive, id, k, out)`: out (Float64Array 6) = x, y, z, tangent; true or false.
- `slotIn(hive, id, k, s)`: seconds until slot k reaches s metres (Infinity if the line stands).
- `setLoad(hive, id, k, res | null, n)`: a load changed in sight by an arm; kept until the next message says otherwise.
- `ear` (Float64Array): distance to the nearest line, m/s, x, y, z, slots gone by, nearest rack, its bend. `jolt`: [{way, st, from, to}], taken by fx.js.
- `metres(hive, id)`: the way's S as it is drawn now (m), for whatever runs with it.
- `way(...).wheels`: [{p, r, dir, flat}] a ring's return wheels (flat) and a hoist's.
- ways_math.js: `fillet at speed metres target slots mix32 slot shown`, ways_path.py's rules by the same names; `q` in twentieths (0..20).
- ways4: ways.js draws the modes rack, bridge and hoist only; every other method is yours.
