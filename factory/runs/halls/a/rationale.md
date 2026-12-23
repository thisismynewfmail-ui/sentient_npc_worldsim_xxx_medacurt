# Halls A: surfaces and light - what changed, why, what it costs

Patch: `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/a/patch.diff`, against f43b66c8 (factory-next has moved on since; the merge base is this commit).
Luma: screen bytes, Rec. 709 weights, 0..1 (T's tool and mine agree). Pictures: the game's own client in Node on Mesa.

## 1. Surfaces (`web/js/textures.js`, `web/js/mesher_worker.js`, `web/js/world.js` `grown()`)

| Change | Why | Verdict |
|---|---|---|
| Reliefs instead of drawings: a height field, lit once from the upper left with occlusion and a tight highlight (`hiveShade`, `bigLit`) | the old tiles were outlines filled flat: planks and bricks | keep: this is what reads as grown |
| Great paintings: chitin and flesh 2 x 4 m (two of each), deck 4 x 4 m, bone 1 x 4 m, cut into 52 extra tiles; the mesher picks the cut by world position | a 1 m tile shows its grid at 6 m however good it is | keep: no grid at any distance |
| Bone: a spine eight vertebrae tall, no two alike, one cracked with a rib snapped short, two grown together; also under and along beams | "bamboo" | keep; ivory to grey tobacco, less yellow than before: under warm lamps the old ramp turned to wood |
| Chitin: hoses, ribbed cables, plates, slings and clamps under one lacquer; almost black with a breath of green | the hall's light must be able to colour it | keep |
| Deck: long backs of lapping plates of unequal length beside a hollow with a ribbed hose, cables, joints and ties; polished: dark, bright only where an edge catches light | hexagon scales, gold dashes where a wall's block lay in the floor | keep; rejected on the way: tyre tread, riveted planks, wicker |
| Flesh: a hide stretched over its cells, pinned by a cartilage clamp at every metre of its edge, the edge drawn in between; neighbours join into one sheet (the mesher tells the shader which neighbours are flesh) | single red cells | keep; rejected: a rimmed patch with folds (too near to forms this game never shows) |
| Three scales of variation: per-cut variants, a slow tone and stain over 6-20 m, foot and head of every wall darker | the coordinator's note on the far column | keep |
| Lamp: a caged tube in a ribbed collar; vein: a short spine of light between two flat collars, ribs swept down; bars: two thin rods and one thin rail (C's wish) | a white disc; a glowing scribble; four thick bars across the best view | keep |

## 2. Light and air (`web/js/hollow/mood.js` new; read by `world.js`, `hollow/bmat.js`, `person.js` through `entities.js`, `glow.js`)

One small volume a hive (1 m cells, RGBA8, two halves): the colour of the lamps and the air's density; the dim fill and a code for what moves. It is painted from the plan's
halls through the cells that are open in the world and left to flow, so the next hall's colour comes through a doorway by itself, a passage glows of its two ends, and nothing leaks through a wall.
Blocks, devices, people and halos read the same volume. A first-generation hive (no plan is sent) has its own table; its turn is read from the world.

- Lamps and fill differ in hue in every hall: light and shadow are two colours. Pools are steep, vaults sink into the dark, white is only at a lamp's heart.
- Moving light: a slow pulse out along spoke and ring, the counting light in the Hub (7 s), water light in the Well Hall, mineral glints in the Deep Rock, low light from the sides in the Mill Hall, mist lying low in the
  Shelf Wards, dust in the Mill Hall and in the Paddock's shaft (in the sky's own colour by the hour). Nothing over 0.5 Hz.
- Daylight in a hall is a pool under the shaft or the ramp's mouth (steeper than the open sky's, eight times as strong in the Paddock: eyes used to the dark).
- Low power: lamps brown out to embers and the fill sinks, over more than a second. Dead hive: a grey ghost of the light.
- The haze over a surface is the air's own colour at that place, not one fog colour for the hive.

## 3. The straight cut in the lamps' pools (`web/js/glow.js`)

Cause: the halo is a quad that faces the camera; it sinks into the floor its lamp lies in and is cut along a straight line. Now a lamp flush in a surface has a pool lying on that surface and a halo in front of it that fades
toward the surface's plane. Proof: `/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-a/sheet_pool.jpg`. Ordinary lamps (towns) keep their old quads, their number and their order.

(numbers, costs, weak points: below, filled in from the last run)
