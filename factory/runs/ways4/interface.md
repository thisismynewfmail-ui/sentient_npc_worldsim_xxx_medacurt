# WAYS4 interface (other movers, loading arms) - newest contract changes at the top

- `makeMovers(hub, env = {})` (web/js/hollow/ways_movers.js) -> a hub part {update(dt, camera), onMsg(m), onFx(m), dispose(), buildNow(), stats}. One a hub: a second call returns the same part with `env` merged in.
  env (all optional): `S(hive, wayId) -> metres` (ways3's own travelled S, so racks and arms agree to the millimetre; without it I run the clock of design 3.2 from the `ways` message myself),
  `slot(way, k) -> {res, u, gap, empty}` (the rule of 3.3; without it my own mix32, which must be replaced by ways1's as soon as tests/ways_vectors.json is there).
- index.js makes the part only while the hub has no `ways` of its own: ways3 sets `this.ways` before that line and calls makeMovers itself (then update it once a frame, and hand it onMsg).
- `movers.holding(hive, wayId, slot) -> 0 | 1 | 2`: 1 = a ride's goods are still in the arm (do not draw them on the rack yet), 2 = the arm was held up and the slot has passed (put them on out of sight), 0 = hang them.
- A device kind may say `out: [x, y, z]` and `in: [x, y, z]` on its client KIND (LESSON 138): they win over my table (OUT / IN in ways_arms.js).
- The snapshot of a hauling Drone may carry `pack: [res, n]` (n 0..3): the back-rack shows exactly that; without it the chore's own cycle fills it.
