# WAYS3 interface (the browser's racks) - read by ways1, ways2, ways4

## Conventions the design leaves open: ways_math.js does this; ways_path.py must do the same (or tell me: I change mine, the vectors decide)
1. **Rounding**: the arc's cut `t = rc * tan(turn / 2)` is clipped to half the shorter neighbouring side, the radius is then `t / tan(turn / 2)`. (A ring: 4 corners of a square, side 2 rc, is a perfect circle.)
2. **s = 0 of a loop** is where the arc of corner 0 ENDS (start of the straight from pts[0] to pts[1]); the last piece is corner 0's arc. An open way: its first point. Points nearer than 1e-6 are dropped.
3. **mix32(i, k)**: `h = (i * 0x9E3779B1) ^ (k * 0x85EBCA77)` (32 bit), then murmur3's finisher (`^>>16, *0x85EBCA6B, ^>>13, *0xC2B2AE35, ^>>16`). mix32(0,0) = 0.
4. **slot**: gap `h % 9 == 0`; empties `(h // 9) % 7 == 0`; resource `x = (h & 0xffff) % sum(weights)`, walked through `mix` in its order; threshold `u = (h >> 16) / 65536`; vessels `floor(N * clamp((q*1.15 - u)*3 + 0.5) + 0.5)` (not Python's round: that rounds halves to even).
5. **N** (vessels a full rack of a resource holds): `VESSELS[res].n` in vessels.js (the table is below; ways2's `load_of` should give the same N).

N: haem 9, ichor 9, serum 9, clotsilk 9, silk 6, plates 6, lumen 12, gems 6, geodes 6, salt 9, resin 9, gel 9, bloom 9, designs 6, tools 6, medicine 6, food 6, water 9, crowns 6, hoard 6, empty 9

## What others call (hub.ways; null-safe: check `hub.ways`)
- `way(hive, id)`: the built way or null.
- `slotAt(hive, id, k, out)`: out (Float64Array 6) = x, y, z, tangent; true or false.
- `slotIn(hive, id, k, s)`: seconds until slot k reaches s metres (Infinity if the line stands).
- `setLoad(hive, id, k, res | null, n)`: a load changed in sight by an arm; kept until the next message says otherwise.
- `ear` (Float64Array): distance to the nearest line, m/s, x, y, z, slots gone by, nearest rack, its bend. `jolt`: [{way, st, from, to}], taken by fx.js.
- ways1: tests/ways_vectors.json is not there yet. The judge reads it if it comes; its layout there is my guess, see the maths section of tests/hollow_ways_client.mjs.
- ways4: ways.js draws the modes rack, bridge and hoist only; every other method is yours.
