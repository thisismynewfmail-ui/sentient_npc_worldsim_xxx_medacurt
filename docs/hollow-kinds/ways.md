# The Ways (`ways`)

The factory's own transport: racks of goods on rails of bone under every ceiling, running through the rock from hall to hall.
Not a kind of machine but what joins them. This page has two halves; the server's (where the lines are laid, what moves them,
what a halt does to the hive) is written with `sentient/hollow/ways.py`.

## In the browser

A hub part of its own (`hub.ways`, beside the conduits) draws a v2 hive's `rack`, `bridge` and `hoist` ways. The other methods
(raised belts, small throats, ropes, screws, pumps, loading arms) are `ways_movers.js`.

| file | what |
|---|---|
| `web/js/hollow/ways_math.js` | the path, the motion, the slots: pure numbers, the same as the server's `ways_path.py` |
| `web/js/hollow/vessels.js` | geometry: rail, trolley, rack, hatch, wheel, and the vessels of every load (`VESSELS`) |
| `web/js/hollow/ways.js` | `Ways`: plan and messages, what the eye sees, the swing, the drawing |
| `web/js/hollow/fx.js` | `_ways`: the rumble, the clicks, a halt's creak, a jam's grind |

**Where a rack is.** Slot `k` hangs at `(k * pitch + S) mod len` metres of its way. `S` is a closed form of time since the last
`ways` message, `S0 + v1 t + (v0 - v1) tau (1 - e^(-t / tau))`, so a frame costs the same after a second or an hour and a tab that
slept is right at once. When a new message says something else, the difference is eased away over about a second (more than one
and a half pitches: taken at once). No line ever runs backwards: one drawn too far on runs slower until it is right, and one that is
halted then stays where it is until nobody sees it.

**The path.** Every corner of the polygon is rounded by an arc of its radius, which takes `t = rc tan(turn / 2)` of both its sides. Two arcs
that want more of a side than it has share it in proportion. A loop's metre 0 is where the arc of its first point ends.
The rule is `ways_path.py`'s, number for number; `tests/ways_vectors.json` holds both to it.

**What hangs on it.** `mix32(way, slot)` decides for ever whether a slot is a gap (one in nine), carries empties (one in seven of the
rest) or one of the way's resources by weight; the stock `q` decides how many vessels it shows; a `ride` puts named goods on a named slot.
(`ways_math.js` `slot`, `ways_path.py` `slot`: one rule in two languages.) Goods still on their way to their loading station are not shown yet.
A load changes only where nobody sees it: inside the rock, behind a wall, outside the picture. An arm that loads in sight calls
`hub.ways.setLoad(hive, way, slot, res, n)`; its light then comes up over about a second.

**What it looks like.** Twin beams of bone carried in ribs that spring from a line of vertebrae, a tendon chain running between them
at the way's own speed, two sinews to the vault every metre and a half, a dim green seam. A trolley is a low black carapace in lapping plates, four
hooked legs over the beams, one slit of lamplight: green running, amber slow, ember halted, red jammed. Under it, on its sinews, a
rib cage of seven ribs a side with three slatted shelves, 0.80 m across, 1.0 along and 1.65 high, 0.4 under the rail. Where a line meets a wall: a mouth square in its shoulders, ribs hooked over its
rim, nine leaves of baleen that every rack pushes aside. A hoist's chain runs beside its racks over toothed wheels of bone. Its crates are
the rack made smaller, hung round the chain's line. A bridge way (an open line with a `span`) is a crane: a girder of the rail's own bone goes to
and fro on two rails, a trolley along it with a grab of four horn claws that holds one vessel of its load.
A deck's ring is one loop, out on one side of the gallery and back on the other. At each end of its gap the plan's `wheels` place a return
wheel: it lies flat, a ribbed crown of bone held from the vault by a claw of five tendons, turns with the line and carries the trolleys round on its rim.

| load | look | in a rack |
|---|---|---|
| haem | blood-dark flasks, two reds winding, turning slowly in their claws | 9 |
| ichor | gold-green flasks, turning the other way | 9 |
| serum | combs of five pale vials | 9 |
| clotsilk, silk | bobbins of rust and ivory; violet-black reels on their axles | 9, 6 |
| plates | stacks of seven glossy plates, tied | 6 |
| lumen | blue-white cells in six black ribs | 12 |
| gems, geodes | trays of cut stones; split stones in slatted crates | 6, 6 |
| salt, resin, gel | grooved cones; amber blocks; milky canisters in hoops | 9, 9, 9 |
| bloom | black flasks with one red thread | 9 |
| designs | slates in a row, lines of light cut in them | 6 |
| tools, medicine, food, water | an open case of hafts; pale cases with a green band; crocks; hooped casks | 6, 6, 6, 9 |
| crowns | bone crowns on pegs, their tips awake | 6 |
| hoard | books, a bag, a fiddle, whole and clean, tagged, under a net | 6 |
| empties | the same glass, dark | 9 |

The counts are the server's (`VESSELS` in `sentient/hollow/ways.py`: what `load_of` and `take` answer for); the test compares the two tables.
Only goods hang on a rack. To add a load: a shape in `make`, a row in `VESSELS` (vessels, middle shape, colour, glow).

**How it moves.** A rack is a damped pendulum on its sinews, thrown back by the line's gain, out by its bends, stirred by a breath of
its own. A new speed starts as a lurch where the line is driven and runs down it at 12 m/s, so a halt goes through a hall as a wave;
a jam (tau 0.25 s) throws every rack hard. Vessels tremble with the swing.

**Light.** Full racks glow in their load's colour and keep glowing when the power fails; the seam dies with its deck. Everything that
glows moves at most 0.05 a frame.

**What is drawn.** The decks the camera sees (decks.js), within 72 m, in the picture, and not behind a wall: each 2 m of a way is
tested by a ray over the deck's floor plan of walls (cells solid at 2, 3 and 4 m). Where `hub.halls.sight` has `sees(deck, x, y, z)`, a `false`
from it hides more; it can never show more. Near (12 m, closer when more than 18 racks are near):
the whole rack and its true vessels. To 28 m: a plain rack, three-coloured shapes. Beyond: a dark shape, the body of its load and its
light. When the device manager is at its cheapest, racks show half their vessels.

**Budgets** (`tests/test_hollow_ways_client.py`): racks and loads 14 draws and 160,000 triangles, rails and hatches 4 draws (the wheels of a hoist or a
ring one more), 1.2 ms of script with 220 racks in view, nothing made on the heap in a frame. No shader program of its own: bone and chitin are
the lit materials' batch form, a vessel is the cut crystals' form with its colours on the vertices.

**Failing soft.** A way without a proper path, junk in a message, an unknown resource (empties hang there), no world: nothing thrown.

**Seeing it.** `node tools/hollow_ways_gallery.mjs --out <dir> [--views ring,gallery,rail,hall,hatch,hoist,night,halt,jam,wheel,crane,loads,film,time]`
stands the part in a real hive without a server; a plan without ways gets the tool's own lines. `--synth` forces those.
