# Text for the shared documents (WAYS4)

## Hollow client: the Ways' other movers and the loading arms
`web/js/hollow/ways_movers.js` draws what the plan's `ways` name besides racks: raised belts, small throats, bucket ropes, screws; pumps on the mains; the back-rack of a Drone that hauls. `web/js/hollow/ways_arms.js` holds the loading arms: where each kind gives and takes (`OUT`, `IN`), why a kind has none (`NONE`), the space of the person in each kind (`REACH`), the plan of an arm and its conduct.
At a station of a machine a jointed limb takes a finished piece from the tray and hangs it on the slot the server's `ride` names, and brings supplies the other way. Everything follows the server's words: a way that halts stops its arms, without power they sag, the pumps beat with the flow. An arm draws up from anybody within 1.2 m.
A new machine that makes or eats something solid needs a row in `OUT` / `IN` (or its own `out` / `in` on the client KIND) and, with a new pose, a row in `REACH`.
Test: `python tests/test_hollow_movers_client.py` (Node.js 22.15 or newer). Pictures: `node tools/ways_scenes_movers.mjs --out <dir>`.
