# ways1: interface (newest first; what differs from or adds to transport.md 3 stands at the top)

## Contract, as built (step 1)
1. **The ring's numbers are the coordinator's (11:57 / 12:15)**: one long loop a deck, out on r 28.55, back on r 27.45, rail at feet + 5.5, two return wheels r 0.55, swept box 0.50 each side, 2.15 under, 0.45 over.
   Proved free in all 15 size x doctrine plans.
   - ids are **`d2.ring`** and **`d3.ring`** (not `.out` / `.back`): one way, one Shunt, about 190 and 165 slots.
   - deck 2: the gap is at local x 27..33, z 57.8 (bearing 90, where the capsules' branch goes by), in every size.
   - deck 3: the gap is in the WEST, bearings 149..185 (about 18 m), NOT at `branch_coil`: the sap main AND the water main both cross there at feet + 3.5, i.e. through the racks. No gap of 4-6 m holds both.
   - Mains were found in the racks' box that the note did not name: haem (deck 2, 359 degrees, feet + 3.5), heat (deck 3, 359), sap (deck 3, 181), water (deck 3, 156-158). So tubes.py is NOT touched: at the east (both decks) and the north (deck 2)
     the lanes **duck into the rock**: each lane leaves the ring by a hatch 3.5 or 7 m before the spoke's axis, climbs, crosses over the spoke's roof (rail feet + 7.25) and comes back by a hatch on the other side.
2. **`wheels: [[x, y, z, r], ...]`**: return wheels (rings only, else []). The rail is laid round them.
3. **`hatch: [{s, p: [x, y, z], n: [nx, nz], w, h, drop}, ...]`**: one frame at each end of each rock stretch: p = the rail's point on the wall's face, n = out of the rock into the hall, w x h = opening, drop = its lower edge under the rail.
4. **fillet: sides are SHARED IN PROPORTION, not "clipped to half the shorter side".** With t = rc * tan(turn / 2) wanted at each corner, a side of length L between corners wanting w and w' gives each the fraction f = min(1, L / (w + w'));
   a corner takes t = w * min(f of its two sides). For four equal corners the same as before; needed for arcs of any count. `tests/ways_vectors.json` holds the numbers.
5. A loop's s = 0 is the start of the straight side pts[0] -> pts[1], after pts[0]'s arc. An open way starts at pts[0]. A loop never begins in the rock, so `rock` stretches never wrap.
6. mix32 / slot: `ways_path.py` is the rule. gap `h % 9 == 0`, empties `(h >> 8) % 7 == 0`; the vectors' `mix32` and `slot` rows [i, k, q, N, gap, empties, res, u, n].
7. In the plan message a station's `dev` is the world id (`<hive>:<kind>:<n>`), `stand` a world cell, `p`, `pts`, `hatch.p`, `wheels` world metres, `hatch.n` turned with the hive.
8. The plan's `len`, `pitch`, `slots`, `rock`, `s` are the same in the world and locally: a hive turns by quarters only.
9. Way ids are not promised to stay at these indices until step 3 is READY: read them from the fixture, never write one down as a number.

## For runs/halls/shared.md
**ways1: what your architecture must leave free for the racks.** The numbers are in `F/runs/ways1/fixture_<size>.json` -> `local_ways` (local metres, the column's axis at 30, 30): for every way with `m: "rack"` the line `pts` rounded by
`sentient/hollow/ways_path.py` `fillet` / `at`, outside its `rock` stretches: 0.50 m to each side, 2.15 m under the rail, 0.45 m over it. Rings: r 28.55 and 27.45 at feet + 5.5, one loop a deck; the turning wheels stand at `wheels` (r 0.55, keep 1.1 m round them free);
on deck 3 there is no rail in the west between bearings 149 and 185 degrees. Where a lane ducks into the wall (`hatch`: p on the wall's face, n into the hall) keep its frame free: 1.0 m to each side, 2.6 under, 0.85 over, 1 m out of the wall;
between two hatches of one duck (13 m of the ring at the east on both decks, at the north on deck 2) the ring has no rail, or only one. The set grows with steps 2 and 3 (belts, ropes, small throats, the yard) - read the fixture again when READY.md names a new step; nothing given now is planned to move.
