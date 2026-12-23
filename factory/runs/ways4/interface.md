# WAYS4 interface (other movers, loading arms) - newest contract changes at the top

## CHANGED on resuming (replaces the first version)
- **index.js always makes the movers** and pushes them LAST in `hub.parts` as `hub.movers`, also when `hub.ways` exists. ways3 must not call `makeMovers` or update it. Merging ways3 and ways4: keep both hunks of index.js (ways3's `this.ways` line and its place in `parts`; mine after `parts`). No other line is needed.
- **The path and the slots are ways_path.py's** (fp/ways1): proportional sharing of a side, `mix32`, slot rule, `shownOf`. All 6 paths and 144 slots of tests/ways_vectors.json agree; the suite compares the whole file as soon as it is on the branch.
- **Read from `hub.ways`** (fail-soft): `way(hive, id)` -> `z[6]` (metres run), `len`, `slots`, `cl`, `cn`, `use`. A record whose `len` (1 cm) or `slots` differ is not believed and my own clock runs. ways3: please keep `z[6]` = S.
- **Called on `hub.ways`**: `setLoad(hive, id, k, res | null, n)` when an arm hangs a ride's goods, and when it takes a supply (n = what is left).
- **`ride` = [way, slot, res, n, load, drop]** (ways2): `load` > 0 goes to the arm whose station lies that many metres ahead (within 1.6 m), however far; `load` 0 is aboard already and `drop` 0 is only "somebody took from it": no arm job.
- **Stations**: `dev` is `<hive>:<kind>:<n>`; the bare `<kind>:<n>` still works. `st.arm` is a wish: an arm that would touch the person or run through the machine is built another way (claw, hook).
- `OUT`, `IN`, `NONE` in ways_arms.js: every good of kindspec's `makes` / `eats` stands in one of them (NONE says why there is no arm). A new kind with a solid good must add a row, else tests/test_hollow_movers_client.py fails.
- `WAITS`: an arm draws up while somebody has the named place (arbour, the healer's).

## As before
- `makeMovers(hub, env = {})` -> {update(dt, camera), onMsg(m), onFx(m), dispose(), buildNow(), stats}. One a hub. env, optional: `S(hive, id) -> metres`, `slot(way, k)`.
- `movers.holding(hive, wayId, slot) -> 0 | 1 | 2`: 1 the goods are still in the arm, 2 the slot passed without them, 0 hang them.
- A client KIND may say `out: [x, y, z]`, `in: [x, y, z]`: they win over the table.
- A hauling Drone's snapshot may carry `pack: [res, n]` (n 0..3); without it the chore's cycle fills the back-rack.
