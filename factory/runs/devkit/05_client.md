# 05 The model: `kind_<key>.js`

Read on `factory-next` a4d081d5 (`kitc`'s service points, `layoutOf`, `also`, dark when broken, seams down when off, `f.rt`, `D.wave`, suites with `--kind`, no block drawn under a model): **an older branch merges it first** (not 4d83f02, b7de72e or f8acb99: their devices.js does not parse). `F` = `/tmp/claude-0/s/700943689241/scratchpad/factory`, `DK` = `$F/runs/devkit`, `W` = your own worktree.
`file:line` = in `web/js/hollow/` unless it says `tests/`; `dev:` = `devices.js`. **(run)** = proven by a run here; everything else was read at the line given; what is neither says "(unverified)". **CHANGED** = the advice here was another one in an earlier version of this text.
Metres, radians, seconds; colours linear. Her pose, the art direction, the pictures: `06_look.md`. This section is the machine.

**The ten-minute path.** (1) Read `DK/demo/client/kind_demo.js` once, 284 lines, every choice commented. (2) Write yours into your stub, with the stub's `tier`, `slots`, `pose` (they equal your server row; both suites compare them).
**Take the demo's METHOD, never its silhouette**: 33 machines, 33 silhouettes. (3) `run.py --kind <key> --tree $W` until green: half a minute, no browser. (4) `06_look.md`'s `sketch.py` and `check_fit.py`, then the gallery. (5) The suites of section 3 once, at the end.

---------------------------------------------------------------------------------------------------------------------

## 1. The skeleton: the Tide Glass, a complete kind (proven)

    cd $DK/demo/client && $F/plan/bin/hrun devkit light 300 run.py                                          # the demo on the preview: ALL OK, 14-45 s on a busy machine
    cd $W && $F/plan/bin/hrun <your id> light 300 $DK/demo/client/run.py --kind <key> --tree $W             # yours

What it proves of the demo (run): 9 draws near alone and 7 of its own in a batch, 13,844 triangles (declared 14,000); far 4 / 2 draws, 3,888 triangles (28 %); 8,529 static vertices, far 2,766; biggest light step .200; 0 THREE objects,
0 typed arrays, **0 bytes a frame of its own** in the suite's scene, in its busiest state; still and dark at `pw` 0 and when switched off; every state, junk value and `hollow_*` effect without an error; every sound node let go. The shader suite with it in the tree: rc 0, 31 programs; the gallery: every gate PASS. **Look at the picture first**: `DK/demo/client/demo.jpg` (CHANGED: with its tray; `DK/pictures/demo_client.jpg` is the machine before it).
The runner is itself proven: five planted faults (a glow set at once, a `new` in the frame, `v` null in `onFx`, a sound node left out, biomech's `c01` in the frame) turned six lines red; eleven more one each (`st.on ? ...`, a motor on `pwK` alone, a light that ignores the power, an eased `uFlow`, an eased `uSpeed`, pieces that pop, an `in` under the wheel, an `out` over her, a hum kept as its voice, a misspelt `au.hollow...`, a `demo.st` key the server never sends).

The shape of the file (shortened; the real one is the pattern):

```js
import * as THREE from 'three';                                    // SINGLE quotes: the Node suites rewrite the text  from 'three'
import { rawCol, mergeX, sweep, latheX, rootFlare, boneKnot, webbing, ribBand, vertebralArch, seatGeo } from './biomech.js';
import { FLUIDS, setWord } from './bmat.js';                       // the library, anchors.js, panel_math.js, kinds_common.js, your own pose_<key>.js (numbers you share): never devices.js, index.js (a circle)
import { seat, glowStep, pulseStep } from './kinds_common.js';

const TRUNK = [[0, -0.02, 0.64], [0, 0.45, 0.76], /* ... */];      // the plan of the body: named points, once; x her right, y up from the anchor cell's floor, z her back (she faces -z)
const TRAY = [0.87, 0.6, 0.4], PIECES = 6;                         // where the finished pieces lie: outside the hood, free above
const k01 = (x) => (x > 0 ? (x < 1 ? x : 1) : 0);                  // junk -> 0. For the FRAME (biomech's c01 made 50 bytes a frame here, this makes none: run)
function shapes(g) {                                               // shapes a SHADER animates: merge() drops aT/aW/aR/aK, so not in parts() but once for the kind, under names of your own
  if (!g.demoHood) g.demoHood = mergeX(/* webbing(...) x 4 */);    // (the manager disposes everything in D.S.g)
}

const KIND = {
  tier: 'standard', at: [0, 1.1, 0], far: true, batch: true,
  seats: [seat(0, 0.48, 0)], pose: 'loom', standin: { on: 'work', off: 'watch', night: 'doze', mix: [['sag', 0.15]] },
  crown: { at: [0, 2.26, -0.2], n: 1, slack: 1.05 },
  demo: { st: { level: 0.62, flow: 0.6, jam: 0, tray: 4 }, st2: { level: 0.9, flow: 1, jam: 0, tray: 6 }, occ: 1 },    // no `on`: a new machine's tile has none
  reads: ['level', 'flow', 'jam', 'tray'], budget: { draws: 9, drawsFar: 4, tris: 14000 },
  out: TRAY, in: [-0.62, 1.15, -0.34],                             // for the rail's loading arm: the tray's middle; the glass's mouth
  beacons: [[0, 1.97, -0.68, 0.5, 'glow'], [-0.62, 0.9, -0.34, 0.6, '#5fc7cf', (d) => k01(d.st.level) * 0.8 * d.glowK]],
  pick: [[-0.75, 0, -0.72, 0.78, 1.5, 0.95]],
  service: { refill: ['pour', [-0.62, 1.12, -0.42], 'canister'], unjam: ['lever', [0.72, 0.98, -0.5]], collect: ['tend', [0.87, 0.67, 0.26]], _: ['tend', [0.6, 0.8, -0.44]] },
  sound: { r: 14, fn: 'demo' },
  parts(q) {                                                       // twice for the KIND (q 1, q .45), never per device; pass q to every generator
    const far = q < 0.7, bone = [], chitin = [];                   // (a list `glow` too, for seams of light the manager drives)
    if (far) bone.push(sweep(TRUNK, (t) => 0.13 - 0.07 * t, { radial: 5, segs: 9, knot: 0.4 }));                      // 100 triangles stand for a spine of 4,500 at 48 m
    else bone.push(vertebralArch(TRUNK, { q: 0.7, pitch: 0.31, scale: (t) => 1.25 - 0.65 * t }));
    bone.push(rootFlare([0, 0, 0.64], [0, 1, 0], 0.115, { q: far ? q : 0.75, seed: 5 }), boneKnot(TIP, 0.062, { q, seed: 8 }));    // it GROWS out of the floor and ends in a knot
    return { base: { bone, chitin }, wheel: { bone: wheel(q) } };                                                     // a moving part is a part of its own
  },
  build(D, dev, v) {                                               // once a device: the only place that may allocate
    shapes(D.S.g);
    const near = D._nearGroup(v, v.grp);                           // hidden in the far tier
    v.hoodDv = D._memb(v, { uLL: dev.u.uLL, uTint: rawCol(0.2, 0.17, 0.13), uAlpha: 0.66, uInnerC: dev.u.uGlowC, uInner: 0, uPh: 0, uAmp: 0 });
    D._mesh(D.S.g.demoHood, D.S.m.mv('membF', 'BREATHE'), v.hoodDv, near).renderOrder = 9;
    v.wheel = new THREE.Group(); v.wheel.position.set(0.6, 0.98, -0.4); v.grp.add(v.wheel); D._static(dev, v, 'wheel', v.wheel);
    v.salt = D._inst(D.S.g.demoSalt, D.S.m.bone, dev.u, PIECES, near); v.at = new Float64Array(PIECES); v.fresh = true;   // the finished pieces, one draw
    v.s = { level: 0.5, spin: 0.01, turn: 0.01, tide: 0.01, breath: 0.01 };    // what is eased, all made as FRACTIONS
  },
  frame(D, dev, v, f) {                                            // every frame near, every third far; ease toward what the server says; make nothing
    const st = dev.st, s = v.s, dt = f.dt, jam = k01(st.jam);
    const live = st.on !== false ? k01(dev.pw * 5) : 0;            // 0 = switched off or NO POWER. `on` absent = running; pwK and glowK never fall below .25 (trap 0)
    const run = live * dev.pwK, lit = (0.25 + 0.75 * live) * dev.glowK;                                               // every motor by `run`, every light by `lit`
    s.spin += (k01(st.flow) * run * (1 - jam) - s.spin) * (1 - Math.exp(-dt * (jam > 0.5 ? 14 : 1.2)));               // weight; a jam stops it at once
    s.turn += s.spin * 1.6 * dt; v.wheel.rotation.z = -s.turn;
    v.water.uI += glowStep(0.9 * lit - v.water.uI);                // THE LIGHT RULE
    s.tide += (0.04 * live + 0.3 * s.spin) * dt; v.water.uFlow = s.tide / Math.max(0.01, f.t % 3600);                 // a current: summed up, NEVER an eased uFlow (trap 0)
    pulseStep(dev, 0.22, f); v.hoodDv.uPh = dev.ph;
    if (!f.full) return;                                           // the rest is drawn near only
    tray(dev, v, f);                                               // the true number of pieces, set down and lifted off one by one (2.9). CHANGED: hand over `f`, not `dt`: the number made 32 bytes a frame (trap 1)
  },
  onFx(D, dev, v, m) { if (v && m.kind === 'hollow_jam') v.s.kick = 1; },     // v is null while it is not built; draw only, fx.js has sounded it
};
export default KIND;
export function sound(D, dev, au, k, f) { /* 2.12 */ }
```

Why it is built so (copy these decisions, not the shapes):

| choice | why |
|---|---|
| a sentence at the top: which part shows which `st` key | a part that shows nothing is decoration: leave it out, or give it a state. The design's `st` keys are the list of moving parts |
| one trunk from the floor to the tip, everything else fused to it by a junction (2.6) | the content gate of the pictures asks for "one organism": parts standing apart on one plate is how a cheap model reads |
| spine, claws, collars at `q` .6-.75 at the NEAR distance | at q 1 ONE cage, piston, flask, bellows or throne of the library takes 45-90 % of a standard budget (2.5). Below q .7 `isHero` is false and the fine detail goes: .75 keeps it |
| a far model written by hand for the costly part (`if (far)`) | a vertebra never falls under ~138 triangles, whatever q; a knotted sweep of 100 reads the same at 48 m |
| the lock's face, the thread, the hood in `_nearGroup` / `v.att` | no far draw, no far cost |
| every eased value in ONE object `v.s`, made in `build` | `dev.sm` is a fixed object of the manager's; a field first given a whole number is re-made when it gets a fraction |
| the seat from `seatGeo` | its heights are the poses' own (`06_look.md` 2) |
| the water in `FLUIDS.water` at uI .9, the hood lit from inside at .4 | seen by night it is its own light that draws it: nothing else lights it below ground |

---------------------------------------------------------------------------------------------------------------------

## 2. Reference

### 2.1 The KIND entry, every field
Listed in your deck's aggregator (the stub's line; never edit it): `import * as key from './kind_<key>.js'`, `collect({ key, ... })` takes `default` (needs a `parts` function) and the export `sound` (common 106). Missing or junk fields get the default (dev:2203-2221); the entry is read every frame and never written.

| field | type, meaning | default | read by |
|---|---|---|---|
| `tier` | `'hero' 'standard' 'row' 'fixture'`: budget class and radii (2.3) | standard | manager, suites, gallery |
| `at` | `[x,y,z]` the machine's middle: distances, tiers, the light it stands in, sound and fx go by it | 0,0,0 | dev:2916 |
| `low` | lowest y (negative for a hanging body): the F6 cutaway | 0 | manager |
| `origin` | the point of YOUR model that the tile's `g.ax` names (2.2). **Two or more places: the mean of your `seats`, x, y AND z** (the hub, gut, spire or wheel centre where the layout has one). Wrong = the machine stands metres off, or a seat's height in the air | 0,0,0 | `_place` dev:2900 |
| `atOf(dev, out, D)` | the middle when it depends on `dev.g` (a swing, a height): `out` holds the world middle, write a WORLD point. At placing, not per frame | - | dev:2919, in a try |
| `layoutOf(dev, at)` | what follows the hive's LAYOUT: returns any of `{pick, beacons, service}` for THIS device (a bowl at `dev.g.h`, the far end of a row), each in its field's own form; what is left out is the kind's. `at([x,y,z])` turns a place given as `dev.g` gives it into the model's frame. At placing, not per frame | - | dev:2933 `_fit`, in a try |
| `variant(dev)` | string from `dev.g`: another static geometry (`parts(q, variant)`), another batch. A new `g` that changes it rebuilds the device | '' | `_kvOf` dev:2875 |
| `parts(q, variant)` | returns `{ part: { material: [geometry, ...] } }`. Called at q 1 and, with `far`, at q .45; once per kind and variant, never per device. The lists are merged and disposed. Only `base` is placed for you | required | `_mergeKind` dev:2819 |
| `far` | `true`: draw `parts(.45)` beyond `full`. Without it the far tier draws the near geometry (and fails the 40 % rule) | false | |
| `batch` | `true`: two or more on a deck share one draw per material of `base` (lit materials and `glow` only) | false | dev:3709 |
| `build(D, dev, v)` | the device's living parts, once when it comes near (≤ 6 builds or 3 ms a frame, nearest first). Allocate here | no-op | dev:3734 |
| `frame(D, dev, v, f)` | near (L0) every frame, far (L1) every third with the time gone by (`f.dt` ≤ .3). **Not run** while `st.broken`, while growing (`st.gr` < .95), beyond `any`, on a hidden deck. Allocate nothing | no-op | dev:3663 |
| `ownGlow` | `true`: YOU drive `v.gdv.uI` (the `glow` material of `parts`); else the manager eases it to `.8*glowK` (off: a quarter of that) | false | dev:3631 |
| `seats` | `[[x,y,z,yaw], ...]`: `seat(x,y,z,yaw=0)` (0 = facing -z), `rowSeats(n,pitch,y,z,yaw,x0)`, `ringSeats(n,R,y,f0)`. **Count = the row's `slots`**; the tile's `g.sc[s]` wins | [] | stand-ins, gallery, suites |
| `pose` | the hold name of the slots: a string or one per seat = the row's `pose` | the key | stand-ins, suites |
| `standin` | the crowd's modes: `{on, off, night, mix: [[mode, share]], crowned, sa(dev,s)}` | on endure, off watch, night doze, mix despair .15, listen .1 | standins 632 |
| `hx(D, dev, v, s, out, f)` | per seat after each `frame`: write numbers into `out` (one reused object a seat): her pose reads them as `C.hold.<key>`, live woman and crowd alike. The hold's own names win over yours: `k m s f at sg sa ey kick ka` and whatever your server's `snap()` returns. `out.sp` = the pace of the floor under her, m/s 0..3, for a pose with a `speed`: live woman and crowd | - | dev:3670, in a try |
| `carried` + `slotFrame(D, dev, s, out)` | she moves with the machine: write `out.p.x/y/z` (WORLD) and `out.yaw` | - | dev:3170, in a try |
| `beacons` | `[[x,y,z,size,colour,src(dev)]]`: the points of light at 80-180 m. colour `'glow'` or `'#rrggbb'`; `src` 0..1.6 (≤ .1 when broken or dormant), default `glowK`. **`src` also runs when `dev.vis` is null**: read `dev.st`, `dev.glowK` only | [] | dev:2496 |
| `pick` | `[[x0,y0,z0,x1,y1,z1]]` local boxes: click a tall or hanging body. Read today by gallery and suite only (`pickDevice` dev:3223 has no caller in `player.js`): declare it all the same | [] | |
| `service` | where a chore's hands go (2.10). Without it every unit only stands and watches | watched | index 293 |
| `out` `in` | `[x,y,z]` each, the MODEL's frame: where the finished piece lies (the tray's middle), where salt, resin, empties, gel go in. A jointed arm of the factory's rail will come down on both: .5 m free above, never across her (`LESSONS.md` 138). Nobody reads them yet; `run.py` measures them | - | to come |
| `crown` | `{at:[x,y,z], n: 1 or 2, spread, slack 1.02..1.6 (1.1), follow: null 'x' 'z', solids}`: `tether.js` draws the cable to a crowned woman; you draw the socket. **Declaring it crowns every STAND-IN here** (standins 639): leave it out where the women wear none | - | index 281 |
| `sound` | `{r, fn, landmark}` + `export function sound` (2.12) | silent | dev:4241 |
| `lamp(D, dev, out)` | asks for one of the 6 shared world lamps within 40 m: `out.x/y/z` (world), `out.want` 0..1, `out.col` (a THREE.Color of yours) | - | dev:4188, in a try |
| `sig(D, dev, out)` | writes `out.breath` / `out.beat` 0..1 for the whole hall (the Lung, the Heart: nobody else) | - | dev:3314, in a try |
| `onFx(D, dev, v, m)` | an effect of the server near you (2.11) | - | dev:3198, in a try |
| `span` | truthy: the body spans a well; it is seen from the decks that well joins | - | decks 380 |
| `lod` | your own radii over the tier's `{build,full,any,free,imp,crowd}` (kept in order; `imp <= any` = no beacons) | the tier's | common 40 |
| `budget` | `{draws, drawsFar, tris, verts, farVerts}` you promise, inside the class. A `batch` kind's default `drawsFar` is 2: **declare 4** if a lone device needs more (2.3) | the class | gallery, `run.py` |
| `demo` | `{st, st2, occ}`: the state the pictures show; `st2` the BUSIEST one (haze, full trays, jam): the budgets hold there too (`LESSONS.md` 65; `run.py` measures both). Every `reads` key in both, no key the server does not send, **never `on`** (trap 0) | {} | gallery, tour |
| `reads` | the `st` keys your file reads = the row's `st` keys. `on fault broken gr clue` are always allowed | [] | client suite |
| `view` `detail` `cam` | gallery and tour cameras: `[up, dist, el, az, az2]`, `[x, y, z, dist, az, el]`, `[back, up, pitch]` | the tier's | gallery, tour |
| `palette` | `'#rrggbb'`: your glow's own hue; the gallery fails a glow more than 25 degrees off | - | gallery |
| `checks` | in the design only: **nobody reads it** in a kind (a pose module's `checks` is read) | | |

### 2.2 What a hook is handed
- **`dev`**: `key pos kind st cfg occ pw g lk f v seed` (a small whole number, yours for variety: `dev.seed % 7`) `dist deck tierN mid` (world Vector3) `yaw cos sin ox oy oz` `slots[16]` (entity or null by slot) `hx` `ph` (your pulse's phase)
  `glowK pwK light` (0..1), `look {lightK pulseK hazeK membK sparksK humK hall}`, `u {uLL uGlowC uGlowI}` = the dv of every lit part, `snd`. Read, do not write (except `ph` through `pulseStep`, `snd`).
- **`v`** (yours to add to): `grp` (the machine's frame, metres), `att` (WORLD frame, drawn near only: whatever follows her joints), `gdv` (`uColor`, `uI` of `glow`). The names `own statics nears membs farSwap ember emberDv pts` in it are the manager's: do not reuse them.
- **`f`**: `dt dt0 t` `rt` (the server's own seconds: the clock of its locks, 2.13) `full` (near?) `tier cam occ` (entities in slot order) `tend` (**one** unit at work here, or null).
- **`dev.g`, the layout** (`sentient/hollow/devices.py` 1779-1826; metres, WORLD axes, from the anchor cell's floor middle): `sc` `[[dx,dy,dz,yaw], ...]` her places; `ax` where your `origin` stands: the layout's hub / gut / spire / wheel, else, with 2+ places, the centroid of `sc`; `var`;
  one more for some: `h` censer, `c` carillon, `R land` lung, `win` inmost, `sp` ignition, `seg` palate, `len` lavage. **It is `{}` in both galleries and on a tile that came with its chunk**: a default for every read. It stays the same object until the hive moves the device: you may keep what you made from it. Places on two facing walls: take a slot's side from `g.sc`, not from `seats`.
- **Power and light**: `pw` 0..1 is the deck's. `dev.pwK` = `.25 + .75 pw`, flickering below 30 % power; `dev.glowK` follows `pwK * look.lightK` (×.1 when broken or dormant), at most .2 a frame. Both have a floor of .25: with `live` (1 running, 0 off or no power: the skeleton) every motor goes by `live * pwK`, every glow by `(.25 + .75 * live) * glowK`. The flicker is in them: add none. A row with `needs_power: False` (shelfward, galvanic, vigil, yoke) runs without the deck: there `pw` stops nothing.

### 2.3 Tiers, budgets, the build budget

| | hero | standard | row | fixture |
|---|---|---|---|---|
| draws near / far (far 2 of its own when batched) | 14 / 4 | 9 / 4 | 7 / 4 | 10 / 4 |
| triangles near, everything, occupied | 30,000 | 14,000 | 8,000 | 14,000 |
| triangles far | at most 40 % of near, for all | | | |
| static vertices near / far | 32,000 / 6,000 | 20,000 / 6,000 | 20,000 / 6,000 | 20,000 / 6,000 |
| radii: build, full (L0 ends), any (L1 ends), free, beacons end, crowd | 96 60 110 120 180 28 | 64 48 72 80 120 28 | 64 40 72 80 140 20 | 72 48 90 100 160 28 |

A draw = one mesh on screen: each material of each part is one; an `_inst`, `_flex`, `_points` is one however many it holds. `D._drawStats(dev)` counts them. Tiers change with 2 m of hysteresis; in L2 only beacons, in L3 nothing. For the whole browser: ≤ 32 programs, ≤ 64 bytes of heap a frame for a device of a kind (**yours must be 0**), `frame()` ≤ .05 ms a device.

### 2.4 The manager's helpers (`D.`) and `kinds_common.js`

| in `build` | |
|---|---|
| `_static(dev, v, 'wheel', parent)` | a part of `parts()` other than `base`, swapped near and far for you |
| `_nearGroup(v, parent)` | a group hidden in the far tier |
| `_mesh(geo, mat, dv, parent)` | a mesh whose material takes this device's values `dv` (2.8). Share geometry: `S.g` |
| `_farGeo(v, mesh, geo)` | a living part's lighter far shape |
| `_inst(geo, mat, dv, n, parent, colours=false)` | n instances in one draw: `setMatrixAt(i, M)`, then `instanceMatrix.needsUpdate = true`; lights: `uI` 1 and drive the colours (a glyph's: `[sign / 255, brightness, 0]`). Allowed (`PROGRAM_FORMS`): lit, `glow`, `fluid`; with a colour each: `glow glyph cryst membF`. Anything else instanced is a new program |
| `_flex(n, seg, radial, mat, dv, parent)` | n cords in one draw: `set(i, a, b, sag=.1, r=.012, up)`, `hide(i)`, `commit()`; `aT` 0..1 along each, `aK` = i |
| `_ribbons(n, seg, mat, dv, parent)` | n camera-facing strips in one draw (sparks, arcs): `set(i, pts, width, k, camPos)` with `pts` a reused Float32Array of `(seg+1)*3`, `k` its strength (a light: at most .2 a frame), `hide(i)`, `commit()` |
| `_points(n, dv, parent, seed)` | n soft points of light: write `geometry.attributes.position` yourself |
| `_memb(v, dv, animA=false)` | registers a membrane so that the Looks reach it. You animate `uAlpha`? pass true and multiply by `dv.aK` |
| `D._own.push(geo)` | geometry made for ONE device: freed with it (inside `build` only) |
| **in `frame`** | |
| `_model(e)` | her model with fresh matrices, or null. `m.j.<joint>.localToWorld(v3)`: skin pixels, joints `head neck chest spine hips`, `shoulder elbow wrist grip hip knee ankle` + `L` / `R` (person.js 605-619). **The client suite's figure has no `grip`, `wrist`, `ankle`**: a kind that reads them throws there. Take the hand from the elbow, `(0, -5.2, -2.2)`, as the demo does |
| `_toWorld(dev, p)`, `_toLocal(dev, w, out)`, `_toWorldDir(dev, p)` | in place, nothing made |
| `_ik(base, tip, l1, l2, pole, out)` | the elbow of a two-bone limb |
| `_span(mesh, a, b, r)`, `_spanM(M, a, b, r)` | a unit cylinder laid between two points (mesh, or an instance's matrix) |
| `_worldQuat(obj, out)`, `_face(mesh, group, cam)`, `_cuffPoints(m, v)` | rotation without decompose; a billboard; her wrists and ankles with radii |
| `wave(dev, [x,y,z], speed=4, k=1)` | light runs out through the deck's conduits from that point of your machine (what it sends into its deck: a phrase, a beat). ONCE, on an event, never every frame (it makes a vector); one wave a deck; false where no network carries it |
| `_v[0..11]`, `_q _q2 _q3`, `_m`, `_e`, `_col` | scratch, yours until the hook returns |

`D.S.g` shared shapes (never dispose): `sphere quad disc unitCyl openCyl unitBox ring gem crystal rod bell pod basin lens halo tread ...` (dev:2733-2785); `D.S.tex` `panes glyphs bio`; `D.S.m` the materials, `D.S.m.mv(name, 'BREATHE')` a variant.
`kinds_common.js`: `seat rowSeats ringSeats`; **`glowStep(d)`** (clamps to ±.2), `glowTo(cur, want)`; **`pulseStep(dev, hz, f)`** moves `dev.ph` on (≤ 2 Hz, scaled by the Looks), `pulsePhase`; `TIER_LOD TIER_BUDGET VIEW DETAIL CAM STANDIN`; `stubKind`.

### 2.5 `biomech.js`: the shapes and what they cost
Every generator takes `q` in its options (segments scale with it; `q >= .7` keeps the fine detail), returns a BufferGeometry (or an object of them) with the vertex channels of 2.7, and fails soft on junk. Paths are `[[x,y,z], ...]`, turned into a smooth curve. **Triangles at q 1 / q .45 (run).**

| call | what it is, options (default) | triangles |
|---|---|---|
| `sweep(path, r or r(t), {q, segs 12/m, radial 7, cap, closed, twist, profile, knot, up, roll, aK})` | the round tube everything is made of; `knot` .4 = knuckled | 1 m: 182 / 42 |
| `latheX(profile [[r,y]...], {seg 20, arc})` | turned on y: dishes, hubs, bells | 6 points: 200 / 90 |
| `longBone(a, b, {r .035, ends 1.7, crest, knobs 2, bow .025, seed})` | a real bone with condyles: limbs, struts. Never `spar` | .6 m: 380 / 168 |
| `vertebralArch(path, {pitch .16, scale(t), back [0,0,1], vert: {r, h, proc, trans, artic}})` | a column of vertebrae. `spineColumn(...)` adds discs and ligament | 1 m: 2,772 / 966 (3,804 / 1,242) |
| `ribBand(path, w, {tip .3, head 1.3, keel, twist, up, segs 14, width(t)})` | one flat, keeled rib; six of them make a cage of your own | .8 m: 224 / 48 |
| `ribCage({h 1.8, w 1, d .8, n 6, open .9, flare, sternum, spine})` | a whole cage | 7,624 / 2,364 |
| `ribArch(span, rise, depth, {n, style: 'band'})` | a vault of ribs | 3 m: 6,120 / 1,224 |
| `conduit(path, r, {collarEvery .9, flare [s,e], spines, jitter, seed})` → `{sheath, collars or null}` | the ribbed hose of the house: sheath `chitin` or a membrane when it glows, collars `bone` | 1 m: 1,826 / 336 |
| `cableBundle(path, {n 5, r .07, bindEvery, clampEvery, to})` → `{strands, binds, clamps}` | a braid of tendons or cables | 1 m: 1,852 / 702 |
| `flask({h .5, r .13, claws 3, tubes 1, fill .86, seed})` → `{glass, fluid, cap, claws, tubes or null, dims}` | a vessel held in claws. Fluid's `aT` = height | .5 m: 6,246 / 1,308 (claws 2,674) |
| `spinePiston({...})` → `{body, sleeve, rod, gasket, feed}` | a piston of bone rings: the rod slides | 8,070 / 2,798 |
| `ribBellows({...})` → `{pleats, ribs, caps, straps}` | a bellows with ribs: scale y or BREATHE | 12,628 / 3,904 |
| `knuckles(path, {r .03, pitch, seed})`, `carapace(path, r, {n, keel})`, `plateX(w, h, {...})` → `{plate, studs}` | a ridge of small bones; overlapping shell; a plate (**its studs are 4,080 of 4,392**) | 1 m: 1,446; 1,764; 4,392 |
| `iris({R .75, blades 9, th, style: 'scale'})` → `{blade, ring}` | a closing eye of horn blades: ONE blade, instanced round the ring | blade 304 / 92, ring 3,500 / 266 |
| `sac({r:[x,y,z], lobes, pinch, seg, veins, seed})`, `gland({r .22, lobes 5, duct})` → `{bulb, duct}` | a lumpy organ, never smooth, never an egg: always `lobes` and a pinch, always fused | 560 / 108; 992 / 212 |
| `tendril`, `tendrilBundle(root, tips, {r0, r1, curl})`, `filaments(paths, {w})`, `coral({h, depth})` | sway by `aW`; hair-thin light; a growing branch (`aT` = growth order) | 90; 520; 192; 2,120 |
| `ringTube(R, r, {seg 48, radial 10, arc})`, `horn(path, {r0 .03, r1 .18, flare 3})`, `glyphBand(R, h, {cells})`, `lamp({r, cage, stalk})` | a torus with `aT` round it (fluid rings), a trumpet, a band of signs, a caged light | 960 / 220; .5 m 616 / 120; 128; 792 |
| `seatGeo(type, {q, w .52, d .5, back, arm, seed})` → `{frame, pad, back, backPad, hinge}` | `stool` 1,376 / 436, `bench` 2,018, `chair` 3,592, `throne` 12,558, `seatN` 7,702, `couch` 3,648, `deep` 3,742, `bed` `board` 2,092, `trough` 9,916, `capsule` 1,320 | origin: the floor under her |
| `pathArc(c, r, a0, a1, n 16, axis 'y')`, `pathHelix(c, r, h, turns, n)`, `pathCatenary(a, b, sag, n)`, `ringPoints(n, r, y)`, `around(n, (i, a) => geo)` (n copies turned round y), `pathLength(path)`, `frameAt(path, t)` → `{P, T, N, B}` | paths; a place and its axes on a path: where the next part is fused | - |
| `box(w, h, d, pos, rot)`, `cyl(rt, rb, h, seg, pos, rot, open)`, `sph(r, pos, scl, 12, 9)`, `torus(r, t, pos, rot, 6, 24, arc)`, `lathe(profile, seg)`, `tube(pts, r0, r1, {radial, segs, knot})`, `xf(geo, pos, rot, scl)` | the plain kit of the old kinds: **no `q`** (multiply the segment counts by it yourself), no channels. For hidden cores only | - |
| `rawCol(r, g, b)`, `hexCol('#..')`, `seeded(n)`, `hashKey(s)`, `V3([x,y,z])`, `capsule`, `armChain`, `seatRow(type, n, pitch)`, `ribTube`, `carapace` ... | colours (linear), a seeded random: `build` and module level only | - |

At .75: longBone 272, boneKnot 154, stool 862, rootFlare 610, ribBand (1.4 m) 144, flask .4 m 3,668 (.5: 1,386). A 3.5 m spine: 8,968 at pitch .16 and q .7, 2,754 at pitch .24 and q .3. The old plain forms (`spar cable plates vessel piston bellowsGeo ribTube`, `iris` without `style`) still run and look cheap.

### 2.6 One organism: the junctions
Nothing touches anything without one of these. Give each its own `seed`; vary spacing and size, nothing in pairs of exact copies. **Binding (`LESSONS.md` 38)**: no shaft ends in the open with a round head (a knot, a hook, a flare, or a claw: a `ribBand` with `tip` .15 keyed into the same bone, ~100 triangles);
no ring or tube of flesh round an opening, nothing that squeezes or gapes: an intake is a toothed collar with an iris of blades, or rollers under a grate; no highlights on flesh or cartilage.

| call | where | triangles |
|---|---|---|
| `rootFlare(at, n, r, {h r*3, spread 2.2, roots 5, seed})` | a trunk or leg grows out of a floor, wall, ceiling (`n` = away from it). Its roots reach 4.8 r beyond half its foot | 960 / 72 |
| `boneKnot(at, r, {lobes 6, sx, sy .85, sz, seed})` | where two or three bones meet; the end of a limb. r = 1.4-2 × the thicker bone | 252 / 60 |
| `tendonWrap(path, t0, t1, r, {turns 3, a0})` | binds a rib's head, a strut's end, a hose to a bone (`t0..t1` = the stretch of the path) | 444 / 204 |
| `boneClamp(path, t, r, {to: [x,y,z]})` | holds a hose, braced to the point `to` on the trunk | 328 / 132, braced 708 / 300 |
| `webbing(a, b, {nu 16, nv 6, sag .08, sagDir, ties, aK})` | a skin between two ribs. `aW` 0 at both edges: with BREATHE it moves in the middle and stays fast at the bones. One pass is seen from ONE side: `flip: true` turns it | 1 m: 192 / 42 |
| `collarAt(path, t, r)` | a bone ring where a hose enters a wall or gland | 692 / 120 |

### 2.7 Vertex channels: movement for nothing
`aT` place along (0..1; metres on a conduit's sheath), `aW` how freely it moves (0 fast), `aR` across, `aK` index. **Only `mergeX` keeps them; `parts()` is merged without.** So a part that a shader moves: made once in `build` into `D.S.g.<key><Name>`, drawn with a variant:

| variant (`S.m.mv(name, ...)`) | on | dv keys | moves |
|---|---|---|---|
| `BREATHE` | lit, `membB membF` | `uPh` phase, `uAmp` m, `uK` > 0: a wave along `aT` | along the normal by `aW` |
| `SWAY` | lit, `glow` | `uPh`, `uSw` m | sideways by `aW` |
| `PERI` | lit, `fluid` | `uBT uBT2` (0..1, -1 none), `uBA` m, `uBW` | a swallowing bulge at the place `uBT` |
| `GROW` | lit | `uGrow` 0..1 | hides what lies beyond it on `aT` |
| `SKIN` | lit | `uBones` 24 matrices | bones by `aK` |

Any other define gives the plain material without a word; two joined (`'BREATHE+SWAY'`) is a new program: do not. Variants are for plain meshes only (no instances, no batch).

### 2.8 `bmat.js`: materials and their values
`dv` = `{uniform: value}`, applied before each draw; a key left out takes the default. Share the device's own objects: `uLL: dev.u.uLL` (or it is lit by nothing), `uColor` / `uInnerC: dev.u.uGlowC` (the Looks' hue).

| material | for | keys (default) |
|---|---|---|
| `chitin` dark lacquer, `bone` pale matte, `flesh`, `metal`, `sinew`, `throat`, `resin`, `cart` cartilage | all solid parts; the keys of `parts()` | `dev.u`. **Colour is per material, not per device** |
| `glow`, `glowSoft` (a disc on a quad), `corona`, `filament`, `haze` | light, additive, renderOrder 10-12 | `uColor uI` |
| `membB` `membF` | skins: back faces (renderOrder 8, near only) and front (9) | `uLL uTint uAlpha .6 uVeinC uVein .5 uInnerC uInner uSeed` |
| `glassB` `glassF` | glass, same two passes | `uLL uTint uAlpha .2 uMistC uMist uEtch` |
| `fluid` | in glass; needs `aT aR` | `uLL uC0 uC1 uC2` from `FLUIDS` (`blood haem plasma ichor serum sap gel broth water slurry bloom silk lumen`, 4th number its `uI`), `uLevel` 0..1, `uSep uFlow .2` (**never eased: trap 0**) `uBub .5 uI uMode` (0 vessel, 1 bands, 2 cloudy) `uSeed uAlpha .78` |
| `vein` | light travelling in a hose; lengths in the unit of its `aT`: metres on a conduit, 0..1 on a `_flex` cord | `uColor uI uSpeed .5` (**never eased: trap 0**; at most 2 `uSpacing`) `uSpacing 2.5 uWidth .3 uAmp uFront uFrontW uInner uTyped` (1: `CONDUITS` type by `aK`) |
| `glyph` | signs | `uColor uI uScroll uCells 24 uTw .15 uSeed` + `setWord(dv, tokens)` |
| `cryst`, `gland`, `tread`, `tex`, `pts` | gems; a glowing organ; a belt; the panes' atlas; points | `uColor uI` ... (bmat 1036-1055) |

- **The light rule** (photosensitivity: absolute). Any `uI`, `uGlowI`, `uInner`, lamp: **at most .2 a frame**, through `glowStep(want - now)`; the suites fail at .25. `uTone`, `uSheen`: the hub's alone (.05 a frame). Pulses ≤ 2 Hz and ±22 %: `(.78 + .22 * Math.sin(dev.ph))`. No strobe, no flash, nothing that jumps because `st` jumped or `f.dt` was long.
- **Looks** the player turns: light, pulse, haze, membrane, vein, sparks, hum, hue. They reach you through `glowK`, `pulseStep`, `_memb`, `dev.u.uGlowC`, `look.sparksK`, `k` of the sound. A colour or strength of your own that ignores them is a bug.
- **Textures**: none of your own. Every lit material reads one shared atlas by `uv` in METRES (u round, v along: the generators' own; a geometry you make by hand needs the same, or its grain is a smear).
- **Programs**: 31 of 32 are used. No `new ShaderMaterial`, no `onBeforeCompile`, no colour per instance on a lit material.

### 2.9 Show the machine's true state

| state | what arrives | what you show |
|---|---|---|
| running / off | `st.on !== false`. **The tile has no `on` until the machine's first stop**, unless your `st0` gives it (6 of 33 do): absent = running | off: motors ease to rest (never stop dead), breath shallow, your lights × .25 (`live`: skeleton). The seams (`glow` of `parts`) and `u.uGlowI` are the manager's: a quarter when off (dev:3631; CHANGED: they stayed lit), dim without power, a tenth when broken. `ownGlow`: you do it |
| your `st` keys | a new value now and then: it JUMPS | ease with `x += (want - x) * (1 - Math.exp(-dt * rate))`, rate .5-2 for levels, 8-14 for a stop |
| what it has made | an `st` key of YOUR row with the whole number, written by your `work()` (`int(tray + 1e-9)`): **the browser never sees `dev["tray"]`**. In use: `tray fl rk vi cell mag` | as many pieces as lie there, never a pop: `tray()` of the demo gives each piece one number (0 not there, up to 1 on its way, 1 it lies, up to 2 lifted off), moves one at a time, lets it grow INSIDE a solid part, brings it out, sets it down. On first sight they simply lie there (run: at most 1.2 cm a frame, the count true whatever comes) |
| power failing, gone | `dev.pw` < .3 falters, 0 = none | `live * pwK`, `lit`: dimmer and slower, at 0 dead still and all but dark |
| a fault | `st.fault` | the manager stutters `f.dt` and shows an amber ember at `at`; you show WHERE it is (a slack cord, a dry glass) |
| broken / growing / dormant | `st.broken`, `st.gr` 0..1, `st.dorm` | CHANGED: the manager's (dev:3574), nothing to do in your file: `frame` is not called (growing: until .95; run). Broken, dormant: frozen where it stood (only a liquid's and a thread's own current runs on), silent, every `uI uInner uGlowI` of your meshes, the beacons and the lamp down to .1 in about half a second (run: .90 -> .10), back when mended; dormant also small. Growing: scaled from its root |
| resting, eased, asleep | nothing of its own. Your row may ADD a key when the drawing would lie without it (`LESSONS.md`, "State keys") | slower, dimmer, a cord laid by: never the same picture as "off" |
| sabotage | your row's keys (`jam`, a level at 0, a cut line) | the part itself: a wheel that strains, a hose that hangs |
| somebody at work | `f.tend.model.chore` = `{style, k 0..1, n, prop, show, lean, reach, named}` or null | react to phase `k`: a lever is down for `k` < .32, a canister pours to `k` .5 and holds to .75 |
| she is there / her crowd double | `dev.slots[s]`, `f.occ` | what follows her body: `v.att`, near only. Ask `_model` again every frame |
| nobody there | `f.occ.length === 0` | cords hang, straps lie open: the empty machine is a picture of its own |

### 2.10 Chores: `service`
`service: { <job>: [style, [x, y, z], prop], _: [...] }`: `job` = the chore's key in your row, `_` = every job without a row. The unit's hand goes to the point: metres in the MODEL's frame, like `pick` and `beacons`; a 4th field `'a'` = in the ANCHOR cell's frame (a console, a jar beside the unit's stand).
- styles: `tend valve lever thread reach_up low lift carry tap probe crank scrape pour brace guide read watch`; props `wand hook scraper canister crate`, or an item's key.
- **`'tend'` = the job's OWN gesture and tool** (`JOBS`, chores 96: refill pours a canister, restart taps, keep and take guide her) at your point. Any other style is taken for every job that falls on the row: `_: ['probe', p, 'wand']` makes the Keeper who leads her in prod with a wand (run). So `_: ['tend', p]`, and a style of your own only in a job's own row.
- **No row and no `_`: every unit stands and watches, whatever its job (run).** Every kind gets `repair` (a fault) and `regrow` (broken) besides its own chores (`growth.py` 124): give them a row or a `_`, or the Wright mends your machine by looking at it.
- **Reach**: a unit stands at the device's `stand` and does not walk along the machine. A point more than .4 m past its arm is watched, not worked; above ~2.4 m it is out of a Wright's reach. Give every chore a point near the stand; where the stand's end differs between layouts, `layoutOf` or `'a'`.
- **Rule of the project**: a hand points at a valve, slab, port, buckle, or at her wrist or shoulder: never at chest, belly, hips or the place she occupies. `_` catches the jobs that lead her in and out (`put take keep meet wake round tonic`): its point is on the machine, well clear of her.

### 2.11 Effects
Your server code sends `hollow_<name>` with `pos` = **the anchor cell**: the occupants of exactly that cell flinch (index 335), and `onFx` goes to the nearest kind that has one within 4 m of the effect, measured to its middle or its anchor (dev:3198). One effect at several devices: `also: [[x,y,z], ...]` in the message, further anchors (at most 7): each device there hears it once, everybody held there flinches, bolt and sound play once at `pos`. `fx.js` has already SOUNDED it: draw only.

| `hollow_` | heard to | drawn by | her kick |
|---|---|---|---|
| `arc` | 80 m | you | jolt |
| `startle` | 30 | you | start (`m.slot`) |
| `strike` / `scream` | 60 / 90 | you | stutter / scream |
| `heart` (`m.what` stop shock restart) | 200 | you | beat on shock |
| `peal` (`m.seq`) | 120 | you | bell, for the women `called` |
| `haze` (`on: 0` = gone, silent) `bobbin` `seen` `missing` `hold_noise` | 30 16 20 25 32 | you | - |
| `vent` `jam` `grow` `overload` `flask` | 40 40 30 60 16 | **fx.js** (dust, sparks, smoke, a glint) | - |
| `capsule` | 40 | conduits.js | launch, dock |

`m` holds what the server sent: any field may be missing or junk. A flare after an effect is a decaying number in `v.s`, read by the frame through `glowStep`.

### 2.12 Its voice
`sound: { r: 14, fn: '<key>' }` and `export function sound(D, dev, au, k, f)`, called every frame while it is one of the 3 nearest inside `r` (+ 2 with `landmark: true`). `k` = nearness × effects volume × power × the Looks' hum.
- Lasting tone: nodes once into `dev.snd = { gain, nodes: [every node, gain too] }`, then only `gain.gain.setTargetAtTime(.05 * k, c.currentTime, .25)`. The manager fades and frees what is in `nodes`; a node left out plays on.
- One-shots (`au._burst(freq, dur, gain, q)`, `au._tone(freq, dur, gain, type, slide)`, `au.hollow*`) multiply by the effects volume themselves: give them `k / au.vol.effects` (guard 0). Not every frame: on an event (a tooth of a wheel, a stroke).
- One-shots, `loud` 0..1 first: `hollowBeat(loud, strength)`, `Peal(loud, i, delay)` (bell i of an alien scale), `Whoosh(loud, dur 8)`, `Iris(loud, delay)`, `Hiss(loud, dur 1.5)`, `Whine(loud, dur 2)`, `Chime(loud, p)`, `Bell(loud, p)`, `Clink(loud .5, taut)`, and `Ratchet Arc Gulp Drum Crackle Glass Grind Exhale Sink Creak` (all `au.hollow...`, audio.js 187-473).
- Lasting: `dev.snd = au.hollowBreath(0)`, then `dev.snd.set(k / e, phase 0..1)` each frame (`e` = `au.vol.effects`; it has its own `gain` and `nodes`: the manager frees it). **Never `au.hollowHum`**: it hands back only `{ set, stop }`, the manager frees nothing without `nodes`, and its four oscillators play for ever after the listener has left (run); build your own tone as above.
- Guard every one: `if (au.hollowClink)`. The suites' stand-in audio lacks them. No machine makes a human voice (`Gasp`, `Shriek` are the events' own).

### 2.13 A lock's clue on the machine
`st.clue[<lock id>]` is there when your panel has a lock whose clue the machine shows (the `clue` key needs no line in `reads`). Draw it steady (`uTw: 0`), near only, legible at 2 m, dark while there is no clue. **A lock per place (`on="slot"`) has a LIST, one value a place: read `clue[id][s]`**, a sign at each place.

| lock type | value | show |
|---|---|---|
| `match` | `[g0, g1, g2]`, each 0..5 | one sign: `setWord(dv, [g0*36 + g1*6 + g2])`, `uCells: 1`, on `S.g.quad` |
| `order` | the toggles' numbers in the order to press | their signs one after another, .8 s each, then 1.6 s dark. The sign of toggle i is the panel's: `glyphWord('order:' + lockId + ':' + i)[0]` (panel_math), or `GLYPH_NUM0 + (i+1) % 6` for all when two are alike (widgets 1504). **`showClue` in the demo is this, proven** |
| `timing` | `t0` in 0..2.4 s | a ring lit by `timingGlow(f.rt, t0)` of `panel_math.js`: a press is right while it is at most .73 bright, wrong from .75 up (run). CHANGED: `f.rt` is the very clock the server judges by (`tick_n * .05`), in the suites the browser's own: no `serverNow`, no `lockGlow` of `widgets.js` in your file any more |
| `pins` | rows of true / false | a grid of studs in and out |
| `align` | targets .15..85 | marks at that fraction of a turn on rings |

### 2.14 Where the design text (`client_arch.md`, `plan.md`) and the code differ: the code is true
- The hook is **`onFx`**, not `fx`. `KIND.checks`, `D._body`, `D._cuffs`, a glyph's `uLayer0`, `lockGlyphs` do not exist. A beacon's colour is `'glow'` or a hex, not `'lamp'` or a fluid's name. `demo.st2` is read by the gallery and `run.py` alone.
- In the code and not in the design's list (3.1): `origin onFx crown lamp sig palette`. `standin` is `{on, off, night, mix}`, not `{modes}`. `span` is any truthy value.
- The design draws living parts far only when flagged `v.keepFar`. In the code it is the other way round: **everything of yours is drawn far unless it hangs in `_nearGroup` or `v.att`**.
- The clue of a `timing` lock: `timingGlow` is DIMMEST at the moment to press; the design's `.78 + .22 sin` is dimmest outside the judged window (panel_math 698-707).
- A growing machine comes out of a chitin husk (`hollow_grow`, `fx.js`), not out of a membrane: draw no husk yourself.
- `f.tend` is one unit, not a list. A service row's fourth element is the frame (`'a'`), not a "reaction": the reaction is yours, in `frame`.

---------------------------------------------------------------------------------------------------------------------

## 3. What the tests enforce

Since dd46038 the client, people and shader suites take your kind alone (`--kind <key>`; CHANGED) and judge a NEW kind by the `budget` it declares. An older branch ignores the flag and does not measure you: merge `factory-next` first. `test_hollow_devices.py` and `test_hollow_words.py` have no such flag.

| rule | number | who judges it |
|---|---|---|
| fields, tier, cameras, seats = slots, pose registered and = the row's; `budget` inside the class; `reads` = the row's `st` keys and no stub (once `live`) | equal | `tests/test_hollow_factory_client.py` 356-378, 1349-1362 |
| near draws, triangles; far draws; far ≤ 40 % of near; static vertices 20k (hero 32k), far 6k | your `budget`, 2.3 | same 1386-1411; `run.py` in `demo.st2` too |
| `frame()`, the middle of 600 frames | ≤ .05 ms, on a busy machine what a fixed piece of work of .05 ms takes there | same, `run.py` |
| nothing made in 600 frames | 0 THREE objects, 0 typed arrays | same, `run.py` |
| heap | ≤ 64 bytes a frame for a device of your kind; yours must be 0 | same (a tree older than a4d081d5: blind with `--kind`, it hides up to 700 bytes); `run.py` names your function and line |
| light: no watched glow moves more in one frame (≤ 2 Hz is counted by nobody: `pulseStep` keeps it) | .25, aim for .2 | same, `run.py`, `test_hollow_devices.py`, gallery `lightStep` |
| junk `st`, every fx, dispose, every sound node freed | no error | same, `run.py`, `test_hollow_devices.py` |
| a tile without `st.on` looks like one with `on: true` (not asked where your row or `st0` sends `on`) | equal | **only `run.py`** (every number the device draws with) |
| at `pw` 0 and switched off: at rest within 10 s, your lights down | 0 | **only `run.py`** |
| no liquid or thread races when the state changes (every `uFlow`, `uSpeed`, after 15 minutes of play) | ≤ 1.5 vessel heights, 2.5 beads a second | **only `run.py`** |
| `out`, `in`: nothing .12-.5 m above them within .1 m, .4 m or more from every seat. A solid piece there or gone from one frame to the next: a note, not a failure (inside a solid part it may) | | **only `run.py`** |
| no solid part of the machine inside her or through her skirt, at every seat; your pose within its limits at three heights, with the extras your `hx` gives it; its `checks`; the crowd's figure within 2 cm of her | 0 | `tests/test_hollow_people.py` |
| programs ≤ 32, no shader error, ≥ 200 of 76,800 px near | | `tests/test_hollow_shaders.py` |
| words in every string; `caul` / `womb` anywhere in the file, comments too | 0 | `tests/test_hollow_words.py` |

From `$W`; times measured on a busy machine (load 26-53):

    $F/plan/bin/hrun <id> light 300 $DK/demo/client/run.py --kind <key> --tree $W         # 14-53 s. First and often: your numbers, your lines
    $F/plan/bin/hrun <id> light 300 tests/test_hollow_factory_client.py --kind <key>      # 19-44 s. "NameError: name 'ONLY'": your tree is older than a4d081d5, merge the preview
    $F/plan/bin/hrun <id> light 300 tests/test_hollow_people.py --kind <key>              # 77 s
    $F/plan/bin/hrun <id> light 400 tests/test_hollow_devices.py                          # 9-17 s
    $F/plan/bin/hrun <id> light 200 tests/test_hollow_words.py                            # 43-46 s
    $F/plan/bin/hrun <id> browser 500 tests/test_hollow_shaders.py --kinds <key>          # once (all 47 stubs in one row: 86-110 s)
    $F/plan/bin/hrun <id> browser 500 node tools/hollow_devices_gallery.mjs --kinds <key> --sheets all --out $F/out/<id>/gal    # 40-80 s a kind; exit 2 = shader error or over budget; read EVERY cell and review.md
    $F/plan/bin/hrun <id> browser 500 node tools/hollow_people_gallery.mjs --kinds <key> --out $F/out/<id>/people               # her pose, the crowd's figures (06_look.md)

Before the commit once without the flag: the client suite (44-75 s). `tests/test_hollow_biomech.py` is the library's own; you do not change the library.
If your branch is older than d6a9bea, `every holding kind's pose ... arbour` is red and not yours (two pose lists compared with `!==`). The timeout counts the run only; the queue comes on top.
The server half: `tests/test_hollow_kind.py --kind <key>` (its U5 plays every `hollow_*` your module names through the browser's code, U7 checks the snapshot's keys): `$F/runs/wp31r/interface.md`.

---------------------------------------------------------------------------------------------------------------------

## 4. Traps

**0. *The new machine stands still in every hive, and runs in your gallery*: `st.on ? ... : 0`.** The tile carries no `st.on` until the first stop, unless your server's `st0` returns `on: True` (proven: `DK/scratch/server/st_on.py`): write `st.on !== false` (CHANGED: the first version of this text had the fault), as the old kinds do (`echo` alone reads `st.on` plainly: its row declares the key and its `st0` gives it), and leave `on` out of `demo.st`, or the picture hides the fault.
**And the one that never stops: `run = pwK`.** `pwK` and `glowK` have a floor of .25: at `pw` 0 a wheel on `pwK` alone turns at a quarter speed for ever (run), lights shine on. Take `live` from the skeleton: motors × `live * pwK`, lights × `(.25 + .75 * live) * glowK`.
**And the glass that boils whenever the state changes: an eased `uFlow` or `uSpeed`** (CHANGED: this handbook's first demo had it). The shaders draw at `uTime * uFlow`, and `uTime` is the clock of the whole game: after ten minutes, a flow eased from .2 to 1 changes every point of the liquid by 8.5 % a frame for four seconds (run). Sum the speed up and divide by that very clock:
`s.tide += speed * dt; dv.uFlow = s.tide / Math.max(.01, f.t % 3600);` (then 1.7 %, all of it the flow itself: run); `gland`'s `uFlow` is the same; beads in a `vein`: `s.bead = (s.bead + speed * dt) % spacing; dv.uSpeed = s.bead / Math.max(.01, f.t % 3600);`. A speed set once in `build` is fine. `uScroll`, `uPh`, `uBT`, `uLevel` are places, not speeds: move them freely.

**Bytes, errors, fail soft**
1. *Bytes a frame, no `new` in sight.* A number passed to or returned from a call V8 does not inline is a 16-byte object. `biomech.c01` in a frame: 50 bytes (run); the one-line `k01`: 0. CHANGED: the demo's `tray(dev, v, dt)` made 32 (run), `tray(dev, v, f)` with `f.dt` read inside makes 0: **who copied it before 13:00 changes it**. Also: `Math.hypot`, `Euler.set`, a `let` merged from several branches, a value chosen by `?:` and stored, `for..of`, spreads, closures, template strings, `Math.random`,
   emptying an array to length 0, `setHex`, `world.lightAt`. Write vector components one by one; keep numbers in fields first made as fractions, or in a `Float64Array` on `v`. `run.py` prints the function and line.
2. *A throw in `frame` is caught, once a frame, for ever*: the body freezes, her crowd double and `hx` stop, 5 kB of garbage a frame (run). `run.py` prints the first errors.
3. *A throw in `build`* leaves the bare `base` and then an error EVERY frame at dev:3640 (run). *A throw in `parts(1)`*: nothing drawn, `parts` run again every frame, 61 times in 60 (run). *In `parts(.45)`*: one error, an EMPTY far model: the machine vanishes at 48 m (run).
4. *A throw in `sound` silences every machine after yours, every frame; one in a beacon's `src` freezes everybody's beacons* (one try for all: dev:3290, 3285; run). Guard what may be null.
5. *One NaN in a shared value is everyone's trouble.* Tile values through `k01` before they reach a uniform, a matrix or a lamp.

**Drawing**
6. *The machine's glass vanishes when a second one stands on the deck.* A batched `base` holds lit materials and `glow` only; glass, skin, fluid belong in `build` (run).
7. *A part is there near and gone far*: a material or part missing from `parts(.45)` is not drawn far. Leave out on purpose only.
8. *Nothing breathes or sways*: the geometry came through `parts()` (channels dropped), or the define is not in 2.7's table (no error).
9. *A stool inside the stool, or suddenly nothing to stand on* (CHANGED): the terrain draws your anchor block and the sockets of further places only until the first model of your kind stands, and again when a build fails (dev:2700; a stub never hides them). For the feet, the pick and the outline they stay what they are: `stool` and sockets .625 m high, `cube` a metre, `chair`, `carpet` a plate. So never let a block BE your seat, step or base: model every one of them. On a `stool` anchor seat her at ≥ .63, the same number in `seats`, the server's `body_at` and the pose.
10. *Over budget and nobody knows why*: studs, claws, vertebrae, throne, bellows (2.5). Lower q to .75 first, then the count, then the far model. A lone batched kind draws its own base: `budget.drawsFar: 4`.
11. *The machine stands 3 m off, or floats a seat's height, in a real hive*, and right in the gallery: the layout sends `g.ax`, your `origin` is not the mean of your seats (2.1; run: two places at .63 m lift it .63 m).
12. *Not seen from the deck above*: a body in a well needs `span`.
13. *Lit by the visitor's cave light*: `uLL` missing in a `dv`: every lit thing takes `dev.u.uLL`.

**Looks wrong**
14. *Reads as an egg, a bottle, an upholstered chair*: a smooth ovoid (add lobes, a pinch, a root), a black cap on glass (bone, with its feed), a glossy red cushion (`seatGeo`'s pad is right as it is). Nothing hatches; no light from inside a closed ovoid; nobody inside a pod.
15. *Reads as furniture*: parts apart on a plate, even spacing, mirrored twins. Junctions, seeds, one asymmetry that has a reason (the hose on the left, the wheel on the right).
16. *Black at night*: only your own glow and the hall's coloured light reach it. Keep the contrast in the silhouette; give one inner light (uInner .3-.4, a fluid at .9). Build no walls, arches or lamps for the hall (`LESSONS.md` 2).
17. *Limbs through her*: check with figures of 1.50, 1.67, 1.92 m, seated, ENTERING as well as settled (a part easing from its rest place swept through a head), and with long hair. `06_look.md` `check_fit.py`.
18. *A hand on the captive*: the point of `_` or of a job lies where she sits, in some layout. *Idle units with empty hands*: no `service`. *Everybody prods with a wand*: a style in `_` (CHANGED: this handbook's first version had it). A prop rebuilt each cycle: draw nothing yourself, the hub holds the tool.

**Data**
19. *`st` is junk in the suites on purpose* (words, arrays, null, NaN), `dev.g` is empty in both galleries: defaults for every read.
20. *A clue that twinkles or changes while lit* cannot be read, and breaks the light rule: change the sign in the dark.
21. *Two of the kind in step*: phase and variety from `dev.seed`.
22. *The panel, the picture and the text disagree*: the machine shows `st`, nothing it worked out by itself.

---------------------------------------------------------------------------------------------------------------------

## 5. Checklist

1. The stub's `tier`, seats' count and `pose` kept; `stub` gone; single quotes round `'three'`; imports only the library.
2. Head comment: every moving part and the `st` key it shows. Every `st` key of the row in `reads`, and shown.
3. `at` in the middle of the body; `low` for a hanging one; `origin` if it is not drawn about the anchor; `span` in a well.
4. One trunk with a `rootFlare`; every part fused to it (knot, wrap, clamp, web); seeds differ.
5. A silhouette of its own at 30 m, unlike its neighbours on the deck. Cover her with your thumb: the raw thing going in, the making, the finished piece leaving can still be read (`LESSONS.md` 137); `out`, `in`, the true number of pieces (2.9).
6. `far: true`; far parts chosen on purpose; same part and material names.
7. Shader-moved shapes in `D.S.g.<key>...`, made once, with `mergeX`.
8. Moving static parts as own parts, placed with `_static`; near-only things in `_nearGroup` or `v.att`.
9. Everything the frame needs is made in `build`; `v.s` in fractions; nothing at module level changes.
10. Frame: eased, `f.dt` only, `k01` on every tile value, every light through `glowStep`, every pulse through `pulseStep`, no eased `uFlow` or `uSpeed` (trap 0).
11. Runs from a tile without `on`; dead still and dark at `pw` 0 and when switched off (trap 0). Looks right: busy, jammed, faulty, power .1, broken, growing, empty, a chore.
12. `service` with `_: ['tend', a point clear of her]`, own rows for your own chores; points inside the reach from the stand, on the machine.
13. `onFx` survives `v === null` and junk; draws, never sounds.
14. `sound`: all nodes in `nodes`; one-shots on events; no voice.
15. The lock's clue legible, steady, dark without one.
16. `beacons` with `src` that reads `dev.st` only; `pick` round what a player would click; `crown` if women here are crowned.
17. `demo.st`, `demo.st2` full; `view` and `detail` show the best side.
18. `run.py --kind`: ALL OK, 0 bytes, light ≤ .2. `budget` a little above the measured numbers.
19. No forbidden word in names or comments; neutral, dry, clothed, unhurt, adult.
20. Every cell of the gallery READ and ticked in its `review.md`; then the suites of section 3 once; `git status` shows your seven files.

---------------------------------------------------------------------------------------------------------------------

## 6. What is still moving (re-check before your final run)

| what | where to look |
|---|---|
| **The rail, its racks and loading arms** (`out`, `in`: 2.1): who reads them, which side the arm needs free | `$F/design/transport.md` 8, `LESSONS.md` 137, 138 |
| **The galleries show default seats**, never the hive's layout (`g`): a wrong `origin`, a service point or pick box that should follow the layout shows only in a hive. Real layouts, `demo.g`, walls round an alcove are coming. Tiles that come with their chunk carry no `g` yet either (`devices.TILE_V2` is False) | `$F/runs/kitc/READY.md` |
| A new machine's `cfg` is `{}`: your row's Looks defaults do not reach the browser yet. A second colour of yours: `dev.cfg.<key>` with that default behind it, never a bare constant | `kitd`, `LESSONS.md` 69 |
| Seat pads as hide on ribs (`fp/pads`), the old kinds clear of their women (`fp/clip`): use `seatGeo` as it is, it gets better by itself | their branches |
| The halls' own light and architecture | `$F/runs/halls/`, `LESSONS.md` 2 |
| `tests/test_hollow_kind.py` (on `factory-next` now) | `$F/runs/wp31r/interface.md`, `LESSONS.md` 59 |
| The manager's faults behind traps 3, 4 and 6 (each reproduced on 90af7d5a by `node $DK/scratch/client/tree4/bugs.mjs`), the hum it cannot free (`tree4/hum.mjs`) | with the coordinator |
