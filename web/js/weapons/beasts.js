// How an animal takes a blow (models.js CreatureModel calls this; the server's side of it is sentient/sim/beasts.py).
//
// As with people (reactions.js) three things lie on top of one another, over whatever the animal was doing:
//
//   the jolt     the push itself, on springs: shoved the way the blow went, the end that was struck more than the other, the
//                head snapping round, the leg that was hit giving way. A fox is thrown about by what a cow leans into.
//   the move     what this kind of animal does about it. A current locks every muscle - legs out stiff, head and tail up, the
//                whole of it shaking - and then the lighter ones leap clear off the ground and shudder. What has hooves
//                bucks at a blow from behind and rears at one from in front; wolves, dogs and cats whip round and snap at the
//                place; birds beat their wings, in a puff of feathers; what has eight legs pulls them in; a crocodile lashes.
//                Fire, frost and acid it tries to shake off like water.
//   what is left a leg held up and not put down (lm in the snapshot), the head hanging and the flanks going when it is far
//                gone, the marks on its hide where it was struck (mk, as people's: life/wounds.py client_marks).
//
// Knocked over (anim 'down') it goes over on its side, away from the blow, kicks, and gathers its legs under it again; dead,
// it goes down the same way and lies.
//
// Signs in the rig (front -z, right +x): root x + lifts the front, root z + tips it over to its left, root y + turns it left;
// neck x + lifts the head, neck y + turns it left; a leg's x + puts the foot forward.
import * as THREE from 'three';
import { classOf, KICK } from './moves.js';

const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const rnd = (a = 0, b = 1) => a + Math.random() * (b - a);
const bump = (t) => t <= 0 || t >= 1 ? 0 : Math.sin(t * Math.PI);          // up and back
const TAU = Math.PI * 2;

// what sort of animal: how it moves about it, and how it cries out
const KINDS = {
  dog: 'wolf fox white_fox rad_hound dog', cat: 'cat lion jaguar', bear: 'bear polar_bear', cow: 'cow yak', horse: 'horse', goat: 'goat mountain_goat sheep camel deer elk',
  pig: 'pig boar', rodent: 'rabbit snow_hare marmot red_panda scavenger_rat', bird: 'parrot crane pheasant vulture chicken', bug: 'crab bee scorpion spider cave_crawler',
  lizard: 'ember_lizard crocodile', frog: 'frog', fish: 'fish', dead: 'risen_dead skeleton ghoul night_stalker',
};
const KIND = {};
for (const [k, l] of Object.entries(KINDS)) for (const sp of l.split(' ')) KIND[sp] = k;
export const kindOfBeast = (sp) => KIND[sp] || 'goat';

// ------------------------------------------------------------------------------------------------- places on it
// which leg a part is: front left, front right, hind left, hind right (the parts are a person's: life/body.py)
const legNo = (part) => (/arm|hand/.test(part) ? 0 : /thigh|shin|foot/.test(part) ? 2 : -10) + (part.startsWith('r_') ? 1 : 0);
const IN = { n: new THREE.Vector3(), p: new THREE.Vector3(), node: null };

function box(cx, cy, cz, w, h, d, f, u, v, o) {
  const y = cy + h / 2 - v * h;
  if (f === 1) { o.p.set(cx - w / 2 + u * w, y, cz + d / 2); o.n.set(0, 0, 1); }
  else if (f === 2) { o.p.set(cx - w / 2, y, cz - d / 2 + u * d); o.n.set(-1, 0, 0); }
  else if (f === 3) { o.p.set(cx + w / 2, y, cz + d / 2 - u * d); o.n.set(1, 0, 0); }
  else { o.p.set(cx + w / 2 - u * w, y, cz - d / 2); o.n.set(0, 0, -1); }
  return o;
}

// the hide at a body part's face (0 front, 1 back, 2 left, 3 right) and place on it, in the frame of the node it is on
export function placeOn(M, part, f, u, v, o = IN) {
  const g = M.geo;
  f = f | 0;
  const no = legNo(part);
  if (no >= 0 && no < 2 && M.claws && /hand/.test(part)) { o.node = M.claws[no]; return box(0, g.Ho * 0.1, -g.L * 0.45, g.W * 0.26, g.Ho * 0.55, g.L * 0.22, f, u, v, o); }      // (pincers)
  if (no >= 0) {
    // a leg - or, of what has two of them, a wing for an arm
    const n = M.legs.length, seg = /upper_arm|thigh/.test(part) ? [0.06, 0.4] : /forearm|shin/.test(part) ? [0.46, 0.36] : [0.82, 0.16];
    if (n === 2 && no < 2 && M.wings) {
      o.node = M.wings[no]; const s = no ? 1 : -1;
      o.p.set(s * M.geo.W * (0.12 + 0.6 * (seg[0] + seg[1] * v)), M.geo.W * 0.03, (u - 0.5) * g.L * 0.5); o.n.set(0, 1, 0);
      return o;
    }
    const i = n === 4 ? no : n === 2 ? no % 2 : n === 8 ? (no < 2 ? 0 : 4) + (u < 0.5 ? 0 : 2) + no % 2 : -1;
    if (n === 8) u = (u * 2) % 1;                                    // (which of the two pairs: by u)
    if (i >= 0) {
      o.node = M.legs[i];
      return box(0, -g.legH * (seg[0] + seg[1] / 2), 0, g.legT, g.legH * seg[1], g.legT, f, u, v, o);
    }
    part = no < 2 ? 'chest' : 'pelvis';
  }
  if (part === 'head' && M.head) { const q = M.head.geometry.parameters; o.node = M.head; return box(0, 0, 0, q.width, q.height, q.depth, f === 1 ? 2 + (u > 0.5 ? 1 : 0) : f, u, v, o); }
  if (part === 'neck' && M.neck) { o.node = M.neck; const h = Math.max(g.hs * 0.5, M.head.position.y), w = Math.max(g.hs * 0.45, g.W * 0.3); return box(0, h * 0.4, 0, w, h * 0.7, w, f === 1 ? 2 + (u > 0.5 ? 1 : 0) : f, u, v, o); }
  // the trunk: its fore part, the barrel, the hindquarters
  o.node = M.root;
  const [z0, z1] = part === 'chest' ? [-0.5, -0.16] : part === 'abdomen' ? [-0.16, 0.2] : part === 'pelvis' ? [0.2, 0.5] : part === 'buttocks' ? [0.35, 0.5] : [-0.35, 0.35];
  if (part === 'back') { o.p.set((u - 0.5) * g.W * 0.8, g.y + g.Ho / 2, (v - 0.5) * g.L * 0.75); o.n.set(0, 1, 0); }
  else {
    if (part === 'buttocks') f = 1;
    else if (f === 0 && part !== 'chest' || f === 1 && part !== 'pelvis') { f = u < 0.5 ? 2 : 3; u = (u * 2) % 1; }       // (its flank, then: nobody sees the belly from in front)
    box(0, g.y, (z0 + z1) / 2 * g.L, g.W, g.Ho, (z1 - z0) * g.L, f, u, v, o);
  }
  if (g.round) {
    // (a bird's, a fish's body is round)
    const a = g.W * 0.5, b = g.Ho * 0.5, c = g.L * 0.5, q = o.p; q.y -= g.y;
    const k = Math.hypot(q.x / a, q.y / b, q.z / c) || 1; q.multiplyScalar(1 / k);
    o.n.set(q.x / (a * a), q.y / (b * b), q.z / (c * c)).normalize(); q.y += g.y;
  }
  return o;
}

// ---- and back: the part of it under a ray, and where on that (what the player aims at) - {part, face, u, v, t}, or null
const RC = new THREE.Raycaster(), BALL = new THREE.Sphere(), INV = new THREE.Matrix4(), HP = new THREE.Vector3(), HN = new THREE.Vector3();
const SEG = [[0.44, 0.06, 0.4, 'upper_arm', 'thigh'], [0.82, 0.46, 0.36, 'forearm', 'shin'], [9, 0.82, 0.16, 'hand', 'foot']];
function boxAt(cx, cy, cz, w, h, d, p, n, r) {
  const f = r.face = n.z < -0.5 ? 0 : n.z > 0.5 ? 1 : n.x > 0.5 ? 3 : n.x < -0.5 ? 2 : Math.abs(p.x - cx) / w > Math.abs(p.z - cz) / d ? (p.x > cx ? 3 : 2) : p.z > cz ? 1 : 0;
  r.u = f === 0 ? (cx + w / 2 - p.x) / w : f === 1 ? (p.x - cx + w / 2) / w : f === 2 ? (p.z - cz + d / 2) / d : (cz + d / 2 - p.z) / d;
  r.v = (cy + h / 2 - p.y) / h;
  return r;
}
export function partAt(M, origin, dir, max = 300) {
  const g = M.geo, e = M.group.matrixWorld.elements;
  BALL.center.set(e[12], e[13] + g.H * 0.5, e[14]); BALL.radius = g.L * 0.5 + g.H + 0.4;
  RC.set(origin, dir); RC.far = max;
  if (!RC.ray.intersectsSphere(BALL)) return null;
  M.group.updateMatrixWorld(true);
  const hit = RC.intersectObject(M.group, true)[0];
  if (!hit) return null;
  let o = hit.object, i = -1, node = null, what = '';
  for (; o && o !== M.group && !what; o = o.parent) {
    if (o === M.head) { what = 'head'; node = o; } else if (o === M.neck) { what = 'neck'; node = o; } else if (o === M.tail) { what = 'tail'; node = M.root; }
    else if ((i = M.legs.indexOf(o)) >= 0) { what = 'leg'; node = o; } else if (M.wings && (i = M.wings.indexOf(o)) >= 0) { what = 'wing'; node = o; } else if (M.claws && (i = M.claws.indexOf(o)) >= 0) { what = 'claw'; node = o; }
  }
  if (!what) { what = 'trunk'; node = M.root; }
  INV.copy(node.matrixWorld).invert();
  const p = HP.copy(hit.point).applyMatrix4(INV), n = hit.face ? HN.copy(hit.face.normal).transformDirection(hit.object.matrixWorld).transformDirection(INV) : HN.set(0, 0, -1);
  const r = { part: 'chest', face: 0, u: 0.5, v: 0.5, t: hit.distance };
  if (what === 'head') { const q = M.head.geometry.parameters; r.part = 'head'; boxAt(0, 0, 0, q.width, q.height, q.depth, p, n, r); }
  else if (what === 'neck') { const h = Math.max(g.hs * 0.5, M.head.position.y), w = Math.max(g.hs * 0.45, g.W * 0.3); r.part = 'neck'; boxAt(0, h * 0.4, 0, w, h * 0.7, w, p, n, r); }
  else if (what === 'tail') { r.part = 'buttocks'; r.face = 1; r.v = 0.25; }
  else if (what === 'claw') { r.part = (i ? 'r' : 'l') + '_hand'; boxAt(0, g.Ho * 0.1, -g.L * 0.45, g.W * 0.26, g.Ho * 0.55, g.L * 0.22, p, n, r); }
  else if (what === 'wing' || what === 'leg') {
    const k = M.legs.length, s = i % 2 ? 'r_' : 'l_';
    {
      const q = clamp(what === 'wing' ? (Math.abs(p.x) / g.W - 0.12) / 0.6 : -p.y / Math.max(0.01, g.legH)), S = SEG.find((x) => q < x[0]);
      r.part = s + S[what === 'wing' || (k === 4 && i < 2) || (k === 8 && i < 4) ? 3 : 4];
      if (what === 'leg') boxAt(0, 0, 0, g.legT, 1, g.legT, p, n, r); else { r.face = 1; r.u = p.z / (g.L * 0.5) + 0.5; }
      r.v = (q - S[1]) / S[2];
      if (k === 8 && what === 'leg') r.u = clamp(r.u, 0, 0.98) / 2 + (i % 4 < 2 ? 0 : 0.5);
    }
  } else {
    if (g.round) {
      // (out from its middle to the box it is told in: placeOn)
      const a = g.W * 0.5, b = g.Ho * 0.5, c = g.L * 0.5; p.y -= g.y; const x = Math.abs(p.x) / a, y = Math.abs(p.y) / b, z = Math.abs(p.z) / c, k = Math.max(x, y, z) || 1;
      p.multiplyScalar(1 / k); if (k === x) n.set(Math.sign(p.x), 0, 0); else if (k === y) n.set(0, Math.sign(p.y), 0); else n.set(0, 0, Math.sign(p.z)); p.y += g.y;
    }
    if (n.y > 0.6) { r.part = 'back'; r.face = 1; r.u = p.x / (g.W * 0.8) + 0.5; r.v = p.z / (g.L * 0.75) + 0.5; return done(r); }
    const z = p.z / g.L, rear = n.z > 0.6;
    const [part, z0, z1] = rear ? ['buttocks', 0.35, 0.5] : z < -0.16 ? ['chest', -0.5, -0.16] : z < 0.2 ? ['abdomen', -0.16, 0.2] : ['pelvis', 0.2, 0.5];
    r.part = part;
    if (n.y < -0.6) n.set(p.x > 0 ? 1 : -1, 0, 0);                                // (from below: its belly)
    boxAt(0, g.y, (z0 + z1) / 2 * g.L, g.W, g.Ho, (z1 - z0) * g.L, p, n, r);
  }
  return done(r);
}
const done = (r) => { r.u = Math.round(clamp(r.u) * 100) / 100; r.v = Math.round(clamp(r.v) * 100) / 100; return r; };

// what flies off it where it is struck, and what it bleeds: {c: its colour, n: how much of it, size, box: long and thin, life, grav; blood: [dark,
// light], or null: none}
export function pelt(M) {
  const k = kindOfBeast(M.sp), sp = M.sp, c = M.geo ? M.geo.coat : '#8a8070', q = Math.sqrt(clamp(M.H || 1, 0.25, 1.4));
  if (sp === 'skeleton') return { c: '#e4dcc8', n: 6, size: 0.03, life: 1.6, grav: 9.8, blood: null };
  if (k === 'dead') return { c: sp === 'night_stalker' ? '#26262e' : '#5a5a48', n: 3, size: 0.022, life: 0.8, grav: 7, blood: [0x2a120e, 0x4a2218] };
  if (k === 'bird') return { c, n: 9, size: 0.036 * q, box: true, life: 2.6, grav: 0.9, blood: undefined };
  if (k === 'bug') return { c, n: 5, size: 0.024 * q, life: 0.7, grav: 9, blood: [0x5a6a1e, 0x9aa83a] };
  if (k === 'lizard' || k === 'fish' || k === 'frog') return { c, n: 3, size: 0.018, life: 0.6, grav: 8, blood: undefined };
  return { c: M.geo.wool ? '#f2f0e8' : c, n: M.geo.wool ? 7 : 5, size: (M.geo.wool ? 0.036 : 0.02) * q, life: M.geo.wool ? 1.8 : 1.1, grav: 2.4, blood: undefined };
}

// ------------------------------------------------------------------------------------------------- the springs
const SPR = { x: [2.4, 0.5, 0.35], y: [3.2, 0.5, 0.3], z: [2.4, 0.5, 0.35], roll: [2.2, 0.36, 0.7], pitch: [2.4, 0.4, 0.5], yaw: [2.0, 0.42, 0.8], nod: [2.7, 0.32, 1.0], turn: [2.5, 0.34, 1.2],
  tail: [2.2, 0.25, 1.2], l0: [2.4, 0.35, 0.9], l1: [2.4, 0.35, 0.9], l2: [2.4, 0.35, 0.9], l3: [2.4, 0.35, 0.9] };
const SK = Object.keys(SPR), SI = Object.fromEntries(SK.map((k, i) => [k, i]));

// ------------------------------------------------------------------------------------------------- the moves
// each writes what it adds at t (s) into A (as the springs' names; spread: the legs out sideways; L: the four legs; wing, tuck);
// s: the struck side (-1 left, 1 right), k: how hard
const zero = () => ({ x: 0, y: 0, z: 0, roll: 0, pitch: 0, yaw: 0, nod: 0, turn: 0, tail: 0, spread: 0, L: [0, 0, 0, 0], wing: 0, tuck: 0, sting: 0 });
const MOVES = {
  // the head round to the place, and the skin twitching over it
  look(A, t, s, k) { const a = bump(t / 0.95); A.turn -= s * 0.95 * k * a; A.nod -= 0.25 * a; A.yaw -= s * 0.12 * a; A.roll += Math.sin(t * 60) * 0.02 * k * Math.max(0, 1 - t / 0.4); return t < 0.95; },
  // ... with teeth
  snap(A, t, s, k) {
    const a = bump(t / 0.34), b = bump((t - 0.3) / 0.36);
    A.turn -= s * (1.25 * a + 0.9 * b); A.nod += -0.35 * a + 0.3 * bump((t - 0.12) / 0.14) - 0.3 * b; A.yaw -= s * 0.35 * (a + b * 0.6); A.y -= 0.05 * a; A.z += 0.05 * k * a; A.tail += 0.5 * a;
    return t < 0.7;
  },
  // both hind feet, out behind
  buck(A, t, s, k, o) {
    const one = (q) => { const c = bump(q / 0.16) * 0.35, a = bump((q - 0.1) / 0.42); A.pitch += c * 0.18 - a * 0.42; A.y += -0.04 * c + a * 0.14; A.nod -= a * 0.55; A.L[2] += c * 0.7 - a * 1.25; A.L[3] += c * 0.7 - a * 1.15; A.L[0] += a * 0.25; A.L[1] += a * 0.2; A.tail -= a * 0.8; A.yaw += s * a * 0.14; };
    one(t); if (o.twice) one(t - 0.58);
    return t < (o.twice ? 1.12 : 0.56);
  },
  // up on its hind legs
  rear(A, t, s, k) { const a = smooth(t / 0.22) * (1 - smooth((t - 0.62) / 0.36)); A.pitch += 0.62 * a; A.y += 0.16 * a; A.L[0] += a * (0.9 + 0.4 * Math.sin(t * 17)); A.L[1] += a * (0.8 - 0.4 * Math.sin(t * 17)); A.L[2] -= a * 0.45; A.L[3] -= a * 0.45; A.nod += 0.25 * a; A.tail -= 0.4 * a; return t < 1; },
  // off the ground with all four at once
  leap(A, t, s, k, o) { const c = bump(t / 0.14), a = bump((t - 0.09) / 0.4), l = bump((t - 0.47) / 0.22), h = o.high ?? 0.4; A.y += -0.07 * c + h * a - 0.08 * l; A.L[0] += 0.75 * a - 0.2 * l; A.L[1] += 0.65 * a - 0.2 * l; A.L[2] -= 0.75 * a + 0.2 * l; A.L[3] -= 0.65 * a + 0.2 * l; A.x -= s * 0.16 * a; A.roll += s * 0.16 * a; A.pitch += 0.14 * bump((t - 0.09) / 0.2) - 0.16 * bump((t - 0.3) / 0.22); A.nod += 0.35 * a; A.tail -= 0.6 * a; A.wing += a; return t < 0.7; },
  // shaken off, from the nose to the tail
  shudder(A, t, s, k, o) { const T = o.T ?? 0.95, e = bump(Math.min(1, t / T)); A.roll += Math.sin(t * 52) * 0.17 * k * e; A.turn += Math.sin(t * 52 - 1.1) * 0.4 * k * e; A.tail += Math.sin(t * 52 + 1.3) * 0.5 * k * e; A.y -= 0.03 * e; A.nod -= 0.25 * e; A.spread += 0.1 * e; A.wing += 0.35 * e; return t < T; },
  // a current has it
  lock(A, t, s, k, o) {
    const T = o.T ?? 0.7, on = smooth(t / 0.05) * (1 - smooth((t - T) / 0.1)), j = (f, p) => Math.sin(t * f + p) * 0.6 + Math.sin(t * f * 1.37 + p * 2.1) * 0.4;
    A.spread += 0.24 * on; A.L[0] += 0.3 * on; A.L[1] += 0.26 * on; A.L[2] -= 0.28 * on; A.L[3] -= 0.32 * on; A.y += 0.03 * on; A.nod += 0.62 * on; A.tail -= 1.1 * on; A.pitch += 0.05 * on; A.wing += 0.9 * on; A.tuck -= 0.4 * on; A.sting += on;
    A.x += j(118, 0) * 0.016 * on; A.z += j(131, 1) * 0.012 * on; A.roll += j(109, 2) * 0.06 * on; A.pitch += j(127, 3) * 0.03 * on; A.turn += j(141, 4) * 0.13 * on; A.nod += j(137, 5) * 0.1 * on;
    for (let i = 0; i < 4; i++) A.L[i] += j(150 + i * 9, i) * 0.09 * on;
    return t < T + 0.1;
  },
  // two quick steps to stay on its feet
  stagger(A, t, s, k) { const e = bump(t / 0.85), q = Math.sin(t * 15); A.roll -= s * 0.26 * k * bump(t / 0.5); A.y -= 0.09 * k * e; A.spread += 0.2 * e; for (let i = 0; i < 4; i++) A.L[i] += (i % 3 ? q : -q) * 0.45 * e; A.nod -= 0.4 * e; return t < 0.85; },
  // wings, in a panic
  flap(A, t, s, k) { const e = bump(t / 1.0); A.wing += e * (0.9 + 0.9 * Math.sin(t * 46)); A.y += 0.28 * e * (0.7 + 0.3 * Math.sin(t * 46)); A.pitch += 0.35 * e; A.roll += s * 0.22 * bump(t / 0.5); A.L[0] += Math.sin(t * 30) * 0.7 * e; A.L[1] -= Math.sin(t * 30) * 0.7 * e; A.nod += 0.3 * e; return t < 1; },
  // everything it has pulled in under it
  curl(A, t, s, k) { const e = smooth(t / 0.08) * (1 - smooth((t - 0.45) / 0.4)); A.tuck += e; A.y -= 0.16 * e; A.nod -= 0.3 * e; A.sting += bump((t - 0.35) / 0.3) * 1.2; return t < 0.85; },
  // thrown from side to side, tail first
  lash(A, t, s, k) { const e = 1 - smooth(t / 1.0); A.yaw += Math.sin(t * 15) * 0.32 * e * s; A.tail += Math.sin(t * 15 - 0.8) * 1.0 * e * s; A.turn += Math.sin(t * 15 + 0.7) * 0.7 * e * s; A.roll += Math.sin(t * 11) * 0.12 * e; return t < 1; },
};
export const BEAST_MOVES = Object.keys(MOVES);

// which of them: by what did it, what it is and where it was struck
export function moveOf(kind, cls, part, f, sev, light, hoofed) {
  if (cls === 'shock' || cls === 'neural') return 'lock';
  if (kind === 'bird') return 'flap';
  if (kind === 'bug') return 'curl';
  if (kind === 'lizard') return 'lash';
  if (cls === 'burn' || cls === 'plasma' || cls === 'cold' || cls === 'acid') return sev > 0.55 && light > 0.8 ? 'leap' : 'shudder';
  if ((cls === 'high' || cls === 'pellet' || cls === 'blunt' || cls === 'chop') && sev * light > 0.5) return 'stagger';
  const front = f === 0 || part === 'head', rear = f === 1 || /thigh|shin|foot|pelvis|buttocks/.test(part);
  if (hoofed) {
    if (sev < 0.16 && cls !== 'whip') return 'look';
    return rear ? 'buck' : front && sev > 0.3 ? 'rear' : cls === 'whip' || light > 0.75 ? 'leap' : 'look';
  }
  if (kind === 'dog' || kind === 'cat' || kind === 'bear') return cls === 'whip' ? 'leap' : front && kind === 'bear' && sev > 0.4 ? 'rear' : 'snap';
  return 'leap';
}

// the lowest its feet and its belly are, as it stands on the rig now (in its own frame): so that nothing it does puts it in the floor
const LQ = new THREE.Quaternion(), LP = new THREE.Vector3(), LE = new THREE.Euler();
function lowest(M) {
  const R = M.root, g = M.geo, L = M.legs, b = g.y - g.Ho / 2, len = L.length === 8 ? g.legH + g.Ho * 0.35 : g.legH; let y = 9;
  LQ.setFromEuler(R.rotation);
  const at = () => { const v = LP.applyQuaternion(LQ).y; if (v < y) y = v; };
  for (const x of [-0.5, 0.5]) for (const z of [-0.5, 0.5]) { LP.set(x * g.W, b, z * g.L); at(); }
  for (const l of L) { LP.set(0, -len, 0).applyEuler(LE.set(l.rotation.x, 0, l.rotation.z)).add(l.position); at(); }
  return y + R.position.y;
}
// how high the lowest of a head, the tip of a tail is
const HEAD = (M) => { const q = M.head.geometry.parameters, h = M.head.position; let y = 9; for (const z of [-0.5, 0.5]) y = Math.min(y, LP.set(0, h.y - q.height / 2, h.z + q.depth * z).applyEuler(M.neck.rotation).add(M.neck.position).applyQuaternion(LQ.setFromEuler(M.root.rotation)).y); return y + M.root.position.y; };
const TIP = (M) => LP.set(0, 0, M.geo.tail).applyEuler(M.tail.rotation).add(M.tail.position).applyQuaternion(LQ.setFromEuler(M.root.rotation)).y + M.root.position.y;

// which side each has gone over on (id -> 1 left, -1 right): one that is drawn anew lies as it lay
const LIES = new Map();

// ------------------------------------------------------------------------------------------------- the reaction
export class BeastReact {
  constructor(M) {
    this.M = M;
    this.kind = kindOfBeast(M.sp);
    this.hoofed = this.kind === 'cow' || this.kind === 'horse' || this.kind === 'goat' || this.kind === 'pig';
    const g = M.geo;
    this.light = clamp(1.1 / Math.sqrt(g.H * g.W), 0.5, 1.8);
    this.p = new Float64Array(SK.length); this.v = new Float64Array(SK.length);
    this.moves = []; this.A = zero(); this.on = false;
    this.over = 0; this.side = 1; this.was = null; this.t = 0; this.lm = [0, 0, 0, 0]; this.fallT = 0; this.spin = 0; this.wy = null; this.vy = 0; this.moved = false;
  }
  kick(k, by) { const i = SI[k]; if (i === undefined) return; this.v[i] += by * SPR[k][0] * TAU; this.on = true; }
  play(name, o) { this.moves.push({ f: MOVES[name], name, t: 0, s: 1, k: 1, ...o }); this.on = true; }

  // a blow: q {part, f, u, v, dir (the world's x, z), sev, dt, a, ev}: where on its hide it landed
  hit(q) {
    const M = this.M, part = q.part || 'chest', cls = classOf(q.dt), sev = clamp(q.sev || 0.3), dead = !!q.dead;
    const e = M.group.matrixWorld.elements, yaw = Math.atan2(e[8], e[10]), d = q.dir || [0, 0];
    const r = d[0] * Math.cos(yaw) - d[1] * Math.sin(yaw), f = -d[0] * Math.sin(yaw) - d[1] * Math.cos(yaw);          // the way it went, to it: right, forward
    const at = { part, f: q.f ?? (Math.abs(r) > Math.abs(f) ? (r > 0 ? 2 : 3) : f < 0 ? 0 : 1), u: q.u ?? rnd(0.25, 0.75), v: q.v ?? rnd(0.2, 0.7) };
    const s = at.f === 2 ? -1 : at.f === 3 ? 1 : at.u < 0.5 ? (at.f === 1 ? -1 : 1) : (at.f === 1 ? 1 : -1);                    // the struck side
    const k = (KICK[cls] ?? 0.6) * (0.35 + sev) * this.light * 0.5, no = legNo(part);
    const end = part === 'head' || part === 'neck' || part === 'chest' || (no >= 0 && no < 2) ? 1 : part === 'abdomen' || part === 'back' ? 0 : -1;
    this.kick('x', r * k * 0.32); this.kick('z', -f * k * 0.32); this.kick('roll', -r * k * 0.5); this.kick('yaw', -r * k * 0.55 * end + rnd(-0.1, 0.1) * k);
    this.kick('pitch', (f < 0 ? 0.4 : -0.35) * Math.abs(f) * k); this.kick('y', -0.08 * k); this.kick('tail', rnd(-0.6, 0.6) * k);
    if (part === 'head' || part === 'neck') { this.kick('turn', -r * k * 1.9); this.kick('nod', (f < 0 ? 1.1 : -0.8) * Math.abs(f) * k + 0.2 * k); } else { this.kick('turn', r * k * 0.7); this.kick('nod', 0.35 * k); }
    if (no >= 0) { this.kick('l' + no, (at.f === 0 ? -1 : 1) * k * 1.4); this.kick('y', -0.16 * k); this.kick('roll', (no % 2 ? -1 : 1) * k * 0.25); }
    if (Math.abs(r) > 0.2) this.side = r > 0 ? -1 : 1;                       // (if it goes over: the way it was knocked; + is over to its left)
    if (dead) return at;
    // ---- and what it does about it
    if (this.moves.length && this.moves[0].name === 'lock' && cls !== 'shock') return at;
    const name = moveOf(this.kind, cls, part, at.f, sev, this.light, this.hoofed);
    this.moves.length = 0;
    if (name === 'lock') {
      const T = clamp((0.4 + 0.75 * sev) * Math.min(1.25, 0.55 + this.light * 0.5), 0.3, 1.6);
      this.play('lock', { s, k: 1, T });
      if (this.kind === 'bird') this.play('flap', { s, k: 1, t: -T });
      else if (this.kind === 'bug') this.play('curl', { s, k: 1, t: -T });
      else if (this.light < 0.75) this.play(at.f === 1 || end < 0 ? 'buck' : 'look', { s, k: 1, t: -T });
      else this.play('leap', { s, k: 1, t: -T, high: clamp(0.3 * this.light, 0.25, 0.6) });
      this.play('shudder', { s, k: 0.45, T: 0.8, t: -T - (this.light < 0.75 ? 0.6 : 0.75) });
    } else {
      const wait = name === 'look' || name === 'snap' || name === 'shudder' ? 0.08 : 0.03;
      this.play(name, { s, k: clamp(0.55 + sev * 0.7), t: -wait, twice: sev > 0.6 && Math.random() < 0.6, high: clamp((0.16 + sev * 0.3) * this.light, 0.12, 0.55) });
      if ((name === 'leap' || name === 'stagger') && (cls === 'burn' || cls === 'plasma' || cls === 'cold' || cls === 'acid')) this.play('shudder', { s, k: 0.8, t: -0.7 });
      else if (name === 'stagger' && (this.kind === 'dog' || this.kind === 'cat') && sev < 0.75) this.play('snap', { s, k: 1, t: -0.75 });
    }
    return at;
  }

  // after the pose of the moment has been put on it (CreatureModel.update): s the snapshot's state, moving: it is on its feet and
  // going; at: where in the world it is
  step(dt, s, moving, at = null) {
    const M = this.M, R = M.root, g = M.geo, H = g.H;
    this.t += dt;
    // (what only this module moves, put back)
    if (this.moved) { for (const L of M.legs) { if (M.legs.length !== 8) L.rotation.z = 0; L.position.y = L.userData.y0; } this.moved = false; }
    if (at && dt > 0) { if (this.wy !== null) this.vy += (clamp((at.y - this.wy) / dt, -20, 20) - this.vy) * Math.min(1, dt * 14); this.wy = at.y; }
    const y0 = Math.min(0, lowest(M)), yh = Math.min(0, HEAD(M)), yt = M.tail ? Math.min(0, TIP(M)) : 0;
    this._lie(dt, s);
    const lm = s.lm || null, weak = s.dead || s.hp === undefined ? 0 : clamp((0.55 - s.hp) / 0.4);
    let any = this.on || weak > 0;
    for (let i = 0; i < 4; i++) { const w = lm && !s.dead ? lm[i] : 0; this.lm[i] += (w - this.lm[i]) * (1 - Math.exp(-dt * 5)); if (this.lm[i] > 0.01) any = true; }
    if (!any) return;
    this.moved = true;
    // ---- the springs
    let e = 0;
    if (this.on) for (let left = Math.min(dt, 0.1); left > 1e-5; left -= 1 / 120) {
      const h = Math.min(left, 1 / 120);
      for (let i = 0; i < SK.length; i++) { const [hz, z, lim] = SPR[SK[i]], w = hz * TAU; this.v[i] += (-this.p[i] * w * w - this.v[i] * 2 * z * w) * h; this.p[i] = clamp(this.p[i] + this.v[i] * h, -lim, lim); }
    }
    const A = this.A; for (const k in A) if (k !== 'L') A[k] = 0;
    for (let i = 0; i < 4; i++) A.L[i] = 0;
    for (let i = 0; i < SK.length; i++) { const k = SK[i]; e += Math.abs(this.p[i]) + Math.abs(this.v[i]) * 0.03; if (k[0] === 'l') A.L[+k[1]] += this.p[i]; else A[k] += this.p[i]; }
    // ---- the moves
    for (let i = this.moves.length - 1; i >= 0; i--) { const m = this.moves[i]; m.t += dt; if (m.t < 0) continue; if (!m.f(A, m.t, m.s, m.k, m)) this.moves.splice(i, 1); }
    if (!this.moves.length && e < 0.002) { this.on = false; this.p.fill(0); this.v.fill(0); }
    // ---- a leg it does not put down; far gone
    const n = M.legs.length;
    let dip = 0;
    if (n === 4) for (let i = 0; i < 4; i++) {
      const l = this.lm[i]; if (l < 0.02) continue;
      const leg = M.legs[i], bears = moving ? Math.max(0, Math.cos(M.phase + (i === 1 || i === 2 ? Math.PI : 0))) : 0;
      leg.rotation.x = leg.rotation.x * (1 - 0.7 * l) + (i < 2 ? 0.34 : 0.26) * l * (moving ? 1 - bears * 0.5 : 1);
      leg.position.y = leg.userData.y0 + g.legH * 0.13 * l * (1 - bears * 0.6);
      // (it leans off that leg; and goes down on it, its head up, each time it has to be put down)
      dip += bears * l * 0.04; A.roll += (i % 2 ? 1 : -1) * l * (0.045 - bears * 0.1); A.pitch += (i < 2 ? 1 : -1) * l * (0.035 - bears * 0.075); if (i < 2) A.nod += l * bears * 0.22;
    } else if (n === 2) A.roll += (this.lm[3] - this.lm[2]) * 0.1;
    A.y -= dip;
    if (weak > 0) { A.nod -= 0.5 * weak; A.y += Math.sin(this.t * 9) * 0.008 * weak; A.tail += 0.35 * weak; }
    // ---- onto the rig (lying, only the little that shows then)
    const up = 1 - this.over;
    R.position.x += A.x * H * up; R.position.y += Math.max(-g.legH * 0.55, A.y * H) * up; R.position.z += A.z * H * up;
    R.rotation.x += A.pitch * up; R.rotation.y += A.yaw * up; R.rotation.z += A.roll * up;
    if (M.neck) { M.neck.rotation.x += clamp(A.nod, -1.1, 1.1); M.neck.rotation.y += clamp(A.turn, -1.35, 1.35); }
    if (M.tail) { M.tail.rotation.x += clamp(A.tail, -1.4, 0.9) * 0.8 - A.sting * 0.9; M.tail.rotation.y += A.tail * 0.3; }
    for (let i = 0; i < n; i++) {
      const L = M.legs[i], s2 = i % 2 ? 1 : -1;
      if (n === 8) { L.rotation.z = -s2 * (0.9 - A.tuck * 0.75 - A.spread * 0.6); L.rotation.x += A.L[(i < 4 ? 0 : 2) + (i % 2)] * 0.5; continue; }
      const a = n === 4 ? A.L[i] : A.L[i] + A.L[i + 2];
      L.rotation.x = clamp(L.rotation.x + a, -1.5, 1.5); L.rotation.z = s2 * A.spread * up;
    }
    if (M.wings && A.wing) for (const [i, w] of M.wings.entries()) w.rotation.z += (i ? -1 : 1) * -A.wing * 0.8;
    // (nose down, tail down, over to one side: what would go into the floor holds the rest of it up)
    if (up > 0) {
      const low = lowest(M), sunk = y0 - low - 0.045 * H; if (sunk > 0) R.position.y += sunk * up;
      for (let i = 0, q; i < 3 && (q = yh - 0.03 * H - HEAD(M)) > 0; i++) M.neck.rotation.x += q / (g.hs + 0.05) * up;
      if (M.tail) for (let i = 0, q; i < 3 && (q = yt - 0.03 * H - TIP(M)) > 0; i++) M.tail.rotation.x -= q / Math.max(0.05, g.tail) * up;
    }
  }

  // over on its side: knocked down, out cold, dead
  _lie(dt, s) {
    const M = this.M, R = M.root, g = M.geo, down = s.dead || !!s.kn || (s.anim === 'down' && !(s.dl < 0.4));      // (gathering itself just before it is up)
    if (this.was === null) { this.was = down; this.over = down ? 1 : 0; this.fallT = down ? 9 : 0; if (down) this.side = LIES.get(s.id) || (this.t * 97 % 2 < 1 ? 1 : -1); }        // (first seen lying: it lies)
    if (down !== this.was) { this.was = down; this.fallT = 0; if (down) { LIES.delete(s.id); LIES.set(s.id, this.side); if (LIES.size > 300) LIES.delete(LIES.keys().next().value); } }
    this.fallT += dt;
    // (down in a quarter of a second and a bounce of it; up again more slowly, the front first)
    this.over = down ? Math.min(1, this.over + dt * (3.2 + 5 * this.over) * (0.7 + 0.3 * this.light)) : Math.max(0, this.over - dt * 2.2);
    const o = this.over;
    // (shot out of the air: head over heels all the way down, and flat where it lands)
    if (down && this.vy < -1.6) this.spin += dt * 8.5; else if (this.spin) { const q = Math.round(this.spin / TAU) * TAU; this.spin += (q - this.spin) * Math.min(1, dt * 16); if (Math.abs(q - this.spin) < 0.03) this.spin = 0; }
    if (o <= 0) return;
    this.moved = true;
    const a = down ? o * o * (3 - 2 * o) : smooth(o), knock = down ? Math.sin(Math.min(1, Math.max(0, this.fallT - 0.3) / 0.25) * Math.PI) * 0.06 : 0;
    const lie = g.W * 0.5;                                // (the height of its middle, lying on its flank)
    const upright = s.dead ? 0 : R.position.y, ry = s.dead ? 0 : R.rotation.x;
    R.rotation.set(ry * (1 - a) + (down ? 0 : Math.sin(o * Math.PI) * 0.16) - this.spin, 0, this.side * (Math.PI / 2 - 0.06) * a - this.side * knock);
    // the middle of the body comes from where it stood down to its flank's height above the ground, turning about it
    const y = g.y * (1 - a) + lie * a + Math.sin(a * Math.PI) * g.legH * 0.1 + upright * (1 - a);
    MID.set(0, g.y, 0).applyEuler(R.rotation);
    R.position.set(-MID.x, y - MID.y, -MID.z);
    // the legs: kicking out as it goes, and after - until it is dead or senseless
    const n = M.legs.length, live = !s.dead && !s.kn, t = this.fallT;
    const kick = live ? 0.75 : clamp(1 - (t - 0.35) / 0.9) * 0.45;
    for (let i = 0; i < n; i++) { const fr = n === 4 ? i < 2 : i % 2; M.legs[i].rotation.x = M.legs[i].rotation.x * (1 - a) + a * ((fr ? 0.35 : -0.3) + Math.sin(t * 12 + i * 2.2) * kick); 
      // (the upper pair hanging down across the lower)
      if (n !== 8) M.legs[i].rotation.z = (i % 2 === 1) === (this.side > 0) ? -this.side * a * 0.22 : 0;
    }
    if (M.neck) { M.neck.rotation.x = M.neck.rotation.x * (1 - a) + a * (live ? 0.15 + 0.35 * Math.max(0, Math.sin(t * 5)) : -0.12); M.neck.rotation.y = live ? this.side * -0.45 * a * (0.5 + 0.5 * Math.sin(t * 3.1)) : 0; }
    if (M.tail) M.tail.rotation.y = live ? Math.sin(t * 9) * 0.5 * a : 0.2 * this.side * a;
    // (the wing under it spread on the ground behind its back, the upper one fallen over its flank; beating, while it lives)
    if (M.wings) for (const [i, w] of M.wings.entries()) { const upper = (i === 1) === (this.side > 0); w.rotation.z = w.rotation.z * (1 - a) + a * (-this.side * (upper ? 1.2 : 1.5) + (live ? Math.sin(t * 34 + i) * (upper ? 0.9 : 0.35) : 0)); }
  }

  // ------------------------------------------------------------------------------------------------ the marks on its hide
  // mk: [[part, kind, sev, face, u, v, angle, stage, bleeding, dressed], ...] (sentient/life/wounds.py client_marks)
  marks(mk, v, material) {
    if (v === this.mkv) return;
    this.mkv = v;
    this._unmark();
    const g = this.M.geo, H = clamp(g.H, 0.35, 1.7);
    for (const m of (mk || []).slice(-12)) {
      const kind = m[1] >= 100 ? 'scar' : KINDS_OF[m[1]], sev = clamp(m[2]), st = clamp(m[7]);
      const D = DRAW[kind];
      if (!D || (kind === 'bruise' && this.kind !== 'pig')) continue;                            // (a bruise does not show through a coat)
      const at = placeOn(this.M, PARTS[m[0]], m[3], clamp(m[4], 0.08, 0.92), clamp(m[5], 0.1, 0.9));
      const G = new THREE.Group();
      G.position.copy(at.p); G.quaternion.setFromUnitVectors(Z, at.n);
      if (Math.abs(at.n.z) < 0.5 && Math.abs(at.n.y) < 0.5) G.quaternion.setFromEuler(new THREE.Euler(0, at.n.x > 0 ? Math.PI / 2 : -Math.PI / 2, 0));      // (its y stays up)
      else if (at.n.z < -0.5) G.quaternion.setFromEuler(new THREE.Euler(0, Math.PI, 0));
      const dot = (x, y, w, h, col) => { const q = new THREE.Mesh(new THREE.BoxGeometry(w * H, h * H, 0.012 * H), material(col)); q.position.set(x * H, y * H, 0); G.add(q); return q; };
      D(dot, sev, st, m[6] || 0, (i) => ((Math.sin((m[4] * 91 + m[5] * 57 + i) * 78.233) * 43758.5) % 1 + 1) % 1, !!m[8]);
      if (m[8] && Math.abs(at.n.y) < 0.5) dot(0, -0.05 - 0.05 * sev, 0.022, 0.09 + 0.12 * sev, '#6e0a0c');       // (running down)
      if (m[9]) dot(0, 0, 0.16, 0.1, '#e8e2d2');
      at.node.add(G); this.mks = this.mks || []; this.mks.push(G);
    }
  }
  _unmark() { for (const G of this.mks || []) { if (G.parent) G.parent.remove(G); for (const q of G.children) q.geometry.dispose(); } this.mks = null; }
}

const Z = new THREE.Vector3(0, 0, 1), MID = new THREE.Vector3();
const PARTS = ['head', 'neck', 'chest', 'abdomen', 'pelvis', 'back', 'l_upper_arm', 'r_upper_arm', 'l_forearm', 'r_forearm', 'l_hand', 'r_hand', 'l_thigh', 'r_thigh', 'l_shin', 'r_shin', 'l_foot', 'r_foot', 'buttocks'];
const KINDS_OF = ['bruise', 'welt', 'cut', 'stab', 'gsw', 'exit', 'pellet', 'burn', 'shock', 'flare', 'frost', 'chem', 'bite'];
// what each looks like on a hide: (dot(x, y, w, h, colour), how bad, how far healed, its slant, a number to vary by, bleeding)
const raw = (st) => st < 0.25 ? '#8e1216' : st < 0.6 ? '#4a1a16' : '#8a5a4e';
const slant = (dot, len, w, a, col) => { const n = Math.max(2, Math.round(len / 0.03)); for (let i = 0; i < n; i++) { const q = (i / (n - 1) - 0.5) * len; dot(Math.cos(a) * q, Math.sin(a) * q, Math.max(w, Math.abs(Math.cos(a)) * len / n * 1.1), Math.max(w, Math.abs(Math.sin(a)) * len / n * 1.1), col); } };
const DRAW = {
  bruise: (dot, s) => dot(0, 0, 0.08 + 0.08 * s, 0.07 + 0.07 * s, '#7a3a58'),
  welt: (dot, s, st, a) => { if (st < 0.8) slant(dot, 0.16 + 0.16 * s, 0.016, a, st < 0.3 ? '#a8484a' : '#7e4a44'); },
  cut: (dot, s, st, a) => slant(dot, 0.1 + 0.18 * s, 0.02 + 0.012 * s, a, raw(st)),
  stab: (dot, s, st) => { dot(0, 0, 0.05 + 0.02 * s, 0.05 + 0.02 * s, raw(st)); dot(0, 0, 0.026, 0.026, '#2a0506').position.z = 0.004; },
  gsw: (dot, s, st) => { dot(0, 0, 0.05 + 0.03 * s, 0.05 + 0.03 * s, raw(st)); dot(0, 0, 0.026, 0.026, '#1c0304').position.z = 0.004; },
  exit: (dot, s, st, a, r) => { dot(0, 0, 0.09 + 0.04 * s, 0.08 + 0.04 * s, raw(st)); for (let i = 0; i < 4; i++) dot((r(i) - 0.5) * 0.16, (r(i + 9) - 0.5) * 0.14, 0.03, 0.03, raw(st)); },
  pellet: (dot, s, st, a, r) => { for (let i = 0; i < 4 + s * 5; i++) dot((r(i) - 0.5) * 0.26, (r(i + 11) - 0.5) * 0.22, 0.02, 0.02, raw(st)); },
  burn: (dot, s, st, a, r) => { const w = 0.1 + 0.12 * s; dot(0, 0, w, w * 0.85, st < 0.6 ? '#2e211c' : '#9a7468'); for (let i = 0; i < 4; i++) dot((r(i) - 0.5) * w * 1.5, (r(i + 5) - 0.5) * w * 1.3, w * 0.3, w * 0.3, i % 2 ? '#4a2c22' : '#7a3a2a'); },
  shock: (dot, s, st) => { for (const x of [-0.03, 0.03]) { dot(x, 0, 0.032, 0.032, st < 0.6 ? '#5a2a22' : '#a07a6c'); dot(x, 0, 0.016, 0.016, '#160d0b').position.z = 0.004; } },
  frost: (dot, s, st, a, r) => { if (st < 0.7) { dot(0, 0, 0.12 + 0.1 * s, 0.1 + 0.1 * s, '#dcecf4'); for (let i = 0; i < 4; i++) dot((r(i) - 0.5) * 0.3, (r(i + 7) - 0.5) * 0.26, 0.04, 0.04, '#f2fafc'); } },
  chem: (dot, s, st, a, r) => { for (let i = 0; i < 5; i++) dot((r(i) - 0.5) * 0.2, (r(i + 3) - 0.5) * 0.18, 0.05, 0.05, st < 0.5 ? '#8a7a2a' : '#94705a'); },
  bite: (dot, s, st) => { for (let i = 0; i < 4; i++) { dot((i - 1.5) * 0.03, 0.03, 0.018, 0.022, raw(st)); dot((i - 1.5) * 0.03, -0.03, 0.018, 0.022, raw(st)); } },
  scar: (dot, s, st, a) => slant(dot, 0.1 + 0.08 * s, 0.014, a, '#c8a89a'),
};

// ------------------------------------------------------------------------------------------------- its voice
// what it cries out with, by the kind of animal and its size (H, metres), and by what was done to it
export function beastCry(audio, sp, H, m, d) {
  if (!audio || !audio.ctx || !(audio.vol && audio.vol.voices > 0)) return;
  const L = clamp(1 - d / 45) * audio.vol.voices; if (L <= 0.01) return;
  const s = clamp(m.sev || 0.3), cls = classOf(m.dt), cur = cls === 'shock' || cls === 'neural', hard = cur ? Math.max(0.6, s) : s, j = rnd(0.93, 1.08);
  if (hard < 0.12 && Math.random() < 0.6) return;
  const V = (f, dur, k, o) => audio._voice(f * j, dur, k * L, { formant: 1100, q: 3, attack: 0.02, ...o });
  const B = (f, dur, k, q, ty, de) => audio._burst(f, dur, k * L, q, ty, de || 0);
  const big = clamp(H, 0.3, 1.9);
  switch (kindOfBeast(sp)) {
    case 'dog': {
      const f = 1500 / Math.pow(big + 0.35, 0.9), n = cur ? 4 : hard > 0.6 ? 3 : hard > 0.3 ? 2 : 1;
      for (let i = 0; i < n; i++) V(f * (1.1 - i * 0.07), 0.12, 0.13, { slide: 0.55, delay: i * 0.17, formant: 1600 });
      if (hard > 0.5) V(f * 0.9, 0.7, 0.07, { slide: 0.7, vib: 40, vibHz: 8, delay: n * 0.17 + 0.08 });
      break;
    }
    case 'cat': V(420 / Math.sqrt(big), 0.35 + hard * 0.3, 0.13, { slide: 1.5, type: 'sawtooth', formant: 1500, vib: 30, vibHz: 22 }); B(2600, 0.3, 0.1, 0.8, 'bandpass', 0.2); break;
    case 'bear': V(115, 0.5 + hard * 0.7, 0.2, { slide: 0.75, formant: 520, vib: 12, vibHz: 21, type: 'sawtooth' }); V(170, 0.4 + hard * 0.5, 0.1, { slide: 0.7, formant: 900, vib: 14, vibHz: 24 }); break;
    case 'cow': V(cur ? 235 : 165, 0.6 + hard * 0.7, 0.2, { slide: 0.72, formant: 480, q: 2.5, attack: 0.07 }); V(cur ? 240 : 168, 0.5 + hard * 0.6, 0.09, { slide: 0.7, formant: 900, attack: 0.08 }); break;
    case 'horse': for (let i = 0; i < 5; i++) V(980 - i * 110, 0.13, 0.12, { slide: 0.85, vib: 70, vibHz: 17, delay: i * 0.1 }); break;
    case 'goat': V(sp === 'deer' || sp === 'elk' ? 620 : 390 / Math.sqrt(big), 0.4 + hard * 0.4, 0.13, { slide: 0.82, vib: 45, vibHz: 11, formant: 1300 }); break;
    case 'pig': for (let i = 0; i < (hard > 0.4 ? 3 : 1); i++) V(rnd(850, 1150), 0.24, 0.13, { slide: rnd(0.7, 1.3), type: 'square', formant: 2100, delay: i * 0.2 }); B(500, 0.2, 0.12, 1.2, 'bandpass'); break;
    case 'rodent': for (let i = 0; i < (cur ? 5 : 2); i++) V(rnd(2300, 2900), 0.07, 0.09, { slide: 0.7, formant: 3200, delay: i * 0.09 }); break;
    case 'bird': for (let i = 0; i < 3 + hard * 3; i++) V(rnd(900, 1300), 0.09, 0.11, { slide: 0.6, type: 'square', formant: 1900, q: 5, delay: i * 0.11 }); break;
    case 'bug': for (let i = 0; i < 8; i++) B(rnd(3200, 5200), 0.014, 0.22, 5, 'bandpass', i * 0.028); B(1800, 0.25, 0.08, 2, 'bandpass'); break;
    case 'lizard': B(2800, 0.5 + hard * 0.3, 0.2, 0.7, 'bandpass'); if (big > 0.5) V(75, 0.5, 0.13, { slide: 0.8, formant: 300 }); break;
    case 'frog': V(260, 0.12, 0.1, { slide: 1.4, formant: 700 }); break;
    case 'dead':
      // no pain in it: the breath knocked out of what is left of a chest; of a skeleton, the rattle
      if (sp === 'skeleton') { for (let i = 0; i < 4 + hard * 5; i++) B(rnd(1400, 2600), 0.03, 0.3, 6, 'bandpass', i * rnd(0.03, 0.05)); break; }
      V(sp === 'night_stalker' ? 62 : 84, 0.45 + hard * 0.5, 0.17, { slide: 0.8, formant: 420, q: 2.5, vib: 25, vibHz: 13, attack: 0.05 }); B(sp === 'night_stalker' ? 2400 : 700, 0.4 + hard * 0.3, 0.1, 0.8, 'bandpass', 0.05);
      break;
    default: break;
  }
}
