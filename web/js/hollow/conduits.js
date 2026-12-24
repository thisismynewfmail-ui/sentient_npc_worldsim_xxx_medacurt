// The living hall (CLIENT 3.9; integration P-1, P-2; audit A5, 2 #5, 2 #10): what a v2 hive's plan, its levels and its
// growth draw beside its devices - one hub part (index.js) for every planned hive near the camera.
//
//   * Conduits: the plan's runs (veins and mains laid along walls, ceilings and the column) built once per plan into
//     per-deck merged geometry, grown as one organism with the part library's junctions - each run's sheath (a grown,
//     ribbed conduit: cartilage, flesh or chitin by its type) with vertebral collars, a glowing vein along its belly (the
//     vein shader: its type's colour and beads from aK, aT in metres from the run's root at the column), knots of bone
//     where runs meet, root flares where a run grows into the rock, bone clamps bracing the long stretches to the
//     ceiling, tendons bound round them, membrane webbing between the mains that climb the column side by side. Per deck:
//     at most 3 sheath draws (cartilage, flesh, chitin) + 1 vein draw; the line shafts turn (one mesh a straight stretch).
//     The trachea two blocks wide (r 1.0) wherever its run has the room in the plan's rooms, never under 0.7 (each 6 m
//     stretch its own radius, eased into the next); where the plan lays a branch's last metres along another run's line it
//     is one tube: the branch ends, in a knot, where it comes to that line (ownWay).
//   * The breath and the beat (the device manager's signals: the Lung's phase, the Heart's beat): every vein's strength
//     x (0.9 + 0.1 breath); a beat sends a front out along the veins from the column (2.5 m/s), a machine that speaks into
//     its deck a wave from where it stands (wave(): a kind calls it, devices.js D.wave) - and the world's living hall
//     uniforms (world.js: uHiveBox, uHiveY, uHiveLive, uHivePw, uLive), each moved at most 0.02 a frame.
//   * Capsules in transit (hollow_capsule, integration 3.5): a capsule on the path between its two stations along the
//     trachea runs, moving with an ease-in-out velocity over its trip (4..25 s): the Throatway's car at its one size (as
//     docked) inside the opaque tube, and the tube's own ribbed, matte cartilage swelling round it as it passes, as a
//     throat swallows: the tube's own rings, where they stand along its bends, pushed out past the car - as far as the car
//     needs there - and drawn in again behind it (one skin a deck laid over the tubes', lit as they are, its ends inside
//     them: nothing lit from inside, no membrane, never a sac). What grips the tube there - its collars, its clamps, the
//     tendons bound round it, the knots where two meet, the flares at its ends - opens with it and closes behind. The
//     rider is never seen: her own model is hidden while she rides.
//   * Sparks (the Ganglion trunk's orders): beads along the nerve runs from the dais end, at most 32 a deck, at a rate
//     that follows the Hollow at work on the deck; the lumen veins' beads come and go with their lines (levels).
//   * Tanks (P-2, audit 2 #5: live): the plan's six reserved bays filled - a flask of glass on a chitin plinth, clawed in
//     bone, its fluid at the hive's level of that stock (levels: water, sap, haem, gel, serum, resin), eased.
//   * Buds (P-1, audit A5, the coordinator's ruling on buds): every growth slot not grown yet - an irregular, matte,
//     ridged knot of chitin fused into the floor (and the alcove's wall), wider than tall at every stage, with a crust of
//     crystals grown out of the rock round and over it; small and dark while dormant, thickening with its progress (gr);
//     near the end light shows only along a few of its ridges; when its cell holds the grown device's anchor it crumbles -
//     slumping - and sinks back into the floor, its light out. Nothing opens or splits. Batched per deck.
//   * Plaques (audit 2 #10): at every doorway a passage meets a named room, a plate under the passage's ceiling with the
//     room's name in the glyph script and its translation line (a stair's also the deck it leads to).
//   * Pending moves (audit 2 #5, WP-17's moves message): women moved out of the world walk their legs on the player's
//     deck as stand-ins (the crowd's figures), along the halls (a path on the deck's floor), arriving when the server says.
//
// Fail soft (CLIENT 0.2 #5): a missing or junk plan, level, bud, move or effect draws nothing and throws nothing; every
// part of the frame runs in its own try/catch. The light rule (0.2 #2): every glow eased, beads small and slow.
import * as THREE from 'three';
import { conduit, sweep, rootFlare, boneKnot, tendonWrap, boneClamp, webbing, mergeX, withAttr, flask, capsule as carGeo, cyl,
  latheX, seeded, toward, rawCol, collarAt } from './biomech.js';
import { APPLY, CONDUIT_TYPES, FLUIDS, LIT, LIT_FRAG, makeMaterials, makeUniforms, deviceTextures, shaderMaterial } from './bmat.js';
import { Crowd, Figure, parseLook, crowdMaterial } from './standins.js';
import { glyphWord, GLYPH_GAP } from './panel_math.js';
import { deckAtY, junctions, DECK_NAMES } from './decks.js';

const TAU = Math.PI * 2;
const NEAR_R = 220;            // a hive's living hall, its conduits and its plaques are made within this of its extent
const FREE_R = 300;            // ... and let go beyond this (after FREE_T seconds)
const FREE_T = 20;
const BUILD_MS = 3;            // building a plan's geometry: at most this a frame (a step at least: a stretch's sheath, its
                               // collars, its vein, a tank's flask, one material's merge are steps of their own)
const DENSE = 0.5;             // a run's smooth path sampled every this many metres
const SUB = 6;                 // a run's sheath made in stretches of at most this many metres
// The trachea and the Throatway's car (the coordinator's ruling, decisions.md): the tube two blocks wide - r 1.0 (CLIENT
// 3.9) - wherever its run has the room, never under 0.7; the car one size, docked or in transit (biomech's CAR: R 0.85,
// 2.3 m, its bands and its two seals to 0.88), the tube's own ribbed, matte cartilage swelling round it as it passes where
// the tube is narrower than it (and a little where it is not: the passage seen), never lit from inside; the rider never
// seen
const TRACH_R = 1.0, TRACH_MIN = 0.7;
const SHARE = 0.6, SHARE_LEN = 2;   // two trachea lines nearer than this (m), over at least this many metres: one tube
const CAPS = 8;                // capsules in transit at once
// the swallow (_swallow): the tube's own rings round a car in transit. Their radius where the tube is narrower than the
// car (SW_R: clear of its seals), at most (SW_MAX: a stiff car on a bend presses the wall out with its shoulders), and
// where the tube is wider (SW_OUT x its wall); each rib SW_RIB proud. All of it to SW_FULL m either side of the car's
// middle, back in the tube by SW_END: at SW_HID of the wall's radius there (the tube is drawn with 7 sides, its flats at
// 0.90 of its radius) - so the skin comes out of the wall and goes back into it, whatever the tube's bend or size
const SW_R = 0.935, SW_MAX = 1.12, SW_OUT = 1.06, SW_RIB = 0.05, SW_FULL = 0.8, SW_END = 1.6, SW_HID = 0.82;
const SW_SEG = 24, SW_ROWS = 72, SW_STEP = 0.05;   // its columns; its rings a capsule at most, and how near one to the next
const SW_POLY = 1 / Math.cos(Math.PI / SW_SEG), SW_FIT = 0.015;   // (its own flats, and the air it keeps round the car)
// How far the wall gives is worked out along a trip a place every SW_GRID m, a little ahead of the car, and never changes by
// more than SW_GIVE m a metre: it opens before a bend and closes after it, never at once (_giving)
const SW_GRID = 0.05, SW_GIVE = 0.25, SW_LOOK = (SW_MAX - SW_R) / SW_GIVE;
const SW_TURN = 0.9;                // two tubes meeting at a sharper corner than this (a cosine) hold no car between them
const SW_T = 0.65;                  // s to swell out as a trip begins, and to draw in as it ends
const SW_EXT = 2 * SW_END;          // the tube known this many metres past both ends of a trip (so a turned-back car's too)
const GRIP = 1.8;                   // what grips a tube opens with it: as far as the wall gives at the wall, not at all this many m off it
const SPARKS = 32;             // sparks a deck
const SPARK_V = 6;             // m/s
const FRONT_V = 2.5;           // the Heart's beat out along the veins, m/s
const WAVE_V = 4, WAVE_MAX = 5; // a machine's wave through its deck, m/s (faster, and a vein would light in a jump)
const WALKERS = 32;            // pending moves drawn walking at once
const TRIP_MIN = 4, TRIP_MAX = 25;
// what each run type is drawn as: the sheath's material, whether a vein of light runs along it, the radius used when
// the plan gives none (CLIENT 3.9), rings a metre, collars every so many metres
const TYPE = {
  trachea: { m: 'cart', core: false, r: TRACH_R, rmin: TRACH_MIN, ribs: 3, collar: 3.4, radial: 12 },
  haem: { m: 'cart', core: true, r: 0.12, ribs: 6, collar: 2.4 },
  plasma: { m: 'cart', core: true, r: 0.08, ribs: 6, collar: 2.6 },
  ichor: { m: 'cart', core: true, r: 0.07, ribs: 6, collar: 2.6 },
  sap: { m: 'cart', core: true, r: 0.14, ribs: 7, collar: 2.2 },
  water: { m: 'cart', core: true, r: 0.12, ribs: 4, collar: 2.8 },
  nerve: { m: 'cart', core: true, r: 0.5, ribs: 3, collar: 2.0 },
  heat: { m: 'flesh', core: true, r: 0.2, ribs: 2, collar: 3.0 },
  speak: { m: 'flesh', core: true, r: 0.05, ribs: 5, collar: 2.6 },
  optic: { m: 'chitin', core: true, r: 0.05, ribs: 8, collar: 3.0 },
  power: { m: 'chitin', core: true, r: 0.08, ribs: 4, collar: 2.4 },
  shaft: { m: 'bone', core: false, r: 0.18, ribs: 0, collar: 0 },
};
const SHEATHS = ['cart', 'flesh', 'chitin'];
// the tanks' fluids by the plan's tank kind, and the levels message's key for each (P-2)
const TANK_LEVEL = { cistern: 'water', sap: 'sap', haem: 'haem', gel: 'gel', serum: 'serum', resin: 'resin' };
const RESIN = [[0.3, 0.16, 0.04], [0.72, 0.42, 0.1], [1, 0.82, 0.45], 0.18];       // (an amber resin: FLUIDS has none)
const fluidOf = (kind) => (kind === 'cistern' ? FLUIDS.water : kind === 'resin' ? RESIN : FLUIDS[kind] || FLUIDS.serum);
// which levels key wakes each vein type's beads (a line standing still shows a dim, still vein)
const BEADS_BY = { haem: 'haem', sap: 'sap', water: 'water', plasma: 'serum', heat: 'pw', power: 'pw' };
// the levels' stocks by index (a hive's levels are kept in typed arrays: st[i] its value, kn[i] whether a message named it)
const STOCKS = ['tq', 'sap', 'water', 'pneuma', 'haem', 'gel', 'serum', 'resin'];
const STOCK_I = Object.fromEntries(STOCKS.map((k, i) => [k, i]));
// (a scratch number handed to pathAtI: a frame passes no number to a call, which would box it)
const _S = new Float64Array(2);

const fin = (v) => typeof v === 'number' && v - v === 0;
const num = (v, d) => (fin(v) ? v : d);
const c01 = (v) => (fin(v) ? (v < 0 ? 0 : v > 1 ? 1 : v) : 0);
const sstep = (a, b, x) => { const t = c01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const now = () => (typeof performance !== 'undefined' ? performance.now() : Date.now());
// the capsule's ease: zero velocity at both ends, monotone between (smootherstep), u = time / trip
export const ease = (u) => { const t = u <= 0 ? 0 : u >= 1 ? 1 : u; return t * t * t * (t * (t * 6 - 15) + 10); };
const _v0 = new THREE.Vector3(), _v1 = new THREE.Vector3(), _v3 = new THREE.Vector3();
const _q = new THREE.Quaternion(), _m = new THREE.Matrix4(), _s = new THREE.Vector3(), _col = new THREE.Color();
const _up = new THREE.Vector3(0, 1, 0);

// ------------------------------------------------------------------------------------------------- polylines
// a smooth path through a run's points (as the sheath's sweep draws it: centripetal Catmull-Rom), sampled every DENSE
// metres: {pts: Float32Array xyz, cum: Float32Array (metres from the first), n, len}
export function densePath(pts) {
  const P = [];
  for (const p of pts) if (Array.isArray(p) && fin(p[0]) && fin(p[1]) && fin(p[2])) { const l = P[P.length - 1]; if (!l || Math.hypot(p[0] - l[0], p[1] - l[1], p[2] - l[2]) > 1e-3) P.push(p); }
  if (P.length < 2) return null;
  const curve = new THREE.CatmullRomCurve3(P.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
  const L = curve.getLength(), n = Math.max(2, Math.ceil(L / DENSE) + 1);
  const out = new Float32Array(n * 3), cum = new Float32Array(n);
  const v = new THREE.Vector3();
  for (let i = 0; i < n; i++) {
    curve.getPointAt(i / (n - 1), v);
    out[i * 3] = v.x; out[i * 3 + 1] = v.y; out[i * 3 + 2] = v.z;
    if (i) cum[i] = cum[i - 1] + Math.hypot(v.x - out[i * 3 - 3], v.y - out[i * 3 - 2], v.z - out[i * 3 - 1]);
  }
  return { pts: out, cum, n, len: cum[n - 1] };
}
// the point (and the unit tangent, when T is given) at s metres along a dense path; i0: where to start looking (a hint)
// where the pumps of the Ways grip a hive's mains (ways_movers.js draws them): every PUMP_EVERY m of each level stretch of a
// fluid's run, clear of its ends - [{deck, type, key: the level that drives it, p, t (its unit tangent), r}], or []
const PUMP_EVERY = 14, PUMPED = { haem: 'haem', plasma: 'serum', ichor: 'haem', sap: 'sap', water: 'water' };
export function pumpSites(net, most = 32) {
  const out = [], P = new THREE.Vector3(), T = new THREE.Vector3();
  if (!net || !net.built || !Array.isArray(net.runs)) return out;
  for (const run of net.runs) {
    if (!Object.prototype.hasOwnProperty.call(PUMPED, run.type) || !run.D || !(run.D.len > 5)) continue;
    for (let s = Math.min(run.D.len / 2, PUMP_EVERY / 2); s < run.D.len - 2 && out.length < most; s += PUMP_EVERY) {
      pathAt(run.D, s, P, T);
      const d = deckAtY(net.P, P.y);
      if (Math.abs(T.y) < 0.2) out.push({ deck: d < 0 ? 0 : d, type: run.type, key: PUMPED[run.type], p: [P.x, P.y, P.z], t: [T.x, T.y, T.z], r: TYPE[run.type].r });
    }
  }
  return out;
}
export function pathAt(D, s, out, T, i0 = 0) {
  _S[1] = s;
  return pathAtI(D, _S, 1, out, T, i0);
}
// (the same with its metres read from arr[k]: the frame's way, which hands no number to a call - a number handed on is
// boxed)
export function pathAtI(D, arr, k, out, T, i0) {
  const c = D.cum, n = D.n, p = D.pts;
  let s = arr[k];
  if (!(s > 0)) s = 0; else if (s > D.len) s = D.len;
  let i = i0 > 0 && i0 < n - 1 && c[i0] <= s ? i0 : 0;
  while (i < n - 2 && c[i + 1] < s) i++;
  const seg = c[i + 1] - c[i], u = seg > 1e-9 ? (s - c[i]) / seg : 0, a = i * 3, b = a + 3;
  out.set(p[a] + (p[b] - p[a]) * u, p[a + 1] + (p[b + 1] - p[a + 1]) * u, p[a + 2] + (p[b + 2] - p[a + 2]) * u);
  if (T) { T.set(p[b] - p[a], p[b + 1] - p[a + 1], p[b + 2] - p[a + 2]); const l = T.length(); if (l > 1e-9) T.multiplyScalar(1 / l); else T.set(0, 1, 0); }
  return i;
}
// (deckAtY for a point's object {y}: the frame's way, which hands no number to the call)
function deckAtV(P, v) {
  const y = v.y;
  if (!P || !fin(y)) return -1;
  if (y >= P.bound[0]) return 0;
  const D = P.decks;
  for (let i = 0; i < D.length; i++) if (y >= P.bound[D[i].id]) return D[i].id;
  return D.length ? D[D.length - 1].id : 0;
}
const ptArr = (D, i) => [D.pts[i * 3], D.pts[i * 3 + 1], D.pts[i * 3 + 2]];

// A dense path cut into its pieces on each deck: [{deck, s0, s1, pts: [[x, y, z]...]}], a cut put exactly where the path
// crosses a deck's bound (so the pieces meet)
export function deckPieces(P, D) {
  const out = [];
  let cur = null;
  for (let i = 0; i < D.n; i++) {
    const p = ptArr(D, i), d = deckAtY(P, p[1]);
    if (cur && d !== cur.deck) {
      // the crossing between the last point and this one: at the bound between the two decks
      const q = cur.pts[cur.pts.length - 1];
      // (the surface's bound when either is the surface, else the lower bound of the upper deck - the smaller id)
      const by = d === 0 || cur.deck === 0 ? P.bound[0] : P.bound[Math.min(d, cur.deck)];
      const yb = fin(by) ? by : (q[1] + p[1]) / 2, t = Math.abs(p[1] - q[1]) > 1e-6 ? c01((yb - q[1]) / (p[1] - q[1])) : 0.5;
      const x = [q[0] + (p[0] - q[0]) * t, yb, q[2] + (p[2] - q[2]) * t], sx = D.cum[i - 1] + (D.cum[i] - D.cum[i - 1]) * t;
      cur.pts.push(x); cur.s1 = sx;
      out.push(cur);
      cur = { deck: d, s0: sx, s1: sx, pts: [x] };
    }
    if (!cur) cur = { deck: d, s0: D.cum[i], s1: D.cum[i], pts: [] };
    cur.pts.push(p); cur.s1 = D.cum[i];
  }
  if (cur) out.push(cur);
  return out.filter((pc) => pc.pts.length >= 2 && pc.s1 - pc.s0 > 0.05);
}

// a deck piece in stretches of at most len metres (each its own sheath: one build step), consecutive stretches sharing
// their joint point
export function subPieces(pc, len) {
  const out = [], P = pc.pts;
  let cur = { deck: pc.deck, s0: pc.s0, s1: pc.s0, pts: [P[0]] }, acc = 0;
  for (let i = 1; i < P.length; i++) {
    const d = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1], P[i][2] - P[i - 1][2]);
    acc += d; cur.pts.push(P[i]); cur.s1 = cur.s0 + acc;
    if (acc >= len && i < P.length - 2) { out.push(cur); cur = { deck: pc.deck, s0: cur.s1, s1: cur.s1, pts: [P[i]] }; acc = 0; }
  }
  if (cur.pts.length >= 2) out.push(cur);
  return out;
}

// The part of a trachea run that is its own (a dense path, cut or as it was). The plan ends some branches by laying their
// last metres along a run that is there already - the hub branches down the Spine to the column, the second hub's along
// the first's: one way, so one tube. Such a branch ends where it comes to that line (a knot joins them there, and there
// the capsules turn), not at its last point. runs: the trachea runs made before it; keep: metres no cut may come near
// (its farthest station's)
export function ownWay(D, runs, keep = 0) {
  for (let k = 0; k < runs.length; k++) {
    const o = runs[k];
    if (o.type !== 'trachea') continue;
    let i = D.n - 1;                                             // (the last point off the other's line, from the end back)
    while (i >= 0 && offLine(o.D, D.pts, i) <= SHARE) i--;
    if (i < 0 || i >= D.n - 1 || D.len - D.cum[i + 1] < SHARE_LEN) continue;
    // cut where it lies nearest that line, over the first 1.5 m it shares
    let j = i + 1, bd = Infinity;
    for (let q = i + 1; q < D.n && D.cum[q] <= D.cum[i + 1] + 1.5; q++) { const d = offLine(o.D, D.pts, q); if (d < bd) { bd = d; j = q; } }
    if (j < 2 || D.cum[j] < keep + SW_END) continue;
    D = { pts: D.pts.slice(0, (j + 1) * 3), cum: D.cum.slice(0, j + 1), n: j + 1, len: D.cum[j] };
    k = -1;                                                      // (what is left may run along another still)
  }
  return D;
}
// how far point i of pts lies off a dense path's line
function offLine(D, pts, i) { return Math.sqrt(nearLine(D, pts[i * 3], pts[i * 3 + 1], pts[i * 3 + 2], 0, D.n - 1)[0]); }
// the nearest place on a dense path's line, between its points i0 and i1, to a point: [the distance squared, its metre]
function nearLine(D, x, y, z, i0, i1) {
  const p = D.pts;
  let bd = Infinity, bs = 0;
  for (let i = i0; i < i1; i++) {
    const a = i * 3, dx = p[a + 3] - p[a], dy = p[a + 4] - p[a + 1], dz = p[a + 5] - p[a + 2], l2 = dx * dx + dy * dy + dz * dz;
    const t = l2 > 1e-12 ? c01(((x - p[a]) * dx + (y - p[a + 1]) * dy + (z - p[a + 2]) * dz) / l2) : 0;
    const ex = p[a] + dx * t - x, ey = p[a + 1] + dy * t - y, ez = p[a + 2] + dz * t - z, d = ex * ex + ey * ey + ez * ez;
    if (d < bd) { bd = d; bs = D.cum[i] + (D.cum[i + 1] - D.cum[i]) * t; }
  }
  return [bd, bs];
}

// A trachea sheath's rings as they are drawn, added to its run's skin (SKIN_N numbers a ring): its metre along the run,
// its middle, its wall's radius (the least round it), 1 on a rib and 0 between two. A stretch's first ring and the last of
// the stretch before it stand in one place: one ring, the lesser radius
const SKIN_N = 6;
function skinOf(g, pc, ribs, out) {
  const p = g.attributes.position.array, uv = g.attributes.uv.array, nv = g.attributes.position.count;
  let nc = 1;
  while (nc < nv && uv[nc * 2 + 1] === uv[1]) nc++;               // (a ring's vertices share their v: metres along the sheath)
  const L = uv[nv * 2 - 1], k = L > 1e-6 ? (pc.s1 - pc.s0) / L : 0, per = Math.max(1, Math.round((nv / nc - 1) / Math.max(1, Math.round(L * ribs))));
  for (let i = 0, row = 0; i + nc <= nv; i += nc, row++) {
    let x = 0, y = 0, z = 0, r = Infinity;
    for (let j = i; j < i + nc - 1; j++) { x += p[j * 3]; y += p[j * 3 + 1]; z += p[j * 3 + 2]; }
    x /= nc - 1; y /= nc - 1; z /= nc - 1;
    for (let j = i; j < i + nc - 1; j++) r = Math.min(r, Math.hypot(p[j * 3] - x, p[j * 3 + 1] - y, p[j * 3 + 2] - z));
    const s = pc.s0 + uv[i * 2 + 1] * k, o = out.length - SKIN_N;
    if (o >= 0 && s - out[o] < 0.02) { out[o + 4] = Math.min(out[o + 4], r); out[o + 5] = 1; continue; }
    out.push(s, x, y, z, r, row % per ? 0 : 1);
  }
}

// The room round a point of a trachea run (its radius wherever it has the room - TRACH_R - never under TRACH_MIN): the
// most free space any of the plan's rooms holding the point gives it - to the room's ceiling, to its walls, above heads
// (2.1 m over its floor); a shaft's (the Vital Column's core, the lock and light shafts) the round hole its box holds;
// in rock (no room holds it), none. Pure: the plan's boxes, no world.
export function clearanceAt(P, x, y, z) {
  let best = 0;
  const H = P && P.halls ? P.halls : [];
  for (let i = 0; i < H.length; i++) {
    const b = H[i].box;
    if (x < b[0] || x > b[3] + 1 || y < b[1] || y > b[4] + 1 || z < b[2] || z > b[5] + 1) continue;
    let c;
    if (H[i].kind === 'shaft') {
      const cx = (b[0] + b[3] + 1) / 2, cz = (b[2] + b[5] + 1) / 2, R = Math.min(b[3] + 1 - b[0], b[5] + 1 - b[2]) / 2 - 0.25;
      c = Math.min(R - Math.hypot(x - cx, z - cz), b[4] + 1 - y);
    } else c = Math.min(b[4] + 1 - y, y - b[1] - 2.1, x - b[0], b[3] + 1 - x, z - b[2], b[5] + 1 - z);
    if (c > best) best = c;
  }
  return best;
}
// a stretch of trachea's radius: the least room along it, TRACH_R at most, TRACH_MIN at least
export function trachR(P, pts) {
  let c = Infinity;
  for (const p of pts) c = Math.min(c, clearanceAt(P, p[0], p[1], p[2]));
  return Math.max(TRACH_MIN, Math.min(TRACH_R, c));
}

// ------------------------------------------------------------------------------------------------- one hive's network
// Everything drawn for one plan: its geometry made in steps (build: a generator, a run a step), its meshes per deck,
// its trachea graph (capsules), its nerve runs (sparks), its tanks, buds and plaques.
class HiveNet {
  constructor(C, P) {
    this.C = C; this.P = P; this.id = P.id;
    this._anchT = 0.25;                            // (till the buds' next look for their anchors)
    this.group = new THREE.Group();
    this.group.name = 'hollow-conduits:' + P.id;
    this.deckG = [0, 1, 2, 3].map((d) => { const g = new THREE.Group(); g.name = 'deck' + d; this.group.add(g); return g; });
    this.acc = [0, 1, 2, 3].map(() => ({ cart: [], flesh: [], chitin: [], core: [], glassB: [], shaft: [] }));
    this.meshes = [0, 1, 2, 3].map(() => []);     // per deck: the deck's static draws (sheaths, veins, glass)
    this.coreDv = [0, 1, 2, 3].map(() => null);    // per deck: its vein mesh's uniforms (uI, the front)
    this.litDv = [0, 1, 2, 3].map(() => null);     // per deck: its lit meshes' uniforms (uLL: the light, the power)
    this.front = [0, 1, 2, 3].map(() => ({ s: -1e3, k: 0, want: 0, next: false }));
    this.wave = [0, 1, 2, 3].map(() => ({ at: new THREE.Vector4(0, 0, 0, -1e3), k: 0, a: 0, v: 0, far: 0, next: null }));   // (at.w: how far it has come)
    this.runs = [];                                // {id, type, k, D (dense), root (0/1: which end is at the column), r, pieces}
    this.byRun = new Map();
    this.shafts = [];                              // {mesh, a: [x, y, z], axis: Vector3, ang}
    this.tanks = [];                               // {t, deck, dv, mesh, level, want}
    this.buds = new Map();                         // id -> {b, deck, gr, crack, glow, seed}
    this.budMesh = null;                           // per deck {knot, crust, seams} InstancedMeshes (its growth slots)
    this.plaques = [];
    this.sparkMesh = [null, null, null, null];
    this.spark = null;
    this.swell = [null, null, null, null];         // per deck: the skin of the swell round a car in transit (Conduits._swellMesh)
    this.grips = [];                               // what grips the tracheae, each a part of a deck's merged mesh (gripsOf)
    this.built = false;
    this.step = this._build();
    this.far = 0;
    this.err = null;
    C.group.add(this.group);
  }

  // ---------------------------------------------------------------------------------------------- building
  // the plan's geometry, a step at a time: each run (sheath, collars, vein, its pieces per deck), the junctions, the
  // tanks, the plaques; then the meshes. The caller gives it a few milliseconds a frame.
  *_build() {
    const P = this.P;
    const col = P.wells.find((w) => w.id === 'column');
    const axis = col ? [(col.box[0] + col.box[3] + 1) / 2, (col.box[2] + col.box[5] + 1) / 2] : null;
    for (const r of P.runs) {
      const T = TYPE[r.type];
      if (!T) continue;
      let D = densePath(r.pts);
      if (!D || D.len < 0.3) continue;
      if (r.type === 'trachea') D = ownWay(D, this.runs, P.stations.reduce((m, s) => (s.run === r.id ? Math.max(m, s.s) : m), 0));
      // the root: the end at the column (where the Heart's beat comes from), else the first point
      let root = 0;
      if (axis) {
        const a = Math.hypot(D.pts[0] - axis[0], D.pts[2] - axis[1]), b = Math.hypot(D.pts[D.n * 3 - 3] - axis[0], D.pts[D.n * 3 - 1] - axis[1]);
        if (b + 0.5 < a && b < 14) root = 1;
      }
      // (the trachea's radius is its stretches' own - the room each has, trachR; every other run's the plan's)
      const tr = r.type === 'trachea', rad = tr ? T.r : Math.max(T.rmin || 0.04, Math.min(1.2, num(r.r, T.r) || T.r));
      const run = { id: r.id, type: r.type, k: Math.max(0, CONDUIT_TYPES.indexOf(r.type)), D, root, r: rad, rads: tr ? [] : null, skin: tr ? [] : null, pieces: deckPieces(P, D) };
      this.runs.push(run); this.byRun.set(r.id, run);
      yield;
      // (a piece in stretches of at most SUB m, each its own steps: no frame carries a long run)
      let prev = -1;
      for (const pc of run.pieces) {
        if (run.type === 'shaft') { this._shaft(run, pc); yield; continue; }
        const subs = subPieces(pc, SUB);
        for (let i = 0; i < subs.length; i++) {
          const rS = tr ? trachR(P, subs[i].pts) : rad;
          if (tr) run.rads.push(subs[i].s0, subs[i].s1, rS);
          yield* this._piece(run, subs[i], T, i > 0 || pc !== run.pieces[0], rS, prev);   // (joined to the stretch before it, the last deck's too)
          prev = rS;
        }
      }
      if (tr) run.skin = Float32Array.from(run.skin);
    }
    const knots = [];
    for (const run of this.runs) yield* this._ends(run, knots);
    for (const run of this.runs) yield* this._clamps(run);
    yield* this._webs();
    for (const t of P.tanks) yield* this._tank(t);
    this._plaques();
    yield;
    for (let d = 0; d < 4; d++) yield* this._finishDeck(d);
    yield* this._finish();
  }

  // a stretch of a run's piece on one deck, in steps: its sheath and collars (rS its radius - eased over its first 1.5 m
  // from the stretch before's, prev, where they differ: no step in the tube); a collar over the seam where it meets the
  // stretch before it (joint); the vein along its belly
  *_piece(run, pc, T, joint, rS, prev) {
    const A = this.acc[pc.deck < 0 ? 0 : pc.deck], seed = hashStr(run.id) + Math.round(pc.s0 * 10);
    const q = rS > 0.4 ? 0.6 : 0.5, L = Math.max(0.1, pc.s1 - pc.s0), taper = prev > 0 && Math.abs(prev - rS) > 1e-3;
    const rr = taper ? (t) => prev + (rS - prev) * sstep(0, Math.min(1, 1.5 / L), t) : rS;
    const c = conduit(pc.pts, rr, { q, ribs: T.ribs, ribAmp: run.type === 'trachea' ? 0.16 : 0.2, collarEvery: T.collar, radial: T.radial || 8,
      seed, jitter: 0.35, bulge: run.type === 'heat' ? 0.28 : 0.18, flare: [0, 0] });
    A[T.m].push(c.sheath);
    if (run.skin) skinOf(c.sheath, pc, T.ribs, run.skin);          // (what the swell round a car is built on: this tube's own rings)
    if (c.collars) A.chitin.push(gripping(c.collars, run));
    yield;
    if (joint || taper) A.chitin.push(gripping(withAttr(collarAt(pc.pts, 0, (taper ? prev : rS) * 0.98, { q, seed: seed + 1, aK: 0 }), 'aR', 0), run));   // (the run's own collars' size)
    if (!T.core) return;
    // the vein: a thin glowing vessel along the sheath's belly (or its outer side where the run climbs), aT the metres
    // from the run's root at the column
    const off = [], n = pc.pts.length;
    for (let i = 0; i < n; i++) {
      const p = pc.pts[i], a = pc.pts[Math.max(0, i - 1)], b = pc.pts[Math.min(n - 1, i + 1)];
      _v0.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize();
      _v1.set(0, -1, 0).addScaledVector(_v0, _v0.y);              // down, off the tangent
      if (_v1.lengthSq() < 0.05) _v1.set(1, 0, 0).addScaledVector(_v0, -_v0.x);
      _v1.normalize().multiplyScalar(rS * 1.03);
      off.push([p[0] + _v1.x, p[1] + _v1.y, p[2] + _v1.z]);
    }
    const g = sweep(off, Math.max(0.022, rS * 0.2), { aT: 'metres', aK: run.k, radial: 5, segs: 2.5, maxSegs: 600 });
    const at = g.attributes.aT;
    if (at) for (let i = 0; i < at.count; i++) { const s = pc.s0 + at.array[i]; at.array[i] = run.root ? Math.max(0, run.D.len - s) : s; }
    A.core.push(g);
    yield;
  }

  // a line shaft's straight stretches: each a bone rod knuckled every 0.8 m that turns about its own axis (one mesh each)
  _shaft(run, pc) {
    const pts = pc.pts, A = this.acc[pc.deck < 0 ? 0 : pc.deck];
    // straight stretches: where the path's direction changes by more than 0.2 rad, a new one begins (a knot at the bend)
    let i0 = 0;
    const dir = (i) => _v0.set(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1], pts[i + 1][2] - pts[i][2]).normalize();
    for (let i = 1; i <= pts.length - 1; i++) {
      let bend = i === pts.length - 1;
      if (!bend) { const a = dir(i - 1).clone(), b = dir(i); bend = a.dot(b) < 0.98; }
      if (!bend) continue;
      const a = pts[i0], b = pts[i], L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
      if (L > 0.6) {
        const r = run.r, knob = [];
        for (let k = 0; k * 0.8 <= L; k++) knob.push(withAttr(withAttr(withAttr(cyl(r * 1.35, r * 1.35, 0.12, 8, [0, k * 0.8, 0], [0, 0, 0]), 'aT', 0), 'aW', 0), 'aK', 0));
        const rod = mergeX([withAttr(withAttr(withAttr(cyl(r, r, L, 8, [0, L / 2, 0], [0, 0, 0], true), 'aT', 0), 'aW', 0), 'aK', 0), ...knob]);
        A.shaft.push({ geo: rod, a: a.slice(), axis: new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(), deck: pc.deck });
      }
      if (i < pts.length - 1) A.chitin.push(withAttr(boneKnot(pts[i], run.r * 2.1, { seed: i + 7, q: 0.5 }), 'aR', 0));
      i0 = i;
    }
  }

  // the network grown together: a knot of bone where a run's end meets another run, a root flare where it ends in the
  // rock (a riser up into the ceiling first for a run that ends level)
  *_ends(run, knots) {
    const runs = this.runs, P = this.P, D = run.D, T = TYPE[run.type];
    const deckOf = (p) => { const d = deckAtY(P, p[1]); return d < 0 ? 0 : d; };
    for (const end of [0, D.n - 1]) {
      const p = ptArr(D, end), rEnd = radAt(run, end ? D.len : 0);
      let meet = null, mr = 0;
      for (const o of runs) {
        if (o === run) continue;
        for (let i = 0; i < o.D.n; i++) {
          const dx = o.D.pts[i * 3] - p[0], dy = o.D.pts[i * 3 + 1] - p[1], dz = o.D.pts[i * 3 + 2] - p[2];
          if (dx * dx + dy * dy + dz * dz < 1.44) { meet = o; mr = radAt(o, o.D.cum[i]); break; }
        }
        if (meet) break;
      }
      if (meet) {
        if (!knots.some((k) => Math.hypot(k[0] - p[0], k[1] - p[1], k[2] - p[2]) < 1.0)) {
          knots.push(p);
          this.acc[deckOf(p)].chitin.push(gripping(withAttr(boneKnot(p, Math.max(rEnd, mr) * 1.7, { seed: knots.length * 13, q: 0.5 }), 'aR', 0), run, meet));
        }
        yield;
        continue;
      }
      if (run.type === 'shaft') continue;
      pathAt(D, end ? D.len : 0, _v0, _v1);
      const A = this.acc[deckOf(p)];
      if (Math.abs(_v1.y) < 0.7) {
        const top = [p[0], p[1] + 1.6, p[2]];
        const rs = conduit([p, [p[0], p[1] + 0.8, p[2]], top], rEnd, { q: 0.5, ribs: T.ribs || 4, collarEvery: 0, radial: 8, seed: knots.length + 3 });
        A[T.m === 'bone' ? 'chitin' : T.m].push(rs.sheath);
        A.chitin.push(gripping(withAttr(rootFlare([p[0], p[1] + 1.55, p[2]], [0, -1, 0], rEnd, { q: 0.6, seed: hashStr(run.id) + end, roots: 4 }), 'aR', 0), run));
      } else {
        const sg = end ? 1 : -1;
        A.chitin.push(gripping(withAttr(rootFlare(p, [-_v1.x * sg, -_v1.y * sg, -_v1.z * sg], rEnd, { q: 0.6, seed: hashStr(run.id) + end, roots: 4 }), 'aR', 0), run));
      }
      yield;
    }
  }
  // the level stretches: a clamp of bone every ~7 m braced up into the ceiling, a tendon bound round between every other
  // pair (a step every two clamps)
  *_clamps(run) {
    if (run.type === 'shaft') return;
    const D = run.D;
    let n0 = 0;
    for (const pc of run.pieces) {
      const L = pc.s1 - pc.s0, n = Math.floor(L / 7);
      for (let k = 1; k <= n; k++) {
        const t = k / (n + 1), s = pc.s0 + t * L;
        pathAt(D, s, _v0, _v1);
        if (Math.abs(_v1.y) > 0.3) continue;
        const A = this.acc[pc.deck < 0 ? 0 : pc.deck], rs = radAt(run, s);
        A.chitin.push(gripping(withAttr(boneClamp(pc.pts, t, rs * 1.05, { to: [_v0.x, _v0.y + 1.6, _v0.z], q: 0.6, seed: k + 5 }), 'aR', 0), run));
        if (k % 2 === 0 && t + 0.6 / L < 1) A.flesh.push(gripping(withAttr(tendonWrap(pc.pts, t + 0.35 / L, Math.min(0.99, t + 1.2 / L), rs * 1.02, { turns: 4, q: 0.6, aK: 0 }), 'aR', 0), run));
        if (++n0 % 2 === 0) yield;
      }
    }
    yield;
  }
  // webbing: two runs climbing the column side by side (vertical stretches within 2.6 m, 2 m of height in common)
  *_webs() {
    const runs = this.runs;
    const vert = [];
    for (const run of runs) {
      const D = run.D;
      let i0 = -1;
      for (let i = 0; i < D.n - 1; i++) {
        const dy = Math.abs(D.pts[i * 3 + 4] - D.pts[i * 3 + 1]), d = Math.hypot(D.pts[i * 3 + 3] - D.pts[i * 3], dy, D.pts[i * 3 + 5] - D.pts[i * 3 + 2]);
        const up = d > 1e-6 && dy / d > 0.92;
        if (up && i0 < 0) i0 = i;
        if ((!up || i === D.n - 2) && i0 >= 0) {
          const i1 = up ? i + 1 : i;
          if (i1 > i0 && Math.abs(D.pts[i1 * 3 + 1] - D.pts[i0 * 3 + 1]) > 2) vert.push({ run, a: ptArr(D, i0), b: ptArr(D, i1), r: radAt(run, D.cum[i0]) });
          i0 = -1;
        }
      }
    }
    for (let i = 0; i < vert.length; i++) for (let j = i + 1; j < vert.length; j++) {
      const A = vert[i], B = vert[j];
      if (A.run === B.run) continue;
      const lo = Math.max(Math.min(A.a[1], A.b[1]), Math.min(B.a[1], B.b[1])), hi = Math.min(Math.max(A.a[1], A.b[1]), Math.max(B.a[1], B.b[1]));
      if (hi - lo < 2) continue;
      const ax = (A.a[0] + A.b[0]) / 2, az = (A.a[2] + A.b[2]) / 2, bx = (B.a[0] + B.b[0]) / 2, bz = (B.a[2] + B.b[2]) / 2, dist = Math.hypot(ax - bx, az - bz);
      if (dist > 2.6 || dist < 0.3) continue;
      const ex = (bx - ax) / dist, ez = (bz - az) / dist;
      const pa = [[ax + ex * A.r, hi - 0.3, az + ez * A.r], [ax + ex * A.r, lo + 0.3, az + ez * A.r]];
      const pb = [[bx - ex * B.r, hi - 0.3, bz - ez * B.r], [bx - ex * B.r, lo + 0.3, bz - ez * B.r]];
      const d = deckAtY(this.P, (hi + lo) / 2);
      this.acc[d < 0 ? 0 : d].flesh.push(withAttr(webbing(pa, pb, { sag: 0.12, sagDir: [0, 0, 0], ties: Math.max(1, Math.round((hi - lo) / 3)), nu: 10, nv: 4, q: 0.6 }), 'aR', 0));
      yield;
    }
    yield;
  }

  // a tank: a flask of glass on a chitin plinth in its bay, clawed in bone, its fluid its own mesh (the level from levels)
  *_tank(t) {
    const b = t.box, x = (b[0] + b[3] + 1) / 2, y = b[1], z = (b[2] + b[5] + 1) / 2;
    const wx = b[3] + 1 - b[0], wz = b[5] + 1 - b[2], hgt = b[4] + 1 - b[1];
    const R = Math.max(0.3, Math.min(wx, wz) * 0.36), H = Math.max(1.0, hgt - 0.75);
    const F = flask({ h: H, r: R, neck: 0.34, lean: 0.03, lobes: 4, lobeAmp: 0.08, rings: 4, claws: 4, tubes: 2, fill: 0.92, seed: hashStr(t.id), q: 0.6 });
    yield;
    const plinth = 0.28, d = t.deck < 0 ? 0 : t.deck, A = this.acc[d];
    const mv = (g) => { g.translate(x, y + plinth, z); return g; };
    A.glassB.push(mv(F.glass));
    A.chitin.push(withAttr(mv(F.claws), 'aR', 0));
    if (F.cap) A.chitin.push(withAttr(mv(F.cap), 'aR', 0));
    if (F.tubes) A.cart.push(withAttr(mv(F.tubes), 'aR', 0));
    A.chitin.push(withAttr(withAttr(withAttr(withAttr(latheX([[0, 0], [R * 1.5, 0], [R * 1.62, plinth * 0.35], [R * 1.42, plinth * 0.8], [R * 1.1, plinth], [0, plinth]], { seg: 20, q: 1 }).translate(x, y, z), 'aT', 0), 'aW', 0), 'aK', 0), 'aR', 0));
    yield;
    // a feed from the sleeve's top up into the ceiling: the tank is one with the hall's veins
    const top = F.dims.top, p0 = [x + top[0], y + plinth + top[1], z + top[2]], ceil = y + hgt + 0.6;
    if (ceil > p0[1] + 0.3) {
      const fd = conduit([p0, [p0[0], (p0[1] + ceil) / 2, p0[2]], [p0[0], ceil, p0[2]]], R * 0.22, { q: 0.5, ribs: 7, collarEvery: 0.7, radial: 8, seed: hashStr(t.id) + 1 });
      A.cart.push(fd.sheath);
      if (fd.collars) A.chitin.push(fd.collars);
      A.chitin.push(withAttr(rootFlare([p0[0], ceil - 0.05, p0[2]], [0, -1, 0], R * 0.22, { q: 0.6, seed: hashStr(t.id) + 2, roots: 4 }), 'aR', 0));
    }
    const fl = fluidOf(t.kind), dv = { uLL: new THREE.Vector3(0, 0.7, 1), uC0: rawCol(...fl[0]), uC1: rawCol(...fl[1]), uC2: rawCol(...fl[2]), uLevel: 0, uSep: 0.35,
      uFlow: 0.25, uBub: 0.45, uI: fl[3] * 0.6, uMode: 2, uSeed: hashStr(t.id) % 97, uAlpha: 0.86 };
    this.tanks.push({ t, deck: d, geo: mv(F.fluid), dv, mesh: null, level: 0, want: 0, key: TANK_LEVEL[t.kind] || null, ki: TANK_LEVEL[t.kind] ? STOCK_I[TANK_LEVEL[t.kind]] : -1, known: false });
    yield;
  }

  // the plaques: a plate under each doorway's lintel, the named room's word in the glyph script on it, and its
  // translation line (the room's name; a stair's also the deck it leads to) when the browser can paint one
  _plaques() {
    for (const j of junctions(this.P)) {
      const toks = glyphWord(j.key);
      if (j.other >= 0) { toks.push(GLYPH_GAP); for (const t of glyphWord('deck' + j.other)) toks.push(t); }
      const text = j.other >= 0 ? j.name + ' - ' + DECK_NAMES[j.other] : j.name;
      this.plaques.push({ j, toks: toks.slice(0, 10), text, deck: j.deck < 0 ? 0 : j.deck });
    }
  }

  // one material's parts merged into one geometry in steps (out.g): its buffers made once at their full size, the parts
  // copied in about MERGE_V vertices a step (each disposed), its bounds kept as they are copied - no step copies the whole
  // (biomech's mergeX, a step at a time). out.grips: the parts among them that grip a trachea ([whose - gripping's mark -,
  // its first vertex there, how many, its own bounds])
  *_merge(list, out) {
    const MERGE_V = 20000, ATT = ['aT', 'aW', 'aR', 'aK'], grips = out.grips = [];
    let nv = 0, ni = 0;
    const has = ATT.filter((k) => list.some((g) => g.attributes[k]));
    for (const g of list) { nv += g.attributes.position.count; ni += g.index ? g.index.count : g.attributes.position.count; }
    const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), ex = has.map(() => new Float32Array(nv));
    const idx = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
    let vo = 0, io = 0, done = 0, x0 = Infinity, y0 = Infinity, z0 = Infinity, x1 = -Infinity, y1 = -Infinity, z1 = -Infinity;
    for (const g of list) {
      const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv, pa = p.array;
      pos.set(pa, vo * 3);
      if (n) nor.set(n.array, vo * 3);
      if (u) uv.set(u.array, vo * 2);
      has.forEach((k, i) => { if (g.attributes[k]) ex[i].set(g.attributes[k].array, vo); });
      if (g.index) { const a = g.index.array; for (let i = 0; i < a.length; i++) idx[io + i] = a[i] + vo; io += a.length; }
      else { for (let i = 0; i < p.count; i++) idx[io + i] = vo + i; io += p.count; }
      for (let i = 0; i < pa.length; i += 3) { const x = pa[i], y = pa[i + 1], z = pa[i + 2]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; if (z < z0) z0 = z; if (z > z1) z1 = z; }
      if (g.userData.grip !== undefined) { g.computeBoundingSphere(); grips.push([g.userData.grip, vo, p.count, g.boundingSphere]); }
      vo += p.count; done += p.count;
      g.dispose();
      if (done >= MERGE_V) { done = 0; yield; }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    has.forEach((k, i) => g.setAttribute(k, new THREE.BufferAttribute(ex[i], 1)));
    g.setIndex(new THREE.BufferAttribute(idx, 1));
    if (nv) { g.boundingBox = new THREE.Box3(new THREE.Vector3(x0, y0, z0), new THREE.Vector3(x1, y1, z1)); g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere()); }
    if (grips.length) g.boundingSphere.radius += 1;                // (they open as a car goes by)
    out.g = g;
  }
  // the meshes: every deck's merged sheaths, its vein, its glass (a material's merge in steps); its shafts
  *_finishDeck(d) {
    const C = this.C, S = C.m;
    const A = this.acc[d], G = this.deckG[d], o = { g: null, grips: null };
    const lit = this.litDv[d] = { uLL: new THREE.Vector3(0, 0.75, 1), uGlowC: rawCol(0.36, 1, 0.54), uGlowI: 0, uFloorY: -1e4 };
    for (const name of SHEATHS) {
      if (!A[name].length) continue;
      yield* this._merge(A[name].map(fixAttr), o);
      this.meshes[d].push(C.mesh(o.g, S[name], lit, G, name));
      const pos = o.g.attributes.position, nor = o.g.attributes.normal;
      if (o.grips.length) pos.clearUpdateRanges = nor.clearUpdateRanges = dropRanges;
      for (const [run, at, n, b] of o.grips) this.grips.push({ run, pos, nor, at, n, mid: b.center, r: b.radius, base: null, nor0: null, v: null, t: null,
        r0: { start: at * 3, count: n * 3 }, r1: { start: at * 3, count: n * 3 }, hit: false, on: false });
      yield;
    }
    if (A.core.length) {
      const dv = this.coreDv[d] = { uColor: rawCol(0.4, 1, 0.6), uI: 0, uSpeed: 0.5, uSpacing: 2.5, uWidth: 0.3, uAmp: 0.3, uFront: -1e3, uFrontW: 0.4, uInner: 0, uTyped: 1, uWave: this.wave[d].at, uWaveI: 0 };
      yield* this._merge(A.core, o);
      this.meshes[d].push(C.mesh(o.g, S.vein, dv, G, 'core'));
      yield;
    }
    if (A.glassB.length) {
      yield* this._merge(A.glassB.map(fixAttr), o);
      const gl = { uLL: lit.uLL, uTint: rawCol(0.05, 0.12, 0.09), uAlpha: 0.22, uMistC: rawCol(0.6, 0.9, 0.7), uMist: 0.08, uEtch: 0.3 };
      const back = C.mesh(o.g, S.glassB, gl, G, 'glassB'), front = C.mesh(o.g, S.glassF, gl, G, 'glassF');
      back.renderOrder = 1; front.renderOrder = 3;
      this.meshes[d].push(back, front);
      yield;
    }
    for (const sh of A.shaft) {
      const mesh = C.mesh(sh.geo, S.bone, lit, G, 'shaft');
      mesh.position.set(sh.a[0], sh.a[1], sh.a[2]);
      mesh.quaternion.setFromUnitVectors(_up, sh.axis);
      mesh.matrixAutoUpdate = true;
      this.shafts.push({ mesh, q0: mesh.quaternion.clone(), axis: sh.axis, ang: 0 });
    }
    this.acc[d] = null;
    yield;
  }
  // the tanks' fluids; the buds', the plaques' and the sparks' instancers; the buds' first look - a step each
  *_finish() {
    const C = this.C, S = C.m;
    for (const tk of this.tanks) {
      tk.mesh = C.mesh(tk.geo, S.fluid, tk.dv, this.deckG[tk.deck], 'fluid');
      tk.mesh.renderOrder = 2;
    }
    if (this.tanks.length && C.hub && C.hub.devices && C.hub.devices.socketsStand) C.hub.devices.socketsStand();     // (its plinth stands on the sockets of its bay)
    this._budsMake();
    yield;
    this._plaquesMake();
    yield;
    this._sparksMake();
    for (const b of this.P.buds) this.setBud(b.id, b.gr, b);
    this.built = true;
    this.step = null;
  }

  // ---------------------------------------------------------------------------------------------- the buds
  // one instancer a deck for each of: the knots (matte chitin), their crusts (crystal), their seams' light (soft lines)
  _budsMake() {
    const C = this.C, S = C.m, P = this.P, per = [0, 0, 0, 0];
    for (const b of P.buds) per[b.deck < 0 ? 0 : b.deck]++;
    const B = budShape();
    this.budMesh = [0, 1, 2, 3].map((d) => {
      const n = per[d];
      if (!n) return null;
      const G = this.deckG[d];
      // (copies of the page's shape: this network disposes what it draws)
      const knotDv = { uLL: this.litDv[d].uLL, uGlowC: rawCol(0.1, 0.2, 0.14), uGlowI: 0, uFloorY: -1e4 };   // (the deck's light; a dim rim, no glow)
      const knot = C.inst(B.knot.clone(), C.matte('knot'), knotDv, n, G, false);
      const crust = C.inst(B.crust.clone(), S.cryst, { uLL: this.litDv[d].uLL, uColor: rawCol(0.66, 0.82, 0.74), uI: 0.06 }, n, G, false);
      const seams = C.inst(B.seams.clone(), S.glowSoft, { uColor: rawCol(0.36, 1, 0.54), uI: 1 }, n, G, true);
      return { knot, crust, seams, h: B.h, n: 0, list: [] };
    });
  }
  // a bud's progress (the plan's buds, a bud message): kept, its look eased toward it in the frame
  setBud(id, gr, b0) {
    let b = this.buds.get(id);
    if (!b) {
      const src = b0 || this.P.buds.find((x) => x.id === id);
      if (!src || !this.budMesh) return false;
      const d = src.deck < 0 ? 0 : src.deck, M = this.budMesh[d];
      if (!M || M.n >= M.knot.count) return false;
      // (it sits toward the back of its cell - the alcove's wall, local +z of its facing - and grows into it)
      const yaw = -(src.f & 3) * Math.PI / 2, back = 0.32;
      b = { b: src, deck: d, slot: M.n++, gr: 0.5, shown: 0.5, crack: 0.5, glow: 0.5, sink: 0.5, seed: hashStr(src.id),
        x: src.a[0] + 0.5 + Math.sin(yaw) * back, y: src.a[1], z: src.a[2] + 0.5 + Math.cos(yaw) * back, yaw, gone: false, fresh0: true, rnd: null };
      b.gr = c01(gr); b.shown = b.gr; b.crack = 0; b.glow = 0; b.sink = 0;    // (made 0.5 first: the record's number slots are doubles)
      const R = seeded(b.seed);
      b.rnd = new Float32Array(4);                          // (its draws, made once: a frame that moves it makes nothing)
      for (let k = 0; k < 4; k++) b.rnd[k] = R();
      M.list.push(b);
      this.buds.set(id, b);
    }
    b.gr = c01(gr);
    return true;
  }
  _budsFrame() {
    if (!this.budMesh) return;
    const dt = this.C._dt;
    // (the anchors looked for twice a second: a world's cell read makes its chunk's key)
    this._anchT -= dt;
    const look = this._anchT <= 0;
    if (look) this._anchT = 0.5;
    const w = look && this.C.game ? this.C.game.world : null;
    for (let d = 0; d < 4; d++) {
      const M = this.budMesh[d];
      if (!M) continue;
      let dirty = false;
      for (let i = 0; i < M.list.length; i++) {
        const b = M.list[i];
        // its cell now holds a device's anchor (the grown device stands there): the knot gives way and sinks into the floor
        if (!b.gone && w && w.get && this.C.isAnchor(w.get(b.b.a[0], b.b.a[1], b.b.a[2]))) b.gone = true;
        // (worked out here, no call: shown eased toward gr; the light along the ridges a smoothstep from 0.82, eased 0.04 a
        // frame; once gone, the sinking over 2.4 s and the light going out. on: 0 or 1, multiplied in - a number chosen by
        // ?: against a constant can be boxed)
        const on = b.gone ? 0 : 1;
        const was = b.shown, wc = b.crack, wg = b.glow, ws = b.sink;
        const dv = (b.gr - b.shown) * on, lo = -0.4 * dt, hi = 0.25 * dt;
        b.shown += Math.max(lo, Math.min(hi, dv));
        const cu = Math.max(0, Math.min(1, (b.shown - 0.82) / 0.18));
        b.crack = cu * cu * (3 - 2 * cu);
        b.glow += Math.max(-0.04, Math.min(0.04, 0.85 * b.crack * on - b.glow));
        b.sink = Math.min(1, b.sink + (1 - on) * dt / 2.4);
        if (b.shown === was && b.crack === wc && b.glow === wg && b.sink === ws && !b.fresh0) continue;
        b.fresh0 = false;
        this._budSet(M, b);
        dirty = true;
      }
      if (dirty) { M.knot.instanceMatrix.needsUpdate = true; M.crust.instanceMatrix.needsUpdate = true; M.seams.instanceMatrix.needsUpdate = true;
        if (M.seams.instanceColor) M.seams.instanceColor.needsUpdate = true; }
    }
  }
  // one bud's instances: the knot 0.24 m across dormant, thickening to 0.8 m (its height under half its width at every
  // stage: the knot's own shape, scaled the same up and across); its crust coming out of the rock and over it as it
  // grows (scaled from inside the knot to its surface); the seams lit along the crests only as it gives way. Gone: the
  // knot crumbles - slumping wider and lower - and sinks into the floor, its light out; then nothing is drawn
  _budSet(M, b) {
    const r = b.rnd, sk = b.sink, e = sk * sk * (3 - 2 * sk), out = b.gone && sk >= 1 ? 0 : 1;
    const s = (0.24 + 0.56 * b.shown) * (0.92 + 0.16 * r[1]) * out;
    const sx = s * (1 + 0.16 * e), sy = s * (1 - 0.5 * e), dy = -e * s * (M.h + 0.08);
    _q.setFromAxisAngle(_up, b.yaw + (r[0] - 0.5) * 0.6);
    _m.compose(_v0.set(b.x, b.y + dy, b.z), _q, _s.set(sx, sy, sx));
    M.knot.setMatrixAt(b.slot, _m);
    M.seams.setMatrixAt(b.slot, _m);
    // (the light eased on its own, out once gone: the light rule)
    const gc = M.seams.instanceColor.array, og = b.slot * 3, gl = b.glow;
    gc[og] = gl; gc[og + 1] = gl; gc[og + 2] = gl;
    const f = 0.55 + 0.45 * b.shown;
    _m.compose(_v0, _q, _s.set(sx * f, sy * f, sx * f));
    M.crust.setMatrixAt(b.slot, _m);
  }

  // ---------------------------------------------------------------------------------------------- the plaques
  _plaquesMake() {
    const C = this.C, S = C.m, per = [0, 0, 0, 0], tok = [0, 0, 0, 0];
    for (const p of this.plaques) { per[p.deck]++; tok[p.deck] += p.toks.length; }
    const plateG = withAttr(withAttr(withAttr(withAttr(plateGeo(), 'aT', 0), 'aW', 0), 'aK', 0), 'aR', 0), glyphG = new THREE.PlaneGeometry(0.15, 0.15);
    this.plaqueMesh = [0, 1, 2, 3].map((d) => {
      if (!per[d]) return null;
      const G = this.deckG[d];
      const plate = C.inst(plateG, S.chitin, this.litDv[d], per[d], G, false);
      const glyph = C.inst(glyphG, S.glyph, { uColor: rawCol(0.36, 1, 0.54), uI: 0.9, uScroll: 0, uCells: 1, uTw: 0, uSeed: 0, uWordN: 0 }, tok[d], G, true);
      return { plate, glyph, np: 0, ng: 0, text: null };
    });
    for (const p of this.plaques) {
      const M = this.plaqueMesh[p.deck], j = p.j;
      const yaw = Math.atan2(j.dir[0], j.dir[1]);              // (the plate's face, +z, toward the passage)
      _q.setFromAxisAngle(_up, yaw);
      _m.compose(_v0.set(j.at[0], j.at[1], j.at[2]), _q, _s.set(1, 1, 1));
      M.plate.setMatrixAt(M.np++, _m);
      // the glyphs in a row across its face, a little proud of it
      const n = p.toks.length, w = 0.17, x0 = -(n - 1) * w / 2;
      for (let i = 0; i < n; i++) {
        _v1.set(x0 + i * w, 0.04, 0.035).applyQuaternion(_q);
        _m.compose(_v0.set(j.at[0] + _v1.x, j.at[1] + _v1.y, j.at[2] + _v1.z), _q, _s.set(1, 1, 1));
        M.glyph.setMatrixAt(M.ng, _m);
        _col.setRGB(p.toks[i] / 255, 0.85, 0);
        M.glyph.setColorAt(M.ng++, _col);
      }
    }
    for (const M of this.plaqueMesh) if (M) { M.plate.count = M.np; M.glyph.count = M.ng; M.plate.instanceMatrix.needsUpdate = true; M.glyph.instanceMatrix.needsUpdate = true; if (M.glyph.instanceColor) M.glyph.instanceColor.needsUpdate = true; }
    this._labels();
  }
  // the translation lines: every plaque's name painted into one canvas (a row each), one quad under each plate (a deck's in
  // one mesh) - only where the browser can paint (never in Node: the glyphs say it alone there)
  _labels() {
    if (typeof document === 'undefined' || !this.plaques.length) return;
    const rows = this.plaques.length, RH = 32, W = 512, cv = document.createElement('canvas');
    cv.width = W; cv.height = Math.min(4096, rows * RH);
    const g = cv.getContext('2d');
    if (!g) return;
    g.fillStyle = 'rgba(0,0,0,0)'; g.clearRect(0, 0, cv.width, cv.height);
    g.font = '22px Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    this.plaques.forEach((p, i) => { if ((i + 1) * RH > cv.height) return; g.fillStyle = '#b9f5cc'; g.fillText(p.text, W / 2, i * RH + RH / 2, W - 16); });
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 4;
    const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, color: 0xffffff });
    this.labelMat = mat;
    const byDeck = [[], [], [], []];
    this.plaques.forEach((p, i) => { if ((i + 1) * RH <= cv.height) byDeck[p.deck].push([p, i]); });
    for (let d = 0; d < 4; d++) {
      if (!byDeck[d].length) continue;
      const pos = [], uv = [], idx = [];
      for (const [p, i] of byDeck[d]) {
        const j = p.j, yaw = Math.atan2(j.dir[0], j.dir[1]), c = Math.cos(yaw), s = Math.sin(yaw), w2 = 0.62, h2 = 0.045, cy = j.at[1] - 0.13;
        const v0 = 1 - (i * RH) / cv.height, v1 = 1 - ((i + 1) * RH) / cv.height, base = pos.length / 3;
        for (const [lx, ly, u, v] of [[-w2, -h2, 0, v1], [w2, -h2, 1, v1], [w2, h2, 1, v0], [-w2, h2, 0, v0]]) {
          pos.push(j.at[0] + lx * c + 0.034 * s, cy + ly, j.at[2] - lx * s + 0.034 * c); uv.push(u, v);
        }
        idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geo.setIndex(idx);
      const mesh = new THREE.Mesh(geo, mat);
      mesh.name = 'plaque-lines';
      mesh.renderOrder = 4;
      this.deckG[d].add(mesh);
      this.meshes[d].push(mesh);
    }
  }

  // ---------------------------------------------------------------------------------------------- the sparks
  _sparksMake() {
    const nerve = this.runs.filter((r) => r.type === 'nerve');
    this.nerve = nerve;
    if (!nerve.length) return;
    const C = this.C, S = C.m, geo = new THREE.PlaneGeometry(0.3, 0.3);
    // state of every spark: run index, s, life (0 free)
    this.spark = { run: new Int16Array(SPARKS * 4), s: new Float32Array(SPARKS * 4), age: new Float32Array(SPARKS * 4), dir: new Int8Array(SPARKS * 4),
      n: new Int16Array(4), acc: 0 };
    for (let d = 1; d < 4; d++) {
      const M = C.inst(geo, S.glowSoft, { uColor: rawCol(0.91, 0.96, 1), uI: 1 }, SPARKS, this.deckG[d], true);
      M.count = 0;
      this.sparkMesh[d] = M;
    }
  }

  dispose() {
    this.group.traverse((o) => { if ((o.isMesh || o.isInstancedMesh) && o.geometry) o.geometry.dispose(); });
    if (this.labelMat) { if (this.labelMat.map) this.labelMat.map.dispose(); this.labelMat.dispose(); }
    if (this.group.parent) this.group.parent.remove(this.group);
    this.buds.clear();
  }
}

// a crystal of a bud's crust: a five-sided prism and its point, open at the foot (sunk in the rock or the knot), 1 long
// up +y, 1 across
function crystalGeo() {
  return mergeX([cyl(0.5, 0.42, 0.72, 5, [0, 0.36, 0], [0, 0, 0], true), cyl(0, 0.5, 0.28, 5, [0, 0.86, 0], [0, 0, 0], true)].map(fixAttr));
}
// the buds' shape, made once for the page (each network draws a copy of it: it disposes its own geometry)
let BUD_SHAPE = null;
export const budShape = () => BUD_SHAPE || (BUD_SHAPE = budGeo(0x5eed));

// ------------------------------------------------------------------------------------------------- a growth bud's look
// A bud (audit A5; the coordinator's ruling on buds, decisions.md): an irregular, matte, ridged knot of chitin fused into
// the floor - and into the alcove's wall behind it (local +z: the bud sits toward the back of its cell) - wider than tall
// at every stage, five big lumps and ten small knobs of different sizes on a low mound whose foot spreads out and sinks
// into the floor, folds and ridges running over them, growth rings across; a crust of crystals grown out of the rock round it and over it (many
// small ones in patches, each standing on its own face - never a ring round a ball); thin seams on the ridges' crests,
// the only light it ever shows (when it gives way; nothing inside it is ever lit). Unit size: 1 across at its widest, the
// floor at y 0. {knot, crust, seams, h: its height, w: 1, crests: the seams' points (tests)}
export function budGeo(seed = 7) {
  const R = seeded((seed >>> 0) || 7);
  // lumps: the five big ones and the ten small knobs, none at the crown (the knot is no dome); gnarls: a rough wandering
  // of the surface at three scales
  const lobes = [];
  for (let i = 0; i < 5; i++) lobes.push([0.35 + R() * 0.95, R() * TAU, 0.15 + R() * 0.16, 0.3 + R() * 0.16]);
  for (let i = 0; i < 10; i++) lobes.push([0.2 + R() * 1.2, R() * TAU, 0.07 + R() * 0.1, 0.15 + R() * 0.1]);
  const K = 9, ph = R() * TAU, wob = 2.2 + R() * 0.8, ph2 = R() * TAU, gp = [R() * TAU, R() * TAU, R() * TAU, R() * TAU];
  const C = [0, 0.03, 0.05], RX = 0.44, RY = 0.31, RZ = 0.42, POL = Math.PI * 0.62;
  // the ridges meander down the flanks and fade out toward the crown (no seams meeting at a pole: no segmented dome)
  const ridgeQ = (pol, az) => K * az + wob * Math.sin(2.3 * pol + ph) + 0.9 * Math.sin(3 * az + 1.7 * pol);
  const ridgeU = (pol, az) => 0.5 + 0.5 * Math.cos(ridgeQ(pol, az));
  const ridgeA = (pol) => sstep(0.35, 0.8, pol);
  const at = (pol, az, out) => {
    let m = 1;
    for (const L of lobes) {
      const cd = Math.cos(pol) * Math.cos(L[0]) + Math.sin(pol) * Math.sin(L[0]) * Math.cos(az - L[1]);
      m += L[2] * Math.exp(-((Math.acos(Math.max(-1, Math.min(1, cd))) / L[3]) ** 2));
    }
    const u = ridgeU(pol, az), ra = ridgeA(pol);
    m *= 1 + ra * (0.11 * Math.pow(u, 8) - 0.05 * (1 - u) * (1 - u));     // the ridges' crests, the folds between them
    m *= 1 + 0.03 * Math.sin(pol * 13 + 3 * az + ph2);                      // growth rings, uneven
    m *= 1 + 0.035 * Math.sin(5 * az + 3.1 * pol + gp[0]) * Math.sin(4 * pol - 2 * az + gp[1])   // gnarls
      + 0.02 * Math.sin(11 * az - 6 * pol + gp[2]) + 0.012 * Math.sin(17 * az + 9 * pol + gp[3]);
    let x = C[0] + RX * Math.sin(pol) * Math.cos(az) * m, y = C[1] + RY * Math.cos(pol) * m, z = C[2] + RZ * Math.sin(pol) * Math.sin(az) * m;
    // the foot spreads out into the floor (the knot's roots) and sinks under it: fused, no rim standing on the floor
    const foot = 1 - sstep(0, 0.14, y);
    x *= 1 + 0.3 * foot; z *= 1 + 0.3 * foot;
    if (y < -0.04) y = -0.04;
    out[0] = x; out[1] = y; out[2] = z;
    return out;
  };
  const p = [0, 0, 0], pa = [0, 0, 0], pb = [0, 0, 0], pc = [0, 0, 0], pd = [0, 0, 0];
  const normalAt = (pol, az, out) => {
    const e = 2e-3, pe = Math.max(e * 2, pol);
    at(pe + e, az, pa); at(pe - e, az, pb); at(pe, az + e, pc); at(pe, az - e, pd); at(pol, az, p);
    const tx = pc[0] - pd[0], ty = pc[1] - pd[1], tz = pc[2] - pd[2], sx = pa[0] - pb[0], sy = pa[1] - pb[1], sz = pa[2] - pb[2];
    let nx = ty * sz - tz * sy, ny = tz * sx - tx * sz, nz = tx * sy - ty * sx;
    const l = Math.hypot(nx, ny, nz) || 1;
    nx /= l; ny /= l; nz /= l;
    if (nx * (p[0] - C[0]) + ny * (p[1] - C[1]) + nz * (p[2] - C[2]) < 0) { nx = -nx; ny = -ny; nz = -nz; }
    out[0] = nx; out[1] = ny; out[2] = nz;
    return out;
  };
  // the knot: a grid over the top of the param (pol 0 .. POL, its last ring under the floor)
  const rings = 14, segs = 36, pos = [], nor = [], uv = [], idx = [], n = [0, 0, 0];
  for (let i = 0; i <= rings; i++) {
    const pol = POL * Math.pow(i / rings, 0.9);
    for (let j = 0; j <= segs; j++) {
      const az = j / segs * TAU;
      at(pol, az, p); normalAt(pol, az, n);
      pos.push(p[0], p[1], p[2]); nor.push(n[0], n[1], n[2]); uv.push(az * 0.45, pol * 0.4);
    }
  }
  for (let i = 0; i < rings; i++) for (let j = 0; j < segs; j++) { const a = i * (segs + 1) + j, b = a + segs + 1; idx.push(a, b, a + 1, a + 1, b, b + 1); }
  const knot = new THREE.BufferGeometry();
  knot.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  knot.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  knot.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  knot.setIndex(idx);
  // the seams: a thin strip along a few ridges' crests, each a stretch of a flank (a soft line across: uv.x) - where the
  // knot gives way; the crest's az found by a few fixed-point steps of ridgeQ = 2 PI c
  const crestAz = (c, pol) => { let az = (TAU * c - wob * Math.sin(2.3 * pol + ph)) / K; for (let k = 0; k < 6; k++) az = (TAU * c - wob * Math.sin(2.3 * pol + ph) - 0.9 * Math.sin(3 * az + 1.7 * pol)) / K; return az; };
  const sp = [], sn = [], su = [], si = [], crests = [], t0 = [0, 0, 0], t1 = [0, 0, 0];
  const pick = [];
  while (pick.length < 5) { const c = Math.floor(R() * K); if (!pick.includes(c)) pick.push(c); }
  // (each seam point laid on the knot's own faces as drawn - the nearest point of its triangles - so no seam stands off
  // the facets of a crest the grid cuts across)
  const tri = new THREE.Triangle(), vq = new THREE.Vector3(), cq = new THREE.Vector3(), bq = new THREE.Vector3();
  const onMesh = (pt) => {
    vq.set(pt[0], pt[1], pt[2]);
    let best = Infinity;
    for (let j = 0; j < idx.length; j += 3) {
      const a3 = idx[j] * 3, ex = pos[a3] - pt[0], ey = pos[a3 + 1] - pt[1], ez = pos[a3 + 2] - pt[2];
      if (ex * ex + ey * ey + ez * ez > 0.04) continue;                    // (a triangle far off: not the nearest)
      tri.a.set(pos[idx[j] * 3], pos[idx[j] * 3 + 1], pos[idx[j] * 3 + 2]); tri.b.set(pos[idx[j + 1] * 3], pos[idx[j + 1] * 3 + 1], pos[idx[j + 1] * 3 + 2]);
      tri.c.set(pos[idx[j + 2] * 3], pos[idx[j + 2] * 3 + 1], pos[idx[j + 2] * 3 + 2]);
      tri.closestPointToPoint(vq, cq);
      const d = cq.distanceToSquared(vq);
      if (d < best) { best = d; bq.copy(cq); }
    }
    if (best < Infinity) { pt[0] = bq.x; pt[1] = bq.y; pt[2] = bq.z; }
  };
  for (const c of pick) {
    const pols = [], p0 = 0.6 + R() * 0.4, p1 = Math.min(POL - 0.12, p0 + 0.3 + R() * 0.2);
    for (let s = 0; s <= 8; s++) pols.push(p0 + (p1 - p0) * s / 8);
    const base = sp.length / 3;
    let made = 0;
    for (const pol of pols) {
      const az = crestAz(c, pol);
      at(pol, az, t0); normalAt(pol, az, n);
      const pol2 = Math.min(POL, pol + 0.02), az2 = crestAz(c, pol2);
      at(pol2, az2, t1);
      onMesh(t0); onMesh(t1);
      let tx = t1[0] - t0[0], ty = t1[1] - t0[1], tz = t1[2] - t0[2];
      let bx = n[1] * tz - n[2] * ty, by = n[2] * tx - n[0] * tz, bz = n[0] * ty - n[1] * tx;
      const bl = Math.hypot(bx, by, bz) || 1, w = 0.011;
      bx = bx / bl * w; by = by / bl * w; bz = bz / bl * w;
      const ox = t0[0] + n[0] * 0.006, oy = Math.max(0.004, t0[1] + n[1] * 0.006), oz = t0[2] + n[2] * 0.006;
      sp.push(ox - bx, oy - by, oz - bz, ox + bx, oy + by, oz + bz);
      sn.push(n[0], n[1], n[2], n[0], n[1], n[2]); su.push(0, 0.5, 1, 0.5);
      crests.push([ox, oy, oz]);
      made++;
    }
    for (let k = 0; k + 1 < made; k++) { const a = base + k * 2; si.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  }
  const seams = new THREE.BufferGeometry();
  seams.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3));
  seams.setAttribute('normal', new THREE.Float32BufferAttribute(sn, 3));
  seams.setAttribute('uv', new THREE.Float32BufferAttribute(su, 2));
  seams.setIndex(si);
  // the crust: crystals on the knot's own faces (its upper half, along their normals, a little astray) and patches of them
  // grown out of the floor round it (three patches in their own directions, unevenly far: never a ring)
  const parts = [], m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), dir = new THREE.Vector3(), sc = new THREE.Vector3(), o = new THREE.Vector3();
  const unit = crystalGeo();
  const crystal = (x, y, z, dx, dy, dz, len, wd, sink) => {
    dir.set(dx, dy, dz).normalize();
    q.setFromUnitVectors(_up, dir);
    o.set(x - dir.x * len * sink, y - dir.y * len * sink, z - dir.z * len * sink);
    m4.compose(o, q, sc.set(wd, len, wd));
    parts.push(unit.clone().applyMatrix4(m4));
  };
  for (let c = 0; c < 4; c++) {                         // (in clumps: a crust grows where it took hold)
    const pc0 = 0.25 + R() * 0.8, ac0 = R() * TAU, nk = 5 + Math.floor(R() * 4);
    for (let k = 0; k < nk; k++) {
      const pol = Math.max(0.12, pc0 + (R() - 0.5) * 0.35), az = ac0 + (R() - 0.5) * 0.6;
      at(pol, az, t0); normalAt(pol, az, n);
      if (t0[1] < 0.03) continue;
      const len = 0.06 + R() * 0.1;
      crystal(t0[0], t0[1], t0[2], n[0] + (R() - 0.5) * 0.7, n[1] + (R() - 0.5) * 0.4, n[2] + (R() - 0.5) * 0.7, len, len * (0.3 + R() * 0.2), 0.25);
    }
  }
  const a0 = R() * TAU, ang = [a0, a0 + 1.7 + R() * 0.8, a0 + 3.5 + R() * 0.9];
  for (const a of ang) {
    const rr = 0.5 + R() * 0.2, cx = Math.cos(a) * rr, cz = C[2] + Math.sin(a) * rr, k = 5 + Math.floor(R() * 4);
    for (let i = 0; i < k; i++) {
      const x = cx + (R() - 0.5) * 0.2, z = cz + (R() - 0.5) * 0.2, len = 0.06 + R() * 0.13;
      crystal(x, 0, z, Math.cos(a) * 0.5 + (R() - 0.5) * 0.5, 1, Math.sin(a) * 0.5 + (R() - 0.5) * 0.5, len, len * (0.3 + R() * 0.22), 0.3);
    }
  }
  const crust = mergeX(parts.map(fixAttr));
  unit.dispose();
  // one size for all three: 1 across at the widest, the footprint's middle at the origin
  knot.computeBoundingBox();
  const bb = knot.boundingBox, wd = Math.max(bb.max.x - bb.min.x, bb.max.z - bb.min.z), mx = (bb.max.x + bb.min.x) / 2, mz = (bb.max.z + bb.min.z) / 2, k = 1 / wd;
  for (const g of [knot, seams, crust]) { g.translate(-mx, 0, -mz); g.scale(k, k, k); g.computeBoundingSphere(); }
  for (const c of crests) { c[0] = (c[0] - mx) * k; c[1] *= k; c[2] = (c[2] - mz) * k; }
  knot.computeBoundingBox();
  return { knot: fixAttr(knot), crust, seams: fixAttr(seams), h: knot.boundingBox.max.y, w: 1, crests };
}
// a plaque: a carved chitin plate 1.4 m wide, its face +z, with a raised rim
function plateGeo() {
  const W = 0.72, H = 0.2, D = 0.03, pts = [];
  const face = new THREE.BoxGeometry(W * 2, H * 2, D);
  const rim = [new THREE.BoxGeometry(W * 2 + 0.06, 0.03, D * 1.6).translate(0, H + 0.015, 0.006), new THREE.BoxGeometry(W * 2 + 0.06, 0.03, D * 1.6).translate(0, -H - 0.015, 0.006),
    new THREE.BoxGeometry(0.03, H * 2, D * 1.6).translate(W + 0.015, 0, 0.006), new THREE.BoxGeometry(0.03, H * 2, D * 1.6).translate(-W - 0.015, 0, 0.006),
    new THREE.BoxGeometry(0.05, 0.36, 0.05).translate(-W * 0.7, H + 0.2, -0.01), new THREE.BoxGeometry(0.05, 0.36, 0.05).translate(W * 0.7, H + 0.2, -0.01)];
  pts.push(face, ...rim);
  return mergeX(pts);
}
// every attribute a lit mesh's merge reads present (aT aW aK aR: 0 where a part has none)
const fixAttr = (g) => withAttr(withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', 0), 'aR', 0);
function hashStr(s) { let h = 0x811c9dc5; s = String(s); for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); } return h >>> 0; }

// ------------------------------------------------------------------------------------------------- the trachea graph
// The capsules' ways: the trachea runs' dense paths as one graph - its nodes every dense point, joined along each run and
// across where a run's end lies within 1.5 m of another run: to that run's nearest point, for EVERY such run (two
// branches that meet the Spine at one point join each other and the Spine both - the generator ends the Intake's and the
// Works' branches on the same point of the column). tripPath(net, from, to) -> a dense path between two stations (their
// run and metres along it) along the shortest way, or null.
export function graphOf(net) {
  if (net.graph) return net.graph;
  const runs = net.runs.filter((r) => r.type === 'trachea'), base = [], pts = [], rad = [];
  let n = 0;
  for (const r of runs) { base.push(n); for (let i = 0; i < r.D.n; i++) { pts.push(ptArr(r.D, i)); rad.push(radAt(r, r.D.cum[i])); } n += r.D.n; }
  const adj = Array.from({ length: n }, () => []);
  const link = (a, b) => { const w = Math.hypot(pts[a][0] - pts[b][0], pts[a][1] - pts[b][1], pts[a][2] - pts[b][2]); adj[a].push(b, w); adj[b].push(a, w); };
  runs.forEach((r, k) => { for (let i = 0; i + 1 < r.D.n; i++) link(base[k] + i, base[k] + i + 1); });
  runs.forEach((r, k) => {
    for (const e of [0, r.D.n - 1]) {
      const a = base[k] + e;
      runs.forEach((o, m) => {
        if (m === k) return;
        let best = -1, bd = 2.25;
        for (let i = 0; i < o.D.n; i++) { const b = base[m] + i, dx = pts[b][0] - pts[a][0], dy = pts[b][1] - pts[a][1], dz = pts[b][2] - pts[a][2], d = dx * dx + dy * dy + dz * dz; if (d < bd) { bd = d; best = b; } }
        if (best >= 0) link(a, best);
      });
    }
  });
  net.graph = { runs, base, pts, adj, n, rad: Float32Array.from(rad) };
  return net.graph;
}
export function tripPath(net, from, to) {
  const G = graphOf(net), stOf = (dev) => net.P.stations.find((s) => s.dev === dev);
  const A = typeof from === 'string' ? stOf(from) : from, B = typeof to === 'string' ? stOf(to) : to;
  if (!A || !B) return null;
  const ra = G.runs.findIndex((r) => r.id === A.run), rb = G.runs.findIndex((r) => r.id === B.run);
  if (ra < 0 || rb < 0) return null;
  const Da = G.runs[ra].D, Db = G.runs[rb].D, sa = Math.min(Da.len, Math.max(0, num(A.s, 0))), sb = Math.min(Db.len, Math.max(0, num(B.s, 0)));
  const way = wayOf(G, ra, sa, rb, sb);
  if (!way) return null;
  // the legs: along each run from a metre to a metre. A branch's end is joined to another run's nearest dense point: the
  // way goes to (or from) the nearest place on that run's line instead, so it never doubles back over half a sample
  const runOf = (v) => { let k = 0; while (k + 1 < G.base.length && G.base[k + 1] <= v) k++; return k; };
  const isEnd = (k, i) => i === 0 || i === G.runs[k].D.n - 1;
  const legs = [];
  let cur = { k: ra, a: sa, b: sa }, ci = -1;
  for (const v of way) {
    const k = runOf(v), D = G.runs[k].D, i = v - G.base[k];
    if (k === cur.k) { cur.b = D.cum[i]; ci = i; continue; }
    const C = G.runs[cur.k].D;
    let s = D.cum[i];
    if (isEnd(cur.k, ci)) s = nearLine(D, C.pts[ci * 3], C.pts[ci * 3 + 1], C.pts[ci * 3 + 2], Math.max(0, i - 2), Math.min(D.n - 1, i + 2))[1];
    else cur.b = nearLine(C, D.pts[i * 3], D.pts[i * 3 + 1], D.pts[i * 3 + 2], Math.max(0, ci - 2), Math.min(C.n - 1, ci + 2))[1];
    legs.push(cur);
    cur = { k, a: s, b: s }; ci = i;
  }
  cur.b = sb;
  legs.push(cur);
  // the path itself: the runs' dense points along the legs, their ends exact
  const P = [], rads = [], out = [], v = new THREE.Vector3();
  let len = 0;
  const put = (x, y, z, r) => {
    const n = P.length / 3, d = n ? Math.hypot(x - P[n * 3 - 3], y - P[n * 3 - 2], z - P[n * 3 - 1]) : 0;
    if (n && d < 1e-4) return;
    len += d; P.push(x, y, z); rads.push(r);
  };
  for (const g of legs) {
    if (Math.abs(g.b - g.a) < 1e-3 && legs.length > 1) continue;
    const run = G.runs[g.k], D = run.D, up = g.b >= g.a;
    pathAt(D, g.a, v); put(v.x, v.y, v.z, radAt(run, g.a));
    out.push({ run, a: g.a, b: g.b, m: len });
    if (up) { for (let i = 0; i < D.n; i++) if (D.cum[i] > g.a && D.cum[i] < g.b) put(D.pts[i * 3], D.pts[i * 3 + 1], D.pts[i * 3 + 2], radAt(run, D.cum[i])); }
    else for (let i = D.n - 1; i >= 0; i--) if (D.cum[i] < g.a && D.cum[i] > g.b) put(D.pts[i * 3], D.pts[i * 3 + 1], D.pts[i * 3 + 2], radAt(run, D.cum[i]));
    pathAt(D, g.b, v); put(v.x, v.y, v.z, radAt(run, g.b));
  }
  if (P.length < 6) {                                              // (from a place to itself, or no way along any run)
    if (!P.length) { pathAt(Db, sb, v); put(v.x, v.y, v.z, radAt(G.runs[rb], sb)); }
    if (!out.length) out.push({ run: G.runs[rb], a: sb, b: sb, m: 0 });
    put(P[0], P[1] + 0.01, P[2], rads[0]);
  }
  const n = P.length / 3, pts = Float32Array.from(P), cum = new Float32Array(n);
  for (let i = 1; i < n; i++) cum[i] = cum[i - 1] + Math.hypot(P[i * 3] - P[i * 3 - 3], P[i * 3 + 1] - P[i * 3 - 2], P[i * 3 + 2] - P[i * 3 - 1]);
  // (rad: the tube's radius at each point; legs: the runs it follows, from metre a to metre b, m its own metres where each begins)
  return { pts, cum, n, len: cum[n - 1], rad: Float32Array.from(rads), legs: out };
}
// the shortest way between two places on the graph's runs (run index, metre): its nodes in order, [] when the way is
// straight along one run between two of its points, or null (Dijkstra's search, the nodes waiting in a heap)
function wayOf(G, ra, sa, rb, sb) {
  const seg = (D, s) => { let i = 0; while (i < D.n - 2 && D.cum[i + 1] <= s) i++; return i; };
  const Da = G.runs[ra].D, Db = G.runs[rb].D, ia = seg(Da, sa), ib = seg(Db, sb), g0 = G.base[rb] + ib, g1 = g0 + 1;
  const dist = new Float64Array(G.n).fill(Infinity), prev = new Int32Array(G.n).fill(-1), done = new Uint8Array(G.n);
  const hv = [], hd = [];                                          // the heap: nodes and how far each is, the nearest first
  const push = (v, d) => {
    let i = hv.length;
    hv.push(v); hd.push(d);
    while (i > 0) { const u = (i - 1) >> 1; if (hd[u] <= d) break; hv[i] = hv[u]; hd[i] = hd[u]; i = u; }
    hv[i] = v; hd[i] = d;
  };
  const pop = () => {
    const top = hv[0], v = hv.pop(), d = hd.pop(), n = hv.length;
    if (n) {
      let i = 0;
      for (;;) { let c = 2 * i + 1; if (c >= n) break; if (c + 1 < n && hd[c + 1] < hd[c]) c++; if (hd[c] >= d) break; hv[i] = hv[c]; hd[i] = hd[c]; i = c; }
      hv[i] = v; hd[i] = d;
    }
    return top;
  };
  for (const i of [ia, ia + 1]) { const v = G.base[ra] + i, d = Math.abs(Da.cum[i] - sa); if (d < dist[v]) { dist[v] = d; push(v, d); } }
  const past = (v) => dist[v] + Math.abs((v === g0 ? Db.cum[ib] : Db.cum[ib + 1]) - sb);
  let best = ra === rb ? Math.abs(sa - sb) : Infinity, last = -1;  // (straight along the run, if it is one run)
  while (hv.length) {
    const u = pop();
    if (done[u]) continue;
    done[u] = 1;
    if (dist[u] >= best) break;
    if (u === g0 || u === g1) { const d = past(u); if (d < best - 1e-9) { best = d; last = u; } }
    const e = G.adj[u];
    for (let k = 0; k < e.length; k += 2) { const v = e[k], d = dist[u] + e[k + 1]; if (d < dist[v]) { dist[v] = d; prev[v] = u; push(v, d); } }
  }
  if (best === Infinity) return null;
  const way = [];
  for (let v = last; v >= 0; v = prev[v]) way.push(v);
  return way.reverse();
}
// the place on its run a trip has come to, s metres along it: {run: its id, s: its metre there} (on the way across a join:
// the nearer run's end of it)
function placeOn(path, s) {
  const L = path && path.legs;
  if (!L || !L.length) return null;
  let best = null, bd = Infinity;
  for (const g of L) {
    const l = Math.abs(g.b - g.a), u = Math.min(l, Math.max(0, s - g.m)), d = Math.abs(g.m + u - s);
    if (d < bd - 1e-9) { bd = d; best = { run: g.run.id, s: g.b >= g.a ? g.a + u : g.a - u }; }
  }
  return best;
}
// the tube's radius s metres along a run (a trachea's stretches each have their own, run.rads: [s0, s1, r, ...] as it was
// built), else the run's own
export function radAt(run, s) {
  const R = run && run.rads;
  if (R && R.length >= 3) { for (let i = 0; i + 2 < R.length; i += 3) if (s <= R[i + 1] + 1e-6) return R[i + 2]; return R[R.length - 1]; }
  return run && fin(run.r) ? run.r : TYPE.trachea.r;
}
// a path begun exactly at a point (a rerouted capsule's place now: it moves on from there, never jumping to a node)
function fromHere(path, p) {
  const d = Math.hypot(path.pts[0] - p.x, path.pts[1] - p.y, path.pts[2] - p.z);
  if (d < 1e-3) return path;
  const n = path.n + 1, pts = new Float32Array(n * 3), cum = new Float32Array(n), rad = new Float32Array(n);
  pts[0] = p.x; pts[1] = p.y; pts[2] = p.z; pts.set(path.pts, 3);
  for (let i = 1; i < n; i++) cum[i] = path.cum[i - 1] + d;
  if (path.rad) { rad.set(path.rad, 1); rad[0] = path.rad[0]; } else rad.fill(TRACH_MIN);
  return { pts, cum, n, len: cum[n - 1], rad, legs: (path.legs || []).map((g) => ({ run: g.run, a: g.a, b: g.b, m: g.m + d })) };
}

// ------------------------------------------------------------------------------------------------- the swallow's rings
// The tube along a trip, as the swell round its car needs it: a ring at every ring of the sheaths as they are drawn (each
// run's skin) and one half-way between two - so the swell's ribs stand where the tube's own do, and only their size
// changes as the car goes by - from SW_EXT m behind its start to SW_EXT m past its end, as far as the tube goes on there.
// was: a rerouted capsule's rings and place till now ({rows, s}): the tube behind it stays the one it came along.
// {a: ROW_N numbers a ring - 0 its metre on the trip (below 0 behind the start), 1-3 its middle, 4-6 an across (carried
// along without a twist), 7-9 its direction, 10 the skin's radius inside the wall, 11 its least radius where it is out,
// 12 its rib, 13 how far it can come out (0 at the tube's end .. 1); n; dk: the deck of the stretch that ends at each
// ring; leg: which leg each is on; lo, hi: the first ring's metre and the last's}
const ROW_N = 14;
export function swallowRows(net, path, was = null) {
  const V = [], leg = [];                                          // [s, x, y, z, wall's radius, rib] a ring, in trip order
  const add = (s, x, y, z, r, rib, g) => { V.push(s, x, y, z, r, rib); leg.push(g); };
  // a run's rings from metre a to metre b, metre a being m metres along the trip
  const along = (run, a, b, m, g) => {
    const K = skinFor(net, run), n = K.length / SKIN_N, up = b >= a, lo = Math.min(a, b), hi = Math.max(a, b), S = [lo];
    if (n < 2) return;
    const put = (s) => { if (s - S[S.length - 1] > SW_STEP && hi - s > SW_STEP) S.push(s); };       // (never nearer than SW_STEP: SW_ROWS hold them)
    for (let i = 0; i + 1 < n; i++) { const s0 = K[i * SKIN_N]; put(s0); put((s0 + K[i * SKIN_N + SKIN_N]) / 2); }
    if (hi - lo > 1e-3) S.push(hi);
    if (!up) S.reverse();
    let i = 0;
    for (const s of S) {
      while (i > 0 && K[i * SKIN_N] > s) i--;
      while (i < n - 2 && K[(i + 1) * SKIN_N] <= s) i++;
      const o = i * SKIN_N, p = o + SKIN_N, u = c01((s - K[o]) / Math.max(1e-6, K[p] - K[o])), mix = (k) => K[o + k] + (K[p + k] - K[o + k]) * u;
      const last = V.length - 6, x = mix(1), y = mix(2), z = mix(3), at = m + Math.abs(s - a);
      if (last >= 0 && leg[leg.length - 1] === g && Math.abs(at - V[last]) < 1e-3) continue;      // (the ring two stretches share)
      add(at, x, y, z, mix(4), Math.pow(mix(5), 1.6), g);
    }
  };
  const L = path.legs && path.legs.length ? path.legs : [], first = L[0];
  if (!first) return null;
  const from = (g) => { let q = first; for (const x of L) if (Math.abs(x.b - x.a) > 1e-3) { q = x; if (g > 0) return x; } return q; };   // (the first leg of any length, or the last)
  const a0 = from(1), b0 = from(-1);
  // behind the start: the way a rerouted capsule came (or, turned back, the way it was going); else the run going on there
  if (was && was.rows && was.rows.n > 1) {
    const R = was.rows, A = R.a, D = a0.run.D, sg = a0.b >= a0.a ? 1 : -1;
    let k = 0;
    while (k < R.n - 1 && A[k * ROW_N] < was.s) k++;
    pathAt(D, a0.a + sg * 0.1, _v0); pathAt(D, a0.a - sg * 0.1, _v1);
    const o = k * ROW_N, on = (_v0.x - _v1.x) * A[o + 7] + (_v0.y - _v1.y) * A[o + 8] + (_v0.z - _v1.z) * A[o + 9] >= 0;
    let id = -1, was0 = NaN;                                       // (its stretches' own numbers: below 0, the new legs' from 0)
    const put = (j) => {
      const q = j * ROW_N, d = Math.abs(A[q] - was.s);
      if (d <= 0.02 || d > SW_EXT) return;
      if (R.leg[j] !== was0) { was0 = R.leg[j]; id--; }
      add(-d, A[q + 1], A[q + 2], A[q + 3], A[q + 10] / SW_HID, A[q + 12] / SW_RIB, id);
    };
    if (on) { for (let j = 0; j < R.n; j++) if (A[j * ROW_N] < was.s) put(j); } else for (let j = R.n - 1; j >= 0; j--) if (A[j * ROW_N] > was.s) put(j);
  } else {
    const back = a0.b >= a0.a ? -1 : 1, far = Math.min(a0.run.D.len, Math.max(0, a0.a + back * SW_EXT));
    if (Math.abs(far - a0.a) > 0.05) along(a0.run, far, a0.a, a0.m - Math.abs(far - a0.a), L.indexOf(a0));
  }
  L.forEach((g, k) => {
    if (Math.abs(g.b - g.a) < 1e-3 && L.length > 1) return;
    along(g.run, g.a, g.b, g.m, k);
  });
  { const on = b0.b >= b0.a ? 1 : -1, far = Math.min(b0.run.D.len, Math.max(0, b0.b + on * SW_EXT));
    if (Math.abs(far - b0.b) > 0.05) along(b0.run, b0.b, far, b0.m + Math.abs(b0.b - b0.a), L.indexOf(b0)); }
  const n = leg.length;
  if (n < 3) return null;
  // the rings' directions (each across its own tube: at a join the two runs' rings stand one across each), an across
  // carried along them by the least turn, what the skin measures there
  const a = new Float32Array(n * ROW_N), dk = new Int8Array(n), lo = V[0], hi = V[n * 6 - 6];
  const T = new THREE.Vector3(), T0 = new THREE.Vector3(), N = new THREE.Vector3(), X = new THREE.Vector3();
  for (let i = 0; i < n; i++) {
    const o = i * 6, q = i * ROW_N, p = i > 0 && leg[i - 1] === leg[i] ? o - 6 : o, f = i < n - 1 && leg[i + 1] === leg[i] ? o + 6 : o;
    T.set(V[f + 1] - V[p + 1], V[f + 2] - V[p + 2], V[f + 3] - V[p + 3]);
    if (T.lengthSq() < 1e-10) { if (i) T.copy(T0); else T.set(0, 1, 0); }
    T.normalize();
    if (!i) { N.set(0, 1, 0).addScaledVector(T, -T.y); if (N.lengthSq() < 0.05) N.set(1, 0, 0).addScaledVector(T, -T.x); }
    else {
      const c = T0.dot(T);
      if (c > -0.999) { X.crossVectors(T0, T); const k = X.dot(N) / (1 + c); N.set(N.x * c + X.y * N.z - X.z * N.y + X.x * k, N.y * c + X.z * N.x - X.x * N.z + X.y * k, N.z * c + X.x * N.y - X.y * N.x + X.z * k); }
      N.addScaledVector(T, -N.dot(T));
    }
    N.normalize();
    T0.copy(T);
    a[q] = V[o]; a[q + 1] = V[o + 1]; a[q + 2] = V[o + 2]; a[q + 3] = V[o + 3];
    a[q + 4] = N.x; a[q + 5] = N.y; a[q + 6] = N.z; a[q + 7] = T.x; a[q + 8] = T.y; a[q + 9] = T.z;
    a[q + 10] = V[o + 4] * SW_HID; a[q + 11] = V[o + 4] * SW_OUT; a[q + 12] = V[o + 5] * SW_RIB;
    a[q + 13] = sstep(0, 0.6, V[o] - lo) * sstep(0, 0.6, hi - V[o]);
    const d = deckAtY(net.P, i ? (V[o + 2] + V[o - 4]) / 2 : V[o + 2]);
    dk[i] = d < 0 ? 0 : d;
  }
  return { a, n, dk, leg: Int32Array.from(leg), lo, hi };
}
// a trachea run's skin (skinOf's), or one made of its dense path and its stretches' radii where no sheath was drawn
function skinFor(net, run) {
  if (run.skin && run.skin.length >= SKIN_N * 2) return run.skin;
  const n = Math.max(2, Math.round(run.D.len * 6) + 1), K = new Float32Array(n * SKIN_N), v = new THREE.Vector3();
  for (let i = 0; i < n; i++) { const s = run.D.len * i / (n - 1), o = i * SKIN_N; pathAt(run.D, s, v); K[o] = s; K[o + 1] = v.x; K[o + 2] = v.y; K[o + 3] = v.z; K[o + 4] = radAt(run, s) * 0.95; K[o + 5] = i % 2 ? 0 : 1; }
  run.skin = K;
  return K;
}
// ------------------------------------------------------------------------------------------------- what grips the tube
// The collars, the clamps and the tendons round a trachea, the knots of bone where it meets another run and the flares at
// its ends hold its wall. As a car goes by they open with it - each of their points moved out from the tube's middle as far
// as the wall gives at its place, less the farther it stands off it - and close again behind it, to the bit where they
// were - their normals turned as their surface is: lit as they stand. They stay what they are, parts of the deck's merged
// meshes: only their own vertices there are written, and sent to the card, while a car is near.
// a part of the network marked as gripping a trachea (its own run's id; a knot, which holds every tube it stands on: null)
function gripping(g, run, meet) { if (run.type === 'trachea' || (meet && meet.type === 'trachea')) g.userData.grip = meet ? null : run.id; return g; }
// (an attribute's ranges let go one by one: the list keeps its room, so a frame that fills it again makes nothing)
function dropRanges() { const r = this.updateRanges; while (r.length) r.pop(); }
// The grips along a trip, measured on its rings (R, swallowRows'): [{G: the grip, m0, m1: the metres of the trip it holds,
// w: 7 numbers a point - its metre on the trip, its way out from the tube's middle there, how much of the wall's giving it
// takes (1 at the wall, 0 from GRIP m off it: a clamp's brace gives less up in the rock, a flare's roots not at all), how
// much less a metre farther out, how far out it is}]
const GRIP_N = 7;
function gripsOf(net, path, R) {
  const out = [], a = R.a, n = R.n, K = ROW_N, on = new Set(path.legs.map((g) => g.run.id));
  // the ring whose middle is nearest a point, of those from i0 to i1: every fourth looked at, then all round the best
  let e0 = 0;
  const ringAt = (x, y, z, i0, i1) => {
    let q = i0;
    e0 = Infinity;
    for (let j = i0; j <= i1; j += 4) { const p = j * K, e = (x - a[p + 1]) ** 2 + (y - a[p + 2]) ** 2 + (z - a[p + 3]) ** 2; if (e < e0) { e0 = e; q = j; } }
    for (let j = Math.max(i0, q - 3), j1 = Math.min(i1, q + 3); j <= j1; j++) { const p = j * K, e = (x - a[p + 1]) ** 2 + (y - a[p + 2]) ** 2 + (z - a[p + 3]) ** 2; if (e < e0) { e0 = e; q = j; } }
    return q;
  };
  for (const G of net.grips) {
    if (G.run !== null && !on.has(G.run)) continue;
    const c = G.mid, q = ringAt(c.x, c.y, c.z, 0, n - 1);
    if (Math.sqrt(e0) > G.r + SW_MAX + SW_RIB) continue;           // (no swell of this trip's comes to it)
    if (G.base === null) { const at = G.at * 3, to = at + G.n * 3; G.base = G.pos.array.slice(at, to); G.nor0 = G.nor.array.slice(at, to); G.v = new Float32Array(G.n * 3); G.t = new Float32Array(G.n * 3); }
    let i0 = q, i1 = q, m0 = Infinity, m1 = -Infinity;
    while (i0 > 0 && a[q * K] - a[i0 * K] < G.r + 1) i0--;
    while (i1 < n - 1 && a[i1 * K] - a[q * K] < G.r + 1) i1++;
    const b = G.base, w = new Float32Array(G.n * GRIP_N);
    for (let v = 0; v < G.n; v++) {
      const x = b[v * 3], y = b[v * 3 + 1], z = b[v * 3 + 2], j = ringAt(x, y, z, i0, i1), p = j * K, o = v * GRIP_N;
      // (between that ring and the next on its side)
      const al = (x - a[p + 1]) * a[p + 7] + (y - a[p + 2]) * a[p + 8] + (z - a[p + 3]) * a[p + 9], f = al > 0 && j < n - 1 ? p + K : al < 0 && j > 0 ? p - K : p;
      const ex = a[f + 1] - a[p + 1], ey = a[f + 2] - a[p + 2], ez = a[f + 3] - a[p + 3], l2 = ex * ex + ey * ey + ez * ez;
      const u = l2 > 1e-10 ? c01(((x - a[p + 1]) * ex + (y - a[p + 2]) * ey + (z - a[p + 3]) * ez) / l2) : 0;
      const dx = x - a[p + 1] - ex * u, dy = y - a[p + 2] - ey * u, dz = z - a[p + 3] - ez * u, l = Math.hypot(dx, dy, dz), il = l > 1e-6 ? 1 / l : 0;
      w[o] = a[p] + (a[f] - a[p]) * u; w[o + 1] = dx * il; w[o + 2] = dy * il; w[o + 3] = dz * il;
      const off = c01((l - (a[p + 10] + (a[f + 10] - a[p + 10]) * u) / SW_HID) / GRIP);
      w[o + 4] = 1 - off * off * (3 - 2 * off); w[o + 5] = -6 * off * (1 - off) / GRIP; w[o + 6] = Math.max(0.05, l);
      m0 = Math.min(m0, w[o]); m1 = Math.max(m1, w[o]);
    }
    out.push({ G, m0, m1, w });
  }
  return out;
}

// the skin's columns round a ring (cosine, sine), and its triangles: a grid of rings each joined to the next (a strip's two
// ends are drawn in to a point, so what joins one strip to another has no size)
const SW_U = 5.2 / SW_SEG;          // (metres of the cartilage's painting a column: a whole number of its tiles round the skin)
const KEEP = () => {};
const SW_COS = Float32Array.from({ length: SW_SEG + 1 }, (_, j) => Math.cos((j % SW_SEG) / SW_SEG * TAU)), SW_SIN = Float32Array.from({ length: SW_SEG + 1 }, (_, j) => Math.sin((j % SW_SEG) / SW_SEG * TAU));
let SW_IDX = null;
function swellIndex() {
  if (SW_IDX) return SW_IDX;
  const rings = CAPS * SW_ROWS, nc = SW_SEG + 1, out = new Uint16Array((rings - 1) * SW_SEG * 6);
  for (let r = 0, k = 0; r + 1 < rings; r++) for (let j = 0; j < SW_SEG; j++) { const v = r * nc + j, w = v + nc; out[k++] = v; out[k++] = v + 1; out[k++] = w; out[k++] = w; out[k++] = v + 1; out[k++] = w + 1; }
  SW_IDX = out;
  return out;
}

// ------------------------------------------------------------------------------------------------- the hub part
// (the distance across the land from a point to a plan's extent [x0, z0, x1, z1], its cells inclusive; nothing made)
function extDist(e, x, z) {
  const dx = x < e[0] ? e[0] - x : x > e[2] + 1 ? x - e[2] - 1 : 0, dz = z < e[1] ? e[1] - z : z > e[3] + 1 ? z - e[3] - 1 : 0;
  return Math.sqrt(dx * dx + dz * dz);
}

export class Conduits {
  constructor(game, hub, opts = {}) {
    this.game = game;
    this.hub = hub;
    const D = hub && hub.devices;
    this.U = opts.uniforms || (D && D.U) || makeUniforms();
    this.m = opts.materials || (D && D.S && D.S.m) || makeMaterials(this.U, deviceTextures());
    this.group = new THREE.Group();
    this.group.name = 'hollow-conduits';
    if (game && game.scene) game.scene.add(this.group);
    this.nets = new Map();             // hive id -> HiveNet (made when near)
    this.levels = new Map();           // hive id -> the last levels values {pw: [..3], tq, sap, water, pneuma, haem, gel, serum, resin}
    this.time = 0;
    this._errs = new Set();
    this.caps = [];                    // capsules in transit
    this.capMesh = null;
    this.walkers = new Map();          // nid -> walker
    this.walkCrowd = null;
    this.moves = new Map();            // hive id -> the last moves message's list (with the browser time it came)
    this.inTransit = new Set();        // nids riding a capsule now
    this.live = { box: [0, 0, 0, 0], y: [0, 0, 0, 0], on: 0, breath: 0, beat: 0, pw: [1, 1, 1], pwCam: 1, hive: null };
    this._anchor = null;
    this._prevBeat = 0.5; this._prevBeat = 0; this._fire = false;   // (a double slot from the start)
    this._tq = this.m.vein && this.m.vein.uniforms && this.m.vein.uniforms.uTq ? this.m.vein.uniforms.uTq.value : null;
    this._tq0 = this._tq ? this._tq.map((v) => v.z) : null;
    this._activity = [0, 0, 0, 0]; this._actT = 0;
    this._camL = [0.3, 0.6]; this._camLT = 0; this._capLL = new THREE.Vector3(0.3, 0.6, 1); this._swR = new Float64Array(SW_ROWS); this._swD = new Float64Array(SW_ROWS); this._swS = new Float64Array(SW_ROWS); this._at = new Float64Array(1); this._pose = new Float64Array(13); this._ri = new Int32Array(2); this._dt = 0; this._now = 0; this._clkT = NaN; this._clkAt = NaN; this._clk0 = 0;   // (the world's light at the camera, read 4 times a second)
    this._live1 = new Set();           // (the walkers seen this frame: kept, cleared each frame)
    this._mats = {};                   // its own matte materials (matte(name)), disposed with it
    try { budShape(); } catch (e) { this._fail('bud shape', e); }   // (the buds' shape, once a page: made here, not in a frame)
  }

  _fail(where, e) {
    const k = where + ':' + (e && e.message);
    if (this._errs.has(k) || this._errs.size > 40) return;
    this._errs.add(k);
    if (typeof console !== 'undefined') console.warn('hollow conduits ' + where + ':', e);
  }
  get errors() { return [...this._errs]; }

  // ---------------------------------------------------------------------------------------------- meshes (the hub's way)
  mesh(geo, mat, dv, parent, name) {
    const m = new THREE.Mesh(geo, mat);
    m.userData.dv = dv; m.onBeforeRender = APPLY; m.name = name || '';
    m.matrixAutoUpdate = false; m.updateMatrix();
    if (parent) parent.add(m);
    return m;
  }
  inst(geo, mat, dv, n, parent, colors) {
    const m = new THREE.InstancedMesh(geo, mat, Math.max(1, n));
    m.userData.dv = dv; m.onBeforeRender = APPLY; m.frustumCulled = false;
    m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    m.instanceMatrix.array.fill(0);
    if (colors) { m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(Math.max(1, n) * 3), 3); m.instanceColor.setUsage(THREE.DynamicDrawUsage); }
    if (parent) parent.add(m);
    return m;
  }
  // a lit material of the hall's look made matte (the lit program with its own fixed values: no new program) - the buds'
  // knot (chitin without its oily sheen) and the trachea's swell round a car in transit (cartilage without its pearl):
  // what the coordinator's rulings ask of both, matte and never lit from inside
  matte(name) {
    const have = this._mats[name];
    if (have) return have;
    // (the knot: the lit program's bone branch - matte by nature, stained in its pits, a sheen only on worn ridges - on a
    // horn-dark chitin's colour; the swell: cartilage without its pearl, nothing seen through it)
    const row = LIT[name === 'knot' ? 'bone' : 'cart'];
    const base = name === 'knot' ? [0.2, 0.16, 0.12] : row[1];
    const surf = name === 'knot' ? new THREE.Vector4(0.015, 0.88, 1.0, 0) : new THREE.Vector4(0.02, 0.8, 0.8, 0.12);
    const m = shaderMaterial(this.U, LIT_FRAG, { uLL: new THREE.Vector3(1, 0, 1), uGlowC: rawCol(0.36, 1, 0.54), uGlowI: 0, uFloorY: -1e4 }, { family: 'lit', side: THREE.DoubleSide, fixed: {
      uBase: { value: rawCol(...base) }, uPat: { value: row[0] }, uRib: { value: row[2] }, uGloss: { value: 0.1 }, uLayer: { value: row[4] },
      uTexS: { value: row[5] }, uTexK: { value: Math.min(0.7, row[6] + 0.15) }, uBump: { value: row[7] * 1.6 }, uWrap: { value: name === 'knot' ? 0 : row[8] * 0.5 }, uIri: { value: 0 },
      uSurf: { value: surf } } });
    m.name = 'hollow-matte-' + name;
    this._mats[name] = m;
    return m;
  }
  // a block id is a device's anchor (hdev_*): a bud whose cell holds one is gone
  isAnchor(id) {
    if (!this._anchor) {
      const reg = (this.game && this.game.reg && this.game.reg.blocks) || [];
      this._anchor = new Uint8Array(Math.max(1, reg.length));
      reg.forEach((b, i) => { if (b && typeof b.name === 'string' && b.name.startsWith('hdev_')) this._anchor[i] = 1; });
    }
    return id > 0 && id < this._anchor.length && this._anchor[id] === 1;
  }

  // ---------------------------------------------------------------------------------------------- messages
  onMsg(m) {
    if (!m || typeof m !== 'object') return;
    if (m.kind === 'plan') this.onPlan(m);
    else if (m.kind === 'levels') this.onLevels(m);
    else if (m.kind === 'bud') this.onBud(m);
    else if (m.kind === 'moves') this.onMoves(m);
  }
  // a plan (decks.js read it first): a hive's network made again when near
  onPlan(m) {
    const D = this.hub && this.hub.decks, P = D && D.plan ? D.plan(m.hive) : null;
    const old = this.nets.get(String(m.hive));
    if (old && (!P || old.P !== P)) { old.dispose(); this.nets.delete(String(m.hive)); }
  }
  // the hive-wide levels (P-2): kept per hive, each 0..1 (junk: left as it was)
  onLevels(m) {
    const id = typeof m.hive === 'string' || typeof m.hive === 'number' ? String(m.hive) : null;
    if (!id) return;
    const L = this.levels.get(id) || { pw: new Float64Array([1, 1, 1]), tq: 0, sap: 0, water: 0, pneuma: 0, haem: 0, gel: 0, serum: 0, resin: 0, known: {},
      st: new Float64Array(STOCKS.length), kn: new Uint8Array(STOCKS.length), bead: new Float64Array(CONDUIT_TYPES.length).fill(1) };
    if (Array.isArray(m.pw)) for (let i = 0; i < 3; i++) if (fin(m.pw[i])) L.pw[i] = c01(m.pw[i]);
    for (let i = 0; i < STOCKS.length; i++) { const k = STOCKS[i]; if (fin(m[k])) { L[k] = c01(m[k]); L.known[k] = 1; L.st[i] = L[k]; L.kn[i] = 1; } }
    // how much each vein type's line runs (its beads' strength): its stock, or the decks' power (heat and power lines)
    for (let k = 0; k < CONDUIT_TYPES.length; k++) {
      const by = BEADS_BY[CONDUIT_TYPES[k]];
      L.bead[k] = !by ? 1 : by === 'pw' ? (L.pw[0] + L.pw[1] + L.pw[2]) / 3 : (L.known[by] ? L[by] : 1);
    }
    this.levels.set(id, L);
  }
  // a growth's progress in a slot (P-1: every 0.05 step)
  onBud(m) {
    const net = this.nets.get(String(m.hive));
    const id = typeof m.id === 'string' ? m.id : null;
    if (!id || !fin(m.gr)) return;
    const D = this.hub && this.hub.decks, P = D && D.plan ? D.plan(m.hive) : null;
    if (P) { const b = P.buds.find((x) => x.id === id); if (b) b.gr = c01(m.gr); }      // (kept with the plan: a net made later starts there)
    if (net && net.built) net.setBud(id, m.gr);
  }
  // the pending moves on the player's deck (WP-17's background.moves_msg): each woman's legs, kept with the time it came
  onMoves(m) {
    const id = m.hive !== undefined && m.hive !== null ? String(m.hive) : null;
    if (!id) return;
    const list = [];
    for (const e of (Array.isArray(m.list) ? m.list : []).slice(0, 64)) {
      if (!e || (typeof e.nid !== 'string' && typeof e.nid !== 'number')) continue;
      const legs = [];
      for (const lg of (Array.isArray(e.legs) ? e.legs : []).slice(0, 16)) {
        if (!lg || !Array.isArray(lg.from) || !Array.isArray(lg.to) || !fin(lg.t0) || !fin(lg.t1) || lg.t1 < lg.t0) continue;
        const a = lg.from.slice(0, 3).map(Number), b = lg.to.slice(0, 3).map(Number);
        if (!a.every(fin) || !b.every(fin)) continue;
        legs.push({ a, b, t0: lg.t0, t1: lg.t1, deck: fin(lg.deck) ? lg.deck : -1 });
      }
      if (legs.length) list.push({ nid: String(e.nid), lk: typeof e.lk === 'string' ? e.lk : null, legs });
    }
    this.moves.set(id, { hive: id, list, at: this.time });
  }

  // ---------------------------------------------------------------------------------------------- effects
  onFx(m) {
    if (!m || typeof m.kind !== 'string') return;
    if (m.kind === 'hollow_capsule') this._capsule(m);
  }
  // a capsule's trip (integration 3.5 hollow_capsule {id, from, to, dur, cargo, nid}): on the way between the stations
  // along the trachea runs over dur (4..25) seconds; a trip of the same id again moves it (a reroute: from null - from
  // where it is now)
  _capsule(m) {
    const dur = typeof m.dur === 'number' ? m.dur : typeof m.dur === 'string' && m.dur.trim() ? Number(m.dur) : NaN;
    if (!fin(dur)) return;
    const id = m.id !== undefined && m.id !== null ? String(m.id) : (m.nid !== undefined && m.nid !== null ? 'nid:' + m.nid : null);
    if (!id || typeof m.to !== 'string') return;
    let net = null;
    for (const n of this.nets.values()) if (n.built && n.P.stations.some((s) => s.dev === m.to)) { net = n; break; }
    if (!net) return;
    const old = this.caps.find((c) => c.id === id);
    let path = null, was = null;
    if ((m.from === null || m.from === undefined) && old) {
      // a reroute: from the capsule's place now - its run and metre there - to the new station
      const here = _v3, st = net.P.stations.find((s) => s.dev === m.to), s0 = capPos(old, this.time, here), at = placeOn(old.path, s0);
      if (st) path = (at && tripPath(net, at, st)) || this._fromNear(net, here, st);
      if (path) { path = fromHere(path, here); was = { rows: old.rows, s: s0 }; }
    } else if (typeof m.from === 'string') path = tripPath(net, m.from, m.to);
    if (!path) return;
    const c = old || { id, net, amp: 0.5, r: 0 };
    if (!old) c.amp = 0;                                           // (made 0.5 first: a double slot; the swell grows from nothing)
    c.path = path; c.t0 = this.time; c.dur = Math.min(TRIP_MAX, Math.max(TRIP_MIN, dur)); c.cargo = typeof m.cargo === 'string' ? m.cargo : 'goods';
    c.nid = m.nid !== undefined && m.nid !== null ? String(m.nid) : null; c.net = net; c.i = 0;
    c.rows = null; c.grips = null; c.give = null; c.r = 0;
    try {
      c.rows = swallowRows(net, path, was);
      if (c.rows) c.give = new Float32Array(Math.ceil((c.rows.hi - c.rows.lo) / SW_GRID) + 2).fill(NaN);    // (_giving's places, not worked out yet)
      if (c.rows) c.grips = gripsOf(net, path, c.rows);
      if (!this.capMesh) this._capMake();
      if (c.rows) for (const d of new Set(c.rows.dk)) if (!net.swell[d]) net.swell[d] = this._swellMesh(net, d);     // (made here, not in a frame)
    } catch (e) { this._fail('swallow', e); }                      // (no rings: nothing drawn of it, the trip goes on)
    if (!old) {
      if (this.caps.length >= CAPS) { const o = this.caps.shift(); if (o.nid) this.inTransit.delete(o.nid); }
      this.caps.push(c);
    }
    if (c.nid) this.inTransit.add(c.nid);
  }

  // (a reroute whose run the hive's newer plan has not got: on from the nearest point of what it has)
  _fromNear(net, here, st) {
    const G = graphOf(net);
    let best = -1, bd = Infinity;
    for (let i = 0; i < G.n; i++) { const p = G.pts[i], d = (p[0] - here.x) ** 2 + (p[1] - here.y) ** 2 + (p[2] - here.z) ** 2; if (d < bd) { bd = d; best = i; } }
    if (best < 0) return null;
    let ri = 0;
    while (ri + 1 < G.runs.length && G.base[ri + 1] <= best) ri++;
    return tripPath(net, { run: G.runs[ri].id, s: G.runs[ri].D.cum[best - G.base[ri]] }, st);
  }

  // ---------------------------------------------------------------------------------------------- the frame
  update(dt, camera) {
    const d0 = Math.min(0.1, Math.max(0, fin(dt) ? dt : 0));
    this.time += d0;
    const cam = camera && camera.position ? camera : (this.game && this.game.camera);
    const p = cam && cam.position;
    if (!p) return;
    const sig = this.hub && this.hub.devices && this.hub.devices.sig, b0 = sig && fin(sig.beat) ? sig.beat : 0;
    const beat = Math.max(0, Math.min(1, b0));
    this._fire = beat > 0.6 && this._prevBeat <= 0.6;          // (the Heart's beat rising: a front out along the veins)
    this._prevBeat = beat;
    this._camLT -= d0;
    this._dt = d0;                                             // (the parts read the step here: a number handed to a call is boxed)
    try { this._nets(p); } catch (e) { this._fail('nets', e); }
    try { this._live(p); } catch (e) { this._fail('living hall', e); }
    try { this._beads(); } catch (e) { this._fail('beads', e); }
    for (const net of this.nets.values()) {
      if (!net.built) continue;
      try { this._show(net, p); } catch (e) { this._fail('show', e); }
      try { net._budsFrame(); } catch (e) { this._fail('buds', e); }
      try { this._tanks(net); } catch (e) { this._fail('tanks', e); }
      try { this._sparks(net); } catch (e) { this._fail('sparks', e); }
      try { this._shafts(net); } catch (e) { this._fail('shafts', e); }
    }
    try { this._caps(); } catch (e) { this._fail('capsules', e); }
    try { this._walk(p); } catch (e) { this._fail('moves', e); }
  }

  // every planned hive near: its network made (a few milliseconds a frame), kept while near, let go when far
  _nets(p) {
    const dt = this._dt;
    const D = this.hub && this.hub.decks;
    if (!D || !D.list) return;
    let budget = BUILD_MS;
    for (const P of D.list) {
      const dist = extDist(P.ext, p.x, p.z);
      let net = this.nets.get(P.id);
      if (net && net.P !== P) { net.dispose(); this.nets.delete(P.id); net = null; }
      if (!net && dist <= NEAR_R) { net = new HiveNet(this, P); this.nets.set(P.id, net); }
      if (!net) continue;
      if (dist > FREE_R) { net.far += dt; if (net.far > FREE_T) { net.dispose(); this.nets.delete(P.id); continue; } } else net.far = 0;
      if (net.step && budget > 0) {
        const t0 = now();
        try { while (net.step && now() - t0 < budget) { if (net.step.next().done) net.step = null; } }
        catch (e) { this._fail('build ' + P.id, e); net.step = null; net.err = e; }
        budget -= now() - t0;
      }
    }
    for (const net of this.nets.values()) if (!D.plans.has(net.P.id)) { net.dispose(); this.nets.delete(net.P.id); }
  }
  // build every network near now, whatever it costs (tests, the tour)
  buildNow() {
    const D = this.hub && this.hub.decks;
    if (D && D.list) for (const P of D.list) if (!this.nets.has(P.id)) this.nets.set(P.id, new HiveNet(this, P));
    for (const net of this.nets.values()) while (net.step) { if (net.step.next().done) net.step = null; }
  }

  // a network's decks shown as the camera sees them (decks.js: seenIn), the light they stand in, the power, the breath and
  // the beat's front
  _show(net, p) {
    const dt = this._dt;
    const D = this.hub.decks, P = net.P, L = this.levels.get(P.id), sig = this.hub.devices && this.hub.devices.sig;
    const breath = sig ? c01(sig.breath) : 0;
    // a beat (the Heart's, rising past 0.6): a new front out along the veins (the one still running fades first)
    const fire = this._fire === true;
    for (let d = 0; d < 4; d++) {
      const G = net.deckG[d], on = !D || D.seenIn(P, d);
      if (G.visible !== on) G.visible = on;
      const lit = net.litDv[d];
      if (lit) {
        const pw = d >= 1 && L ? L.pw[d - 1] : 1;
        lit.uLL.z = toward(lit.uLL.z, pw, 0.02);
        if (D && D.cur === P && D.deck === d && this.game.world && this.game.world.lightAt) {
          if (this._camLT <= 0) { const W = this.game.world.lightAt(p.x, p.y, p.z); this._camL[0] = c01(W[0] / 15); this._camL[1] = c01(W[1] / 15); this._camLT = 0.25; }
          lit.uLL.x = toward(lit.uLL.x, this._camL[0], 0.02); lit.uLL.y = toward(lit.uLL.y, this._camL[1], 0.02);
        }
      }
      const dv = net.coreDv[d];
      if (!dv) continue;
      const pw = d >= 1 && L ? L.pw[d - 1] : 1;
      const want = (0.25 + 0.75 * sstep(0.05, 0.6, pw)) * (0.9 + 0.1 * breath) * 0.8;
      dv.uI = toward(dv.uI, on ? want : 0, 0.05);
      const F = net.front[d];
      if (fire) F.next = true;
      if (F.next) { F.k = toward(F.k, 0, 0.2); if (F.k === 0) { F.next = false; F.s = 0; F.want = 1; } }
      else if (F.s > -1e2) { F.s += FRONT_V * dt; F.k = toward(F.k, F.want, 0.2); if (F.s > 120) { F.want = 0; if (F.k === 0) F.s = -1e3; } }
      dv.uFront = F.s; dv.uInner = F.k;
      // a machine's wave: out from its place to the deck's farthest corner, then gone; a new one lets the last fade
      const W = net.wave[d], N = W.next;
      if (N) {
        W.k = toward(W.k, 0, 0.2);
        if (W.k === 0) { W.next = null; W.at.set(N.x, N.y, N.z, 0); W.v = N.v; W.a = N.k; W.far = N.far; }
      } else if (W.at.w >= 0) {
        W.at.w += W.v * dt;
        W.k = toward(W.k, W.at.w < W.far ? W.a : 0, 0.2);
        if (W.k === 0 && W.at.w >= W.far) W.at.w = -1e3;
      }
      dv.uWaveI = W.k;
    }
  }
  // a wave of light through a deck's conduits from a point of the world: every vein of the deck lights where the wave is
  // as it passes, `speed` m/s out from there, k its strength (0..1). For a kind whose machine sends something into its deck
  // - a phrase, a stutter, a beat: once, when it comes to the wall. deck: 1..3 (0 the surface's; null: the one the point is
  // on). One runs a deck; a new one waits the few frames the last takes to fade. Whether a network is there to carry it
  wave(deck, x, y, z, speed = WAVE_V, k = 1) {
    if (!fin(x) || !fin(y) || !fin(z)) return false;
    let net = null;
    for (const n of this.nets.values()) if (n.built && extDist(n.P.ext, x, z) <= 2) net = n;
    if (!net) return false;
    const d = fin(deck) ? Math.max(0, Math.min(3, deck | 0)) : Math.max(0, Math.min(3, deckAtY(net.P, y) | 0)), e = net.P.ext;
    if (!net.coreDv[d]) return false;
    const far = Math.hypot(Math.max(x - e[0], e[2] + 1 - x), Math.max(z - e[1], e[3] + 1 - z), 12);
    net.wave[d].next = { x, y, z, v: Math.max(0.5, Math.min(WAVE_MAX, fin(speed) ? speed : WAVE_V)), k: c01(fin(k) ? k : 1), far };
    return true;
  }
  // the lumen veins' beads come with their lines: each type's bead contrast (the shared table's) x how much its line runs,
  // moved at most 0.02 a frame (the vein shader keeps the light rule over any of these)
  _beads() {
    const tq = this._tq, t0 = this._tq0;
    if (!tq || !t0) return;
    const D = this.hub && this.hub.decks, P = D && D.cur, L = P ? this.levels.get(P.id) : null;
    for (let k = 0; k < CONDUIT_TYPES.length && k < tq.length; k++) {
      const a = L ? L.bead[k] : 1;
      tq[k].z = toward(tq[k].z, t0[k] * (0.15 + 0.85 * c01(a)), 0.02);
    }
  }

  // the world's living hall (world.js): the nearest planned hive within 220 m - its box and heights, the breath, the beat,
  // the power of each deck - every value moved at most 0.02 a frame
  _live(p) {
    const w = this.game && this.game.world, sh = w && w.materials && w.materials.shared, D = this.hub && this.hub.decks, Lv = this.live;
    let best = null, bd = NEAR_R;
    if (D && D.list) for (const P of D.list) { const d = extDist(P.ext, p.x, p.z); if (d <= bd) { bd = d; best = P; } }
    const sig = this.hub && this.hub.devices && this.hub.devices.sig;
    if (best && best !== Lv.hive) {
      // a new hive: its box is set while the effect is off (the old one faded out first)
      if (Lv.on <= 0.001 || !Lv.hive) {
        Lv.hive = best;
        Lv.box[0] = best.ext[0]; Lv.box[1] = best.ext[1]; Lv.box[2] = best.ext[2] + 1; Lv.box[3] = best.ext[3] + 1;
        const b1 = best.byDeck[1], b2 = best.byDeck[2], b3 = best.byDeck[3];
        Lv.y[0] = best.low - 1; Lv.y[1] = best.surf - 2;
        Lv.y[2] = b1 && b2 ? best.bound[1] : -1e4; Lv.y[3] = b2 && b3 ? best.bound[2] : -1e4;
      }
    }
    const want = best && best === Lv.hive ? 1 : 0;
    Lv.on = toward(Lv.on, want, 0.02);
    Lv.breath = toward(Lv.breath, sig ? c01(sig.breath) : 0, 0.02);
    Lv.beat = toward(Lv.beat, sig ? c01(sig.beat) : 0, 0.02);
    const L = Lv.hive ? this.levels.get(Lv.hive.id) : null;
    for (let i = 0; i < 3; i++) Lv.pw[i] = toward(Lv.pw[i], L ? L.pw[i] : 1, 0.02);
    const cd = D && D.cur === Lv.hive ? D.deck : 0;
    Lv.pwCam = toward(Lv.pwCam, cd >= 1 ? Lv.pw[cd - 1] : 1, 0.02);
    if (Lv.on <= 0 && !best) Lv.hive = null;
    if (!sh || !sh.uHiveLive) return;
    sh.uHiveBox.value.set(Lv.box[0], Lv.box[1], Lv.box[2], Lv.box[3]);
    sh.uHiveY.value.set(Lv.y[0], Lv.y[1], Lv.y[2], Lv.y[3]);
    sh.uHiveLive.value.set(Lv.breath, Lv.beat, Lv.pwCam, Lv.on);
    sh.uHivePw.value.set(Lv.pw[0], Lv.pw[1], Lv.pw[2]);
    this._liveLayers(sh);
  }
  // uLive: the atlas layers of the hive's flesh, veins, lamps, lumen conduits, resin, glass and bars (world.js reads them)
  _liveLayers(sh) {
    if (this._layersSet || !sh.uLive || !this.game.tex || !this.game.tex.index) return;
    const idx = this.game.tex.index, names = ['hollow_flesh', 'hollow_vein', 'hollow_lamp', 'hollow_conduit', 'hollow_resin', 'hollow_glass', 'hollow_bars'];
    const v = sh.uLive.value;
    names.forEach((n, i) => { v[i] = idx.has(n) ? idx.get(n) : -1; });
    v[7] = -1;
    this._layersSet = true;
  }

  // the tanks: each fluid eased toward the hive's level of its stock (0.08 a second; unknown until a levels message
  // names it: drawn three quarters full, still)
  _tanks(net) {
    const dt = this._dt;
    const L = this.levels.get(net.P.id);
    for (const tk of net.tanks) {
      if (tk.ki >= 0 && L && L.kn[tk.ki]) { tk.want = L.st[tk.ki]; tk.known = true; } else if (!tk.known) tk.want = 0.75;
      const was = tk.level;
      tk.level += Math.max(-0.08 * dt, Math.min(0.08 * dt, tk.want - tk.level));
      tk.dv.uLevel = 0.04 + 0.92 * tk.level;
      tk.dv.uFlow = 0.12 + 0.5 * Math.min(1, Math.abs(tk.level - was) / Math.max(1e-6, dt) * 12);
    }
  }

  // the sparks: set off from the nerve runs' dais end (their first point) at 0.4 + 1.6 x the deck's Hollow at work a second,
  // at most SPARKS a deck, each travelling the run at 6 m/s, its strength ramped in and out over 0.2 s
  _sparks(net) {
    const dt = this._dt;
    const S = net.spark;
    if (!S || !net.nerve.length) return;
    this._actT -= dt;
    if (this._actT <= 0) { this._actT = 0.5; this._countWork(net); }
    const D = this.hub.decks, act = this._activity, cap = SPARKS * 4;
    // new sparks set off
    S.acc += dt * (0.4 + 1.6 * Math.min(1, (act[1] + act[2] + act[3]) / 4));
    while (S.acc >= 1) {
      S.acc -= 1;
      const ri = (Math.random() * net.nerve.length) | 0, run = net.nerve[ri];
      _v0.set(run.D.pts[0], run.D.pts[1], run.D.pts[2]);
      const dk = deckAtV(net.P, _v0);
      if (dk < 1 || S.n[dk] >= SPARKS) continue;
      for (let i = 0; i < cap; i++) if (S.age[i] <= 0) { S.run[i] = ri; S.s[i] = 0; S.age[i] = 1e-6; S.dir[i] = 1; break; }
    }
    S.n[0] = S.n[1] = S.n[2] = S.n[3] = 0;
    for (let d = 1; d < 4; d++) if (net.sparkMesh[d]) net.sparkMesh[d].count = 0;
    for (let i = 0; i < cap; i++) {
      if (S.age[i] <= 0) continue;
      const run = net.nerve[S.run[i]];
      if (!run) { S.age[i] = 0; continue; }
      S.s[i] += SPARK_V * dt; S.age[i] += dt;
      const left = run.D.len - S.s[i];
      if (left <= 0) { S.age[i] = 0; continue; }
      pathAtI(run.D, S.s, i, _v0, null, 0);
      const d = deckAtV(net.P, _v0), M = d >= 1 ? net.sparkMesh[d] : null;
      if (!M || S.n[d] >= SPARKS || (D && !D.seenIn(net.P, d))) continue;
      const k = Math.min(1, S.age[i] / 0.2, left / (SPARK_V * 0.2));
      const j = S.n[d]++;
      // (its matrix and colour written outright: a frame hands no number to a call)
      const a = M.instanceMatrix.array, o = j * 16, ca = M.instanceColor.array, oc = j * 3;
      a[o] = 1; a[o + 1] = 0; a[o + 2] = 0; a[o + 3] = 0; a[o + 4] = 0; a[o + 5] = 1; a[o + 6] = 0; a[o + 7] = 0;
      a[o + 8] = 0; a[o + 9] = 0; a[o + 10] = 1; a[o + 11] = 0; a[o + 12] = _v0.x; a[o + 13] = _v0.y - run.r * 0.4; a[o + 14] = _v0.z; a[o + 15] = 1;
      ca[oc] = k * 0.9; ca[oc + 1] = k * 0.95; ca[oc + 2] = k;
      M.count = j + 1;
    }
    for (let d = 1; d < 4; d++) { const M = net.sparkMesh[d]; if (M && M.count) { M.instanceMatrix.needsUpdate = true; if (M.instanceColor) M.instanceColor.needsUpdate = true; } }
  }
  // the Hollow at work on each deck (aliens whose snapshot has a chore at a device), for the sparks' rate
  _countWork(net) {
    const act = this._activity, E = this.game && this.game.entities;
    act[0] = act[1] = act[2] = act[3] = 0;
    if (!E || !E.map) return;
    for (const e of E.map.values()) {
      const s = e && e.last;
      if (!s || !s.tend || !e.pos) continue;
      const d = deckAtY(net.P, e.pos[1] + 0.9);
      if (d >= 0) act[d]++;
    }
  }
  // the line shafts turn with the line's torque (levels.tq), eased
  _shafts(net) {
    const dt = this._dt;
    const L = this.levels.get(net.P.id), w = 1.6 * (L ? L.tq : 0);
    for (const s of net.shafts) {
      s.w = s.w === undefined ? w : s.w + (w - s.w) * Math.min(1, dt * 1.5);
      if (!s.w) continue;
      s.ang = (s.ang + s.w * dt) % TAU;
      _q.setFromAxisAngle(_up, s.ang);
      s.mesh.quaternion.copy(s.q0).multiply(_q);
      s.mesh.updateMatrix();
    }
  }

  // ---------------------------------------------------------------------------------------------- capsules
  _caps() {
    if (!this.capMesh) return;                                     // (made with the first trip)
    const M = this.capMesh, dt = this._dt;
    for (let i = this.caps.length - 1; i >= 0; i--) {
      const c = this.caps[i], el = this.time - c.t0, net = this.nets.get(c.net.id);
      // arrived: her trip is over (she steps out at the station); the swell gone a moment later (a reroute may still come)
      if (el >= c.dur && c.nid) this.inTransit.delete(c.nid);
      if (el >= c.dur + 0.25 || !net) {
        this.caps.splice(i, 1);
        if (c.nid) this.inTransit.delete(c.nid);
        continue;
      }
      if (net !== c.net && net.built) { c.net = net; if (c.rows !== null) c.grips = gripsOf(net, c.path, c.rows); }   // (the hive's network made again meanwhile: it rides on in that)
      // the wall takes the car in as the trip begins and lets it out as it ends
      const want = el < c.dur - SW_T + 0.2 ? 1 : 0;
      c.amp += Math.max(-dt / SW_T, Math.min(dt / SW_T, want - c.amp));
    }
    for (const net of this.nets.values()) for (let d = 0; d < 4; d++) if (net.swell[d] !== null) net.swell[d].n = 0;
    M.n = 0;
    for (let i = 0; i < this.caps.length; i++) {
      const c = this.caps[i];
      if (c.rows !== null && c.net.built && this.nets.get(c.net.id) === c.net) this._swallow(c, M);
    }
    for (const net of this.nets.values()) if (net.built) this._ride(net);
    M.car.count = M.n;
    if (M.n > 0) M.car.instanceMatrix.needsUpdate = true;
    for (const net of this.nets.values()) for (let d = 0; d < 4; d++) {
      const S = net.swell[d];
      if (S === null) continue;
      const n = S.n, on = n > 1;
      if (S.mesh.visible !== on) S.mesh.visible = on;
      if (!on) { S.g.drawRange.count = 0; continue; }
      S.g.drawRange.count = (n - 1) * SW_SEG * 6;
      S.r0.count = S.r1.count = n * (SW_SEG + 1) * 3; S.r2.count = n * (SW_SEG + 1) * 2;
      S.pos.needsUpdate = true; S.nor.needsUpdate = true; S.uv.needsUpdate = true;
    }
    // (lit as the hall at the camera is: the light read there, moved 0.02 a frame)
    const LL = this._capLL;
    LL.x += Math.max(-0.02, Math.min(0.02, this._camL[0] - LL.x)); LL.y += Math.max(-0.02, Math.min(0.02, this._camL[1] - LL.y));
  }
  // Where a capsule's car stands with its middle _at[0] metres along its trip (one size, stiff, straight): _pose - its
  // middle, its axis, its across, the other across, 1 if it can stand there - and _ri, the first and the last of the
  // tube's rings (swallowRows) its swell reaches: both inside the wall. (Its place handed over in an array: a number
  // handed to a call is made on the heap)
  _carAt(c) {
    const R = c.rows, a = R.a, last = R.n - 1, K = ROW_N, Q = this._pose, s = this._at[0];
    Q[12] = 0;
    let i = c.r;
    while (i > 0 && a[i * K] > s) i--;
    while (i < last - 1 && a[i * K + K] <= s) i++;
    c.r = i;
    // the car between the tube's middle there and the chord across its own length (0.8 m either way): it turns as a stiff
    // car must on a bend, never at once
    let b = i, f = i;
    while (b > 0 && a[b * K] > s - 0.8) b--;
    while (f < last - 1 && a[f * K + K] <= s + 0.8) f++;
    let o = i * K, u = Math.max(0, Math.min(1, (s - a[o]) / Math.max(1e-6, a[o + K] - a[o])));
    const mx = a[o + 1] + (a[o + K + 1] - a[o + 1]) * u, my = a[o + 2] + (a[o + K + 2] - a[o + 2]) * u, mz = a[o + 3] + (a[o + K + 3] - a[o + 3]) * u;
    const Nx = a[o + 4], Ny = a[o + 5], Nz = a[o + 6];
    let ax = a[o + 7], ay = a[o + 8], az = a[o + 9];
    o = b * K; u = Math.max(0, Math.min(1, (s - 0.8 - a[o]) / Math.max(1e-6, a[o + K] - a[o])));
    const bx = a[o + 1] + (a[o + K + 1] - a[o + 1]) * u, by = a[o + 2] + (a[o + K + 2] - a[o + 2]) * u, bz = a[o + 3] + (a[o + K + 3] - a[o + 3]) * u;
    o = f * K; u = Math.max(0, Math.min(1, (s + 0.8 - a[o]) / Math.max(1e-6, a[o + K] - a[o])));
    const fx = a[o + 1] + (a[o + K + 1] - a[o + 1]) * u, fy = a[o + 2] + (a[o + K + 2] - a[o + 2]) * u, fz = a[o + 3] + (a[o + K + 3] - a[o + 3]) * u;
    let l = Math.sqrt((fx - bx) * (fx - bx) + (fy - by) * (fy - by) + (fz - bz) * (fz - bz));
    if (l > 0.2) { ax = (fx - bx) / l; ay = (fy - by) / l; az = (fz - bz) / l; }
    let i0 = i, i1 = i + 1;
    while (i0 > 0 && a[i0 * K] > s - SW_END) i0--;
    while (i1 < last && a[i1 * K] < s + SW_END) i1++;
    if (i1 - i0 >= SW_ROWS) { i0 = Math.max(i0, i - (SW_ROWS >> 1)); i1 = Math.min(i1, i0 + SW_ROWS - 1); }
    this._ri[0] = i0; this._ri[1] = i1;
    // the car's across (the tube's, carried along it: no roll) and the other
    const k = Nx * ax + Ny * ay + Nz * az, Xx = Nx - ax * k, Xy = Ny - ay * k, Xz = Nz - az * k;
    l = Math.sqrt(Xx * Xx + Xy * Xy + Xz * Xz);
    if (!(l > 1e-3)) return;
    Q[0] = mx / 2 + (bx + fx) / 4; Q[1] = my / 2 + (by + fy) / 4; Q[2] = mz / 2 + (bz + fz) / 4;
    Q[3] = ax; Q[4] = ay; Q[5] = az; Q[6] = Xx / l; Q[7] = Xy / l; Q[8] = Xz / l;
    Q[9] = (ay * Xz - az * Xy) / l; Q[10] = (az * Xx - ax * Xz) / l; Q[11] = (ax * Xy - ay * Xx) / l; Q[12] = 1;
  }
  // How far the wall must stand out to hold the car at one place of its trip (c.give[k], k SW_GRID m from the rings' first;
  // -1 where it cannot hold it whole): at 12 points of each of the car's own rings, how far the point lies from the tube's
  // middle in the tube's ring it stands in - on a bend, or where two runs meet, the stiff car's ends and shoulders lie off
  // it - and in the ring next to that one
  _giving(c, k) {
    const R = c.rows, a = R.a, K = ROW_N, Q = this._pose, CR = this.capMesh.rings, s = this._at[0] = R.lo + k * SW_GRID;
    this._carAt(c);
    const i0 = this._ri[0], i1 = this._ri[1];
    c.give[k] = -1;
    if (Q[12] !== 1) return;
    for (let j = i0; j < i1; j++) {                                // (a corner within the car's own length)
      const p = j * K, q = p + K;
      if (R.leg[j] !== R.leg[j + 1] && a[q] > s - 1.2 && a[p] < s + 1.2 && a[p + 7] * a[q + 7] + a[p + 8] * a[q + 8] + a[p + 9] * a[q + 9] < SW_TURN) return;
    }
    let W = SW_R;
    for (let m = 0; m < SW_SEG; m += 2) {
      const cm = SW_COS[m], sm = SW_SIN[m], dx = Q[6] * cm + Q[9] * sm, dy = Q[7] * cm + Q[10] * sm, dz = Q[8] * cm + Q[11] * sm;
      let q = i0;
      for (let c0 = 0; c0 < CR.length; c0 += 2) {
        const z = CR[c0], r = CR[c0 + 1], x = Q[0] + Q[3] * z + dx * r, y = Q[1] + Q[4] * z + dy * r, w = Q[2] + Q[5] * z + dz * r;
        let e0 = Infinity;
        for (let j = q > i0 + 3 ? q - 3 : i0; j <= i1; j++) {       // (the ring it stands in: the one whose middle is nearest)
          const p = j * K, ex = x - a[p + 1], ey = y - a[p + 2], ez = w - a[p + 3], e = ex * ex + ey * ey + ez * ez;
          if (e < e0) { e0 = e; q = j; } else if (e > e0 + 0.25) break;
        }
        const p = q * K, al = (x - a[p + 1]) * a[p + 7] + (y - a[p + 2]) * a[p + 8] + (w - a[p + 3]) * a[p + 9];
        const need = Math.sqrt(Math.max(0, e0 - al * al)) * SW_POLY + SW_FIT;
        let j = al < 0 && q > i0 ? q - 1 : q;
        for (const j2 = al > 0 && q < i1 ? q + 1 : q; j <= j2; j++) {
          const h = a[j * K + 10], v = Math.max(0, Math.min(1, (SW_END - Math.abs(a[j * K] - s)) / (SW_END - SW_FULL))), g = v * v * (3 - 2 * v) * a[j * K + 13];
          if (need > h) { if (!(g > 0.05)) return; W = Math.max(W, h + (need - h) / g); }
        }
      }
    }
    if (W <= SW_MAX) c.give[k] = W;
  }
  // One capsule's frame: its car in the tube, how far the wall gives there to hold it, and the tube's rings round it drawn
  // out that far, each where the tube has it, on the skin of its deck - full round the car, back inside the wall at both
  // ends. The car itself is drawn only while the wall holds it whole (it is inside the opaque tube either way).
  // Nothing is made; no number is handed to a call.
  _swallow(c, M) {
    const R = c.rows, a = R.a, P = c.net.P, D = this.hub && this.hub.decks, K = ROW_N, Q = this._pose, A = c.amp * c.amp * (3 - 2 * c.amp);
    // its place: along its trip, the swell's own reach from where the tube ends (a tube too short for it: its middle)
    let s = ease((this.time - c.t0) / c.dur) * c.path.len;
    if (R.hi - R.lo < 2 * SW_END) s = (R.lo + R.hi) / 2; else s = Math.max(R.lo + SW_END, Math.min(R.hi - SW_END, s));
    // the wall's giving: the most any place near needs, less the farther it is
    const V = c.give, at = (s - R.lo) / SW_GRID, k1 = Math.min(V.length - 1, Math.ceil(at + SW_LOOK / SW_GRID));
    let W = SW_R, hold = A >= 1 ? 1 : 0;
    for (let k = Math.max(0, Math.floor(at - SW_LOOK / SW_GRID)); k <= k1; k++) {
      if (V[k] !== V[k]) this._giving(c, k);
      const off = Math.abs(k - at);
      if (V[k] > 0) W = Math.max(W, V[k] - Math.max(0, off - 1) * SW_GRID * SW_GIVE); else if (off < 1) hold = 0;
    }
    this._at[0] = s;
    this._carAt(c);
    if (Q[12] !== 1) return;
    const i0 = this._ri[0], i1 = this._ri[1];
    // each ring's radius, kept for its neighbours' slopes; and how far the wall has given there, to its ribs' crests
    const rr = this._swR, dd = this._swD;
    for (let j = i0; j <= i1; j++) {
      const p = j * K, h = a[p + 10], v = Math.max(0, Math.min(1, (SW_END - Math.abs(a[p] - s)) / (SW_END - SW_FULL))), g = v * v * (3 - 2 * v) * a[p + 13] * A, r = Math.max(W, a[p + 11]) - h;
      rr[j - i0] = h + g * (r + a[p + 12]);
      dd[j - i0] = Math.max(0, h + g * (r + SW_RIB) - h / SW_HID);
    }
    // what grips it there opens as far (_swS: how fast its giving changes along the tube)
    const E = c.grips, ss = this._swS;
    for (let j = i0; j <= i1; j++) { const p = j > i0 ? j - 1 : j, q = j < i1 ? j + 1 : j, l = a[q * K] - a[p * K]; ss[j - i0] = l > 1e-4 ? (dd[q - i0] - dd[p - i0]) / l : 0; }
    if (E !== null) for (let q = 0; q < E.length; q++) { const e = E[q]; if (e.m1 > s - SW_END && e.m0 < s + SW_END) this._grip(e, a, i0, i1); }
    // the rings on their decks' skins, a strip each (a deck the camera does not see: none - its tube is not drawn either)
    const nc = SW_SEG + 1, N = c.net;
    for (let j0 = i0; j0 < i1;) {
      const d = R.dk[j0 + 1];
      let j1 = j0 + 1;
      while (j1 < i1 && R.dk[j1 + 1] === d) j1++;
      const on = !D || D.seenIn(P, d);
      if (!on && a[j1 * K] > s - 1.2 && a[j0 * K] < s + 1.2) hold = 0;   // (nor the car, where part of its tube is not)
      let G = on ? N.swell[d] : null;
      if (on && G === null) G = N.swell[d] = this._swellMesh(N, d);   // (the hive's network made again under way)
      if (G !== null && G.n + j1 - j0 + 3 <= CAPS * SW_ROWS) {
        const po = G.pos.array, no = G.nor.array, tx = G.uv.array;
        for (let j = j0 - 1; j <= j1 + 1; j++) {                    // (a point, its rings, a point: the strip closed inside the tube)
          const p = (j < j0 ? j0 : j > j1 ? j1 : j) * K, jr = p / K - i0, shut = j < j0 || j > j1;
          const Tx = a[p + 7], Ty = a[p + 8], Tz = a[p + 9], nx = a[p + 4], ny = a[p + 5], nz = a[p + 6];
          const Bx = Ty * nz - Tz * ny, By = Tz * nx - Tx * nz, Bz = Tx * ny - Ty * nx;
          // the slope along the tube, from the rings either side of it on the same leg
          const pj = p / K, lo = pj > i0 && R.leg[pj - 1] === R.leg[pj] ? pj - 1 : pj, hi = pj < i1 && R.leg[pj + 1] === R.leg[pj] ? pj + 1 : pj;
          const ds = a[hi * K] - a[lo * K], sl = ds > 1e-4 ? (rr[hi - i0] - rr[lo - i0]) / ds : 0, il = 1 / Math.sqrt(1 + sl * sl), r = shut ? 0 : rr[jr];
          let o3 = G.n * nc * 3, o2 = G.n * nc * 2;
          for (let m = 0; m < nc; m++) {
            const cm = SW_COS[m], sm = SW_SIN[m], dx = nx * cm + Bx * sm, dy = ny * cm + By * sm, dz = nz * cm + Bz * sm;
            po[o3] = a[p + 1] + dx * r; po[o3 + 1] = a[p + 2] + dy * r; po[o3 + 2] = a[p + 3] + dz * r;
            no[o3] = (dx - Tx * sl) * il; no[o3 + 1] = (dy - Ty * sl) * il; no[o3 + 2] = (dz - Tz * sl) * il;
            tx[o2] = m * SW_U; tx[o2 + 1] = a[p];
            o3 += 3; o2 += 2;
          }
          G.n++;
        }
      }
      j0 = j1;
    }
    if (!hold || M.n >= CAPS) return;
    // the car itself, at its one size
    const m4 = M.car.instanceMatrix.array;
    const k = M.n++ * 16;
    m4[k] = Q[6]; m4[k + 1] = Q[7]; m4[k + 2] = Q[8]; m4[k + 3] = 0; m4[k + 4] = Q[9]; m4[k + 5] = Q[10]; m4[k + 6] = Q[11]; m4[k + 7] = 0;
    m4[k + 8] = Q[3]; m4[k + 9] = Q[4]; m4[k + 10] = Q[5]; m4[k + 11] = 0; m4[k + 12] = Q[0]; m4[k + 13] = Q[1]; m4[k + 14] = Q[2]; m4[k + 15] = 1;
  }
  // one grip in a swell's reach: how far the wall takes each of its points (its giving, _swD, at the trip's rings i0 .. i1 of
  // a), onto what another car there takes it already; and its normal, turned as the surface there is: leaned by how the
  // giving changes along the tube and out from it, by how much rounder the tube gets
  _grip(e, a, i0, i1) {
    const G = e.G, V = G.v, N = G.t, N0 = G.nor0, w = e.w, n = G.n, dd = this._swD, ss = this._swS, K = ROW_N;
    if (!G.hit) { G.hit = true; for (let o = 0; o < n * 3; o++) { V[o] = 0; N[o] = N0[o]; } }
    let j = i0;
    for (let v = 0, o = 0, q = 0; v < n; v++, o += 3, q += GRIP_N) {
      const t = w[q];
      while (j > i0 && a[j * K] > t) j--;
      while (j < i1 - 1 && a[j * K + K] <= t) j++;
      const p = j * K, m = a[p], u = Math.max(0, Math.min(1, (t - m) / Math.max(1e-6, a[p + K] - m))), ex = w[q + 1], ey = w[q + 2], ez = w[q + 3];
      const d = dd[j - i0] + (dd[j - i0 + 1] - dd[j - i0]) * u, all = d * w[q + 4], x = all - V[o] * ex - V[o + 1] * ey - V[o + 2] * ez;
      if (!(x > 0)) continue;
      V[o] += ex * x; V[o + 1] += ey * x; V[o + 2] += ez * x;
      const h = u < 0.5 ? p : p + K, tx = a[h + 7], ty = a[h + 8], tz = a[h + 9];
      const ne = N0[o] * ex + N0[o + 1] * ey + N0[o + 2] * ez, nt = N0[o] * tx + N0[o + 1] * ty + N0[o + 2] * tz;
      const ke = 1 / Math.max(0.2, 1 + d * w[q + 5]), kc = 1 / (1 + all / w[q + 6]), sl = (ss[j - i0] + (ss[j - i0 + 1] - ss[j - i0]) * u) * w[q + 4];
      // (the part round the tube, the part out from it, the part along it)
      const be = ne * (ke - kc), bt = nt * (1 - kc) - sl * ne * ke;
      const x0 = N0[o] * kc + ex * be + tx * bt, y0 = N0[o + 1] * kc + ey * be + ty * bt, z0 = N0[o + 2] * kc + ez * be + tz * bt, il = 1 / Math.sqrt(Math.max(1e-12, x0 * x0 + y0 * y0 + z0 * z0));
      N[o] = x0 * il; N[o + 1] = y0 * il; N[o + 2] = z0 * il;
    }
  }
  // a network's grips: those a swell has hold of put where it takes them, those it has let go back where they stand
  _ride(net) {
    const L = net.grips;
    for (let q = 0; q < L.length; q++) {
      const G = L[q];
      if (!G.hit && !G.on) continue;
      const P = G.pos, Q = G.nor, p = P.array, m = Q.array, b = G.base, c = G.nor0, V = G.v, N = G.t, n = G.n * 3, at = G.at * 3;
      if (G.hit) for (let o = 0; o < n; o++) { p[at + o] = b[o] + V[o]; m[at + o] = N[o]; } else for (let o = 0; o < n; o++) { p[at + o] = b[o]; m[at + o] = c[o]; }
      G.r0.start = G.r1.start = at; G.r0.count = G.r1.count = n;   // (three joins ranges that touch: their own again)
      if (P.updateRanges.indexOf(G.r0) < 0) P.updateRanges.push(G.r0);
      if (Q.updateRanges.indexOf(G.r1) < 0) Q.updateRanges.push(G.r1);
      P.needsUpdate = true; Q.needsUpdate = true;
      G.on = G.hit; G.hit = false;
    }
  }
  // The skin of the swell on one deck of a network, made when a trip through that deck is set off: a mesh with its tubes
  // (shown and hidden with them, lit by the very uniforms they are lit by), of their cartilage made matte, its rings
  // written by _swallow; only what is written is sent to the card
  _swellMesh(net, d) {
    const nv = CAPS * SW_ROWS * (SW_SEG + 1), g = new THREE.BufferGeometry();
    const attr = (name, k) => {
      const b = new THREE.BufferAttribute(new Float32Array(nv * k), k), r = { start: 0, count: k };
      b.setUsage(THREE.DynamicDrawUsage);
      b.updateRanges.push(r); b.clearUpdateRanges = KEEP;          // (one range, kept: a frame makes none)
      g.setAttribute(name, b);
      return [b, r];
    };
    const [pos, r0] = attr('position', 3), [nor, r1] = attr('normal', 3), [uv, r2] = attr('uv', 2);
    g.setIndex(new THREE.BufferAttribute(swellIndex(), 1));
    g.setDrawRange(0, 0);
    const mesh = this.mesh(g, this.matte('swell'), net.litDv[d], net.deckG[d], 'swell');
    mesh.frustumCulled = false;
    return { mesh, g, pos, nor, uv, r0, r1, r2, n: 0 };
  }
  // the car: the docked one's shell (biomech's capsule), its axis through the origin along z; and its own rings - [z, the
  // farthest it reaches from its axis there] from end to end - which the wall is held off by (amber chitin, unlit: nothing
  // glows on it or in it)
  _capMake() {
    const S = this.m, car = carGeo({ q: 0.6 });
    const shell = fixAttr(car.shell);
    shell.computeBoundingBox();
    const bb = shell.boundingBox;
    shell.translate(-(bb.min.x + bb.max.x) / 2, -(bb.min.y + bb.max.y) / 2, -(bb.min.z + bb.max.z) / 2);
    this.carDims = [bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z];
    const p = shell.attributes.position.array, at = new Map();
    for (let i = 0; i < p.length; i += 3) { const z = Math.round(p[i + 2] * 200) / 200; at.set(z, Math.max(at.get(z) || 0, Math.hypot(p[i], p[i + 1]))); }
    const amber = { uLL: this._capLL, uGlowC: rawCol(1, 0.62, 0.2), uGlowI: 0, uFloorY: -1e4 };
    this.capMesh = { car: this.inst(shell, S.chitin, amber, CAPS, this.group, false), n: 0,
      rings: Float32Array.from([...at.entries()].sort((x, y) => x[0] - y[0]).flat()) };
    this.capMesh.car.count = 0;
  }
  // whether a woman rides a capsule now (entities.js hides her own model meanwhile)
  riding(nid) { return nid !== undefined && nid !== null && this.inTransit.has(String(nid)); }

  // ---------------------------------------------------------------------------------------------- pending moves
  // each woman of the moves message on her current leg on the player's deck: a crowd figure walking from its start to its
  // end over its time - along the deck's floor (a path found on the loaded blocks), or straight on a stair - from the
  // server's game clock as the browser keeps it (env.clock); she arrives when the server says and is gone after
  _walk(p) {
    if (!this.moves.size && !this.walkers.size) return;
    const has = this._gameNow();
    const D = this.hub && this.hub.decks;
    const live = this._live1;
    live.clear();
    if (has) {
      const now = this._now, E = this.game && this.game.entities, EM = E && E.map && typeof E.map.has === 'function' ? E.map : null;
      for (const mv of this.moves.values()) {
        const P = D && D.plan ? D.plan(mv.hive) : null;
        for (let i = 0; i < mv.list.length; i++) {
          const e = mv.list[i];
          // she has come into the world (her own model draws her: the snapshot's id is her npc id) - her walker let go
          if (EM !== null && EM.has(e.nid)) continue;
          let lg = null;
          for (let j = 0; j < e.legs.length; j++) { const x = e.legs[j]; if (now >= x.t0 && now < x.t1) { lg = x; break; } }
          if (!lg) continue;
          live.add(e.nid);
          let w = this.walkers.get(e.nid);
          if (!w) { w = this._walker(e); if (!w) continue; this.walkers.set(e.nid, w); }
          if (w.leg !== lg) { w.leg = lg; w.path = legPath(this.game.world, lg); }
          this._walkFrame(w, lg, P);
        }
      }
    }
    for (const w of this.walkers.values()) if (!live.has(w.nid)) { this._unwalk(w); this.walkers.delete(w.nid); }
    if (this.walkCrowd) this.walkCrowd.flush();
  }
  // the server's game clock as the browser keeps it, into this._now (false: no clock)
  _gameNow() {
    const env = this.game && this.game.env, c = env && env.clock;
    if (!c || !fin(c.t)) return false;
    // the clock's last word kept against this hall's own time (the frame reads no wall clock: a read makes a number)
    if (c.t !== this._clkT || env.clockAt !== this._clkAt) {
      this._clkT = c.t; this._clkAt = env.clockAt;
      this._clk0 = this.time - (fin(env.clockAt) ? Math.max(0, (now() - env.clockAt) / 1000) : 0);
    }
    const sc = c.paused ? 0 : num(c.scale, 1);
    this._now = c.t + Math.max(0, this.time - this._clk0) * sc;
    return true;
  }
  _walker(e) {
    if (!this.walkCrowd) {
      this.walkCrowd = new Crowd(crowdMaterial(this.U), WALKERS);
      this.walkCrowd.mesh.name = 'hollow-moves';
      this.group.add(this.walkCrowd.mesh);
    }
    const b = this.walkCrowd.alloc();
    if (b < 0) return null;
    const F = new Figure(), look = parseLook(e.lk, 'move:' + e.nid);
    F.reset(look, 0);
    this.walkCrowd.setLook(b, look, false, 0);
    return { b, F, hold: { k: 'wheel', m: 'walk', sg: 0, sa: 0, ey: NaN, at: null, f: 0, s: 0, sp: 1.1, kick: null, ka: -1 }, leg: null, path: null, nid: e.nid, lt: 0, sky: 0.2, blk: 0.6 };
  }
  _unwalk(w) { if (this.walkCrowd && w.b >= 0) this.walkCrowd.release(w.b); w.b = -1; }
  _walkFrame(w, lg, P) {
    const path = w.path, D = this.hub && this.hub.decks, dt = this._dt;
    const u = (this._now - lg.t0) / Math.max(1e-3, lg.t1 - lg.t0);
    _S[0] = c01(u) * path.len;
    pathAtI(path, _S, 0, _v0, _v1, 0);
    const hidden = D && D.hidesV ? D.hidesV(_v0) : false;
    const F = w.F;
    w.hold.sp = Math.min(2.4, Math.max(0.3, path.len / Math.max(0.5, lg.t1 - lg.t0)));
    // (her matrix written outright: turned to face along the path, standing at its point)
    const yaw = Math.atan2(-_v1.x, -_v1.z), cy = Math.cos(yaw), sy = Math.sin(yaw), e = F.world.elements;
    e[0] = cy; e[1] = 0; e[2] = -sy; e[3] = 0; e[4] = 0; e[5] = 1; e[6] = 0; e[7] = 0;
    e[8] = sy; e[9] = 0; e[10] = cy; e[11] = 0; e[12] = _v0.x; e[13] = _v0.y; e[14] = _v0.z; e[15] = 1;
    F.stepDt = dt;
    F.poseStep(w.hold);
    // on a deck the camera does not see: her figure let go (drawn by nobody); seen again: a figure taken again
    if (hidden) { if (w.b >= 0) { this.walkCrowd.release(w.b); w.b = -1; } return; }
    if (w.b < 0) { w.b = this.walkCrowd.alloc(); if (w.b < 0) return; this.walkCrowd.setLook(w.b, F.look, false, 0); }
    w.lt -= dt;
    if (w.lt <= 0) {                                       // (the light she walks in, read 4 times a second)
      const L = this.game.world && this.game.world.lightAt ? this.game.world.lightAt(_v0.x, _v0.y + 1, _v0.z) : null;
      w.sky = L ? c01(L[0] / 15) : 0.2; w.blk = L ? c01(L[1] / 15) : 0.6; w.lt = 0.25;
    }
    F.sky = w.sky; F.blk = w.blk;
    this.walkCrowd.setLight(w.b, F);
    this.walkCrowd.setBody(w.b, F);
  }

  dispose() {
    for (const net of this.nets.values()) net.dispose();
    this.nets.clear();
    if (this.walkCrowd) this.walkCrowd.dispose();
    if (this.capMesh) this.capMesh.car.geometry.dispose();
    for (const k in this._mats) this._mats[k].dispose();
    this._mats = {};
    if (this.group.parent) this.group.parent.remove(this.group);
    this.caps.length = 0; this.inTransit.clear(); this.walkers.clear();
  }
}

// a capsule's place at time t (out) and its tangent (T): the ease of its trip along its path; returns its metres along it
export function capPos(c, t, out, T) {
  const u = (t - c.t0) / c.dur, s = ease(u) * c.path.len;
  c.i = pathAt(c.path, s, out, T, c.i || 0);
  return s;
}

// a pending move's leg as a path to walk: on one deck's floor, the way through the halls found on the loaded blocks
// (a search on the cells where she can stand, within the leg's box grown by 24 m); a stair, or no blocks to search: the
// straight line
export function legPath(world, lg) {
  const a = lg.a, b = lg.b, straight = () => { const pts = new Float32Array([a[0], a[1], a[2], b[0], b[1], b[2]]), L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]); return { pts, cum: new Float32Array([0, L]), n: 2, len: L }; };
  if (!world || !world.get || Math.abs(a[1] - b[1]) > 1.5) return straight();
  const y = Math.floor(Math.min(a[1], b[1]) + 0.01), pad = 24;
  const x0 = Math.floor(Math.min(a[0], b[0])) - pad, z0 = Math.floor(Math.min(a[2], b[2])) - pad;
  const W = Math.floor(Math.max(a[0], b[0])) + pad - x0 + 1, Hh = Math.floor(Math.max(a[2], b[2])) + pad - z0 + 1;
  if (W * Hh > 160 * 160) return straight();
  const open = (x, yy, z) => { const id = world.get(x, yy, z); return id === 0; };
  const stand = (x, z) => open(x, y, z) && open(x, y + 1, z) && world.get(x, y - 1, z) > 0;
  const sx = Math.floor(a[0]) - x0, sz = Math.floor(a[2]) - z0, ex = Math.floor(b[0]) - x0, ez = Math.floor(b[2]) - z0;
  if (!stand(sx + x0, sz + z0) || !stand(ex + x0, ez + z0)) return straight();
  const prev = new Int32Array(W * Hh).fill(-1), q = new Int32Array(W * Hh);
  let qh = 0, qt = 0;
  const si = sz * W + sx, ei = ez * W + ex;
  prev[si] = si; q[qt++] = si;
  while (qh < qt) {
    const c = q[qh++];
    if (c === ei) break;
    const cx = c % W, cz = (c - cx) / W;
    for (let k = 0; k < 4; k++) {
      const nx = cx + (k === 0 ? 1 : k === 1 ? -1 : 0), nz = cz + (k === 2 ? 1 : k === 3 ? -1 : 0);
      if (nx < 0 || nz < 0 || nx >= W || nz >= Hh) continue;
      const ni = nz * W + nx;
      if (prev[ni] >= 0 || !stand(nx + x0, nz + z0)) continue;
      prev[ni] = c; q[qt++] = ni;
    }
  }
  if (prev[ei] < 0) return straight();
  const cells = [];
  for (let c = ei; ; c = prev[c]) { cells.push(c); if (c === si) break; }
  cells.reverse();
  // the cells' path pulled straight where nothing blocks it (each corner kept only where a straight walk would leave the floor)
  const P = [[a[0], a[1], a[2]]];
  let i = 0;
  const cx = (c) => (c % W) + x0 + 0.5, cz = (c) => Math.floor(c / W) + z0 + 0.5;
  const clear = (x1, z1, x2, z2) => { const n = Math.ceil(Math.hypot(x2 - x1, z2 - z1) * 3); for (let k = 1; k < n; k++) { const t = k / n; if (!stand(Math.floor(x1 + (x2 - x1) * t), Math.floor(z1 + (z2 - z1) * t))) return false; } return true; };
  while (i < cells.length - 1) {
    let j = cells.length - 1;
    while (j > i + 1 && !clear(cx(cells[i]), cz(cells[i]), cx(cells[j]), cz(cells[j]))) j--;
    P.push([cx(cells[j]), y, cz(cells[j])]);
    i = j;
  }
  P[P.length - 1] = [b[0], b[1], b[2]];
  const pts = new Float32Array(P.length * 3), cum = new Float32Array(P.length);
  P.forEach((p, k) => { pts[k * 3] = p[0]; pts[k * 3 + 1] = p[1]; pts[k * 3 + 2] = p[2]; if (k) cum[k] = cum[k - 1] + Math.hypot(p[0] - P[k - 1][0], p[2] - P[k - 1][2]); });
  return { pts, cum, n: P.length, len: cum[P.length - 1] };
}
