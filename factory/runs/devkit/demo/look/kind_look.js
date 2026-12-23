// kind_look.js - the COMPOSITION demo of handbook section 06: "the Brooding Press". Verb: it PRESSES - two plates rise and fall
// under her palms, and a great black back crouched behind her breathes with them. One organism in the nine moves of 6.2:
// one mass (a beetle: black plates over an olive belly, on two rooted feet), one spine along its ridge (the pale contour that
// reads at 30 m), seven ribs that grip it, two forelimbs that carry the plates, a tail that carries her seat and rises to a spoon at her shoulder blades,
// one seam of light. Her pose is pose_demo.js (PLATE: the plates' top surface). Registered nowhere: draw it with sketch.py.
import * as THREE from 'three';
import { c01, sweep, ribBand, longBone, boneKnot, rootFlare, tendonWrap, conduit, carapace, spineColumn, plateX, knuckles, seatGeo } from './biomech.js';
import { seat, glowStep, pulseStep } from './kinds_common.js';
import { SEATS } from './poses.js';
import { PLATE } from './pose_demo.js';

const SEAT_Y = SEATS.seatN.h, PX = PLATE.x, PY = SEAT_Y + PLATE.y, PZ = PLATE.z;

// ---- MOVE 3, the mass: an arch of armour from floor to floor behind her, its hump off centre toward her left (t 0.42)
const BACK = [[-1.36, -0.04, 0.98], [-1.28, 0.62, 1.16], [-0.86, 1.22, 1.26], [-0.16, 1.5, 1.24], [0.56, 1.3, 1.22], [1.06, 0.78, 1.14], [1.3, 0.24, 1.0], [1.35, -0.04, 0.94]];
const C = new THREE.CatmullRomCurve3(BACK.map((p) => new THREE.Vector3(...p)), false, 'centripetal');
const R = (t) => 0.15 + 0.41 * Math.pow(Math.max(0, Math.sin(Math.PI * Math.pow(t, 0.86))), 1.25);      // 0.15 at the feet, 0.56 at the hump
// a point on the mass's skin: at the length t, a radians from its ridge round to its front (her side), d metres over the skin
const F0 = new THREE.Vector3(0, 0, -1);
function on(t, a, d = 0) {
  const P = C.getPointAt(t), T = C.getTangentAt(t), out = new THREE.Vector3().crossVectors(T, F0).normalize(), fr = new THREE.Vector3().crossVectors(out, T).normalize(), r = R(t) + d;
  if (fr.z > 0) fr.negate();
  return [P.x + r * (Math.cos(a) * out.x + Math.sin(a) * fr.x), P.y + r * (Math.cos(a) * out.y + Math.sin(a) * fr.y), P.z + r * (Math.cos(a) * out.z + Math.sin(a) * fr.z)];
}
const axis = (t) => C.getTangentAt(t).toArray();
// the belly under the plates, turned toward her and down (2.3 rad from the ridge): sinew, the middle value between lacquer and bone
const BA = 2.3, belly = (n) => Array.from({ length: n + 1 }, (_, k) => { const t = 0.07 + 0.86 * k / n; return on(t, BA, -0.45 * R(t)); });
const skin = (t, a, d) => { const r = R(t), b = Math.abs(a - BA), k = 0.55 * r * Math.sin(b), B = b < 1.3 && k < 0.72 * r ? 0.55 * r * Math.cos(b) + Math.sqrt(0.5184 * r * r - k * k) : 0; return on(t, a, Math.max(r * 1.05, B) - r + d); };

// ---- MOVE 4 and 7, the ribs: [t, how far round (rad), breadth]. Uneven steps, seven lengths, each from the ridge over the black
// plates and closed on the belly; none behind her head (x -0.4..0.35 stays a calm dark plate). The sixth broke once and is bound
const RIBS = [[0.165, 2.35, 0.05], [0.245, 2.0, 0.062], [0.325, 2.75, 0.074], [0.4, 1.3, 0.052], [0.625, 2.6, 0.07], [0.705, 1.15, 0.056], [0.785, 2.2, 0.052]];
const rib = ([t, a1]) => { const L = []; for (let k = 0; k <= 7; k++) { const u = k / 7; L.push(skin(t + 0.016 * Math.sin(u * 3), -0.12 + (a1 + 0.12) * u, 0.034 - 0.022 * u * u)); } return L; };

// ---- MOVE 5, the forelimbs: a hose from each foot of the arch round her at floor level to a knuckle before her, and the
// upright the plate stands on. Never nearer than 6 cm to her skirt's front (-0.52) or her knees
const limb = (s) => [on(s < 0 ? 0.12 : 0.9, 1.7, -0.05), [s * 1.24, 0.15, 0.42], [s * 1.08, 0.09, -0.2], [s * 0.72, 0.1, -0.66], [s * 0.4, 0.14, -0.72]];
const KNEE = (s) => [s * 0.36, 0.16, -0.7];

const KIND = {
  tier: 'standard', at: [0, 1.1, 0.4], far: true, batch: false,
  seats: [seat(0, SEAT_Y, 0)], pose: 'demo', standin: { on: 'work', off: 'watch', night: 'doze' },
  demo: { st: { load: 0.4 }, st2: { load: 1 }, occ: 1 }, reads: ['load'],
  budget: { draws: 7, drawsFar: 4, tris: 14000 },
  view: [1.0, 4.6, 0.1, 0.5, 2.5], detail: [0.05, 0.95, -0.3, 1.9, 0.55, 0.14], cam: [4.8, 1.7, -0.1],
  beacons: [[-0.5, 1.5, 0.75, 0.9, 'glow', (d) => (0.3 + 0.5 * c01(d.st.load)) * d.glowK]],
  pick: [[-1.6, 0, 0.55, 1.6, 2.1, 1.85], [-0.55, 0, -0.85, 0.55, 0.9, -0.55]],
  service: { oil: ['valve', [0.62, 0.62, -0.72]], _: ['tend', [-1.05, 1.1, 0.75]] },
  // her hands follow the plates: the same number for the pose (hold.pu) and the model
  hx(D, dev, v, s, out) { out.pu = v.s.up; },

  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], sinew = [], cart = far ? bone : [], glow = [];
    // the mass: bands of armour, a dark body inside so that no seam looks through
    chitin.push(carapace(BACK, R, { n: far ? 8 : 12, keel: 0.22, flare: 0.17, q: far ? 0.4 : 0.8 }), sweep(BACK, (t) => R(t) * 0.94, { radial: far ? 7 : 9, segs: 3, q: 1 }));
    // MOVE 2, the spine: on the ridge from foot to foot, thickest at the hump; its lower edge sunk in the armour
    const ridge = []; for (let k = 0; k <= 14; k++) ridge.push(on(0.05 + 0.9 * k / 14, -0.22, 0.012));
    if (far) bone.push(sweep(ridge, (t) => 0.05 + 0.05 * Math.sin(Math.PI * t), { radial: 5, segs: 5, knot: 0.3, q: 1 }));
    else {
      const sp = spineColumn(ridge, { q: 0.45, pitch: 0.33, scale: (t) => 0.75 + 0.85 * Math.sin(Math.PI * Math.pow(t, 0.86)), vert: { r: 0.1, h: 0.15, proc: 0.055, trans: 0.09 }, back: [0, 0.25, 1], discs: 0, seed: 4 });
      bone.push(sp.bone); sinew.push(sp.ligament);
    }
    // the ribs, every one from the ridge round the armour, its tip against it; the broken one splinted
    RIBS.forEach((r, i) => { const p = rib(r); bone.push(ribBand(p, r[2], { q: far ? 0.4 : 0.85, segs: 14, tip: 0.3, keel: 0.35, twist: 0.12, up: axis(r[0]), aK: i })); });
    const br = rib(RIBS[5]);
    if (!far) sinew.push(tendonWrap(br, 0.7, 0.93, 0.05, { q: 0.6, turns: 4 }));
    // MOVE 6, fused: a ridge of knuckles along ONE edge of the hump, knots where the ribs leave the spine
    if (!far) { const e = []; for (let k = 0; k <= 8; k++) e.push(on(0.4 + 0.2 * k / 8, 0.42, 0.012)); bone.push(knuckles(e, { r: 0.042, out: [0, 1, -0.4], q: 0.4, seed: 6 })); }
    // the belly: one segment for every plate, sunk between them
    const nb = far ? 8 : 12; sinew.push(carapace(belly(nb), (t) => 0.72 * R(0.07 + 0.86 * t), { n: nb, keel: 0, flare: 0.1, overlap: 0.15, radial: 12, q: far ? 0.4 : 0.6 }));
    // the feet: the arch grows out of the floor
    for (const s of [-1, 1]) chitin.push(rootFlare([s * 1.36, 0, s < 0 ? 0.98 : 0.94], [0, 1, 0], 0.16, { q: far ? 0.4 : 0.55, h: 0.3, spread: 2.3, roots: s < 0 ? 7 : 5, seed: 3 + s }));
    // the forelimbs: hose, knuckle, the sleeve its upright slides in
    for (const s of [-1, 1]) {
      const h = conduit(limb(s), (t) => (s < 0 ? 0.085 : 0.066) * (1 - 0.3 * t), { q: far ? 0.3 : 0.42, collarEvery: far ? 9 : s < 0 ? 0.8 : 0.6, flare: [1.1, 0.4], seed: 5 + s });
      chitin.push(h.sheath); if (h.collars) cart.push(h.collars);
      bone.push(boneKnot(KNEE(s), 0.1, { q: far ? 0.4 : 0.8, seed: 9 + s, sx: 1.15, sy: 1.2 }));
      chitin.push(carapace([KNEE(s), [s * 0.335, 0.36, -0.67], [s * 0.32, 0.52, -0.64]], (t) => 0.06 - 0.012 * t, { n: 4, keel: 0.1, q: far ? 0.4 : 0.5 }));
    }
    // MOVE 9, she sits IN it: a tail of the same spine rises under a hide pan (the library's heights), shifted back off her calves
    const tail = [[0, 0.06, 1.0], [0, 0.07, 0.62], [0.02, 0.12, 0.3], [0.01, 0.24, 0.1], [0, SEAT_Y - 0.1, 0.03]], pan = seatGeo('stool', { q: far ? 0.3 : 0.8 });
    pan.frame.dispose();
    sinew.push(pan.pad.scale(1.0, 1, 0.76).translate(0, 0, 0.022));             // z -0.155 .. +0.20: her calves before it, a long skirt behind it
    if (far) bone.push(sweep(tail, 0.07, { radial: 5, segs: 5, q: 1 }));
    else bone.push(spineColumn(tail, { q: 0.35, pitch: 0.24, scale: (t) => 1.15 - 0.4 * t, vert: { r: 0.07, h: 0.08, proc: 0.05, trans: 0.08 }, back: [0, -1, 0.3], discs: 0, seed: 8 }).bone);
    for (const [z, w, d] of [[-0.12, 0.21, 0.03], [-0.02, 0.25, 0.045], [0.09, 0.24, 0.04], [0.17, 0.19, 0.02]]) bone.push(ribBand([[-w, SEAT_Y - 0.045, z], [-w * 0.6, SEAT_Y - 0.06 - d, z + 0.01], [0, SEAT_Y - 0.075 - d, z + 0.02], [w * 0.6, SEAT_Y - 0.06 - d, z + 0.01], [w, SEAT_Y - 0.045, z]], 0.02, { q: far ? 0.4 : 0.7, up: [0, 0, 1], tip: 0.7, head: 1.0 }));
    if (!far) sinew.push(sweep(tail, 0.05, { radial: 5, segs: 6, q: 1 }));                     // (the cord its vertebrae are threaded on: no bone stands apart)
    // the same tail rises behind her, outside a long skirt (z >= 0.42 below y 0.84), to a spoon at her shoulder blades: her back
    // and nothing else (x +-0.17, y 0.375 .. 0.545 over the seat, its face at z 0.25: a tall broad woman leans on it, a small one has a hand's breadth to it)
    const neck = [[0, 0.08, 0.7], [0.03, 0.42, 0.56], [0, 0.78, 0.47], [0, 0.92, 0.4], [0, 0.94, 0.3]];
    if (far) bone.push(sweep(neck, 0.05, { radial: 5, segs: 5, q: 1 }));
    else bone.push(spineColumn(neck, { q: 0.35, pitch: 0.2, scale: (t) => 1.05 - 0.4 * t, vert: { r: 0.062, h: 0.08, proc: 0.06, trans: 0.07 }, back: [0, 0.4, 1], discs: 0, seed: 12 }).bone);
    if (!far) sinew.push(sweep(neck, (t) => 0.05 - 0.018 * t, { radial: 5, segs: 6, q: 1 }));
    chitin.push(plateX(0.33, 0.17, { q: far ? 0.4 : 0.8, th: 0.028, dome: -0.012, seams: [2, 1] }).plate.applyMatrix4(new THREE.Matrix4().makeRotationY(Math.PI)).applyMatrix4(new THREE.Matrix4().makeRotationX(-0.06)).translate(0, 0.94, 0.28));
    if (!far) for (const [y, w] of [[0.05, 0.15], [0, 0.175], [-0.05, 0.14]]) bone.push(ribBand([[-w, 0.94 + y, 0.278], [-w * 0.6, 0.94 + y * 1.05, 0.314], [0, 0.935 + y * 0.9, 0.332], [w * 0.6, 0.94 + y * 1.05, 0.314], [w, 0.94 + y, 0.278]], 0.018, { q: 0.6, up: [0, 1, 0], tip: 0.7, head: 1.0 }));
    // her soles rest on three ribs grown out of the tail's root (top 0.245 under the seat)
    for (const [z, w] of [[-0.27, 0.22], [-0.34, 0.24], [-0.41, 0.21]]) bone.push(ribBand([[-w, SEAT_Y - 0.275, z + 0.02], [0, SEAT_Y - 0.263, z], [w, SEAT_Y - 0.275, z + 0.02]], 0.026, { q: far ? 0.4 : 0.7, up: [0, 1, 0], tip: 0.8, head: 1.0 }));
    for (const s of [-1, 1]) chitin.push(sweep([[s * 0.1, 0.1, 0.55], [s * 0.2, 0.06, 0.1], [s * 0.17, 0.1, -0.2], [s * 0.15, SEAT_Y - 0.3, -0.34], [s * 0.13, SEAT_Y - 0.305, -0.43]], (t) => 0.042 - 0.014 * t, { radial: far ? 4 : 7, segs: far ? 4 : 10, cap: true, q: 1 }));
    // MOVE 6.3, one light: the seam under three of the hump's bands, where the breath opens them (never a tube in plain view)
    for (const [t, a0, a1] of [[0.29, 1.55, 2.9], [0.372, 1.5, 3.0], [0.668, 1.55, 2.9]]) { const p = []; for (let k = 0; k <= 10; k++) p.push(skin(t, a0 + (a1 - a0) * k / 10, 0.004)); glow.push(sweep(p, (u) => 0.024 * Math.sin(Math.PI * (0.06 + 0.88 * u)), { radial: 4, segs: far ? 4 : 9, q: 1 })); }
    // the plates and their uprights: they move (build puts them in groups), drawn round x 0 for one side and mirrored by position
    const plate = (s) => {
      // (its studs are left out: a plate's bone studs cost 1,900 triangles)
      const g = plateX(0.19, 0.13, { q: far ? 0.4 : 1, th: 0.026, dome: 0.004, seams: [1, 2] }), M = new THREE.Matrix4().makeRotationX(-Math.PI / 2).setPosition(s * PX, PY - 0.006, PZ - 0.055);      // (under the front of her hand: behind it a tired woman's elbow dips)
      return { chitin: [g.plate.applyMatrix4(M)], bone: [longBone([s * 0.325, 0.34, -0.665], [s * 0.315, PY - 0.06, -0.6], { q: far ? 0.4 : 0.8, r: 0.024, seed: 3 + s }),
        ribBand([[s * 0.315, PY - 0.07, -0.61], [s * 0.3, PY - 0.045, -0.5], [s * PX, PY - 0.045, PZ - 0.1], [s * PX * 0.98, PY - 0.044, PZ - 0.01]], 0.032, { q: far ? 0.4 : 0.8, up: [0, 1, 0], tip: 0.45 }) ] };
    };
    const L = plate(-1), Rr = plate(1), plates = { chitin: [...L.chitin, ...Rr.chitin], bone: [...L.bone, ...Rr.bone] };
    if (far) { chitin.push(...plates.chitin); bone.push(...plates.bone); return { base: { bone, chitin, sinew, glow } }; }      // (far they rest: no draw of their own)
    return { base: { bone, chitin, sinew, cart, glow }, plates };
  },

  build(D, dev, v) {
    v.pl = new THREE.Group(); v.grp.add(v.pl); D._static(dev, v, 'plates', v.pl);                    // (one group: they rise together)
    v.gdv.uI = 0;
    v.s = { load: 0.4, up: 0.01, run: 0.01 };
  },

  frame(D, dev, v, f) {
    const s = v.s, st = dev.st, live = st.on !== false ? c01(dev.pw * 5) : 0, run = live * dev.pwK;   // (pwK never falls below .25: without `live` it would run on with no power)
    s.load += (c01(st.load) - s.load) * (1 - Math.exp(-f.dt * 1.2));
    s.run += (run - s.run) * (1 - Math.exp(-f.dt * 0.8));                    // (it starts and stops heavily)
    pulseStep(dev, 0.12 + 0.13 * s.load, f);                                 // the breath: 4-8 s; everything below is this one clock
    // the press: up quick, held, down slow (muscle, not a sine)
    const w = 0.5 - 0.5 * Math.cos(dev.ph), k = w * w * (3 - 2 * w);
    s.up = k * s.run;
    v.pl.position.y = PLATE.rise * s.up;
    v.gdv.uI += glowStep((0.22 + 0.5 * s.load * k) * dev.glowK * (0.25 + 0.75 * s.run) - v.gdv.uI);
  },
};
export default KIND;
