# KITC: later finds (coordinator, 09:58 UTC); sources: runs/<id>/needs.md. READ by the reporters, not run: prove first.

A. **Item 2, exactly** (d1-galvanic 1): `index.js serviceTarget` turns a point about the ANCHOR cell's centre with the yaw only; `devices.js _place` draws the model at anchor + `g.ax` - the rotated `K.origin`. For every kind whose places come from
   `tile.g.sc` the unit's hand is off by `g.ax` (7 m for the Galvanic Coil, opposite signs for the two facings). Proposed there: `w.set(dev.ox + q[0]*c + q[2]*s, dev.oy + q[1], dev.oz - q[0]*s + q[2]*c)`. Check every v1 kind's table keeps its place
   (their `g.ax` is 0), and that the unit's stand is within reach of at least one point of each kind.
B. **Beacons and pick boxes** as a function of the device, read once when it is made (d5-censer 2, d1-galvanic 3): one hook for both.
C. **`fx.js` `hollow_haze`** plays the exhale also for `on: 0` (d5-censer 1).
D. **The seat height of stool blocks**: the anchor block `stool` and `hollow_socket` are drawn 0.625 m high, `SEATS.stool.h` is 0.48: a woman seated by it sits 14 cm inside the block (d1-galvanic 2; the loom uses 0.625). Fix it once in `SEATS`/the block's drawing
   if nothing else moves (tell `pads`), else say in READY.md which number every stool-shaped kind must use for `seats`, `body_at` and the pose's seat.
E. **Alcove kinds**: an alcove kind's free cells in ITS OWN frame are what a builder needs first (d5-consoler, d5-censer wrote private scripts: `runs/d5-consoler/scratch/alcoves.py`, `runs/d5-censer/columns.py`): the layout JSON of item 1 should carry the 3 x 3 x 4 cells
   round each distinct place (solid / free), and the gallery cell should draw them as faint walls (switchable), so that every builder sees his machine in its real place.
