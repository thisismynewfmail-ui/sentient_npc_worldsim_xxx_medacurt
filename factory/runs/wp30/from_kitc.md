# From kitc: every tile carries its layout and the looks from the chunk on (coordinator item 5)

Nothing is left for you to switch. What was missing was two lines of `sentient/world/chunk.py` (hdev_tile copied a fixed list of fields) and `devices.TILE_V2`; both are done on fp/kitc (the commit is named in runs/kitc/READY.md, "tiles carry").

What holds from then on:
- `Devices.tile()` and `Devices.state()` are the same: {type, kind, dev, v, f, occ, pw, st, cfg, lk, g}. A chunk's payload, a block edit, `hdev_state` and a join carry it field for field.
- `chunk.hdev_tile(t)` copies `lk` and `g` when the tile has them. A tile without them is a tile without them: nothing is invented there.
- A hive's own stamp (`hive_gen2.device_tile`, `hive_gen.py` line 220) still writes the anchor's tile without `g` and `lk`; so does a world saved before. `Devices._on_chunk` compares the tile's `g` with the device's own layout the first time the chunk is loaded and writes the whole tile then, once
  (`push`). A device grown in play (your `grow`) is written with `G2.device_tile` and pushed at once by `self.devices.touch(dev, now=True)`: right as it is. A write of yours that puts a device's tile back without a push after it would leave it without `g` until its chunk is loaded again: call `self.devices.push(dev["id"])` there.
- `g` is static and `_layout()` returns the record's own (`dev["g"]`), so the comparison costs nothing; only the palate's `chute` is added anew.
- `palate`: no `g.ax` any more: its model stands at its anchor (runs/d2-palate).
- `test_hollow_framework2.py` proves it: the payload, the push and the join are equal, a stamped tile and an older save get their `g` at the chunk's first arrival, a second arrival pushes nothing.
