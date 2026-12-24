// Hands on somebody else: pressing on a wound, winding a bandage round an arm, feeling a neck for a pulse, rubbing some
// warmth back into it, pulling them up off the ground.
//
// What somebody is at is the server's to say (ai/aftermath.py): the pose in a snapshot's wp, and behind it on whom, and where
// on them - [pose, how long already, how frightened, which side leads, whom, part, face, u, v].  The body of it is a pose like
// any other (poses.js).  By the time this runs everybody has been posed, the ones on the ground too (fall.js), so it only moves
// the arms: each fist to a point on the other's skin, wherever that has got to by now; and shuffles whoever cannot reach it a
// little nearer.
import { unsettled } from '../matrices.js';
import * as THREE from 'three';
import { solveArm } from './ik.js';
import { skinAt } from './reactions.js';
import { tight } from './poses.js';

const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const wrap = (a) => a - 2 * Math.PI * Math.round(a / (2 * Math.PI));
const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;
const { sin, cos, max, abs, hypot, sqrt, PI, min } = Math;
const V = () => new THREE.Vector3();
const spot = () => ({ p: V(), n: V(), off: 0, free: false, theirs: false });
const PALM = 1.35;                                     // (px) the middle of a fist off the skin it lies on
const LIMB = /_(upper_arm|forearm|hand|thigh|shin|foot)$/;

// Somebody without a body to be seen: you, from inside (metres: to your right, up from your feet, before you; an arm is held out)
const ABOUT = { head: [0, 1.62, 0.12], neck: [0, 1.46, 0.1], chest: [0, 1.25, 0.17], back: [0, 1.25, 0.15], abdomen: [0, 1.02, 0.16], pelvis: [0, 0.9, 0.15], buttocks: [0, 0.9, 0.15],
  upper_arm: [0.28, 1.27, 0.1], forearm: [0.2, 1.1, 0.38], hand: [0.16, 1.08, 0.5], thigh: [0.13, 0.68, 0.16], shin: [0.13, 0.34, 0.2], foot: [0.13, 0.14, 0.3] };

// ================================================================================ places on somebody
const _S = { j: 'chest', p: V(), n: V() };
// on their skin, in the world: into o.p, and the way out of the skin there into o.n.  T: whom ({j, B, s} or, from inside, {at, yaw})
function skin(T, part, f, u, v, o) {
  if (T.at) {
    const side = part.startsWith('l_') ? -1 : 1, a = ABOUT[part.replace(/^[lr]_/, '')] || ABOUT.chest, s = sin(T.yaw), c = cos(T.yaw), x = a[0] * side;
    const out = T.behind ? -1 : 1, z = a[2] * out;                                     // (on the side of you that they stand on)
    o.p.set(T.at.x + c * x - s * z, T.at.y + a[1] - (v - 0.5) * 0.16, T.at.z - s * x - c * z); o.n.set(-s * out, 0, -c * out);
    return o;
  }
  skinAt(T.B, part, f, u, v, _S);
  const J = T.j[_S.j];
  o.p.copy(_S.p).applyMatrix4(J.matrixWorld); o.n.copy(_S.n).transformDirection(J.matrixWorld);
  return o;
}

// round a limb, or the trunk, at such a height of it: its middle there, and half how wide and how deep it is (in its joint's
// own frame).  null: there is no body to be seen
const _A = [0, 1, 2, 3].map(() => ({ j: 'chest', p: V(), n: V() }));
const _g = { J: null, c: V(), w: 1, d: 1 };
function girth(T, part, v, g = _g) {
  if (T.at) return null;
  if (part === 'back') part = 'chest'; else if (part === 'buttocks') part = 'pelvis';          // (those have only the one side)
  for (let f = 0; f < 4; f++) skinAt(T.B, part, f, 0.5, v, _A[f]);
  g.J = T.j[_A[0].j]; g.c.copy(_A[2].p).add(_A[3].p).multiplyScalar(0.5); g.c.z = (_A[0].p.z + _A[1].p.z) / 2;
  g.w = abs(_A[3].p.x - _A[2].p.x) / 2; g.d = abs(_A[1].p.z - _A[0].p.z) / 2;
  return g;
}
// the place at an angle round it (0 its front, a quarter turn its right), so far up it
function ring(g, a, up, o) {
  const x = sin(a), z = -cos(a);
  o.p.set(g.c.x + x * g.w, g.c.y + up, g.c.z + z * g.d).applyMatrix4(g.J.matrixWorld); o.n.set(x, 0, z).transformDirection(g.J.matrixWorld);
  return o;
}
// at which angle whoever is at it is
const _v = V(), _v2 = V(), _u = V();
function facing(g, me) { g.J.worldToLocal(_v.copy(me)); return Math.atan2(_v.x - g.c.x, -(_v.z - g.c.z)); }

// ================================================================================ what each hand does
// E: {T whom, part, f, u, v, t how long they have been at it, clock, lead (1: their right leads), down: whoever it is lies on the ground, me: between
// this one's shoulders (world), fwd: the way they face, sR, sL: their shoulders, k: metres a pixel}
// h: 1 the hand that leads, -1 the other.  o: {p, n: where, and the way out of the skin there; off: how far off it (px); free:
// nothing to do; theirs: it is their hand that comes to it}
const _h = spot(), _h2 = spot(), _h3 = spot(), _h4 = spot();

// hands on both their shoulders (or that far down the arms): each to the one it need not cross the other to get to
function shoulder(E, h, o, v) {
  const T = E.T, right = h * E.lead > 0;
  let s;
  if (T.at) s = right ? 'l_' : 'r_';
  else {
    const L = _v.setFromMatrixPosition(T.j.shoulderL.matrixWorld), R = _v2.setFromMatrixPosition(T.j.shoulderR.matrixWorld);
    const face = E.sR.distanceToSquared(L) + E.sL.distanceToSquared(R) <= E.sR.distanceToSquared(R) + E.sL.distanceToSquared(L);
    s = right === face ? 'l_' : 'r_';
  }
  const g = girth(T, s + 'upper_arm', v);
  return g ? ring(g, facing(g, E.me), 0, o) : skin(T, s + 'upper_arm', 0, 0.5, v, o);
}
// whichever side of a head, or a neck, is nearest
function side(E, part, v, o) {
  if (E.T.at) return skin(E.T, part, 0, 0.5, v, o);
  let best = 0, d0 = 1e9;
  for (const f of [0, 1, 2, 3]) { skin(E.T, part, f, 0.5, v, o); const d = o.p.distanceToSquared(E.me) + (o.n.y < -0.3 && E.down ? 9 : f === 1 && !E.down ? 1 : 0); if (d < d0) { d0 = d; best = f; } }
  return skin(E.T, part, best, 0.5, v, o);
}
// where two hands meet: before the one who takes it, as far as the other's arm goes
const _m = V();
function meet(E, low, out) {
  const T = E.T, k = E.k;
  if (E.sa) { low *= 0.74; out *= 0.74; }
  _m.copy(E.me).addScaledVector(E.fwd, out * k); _m.y -= low * k;
  if (T.at) { skin(T, 'r_hand', 0, 0.5, 0.5, _h4); return _m.lerp(_h4.p, 0.4); }
  if (!E.arm) E.arm = _v.setFromMatrixPosition(T.j.shoulderL.matrixWorld).distanceToSquared(E.me) < _v2.setFromMatrixPosition(T.j.shoulderR.matrixWorld).distanceToSquared(E.me) ? 'L' : 'R';
  const at = _v.setFromMatrixPosition(T.j['shoulder' + E.arm].matrixWorld), r = (T.B.upperArm + T.B.lowerArm - 3) * T.k * 0.97, l = at.distanceTo(_m);
  if (l > r) _m.lerp(at, 1 - r / l);
  return _m;
}

// a place on them - or, if they lie on it, or it is on the far side of a limb, as near to it round there as a hand gets
function upside(E, part, f, u, v, o) {
  skin(E.T, part, f, u, v, o);
  const limb = LIMB.test(part), g = E.down || limb ? girth(E.T, part, v) : null;
  if (!g) return o;
  g.J.worldToLocal(_v.copy(o.p));
  const a = Math.atan2((_v.x - g.c.x) / g.w, -(_v.z - g.c.z) / g.d), b = facing(g, E.me), d = wrap(a - b), most = limb ? 1.1 : 1.45;
  return abs(d) <= most ? o : ring(g, b + most * Math.sign(d), 0, o);
}
const wound = (E, o) => upside(E, E.part, E.f, E.u, E.v, o);

const _L = new THREE.Matrix4();
const HANDS = {
  // the hand on what lies there, by its grip
  takeup(E, h, o) {
    const L = E.T.lie, at = E.T.thing;
    if (h < 0 || !at) { o.free = true; return; }
    if (L) { L.grip(_L); o.p.setFromMatrixPosition(_L); } else { o.p.set(at.x, at.y + 0.04, at.z); }
    o.n.set(0, 1, 0); o.off = -0.75;
  },
  // ... and to the ground itself, before them: a stone, a clod of it
  scoop(E, h, o) {
    if (h < 0 || E.t > 0.5) { o.free = true; return; }
    const g = E.T.thing; o.p.set(g.x, g.y, g.z); o.n.set(0, 1, 0); o.off = -0.75;
  },
  // the heel of one hand on it, the other on top of that
  press(E, h, o) { wound(E, o); o.off = (h > 0 ? 0 : 1.9) + 0.25 * sin(E.clock * 2.4); },
  // one holds the end of it; the other goes round and round, and pulls it tight
  bind(E, h, o) {
    const g = girth(E.T, E.part, clamp(E.v, 0.2, 0.8)), limb = LIMB.test(E.part), w = E.t * 6.6 * E.lead;
    if (!g) { skin(E.T, E.part, E.f, E.u, E.v, o); if (h > 0) { o.p.y += 0.06 * sin(w); o.off = 1.6 + 1.4 * cos(w); } return; }
    // (from where whoever is at it stands, and never round the far side of what lies on the ground)
    const at = facing(g, E.me);
    if (h < 0) { ring(g, at - 0.8 * E.lead, limb ? 1.1 : 0, o); return; }
    // (over it and back under it: no arm goes all the way round and stays on its own side of it)
    const s = sin(w);
    ring(g, at + E.lead * (limb ? 1.55 : 0.75) * s, 0.8 * sin(E.t * 1.3) + (limb ? 0.9 * cos(w) : 0), o); o.off = (limb ? 1.1 + 0.8 * cos(w) : 0.7) + 3 * tight(E.t);
  },
  rub(E, h, o) {
    // (a limb between both hands; otherwise both their arms)
    const limb = LIMB.test(E.part), w = 1.6 * h * sin(E.clock * 12.5);
    if (!limb) { shoulder(E, h, o, 0.62 + 0.24 * sin(E.clock * 12.5 + (h > 0 ? 0 : PI))); return; }
    const g = girth(E.T, E.part, 0.5);
    if (g) ring(g, facing(g, E.me) + 0.95 * h * E.lead, w, o); else skin(E.T, E.part, E.f, 0.5, 0.5 + 0.1 * w, o);
  },
  // a limb held in both hands and turned a little to the light; a chin lifted; by the shoulder, and a hand near it
  letsee(E, h, o) {
    const p = E.part;
    if (LIMB.test(p)) {
      const g = girth(E.T, p, h > 0 ? 0.95 : 0.12), w = 0.2 * sin(E.clock * 1.6);
      if (g) ring(g, facing(g, E.me) + (h > 0 ? 0.55 : -0.9) * E.lead + w, 0, o); else skin(E.T, p, E.f, 0.5, h > 0 ? 0.95 : 0.12, o);
    } else if (p === 'head' || p === 'neck') { if (h > 0) skin(E.T, 'head', 0, 0.5, 0.98, o); else side(E, 'head', 0.6, o); } else if (h < 0) shoulder(E, h, o, 0.12); else { skin(E.T, p, E.f, E.u, E.v, o); o.off = 2 + 1.2 * sin(E.clock * 1.9); }
  },
  // by the one shoulder, the other arm; and pats it
  steadying(E, h, o) { shoulder(E, h, o, h > 0 ? 0.12 : 0.5); if (h > 0 && E.t > 1.2) o.off = 1.6 * max(0, sin(E.clock * 7.5)) * (sin(E.clock * 1.1) > 0.1 ? 1 : 0); },
  // (a hand laid on them: on the shoulder, or by whatever it is that is hurt)
  kneelby(E, h, o) {
    if (h < 0) { o.free = true; return; }
    if (/head|neck|chest|back|upper_arm/.test(E.part)) { shoulder(E, h, o, 0.1); return; }
    const g = girth(E.T, E.part, 0.15); if (g) ring(g, facing(g, E.me), 0, o); else upside(E, E.part, E.f, 0.5, 0.15, o);
  },
  // shaken by the shoulders, then a hand to the cheek
  rouse(E, h, o) {
    const c = E.t % 3.1, w = c < 1.7 ? 0.035 * sin(E.clock * 27) : 0;
    if (c < 1.8 || h < 0) { shoulder(E, h, o, 0.14); o.p.x += w; o.p.z += w * 0.7; } else { side(E, 'head', 0.72, o); o.off = 1.8 * abs(sin(E.clock * 9)); }
  },
  // theirs taken; the other hand under their arm; and let go once they are up
  helpup(E, h, o) {
    if (E.t > 1.9) o.free = true; else if (h > 0) { o.p.copy(meet(E, 6.5, 6.5)); o.n.set(0, 0, 0); o.theirs = true; } else {
      // (the other hand under that same arm of theirs)
      const g = E.arm ? girth(E.T, (E.arm === 'L' ? 'l_' : 'r_') + 'upper_arm', 0.7) : null;
      if (g) ring(g, facing(g, E.me), 0, o); else shoulder(E, h, o, 0.8);
    }
  },
  holdhand(E, h, o) { o.p.copy(meet(E, 6.4, 5)); o.n.set(0, h > 0 ? 1 : -1, 0); o.off = -0.55; o.theirs = h > 0; },
  pulse(E, h, o) { if (h > 0) { side(E, 'neck', 0.4, o); o.off = E.t < 0.6 ? 2 : -0.2; } else upside(E, 'chest', 0, 0.5, 0.45, o); },
  // (whose leg it is: a hand on the shoulder of the one down there)
  beheld(E, h, o) { if (h > 0 && E.f !== 1 && /thigh|shin|foot/.test(E.part)) shoulder(E, h, o, 0.02); else o.free = true; },
};
Object.assign(HANDS, { staunch: HANDS.press, dress: HANDS.bind, chafe: HANDS.rub });
const DOWN = new Set(['takeup', 'scoop', 'rouse', 'kneelby', 'press', 'bind', 'chafe', 'holdhand', 'pulse']);

// ================================================================================ and everybody who is at it
const _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _pole = V(), UP = new THREE.Vector3(0, 1, 0);
let ROLL = null, BAND = null;

// A joint between how the pose has it and how the hand needs it.  Both of them move, and the shorter way round from the one to
// the other may be this way now and that way in a moment: it keeps to the way it took.  H: {a, b: the two as they were, way}
function between(to, a, b, w, H) {
  if (!H.way) H.way = a.dot(b) < 0 ? -1 : 1;
  else { if (H.a.dot(a) < 0) H.way = -H.way; if (H.b.dot(b) < 0) H.way = -H.way; }
  H.a.copy(a); H.b.copy(b);
  let c = a.dot(b) * H.way;
  if (c < -0.8) { H.way = -H.way; c = -c; }                                             // (all the way round: that is no way any more)
  const t = Math.acos(clamp(c, -1, 1)), s = sin(t), p = s < 1e-3 ? 1 - w : sin((1 - w) * t) / s, q = (s < 1e-3 ? w : sin(w * t) / s) * H.way;
  return to.set(a.x * p + b.x * q, a.y * p + b.y * q, a.z * p + b.z * q, a.w * p + b.w * q).normalize();
}

// a step of that much of the way there, and no longer than so far
function move(A, x, z, q, most) {
  let mx = (x - A.x) * q, mz = (z - A.z) * q; const m = hypot(mx, mz);
  if (m > most) { mx *= most / m; mz *= most / m; }
  A.x += mx; A.z += mz;
}

export class Aid {
  constructor(game) { this.game = game; this.on = new Map(); }

  // once everybody has been posed
  update(dt) {
    const ents = this.game.entities && this.game.entities.map;
    if (!ents) return;
    for (const [id, e] of ents) {
      const s = e.last, M = e.model, ok = !!(M && M.j && M.B && M.wpS && M.j.shoulderR);
      let A = this.on.get(id);
      let wp = s && s.wp;
      const gr = wp && wp[0] === 'scoop', up = gr || wp && wp[0] === 'takeup';
      if (gr) wp = [wp[0], wp[1], wp[2], wp[3], 'ground', 'item'];
      // (what is newest of them is a moment ahead of what is to be seen: the hand stays on it until it has it)
      if (A && ok && A.name === 'takeup' && A.wp && up && wp.length < 5 && M.arms && !M.arms.w && (A.over += dt) < 0.6) wp = A.wp;
      const want = ok && wp && wp.length > 4 && HANDS[wp[0]] && M.wpS.on && M.wpS.name === wp[0] && (!s.hw || up && (wp[3] < 0 || !M.arms.w)) && !(e.dist > 34);
      if (!want && !A) continue;
      if (!ok) { this._drop(id, A); continue; }
      if (!A) this.on.set(id, A = { R: hand(), L: hand(), G: hand(), x: 0, z: 0, turn: 0, bow: 0, back: 0, side: 0, clock: (id.length * 1.7) % 5, arm: null, name: null, cloth: null, wp: null, over: 0 });
      if (A.name === 'takeup' && !want && M.arms.w) { this._drop(id, A); continue; }        // (they have it: npcweapon.js goes on from there)
      try { this._one(M, want ? wp : null, A, dt, e.dist || 0); } catch (err) { if (!this.err) { this.err = 1; console.warn('a hand on somebody', err); } }
      if (want) { A.wp = wp; if (wp === s.wp) A.over = 0; }
      if (!want && A.R.k <= 0 && A.L.k <= 0 && hypot(A.x, A.z) < 0.004 && abs(A.turn) < 0.01 && A.bow < 0.01) this._drop(id, A);
    }
    for (const [id, A] of this.on) if (!ents.has(id)) this._drop(id, A);
  }

  _drop(id, A) { if (A) this._cloth(A, null); this.on.delete(id); }

  _whom(id) {
    const g = this.game, p = g.player;
    if (id === 'player' || id === (g.playerId || 'player')) return p && p.pos ? { at: { x: p.pos.x ?? p.pos[0], y: p.pos.y ?? p.pos[1], z: p.pos.z ?? p.pos[2] }, yaw: p.yaw || 0 } : null;
    const e = g.entities.map.get(id), M = e && e.model;
    if (e && e.type === 'item') return { thing: e.obj.position, lie: M && M.lie && M.grip ? M : null };
    // (it is theirs already, says the server; what is to be seen of them is a moment behind that: index.js lifted)
    if (!e && g.arsenal && g.arsenal.up) for (const r of g.arsenal.up.values()) if (r.id === id) return { thing: r.at, lie: r.L };
    return M && M.j && M.B && M.j.shoulderR ? { j: M.j, B: M.B, M, s: e.last, k: M.s } : null;
  }

  // the ground a step before them, to the side of the hand that goes there
  _ground(M, s) {
    const g = M.group; g.updateWorldMatrix(true, false); _v.setFromMatrixPosition(g.matrixWorld); _v2.set(s < 0 ? -0.12 : 0.12, 0, -0.42).transformDirection(g.matrixWorld);
    return { thing: { x: _v.x + _v2.x * 0.44, y: _v.y + 0.02, z: _v.z + _v2.z * 0.44 } };
  }

  _one(M, wp, A, dt, far) {
    if (!wp || wp[4] !== 'ground') A.gr = null;
    const j = M.j, B = M.B, T = wp ? wp[4] === 'ground' ? A.gr || (A.gr = this._ground(M, wp[3])) : this._whom(wp[4]) : null, E = this._E || (this._E = { me: V(), fwd: V(), sR: V(), sL: V() });
    A.clock += dt;
    if (wp && A.name !== wp[0]) { A.name = wp[0]; A.arm = null; }
    M.group.updateWorldMatrix(true, true); unsettled(M.group);                  // (their joints move again from here on)
    let up = null;
    if (T) {
      if (T.M) { T.M.group.updateWorldMatrix(true, true); unsettled(T.M.group); }
      E.T = T; E.part = wp[5] || 'chest'; E.f = wp[6] || 0; E.u = wp[7] ?? 0.5; E.v = wp[8] ?? 0.5; E.t = M.wpS.t; E.clock = A.clock; E.lead = wp[3] < 0 ? -1 : 1; E.arm = A.arm; E.k = M.s; E.sa = B.grip ? 1 : 0;
      E.up = wp[0] === 'helpup'; E.down = DOWN.has(wp[0]) || (E.up && !!(T.s && T.s.dn));
      this._me(M, E);
      if (E.down && T.M && T.M.fall && T.M.fall.on) T.M.fall.hush();
      if (T.at) T.behind = (E.me.x - T.at.x) * -sin(T.yaw) + (E.me.z - T.at.z) * -cos(T.yaw) < 0;
      this._near(M, E, A, wp[0], dt);
      up = {};
      for (const h of [1, -1]) {
        const o = this._aim(wp[0], E, h, h > 0 ? _h2 : _h3);
        if (!o.free) { j.chest.worldToLocal(o.p); up[h * E.lead > 0 ? 'R' : 'L'] = o; }
      }
      A.arm = E.arm;
      if (wp[0] === 'takeup' && M.arms) M.arms.bent = { x: A.x, z: A.z, turn: A.turn, bow: A.bow };
    } else { const q = Math.exp(-dt * 5); move(A, 0, 0, 1 - q, 2 * dt); A.turn *= q; A.bow *= q; A.back *= q; A.side = 0; this._shift(M, A); }
    for (const nm of ['R', 'L']) {
      const H = A[nm], sh = j['shoulder' + nm], el = j['elbow' + nm], o = up && up[nm];
      H.k = clamp(H.k + (o ? dt / 0.32 : -dt / 0.28));
      if (!(H.k > 0)) { H.set = false; H.way = 0; continue; }
      const q0 = _q.copy(sh.quaternion), e0 = el.rotation.x, w = smooth(H.k);
      if (o) {
        // (no hand is thrown across a room, wherever it is wanted next)
        if (H.set) { const l = H.p.distanceTo(o.p); if (l > 1e-4) H.p.lerp(o.p, Math.min(1 - Math.exp(-dt * 22), 4.5 * dt / M.s / l)); } else { H.p.copy(o.p); H.set = true; }
        solveArm(sh, el, B, H.p, _pole.set(nm === 'R' ? 0.8 : -0.8, -0.9, 0.4));
        H.q.copy(sh.quaternion); H.e = el.rotation.x;
      }
      between(sh.quaternion, q0, H.q, w, H); el.rotation.set(lerp(e0, H.e, w), 0, 0);
      if (o && o.theirs && T.M && A.arm) this._give(T, A.arm, w, A.G); else if (H.k >= 1 || !T) A.G.way = 0;
    }
    const lead = wp && (wp[3] < 0 ? 'L' : 'R');
    this._cloth(A, T && (wp[0] === 'bind' || wp[0] === 'dress') && A[lead].k > 0.7 && far < 16 ? [M, T, wp, lead] : null);
  }

  _aim(name, E, h, o) {
    o.off = 0; o.free = o.theirs = false;
    HANDS[name](E, h, o);
    if (!o.free) o.p.addScaledVector(o.n, (o.n.lengthSq() ? PALM + o.off : 0) * E.k);          // (a palm's thickness off the skin)
    return o;
  }

  _me(M, E) {
    const j = M.j;
    E.sR.setFromMatrixPosition(j.shoulderR.matrixWorld); E.sL.setFromMatrixPosition(j.shoulderL.matrixWorld);
    E.me.addVectors(E.sR, E.sL).multiplyScalar(0.5); E.fwd.set(0, 0, -1).transformDirection(M.group.matrixWorld);
  }

  // Where they are at it from.  The server has them beside whoever it is, as near as it knows - how somebody has come to lie is
  // the browser's doing (fall.js).  So: by one who lies there, on their knees, square to them, at the place that is hurt;
  // before one who stands, a step nearer if their hands do not get there.  And bent as far down to it as that takes
  _near(M, E, A, name, dt) {
    const T = E.T, B = M.B, k = E.k, r = (B.upperArm + B.lowerArm - 3) * k * 0.95, at = _u.setFromMatrixPosition(M.j.hips.matrixWorld), hx = at.x, hz = at.z;
    const one = this._aim(name, E, 1, _h2), two = this._aim(name, E, -1, _h3), o = one.free ? two : one;
    let x = 0, z = 0, turn = 0, low = 0;                       // (sa: a person's arms, shorter than all this was written for: nearer, and further down)
    if (name === 'scoop') { /* (the ground is wherever they reach down to: no step to it) */ } else if (E.down && T.j) {
      const a = _v.setFromMatrixPosition(T.j.hips.matrixWorld), ax = a.x, az = a.z, c = _v2.setFromMatrixPosition(T.j.neck.matrixWorld), p = o.theirs ? _pole.setFromMatrixPosition(T.j['shoulder' + (E.arm || 'R')].matrixWorld) : o.p;
      let ux = c.x - ax, uz = c.z - az; const l = hypot(ux, uz);
      if (l > 0.12) {
        ux /= l; uz /= l;
        // (this side of them, or that: whichever they came to, and they stay there)
        const s = (hx - ax) * -uz + (hz - az) * ux; if (!A.side || s * A.side < -0.25) A.side = s >= 0 ? 1 : -1;
        const nx = -uz * A.side, nz = ux * A.side, along = (p.x - ax) * ux + (p.z - az) * uz, off = max((E.up ? 0.62 : 0.54) - E.sa * 0.08, (p.x - ax) * nx + (p.z - az) * nz + 0.4 - E.sa * 0.1);
        const wx = ax + ux * along + nx * off, wz = az + uz * along + nz * off;
        x = wx - hx; z = wz - hz;
        turn = wrap(Math.atan2(-(p.x - wx), -(p.z - wz)) - Math.atan2(-E.fwd.x, -E.fwd.z));
      }
    } else if (name === 'takeup') {
      // (an arm's length short of it, the shoulder it hangs from toward it)
      const p = o.p, dx = hx - p.x, dz = hz - p.z, l = hypot(dx, dz), w = (M.B.grip ? 7.4 : 9) * k, nx = l > 0.06 ? dx / l : -E.fwd.x, nz = l > 0.06 ? dz / l : -E.fwd.z;
      x = p.x + nx * w - hx; z = p.z + nz * w - hz; turn = wrap(Math.atan2(nx, nz) + 0.32 * E.lead - Math.atan2(-E.fwd.x, -E.fwd.z));
    } else if (!E.up) {
      let n = 0;
      for (const [i, q] of [one, two].entries()) {
        if (q.free) continue;
        const from = (i ? -1 : 1) * E.lead > 0 ? E.sR : E.sL, dx = q.p.x - from.x, dy = q.p.y - from.y, dz = q.p.z - from.z, d = hypot(dx, dz), more = max(0, d - sqrt(max(0, r * r - dy * dy)));
        if (d > 1e-3) { x += dx / d * more; z += dz / d * more; n++; }
      }
      if (n) { x /= n; z /= n; }
    }
    const leg = /pelvis|buttocks|thigh|shin|foot/.test(E.part), sa = M.B.grip ? 1 : 0, lim = E.down ? 1.1 : (leg ? 0.14 : 0.2) + sa * 0.14, l = hypot(x, z), f = l > lim ? lim / l : 1, q = 1 - Math.exp(-dt * 6);
    move(A, x * f, z * f, q, (E.down ? 1.7 : 2) * dt); A.turn += (clamp(turn, -1.5, 1.5) - A.turn) * q;
    const b0 = A.bow; A.bow = 0; this._shift(M, A); this._me(M, E);
    // (how much too high the shoulders still are, and how far over that has them bent)
    for (const [i, h] of [[1, one], [-1, two]]) {
      this._aim(name, E, i, h); if (h.free) continue;
      const from = i * E.lead > 0 ? E.sR : E.sL, d = hypot(h.p.x - from.x, h.p.z - from.z);
      low = max(low, from.y - h.p.y - sqrt(max(0, r * r - Math.min(d, r * 0.7) ** 2)));
    }
    const up = _v.set(0, 1, 0).transformDirection(M.j.chest.matrixWorld).y, want = clamp(low / (9.5 * k * max(0.4, sqrt(max(0, 1 - up * up)))), 0, name === 'takeup' || name === 'scoop' ? max(0, 1.5 + sa * (name === 'scoop' ? 0.5 : 0.3) - Math.acos(clamp(up, -1, 1))) * (name === 'scoop' ? min(1, E.t / 0.3) : 1) : (E.down ? 0.95 : leg ? 0.34 : 0.28) + sa * 0.22);
    A.bow = b0 + (want - b0) * (sa && name === 'scoop' && want < b0 ? 1 - Math.exp(-dt * 11) : q);
    if (A.bow > 0.005) { M.j.spine.rotation.x -= A.bow * 0.55; M.j.chest.rotation.x -= A.bow * 0.45; M.j.neck.rotation.x += A.bow * 0.55; M.j.spine.updateWorldMatrix(false, true); this._me(M, E); }
    // (and never head against head: back from it, as far as that takes)
    if (T.j && !E.down) {
      const a = _v.setFromMatrixPosition(M.j.head.matrixWorld), b = _v2.setFromMatrixPosition(T.j.head.matrixWorld), dx = a.x - b.x, dz = a.z - b.z, d = hypot(dx, dz), least = 0.5 * sqrt(max(0, 1 - ((a.y - b.y) / 0.5) ** 2));
      const w = clamp(least - d + A.back, 0, 0.3); A.back += (w - A.back) * q;
      if (A.back > 0.004) { const n = d || 1; M.j.hips.parent.getWorldQuaternion(_q2).invert(); M.j.hips.position.add(_u.set(dx / n * A.back, 0, dz / n * A.back).applyQuaternion(_q2).divideScalar(M.s)); M.j.hips.updateWorldMatrix(false, true); this._me(M, E); }
    }
  }

  _shift(M, A) {
    const h = M.j.hips;
    if (hypot(A.x, A.z) > 0.004 || abs(A.turn) > 0.004) {
      h.parent.getWorldQuaternion(_q2).invert();
      h.position.add(_u.set(A.x, 0, A.z).applyQuaternion(_q2).divideScalar(M.s)); h.quaternion.premultiply(_q2.setFromAxisAngle(UP, A.turn));
    }
    if (A.bow > 0.005) { M.j.spine.rotation.x -= A.bow * 0.55; M.j.chest.rotation.x -= A.bow * 0.45; }
    h.updateWorldMatrix(false, true);
  }

  // the other's own hand goes to the one that takes it
  _give(T, s, w, G) {
    const sh = T.j['shoulder' + s], el = T.j['elbow' + s], e0 = el.rotation.x;
    _q.copy(sh.quaternion); _u.copy(_m); sh.parent.worldToLocal(_u);
    solveArm(sh, el, T.B, _u, _pole.set(s === 'R' ? 0.8 : -0.8, -0.8, 0.5));
    _q2.copy(sh.quaternion); between(sh.quaternion, _q, _q2, w, G); el.rotation.set(lerp(e0, el.rotation.x, w), 0, 0);
    sh.updateWorldMatrix(false, true);
  }

  // the bandage: the roll in the hand that winds it, and the strip of it from there to the place
  _cloth(A, c) {
    if (!c) { if (A.cloth) { for (const m of A.cloth) { m.removeFromParent(); m.material.dispose(); } A.cloth = null; } return; }
    const g = this.game.arsenal && this.game.arsenal.group;
    if (!g) return;
    const [M, T, wp, lead] = c, k = M.s;
    if (!ROLL) { ROLL = box(2.3, 2.3, 1.8); BAND = box(1, 1, 1); }
    if (!A.cloth) { A.cloth = [ROLL, BAND].map((q) => new THREE.Mesh(q, new THREE.MeshBasicMaterial({ vertexColors: true }))); g.add(...A.cloth); }
    const [roll, band] = A.cloth, grip = M.j['grip' + lead], L = clamp(M.lightF ?? 1, 0.05, 1.1);
    grip.updateWorldMatrix(true, false);
    roll.position.set(0, -0.9, -0.6).applyMatrix4(grip.matrixWorld); grip.getWorldQuaternion(roll.quaternion); roll.scale.setScalar(k);
    for (const m of A.cloth) m.material.color.setRGB(0.93 * L, 0.9 * L, 0.82 * L);
    const o = skin(T, wp[5] || 'chest', wp[6] || 0, wp[7] ?? 0.5, wp[8] ?? 0.5, _h), at = o.p.addScaledVector(o.n, 0.35 * k), l = at.distanceTo(roll.position);
    band.visible = l > 0.04 && l < 0.6;
    if (band.visible) { band.position.copy(at).lerp(roll.position, 0.5); band.scale.set(1.5 * k, 0.18 * k, l); band.lookAt(roll.position); }
  }
}

const hand = () => ({ k: 0, p: V(), q: new THREE.Quaternion(), e: 0, set: false, a: new THREE.Quaternion(), b: new THREE.Quaternion(), way: 0 });
// (lit from above, as people are)
function box(x, y, z) {
  const b = new THREE.BoxGeometry(x, y, z), n = b.attributes.normal, c = new Float32Array(n.count * 3);
  for (let i = 0; i < n.count; i++) c.fill(n.getY(i) > 0.5 ? 1 : n.getY(i) < -0.5 ? 0.62 : abs(n.getX(i)) > 0.5 ? 0.86 : 0.76, i * 3, i * 3 + 3);
  b.setAttribute('color', new THREE.BufferAttribute(c, 3)); b.userData.shared = true;
  return b;
}
