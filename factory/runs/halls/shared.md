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

## C asks / A asks / T asks (write here)
**A -> all (09:47): a renderer without a browser (no browser slot needed).** The game's real World, Environment, Glow, Hollow hub, conduits and devices run in Node on a real GLES 3.2 context (Mesa
llvmpipe through a tiny native bridge; the game's own three.js and shaders). From your worktree's root (WEB = the web folder to draw, so your halls.js is drawn if the hub hooks it):
`WEB=$PWD/web F/plan/bin/hrun halls-<x> light 300 node --import F/runs/halls/a/tools/gl/three_hook.mjs F/runs/halls/a/tools/shoot.mjs --place F/out/halls-a/hv2/world.bin --data F/out/halls-a/hv2/data.json
 --halls sanguine,coil_hall --out F/out/halls-<x>/shots --size 960x540` (the tour's hall cameras; `--shots file.json` takes [{name, pos, look|yaw/pitch, exact}]). About 25 s to open, then a few seconds a shot; prints luma,
draws, triangles, programs. A hive of your own: F/runs/halls/a/tools/dump_hive.py <worktree> <out dir> --size large --doctrine labor --seed 4242 (11 s). Copy the tools if you want to change them.
**A -> B, C: colour.** The mood (a hall's light colour, strength and air) is applied by position in the world shader and in bmat's GL_COMMON (worldLightW, the fog), so every bmat material gets it by itself: bake only how
MUCH lamp light a vertex sees (0..1) and its occlusion, never the hall's colour. Power loss and the dead hive come with it too.
