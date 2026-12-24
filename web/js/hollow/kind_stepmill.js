// kind_stepmill.js - the Endless Stair: a drum of paddle-steps grown into the floor, turned by six women who climb it and
// never rise. One spine carries it all: out of the axle's block it curls up like a tail and runs the whole length overhead;
// seven ribs hang from it over the drum and root behind the climbers, a web of chitin between rib and strut makes each stall;
// under it the line shaft turns in bone clamps, driven off the drum by two wheels of bone teeth, and leaves for the column. Where
// the spine roots, its flare has closed over the axle's end: one banded hull, clawed into the pit's lip.
// A paddle's lip comes over the drum, sinks to the floor's height under her foot and goes on down into the pit.
//
// WHAT EACH PART SHOWS: a segment's turning - its woman climbs, and how hard (her digit of st.c; a stopped stall's bit of st.stall
// holds it still); the wheels and the shaft - st.w; the lit grooves - who climbs, and how fast; the wedge between the wheels - st.jam;
// the scutes over the nip of the wheels - the gear box's cover, the dark thread under them - its grease, the shaft's wheel beside its
// neighbour - unshipped, the caged light on the claw - its lamp (st.box). Nothing here is a lamp for the room.
//
// Two frames. The ROW's: x along the row as the climbers see it (0: the stall beside the axle's block), z = 0 under their
// feet, -z toward the drum. The DEVICE's (the anchor's cell, -z its facing, down the axle): row (x, y, z) -> (1 + z, y, -1 - x),
// so the places stand where the server puts them (hive2/deck3.py `sc`; tile.g.sc wins over `seats`).
import * as THREE from 'three';
import { c01, num, setHex, merge, mergeX, withAttr, cyl, torus, sweep, latheX, pathArc, rootFlare, boneKnot, tendonWrap, webbing, ribBand, longBone,
  vertebralArch, knuckles, boneClamp, tubeGrid, RIBBED, FLAT } from './biomech.js';
import { TAU } from './anchors.js';
import { glowStep } from './kinds_common.js';
import { RAIL, DRUM } from './pose_stepmill.js';

const N = 6, FEET = 0.0625;
// the drum (DRUM, shared with her pose, which sets her feet on these very steps): its axle under the floor, its lips on R
const { ay: AY, az: AZ, r: R, pads: PADS, under: TH0 } = DRUM, CORE = R - 0.13, PITCH = TAU / PADS;
const FLOOR = Math.asin(-AY / R);                                                       // (the angle at which the lips pass the floor)
const ARC0 = TH0 - PITCH, ARC1 = Math.PI - FLOOR + 0.06;                                // (TH0: the step underfoot; what shows over the floor)
export const PACE = 0.2;
const W_HIVE = 0.9;                        // m/s of climbing at the hive's st.w (dev_stepmill.py RISE_MS, W_HIVE)
// the wheels at the axle's end: the drum's own ring of RT teeth, the idler, the shaft's. TOOTH: a tooth's room for a radian of wheel - one
// number for all three, and all three are turned by one count of teeth, so they mesh for ever. The idler stands where it touches both.
const GX = -0.82, SH = [2.468, -2.115], ST = 8, IT = 17, RT = Math.round((R + 0.07) / 0.0412), RING = R + 0.07, TOOTH = RING / RT, IR = IT * TOOTH, SR = ST * TOOTH;
const IDL = (() => {
  const dy = SH[0] - AY, dz = SH[1] - AZ, d = Math.hypot(dy, dz), a = RING + IR, b = SR + IR, u = (a * a - b * b + d * d) / (2 * d), h = Math.sqrt(Math.max(0, a * a - u * u));
  return [AY + (dy * u + dz * h) / d, AZ + (dz * u - dy * h) / d];                      // (of the two places the one on the works side)
})();
const gcd = (a, b) => (b ? gcd(b, a % b) : a), lcm = (a, b) => a * b / gcd(a, b), ROUND = lcm(lcm(RT, IT), ST);      // teeth after which all three stand as they stood
const SHAFT_X = 6.6, EASE = 0.08, OUT = 0.16;           // (OUT: how far the shaft's wheel is drawn along its axle to leave the idler)

const M_ROW = new THREE.Matrix4().makeRotationY(Math.PI / 2).setPosition(1, 0, -1);
const at = (th, r) => [AY + Math.sin(th) * r, AZ + Math.cos(th) * r];          // a point of the drum (y, z), th from her side over the top

// a rib over partition k: rooted behind the stalls, over the climbers, its tip in the floor beyond the drum
const ribPath = (x, k) => { const b = 0.05 * Math.sin(k * 2.3); return [[x, -0.05, 0.48], [x, 0.75, 0.56 + b * 0.5], [x, 1.65, 0.5], [x, 2.42, 0.1 + b], [x, 2.85, -0.75], [x, 2.86, -1.75],
  [x, 2.35, -2.7], [x, 1.25, -3.14 + b * 0.6], [x, -0.05, -3.2]]; };
const alongPath = (pts, u) => { const f = u * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(f)), t = f - i; return [0, 1, 2].map((c) => pts[i][c] + (pts[i + 1][c] - pts[i][c]) * t); };
const strutPath = (x) => [[x, 0.0, 0.2], [x, 0.5, 0.0], [x, 1.04, -0.36], [x, 1.42, -0.78], [x, 1.95, -1.12], [x, 2.88, -1.15]];
const RIB_W = [0.14, 0.085, 0.115, 0.075, 0.125, 0.09, 0.13];
// a stall's wall, flat, between the rib's back half and the strut; at her shoulder it has a gill, and before the gill hangs a leaf of hide
// (`stepLeaf`, one a wall) that gives way when a woman broader than her stall leans against it
const GILL = [1.32, -0.005, 0.245, 0.245], LEAF = 0.44;                         // [its middle y, z; half its height, its width]; m from her middle to her sleeve that a stall takes
const around = (n, k, f) => { const o = []; for (let i = 0; i < n; i++) { const a = (i + 0.5) / n * TAU, c = Math.cos(a), sn = Math.sin(a), q = k * Math.pow(c ** 8 + sn ** 8, -0.125); o.push(f(GILL[0] + GILL[2] * sn * q, GILL[1] + GILL[3] * c * q)); } return o; };
function wall(x, a, b, flip) {
  const line = (p, n) => new THREE.CatmullRomCurve3(p.map((v) => new THREE.Vector3(v[2], v[1], 0)), false, 'centripetal').getSpacedPoints(n).map((v) => new THREE.Vector2(v.x, v.y));
  const sh = new THREE.Shape([...line(a, 9), ...line(b, 9).reverse()]); sh.holes.push(new THREE.Path(around(12, 1, (y, z) => new THREE.Vector2(z, y))));
  const g = new THREE.ShapeGeometry(sh), ix = g.index.array;                     // (drawn in (z, y): turned to the row's (x, y, z))
  const p = g.attributes.position.array, n = g.attributes.normal.array;
  for (let i = 0; i < p.length; i += 3) { p[i + 2] = p[i]; p[i] = x; n[i] = flip ? 1 : -1; n[i + 1] = n[i + 2] = 0; }
  const u = [ix[0], ix[1], ix[2]].map((i) => [p[i * 3 + 1], p[i * 3 + 2]]), up = (u[1][0] - u[0][0]) * (u[2][1] - u[0][1]) - (u[1][1] - u[0][1]) * (u[2][0] - u[0][0]) > 0;      // (up: its winding looks to +x)
  if (up !== flip) for (let i = 0; i < ix.length; i += 3) { const t = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = t; }
  return g;
}
// the leaf at x = 0: a shallow scale, both its sides
function leaf() {
  const pos = [], ix = [], N1 = 12, ring = (k, x) => around(N1, k, (y, z) => pos.push(x, y, z));
  for (const s of [1, -1]) { const v = pos.length / 3; pos.push(0.016, GILL[0], GILL[1]); ring(0.7, 0.014); ring(1.12, 0.004);
    for (let i = 0; i < N1; i++) { const j = (i + 1) % N1, a = v + 1 + i, b = v + 1 + j, t = [v, a, b, a, a + N1, b, b, a + N1, b + N1]; for (let q = 0; q < 9; q += 3) ix.push(t[q], t[q + (s > 0 ? 2 : 1)], t[q + (s > 0 ? 1 : 2)]); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(pos.flatMap((q, i) => (i % 3 ? [q] : [])), 2)); g.setIndex(ix); g.computeVertexNormals();
  return g;
}
// the hull over the axle's end: H(t, a, d) = the point at t along it (0: beside the last stall, 1: at the works' edge), a round it (0 on top, < 0 the
// outer side), d over its skin. High where the spine roots in it, low where the wheels come out of it
const HX = -1.09, HZ0 = -0.24, HZ1 = -2.86, HW = 0.6, clampU = (u) => (u < 0 ? 0 : u > 1 ? 1 : u);
const smooth = (a, b, x) => { const u = clampU((x - a) / (b - a)); return u * u * (3 - 2 * u); };
const hullR = (t, a) => {
  const e = Math.pow(Math.max(0, 1 - Math.pow(Math.abs(2 * t - 1), 7)), 0.5), h = 1.13 - 0.47 * smooth(0.5, 0.66, t), c = Math.abs(Math.cos(a)) / h, sn = Math.abs(Math.sin(a)) / HW;
  const band = (t * 9) % 1;
  return e * Math.pow(Math.pow(c, 4) + Math.pow(sn, 4), -0.25) * (0.965 + 0.05 * band * band);
};
const H = (t, a, d = 0) => { const q = hullR(t, a) + d; return [HX + Math.sin(a) * q, Math.cos(a) * q, HZ0 + (HZ1 - HZ0) * t]; };

const SPINE = [[6.36, 2.6, -1.93], [6.42, 2.8, -1.55], [6.1, 2.95, -1.22], [5, 3.0, -1.14], [2.5, 3.06, -1.14], [0, 3.0, -1.14], [-0.8, 2.92, -1.12], [-1.4, 2.45, -1.04], [-1.62, 1.75, -0.98], [-1.5, 1.2, -0.98], [-1.2, 0.95, -0.98]];

// a wheel of bone about the x axis at the origin: hub, spokes, rim, n teeth on radius r (a0: where the first stands)
function toothed(r, n, w, q, spokes, a0 = 0) {
  const out = [torus(r - 0.075, 0.04, [0, 0, 0], [0, Math.PI / 2, 0], q < 0.7 ? 4 : 6, Math.max(12, n * 2)), boneKnot([0, 0, 0], 0.1, { q: 0.5, seed: n, sx: 1.25 })];
  for (let i = 0; i < n; i++) out.push(tooth(r, w).rotateX(-(a0 + i / n * TAU)));
  for (let i = 0; i < spokes; i++) {
    const a = i / spokes * TAU, p = (rr, d) => [0, Math.sin(a + d) * rr, Math.cos(a + d) * rr];
    out.push(ribBand([p(0.05, 0), p(r * 0.45, 0.22), p(r - 0.08, 0.1)], 0.045, { q: 0.6, radial: 6, segs: 10, tip: 0.7, up: [1, 0, 0] }));
  }
  return merge(out);
}
// one tooth: a blunt molar on the rim at angle 0 (+z)
const tooth = (r, w) => cyl(0.03, 0.058, 0.13, 5, [0, 0, r - 0.01], [Math.PI / 2, 0, 0]).scale(w / 0.1, 1, 1);

// where the first tooth of the idler and of the shaft's wheel stands, so that every tooth meets a gap (cA, cB: the two lines of centres)
const cA = Math.atan2(IDL[0] - AY, IDL[1] - AZ), cB = Math.atan2(SH[0] - IDL[0], SH[1] - IDL[1]);
const A_IDL = cA + Math.PI + ((cA - ARC0) * RT / TAU + 0.5) * TAU / IT, A_SH = cB + Math.PI + ((cB - A_IDL) * IT / TAU + 0.5) * TAU / ST;
const NIP = [AY + Math.sin(cA) * RING, AZ + Math.cos(cA) * RING];
export const WHEELS = Object.freeze({ RT, IT, ST, ROUND, TOOTH, RING, IR, SR, IDL, SH, AY, AZ, ARC0, A_IDL, A_SH, cA, cB, x: GX });       // (for the checks)

// the matrix of a piece that turns by T[0] about an axle along x through (T[1], T[2], T[3]) (written out, and no number passed: nothing allocated)
const T = new Float64Array(4);
function turnAt(M) {
  const c = Math.cos(T[0]), sn = Math.sin(T[0]), e = M.elements;
  e[0] = 1; e[1] = e[2] = e[3] = e[4] = 0; e[5] = c; e[6] = sn; e[7] = e[8] = 0; e[9] = -sn; e[10] = c; e[11] = 0; e[12] = T[1]; e[13] = T[2]; e[14] = T[3]; e[15] = 1;
}
// (every vertex by the bone k, whatever its shapes had there: withAttr alone leaves a ribBand's own 0)
const piece = (list, k) => { const g = mergeX(list); g.deleteAttribute('aK'); return withAttr(g, 'aK', k); };

const WEDGE_A = Math.PI - cA, WY = -Math.cos(cA), WZ = Math.sin(cA);         // (the wedge lies in the gap between ring and idler, its tip to the nip)
const LAMP = [GX - 0.36, 1.86, -2.52];

// ---- the drum's shapes, one segment about its axle (instanced six times; made once for all stairs)
function shapes(g) {
  if (g.stepPad) return;
  const pads = [], lips = [], light = [], pads0 = [];
  const top = [[0, 0], [0, -0.16], [-0.026, -0.16], [-0.018, 0]];                          // (thin, and open behind: room for the toe of a shoe over each)
  const n = Math.ceil((ARC1 - ARC0) / PITCH) + 1;
  for (let i = 0; i < n; i++) {
    const th = ARC0 + i * PITCH;
    // built as the step underfoot (level, its lip on R), then turned to its place; worn hollow in the middle by feet
    const y = Math.sin(TH0) * R, z = Math.cos(TH0) * R, put = (s) => s.rotateX(-(th - TH0));
    const path = [[-0.445, y + 0.012, z], [0, y - 0.012, z + 0.004], [0.445, y + 0.012, z]];
    pads.push(put(sweep(path, 1, { profile: top, nseg: 2, up: [0, 1, 0] })));
    lips.push(put(sweep(path.map((p) => [p[0], p[1] - 0.012, p[2] + 0.004]), (t) => 0.014 - 0.003 * Math.sin(t * Math.PI), { radial: 3, nseg: 2 })));
    light.push(put(sweep(path.map((p) => [p[0] * 0.92, p[1], p[2] - 0.045]), 0.009, { radial: 3, nseg: 2 })));    // (a lit groove behind the lip: it shows from both sides of the drum)
    if (i % 3 === 0) pads0.push(put(sweep([path[0], path[2]], 1, { profile: [[0.01, 0.01], [0, -0.2], [-0.06, 0]], nseg: 1, up: [0, 1, 0] })));
  }
  const A0 = FLOOR - 0.12, core = (seg) => cyl(CORE, CORE, 0.92, seg, [0, 0, 0], [0, 0, Math.PI / 2], true, A0, Math.PI - 2 * A0);
  pads.push(core(16)); pads0.push(core(6));
  const rim = pathArc([0, 0, 0], CORE + 0.05, A0, Math.PI - A0, 16, 'y').map((p) => [0, p[2], p[0]]);     // (an arc about x)
  for (const s of [-1, 1]) lips.push(sweep(rim.map((p) => [s * 0.452, p[1], p[2]]), 0.034, { radial: 4, nseg: 7 }));
  g.stepPad = merge(pads); g.stepPadFar = merge(pads0); g.stepLip = merge(lips); g.stepLight = merge(light);
  // the ring's teeth over the floor (turned by less than a tooth, as the drum by less than a step)
  const ring = [], m = Math.ceil((ARC1 - ARC0) / (TAU / RT)) + 1;
  for (let i = -1; i <= m; i++) ring.push(tooth(RING, 0.14).rotateX(-(ARC0 + i * TAU / RT)));
  ring.push(sweep(pathArc([0, 0, 0], RING - 0.08, A0, Math.PI - A0, 20, 'y').map((p) => [0, p[2], p[0]]), 0.055, { radial: 6, nseg: 16 }));
  // the line shaft: fluted and twisted, so its turning shows, with its wheel of teeth and a knuckle at every clamp
  const L = SHAFT_X - GX;
  const sh = [toothed(SR, ST, 0.13, 1, 0, A_SH), sweep([[0, 0, 0], [L / 2, 0, 0], [L, 0, 0]], 0.062, { profile: RIBBED(3, 0.5), radial: 9, nseg: 20, twist: 2.4, cap: true })];
  sh.push(boneKnot([L - 0.02, 0, 0], 0.105, { q: 0.55, seed: 61 }));                  // (its far end: a joint for the shaft in the column)
  for (const x of [1.4, 2.9, 4.6]) sh.push(torus(0.07, 0.026, [x - GX, 0, 0], [0, Math.PI / 2, 0], 5, 10));
  // the inlay of the rail: threads of light toward its two ends, never across her, a stall each
  g.stepInlay = merge([0, 1, 2, 3, 4, 5].map((i) => merge([-1, 1].map((sd) => sweep([[i + sd * 0.375, 0.004, 0.012], [i + sd * 0.42, -0.012, 0.0], [i + sd * 0.465, -0.028, -0.016]], 0.007, { radial: 3, nseg: 3 }))).translate(0, FEET + RAIL.y + 0.012, RAIL.z - 0.062)));
  // the moving pieces of the works, two draws (SKIN). Bone: 0 the ring, 1 the idler, 2 the shaft with its wheel, 3 the wedge (a broken claw driven in
  // between ring and idler from the works side), 4 the keels of the cover. Chitin: 0 the cover's scutes, 1 the thread of grease
  const wedge = [ribBand([[0, -0.12, 0], [0, 0.12, 0.02], [0, 0.32, 0.04], [0, 0.46, 0.0]], 0.075, { q: 0.75, radial: 8, segs: 12, tip: 0.3, head: 0.95, up: [1, 0, 0] }), cyl(0.012, 0.075, 0.3, 5, [0, -0.16, 0], [Math.PI, 0, 0.1])];
  // the cover lies before the nip, on the outer side: pointed scutes round the idler's axle, one over the other, so it goes up by turning about it
  const lid = [], keels = [], nip = cA + Math.PI;
  for (let i = 0; i < 5; i++) {
    const a = nip + (i - 2) * 0.27, x = -0.115 - 0.012 * (i % 2), p = (q, o) => [x - o, Math.sin(a) * q, Math.cos(a) * q], len = [0.13, 0.19, 0.25, 0.2, 0.12][i];
    lid.push(ribBand([p(IR - 0.3, 0.0), p(IR - 0.14, 0.03), p(IR + 0.04, 0.03), p(IR + len, -0.01)], 0.105, { q: 0.6, k: 0.2, radial: 6, segs: 12, tip: 0.16, head: 0.8, up: [0, Math.cos(a), -Math.sin(a)] }));
    keels.push(ribBand([p(IR - 0.32, 0.012), p(IR - 0.14, 0.05), p(IR + 0.04, 0.05), p(IR + len + 0.03, 0)], 0.018, { q: 0.45, radial: 5, segs: 9, tip: 0.3, up: [1, 0, 0] }));
  }
  keels.push(sweep([0, 1, 2, 3, 4, 5, 6].map((i) => { const a = nip + (i - 3) * 0.23; return [-0.12, Math.sin(a) * (IR - 0.3), Math.cos(a) * (IR - 0.3)]; }), 0.028, { radial: 5, nseg: 8, cap: true }));
  const grease = sweep([[0, 0, 0], [-0.03, -0.12, 0.02], [-0.02, -0.3, -0.02], [-0.045, -0.52, 0.015], [-0.03, -0.8, 0.0]], (t) => 0.022 - 0.012 * t + 0.012 * Math.exp(-(((t - 0.93) / 0.05) ** 2)), { radial: 5, nseg: 12, cap: true });
  g.stepWorks = mergeX([piece([merge(ring)], 0), piece([toothed(IR, IT, 0.13, 1, 5, A_IDL)], 1), piece([merge(sh)], 2), piece([mergeX(wedge)], 3), piece([mergeX(keels)], 4)]);
  g.stepCover = mergeX([piece(lid, 0), piece([grease], 1)]);
  g.stepLeaf = leaf();
  g.stepLamp = cyl(0.03, 0.022, 0.085, 6);
}

const FAR_SIDE = { unjam: ['tap', [-2.14, 1.25, -2.5], null], restart: ['tap', [-2.14, 1.25, -2.5], null], _: ['tend', [-2.14, 1.0, -2.5]] };

const pad24 = (list) => { const out = list.slice(); while (out.length < 24) out.push(list[list.length - 1]); return out; };
const POW10 = [1, 10, 100, 1000, 10000, 100000];

const KIND = {
  tier: 'hero', far: true, ownGlow: true,
  at: [0.2, 1.2, -3.5], low: 0,                     // (what is under 0 stands in the floor's blocks)
  origin: [1, FEET, -3.5],                          // (tile.g.ax: the middle of the six places)
  seats: [0, 1, 2, 3, 4, 5].map((i) => [1, FEET, -6 + i, Math.PI / 2]), pose: 'stepmill',
  standin: { on: 'walk', off: 'sag', night: 'walk', mix: [['resist', 0.1], ['slump', 0.15]] },
  crown: { at: [0.45, 2.5, 0], follow: 'z', n: 1, slack: 1.08 },
  demo: { st: { w: 0.9, jam: 0, stall: 0, n: 6, c: 999999, box: 0 }, st2: { w: 0.72, jam: 0, stall: 4, n: 6, c: 969049, box: 0 }, occ: 6 },
  reads: ['w', 'jam', 'stall', 'n', 'c', 'box'],
  budget: { draws: 12, drawsFar: 4, tris: 30000 },
  view: [1.4, 10.5, 0.2, -2.55, 2.55], detail: [0.5, 1.0, -3.0, 3.0, -1.75, 0.3], cam: [10, 3, -0.15],
  beacons: [[0.2, 1.6, -3.5, 1.5, 'glow', (d) => (0.35 + 0.65 * (d.vis && d.vis.s ? d.vis.s[4] : 0)) * d.glowK]],
  pick: [[-2.5, 0, -7, 1.7, 3.1, 0.6]],
  service: { unjam: ['lever', [1.72, 1.18, -2.72]], restart: ['lever', [1.72, 1.18, -2.72]], _: ['tend', [1.6, 0.85, -2.6]] },     // (the brake, below)
  // the second drum of a labour hive has its stand on the drum's far side: there the Wright works at a rib's foot, whose tendon is the brake's
  layoutOf(dev) { return dev.g && dev.g.var === 1 ? { service: FAR_SIDE } : null; },
  sound: { r: 26 },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], sinew = [], glow = [];
    // the spine: up out of the axle's block, along over the ribs, thinning to the shaft's end
    if (far) bone.push(sweep(SPINE, 0.12, { radial: 5, nseg: 14 }));
    else {
      bone.push(vertebralArch(SPINE, { q: 0.5, pitch: 0.5, scale: (t) => 0.8 + 0.42 * Math.sin(Math.PI * Math.min(1, t * 1.15)), vert: { r: 0.09, h: 0.16, proc: 0.2, trans: 0.1, artic: true }, back: [0, 1, 0.15] }));
      chitin.push(sweep(SPINE, 0.075, { radial: 5, nseg: 24 }));
    }
    // the ribs, their struts, and the web between them: the stalls' walls (a slight belly, so that they are grown and not cut)
    for (let k = 0; k <= N; k++) {
      const x = k - 0.5, rib = ribPath(x, k), st = strutPath(x);
      // (its back half, behind the climbers, is wrapped in hide: the bone comes out of it over their heads)
      const w = RIB_W[k], o = { q: far ? 0.45 : 0.75, radial: 8, keelSide: k % 2 ? 1 : -1, up: [1, 0, 0], aK: k };
      (far ? chitin : sinew).push(ribBand(rib.slice(0, 5), w * 1.12, { ...o, maxSegs: 10, tip: 0.8, head: 1.5 }));
      (k % 2 && !far ? sinew : bone).push(ribBand(rib.slice(3), w, { ...o, maxSegs: 12, tip: 0.6, head: 1.1 }));
      if (!far) {
        sinew.push(ribBand(st, 0.045, { q: 0.7, maxSegs: 11, radial: 6, tip: 0.6, k: 0.3, up: [0, 0.5, 1] }));
        bone.push(boneKnot([x, 0.02, 0.48], 0.125, { q: 0.45, seed: 30 + k, sy: 0.7 }));
        bone.push(boneKnot([x, 2.9, -1.16], 0.12, { q: 0.5, seed: 50 + k, sx: 0.8 }));
        sinew.push(tendonWrap(rib, 0.33, 0.37, 0.075, { q: 0.35, turns: 1.6, a0: k }));
      }
      const a = rib.slice(0, 5), b = st.slice(0, 5);
      // (the wall is flat: a broad woman's sleeves have a finger's room on either side of her; its seams are cords)
      if (!far) for (const [u, v] of [[0.2, 0.16], [0.4, 0.38], [0.7, 0.7], [0.84, 0.86]]) {
        const P = alongPath(a, u), Q = alongPath(b, v);
        sinew.push(sweep([P, [x, (P[1] + Q[1]) / 2 - 0.07, (P[2] + Q[2]) / 2], Q], (t) => 0.011 + 0.012 * Math.abs(2 * t - 1) ** 3, { radial: 3, nseg: 4 }));
      }
      if (!far) chitin.push(wall(x, a, b, false), wall(x, a, b, true));
      else for (const flip of [false, true]) chitin.push(webbing(a, b, { q: 0.45, nu: 8, nv: 3, sag: 0, ties: 0, flip }));
      if (!far) glow.push(sweep(st.slice(0, 5).map((p) => [p[0], p[1] + 0.05, p[2] + 0.045]), 0.007, { radial: 3, nseg: 6 }));
    }
    // the drum's two cheeks: domed shells over its open ends, rayed with bone
    for (const s of [-1, 1]) {
      const X = s < 0 ? -0.56 : 5.56;
      const dome = latheX([[R - 0.95, 0.15], [R - 0.45, 0.1], [R - 0.12, 0.04], [R + 0.045, -0.03]], { q: far ? 0.45 : 1, seg: 16, arc: Math.PI - 2 * FLOOR + 0.24, a0: FLOOR - 0.12 });
      // (turned from +y to the row's -x or +x; the arc from her side over the top)
      dome.applyMatrix4(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 1, 0), new THREE.Vector3(s, 0, 0), new THREE.Vector3(0, 0, 1)).setPosition(X, AY, AZ));
      if (s > 0) { const ix = dome.index; for (let i = 0; i < ix.count; i += 3) { const t = ix.getX(i); ix.setX(i, ix.getX(i + 1)); ix.setX(i + 1, t); } }
      chitin.push(dome);
      if (far) continue;
      for (let i = 0; i < 7; i++) {
        const th = FLOOR + 0.12 + i * (Math.PI - 2 * FLOOR - 0.24) / 6, p = (r, o) => { const c = at(th + (r - 1) * 0.12, r); return [X + s * o, c[0], c[1]]; };
        bone.push(ribBand([p(R - 0.8, 0.14), p(R - 0.45, 0.115), p(R - 0.17, 0.06), p(R + 0.05, 0.0)], 0.05, { q: 0.5, radial: 6, segs: 8, tip: 0.45, up: [s, 0, 0] }));
      }
      const rim = []; for (let i = 0; i <= 12; i++) { const c = at(FLOOR - 0.02 + i * (Math.PI - 2 * FLOOR + 0.04) / 12, R + 0.049); rim.push([X + s * 0.01, c[0], c[1]]); }
      sinew.push(sweep(rim, 0.05, { radial: 6, nseg: 18, knot: 0.3 }));
    }
    // over the drum's back, where nobody climbs, the pit's lip has grown up into scutes of hide, big ones between the ribs and small ones over the gaps
    for (let k = 0; k < (far ? 6 : 13); k++) {
      const big = far || k % 2 === 1, i = far ? k : (k - 1) / 2, x = big ? i : k / 2 - 0.5, top = big ? 2.02 + 0.07 * Math.sin(k * 2.7) : 2.3 + 0.05 * Math.sin(k * 1.9), th1 = Math.PI - FLOOR + 0.04;
      const pts = [0, 0.33, 0.66, 1].map((u) => { const c = at(th1 + (top - th1) * u, R + (big ? 0.06 : 0.1) + 0.045 * Math.sin(u * Math.PI)); return [x + 0.03 * Math.sin(k * 3.1) * u, c[0], c[1]]; });
      (big ? sinew : chitin).push(ribBand(pts, big ? 0.44 : 0.2, { q: far ? 0.45 : 0.62, k: 0.09, keel: 0.7, radial: 8, segs: 9, tip: 0.13, head: 0.75, up: [1, 0, 0] }));
    }
    // the lips of the pit: a low ridge of plates before their feet's heels and beyond the drum
    for (const [z, sd] of [[0.43, 3], [AZ - R * Math.cos(FLOOR) - 0.1, 8]]) {
      chitin.push(sweep([[-0.7, 0, z], [1, 0.01, z + 0.02], [2.5, 0, z - 0.02], [4, 0.01, z + 0.02], [5.7, 0, z]], 0.075, { q: far ? 0.4 : 1, radial: 6, segs: 4, profile: FLAT(1.5) }));
      if (!far) bone.push(knuckles([[-0.6, 0.05, z], [2.5, 0.055, z], [5.6, 0.05, z]], { q: 0.6, r: 0.045, pitch: 0.56, seed: sd }));
    }
    // the rail at their hands: a long bone a stall, a knot at each strut; the loops hang from it where the pose holds them
    const ry = FEET + RAIL.y, rz = RAIL.z;
    if (far) bone.push(sweep([[-0.5, ry, rz], [5.5, ry, rz]], 0.035, { radial: 4, nseg: 1 }));
    for (let i = 0; i < N && !far; i++) {
      bone.push(sweep([[i - 0.5, ry - 0.05, rz - 0.11], [i - 0.26, ry + 0.005, rz - 0.035], [i, ry + 0.02, rz - 0.04], [i + 0.26, ry + 0.005, rz - 0.035], [i + 0.5, ry - 0.05, rz - 0.11]],
        (t) => 0.02 + 0.02 * Math.pow(Math.abs(2 * t - 1), 5) + 0.007 * Math.cos((t - 0.5) * 4 * TAU), { radial: 6, nseg: 14 }));
      for (const s of [-1, 1]) sinew.push(torus(0.046, 0.012, [i + s * RAIL.x, ry - 0.005, rz], [0, Math.PI / 2, 0], 3, 9), cyl(0.034, 0.034, 0.05, 6, [i + s * RAIL.x, ry + 0.02, rz - 0.02], [0, 0, Math.PI / 2]));
      // what the crown's cable comes out of: a stalk off the spine over her, ending in a bud
      sinew.push(sweep([[i, 2.96, -1.14], [i, 2.92, -0.86], [i, 2.72, -0.62], [i, 2.55, -0.55]], (t) => 0.042 - 0.014 * t, { radial: 5, nseg: 8 }));
      bone.push(boneKnot([i, 2.52, -0.55], 0.055, { q: 0.5, seed: 70 + i }));
      glow.push(torus(0.05, 0.008, [i, 2.485, -0.55], [Math.PI / 2, 0, 0], 3, 8));
    }
    // the brake: a long bone behind the stalls, where the Wright's place is, its tendon up the rib to the shaft
    if (!far) {
      bone.push(longBone([1.54, 0.3, 0.56], [1.72, 1.2, 0.72], { q: 0.62, r: 0.034, seed: 41 }), boneKnot([1.52, 0.28, 0.54], 0.085, { q: 0.55, seed: 42 }),
        ribBand([[1.7, 1.12, 0.71], [1.74, 1.24, 0.76], [1.68, 1.33, 0.7], [1.58, 1.33, 0.6]], 0.05, { q: 0.6, radial: 6, segs: 7, tip: 0.3 }));
      sinew.push(sweep([[1.6, 0.62, 0.63], [1.56, 1.6, 0.6], [1.54, 2.5, 0.12], [1.52, 2.72, -0.9], [1.52, SH[0], SH[1]]], 0.017, { radial: 4, nseg: 14 }));
    }
    if (!far) for (const x of [-0.5, 5.5]) bone.push(boneKnot([x, ry - 0.05, rz - 0.11], 0.06, { q: 0.45, seed: 90 }));      // (the rail's two ends)
    // the axle's end: the hull the spine roots in. Banded chitin, closed at both ends; scutes and claws of two sizes over it, the claws in the pit's lip
    chitin.push(tubeGrid([[HX, 0, HZ0], [HX, 0, (HZ0 + HZ1) / 2], [HX, 0, HZ1]], (t, a) => hullR(t, a), { q: 1, radial: far ? 10 : 18, up: [0, 1, 0],
      ts: far ? [0, 0.02, 0.15, 0.5, 0.66, 0.97, 1] : [0, 0.004, 0.02, 0.06, 0.109, 0.112, 0.16, 0.22, 0.225, 0.28, 0.331, 0.335, 0.39, 0.442, 0.446, 0.5, 0.553, 0.557, 0.61, 0.664, 0.668, 0.72, 0.775, 0.779, 0.83, 0.886, 0.89, 0.94, 0.98, 0.996, 1] }));
    if (!far) {
      const X = GX - 0.27;
      bone.push(ribBand([H(0.52, -0.1, -0.05), [X + 0.02, 1.2, IDL[1] + 0.32], [X + 0.02, IDL[0], IDL[1]], [X, 2.05, -2.26], [X, SH[0], SH[1]], [X - 0.02, 2.85, -1.6], [X - 0.05, 2.92, -1.14]], 0.08, { q: 0.8, radial: 8, tip: 0.8, up: [1, 0, 0] }));
      bone.push(boneKnot([X, IDL[0], IDL[1]], 0.11, { q: 0.6, seed: 5 }), boneKnot([X, SH[0], SH[1]], 0.1, { q: 0.6, seed: 6 }));
      sinew.push(rootFlare([HX, 1.06, -0.98], [0, 1, 0], 0.17, { q: 0.55, seed: 4, spread: 2.7, h: 0.34, roots: 6 }));
      bone.push(cyl(0.045, 0.045, 0.4, 8, [GX - 0.12, IDL[0], IDL[1]], [0, 0, Math.PI / 2]));
      // (big scutes lap over its outer flank, one over the next; between them thin claws from the root down into the floor)
      for (let i = 0; i < 6; i++) {
        const t = 0.1 + i * 0.155, up = i < 3 ? -0.3 : -0.12, pt = (a, d, dt) => H(clampU(t + dt), a, d);
        sinew.push(ribBand([pt(-1.62, 0.02, 0), pt(-1.25, 0.05, 0.012), pt(-0.8, 0.055, 0.03), pt(up, 0.02, 0.05)], 0.2, { q: 0.62, k: 0.13, keel: 0.8, radial: 8, segs: 10, tip: 0.12, head: 0.9, up: [0, 0, 1] }));
        const u = t - 0.07, foot = H(u, -1.5, 0.16);
        (i % 2 ? bone : chitin).push(ribBand([[foot[0], -0.04, foot[2]], H(u, -1.32, 0.075), H(u + 0.005, -0.85, 0.06), H(u + 0.02, i < 4 ? -0.35 : -0.5, 0.03)], 0.05 + 0.02 * (i % 2), { q: 0.6, radial: 6, segs: 10, tip: 0.3, head: 1.7 }));
      }
      for (const a of [-1.1, -0.4, 0.35]) bone.push(ribBand([[HX + Math.sin(a) * 0.6, -0.04, HZ1 - 0.17], H(0.985, a * 0.95, 0.05), H(0.9, a * 0.85, 0.045), H(0.8, a * 0.6, 0.02)], 0.05, { q: 0.6, radial: 6, segs: 10, tip: 0.3, head: 1.5, up: [1, 0, 0] }));
      // the lamp over the gear box: a cage of four claws on the arm of the spine
      const lp = LAMP;
      for (let i = 0; i < 4; i++) { const a = i * TAU / 4 + 0.4, p = (rr, y) => [lp[0] + Math.cos(a) * rr, lp[1] + y, lp[2] + Math.sin(a) * rr]; bone.push(ribBand([p(0.02, 0.1), p(0.055, 0.05), p(0.058, -0.03), p(0.012, -0.095)], 0.012, { q: 0.45, radial: 5, segs: 14, tip: 0.4 })); }
      sinew.push(sweep([[X + 0.01, 2.05, -2.26], [(X + lp[0]) / 2 - 0.03, 2.08, (lp[2] - 2.26) / 2], [lp[0], lp[1] + 0.17, lp[2]], [lp[0], lp[1] + 0.09, lp[2]]], 0.016, { radial: 5, nseg: 8 }));
      // the shaft's clamps, hung from the ribs
      for (const x of [1.5, 4.5]) bone.push(boneClamp([[x - 0.3, SH[0], SH[1]], [x + 0.3, SH[0], SH[1]]], 0.5, 0.085, { q: 0.45, to: [x, 2.84, -1.8] }));
    }
    const base = { bone, chitin, glow };
    if (!far) base.sinew = sinew;
    if (far) { bone.push(sweep([[GX, SH[0], SH[1]], [SHAFT_X, SH[0], SH[1]]], 0.065, { radial: 4, nseg: 1 })); delete base.glow; }
    for (const k in base) base[k] = [(k === 'glow' ? merge : mergeX)(base[k]).applyMatrix4(M_ROW)];
    return { base };
  },

  build(D, dev, v) {
    const S = D.S, g = S.g;
    shapes(g);
    v.row = new THREE.Group(); v.row.position.set(1, 0, -1); v.row.rotation.y = Math.PI / 2; v.grp.add(v.row);
    const near = D._nearGroup(v, v.row);
    v.pads = D._inst(g.stepPad, S.m.chitin, dev.u, N, v.row); D._farGeo(v, v.pads, g.stepPadFar);
    v.lips = D._inst(g.stepLip, S.m.sinew, dev.u, N, near);
    v.leaf = D._inst(g.stepLeaf, S.m.chitin, dev.u, N + 1, near); v.push = new Float64Array(N + 1); v.lean = new Float64Array(N + 1);
    for (let k = 0; k <= N; k++) v.leaf.setMatrixAt(k, D._m.makeTranslation(k - 0.5, 0, 0));
    v.lightC = setHex(new THREE.Color(), '#a8ffc0'); v.lightHex = '';
    v.lightU = { uColor: v.lightC, uI: 0.99 }; v.lights = D._inst(g.stepLight, S.m.glow, v.lightU, N, near, true);
    v.railC = setHex(new THREE.Color(), '#d8c8a0'); v.railHex = '';
    v.railU = { uColor: v.railC, uI: 0.01 }; v.rail = D._mesh(g.stepInlay, S.m.glow, v.railU, near);
    v.bones = [0, 1, 2, 3, 4].map(() => new THREE.Matrix4()); v.bonesC = [new THREE.Matrix4(), new THREE.Matrix4()];
    v.works = D._mesh(g.stepWorks, S.m.mv('bone', 'SKIN'), { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uBones: pad24(v.bones) }, near);
    v.cover = D._mesh(g.stepCover, S.m.mv('chitin', 'SKIN'), { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0, uBones: pad24(v.bonesC) }, near);
    v.works.frustumCulled = v.cover.frustumCulled = false;
    v.lampU = { uColor: setHex(new THREE.Color(), '#ffb45a'), uI: 0.01 }; v.lamp = D._mesh(g.stepLamp, S.m.glow, v.lampU, near); v.lamp.position.set(LAMP[0], LAMP[1], LAMP[2]);
    v.g = new Float64Array(7);                          // [teeth gone by, the shaft's own turn beyond them, how far out it is drawn, its speed, the cover, the grease, how much of its light the stair has]
    v.a = new Float64Array(N); v.n = new Float64Array(N); v.w = new Float64Array(N); v.li = new Float64Array(N);
    for (let i = 0; i < N; i++) { v.a[i] = ((dev.seed % 97) * 0.13 + i * 0.37) % 1 * PITCH; v.w[i] = 0.01; }
    v.s = new Float64Array(5);                          // [speed, -, wedge, kick, how much of it climbs]
    v.steps = 0; v.heard = 0;
  },

  frame(D, dev, v, f) {
    const st = dev.st, s = v.s, dt = f.dt, jam = c01(st.jam), stall = num(st.stall) | 0;
    // live: 1 running, 0 switched off or without power (no `on` in the tile yet: it runs); every motor and light goes by it
    const live = st.on !== false ? c01(dev.pw * 5) : 0, lit = (0.25 + 0.75 * live) * dev.glowK;
    v.gdv.uI += glowStep(0.8 * lit - v.gdv.uI);
    const want = jam > 0.5 ? 0 : num(st.w) * live;
    s[0] += (want - s[0]) * (1 - Math.exp(-dt * (jam > 0.5 ? 2.2 : 1.6)));        // (a wedged drum comes to rest in two seconds: never a jerk)
    s[2] += (jam - s[2]) * (1 - Math.exp(-dt * 6));
    s[3] *= Math.exp(-dt * 3);
    const v0 = PACE / W_HIVE;                                                 // m/s of the lips for a unit of st.w
    if (dev.cfg.drum !== v.lightHex) { v.lightHex = dev.cfg.drum; setHex(v.lightC, v.lightHex, '#a8ffc0'); }
    if (dev.cfg.rail !== v.railHex) { v.railHex = dev.cfg.rail; setHex(v.railC, v.railHex, '#d8c8a0'); }
    // the six segments: slot i stands at x = 5 - i of the row
    const M = D._m, C = D._col, occ = dev.occ;
    const shake = s[3] * 0.012 * Math.sin(f.t * 37);
    // her own pace: her digit of st.c is how hard she climbs; how far the drum has taken up its speed is the same for all six
    const code = st.c === undefined ? 999999 : num(st.c) | 0;
    let act = 0, n = 0, sum = 0;
    for (let i = 0; i < N; i++) { const d = Math.floor(code / POW10[i]) % 10; if (occ[i] && d > 0 && !((stall >> i) & 1)) { n++; sum += d / 9; } }
    const spin = n > 0 ? Math.min(1, s[0] / (W_HIVE * sum / n)) : 0;
    for (let i = 0; i < N; i++) {
      const on = occ[i] && !((stall >> i) & 1) ? 1 : 0;
      const own = on * W_HIVE * spin * (Math.floor(code / POW10[i]) % 10) / 9;
      v.w[i] += (own - v.w[i]) * (1 - Math.exp(-dt * 3.5));
      const da = v.w[i] * v0 / R * dt;
      v.a[i] += da;
      if (v.a[i] >= PITCH) { v.a[i] -= PITCH; v.n[i] = (v.n[i] + 1) % 2; if (f.full) v.steps++; }
      const go = v.w[i] / W_HIVE;
      act += go;
      // a turn about x written out: the lips come DOWN on her side (the angle from her side over the top shrinks)
      const a = v.a[i] + shake, c = Math.cos(a), sn = Math.sin(a), e = M.elements;
      e[0] = 1; e[1] = 0; e[2] = 0; e[3] = 0; e[4] = 0; e[5] = c; e[6] = sn; e[7] = 0; e[8] = 0; e[9] = -sn; e[10] = c; e[11] = 0;
      e[12] = N - 1 - i; e[13] = AY; e[14] = AZ; e[15] = 1;
      v.pads.setMatrixAt(i, M);
      if (!f.full) continue;
      v.lips.setMatrixAt(i, M); v.lights.setMatrixAt(i, M);
      const L = (occ[i] ? 0.22 + 0.6 * go : 0.08) * lit;
      v.li[i] += glowStep(L - v.li[i]);
      C.r = C.g = C.b = v.li[i];
      v.lights.setColorAt(i, C);
    }
    v.pads.instanceMatrix.needsUpdate = true;
    act /= N;
    s[4] += (act - s[4]) * (1 - Math.exp(-dt * 2));
    if (!f.full) return;
    v.lips.instanceMatrix.needsUpdate = true; v.lights.instanceMatrix.needsUpdate = true; v.lights.instanceColor.needsUpdate = true;
    v.railU.uI += glowStep(0.4 * lit - v.railU.uI);
    v.lightU.uI += glowStep(0.25 + 0.75 * live - v.lightU.uI);
    v.g[6] = lit; this.gears(dev, v, f);
    const lean = v.lean, push = v.push; lean.fill(0);
    for (let i = 0; i < f.occ.length; i++) {
      const m = D._model(f.occ[i]), x = N - 1 - num(f.occ[i].last.hold.s);
      D._raise(m, live > 0.5 ? 0.42 : 0.14);           // (the grooves light her from below and before her)
      if (!m || !m.dims || !(x >= 0 && x < N)) continue;
      const B = m.dims.B, wide = (B.chestW / 2 + B.armW) * m.dims.s - LEAF;
      if (wide > 0) { lean[x] -= wide; lean[x + 1] += wide; }                    // (two broad neighbours: it hangs between them)
    }
    let moved = 0;
    for (let k = 0; k <= N; k++) {
      const d = (lean[k] - push[k]) * (1 - Math.exp(-dt * 6));
      if (Math.abs(d) < 1e-5) continue;
      push[k] += d; moved = 1; M.identity(); M.elements[12] = k - 0.5 + push[k]; v.leaf.setMatrixAt(k, M);
    }
    if (moved) v.leaf.instanceMatrix.needsUpdate = true;
  },

  // the works at the axle's end. Everything that turns goes by one count of teeth (g[0]); the unshipped shaft runs down by itself and is brought
  // round to the next tooth as it is shipped again
  gears(dev, v, f) {
    const g = v.g, lit = g[6], s = v.s, dt = f.dt, box = num(dev.st.box) | 0, slipped = (box >> 1) & 1, B = v.bones, per = TAU / ST;
    const rate = s[0] / W_HIVE * PACE / R * RT / TAU;                                          // teeth a second
    g[0] = (g[0] + rate * dt) % ROUND;
    g[2] += (slipped - g[2]) * (1 - Math.exp(-dt * 2.2));
    if (slipped) { g[3] += (0 - g[3]) * (1 - Math.exp(-dt * 0.5)); g[1] += (g[3] - rate) * per * dt; }     // (the wheel's speed, teeth a second, dies away)
    else { const off = g[1] - Math.round(g[1] / per) * per; g[3] = rate; g[1] = Math.round(g[1] / per) % ST * per + off * Math.exp(-dt * 5); }
    // a wedge driven in: ring and idler start back against it, shudder and stand
    const kick = s[3] * s[3] * (0.05 * Math.cos(f.t * 23) + 0.075), back = kick + s[2] * 0.012 * Math.sin(f.t * 29) * Math.min(1, s[0] * 4);
    const q = g[0] * TAU;
    T[0] = (g[0] % 1) * TAU / RT + back; T[1] = GX; T[2] = AY; T[3] = AZ; turnAt(B[0]);
    T[0] = -(q + back * RT) / IT; T[1] = GX; T[2] = IDL[0]; T[3] = IDL[1]; turnAt(B[1]);
    T[0] = (q + back * RT) / ST + g[1]; T[1] = GX - OUT * g[2]; T[2] = SH[0]; T[3] = SH[1]; turnAt(B[2]);
    T[0] = WEDGE_A; T[1] = GX; T[2] = NIP[0] - WY * (1.05 - 0.45 * s[2]); T[3] = NIP[1] - WZ * (1.05 - 0.45 * s[2]); turnAt(B[3]);
    if (s[2] < 0.03) B[3].elements[0] = B[3].elements[5] = B[3].elements[10] = B[3].elements[6] = B[3].elements[9] = 0;      // (drawn as nothing)
    // the cover goes up round the idler's axle, behind its own claw; the grease lets itself down as long as it is open
    g[4] += ((box & 1) - g[4]) * (1 - Math.exp(-dt * 2.6));
    g[5] += ((box & 1 && g[4] > 0.5 ? 1 : 0) - g[5]) * (1 - Math.exp(-dt * (box & 1 ? 0.9 : 3)));
    T[0] = 1.75 * g[4] + 0.03 * s[3] * Math.sin(f.t * 41); T[1] = GX; T[2] = IDL[0]; T[3] = IDL[1]; turnAt(B[4]);
    v.bonesC[0].copy(B[4]);
    T[0] = 0; T[1] = GX - 0.1; T[2] = NIP[0] - 0.02; T[3] = NIP[1]; turnAt(v.bonesC[1]);
    const e = v.bonesC[1].elements; e[0] = e[10] = Math.min(1, g[5] * 3); e[5] = g[5];
    v.lampU.uI += glowStep(((box >> 2) & 1 ? 0 : 0.7 * lit) - v.lampU.uI);
    // the whole stair shivers for the half second the wedge takes the drum
    v.grp.position.y = dev.oy + 0.007 * s[3] * s[3] * Math.sin(f.t * 47);
  },

  // her pace, and which step is under which foot: 0..1 as the step her left foot is on sinks from the next one's height to the floor's,
  // 1..2 for her right (EASE: person.js follows a pose about 0.08 s late, so she is told that much ahead)
  hx(D, dev, v, s, out) {
    const go = v && v.w ? PACE * v.w[s] / W_HIVE : 0;
    out.sp = go; out.ph = v && v.w ? v.n[s] + v.a[s] / PITCH + EASE * go / (R * PITCH) : 0;
  },

  onFx(D, dev, v, m) { if (v && m.kind === 'hollow_jam') v.s[3] = 1; },
};
export default KIND;

// its voice: the shaft's rumble under everything, and a paddle's knock as each step sinks past the lip (three a second at most)
export function sound(D, dev, au, k, f) {
  const c = au.ctx, v = dev.vis;
  if (!dev.snd) {
    const gain = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), lp = c.createBiquadFilter();
    gain.gain.value = 0; o.type = 'sawtooth'; o.frequency.value = 45; o2.type = 'triangle'; o2.frequency.value = 67.6; lp.type = 'lowpass'; lp.frequency.value = 120;
    o.connect(lp); o2.connect(lp); lp.connect(gain); gain.connect(au.master); o.start(); o2.start();
    dev.snd = { gain, nodes: [o, o2, lp, gain] };
  }
  const w = v && v.s ? c01(v.s[0] / W_HIVE) : 0;
  dev.snd.gain.gain.setTargetAtTime(0.06 * k * w, c.currentTime, 0.3);
  if (!v || v.steps === v.heard) return;
  if (f.t - (v.clunkT || -1) < 0.34) return;
  v.heard = v.steps; v.clunkT = f.t;
  const e = au.vol.effects;
  if (e > 0.01) au._burst(170 + (v.steps % 5) * 23, 0.09, 0.16 * k * num(dev.cfg.clunk, 0.6) / e, 3);
}
