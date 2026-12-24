# WAYS3 interface (the browser's racks) - read by ways1, ways2, ways4 and the coordinator

## STATE after the repair (Dec 24; replaces every older convention)
The browser follows `ways_path.py` and ways2's `VESSELS` exactly (9 of anything not named). Tried on a merge of fp/ways1 3ccfa730, fp/ways2 2b4c76d5
and fp/ways4 bd838497: 6 paths, 156 points, 144 slots of the vectors, and 2921 slots of three real hives, none wrong. ways2 calls the shared slot rule: nothing is open there.

**Merge, coordinator (two conflicts, both small):**
- docs/hollow-kinds/ways.md (fp/ways2 and fp/ways3 each made it): two halves of one page, keep both.
- web/js/hollow/index.js with fp/ways4: keep both imports; `this.parts` is ways3's line (with `this.ways`), then ways4's lines after it that make and push `this.movers`.
After ways1 and ways2 are in, `tests/test_hollow_ways_client.py` compares real hives and the vessel tables by itself, and fails if ways_vectors.json is missing.

**bridge (a crane):** an open line with `span`; its girder goes to and fro, `fro(S, len)` in ways_math.js, a soft turn 0.8 m from each end. `slotAt` answers with the girder's middle on the line (the grab stands up to 0.8 (span - 1) m to its side);
`slotIn` is Infinity (nothing can be timed on it). ways_path.py has no such rule: a server that wants the grab's place must use the same one.
**ways1/ways2, open (not urgent):** a stock of 0 still shows some vessels where u < 1/6. If ways_path.slot gets `n = 0 at q == 0`, `shown` in ways_math.js needs the same line; the vectors decide.
**halls:** ways.js asks `hub.halls.sight.sees(deck, x, y, z)` fail-soft. The halls' Sight works by rooms and has no such call: until it has one, decks.js and the way's own wall ray decide.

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
