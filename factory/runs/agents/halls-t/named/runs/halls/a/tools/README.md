# The game's client without a browser

Node runs the game's own three.js, World (with its mesher), Environment, Glow, Hollow hub, devices, conduits and people on a real OpenGL ES 3.2
context (Mesa llvmpipe through `gl/bridge.node`). The shaders are the game's. Nothing is written into the repository.

`T=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/a/tools`, `O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-a`,
`HR=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun`. Run from your worktree's root; `WEB` is the web folder that is drawn.

## One device kind (a hall, the kind placed in it, women in it, four views)

```
python3 -B $T/dump_people.py $PWD <your out>/people.json          # once per worktree, through hrun (about 10 s): kinds, blocks, clothes, women, holds
WEB=$PWD/web $HR <pkg> light 300 node --max-old-space-size=1100 --import $T/gl/three_hook.mjs $T/device.mjs \
  --place $O/cap/hive2.bin --data $O/cap/data.json --people <your out>/people.json --kind cradle --hall hub --out <your out>/cradle
```

- `--hall` any hall id of the plan (hub, sanguine, coil_hall, recovery ...); `--at x,y,z --f 0..3` an exact place.
- `--occ n` how many are held (default: the kind's demo); `--unit wright` puts one of the Hollow beside it; `--pw 0.2` low power; `--st '{...}'` a state.
- `--views 'front;side;close;walk'` (from the kind's own `view`), or JSON: `'[{"name":"a","dist":3,"az":0.6,"el":0.3,"up":1.1}]'`, or `"pos":[x,y,z]`.
- Writes `<kind>_<view>.png` and `<kind>.json` (luma mean, 5 / 50 / 95 percentile, draws, triangles, programs); shader or script errors are printed at the end.
- About 25 s, then 2-4 s a view. The kind must be registered in your worktree (server kinds and `web/js/hollow`).

What it does not do: text on canvases is blank (labels, panels, plaques), no DOM panels, no sound, no server (nothing changes by itself: give the state with `--st`);
the hold is the server's own first snapshot of the kind, not a running one. For panels use the browser tools.

## Halls and places

```
WEB=$PWD/web $HR <pkg> light 300 node --max-old-space-size=1100 --import $T/gl/three_hook.mjs $T/shoot.mjs --place $O/cap/hive2.bin --data $O/cap/data.json --out <dir> --halls sanguine,hub
```

`--shots file.json` takes `[{name, pos, look | yaw, pitch, exact, hour}]`; `--settings '{"gameplay":{"bright_night":true}}'`. A hive of your own:
`dump_hive.py <worktree> <out dir> --size large --doctrine labor --seed 4242`; a whole world with a town, a v1 and a v2 hive and live device states: `capture.py`.

`--pw 0.15` the decks' power, `--dead` a hive given up (or `"pw"`, `"dead"` in one shot); `--probe 'x,y,z;x,y,z'` prints the sky and block light and the hall's mood at points.
People in a hive are drawn with their skins and clothes (device.mjs holds them); a first-generation hive: `$O/cap/hive1.bin` + `data1.json`; a town: `cap/town.bin`.

## The rest

- `tiles.mjs <data.json> <out.png> wall,bone,deck`: block tiles as a wall is built of them, at 1, 6 and 25 m (2 s, no lane).
- `compile.mjs`: every block and device program compiled and linked (3 s, no lane). `cost.mjs`: their arithmetic, texture reads and branches (needs `out/halls-a/npm`).
- `shimmer.mjs`: 5 cm camera steps, how much the picture crawls. `sheet.py`: contact and before / after sheets.
- `mood_bench.mjs <world.bin> <data.json> <out prefix> x,y,z`: how long the halls' mood volume takes to build, what a frame of it costs and leaves behind, maps of its colours.
- `column.mjs <world.bin> <data.json> x,z [y0 y1]` and `scan.mjs <world.bin> <data.json> x0,y0,z0,x1,y1,z1 [x|z]`: the blocks of a column / of a box in slices (where is the floor, the stair, the shaft).
- `grid.py <out.jpg> <columns> <width> a.png b.png ...`, `pairs.py <out.jpg> <width> <dir before> <dir after> name,name`: sheets to look at.
- `shoot.mjs --racks racks.json [--least 0.45]`: stand-in racks of goods hung on rails (`racks.mjs` says how the file looks; `--least` the light a rack carries itself); `--alias coil_hall=yard`: a hall drawn under another name's mood.
- `uplight.mjs <world.bin> <data.json> x,y,z [a rack's own light]`: how much light a side face gets at each height over the floor of every hall.
- `onetile.mjs <out.png> <block> <web> [<web>]`: one block's tile large and repeated, of one web folder or two side by side (set `WEB` too).
- `fcost.mjs` (shot lists as `shoot.mjs`): processor time a picture, median and least of several draws. Only in the `timed` lane, and only against a base drawn in the same run: the machine is never quiet.
- `snap.sh`, `batch.sh`, `tests.sh` are A's own (they copy A's worktree): copies of them with your paths work the same: draw from a copy of `web`, so that you can go on editing.
- The picture is the same every run (seeded), so two runs can be compared by hash.
