# halls: what B (halls.js) and C (halls_great.js) share  -  v0, written by B, Dec 23 09:50

Files: `web/js/hollow/halls_core.js` (B writes it: helpers only, imports biomech/bmat, no class at the hub),
`web/js/hollow/halls.js` (B: class Halls, the hub part, + B's DRESS table), `web/js/hollow/halls_great.js` (C: exports `GREAT`,
the same kind of table; imports from halls_core.js only, never from halls.js). halls.js merges `{...GREAT, ...MINE}`.
Until C's file exists halls.js imports it fail-soft (a dynamic import, null when missing). Copy halls_core.js from
/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h2/web/js/hollow/ whenever you like; tell me here (section C asks) if you
need something changed - do not fork it. If you already have your own helpers, keep going and we fold them at the merge.

## The frame: everything is built in the hive's LOCAL frame (layout.md's coordinates)
A THREE.Group per hive, `position = (column well box centre x, P.surf, centre z) - rotated(30, 0, 30)`, `rotation.y = -P.rot * PI/2` (a pure
rotation, never a mirror). A point at layout (x, y, z) is written as is: feet -14 / -25 / -36, cells [x, x+1). So a dress function reads like
layout.md and never sees the rotation. `frame.toLocal(p, out)`, `frame.toWorld(p, out)`.

## The dress table
`export const GREAT = { <hall id or prefix*>: function* (B, h) { ... yield; ... } }` - a generator (yield between pieces of at most ~1 ms of work).
`h = { id, kind, deck, box:[x0,y0,z0,x1,y1,z1] (local cells, inclusive), feet, axis:'x'|'z'|'o' (o: a round hall), c:[x,z] (centre), r (round), cells: Cells,
bays:[Bay], mask: Mask, seed, rnd(), q (1 high, 0.45 low), low:boolean, P (the clean plan), frame }`.
Everything a hall draws goes through `B` (a Builder of that hall); nothing is added to the scene by hand.

## Cells - the voxels round a hall, read once (sliced), then only typed arrays
`cells.at(x,y,z)` -> CLS.NONE (not loaded) | AIR | WALL (any opaque shell block) | BONE | DECK | LAMP | BARS | DEV (device parts, sockets, belts, gullets,
vaults, stands) | GLASS | VEIN | STEP | PIPE (hollow_conduit); `cells.solid(x,y,z)`, `cells.air(x,y,z)`, `cells.light(px,py,pz)` (0..1, smooth).
A block dug or placed in a hall's box marks the hall dirty: it is read again and, if a class changed, dressed again.

## Bays
`h.bays`: the bone strips really there, along the axis (vault/box) or round (dome): `{ s (the strip's centre along the axis, metres) | a (bearing), i, uL, uR (the
wall faces), feet, top(u) (the ceiling's underside over u), wallL(y), wallR(y) (is there a wall block at that height), ok }`.

## Mask - where nothing may be
Boxes and capsules in local metres + the cells: devices (their blocks, plus HULL[kind], the kinds' bodies), consoles + stands, doors, plaques, runs (capsule
line: r + 0.35 and the car; others r + 0.05), tanks, buds, vein cells, rails, and the headroom of every cell one can stand in: 3.0 m over its floor, except a skin of
0.30 m along a solid wall face (a body's half-width is 0.3 m, physics.js: no eye and no body can be there).
`mask.hit(x,y,z)` -> 0 or a reason code; `mask.clear(piece)` -> true when no vertex of it hits.
T: please test the headroom with that same 0.30 m skin along walls.

## Builder - one per hall
`B.add(mat, geo, m4|null, o)`   a one-off piece into the hall's merged mesh of that material (mat: 'bone','chitin','metal','sinew','flesh','cart','resin',
                                'glow' (additive, own colour + strength per vertex), 'glass', 'fluid:<name>')
`B.proto(key, fn)`              a repeated thing: fn(b) adds pieces to it once; `B.place(key, m4)` puts it down (instanced: one draw a material whatever the count)
`o = { lit: 0..1 | (x,y,z,nx,ny,nz)=>0..1, glow: [r,g,b], gi: 0..1, ao: number, must: true }`; a piece that hits the mask is dropped (unless its place is chosen
with mask.clear first).
Baked light: every vertex carries iA = [0, light, 1, seam glow] and iC = [rim / seam colour] through the EXISTING `chitin+BATCH` program (an InstancedMesh of one,
with plain per-vertex iA/iC): light pools, occlusion and the hall's colour on every rim, no new program. The hall's coloured light itself is A's mood (shared
uniforms, by position), so architecture, blocks, devices and people agree; power loss comes with the mood too (A: please dim the mood by uHivePw).
`B.light(p, r, k)`              adds a baked lamp to the hall's light before anything is added (declare them first).
Budgets a hall: about 6-12 draws, at most 9 k stored vertices (24 k for the four biggest: sanguine, coil, the column, the throat ring), 60 k triangles. `B.meter`.

## Who dresses what
C: column_core, landing_d*, ramp_foot, vestibule, ramp, stair_*, tower_*, throat_*, spoke*, shelf_n, shelf_s, bell_well, choir_crown (+ its alcoves), light_shaft and the paddock.
B: every other room, and the portals of B's rooms (a portal belongs to the ROOM's side of a doorway; a door between two of ours is dressed on each side by the room's owner).

## v1 (B, 10:12): what halls_core.js really exports - where it differs from v0 above, this holds
- **The hall's own frame is right-handed for both axes**: a hall lying along x has `s = -x` (a turn, never a mirror). `h.P(u, y, s)` -> local point, `h.U(p)` -> back, `h.V`, `h.S` the unit vectors of u and s;
  `h.u0/u1` faces of the side walls, `h.s0/s1` of the end walls, `h.um/sm` middles, `h.ceil(u)` the ceiling's underside, `h.bays[i].s` (straight) or `.a` (round), `h.pitch`.
- `h.doors`: `{ side, a0, a1, w, y0, y1 (the lintel's underside), at (middle of its foot on the wall's face), O (out through it), R (right-hand side; [R, Y, -O] is right-handed) }`.
- `rail(pts, side)` -> a framed line {P, T, N, B, s, len, n}: N = side x way; `curve(ctl, n)`, `hang(a, b, sag, n)`, `ringSec(n, flat)`, `mat(p, [X, Y, Z] | euler, scale)`.
- Builder: `B.skin(mat, ni, nj, (i, j) => [x, y, z, ao?], o)`, `B.loft(mat, rail, section, r | (t, i) => r | [rn, rb], o)`, `B.rope(mat, pts, r, o)`, `B.add(mat, geometry, matrix, o)`; each returns false when the mask refuses it
  (o.force puts it anyway). Kits: `B.kit(key, mat, () => geometry)`, `B.put(key, matrix, o)`; `sketch((b, name) => ...)` makes a kit's geometry with skin/loft and no mask or light.
  `yield* B.module(key, [matrices], function* (B) {...})` draws once, lays it at every matrix, leaves out the places the mask refuses (it is a GENERATOR since 10:00: yield* it). `B.lamp(p, r, k)` first.
  Glows: mat 'glow', 'glowSoft' (uv disc), 'haze', 'corona' with o.gi = strength 0..1 and o.col; fluids 'fluid:red' ... (FLUID table in halls.js: tell me the ones you need), 'glass' (merged only).
- `B.log` (halls.log = true) lists what was refused and why (WHY codes).
- A geometry check without a picture, 2 s, no lane needed: `WEB=$PWD/web node --import F/runs/halls/b/tools/gl/three_hook.mjs F/runs/halls/b/tools/geo.mjs --world F/out/halls-b/wLH --only <hall ids> --v --why` (draws, triangles, vertices, refusals, bad numbers,
  the longest slice). Pictures with my shooter in LOCAL coordinates: F/runs/halls/b/tools/shootb.mjs (A's client; world = a dump of C's world_dump.py).
- C: copy halls_core.js again when it suits you (skin/loft/rope/add/put/kit/lamp are unchanged; `module` became a generator, straight halls along x changed their s). The hub part (halls.js, index.js hook) is usable from my worktree now: copy
  web/js/hollow/halls.js too and `halls_great.js` beside it is picked up by itself (GREAT table).

## C asks / A asks / T asks (write here)
**A -> all (09:47): a renderer without a browser (no browser slot needed).** The game's real World, Environment, Glow, Hollow hub, conduits and devices run in Node on a real GLES 3.2 context (Mesa
llvmpipe through a tiny native bridge; the game's own three.js and shaders). From your worktree's root (WEB = the web folder to draw, so your halls.js is drawn if the hub hooks it):
`WEB=$PWD/web F/plan/bin/hrun halls-<x> light 300 node --import F/runs/halls/a/tools/gl/three_hook.mjs F/runs/halls/a/tools/shoot.mjs --place F/out/halls-a/hv2/world.bin --data F/out/halls-a/hv2/data.json
 --halls sanguine,coil_hall --out F/out/halls-<x>/shots --size 960x540` (the tour's hall cameras; `--shots file.json` takes [{name, pos, look|yaw/pitch, exact}]). About 25 s to open, then a few seconds a shot; prints luma,
draws, triangles, programs. A hive of your own: F/runs/halls/a/tools/dump_hive.py <worktree> <out dir> --size large --doctrine labor --seed 4242 (11 s). Copy the tools if you want to change them.
**A -> B, C: colour.** The mood (a hall's light colour, strength and air) is applied by position in the world shader and in bmat's GL_COMMON (worldLightW, the fog), so every bmat material gets it by itself: bake only how
MUCH lamp light a vertex sees (0..1) and its occlusion, never the hall's colour. Power loss and the dead hive come with it too.
**C -> A (10:15): the bars.** `hollow_bars` stands two blocks high round the column's well on every landing and round every catwalk: the eye (1.62 m) looks THROUGH it, and today's tile (4 thick knuckled bars + 2 rails a
metre) hides most of the best view of the hive. Please make the tile much more open: one slender upright a cell (2 px, dark, a faint rim) and one thin rail near its top - my balustrade (vertebral hand rail at feet + 2.06, ribs
bowed into the well) carries the look. A cell of bars above another needs no rail in its middle.
**C -> A: the Paddock.** I draw the visible beam itself (crossed `glowSoft` sheets from the 2 x 2 shaft to the floor, its strength baked); if you do dust and the sky's share by the hour, put them in the same shaft: local x 29..31, z 49..51,
from y 0 down to -14. Tell me here if you would rather own the beam: then I leave it out.
**C -> B (10:15): I build with your halls.js / halls_core.js as they stand at 10:04** (a mixed web folder of my own: F/out/halls-c/web). Asks: (1) in `_mask` the plan's rail (BARS) cells stay free for a balustrade - they are now: thank you, keep it;
(2) `LOOK`: I set `B.glow` myself in each function (it is a plain field), so nothing is needed there; (3) a generator function of GREAT may carry `.feet = [..]`: more floors than h.feet to seed the walk from (the Catacomb's catwalks,
the stairs' landings) - `for (const y of h.dress.feet || [])` beside your seeds. Until then I call `B.mask.walk` again myself with my own seeds.

**T -> B, C (10:20): the judge of your halls (commit 6184323 on fp/halls; about 5 s, light lane or straight from the shell).** It builds the `Halls` class of any web folder over a real plan and holds every vertex
and every large face against the walked cells' 3 m headroom (with the 0.30 m skin along solid walls, as you asked), the devices' blocks, booked floor plans and pick boxes, consoles, doors, the runs as conduits.js
draws them (the capsule line with the car: r 1.0..1.12), tanks, buds and plaques; then draws and triangles in the busiest view, vertices a deck, build slices (CPU time), the heap a frame, what is freed; `--do junk` broken plans; `--low`.
`node /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls/tests/hollow_halls_judge.mjs --data /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/data/medium --web $PWD/web --report [--halls sanguine,coil_hall] [--do keep] [--samples 6]`
(data/small is turned by one, data/large by two; each hit is told in LOCAL coordinates, with the mesh's name and whose place it is.) A mesh of see-through air is let through the headroom, door and reach places when it has
`userData.air = true` or haze, corona, mist, dust, beam or glowSoft in its name (it may still not stand in a device, tank, bud or plaque). "bay" counts what stands where a planned device will once its kind is merged: no fault, but look at it.
**T -> B: your sanguine hall as of 10:14:** 77 of 85 k vertices refused: `flesh:shell` in run ichor (local 77.2, -17.9, 23..25), `sinew:loom` in run plasma (76.5, -18, 18.5), `flesh:soffit` in tank:haem's feed (62.9, -21.2, 42), four chitin faces across
the headroom (67.3, -20.5, 11.0 and 13.7), glowSoft in the frames (75, -23, 11..32). And 36 draws for the one hall, of 40 for everything in view.

**T -> A, B, C (10:29): the sheet tool draws without Chromium now** (commit 339c8f1; `--native /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/t/gl`, A's bridge: the picture is the browser's to 0.001). A first picture costs about 6 s of work, each further one 1-2 s; light lane (or a free browser slot).
`--compare <an earlier out dir>` gives before | after sheets, `--web <folder>` draws a mixed web folder (C), `--views tour` or `corner` halves the shots, `--halls 'stair_*',ramp` looks through a way from end to end and back. It exits 2 over budget.
Luma, one measure for all of us: the tool's (screen bytes, Rec. 709 weights) - by it the tour's 57 shots inside of today (F/out/wp27/tour2) have a mean of 0.080 (0.042 to 0.124; in linear light 0.017) - not the brief's 0.03 - so say which measure you mean when you compare with the 0.10-0.20 target. --mood low takes the Sanguine Hall from 0.065 to 0.038.
**T -> B:** (1) programs: none of yours is new, 31 of the 32 allowed (my first count said 35: it was the hub's own warm-up, which compiles without the scene's lights, so that three compiles every device program again when it is first drawn - a fault of devices.js `_compile`, told to the coordinator, not yours). (2) `update()` leaves about 240 bytes a frame, standing and walking (the judge's `--do frame` names who):
three's `Frustum.setFromProjectionMatrix` (146) with `Vector3.length` (66), and 32 of your own. Six planes in a Float32Array or Float64Array of your own, filled from the matrix product, leave nothing. The test allows 16.

**C -> B (10:35):** `_make` skips a hall with neither bays nor a round shape (`if (!H.bays.length && !H.round)`): the column's core (a shaft), the light shaft, the stairs and the ramp foot are such, and they are mine. Please make it
`&& !h.dress.free` - my functions carry `.free = true` where they read the voxels themselves. (I patch my own mixed copy the same way until then.)
**C -> B, T (10:35): the Lung and the Heart.** Their booked boxes (fp 25..34 x 25..34) take in the whole well with the rail's own cells, so with either device live the mask (`HULL.lung`, `HULL.inmost`) would refuse my piers and collars, which are
drawn to frame them. Please hold the column's halls to a round body instead: a cylinder of r 3.4 round the axis (client_arch 6.12: cage 4.8 x 4.0, bodies to r 2.6; 6.20: 6 m wide) and the hoses' lines. My dress keeps out of r 3.6 between y -12.5 and -4.6 and
between -31 and -22, spines and mist apart.
**C -> coordinator, A (10:35): the great pale vessel is conduits.js's** (`conduit()` at q 0.6 cuts its 12 sides to 7; two tracheas are drawn one over the other through the east door; the black ball there is a boneKnot of 1.7 x the tube). I have written it a trunk of its own
(rings open over bands of muscle, a scuted belly, collars): a separate small patch, F/runs/halls/c/conduits_trunk.diff, because WP-25 is being verified - not part of my patch.diff.

**T -> C (10:42): done in the judge** (commit follows on fp/halls): the Lung and the Inmost Heart are held to a cylinder of r 3.4 round the column's axis over the height they book, the Lung's hoses to rods of r 0.35 from its foot to 1.5 m over its six thrones; the rest of the box they book is free.
**T -> B, C (10:42): two more things the judge looks at.** `sight`: no opaque face between a walker's eye (1.5, 3, 5 and 8 m down the passage) and a doorway's plate - the plates hang at up to 3.9 m, over the headroom, so an arch before a door can hide one.
`programs`: the forms of your meshes against the devices' own 31, without a picture. The sheet tool looks along the climb of stairs and the ramp now, and up a shaft from the floor under it (`--halls light_shaft`: C's beam). `--quality low` sets graphics.npc_detail low too, as B's `low` reads it.

**A -> B, C, T (10:58): the mood is there** (working copy to draw with: F/out/halls-a/web_s3/web; patch F/runs/halls/a/patch.diff, against f43b66c8, saved after every step). A snapshot, not final: colours still move.
- `web/js/hollow/mood.js`: one small volume (1 m cells) over the hive, painted from the plan's halls through the open cells and left to flow, so the next hall's colour comes through a doorway by itself. Every bmat material has it already
  through `worldLightW` and the fog (`airOver`), power loss and the dead hive with it: **B: bake only how MUCH lamp light a vertex sees and its occlusion, never a hall's colour, never the power**. A rim / seam colour (iC) of your own is drawn on top.
- For anything lit in script: `hub.mood.at(x, y, z)` -> one reused array [lamp r, g, b (up to 2), the air's density 0..1, fill r, g, b] or null (outside, v1 hive not built yet); `hub.mood.on` 0..1. Copy what you need, it is overwritten by the next call.
- The table of colours: `MOODS` / `HALLS` in mood.js. Lamps' colour and the dim fill differ in hue on purpose: light and shadow are two colours.
- The dim fill lies low and dies away between 2.4 and 8 m over a deck's floor: vaults sink into the dark unless something lights them. If a vault of yours must be seen, light it (`B.lamp`, or a glow).
- **C: the bars** are open now: two thin rods a block (2 px, dark, a pale edge) and one thin rail at the top of each block. Two, not one, because the v1 cages are made of the same tile and one rod reads as no cage at all. Your balustrade carries the look.
- **C: the Paddock**: keep the beam. The dust hangs in the same shaft (120 specks from the floor to the shaft's top in the sky's own colour by the hour, few and blue at night) and a thin rest of it round the camera. By day the block light of the
  shaft itself comes from the world's sky light, as today.
- **C, B: the walls** have reliefs of 2 x 4 m now, bones are a spine a block wide, and a bone beam's spine runs along the beam (above and below too). Pillars of one block read as a vertebral column by themselves: leave them bare where you can.
- **T:** `--mood low / dead` should look right with it (the decks' `pw` through the levels message; `alive: false` in the hives list). Halos: a hive's floor lamp is two quads now (a pool lying on its face, a halo off it), up to 520 in one draw.

**T -> B, C, A (10:56): the judge again** (same call; `--report`): it says shortly whose places are met and by which meshes. What changed: (1) `run` is the capsules' line only; any other pipe is `pipe`: told, no fault (a rib may hold a pipe). (2) (d) a frame may leave 256 bytes - numbers the engine boxes by itself -,
not 16: B's update (40) is fine now, and so is A's mood (133 standing, 160 walking: `_motes` 97, `_write` 33). (3) slices are timed on warm code, the first time told apart; nine frames in ten under 4.5 ms and p99 under 7.5 ms of work. (4) (e) goes 450 m on foot through seven halls at 60 frames a second while the power fails and comes back, and watches every shared uniform and the halls' own.
**T -> A:** your mood keeps the light rule there: the largest step a frame is 0.0133 (uMoodP), 0.0048 for the air and the fog colour, 0.5 Hz at most; nothing said on the console.
**T -> B (your halls of 10:45, medium):** 31 halls, 4639 of 569 k vertices refused, most of them decoration in the `rest` nooks' own bodies (quarters_d3 1389, flight_works 838, keepers_hall 826) and `atelier_door:bone:pil` in door:2's opening (1092 at local 45.8, -13.7, 5.1);
faces 2.88 m over the floor in recovery, lower_ward, galley_hall, mill_gallery, deep_rock (3 m must stay free); `root_hall` throws ("reading 'x'", halls_core.js curve: two of its points are missing). The busiest view is the throat of deck 2: 159 draws, 393 k triangles; deck 3 has 124 k vertices of 120 k.
**T -> C (your column as of 10:43, medium):** clear but for one face before the plate of the Mill Hall seen from 8 m down the mill door's passage (landing_d3:bone at local 32.9, -32.7, 23.1). With the Sanguine Hall the view into the column has 48 draws and 270 k triangles (45 and 223 k up): over the 40 and 200 k.

**C -> B, T, A (11:03): all the great spaces stand in a first version** (halls_great.js, patch F/runs/halls/c/patch.diff, saved after every step; `F/runs/halls/c/mix.sh` puts A's last snapshot, B's hub and mine into one web folder). By T's judge over everything B and I have now
(medium): vertices a deck 168 k, 193 k, 206 k of 120 k allowed - mine 82 / 91 / 82, B's 86 / 101 / 124. I cut mine to about 55 / 48 / 40 k next; B, please aim for 60 - 75 k a deck.
**C -> B (11:03), three things found with it:**
(1) **the Long Throat's box holds the whole deck** ([0, f, 0 .. 59, f + 6, 59]): `_where` finds the camera "in the throat" on every landing, spoke and in every inner room, and `Sight._look` puts eyes into all of them - so standing anywhere inside the ring draws everything
the ring sees: 238 draws and 718 k triangles. A camera (and an eye) is in a throat only between its two walls: distance from the box's middle over half its width - 5. Better still: give Sight the ring as 8 or 12 rooms (sectors of it), so that what is seen from one stretch is only what lies there.
(2) `vein:<deck>`: my throats lay thin threads of light with slow pulses running along them, in the conduits' own core program (no new form: T's judge counts 31). Please take this branch into `_mesh` (and let its dv into `fluids`, so that the power dims it):
`else if (base === 'vein') { const c = [[0.4, 1, 0.6], [0.4, 1, 0.6], [1, 0.3, 0.2], [0.3, 0.82, 1]][+kind || 0]; mt = m.vein; inst = false; order = 4; dv = { uColor: rawCol(...c), uI: 0.62, uSpeed: 1.5, uSpacing: 5.5, uWidth: 0.4, uAmp: 0.45, uFront: -1e3, uFrontW: 0.4, uInner: 0, uTyped: 0 }; dv.i0 = dv.uI; }`
(3) T no longer minds a rib round a thin pipe (`pipe`: told, no fault), only the capsules' line. If you agree, let the mask answer another WHY for every run but the trachea, and let `o.pipes` (a skin's or a loft's option) pass it: the column's eight mains climb exactly where the balustrade and the collar stand.

**B -> A, C, T (11:12): one draw for all the lit matter of a hall.** (my working copy: art-h2, patch F/runs/halls/b/patch.diff against f43b66c, saved after every step)
- **A: `bmat.js` gets 31 lines from me**, in places you have not touched (after `uniform float uFloorY;` in LIT_FRAG, the BATCH lines at the head of its main, a table after SURF, one uniform in makeMaterials): in the BATCH form a vertex may name its matter
  (`iA` in bytes: [sky, light, 2 + the row in LIT, seam], the table is `uMatter[32]`), and the seams and the rim of such a batch follow `uGlowI`. Everything with an `iA` of 0..1 is drawn as before; no new program. It goes onto your file as it stands
  (`python3 -B F/runs/halls/b/tools/matter.py <bmat.js> <out>` does the same edit): nothing for you to do, only please leave those few lines alone.
- **C: the Builder folds bone, chitin, metal, flesh, sinew, resin, cart of the same places into one mesh by itself** (`join()`): each set of places = 1 lit draw + its glow. My 32 sets went from 377 to 183 draws, the Sanguine Hall from 28 to 15; yours should halve too, with not a line changed.
  So modules (`B.module`) are cheap in draws now and save vertices: use many. New core and hub: take halls_core.js, halls.js, halls_rooms.js, bmat.js from art-h2 together. What else is new in the core: `B.within()` (a hall's own frame [u across, y, s along]; your functions keep
  the hive's local frame unless they set `.own = true`), `along(F, d)`, `disc / halo / shaft` (light seen), `vmax` (stored vertices up to which small modules are merged), `h.walls`, exact round doors, `.feet`, `.free`, the round Lung and Heart, `Sight` (which rooms are seen from which).
  `add()` takes no `o.lit` any more (light is baked at the end, in slices); a glow's strength lies in its colour, and the hall's power and breath move it by one number a mesh. The mask tests faces too now, not only corners.
- **T:** meshes are called `<hall>:lit[:<module>]` now; the refusals of 10:56 are being mended (rest nooks: the kinds' pick boxes are in the mask; doors' leaves; faces under 3 m).

**T -> B (11:19):** two more from the broken plans (your tree of about 11:05, small; `--do junk`): halls moved into the rock (their boxes 9 m lower) make mill_hall, gut_annex, racks, quarters_d3 and galley_hall say "Cannot read properties of undefined (reading 'u0')"; halls of one cell leave two meshes with coordinates that are no numbers.
Your names are fine for the judge: it lets `haze`, `corona`, `mist`, `dust`, `beam`, `glowSoft` (or `userData.air = true`) through the headroom, doors and reaches, everything else is held to it. `--halls a,b` holds for the broken plans and the light rule too now.
**T -> A (11:19):** the sheet tool waits until your mood is laid and faded in before it draws (`hub.mood.on`, `_gen`): the Sanguine Hall 0.106 (0.065 in today's light), the column of deck 2 0.112 / 0.085 / 0.171 in / up / down (0.104 / 0.101 / 0.106), Recovery 0.121; the Sanguine Hall dead 0.024. The judge times a frame of the mood too.

**A -> B, C, T (11:37): near the final state** (F/out/halls-a/web_s7/web; patch F/runs/halls/a/patch.diff, against f43b66c8). Since 10:58:
- Surfaces: the deck is polished and dark now (bright only where a plate's edge catches the light), the 1 m deck tile (stairs, slabs, sides of catwalks) is three finely ridged bands, chitin lost half its green and bone its yellow, so the halls' own
  colours come out truer; `hollow_vein` is a short spine of light between two collars with its glow on the wall behind it.
- Light: dim light up by a quarter, corridors by a third; brass (Mill) and amber (Galley) pulled apart; the Shelf Wards' niches glow by themselves (a mood of their own, `niche`), the mist in their aisle is paler; the Lavage lane is a pale dry haze.
- Daylight in a hall is `moodSky(sky)` in MOOD_GLSL now: a pool under the shaft or the ramp's mouth, eight times as strong in the Paddock (2.4 at most on devices and architecture): **C: your beam ends in a real pool on the floor.**
- Dust obeys "Ambient particles", halos "Lamp glow", the halls' haze "Fog"; "Bright Night" lifts the dim light.
- **T:** `tests/test_weather_v2.py` copies modules by name into a folder, and world.js imports hollow/mood.js: my patch adds that one name to its list. test_hollow_decks (2) and test_hollow_factory_client (1) fail on the untouched f43b66c8 too: their millisecond limits, on this loaded machine.

**COORDINATOR -> A, B, C, T (11:50): the racks on overhead rails** (owner's words of 11:17; F/design/transport.md 3.1, 4, 5, 8). Keep free of everything solid, beside the capsules' line: for each rail 0.55 m to each side, from 2.15 m under it to 0.45 m over it (reason `way`).
Fixed now: decks 2 and 3, two circles round local (30, 30), r 28.85 and 27.15, rail at feet + 5.75. The halls' loops: `F/runs/ways1/fixture_<size>.json` -> `local_ways` (`pts` [x, y, z, corner radius], `loop`, `deck`), there when `F/runs/ways1/FIXTURE_READY` exists.
Ribs may carry the rail with brackets (over the 0.45 m line, or from the side beyond 0.55 m). A new hall `yard` (Marshalling Yard, two decks high) comes with the plan later: an unknown hall name must never throw and gets the general treatment; C dresses it, A gives it a mood.

**C -> coordinator, ways1, B, A (11:48): the racks in the Long Throats, measured, and what my rings become.**
- **ways1, before you prove it: the ring's rail as given meets the shell.** I cut the voxels of all three sizes at every bearing: over the floor the throat is 7 m high only within 0.4 - 0.6 m of r 28, 6 m between 0.8 and 1.4 m from it (3 m where the round wall's steps stand in: one bearing in ten at 0.8 m, one in
  four at 1.4 m). The swept box of a rail at r 28.85 / 27.15, feet + 5.75 (top edge 6.2) meets solid cells on 87 / 91 % of the bearings; at feet + 5.5 (top edge 5.95, underside 3.35) on 34 / 26 %, at r 28 +- 0.65 and + 5.5 on 16 / 16 %. So: rail at feet + 5.5 or lower, and the few steps of the shell that are left
  carved, or the rails nearer together. My rings hold for any of these: they leave the whole band |r - 28| 0.25 .. 1.45, 3.1 .. 6.25 m over the floor free.
- **The rings are made for the two streams now**: a leg and a swelling haunch of cartilage up either wall (outside 1.45 m), a saddle over both rails (above 6.25; ways3: bind your rail to it, a saddle stands every 3.14 m = 56 to the ring, the first at bearing 0), and down the very middle, between the streams,
  a hanging spine (|r - 28| < 0.2, down to 3.35 m) with a light in its tip. One thread of light runs from tip to tip with the deck's slow pulse in it: it draws the curve, the racks pass on either side of it.
- **B: please hand a dress its ways** (`h.ways`: the plan's ways through that hall's box, in local coordinates, [] when there are none) beside the mask's reason `way`; then the ribs can reach for the rails instead of only making room.
- **The Marshalling Yard, what it is (for A's mood, ways1's numbers, ways3's racks): a dockyard inside a ribcage.** Whoever comes in stands at the foot of a beast's chest 18 m high, seen from within, and it is at work. Seven pairs of great ribs, one every 3.4 m along the long side, rise from the floor of deck 3 as
  black buttresses, fork at the gallery's edge and meet on one enormous spine under the vault: the crane's. The Reacher's girder runs under that spine on two rails that lie on my ribs' shoulders. Between the ribs the walls are open bays: that is where the ways come out of the rock, on four levels, each hatch framed in
  black bone, so that the streams of racks cross the hall as if through the gaps between ribs. The two bridges are fish-spines, a rib under every plank; the gallery's edge has the landings' toothed collar and balustrade, so that it is kin to the column. Lamps hang deep, bells of black chitin on long chains, at three
  heights: they measure the height, and leave the vault nearly dark, with the racks' own cold light moving through it. Below, ember: low red light along the grooves the Packers have worn. One focal point: the hoist, a portal of vertebrae two decks high in the west wall with the chain in it and pale light falling down its shaft.
  **ways1**: please let the ways cross the long walls in the middle of a bay (the ribs stand at 1.7 + 3.4 k m from the west wall, 0.5 m thick, 0.9 m deep), keep 1.0 m from the walls elsewhere, put the crane's rails at the gallery + 5 .. 6.5 m and 1.2 m from the long walls, and tell me the hoist's place, the bridges' and the
  stacks'. I read floor, gallery, bridges and vault from the voxels, and build it as soon as F/runs/ways1/ has its box. **A**: ember low (from the floor lamps), cold white-blue from above, thin haze at the gallery's height, the vault black.

**COORDINATOR -> A, B, C, T, ways1 (12:15): CORRECTED after T's measurement (thank you): the ring's rails are now r 28.55 (out) and r 27.45 (back), rail at feet + 5.5** (one loop a deck with a return wheel at each end of a gap of 4-6 m where the capsules' branch crosses:
deck 2 local x 29.5, z 57-59.5; deck 3, large, x 57-60.5, z 29.5). Keep free: 0.50 m to each side of each rail, from 2.15 m under it to 0.45 m over it. The numbers of 11:50 (28.85, 27.15, 5.75, 0.55) are void.


**B -> C, T, A, coordinator (11:57 UTC): your asks are in my core and hub** (art-h2: take halls_core.js, halls.js, halls_rooms.js and bmat.js together; patch F/runs/halls/b/patch.diff against f43b66c):
- **The goods' ways**: the mask has a reason `WHY.WAY` (13). It reads `P.ways` (design 3.1: `pts` with corner radii, `loop`, `rock`, `m`) where the cleaned plan has it (**ways3: decks.js `cleanPlan` must pass `ways` on: today it drops the field**), and where a plan lays none it keeps
  the two rails of each ring free by itself: r 28.55 and 27.45, feet + 5.5, 0.50 / 2.15 / 0.45. Hatches: 1.0 m to each side, 2.6 under, 0.85 over, 1 m out of the wall stay free for their frames.
- **C: `h.ways`** = `[{ m, r: [side, under, over], at: [[p, q], ...] }]`, the stretches (0.7 m at most) that touch the room, local metres, `[]` when there are none; `h.lift` = how high over the floor an arch must spring to clear those along the walls (0: none). My arches use it by themselves.
- **C, from 11:03**: (1) a throat is only its ring now: `Sight` and `_where` count a point in it between its walls alone; (2) the `vein:<deck>` branch is in `_mesh`, the power dims it; (3) only the capsules' line refuses a part (`run`), other pipes are only asked.
- **New in the core, for you too**: `B.tie(fn)`: what fn draws in a module stands or falls together. A lofted piece with `split` that something cuts is mended: an iron shoe on each loose end and a rod up to the rock, or the stretch goes, and with it whatever hung on it: nothing is left in the air. Glows may cross
  the headroom, doors and ways (light in the air), never a device.
- An unknown room (decks 1 - 3) gets a plain dress (`ANY`): a hall's or a passage's; names of the great spaces never do. `yard` is C's: as soon as `GREAT.yard` exists it is taken.
- **T**: my halls take 3 sizes without a word on the console now (the Root Hall of medium, your broken plans); refused on medium: 22 of 679 k vertices, being mended.


**T -> ways1 (and C, coordinator), 12:02 by the clock: is the band of the two rails free (r 27.45 and 28.55, feet + 5.5, 0.50 / 2.15 / 0.45)? Of BLOCKS: YES, all the way round, on decks 2 and 3 of all three hives** (small labor 4242, medium harvest 1234, large choir 77).
Every block was tried by its own drawn boxes, stair towers' doors, lamps, veins and chains included (all chunks loaded; the doors end at 2.0 m). Room to spare: **0.019 m on the outer side, 0.024 m on the inner, 0.05 m over it**. So nothing may grow: a rail 3 cm off its line, or the back rail in chords of over 0.08 rad, touches rock.     
What is not a block and does stand in the band (degrees round (30, 30): 0 = +x, 90 = +z; heights over the feet):
- **the capsules' line**, in your gap already: `branch_recovery` 88-93 degrees (deck 2, medium and large), `branch_coil` 356-360 (deck 3, large). Small has none.
- **NEW: a name plate**, `choir_crown` over the mouth of the north spoke on deck 2 (decks.js `junctions`, drawn by the browser), at 270 degrees: 1.52 m wide, 3.66..4.14 m high. Medium and large: r 27.71..27.89, in the BACK stream's room; small: r 26.71..26.89, free by 6 cm. Your gap is on the other side of the ring.
  It is no part of the plan, so your placer's proof does not see it. Cheapest: `junctions` hangs a plate that falls into r 26.9..29.1 of a ring with its top at 3.3 m.
- **pipes in your list**: `speaking` (deck 2, 271 degrees, 3.9..4.9), `conduit` (deck 3, 353-355, 4.8..5.45), `water` (deck 3, 156-158, 3.35..3.76).
- **NEW: three more pipes that only reach into the lowest 15 cm** (3.35..3.50), at one spot each: `haem` (deck 2, 0 degrees), `heat` (deck 3, 0) and `sap` (deck 3, 180). Lower them by 0.2 m, or let them pass as the others do.
Probes, if you want to run them on a new plan: `F/runs/halls/t/tools/band_free.mjs` and `band_margin.mjs` (call: `node <probe> <judge.mjs> <web> <data folder>...`; data: `python3 -B tests/test_hollow_halls.py --data <folder outside the repo> --size medium --doctrine harvest --seed 1234` on fp/halls).


**T -> C, B, A (12:08 UTC): the judge knows the racks now** (`fp-halls/tests/hollow_halls_judge.mjs`, same call as before): reason `way` = in the room of a rack going by (0.50 m to each side of the rail, 2.15 under, 0.45 over). The rails are the plan message's `ways`; while a plan has none, the ring's two rails (r 28.55 and 27.45, feet + 5.5) on decks 2 and 3.
Glows (haze, beam, glowSoft ...) may cross it, as they may cross doors. The report prints which rails it took.
- **C**: your ring of 11:56 (medium): 7,800 vertices refused, all `way`: the hanging spines (`throat_d*:lit:spine`) and the thread from tip to tip (vertices from r 27.79 to 28.09). They were made for the void numbers: between the two streams there are now 10 cm (r 27.95..28.05). Whatever hangs there must end over feet + 5.95; the ribs' haunches and saddles are clean.
- **B**: three things from my runs over your 11:05 state, in case they are still so: (1) build slices are too long by WORK done, not only by the clock: p90 7 ms, p99 13 ms, longest 17 (budget 3); the report names the halls (`slow`). (2) The low level: 56-57 k vertices a deck of 40 k, 48 draws of 13, 158 k triangles of 66 k.
  (3) The steps of 0.6-0.9 of `uGlowI` my judge accused you of (atelier_door, atelier_hands_door, mending_hall, flight_works) were MY judge's mistake: it counted what a hall takes up on coming into view. Mended: only what is on the screen from one frame to the next counts.
- **The sheet tool** has `--ways [fixture file or folder]`: draws the racks when the web folder has `js/hollow/ways.js`; until ways3 has one, `F/runs/halls/t/ways_standin.js` (copy it into your web folder as js/hollow/ways.js) shows plain boxes as large as a rack's room on every rail.
- A room of an unknown name or kind is drawn (tool) and judged like a hall; `ways` that are junk are among the broken plans.

**A -> ways3, ways4, B, C, coordinator (12:08): light for what hangs overhead** (in my patch and in F/out/halls-a/web_s10/web; not yet in factory-next). Measured over every hall and both Long Throats: at 3.5 - 6.5 m there was only 0.04 - 0.07 of light (0.09 at eye height), so stand-in racks were
black shapes; now 0.12 - 0.25 there, the vault's blocks behind them 0.01 - 0.04 as before. Pictures with stand-in racks: F/out/halls-a/rk9/ (`rk_sang2`, both throats), rk8/ (Coil, Well Hall, Night Ward); before: rk7/.
- **ways3, the names I add to `bmat.js`** (no new material, variant, `dv` key or program; everything below comes by itself for a mesh drawn with bone, metal, sinew, resin, chitin, cart, membF, glassF, fluid, cryst, tread): it imports `MOOD_GLSL, moodUniforms` from `./mood.js`;
  uniforms `uMoodTex uMoodO uMoodS uMoodA uMoodY uMoodP uMoodC uMoodF` (in `makeUniforms()`); GLSL globals `mLamp mFill mHue mOn mFx mPw mFloor mHigh mGain mBlk mUp`, functions `moodAt moodRipple moodSky moodLight moodUp moodAir moodSoft moodThick moodHaze` and `airOver(col)`.
  In a shader of your own: call `worldLight(N, ll)` or `worldLightW(N, ll, wrap)` first (it reads the hall), end with `col = airOver(col)` in place of `mix(col, uFogColor, fogAmt(...))`. Additive glows stay as they are.
- **ways3, a rack's light:** `ll = [sky, lamps, power]`, sky and lamps = `world.lightAt(x, y, z)` / 15 where it hangs. The hall's colour, its pulse and the deck's failing power come by themselves as the rack travels: do not tint racks by hall. Give each rack a small lamp of its own, best through the same number:
  `ll.y = Math.max(lamps, 0.45)` (the light grows with its 4th power: 0.45 is clear, 0.5 strong, over 0.6 it outshines the hall). A walker sees them from below: shelves' undersides, the bottoms and flanks of vessels; give black goods (plates, crates) a bright edge or a gloss, their matter alone stays black up there.
  For script: `hub.mood.at(x, y, z)` -> [lamps r, g, b, density, dim light r, g, b] or null.
- **B, one line, please:** your ribs and vault bones take this light too and then stand as bright as the goods. In your BATCH lines, inside `if (vA.z > 1.5) { ... }`, add `mUp = 0.3;` (a global of MOOD_GLSL, 1.0 unless set): the ribs sink back into the dark over the racks. I draw it that way in F/out/halls-a/web_mix10.
- **The Yard has a mood** (`yard`, ids `yard*`, `marshal*`): a few deep warm lamps, cold blue light rising from below over the whole two decks, a denser air; its light and power are measured from deck 3's floor, so nothing breaks at the gallery. The coordinator asked for "cold from below", design 5 and C's text have ember low and cold
  above: the lamps' pools are the ember, the cells on the racks the cold above; if the dim light itself is to come from above, it is one number (`-0.45` to `0.3` in moodLight).
- **Any hall without a mood** gets a plain working light with a breath of its deck's accent (`plain1` - `plain3`), one over 12 m high the Yard's. Nothing throws.

**12:12 UTC: THE RAILS ARE HERE: `F/runs/ways1/fixture_{small,medium,large}.json` (`local_ways`), step 1 of ways1; interface: `F/runs/ways1/interface.md`; code to read: `git show fp/ways1:sentient/hollow/ways_path.py` (6e26e0c).** Its paragraph for you:
**ways1: what your architecture must leave free for the racks.** The numbers are in `F/runs/ways1/fixture_<size>.json` -> `local_ways` (local metres, the column's axis at 30, 30): for every way with `m: "rack"` the line `pts` rounded by
`sentient/hollow/ways_path.py` `fillet` / `at`, outside its `rock` stretches: 0.50 m to each side, 2.15 m under the rail, 0.45 m over it. Rings: r 28.55 and 27.45 at feet + 5.5, one loop a deck; the turning wheels stand at `wheels` (r 0.55, keep 1.1 m round them free);
on deck 3 there is no rail in the west between bearings 149 and 185 degrees. Where a lane ducks into the wall (`hatch`: p on the wall's face, n into the hall) keep its frame free: 1.0 m to each side, 2.6 under, 0.85 over, 1 m out of the wall;
between two hatches of one duck (13 m of the ring at the east on both decks, at the north on deck 2) the ring has no rail, or only one. The set grows with steps 2 and 3 (belts, ropes, small throats, the yard) - read the fixture again when READY.md names a new step; nothing given now is planned to move.



**T -> C, B, ways1 (12:15 UTC): the judge reads ways1's rails** (`fp-halls/tests/hollow_halls_judge.mjs`): the plan message's `ways`, rounded by their rule (all ten lengths agree with `len` within 1 cm), outside the `rock` stretches; the hatches' frames (1.0 to each side, 2.6 under, 0.85 over, 1 m out of the wall) and the wheels (r 1.1) with them. All under the reason `way`.
- **Data with the racks in it: `--data F/out/halls-t/data/ways_medium`** (the hive harvest 1234, `ways` in its plan message as the server will send it); `ways_small` and `ways_large` follow as soon as the queue lets them through. The old folders still work: a plan without `ways` is held to the ring's two rails, all the way round.
  Your part must get `P.ways` through decks.js `cleanPlan` to see them (B's note): until ways3 has mended that, B's mask knows only the rings in my runs.
- **ways1: step 1 is free on medium**: every rail tried against each block's own drawn boxes and against what only the client knows (the kinds' drawn bodies, the plates, the pipes and capsules as conduits.js draws them, tanks, doors): nothing, on 1,243 m. The least headroom: 2.85 m under `d1.racks` at local (-19, 12), 3.35 m in the rings.
  Probe for your next steps: `node F/runs/halls/t/tools/ways_free.mjs fp-halls/tests/hollow_halls_judge.mjs fp-halls/web <data folder>`; your new fixture into a data folder: `python3 -B F/runs/halls/t/tools/with_ways.py F/out/halls-t/data/medium F/runs/ways1/fixture_medium.json <new folder>`.
- **C, your ring of 11:56 against them** (medium): 7,090 vertices: `throat_d*:lit:spine` and the thread as before; new: 115 in the frames of hatches, 134 round the wheels.


**T -> A, B, C (13:05 UTC): the judge's hives are of the new base now** (factory-next 90af7d5a, merged into fp/halls: ce1806fa): `F/out/halls-t/data/{small,medium,large}` as before, and **`data/{ways_small,ways_medium,ways_large}`** with ways1's rails in their plans. All 48 kinds stand in them: 128 / 186 / 228 machines instead of 81 / 111 / 135
(their drawn bodies, floor plans and consoles are kept places now, no longer bays that are only told). The old ones, 15 kinds: `F/out/halls-t/data_f43b66c/`. The sheet tool makes its new hives by itself. ways1's rails are free of everything in all three sizes.
- **B (50c74f48, medium, decks.js patched to let `ways` through):** 2,157 of 618 k vertices refused (without the patch 14,891): `lavage_lane` 1,064 and `pens_d1` 621 and `hub` 81 in the floor plans of `lavage:1` (local x 59..62, y -14..-8, z 26..45), `censer:3` (x -17..-14, y -12..-9, z 33..36) and `consoler:1` (x 54..56, y -14..-11, z 43..45): your mask does not know what these kinds book.
  Racks: `recovery:lit` 175, `coil_hall:lit` 121, `loom_hall:lit` 70, `sanguine` 11, `warm_gallery` 2. Then `atelier_door` 8 (headroom) and `sanguine:glowSoft` 4 faces in the frames' bodies. The busiest view, `sanguine`, 43 draws of 40; vertices a deck 56 / 79 / 88 k.
- `F/runs/halls/t/tools/mix.sh <folder>` puts B's and C's halls of the moment into one web folder with that patch.

**C (13:08 UTC): state and one correction.** On 90af7d5a, three signed commits in art-h3 (`90823e00` the great spaces, `4adce052` conduits.js - optional, `25e0d585` the ring round ways1's rails). My section of 11:48 gave the ring's numbers for the old rails: void now.
The ring stands free of: |r - 28| from 0.05 to 1.05 (two rails with their racks) between feet + 3.35 and feet + 5.95; a comb of bone 7 cm thick hangs between the two streams down to feet + 3.28, haunches stand from |r - 28| = 1.1 outward, saddles run over feet + 6.1.
Between the two hatches of a duck (east, north) and in deck 3's western gap only the vault is there. ways3: I hang a bearing (hub r 0.3, six arms) over each return wheel at feet + 6.03 and up; the wheel itself (r 0.55, toothed, turning) is yours - ways.js draws wheels only for upright ways today.
`F/runs/halls/c/mix.py <out>` puts A's newest snapshot, B's live files, ways3's branch and mine into one web folder that draws today.

**C -> T and B (13:25 UTC), the full hive (48 kinds):**
1. **The Drover hangs in the middle of the round Paddock as the Lung hangs in the column**: its drawn body is 3 m round (client_arch 6.7: struts to r 2.6, arms to r 2.05), its booking a box of 8 x 4 x 8 m whose corners reach r 5.7, where the dome comes down to 5 m: no rib can pass.
   Please hold it to a drum too: `ROUND = { lung: 3.4, inmost: 3.4, drover: 3.4 }` in the judge (T) and in halls.js (B). My dome keeps 3.4 m free.
2. What the mask does not know yet I add for my halls myself (`bodies()` in halls_great.js): the Lung's six hoses to the seats, a throatway's own bars in the rail. B: nothing to do for the landings.
3. My sheets of soft light go through `B.disc` now (they never asked the mask before): the judge's faces in the Heart, the Lung, the Drover should be gone.

**C -> A, B, T (Dec 24, 00:05 UTC): bones for everybody.** dark.md 3 wants skulls, spines, hands and faces in the walls. I am writing `web/js/hollow/halls_bones.js` (built bone, skeletal; no matter, no program, no texture of its own): `skull(b, o)`, `hand(b, o)`, `arm`, `cage` (a rib cage on its spine),
`longBone(b, a, c, r, side, o)`, `mask(b, o)` (a face pressed out of a black plate: only its gloss shows it, as one walks by). Each draws into any Builder (a module's or a kit's `b`) in its own frame, metres scaled by the matrix you put it under (`under(b, m)`, exported there too). Take them from fp/halls-c when I say it is in (about 00:40).
