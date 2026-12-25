# The kit: furniture, fittings, machines and the carved pieces of buildings

Every kind of the kit (`sentient/world/kit.py`) is one block, `k_<kind>`, of the shape `kit`. Its meta byte says how it stands (bits
0-1: the way its front looks, N E S W) and which of its variants it is (bits 2-7). What a kind makes of its variant is its `vt`:

| `vt` | the variant is |
|--|--|
| `style` | whose it is: 0 plain, else `1 + people * 5 + class` (`kit.variant(people, class)`): twelve peoples (the works among them) by five classes |
| `mat` | the material a carved piece is cut from (`MATS`) |
| `color`, `food`, `drink`, `goods`, `pic`, `book`, `cargo`, `load`, `trade`, `letter`, `form` | which dye, dish, drink ... it is |
| `pose` | how somebody was lying, and what they were glazed with (a Relief) |

So some 350 kinds are many thousands of pieces: the same armchair is a rush-bottomed ladderback in a Hearthfolk cottage, buttoned
oxblood leather on a magnate's landing, a pan seat on breeze blocks in the ash. About 200 furnishings exist in every people's and every class's own
way (`tests/test_kit.py` counts them).

## What the server knows of a piece

`K(kind, label, boxes, ...)` gives the collision boxes in sixteenths facing north (`kit_boxes` turns them; the browser gets the same
list), and what the piece is for: `furniture` (what towns, people and the player's hand take it for), `use` (a verb of
`sim/kituse.py`), `mount` (floor, wall, ceiling, or on top of something), `light`, `pair` (its other half, lit or put out), `seat`,
`container`, `tall` (it keeps the cell above it), `top` (the height things are set down at), `conn` (which neighbours of its own kind it
joins), `tags`. A piece with one of the tags `build, trim, street, awning, civic, modern, road` is drawn at any distance, the others
only near.

**Every furnishing does something.** Pressing E on one calls `KitUse.use`, which goes by its `use`: a cup is picked up or drunk where it
stands, a kettle boils, a piano is played, a fire is lit, a clock tells the hour, a departures board opens the map. People use the
same pieces in the same way (`ai/townlife_actions.py`). `tests/test_kit_use.py` presses E on every kind.

The last seven kinds (`MADE`) are what the great works of a metropolis make of people ([great-works.md](great-works.md), `sim/made.py`): they do things by themselves as well, and keep whoever they
were (`who`, `says`) in their tile and in the item. New kinds go at the end of the table, after them: a kind's number is saved in every chunk it stands in.

## Carried and set down

A piece taken up is the piece it was: the item keeps its variant (`v`) and is named for it (`items.piece`: "Fine Ironbound Armchair"); the put-out
half of a lamp is the lamp, a drawn curtain the curtain. Set down (`session.place_block`, `_kit_stands`) its front looks at whoever sets it down;
what hangs on a wall wants a wall behind it, what hangs from a ceiling a ceiling, what is two cells high the room for it, and
nothing goes into the upper half of a tall piece. In the pack it is shown by a picture of its own model, in the hand and on the ground by the model itself
(`web/js/kit/picture.js`). Creative mode's palette has every piece in every look: whose it is and of which class is chosen above
the list, the material, dye or load of a piece with the arrows on it.

## Models (`web/js/kit/`)

`def(kind, (k) => { ... })` builds a model out of boxes, prisms, rods and rolls in sixteenths of a block: `k.box`, `k.prism`, `k.roll`,
`k.rod`, `k.cross`, `k.front`, `k.turned`. `k.s` and `k.c` are the people and the class, `k.v` the variant, `k.L k.R k.F k.B k.U k.D` whether a
neighbour of its kind stands there. Materials are names of the people's palette (`palette.js`) or `[texture, colour, options]`; the textures
are painted by `paint.js`.

What moves is built inside `k.move(how, pivot, fn)` (only while the piece runs) or `k.alive(how, pivot, fn)` (always). `how` is a
code of `model.js` `ANIM`, carried out in the vertex shader (`anim.js`), so a town of turning machines costs nothing but its
triangles. Some of the codes know things: `watch` turns to whoever is looking, `reachDown` and `reachUp` lean toward whoever
comes close, `hourHand`, `minHand` and `secHand` show the world's own hour, `beam` is there by night only, `flap` is a leaf of a
departures board turning over.

`tests/kit_check.mjs` builds every model in every variant and every way it joins.

## The lines

The factories, breaker yards and reclamation halls are lined with machines of their own (`works.js`, people `works`): belts that
carry shells and heads (`convey`), arms over them, presses, hooks under the ceiling, vats, tables with somebody open on them,
faces on the wall that look round. `arch4/works.py` lays them round what the androids' systems use, through the furnisher's
flood fill, so there is always a way past.

## What grows wild, what stands in the open

`wild.js` has the plants of `wild4.py` (agaves, ferns, toadstools, crystals; kelp, coral, anemones, with `wet` pieces drawn in water; and
of the blight wire reeds, rib ferns, lamp bulbs, breathing sacs, watchweed). `places.js` has what the squares and lone works need: mill sails,
winding wheels, a lighthouse's lens and beams, fountain jets, canopies, stocks, swings, standing stones, scarecrows, hedges and
topiary, coffins, walls of ashes, rails and tubs, tower clocks and the departures board.

## Adding and removing a kind

* Add it at the END of `DEFS` (a pair's two halves next to each other), give it a model, a `use` in `kituse.py` if it is used in a new
  way, and its words in `web/js/game.js` `USE_WORDS`. Then run `test_kit.py` and `test_kit_use.py`.
* To take one out, put `gone()` in its place. The block numbers after it must not move: chunks on disk store them.
