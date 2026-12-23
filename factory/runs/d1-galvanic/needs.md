# needs.md - WP-D1.3 galvanic (first builder, main machine, Dec 23 ~09:50 UTC)

Read in the code at factory-next f43b66c. NONE of this was reproduced by a run yet: prove before you rely on it.

## For everyone
1. **Service points are not in the model's frame.** `web/js/hollow/index.js` `serviceTarget` (285-315) turns a `KIND.service` point about `dev.pos + 0.5` (the anchor cell's floor
   centre) with the yaw only. `devices.js` `_place` draws the model at `dev.ox/oy/oz` = anchor centre + `g.ax` - the rotated `K.origin`. For every kind whose places come from `tile.g.sc`
   (its model centred on the row) the unit's hand is off by `g.ax`: 7 m for this kind, with opposite signs for the two facings, because there is one table for all variants.
   Proposed: `w.set(dev.ox + q[0]*c + q[2]*s, dev.oy + q[1], dev.oz - q[0]*s + q[2]*c)`.
   Work-round if it is not fixed: a console at the ANCHOR's cell; or points given in the anchor's frame that suit both facings (symmetric in x).
2. **Seat height.** The anchor block `stool` and `hollow_socket` are drawn 0.625 m high, x and z 3/16..13/16 (shapes.js:117, blocks.py:959). `SEATS.stool.h` is 0.48: a woman seated at 0.48 sits
   14 cm inside the block. The loom sits at 0.625 (devices.js:1072, dev_basic.py:87). Any stool-shaped kind: seat surface >= 0.63, the same number in `seats`, `body_at` and the pose's `seatH`.
3. `beacons` and `pick` are constants, not variant-aware: a machine that lies along x and has something at ONE end needs a beacon at both ends whose `src(dev)` returns 0 on the wrong side.
4. `Monitor` (panel.py) measures every act over ALL occupied places: a care verb on one woman that raises a neighbour's reading is put back. Compute exposure from the machine's own rate, never from
   what a neighbour's `share` takes off her.

## Client design's owner (documentation)
- client_arch 6.23 has the shells 1 m apart; `hive2/deck3.py` `coil()` places them 2 m apart (`sc = [[x, F3, zs+2*k, f] ...]`), the pile at zs+17 = 1 m past the last shell + ... (3 m after slot 7).
  The generator wins.
- client_arch 5.3's `fasc` kick is dropped by audit E3 (poses.js KICKS has none).

## Layout
- `social.range`: the seats are exactly 2.0 m apart; the row needs >= 2.2 (the design's "whisper 2 m" pairs nobody if the compare is strict or she leans).
