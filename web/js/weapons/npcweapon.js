// People and their weapons (third person): how a weapon sits in someone's hands, on their hip or across their back,
// and how it moves when they use it.
//
//   holds.js     where each kind of weapon is on them, and which way it points, as they stand about with it, walk, run and
//                bring it to bear: a rifle's stock against the shoulder and the cheek down on it, a pistol out in both hands,
//                a spear levelled in both, a minigun hung from its handles - and somebody who can't work the thing they hold,
//                holding it wrong
//   strikes.js   the blows: drawn back, driven in to the very place they land, and what becomes of the weapon then
//   handling.js  what else people do with a weapon in their hands: look it over, try the action, find its balance, spin it on
//                a finger, wipe it, clear a jam, hold it out for somebody to take
//   reload.js    a reload, as the weapon feeds (the same account of it your own hands follow): the magazine out and a fresh
//                one in, a revolver filled round by round, a double gun broken open, a blunderbuss stood on its butt and
//                loaded down the muzzle, a prod's battery changed - the round, the horn, the ramrod in the other hand (ammo.js)
//
// Here they become one: each frame says where the right fist is and how the weapon lies in it (a hold), whatever it comes
// from; one passes into the next over a moment; then the weapon is put there and both arms are solved onto it (ik.js), so a
// hand is always on what it holds.  A shot kicks it back and up and through the shoulder behind it.  Drawn, it comes out of
// where it was carried - the hip, the back, the belt - and goes back there.
// Carrying: weapons not in hand are holstered - a pistol on the right hip, a blade on the left, a long gun slung across
// the back, a spear upright on the back, a prod at the hip.
// How a body takes a blow is reactions.js (and moves.js, the library of what it does): it knocks the aim off (rx.gun) and
// takes the other hand off the gun to where it hurts.
import * as THREE from 'three';
import { buildWeapon, poseLash, WEAPON_TEXELS_PER_SKIN_PX } from './wmodel.js';
import { feedOf, inHand, reloadAt, reloadSounds, trips } from './reload.js';
import { ammoSpec, ammoMesh } from './ammo.js';
import { solveArm, swivel } from './ik.js';
import { hold, holdName, kindOf, measures, newHold, copyHold, clearHold, mixHold, INFIST, LONG, HEAVY, PISTOL, TW, BOW, SD, PW, LX, LZ, RX, RZ, DROP, FEET, NOD, LOOK, COCK, SHR, EYES, IN, LY, RY, NB } from './holds.js';
import { Strike, strikeFor, BARE } from './strikes.js';
import { Act } from './handling.js';
import { footOf, legTo } from '../gait.js';

export { solveArm };

let ARS = null;
export function setArsenal(a) { ARS = a; }

const K = 1 / WEAPON_TEXELS_PER_SKIN_PX;       // weapon texels -> skin pixels
const _v = new THREE.Vector3(), _v2 = new THREE.Vector3(), _v3 = new THREE.Vector3(), _q = new THREE.Quaternion(), _m = new THREE.Matrix4();
const _x = new THREE.Vector3(), _y = new THREE.Vector3(), _z = new THREE.Vector3(), _qa = new THREE.Quaternion(), _qb = new THREE.Quaternion();
const X1 = new THREE.Vector3(1, 0, 0), Z1 = new THREE.Vector3(0, 0, 1);
// from one way of lying into another: the length of it by the shortest arc, and about its own axis as much as that leaves to
// turn (between two orientations taken as a whole it swings wide whenever it also has to turn over)
const _aa = new THREE.Vector3(), _ab = new THREE.Vector3(), _aq = new THREE.Quaternion(), _ar = new THREE.Quaternion(), _as = new THREE.Quaternion(), _at = new THREE.Quaternion();
const wrap = (a) => (a > Math.PI ? a - 2 * Math.PI : a <= -Math.PI ? a + 2 * Math.PI : a);
// how far b is turned about its own length, measured from a carried over by the shortest way: that carrying is left in _aq
function twist(a, b) {
  _aq.setFromUnitVectors(_aa.set(1, 0, 0).applyQuaternion(a), _ab.set(1, 0, 0).applyQuaternion(b));
  _ar.copy(_aq).multiply(a).invert().multiply(b);
  return wrap(2 * Math.atan2(_ar.x, _ar.w));
}
function arc(a, b, u, out) {
  const t = twist(a, b); _as.copy(a); _at.identity().slerp(_aq, u);
  return out.copy(_at).multiply(_as).multiply(_ar.setFromAxisAngle(X1, t * u));
}
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const Q_NOSE = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), -Math.PI / 2);     // a round's nose along the barrel
// the other's body, as something not to be stood through: [joint, how far up it, how thick]
const BODY = [['head', 4, 4.8], ['chest', 3, 3.6], ['hips', 2, 3.4]];
// how far back the hand comes when somebody is right in front of it (px)
const NEAR = { pistol: 5.4, pistol2: 4.2, long: 3.2, heavy: 1.2, knife: 2.6, sword: 3.2, great: 2, chop: 2.4, club: 2, prod: 3.6, spear: 3.2, axe: 1.5 };

// a world-space weapon material lit like the person holding it (its colour scaled by their light, its glow its own)
function weaponMaterial(A) {
  return new THREE.MeshLambertMaterial({ map: A.tex, emissiveMap: A.gtex || null, emissive: A.gtex ? new THREE.Color(1, 1, 1) : new THREE.Color(0, 0, 0) });
}

// where the weapon and the hands are, as drawn: the right fist (F), how the weapon lies (Q), where along it that hand has it;
// the left hand (L)
const newWay = () => ({ k: 0, Q: new THREE.Quaternion(), b: new THREE.Vector3() });      // (k: -1 straight there, 1 only the hand goes wide, 2 by way of Q)
const newPlace = () => ({ F: new THREE.Vector3(), Q: new THREE.Quaternion(), at: 0, ay: 0, air: 0, L: new THREE.Vector3(), pR: new THREE.Vector3(1, -0.7, 0.5), pL: new THREE.Vector3(-0.8, -1, 0.2) });

// ------------------------------------------------------------------------------------------------- the person's arms
// moved, turned and bowed so much further than their own pose has them, as whatever they had their hands on needed it (aid.js)
const _bq = new THREE.Quaternion(), _bv = new THREE.Vector3(), UP1 = new THREE.Vector3(0, 1, 0);
export function bentTo(M, A, k = 1) {
  const h = M.j.hips;
  if (Math.hypot(A.x, A.z) > 0.004 || Math.abs(A.turn) > 0.004) {
    h.parent.getWorldQuaternion(_bq).invert();
    h.position.add(_bv.set(A.x * k, 0, A.z * k).applyQuaternion(_bq).divideScalar(M.s)); h.quaternion.premultiply(_bq.setFromAxisAngle(UP1, A.turn * k));
  }
  if (A.bow > 0.005) { M.j.spine.rotation.x -= A.bow * 0.55 * k; M.j.chest.rotation.x -= A.bow * 0.45 * k; }
}

export class NpcArms {
  constructor(model) {
    this.m = model;
    this.w = null; this.wid = null; this.hold = null; this.kind = null; this.M = null;
    this.hol = new Map();                   // wid -> {w, slot}
    this.kick = 0; this.kickV = 0; this.shot = 0;
    this.swing = null;                      // a blow on its way (strikes.js)
    this.guard = null;                      // ... or somebody else's, caught on what they hold
    this.reload = null;                     // {t, dur, n (rounds that go in), sound(name, where, how many)}
    this.act = null;                        // what else they are doing with it (handling.js)
    this.R = {};                            // ... and where in it they are (reload.js)
    this.prop = null; this.propKey = null;  // what the other hand is bringing to the gun
    this.t = 0; this.f = -1;
    // from one hold into the next
    this.T = newHold(); this.H = newHold();
    this.cur = newPlace(); this.frm = newPlace(); this.now = newPlace();
    this.key = ''; this.bt = 1; this.bd = 0.3;
    this.Lkey = ''; this.lt = 1; this.lbd = 0.2; this.lx = null; this.lfrm = new THREE.Vector3(); this.lon = false; this.sh = new THREE.Vector3(); this.pu = new THREE.Vector3(); this.way = newWay(); this.hc = null;
    this.b = new Float64Array(NB); this.bf = new Float64Array(NB); this.ref = false;
    this.eR = new THREE.Vector3(); this.eL = new THREE.Vector3(); this.tu = new THREE.Vector3();
    this.draw = null; this.stow = null;
    this.aimW = new THREE.Vector3(); this.aimOn = false; this.aimC = new THREE.Vector3();
    this.at = new THREE.Vector3(3, 3, -14); this.eye = new THREE.Vector3(0, 0, -6);
    this.C = { M: null, cW: 8, cH: 6, cD: 4, bu: 0, R: 9.3, sx: 6, sy: 4.5, aim: null, t: 0, move: 0, step: 0, hipH: 18, v: 0, bad: 0.5 };
  }

  dispose() {
    this._prop(null);
    if (this.stow) { this.stow.w.dispose(); this.stow = null; }
    if (this.w) { this.w.dispose(); this.w = null; }
    for (const h of this.hol.values()) h.w.dispose();
    this.hol.clear();
  }

  _spec(wid) { return wid && ARS ? ARS.get(wid) : null; }

  _setWeapon(wid, holstered) {
    if (wid === this.wid && (this.w || !wid)) return;
    // one put away goes back to where it is carried (kept in the hand until it is there)
    if (this.w && !wid && holstered && holstered.includes(this.wid) && !this.stow && this.f >= 0) {
      this.stow = { w: this.w, spec: this.spec, wid: this.wid, kind: this.kind, M: this.M, t: 0, dur: this.hold === 'long' || this.kind === 'spear' ? 0.55 : 0.42 };
      this._prop(null); this._settle(); this.w = null; this.wid = null; this.act = null; this.reload = null; this.lash = null;
      this._say(INFIST.has(this.kind) ? 'sheathe' : 'holster');
      return;
    }
    if (this.w) { this.w.dispose(); this.w = null; }
    this._prop(null);
    this.wid = wid; this.act = null;
    if (!wid) return;
    const spec = this._spec(wid);
    if (!spec) { this.wid = null; return; }            // (asked for; tried again next frame)
    this.spec = spec;
    this.w = buildWeapon(spec, { material: weaponMaterial });
    this.w.group.scale.setScalar(K);
    const a = spec.a, was = this.hol.get(wid);
    this.M = measures(this.w, K); this.kind = kindOf(a, this.M);
    this.hold = INFIST.has(this.kind) ? 'hand' : this.kind;
    if (this.stow) { this.stow.w.dispose(); this.stow = null; }
    // out of wherever it was carried
    if (was) was.w.group.updateMatrix();
    // (up off the ground, where it lay: ground)
    const up = !was && ARS && ARS.risen ? ARS.risen(wid, this.m) : null;
    if (up && this.bent) this.bend = { ...this.bent, t: 0 };
    this.bent = null;
    this.draw = up ? { t: 0, reach: 0, dur: this.hold === 'long' || this.kind === 'spear' ? 0.6 : 0.46, h: { F: new THREE.Vector3(), Q: new THREE.Quaternion() }, on: { matrixWorld: up }, x: 0, M: new THREE.Matrix4(), A: { F: new THREE.Vector3(), Q: null }, at: 0, gap: new THREE.Vector3(), ground: true } : was && this.f >= 0 ? { t: 0, reach: 0.15, dur: this.hold === 'long' || this.kind === 'spear' ? 0.42 : 0.3, h: { F: new THREE.Vector3(), Q: new THREE.Quaternion() }, on: was.w.group.parent, x: was.w.group.position.x, M: was.w.group.matrix.clone(), A: { F: new THREE.Vector3(), Q: null }, at: 0, gap: new THREE.Vector3() } : null;
    if (this.draw) this._say(up ? 'lift' : this.hold === 'hand' ? 'draw_blade' : 'draw_gun');
    (this.hold === 'hand' ? this.m.j.gripR : this.m.j.chest).add(this.w.group);
    this.lash = this.w.lash || null;
    this.feed = spec.st.ammo ? feedOf(spec, this.w.parts) : null;
    this.magWay = this.w.anchors.pan ? 1 : -1;                    // (a pan lifts off the top; the rest drop out below)
    this.key = '';
  }

  // how they turn to get at it where it is carried, or to put it back there: across themselves to the left hip, the shoulder
  // back for what is behind it, a dip toward the right one.  [turned to their left, bowed, leaning right]
  _reaching(o) {
    const d = this.draw, z = !d && this.stow, h = z ? this.hol.get(z.wid) : null; o[0] = o[1] = o[2] = 0;
    if (!d && !h) return o;
    if (d && d.ground) return o;
    const t = d ? d.t / (d.reach + d.dur) : z.t / z.dur, k = d ? t < 0.3 ? ease(t / 0.3) : 1 - ease((t - 0.3) / 0.6) : t < 0.6 ? ease(t / 0.6) : 1 - ease((t - 0.6) / 0.4);
    const back = (d ? d.on : h.w.group.parent) === this.m.j.chest, R = back ? GO.back : (d ? d.x : h.w.group.position.x) < 0 ? GO.across : GO.hip;
    for (let i = 0; i < 3; i++) o[i] = R[i] * k;
    return o;
  }

  // where a holstered weapon is, in the chest's frame
  _where(g) {
    this.m.group.updateMatrixWorld(true);
    _m.copy(this.m.j.chest.matrixWorld).invert().multiply(g.matrixWorld);
    const F = new THREE.Vector3(), Q = new THREE.Quaternion(); _m.decompose(F, Q, _v3);
    return { F, Q };
  }

  _setHolsters(list) {
    const want = new Set((list || []).filter((id) => id && id !== this.wid));
    for (const [id, h] of this.hol) if (!want.has(id)) { h.w.dispose(); this.hol.delete(id); }
    for (const id of want) {
      if (this.hol.has(id)) continue;
      const spec = this._spec(id);
      if (!spec) continue;
      const w = buildWeapon(spec, { material: weaponMaterial });
      w.group.scale.setScalar(K);
      this._holster(w, spec);
      this.hol.set(id, { w, spec });
    }
    if (this.hol.size) for (const [id, h] of this.hol) h.w.group.visible = !(this.stow && this.stow.wid === id);
  }

  _holster(w, spec) {
    const j = this.m.j, B = this.m.B, a = spec.a;
    const g = w.group;
    if (LONG.has(a) || HEAVY.has(a)) {
      // slung across the back, the muzzle down by the left hip, the stock up behind the right shoulder - clear of the head
      j.chest.add(g);
      g.position.set(1.7, B.chestH * 0.45, B.chestD / 2 + 1.1);
      g.rotation.set(0, Math.PI, -0.95);
      const c = w.asset.bbox;
      g.position.x += ((c.min.x + c.max.x) / 2) * K * Math.cos(0.95) * 0.6;
    } else if (a === 'spear') {
      // across the back, the head up over the right shoulder and away from their own, the butt behind the left hip
      j.chest.add(g);
      const X = new THREE.Vector3(0.5, 0.87, 0.02).normalize(), Y = new THREE.Vector3(0, 0, 1).addScaledVector(X, -X.z).normalize();
      _m.makeBasis(X, Y, new THREE.Vector3().crossVectors(X, Y));
      g.quaternion.setFromRotationMatrix(_m);
      g.position.set(5.9 - 0.5 * 6.4, B.chestH - 0.87 * 6.4, B.chestD / 2 + 0.9);
    } else if (PISTOL.has(a) || a === 'shockstick') {
      // a holster on the right hip: muzzle down, grip up and back
      j.hips.add(g);
      // (a long one slants back, clear of the ground)
      g.position.set(B.hipsW / 2 + 0.9, B.hipsH * 0.55, 0.4);
      const f = measures(w, K).f, h = B.legLen + B.hipsH * 0.55 - 2.6;
      g.rotation.set(-Math.max(0.05, Math.acos(clamp(h / Math.max(1, f)))), 0, -Math.PI / 2 + 0.12);
    } else if (a === 'whip') {
      // coiled, hung on the left hip
      j.hips.add(g);
      const X = new THREE.Vector3(0, -0.35, -1).normalize(), Y = new THREE.Vector3(-1, 0, 0);
      _m.makeBasis(X, Y, new THREE.Vector3().crossVectors(X, Y));
      g.quaternion.setFromRotationMatrix(_m);
      g.position.set(-(B.hipsW / 2 + 0.7), B.hipsH * 0.4, 0.4);
    } else {
      // a blade, a club, a baton: at the left hip, the hilt up and forward, hanging down and back (a scabbard's angle)
      j.hips.add(g);
      const down = Math.min(0.78, (B.legLen + B.hipsH * 0.45 - 2.4) / Math.max(1, measures(w, K).f));
      const X = new THREE.Vector3(-0.08, -down, Math.sqrt(1 - down * down)).normalize(), Y = new THREE.Vector3(0, X.z, -X.y).normalize();
      Y.addScaledVector(X, -Y.dot(X)).normalize();
      _m.makeBasis(X, Y, new THREE.Vector3().crossVectors(X, Y));
      g.quaternion.setFromRotationMatrix(_m);
      g.position.set(-(B.hipsW / 2 + 0.7), B.hipsH * 0.45, -0.6);
    }
  }

  // ---------------------------------------------------------------------------------------------- events
  // a shot: the kick of it (rec, the weapon's own: 1 a light pistol .. 9 a blunderbuss)
  kickWeapon(rec) { this.kickV += clamp(rec / 6, 0.2, 1.4) * 12; this.shot = Math.min(1.4, (this.shot || 0) + clamp(rec / 6, 0.15, 1.2)); if (this.act) this.act = null; }

  // a blow.  o: {wind: they are drawing it back, and it lands so long from now (what came of it is told by the next call; auto:
  // false - it waits for that call), hit: does it land, part: where on them, where: () -> that place in the world, or null,
  // parry: something was in the way of it, name: which blow (strikes.js), wall: it is a flat thing that is struck: with the end of
  // what is in the hand, nothing of it goes on in there}.  Returns how long until it is there (s)
  startSwing(a, dt, o = {}) {
    const kind = this.w ? this.kind : 'none', S = this.swing;
    if (S && !S.told && !S.done && !o.wind && (S.go < 0 || S.auto || S.go < S.P.hit)) {      // the one they had drawn back
      S.told = true; S.where = o.where || S.where; S.parry = !!o.parry;
      if (S.go < 0) S.strike(o.hit !== false); else S.hit = o.hit !== false;
      return S.until();
    }
    // (what is in their hand by the server's account may not be there to be seen yet: it is a blow of their fists till it is)
    const nm = this.w || BARE.has(o.name) ? o.name || strikeFor(kind, a, o.part) : strikeFor('none', null, o.part), N = new Strike(nm, o.wind || 0.12, kind, !!o.wind && o.auto !== false);
    N.told = !o.wind || !!o.sure; if (o.sure) N.hit = true; if (o.wall) { N.on = 1; N.wall = true; } N.parry = !!o.parry; N.where = o.where || null; N.n = this.nSwing = (this.nSwing || 0) + 1;
    N.from = this._asHold(newHold());
    this.swing = N; this.act = null;
    if (!o.wind) N.strike(o.hit !== false);
    return N.until();
  }
  // they are drawn back, and something stops them (a blow of somebody else's; whoever it was for is gone)
  callOff() { const S = this.swing; if (!S || S.go >= 0) return; this.swing = null; this.key = ''; this.bd = this.after = 0.24; }
  // somebody's blow caught on what they hold.  p: where it was going (the world), over: it comes down from above
  parry(p, over) {
    if (!this.w || !this.m.j || this.swing && this.swing.go >= 0) return false;
    this.callOff(); this.act = null;
    const v = this.m.j.chest.worldToLocal(_v.copy(p));
    this.guard = { t: 0, dur: 0.5, x: clamp(v.x, -5, 5), y: clamp(v.y, -4, 9), over: !!over, hit: true, up: this.guard ? this.guard.up : 0 };
    return true;
  }
  // ... seen coming, in so many seconds: up it goes to meet it
  brace(secs, p, over) {
    if (!this.w || !this.m.j || this.swing && this.swing.go >= 0 || !p) return false;
    this.callOff(); this.act = null;
    const v = this.m.j.chest.worldToLocal(_v.copy(p));
    this.guard = { t: -secs, dur: 0.3, x: clamp(v.x, -5, 5), y: clamp(v.y, -4, 9), over: !!over, hit: false, up: 1 };
    return true;
  }
  startReload(time, n, sound) { this.reload = { t: 0, dur: Math.max(0.5, time), n, sound }; this.act = null; }
  // (the snapshots have it in their hand a moment longer: not any more)
  dropped() {
    this.act = null; this.reload = null; this.swing = null; this.stow = null; this.guard = null;
    if (this.w) { this.gone = { wid: this.wid, until: this.t + 0.7 }; this._setWeapon(null, null); this._settle(); }
  }

  // the world position of one of the drawn weapon's anchors
  anchor(name) {
    if (!this.w || !this.w.anchors[name]) return null;
    this.m.group.updateMatrixWorld(true);
    return this.w.anchors[name].getWorldPosition(new THREE.Vector3());
  }

  // a sound of theirs, or something to be seen, handed to the arsenal (index.js handled)
  _say(k, at, n) { if (ARS && ARS.handled) ARS.handled(this.m, this, k, at || null, n || 0); }

  // as they are this moment, as a hold for the next thing to begin from
  _asHold(o) {
    copyHold(o, this.T); o.w = 1; o.lv = 1; o.roll = 0; o.spin = 0; o.air = 0; o.track = 0;
    if (!this.placed) { clearHold(o); this._fist('R', o.F, _q); this._fist('L', o.Lp, _q); o.L = 'at'; o.b.set(this.b); return o; }
    o.F.copy(this.now.F); o.D.set(1, 0, 0).applyQuaternion(this.now.Q); o.U.set(0, 1, 0).applyQuaternion(this.now.Q); o.at = this.now.at; o.ay = this.now.ay;
    if (o.L === null || !this.w) o.L = 'at'; o.Lp.copy(this.now.L);
    o.b.set(this.b);
    return o;
  }

  // ---------------------------------------------------------------------------------------------- per frame
  // what they are doing with it now (once a frame, from whichever of body() and update() comes first)
  _begin(dt, s) {
    if (this.f === this.m.t) return;
    const m = this.m, B = m.B, C = this.C;
    this.t += dt;
    const out = this.out = !!(s.dead || s.uncon || s.disp || (s.hold && typeof s.hold === 'object') || s.sleep);
    if (this.gone && (this.t > this.gone.until || s.hw !== this.gone.wid)) this.gone = null;
    this._setWeapon(!out && !this.gone ? s.hw || null : null, !out && s.hol);
    if (out && this.stow) { this.stow.w.dispose(); this.stow = null; }
    this._setHolsters(s.dead ? [] : s.hol);
    this.f = m.t;
    const lit = clamp(m.lightF, 0.08, 1.15);
    for (const h of this.hol.values()) h.w.material.color.setScalar(lit);
    if (this.w) this.w.material.color.setScalar(lit);
    if (this.stow) { const z = this.stow; z.w.material.color.setScalar(lit); z.t += dt; if (z.t >= z.dur) { z.w.dispose(); this.stow = null; } }
    // springs
    this.kickV -= this.kick * 150 * dt; this.kickV *= Math.exp(-dt * 14); this.kick += this.kickV * dt;
    this.shot = (this.shot || 0) * Math.exp(-dt * 7);
    // who they are, in this one's measures
    C.M = this.M; C.cW = B.chestW; C.cH = B.chestH; C.cD = B.chestD; C.bu = (B.bust || 0) * 1.1; C.R = (B.upperArm - 1.5) + Math.hypot(B.lowerArm - (B.grip || 1.3), 0.3) - 0.1;
    C.k = B.grip ? clamp(C.R / 8.9, 0.6, 1) : 1;                      // (a person's arms, against the ones the holds were written for)
    C.long = this.kind === 'long' || this.kind === 'heavy'; C.sx = m.j.shoulderR.position.x; C.sy = B.chestH - 1.5; C.t = this.t; C.hipH = m.j.hips.position.y + B.hipsH + B.waistH;
    const sp = s.speed || 0; C.move = sp < 0.25 ? 0 : sp < 2.7 ? 1 : 2; C.step = Math.sin(m.phase || 0);
    if (this.guard) { this.guard.t += dt; if (this.guard.t >= this.guard.dur || out || !this.w) this.guard = null; }
    if (this.swing) { this.swing.step(dt); if (this.swing.done || out) { const z = this.swing; this.swing = null; this.key = ''; this.bd = z.go < 0 ? 0.3 : z.P.back; this.after = this.bd; } }
    // a reload
    if (s.wst && s.wst[0] === 'rl' && !this.reload && s.wst[2] > 0.25 && !this.swing) this.reload = { t: Math.max(0, s.wst[1] - s.wst[2]), dur: s.wst[1] };
    const rl = this.reload;
    if (rl) {
      const f0 = rl.t / rl.dur;
      rl.t += dt;
      const f = clamp(rl.t / rl.dur), all = rl.n || (this.spec && this.spec.st.mag) || 5, n = inHand(this.feed, Math.min(6, all), rl.dur);
      if (this.w && this.feed) {
        reloadAt(this.feed, f, n, !!this.w.parts.mag, this.R);
        if (rl.sound) for (const k of reloadSounds(this.feed, f0, f, n)) rl.sound(k === 'test' ? 'shock' : k, k === 'empties' ? this.anchor(this.feed === 'break' ? 'magwell' : 'cylAxis') : null, trips(this.feed, all));
      }
      if (rl.t >= rl.dur || out || !this.w || !this.feed) { this.reload = null; this._prop(null); this._settle(); }
    }
    // something else they are doing with it: [what, for how long already, how long in all, how (a number of its own)]
    const wa = !out && this.w && s.wa ? s.wa : null;
    if (wa) {
      if (!this.act || this.act.name !== wa[0] || wa[1] < this.act.t - 0.5) { this._settle(); this.act = new Act(wa[0], wa[2], this.kind, this.spec, wa[3] || 0, (this.m.app && this.m.app.seed) || 1); this.act.t = Math.max(0, wa[1]); }
      else { if (wa[1] > this.act.t + 0.5) this.act.t = wa[1]; }
    }
    if (this.act) {
      const A = this.act;
      if (!wa && A.server) { this.act = null; this._settle(); } else {
        A.server = !!wa || A.server; A.step(dt, (k, at) => this._say(k, at ? this.anchor(at) : null), this);
        if (A.t > A.dur + 0.4) { this.act = null; this._settle(); }
      }
    }
    this._which(s, dt);
    if (this.bt < 1) this.bt = Math.min(1, this.bt + dt / Math.max(0.02, this.bd));
    if (this.lt < 1) this.lt = Math.min(1, this.lt + dt / (this.lbd || 0.2));
    if (this.draw) { const d = this.draw; d.t += dt; if (d.t >= d.reach + d.dur) this.draw = null; }
  }

  // the hold they are in: its name; a new one is passed into from the last
  _which(s, dt) {
    const S = this.swing;
    let key, bd = 0.3;
    if (S) { key = 'x' + S.n; bd = 0; } else if (!this.w) key = '-'; else if (this.guard) { key = 'parry'; bd = this.guard.t < -0.08 ? Math.min(0.2, -this.guard.t * 0.7) : 0.07; } else if (this.reload && this.feed) { key = 'reload'; bd = 0.2; } else if (this.act) { const A = this.act, p = A.practice && A.S; key = 'a:' + A.name + (p ? (p.done ? 'g' : 'x') + A.si : ''); bd = !p ? 0.28 : p.done ? p.P.back : 0; } else {
      const wst = s.wst, awk = wst && wst[0] === 'awk', seen = s.look && s.look[0] !== 'yaw';
      const at = s.anim === 'fight_stance' || s.anim === 'aim' || (seen && wst && wst[0] === 'aim');
      const stick = this.hold !== 'hand' && s.anim === 'fight_stance';             // (a gun used as a club)
      this.C.bad = awk ? (wst[1] ?? 0.6) : 0;
      const c = s.wc ? CARRY(s.wc) : this._carry || (this._carry = own(this.m.app, this.kind));
      const nm = stick ? 'club' : holdName(this.kind, at ? awk ? 'awk' : 'aim' : 'rest', c, this.C.move);
      this.name = nm; this.aiming = at && !stick; key = this.kind + ':' + nm;
      bd = at ? 0.2 + this.C.bad * 0.25 : this.C.move === 2 ? 0.22 : 0.4;
    }
    if (key !== this.key) {
      const first = this.key === '';
      this._freeze();
      if (bd > 0 && this.placed) { this.lfrm.copy(this.now.L); this.lt = 0; this.lbd = Math.max(0.14, first && this.after ? this.after : bd); }
      this.key = key; this.bt = bd <= 0 || !this.placed ? 1 : 0; this.bd = first && this.after ? this.after : bd; this.after = 0;
      this.bf.set(this.b); this.bodyT = 0; this.bodyD = Math.max(0.12, this.bd);
      if (S || this.swift) this.bodyD = 0.02;
    }
    this.bodyT = Math.min(1, (this.bodyT ?? 1) + dt / (this.bodyD || 0.2));
  }
  _freeze() {
    const a = this.frm, b = this.now;
    a.F.copy(b.F); a.Q.copy(b.Q); a.at = b.at; a.ay = b.ay; a.air = b.air; a.pR.copy(b.pR); a.pL.copy(b.pL); a.L.copy(b.L);
  }

  // the hold itself, into this.T
  _hold(s, placing) {
    const S = this.swing, T = this.T, C = this.C, A = this.act;
    if (S || A && A.practice) { C.b = this.b; C.fw = this.fw ?? 1; if (placing) this._target(S || A.S); }
    if (S) S.at(T, S.from, this.at, C);
    else if (this.guard) this._parryHold(T, C);
    else if (this.reload && this.feed) this._reloadHold(T, C);
    else if (A) A.at(T, C, this);
    else if (this.w) hold(T, this.kind, this.name, C);
    else clearHold(T);
    return T;
  }

  // somebody nearer in front of them than what they hold is long: a shaft is taken shorter, a long gun comes down under the arm,
  // the hand is drawn back - and what is still too long for it goes past whoever it is, not through them: a blade's point up,
  // a muzzle down
  _near(o, C, dt, on) {
    const A = C.aim, M = this.M, N = this.nr || (this.nr = { k: 0, x: 0, z: -1, d: 99 }), front = on && A && A.z < -1 && Math.abs(A.x) < -A.z * 1.6;
    if (front) {
      const d = Math.hypot(A.x, A.z); N.x = A.x / d; N.z = A.z / d; N.d = d - 3.7;
      // (as they really stand: bowed over, their head is a good deal nearer than their feet)
      const o2 = d < 46 && ARS && ARS.someoneAt ? ARS.someoneAt(this.aimW, this.m) : null;
      if (o2) for (const [part, y, r] of BODY) { const j = o2.j[part]; if (!j) continue; this.m.j.chest.worldToLocal(j.localToWorld(_v.set(0, y, 0))); const f = _v.x * N.x + _v.z * N.z - r; if (f < N.d && f > 0) N.d = f; }
    }
    N.k += ((front ? 1 : 0) - N.k) * (1 - Math.exp(-dt * (on ? 9 : 26)));
    if (N.k < 0.02 || !o.w) return;
    const len = () => (this.lash ? Math.min(M.f, 5.7) : M.f) - o.at, along = () => o.D.x * N.x + o.D.z * N.z, over = () => (o.F.x * N.x + o.F.z * N.z + along() * len() - N.d) * N.k;
    o.D.normalize();
    let x = along() > 0.15 ? over() : 0;
    if (x <= 0.05) return;
    if (this.kind === 'spear' || this.kind === 'axe') { const c = Math.min(x, this.kind === 'spear' ? 6 : 2.5, M.f - 4.5 - o.at); if (c > 0) { o.at += c; if (typeof o.L === 'number') o.L = Math.min(o.L + c * 0.8, M.f - 3); } }
    else if (this.kind === 'long' && this.name === 'aim') { mixHold(o, hold(this._nh || (this._nh = newHold()), 'long', 'hip', C), clamp(x / 3.5), o); o.D.normalize(); }
    x = over(); if (x <= 0.05) return;
    const back = Math.min(x, NEAR[this.kind] || 2.5); o.F.x -= N.x * back; o.F.z -= N.z * back;
    x = over(); if (x <= 0.05) return;
    const l = len(), h = along(), want = clamp(h - x / l, 0.1, 1), sx = o.D.x - N.x * h, sz = o.D.z - N.z * h;
    _v.set(N.x * want + sx, (this.hold === 'hand' ? 1 : -1) * Math.sqrt(Math.max(0, 1 - sx * sx - sz * sz - want * want)), N.z * want + sz).normalize();
    o.U.applyQuaternion(_q.setFromUnitVectors(o.D, _v)); o.D.copy(_v);
  }

  // the weapon put between them and it: upright on the side it comes to, or across over the brow, and the shock of it up the arms
  _parryHold(o, C) {
    const G = this.guard, j = G.hit ? Math.exp(-Math.max(0, G.t - 0.06) * 13) * clamp(G.t / 0.06) : 0, z = -C.cD / 2 - 5.4 - C.bu * 0.4 + j * 1.9, two = !INFIST.has(this.kind) || this.kind === 'great' || this.kind === 'axe' || this.kind === 'spear';
    if (this.kind === 'heavy') { hold(o, 'heavy', 'hang', C); o.F.y += 2; return; }
    clearHold(o); o.pR.set(1, -0.7, 0.2); o.pL.set(-1, -0.7, 0.1);
    if (G.over) { o.F.set(4.8, 8.6 - j * 1.1, z + 0.6); o.D.set(-0.97, 0.2, -0.15).normalize(); o.U.set(0, 0.3, -1); } else { o.F.set(clamp(G.x + 1.6, -1.6, 6.4) + j * 0.8, clamp(G.y - 3.2, -3.6, 5), z); o.D.set(-0.2 + j * 0.25, 0.95, -0.2).normalize(); o.U.set(-1, 0, -0.3); }
    if (two) o.L = this.kind === 'pistol' ? null : LONG.has(this.spec.a) || this.kind === 'long' ? 'fore' : Math.min(this.M.f - 1.5, 4.8); else { o.L = 'at'; o.Lp.set(-4.4, 1.6, -C.cD / 2 - 2.6); }
    const b = o.b; b[TW] = clamp(-G.x * 0.05, -0.2, 0.2); b[BOW] = 0.06 - j * 0.16; b[NOD] = G.over ? 0.12 : 0.04; b[SHR] = 0.5 * j; b[IN] = -j * 1.4; b[DROP] = 1.2 + j * 0.8; b[FEET] = 1; b[LX] = -2.8; b[LZ] = -1.8; b[RX] = 2.9; b[RZ] = 2.6;
  }

  // where a blow lands, in the chest's frame: on them (they may be reeling already), or, failing that, straight ahead
  _target(S) {
    const p = S && S.where && S.where();
    if (p) this.at.copy(p); else this.m.group.localToWorld(this.at.set(0.03, S && /low/.test(S.name) ? 0.5 : 1.15, -Math.min(2.4, (this.C.R + (this.w ? this.M.f : 0)) * 0.052)));
    this.m.j.chest.worldToLocal(this.at);
    // (how high it is, over the chest of theirs as it is when they stand up straight: strikes.js)
    const B = this.m.B; this.C.y0 = this._high(this.at) - B.legLen - B.hipsH - B.waistH;
  }
  // (a blow on its way: everything goes faster)
  get swift() { return this.swing || this.act && this.act.S && !this.act.S.done ? 1 : 0; }

  // ---- the trunk, the feet: before a blow of somebody else's has its say (reactions.js), and before the head
  body(dt, s, c, gw, own2) {
    this._begin(dt, s);
    const b = this.b;
    // (up off the ground with it: bent to it as they were, and straightening as it comes)
    if (this.bend) { const d = this.bend; d.k = 1 - ease(d.t / 0.55); d.t += dt; if (d.k > 0) bentTo(this.m, d, d.k); else this.bend = null; }
    if (this.w || this.swing) { this._hold(s); const u = ease(this.bodyT), B0 = this.bf, B1 = this.T.b; for (let i = 0; i < NB; i++) b[i] = lerp(B0[i], B1[i], u); } else { const k = Math.exp(-dt * 9); for (let i = 0; i < NB; i++) b[i] = Math.abs(b[i]) < 1e-3 ? 0 : b[i] * k; }
    this.ref = true;
    const j = this.m.j, B = this.m.B, st = 1 - gw, sh = this.shot;
    const legs = own2 && !s.crouch && !s.duck && !s.sit && st > 0.01, fw = this.fw = legs ? clamp(b[FEET]) * st : 0;
    // a shot goes into whoever fires it: the shoulder thrown back, the back straightened by it
    const heavy = this.hold === 'pistol' ? 0.5 : this.hold === 'hand' ? 0 : 1;
    const go = this._reaching(this._rb || (this._rb = [0, 0, 0]));
    const tw = b[TW] - sh * 0.09 * heavy + go[0], pw = b[PW] * fw, bow = b[BOW] - sh * 0.07 + go[1];
    if (fw > 0.001) {
      const FL = this._FL || (this._FL = [0, 0, 0]), FR = this._FR || (this._FR = [0, 0, 0]), O = this._O || (this._O = [0, 0, 0]), p = j.hips.position;
      footOf(B, p, j.hips.quaternion, -1, j.hipL.rotation.x, j.hipL.rotation.z, j.kneeL.rotation.x, FL);
      footOf(B, p, j.hips.quaternion, 1, j.hipR.rotation.x, j.hipR.rotation.z, j.kneeR.rotation.x, FR);
      p.z -= b[IN] * fw; p.y -= b[DROP] * fw;
      j.hips.rotation.y += pw;
      // (down so low that a knee would go through the floor: only as low as the knee on it lets them)
      for (let i = 0; i < 3; i++) {
        let low = 0;
        for (let sd = -1; sd < 2; sd += 2) { const F = sd < 0 ? FL : FR; legTo(B, p, j.hips.quaternion, sd, lerp(F[0], sd < 0 ? b[LX] : b[RX], fw), lerp(F[1], Math.max(0, sd < 0 ? b[LY] : b[RY]), fw), lerp(F[2], sd < 0 ? b[LZ] : b[RZ], fw), O); low = Math.max(low, B.shinD * 0.5 + 0.35 - p.y + B.thighLen * Math.cos(O[0]) * Math.cos(O[1])); }
        if (low < 0.02) break;
        p.y += low * 1.15;
      }
      for (let sd = -1; sd < 2; sd += 2) {
        const F = sd < 0 ? FL : FR, nm = sd < 0 ? 'L' : 'R', x = sd < 0 ? b[LX] : b[RX], z = sd < 0 ? b[LZ] : b[RZ], y = Math.max(0, sd < 0 ? b[LY] : b[RY]);
        const fx = lerp(F[0], x, fw), fy = lerp(F[1], y, fw), fz = lerp(F[2], z, fw);
        legTo(B, p, j.hips.quaternion, sd, fx, fy, fz, O);
        // (a shin that leans stands on the edge of its foot: that edge on the floor, not under it)
        const edge = B.shinD * 0.5 * Math.abs(Math.sin(O[0] + O[2]));
        if (fy < edge) legTo(B, p, j.hips.quaternion, sd, fx, edge, fz, O);
        const hip = j['hip' + nm], flat = -(O[0] + O[2]);
        hip.rotation.set(O[0], 0, O[1]); j['knee' + nm].rotation.x = O[2]; j['ankle' + nm].rotation.x = clamp(y > 0.5 ? lerp(flat, z > 0.5 ? lerp(0.35, -0.5, clamp((z - 0.5) / 3)) : 0.35, clamp((y - 0.5) / 1.6)) : flat, -0.75, 0.8);
        c['hip' + nm + 'X'] = O[0]; c['hip' + nm + 'Z'] = O[1]; c['kn' + nm] = O[2]; c['an' + nm] = j['ankle' + nm].rotation.x;
      }
    }
    j.chest.rotation.y += tw - pw; this.turned = tw - pw * 0;
    j.spine.rotation.x -= bow * 0.45; j.chest.rotation.x -= bow * 0.55;
    j.spine.rotation.z -= (b[SD] + go[2]) * 0.5; j.chest.rotation.z -= (b[SD] + go[2]) * 0.5;
    if (b[SHR] || this.shr) { const y = B.chestH - 1.5 + clamp(b[SHR], 0, 1) * 0.7; j.shoulderL.position.y = y; j.shoulderR.position.y = y; this.shr = b[SHR] > 0.001; }
  }

  // ---- the head: facing where they face however the shoulders are turned under it; the cheek to the stock; the eyes on what
  // is in their hands
  head() {
    if (!this.ref) return;
    const j = this.m.j, b = this.b, sh = this.shot;
    if (this.bend) j.neck.rotation.x += this.bend.bow * 0.55 * this.bend.k;
    let nod = b[NOD] - sh * 0.08, look = b[LOOK] - (this.turned || 0);
    const cock = b[COCK], e = clamp(b[EYES]);
    if (e > 0.01) {
      const y = this.eye.y - B_NECK(this.m) - 3.4, d = Math.hypot(this.eye.x, this.eye.z);
      const n2 = clamp(Math.atan2(-y, Math.max(1.5, d)), -0.5, 0.68), l2 = clamp(Math.atan2(-this.eye.x, -this.eye.z), -1.1, 1.1);
      // (in place of whatever they were looking at)
      const n0 = -(j.neck.rotation.x + j.head.rotation.x), l0 = j.neck.rotation.y + j.head.rotation.y;
      nod += (n2 - n0 + (j.chest.rotation.x + j.spine.rotation.x) * 0) * e; look = lerp(look, l2 - l0, e);
    }
    if (!nod && !look && !cock) return;
    j.neck.rotation.x -= nod * 0.4; j.head.rotation.x -= nod * 0.6;
    j.neck.rotation.y = clamp(j.neck.rotation.y + look * 0.42, -0.8, 0.8); j.head.rotation.y = clamp(j.head.rotation.y + look * 0.58, -1, 1);
    j.neck.rotation.z -= cock * 0.35; j.head.rotation.z -= cock * 0.65;
  }

  update(dt, s) {
    if (!this.m.j) return;
    this._begin(dt, s);
    if (!this.w && !this.swing && !this.stow) { this.placed = false; this.key = this.swing ? this.key : ''; return; }
    this._place(dt, s);
  }

  // the arm as the body has it: the fist, in the chest's frame; q: how the forearm lies
  _fist(side, out, q) {
    const j = this.m.j, sh = j['shoulder' + side], el = j['elbow' + side], g = j['grip' + side];
    q.copy(sh.quaternion);
    out.copy(el.position).applyQuaternion(q).add(sh.position);
    q.multiply(el.quaternion);
    return out.add(_v3.copy(g.position).applyQuaternion(q));
  }

  _place(dt, s) {
    const m = this.m, j = m.j, C = this.C, B = m.B;
    m.group.updateMatrixWorld(true);
    // where they aim: followed, not jumped to
    if (s.look && s.look[0] !== 'yaw' && !this.out) {
      _v.set(s.look[0], s.look[1] - 0.25, s.look[2]);
      if (!this.aimOn || this.aimW.distanceToSquared(_v) > 9) this.aimW.copy(_v); else this.aimW.lerp(_v, 1 - Math.exp(-dt * 16));
      this.aimOn = true; C.aim = j.chest.worldToLocal(this.aimC.copy(this.aimW));
    } else { this.aimOn = false; C.aim = null; }
    const T = this._hold(s, true), N = this.now, S0 = this.swing;
    if (this.w) this._near(T, C, dt, S0 ? S0.go < 0 : !this.guard && !(this.reload && this.feed) && !this.act);
    const G = this._G || (this._G = { R: new THREE.Vector3(), L: new THREE.Vector3(), q: new THREE.Quaternion(), ql: new THREE.Quaternion() });
    this._fist('R', G.R, G.q); this._fist('L', G.L, G.ql);
    // (it has only just come into the hand: from where the hand was)
    if (!this.placed) {
      const A = this.frm; A.F.copy(G.R); A.L.copy(G.L); A.Q.copy(G.q).multiply(T.rel); A.at = T.at; A.ay = T.ay; A.air = 0; A.pR.copy(T.pR); A.pL.copy(T.pL);
      if (this.t > 0.3 && !this.swing) { this.bt = 0; this.bd = 0.3; } N.L.copy(G.L);
    }
    // ---- the right hand and the weapon
    const u = ease(this.bt), w = T.w, lv = T.lv, free = w < 0.001 && u >= 1;
    // (as the hold has it; one that only goes with the arm: the forearm's own way)
    const q1 = _qa;
    if (lv > 0.001) this._lies(T, q1);
    if (lv < 0.999) { _qb.copy(G.q).multiply(T.rel); if (lv > 0.001) q1.slerpQuaternions(_qb, _q.copy(q1), lv); else q1.copy(_qb); }
    if (T.spin) q1.multiply(_q.setFromAxisAngle(Z1, T.spin));
    N.F.copy(T.F); if (w < 0.999) N.F.lerp(G.R, 1 - w);
    N.Q.copy(q1); N.at = T.at; N.ay = T.ay; N.air = T.air; N.pR.copy(T.pR); N.pL.copy(T.pL);
    if (u < 1) {
      const A = this.frm;
      if (this.bt < dt * 1.5 / Math.max(0.02, this.bd) || !this.way.k) this._route(this.way, A, this._toward(N), BULGES);
      this._along(this.way, A, N, u, N); N.at = lerp(A.at, N.at, u); N.ay = lerp(A.ay, N.ay, u); N.air = lerp(A.air, N.air, u); N.pR.lerpVectors(A.pR, N.pR, u); N.pL.lerpVectors(A.pL, N.pL, u);
    }
    let solveR = !free;
    // breathing, and a frightened hand
    if (solveR) { N.F.y += Math.sin(m.brPh || 0) * 0.09; const fr = s.wp ? s.wp[2] || 0 : 0; if (fr > 0.3) { N.F.x += Math.sin(this.t * 43) * 0.09 * fr; N.F.y += Math.sin(this.t * 51 + 1) * 0.09 * fr; } }
    // struck: thrown off whatever it was on, and sagging as they fold over the hurt
    const hit = m.rx ? m.rx.gun : 0;
    if (hit > 0.01 && solveR && !this.swing) {
      const k = hit * 0.85, wob = Math.sin(this.t * 11) * 0.12 * hit;
      _x.set(-0.3 + wob, -0.72, -0.62).normalize(); _y.set(0, 1, 0).addScaledVector(_x, -_x.y).normalize(); _z.crossVectors(_x, _y);
      N.Q.slerp(_q.setFromRotationMatrix(_m.makeBasis(_x, _y, _z)), k);
      N.F.lerp(this.kind === 'long' ? _v2.set(C.cW / 2 - 0.4, C.cH - 5.4, -C.cD / 2 - 2.6) : _v2.set(C.cW / 2 + 0.6, C.cH - 8.5, -C.cD / 2 - 1.8), k * 0.85);
    }
    // the kick: back along the weapon, the muzzle up
    const kick = this.kick;
    if (kick && this.w) {
      _x.set(1, 0, 0).applyQuaternion(N.Q); N.F.addScaledVector(_x, -kick * 1.2);
      N.Q.multiply(_q.setFromAxisAngle(Z1, kick * (this.hold === 'pistol' ? 0.34 : 0.22)));
    }
    // out of where it was carried (on hips that have turned under them since): the hand goes to it first
    const d = this.draw;
    if (d) {
      _m.copy(j.chest.matrixWorld).invert().multiply(d.on.matrixWorld).multiply(d.M).decompose(d.h.F, d.h.Q, _v3);
      // (by whatever part of the grip is nearest; until the hand is on it, it stays where it hung)
      _x.set(1, 0, 0).applyQuaternion(d.h.Q); const A = d.A; A.Q = d.h.Q;
      if (!d.way) d.at = d.ground ? 0 : clamp(_v.copy(j.shoulderR.position).sub(d.h.F).dot(_x), Math.max(this.M.b + 0.6, -3.6), 0.6);
      A.F.copy(d.h.F).addScaledVector(_x, d.at);
      if (d.t < d.reach) { const e = ease(d.t / d.reach); if (!d.F0) d.F0 = G.R.clone(); N.F.lerpVectors(d.F0, A.F, e); N.Q.copy(d.h.Q); N.at = d.at; N.ay = 0; N.L.copy(G.L); }
      else {
        // (what is on the back comes round the side of them, or over the shoulder)
        const e = ease((d.t - d.reach) / d.dur); if (!d.way) { d.way = newWay(); this._route(d.way, A, N, FAR); }
        if (d.ground) this._level(N, 1);
        this._along(d.way, A, N, e, N); N.at = lerp(d.at, N.at, e); N.ay *= e;
        if (d.ground) this._level(N, 0.35 + 0.65 * e);
      }
      solveR = true;
    }
    // (and getting up again: until it is clear of the ground by itself)
    const low = this.w && (d ? d.ground : m.wpS.down || this.bend);
    this.nearT = low ? 1.3 : this.w ? Math.max(0, (this.nearT || 0) - dt) : 0;
    const near = low ? 1 : d ? 0 : Math.min(1, this.nearT / 0.4);
    if (near && !d) this._level(N, near);
    // (bare hands go back to what the arms were doing)
    const S = this.swing, loose = S && S.free ? ease(S.free) : 0;
    if (loose) N.F.lerp(G.R, loose);
    // no further than the arm goes: the weapon comes back to them (a shouldered gun along its own length)
    const SR = j.shoulderR.position, R = C.R, held = this.w || (S && S.bare), up = this.reload && this.R.up > 0;
    if (solveR && held) {
      this._heads();
      this._clear(N, loose || up ? 0 : 1, dt);
      const dist = N.F.distanceTo(SR);
      if (dist > R && !up) { if (this.kind === 'long' && this.aiming && !S) { _x.set(1, 0, 0).applyQuaternion(N.Q); N.F.addScaledVector(_x, -(dist - R) * 1.05); if (N.F.distanceTo(SR) > R + 0.3) N.F.sub(SR).setLength(R).add(SR); } else N.F.sub(SR).multiplyScalar(R / dist).add(SR); }
      if (this.w) { this._turn(N, loose || up || this.kind === 'long' && this.aiming && !S && !this.act ? 0 : 1, dt); this._rolls(N, dt); if (near) this._level(N, d ? 0.35 + 0.65 * ease((d.t - d.reach) / d.dur) : near); }
    }
    this._leftTo(T, N, G, R, dt, solveR);
    if (loose) N.L.lerp(G.L, loose);
    if (solveR && held) solveArm(j.shoulderR, j.elbowR, B, N.F, this._elbow('R', N.F, N.pR, dt)); else this.eR.set(0, 0, 0);
    if (this.w) {
      if (!d) this._put(this.w.group, N);
      else {
        // (still where it hung; and if the hand could not quite reach it there, it comes to the hand)
        const g = d.gap, P = this._P || (this._P = newPlace());
        if (d.ground && !d.met) { d.met = true; g.copy(d.A.F).sub(N.F); }
        if (d.t < d.reach) { _v.copy(d.A.F).sub(N.F); g.copy(_v); P.F.copy(d.h.F); P.at = 0; } else { g.multiplyScalar(Math.exp(-dt * 16)); P.F.copy(N.F).add(g); P.at = N.at; }
        P.Q.copy(d.t < d.reach ? d.h.Q : N.Q); P.ay = N.ay; P.air = 0; this._put(this.w.group, P);
      }
      this.w.group.updateMatrix();
      this._parts();
    }
    // ---- the left hand
    if (this.Lkey !== '' || this.lt < 1) solveArm(j.shoulderL, j.elbowL, B, N.L, this._elbow('L', N.L, N.pL, dt)); else this.eL.set(0, 0, 0);
    if (this.Lkey === 'feed') this._feedProp(this.R, this.w.group); else if (this.act && this.act.prop !== undefined) this._prop(this.act.prop); else if (this.propKey) this._prop(null);
    this.placed = true;
    // where their eyes go when they look at it: a little ahead of the hand
    if (this.w) this.eye.set(this.act && this.act.eye !== undefined ? this.act.eye : Math.min(3, this.M.f * 0.3), 1.2, 0).applyQuaternion(N.Q).add(N.F);
    if (this.stow) this._stow(G);
    // a minigun's barrels spin while it fires
    if (this.w && this.w.parts.drum) { this.spin = (this.spin || 0) + (this.shot > 0.02 ? 34 * Math.min(1, this.shot * 3) : 0) * dt; this.w.parts.drum.rotation.x = this.spin; }
  }

  // the weapon's group put where N says (it hangs from the chest, or, one-handed, from the fist it is in)
  _put(g, N) {
    _v.set(-N.at, -N.ay, 0).applyQuaternion(N.Q).add(N.F); if (N.air) _v.y += N.air;
    if (g.parent === this.m.j.gripR) {
      const at = this._fist('R', _v2, _qb); _qb.invert();
      g.position.copy(_v).sub(at).applyQuaternion(_qb); g.quaternion.copy(_qb).multiply(N.Q);
    } else { g.position.copy(_v); g.quaternion.copy(N.Q); }
  }
  // the weapon's own frame, in the chest's (its units: texels)
  _frame(N, out) { _v.set(-N.at, -N.ay, 0).applyQuaternion(N.Q).add(N.F); return out.compose(_v, N.Q, _v3.set(K, K, K)); }

  // the way an elbow points, coming round from wherever the arm had it (ik.js swivel)
  _elbow(side, to, pole, dt) {
    const e = this['e' + side], j = this.m.j, sh = j['shoulder' + side];
    if (e.lengthSq() < 0.5) { e.copy(j['elbow' + side].position).applyQuaternion(sh.quaternion); _v.copy(to).sub(sh.position).normalize(); e.addScaledVector(_v, -e.dot(_v)); if (e.lengthSq() < 0.09) e.set(0, 0, 0); else e.normalize(); }
    return swivel(sh.position, to, pole, e, dt * (this.swift ? 30 : 13), side === 'R' ? 1 : -1);
  }

  // where their head is, in the chest's frame
  _heads() {
    const j = this.m.j, H = this.hc || (this.hc = new THREE.Vector3()), W = this.hm || (this.hm = new THREE.Matrix4(), this.hq = new THREE.Quaternion(), this.hm);
    W.copy(j.chest.matrixWorld).invert().multiply(j.head.matrixWorld); this.hq.setFromRotationMatrix(W); H.set(0, 4, 0).applyMatrix4(W); W.invert();
    return H;
  }
  // on their knees with it, or bent to the ground: neither end of it goes in there
  _level(N, on) {
    const M = this.M, h = this._high(N.F), U = this.up, f = (this.lash ? Math.min(M.f, 5) : M.f) - N.at, b = M.b - N.at, least = 1.2 * on, B = this.w.asset.bbox;
    if (h > Math.max(f, -b) + 4) return;
    if (h < least) N.F.addScaledVector(U, least - h);
    const H = Math.max(h, least), X = _x.set(1, 0, 0).applyQuaternion(N.Q), s = clamp(X.dot(U), -1, 1);
    const lo = f > 0.5 ? clamp((least - H) / f, -1, 0) : -1, hi = b < -0.5 ? clamp((least - H) / b, 0, 1) : 1, t = clamp(s, lo, hi);
    if (Math.abs(t - s) > 1e-3) { _y.crossVectors(X, U); if (_y.lengthSq() > 1e-6) N.Q.premultiply(_q.setFromAxisAngle(_y.normalize(), Math.asin(t) - Math.asin(s))); }
    if (this.lash) return;
    // (nor what hangs under it)
    let low = this._high(N.F), i = 0;
    for (const A of [_x.set(1, 0, 0), _y.set(0, 1, 0), _z.set(0, 0, 1)]) { const u = A.applyQuaternion(N.Q).dot(U), o = i ? i > 1 ? 0 : N.ay : N.at; low += Math.min((B.min.getComponent(i) * K - o) * u, (B.max.getComponent(i) * K - o) * u); i++; }
    if (low < 0.1 * on) N.F.addScaledVector(U, (0.1 * on - low) * on);
  }

  // how far off the ground a place is (px), and which way is up
  _high(p) {
    const e = this.m.j.chest.matrixWorld.elements, U = this.up || (this.up = new THREE.Vector3()), s = Math.hypot(e[1], e[5], e[9]) || 1; U.set(e[1], e[5], e[9]).multiplyScalar(1 / s);
    return p.dot(U) + (e[13] - this.m.group.matrixWorld.elements[13]) / s;
  }
  // how far what lies along X from F is in their head (a box with its corners rounded off): the way out of it into `out`, and
  // where along it that is deepest into this.ht
  _inHead(F, X, lo, hi, out) {
    const H = this.hc, t0 = clamp(_v.copy(H).sub(F).dot(X), lo, hi); let best = 0;
    if (_v.copy(F).addScaledVector(X, t0).distanceToSquared(H) > 56) return 0;
    for (let i = -4; i <= 4; i++) {
      const t = t0 + i * 0.9; if (t < lo || t > hi) continue;
      _v.copy(F).addScaledVector(X, t).applyMatrix4(this.hm); _v.y -= 4;
      const q = Math.sqrt(Math.sqrt((_v.x / 5.15) ** 4 + (_v.y / 4.8) ** 4 + (_v.z / 5.15) ** 4)); if (q >= 1) continue;
      if (q < 0.05) _v.set(0.03, 0, -0.25);
      const k = 1 / Math.max(0.05, q) - 1, l = _v.length() * k; if (l > best) { best = l; out.copy(_v).multiplyScalar(k); this.ht = t; }
    }
    if (best) out.applyQuaternion(this.hq);
    return best;
  }
  // it turns over in the hand no faster than a hand turns it: what lies nearly upright has no top or bottom to go by, and the
  // least lean one way or the other would spin it about
  _rolls(N, dt) {
    const P = this.lastQ;
    if (this.placed && P) {
      let t = twist(P, N.Q); const most = dt * (this.swift ? 42 : 17);
      if (Math.abs(t) > 2.5 && this.rolling && Math.sign(t) !== this.rolling) t -= Math.sign(t) * 2 * Math.PI;
      if (Math.abs(t) > most) { this.rolling = Math.sign(t); N.Q.copy(_aq).multiply(P).multiply(_ar.setFromAxisAngle(X1, this.rolling * most)); } else this.rolling = 0;
    }
    (this.lastQ || (this.lastQ = new THREE.Quaternion())).copy(N.Q);
  }
  // a fist kept out of it
  _face(p, r = 6) { const H = this.hc, d = p.distanceTo(H); if (d < r) { if (d < 0.2) p.z = H.z - r; else p.sub(H).multiplyScalar(r / d).add(H); } return p; }
  // a fist that goes round them, not through them (half in it, it is only resting there)
  _off(p) {
    const C = this.C, B = this.m.B; if (p.y > C.cH || p.y < -9) return p;
    const a = (p.y < -3 ? B.hipsW : C.cW) / 2, b = C.cD / 2 + 0.3 + (p.y > 0 ? C.bu * 0.6 : 0), z = p.z - 0.2, q = Math.sqrt((p.x / a) ** 2 + (z / b) ** 2);
    if (q < 1) { const k = 1 / Math.max(0.3, q); p.x *= k; p.z = 0.2 + z * k; }
    return p;
  }
  // the weapon kept out of their own head and trunk (a stooped back brings the head down and forward; a turn of the wrist
  // takes the long end of it past their face), and off the floor: moved aside by as much as it would be in them - eased, so
  // that what has to go round them goes round them, and does not jump
  _clear(N, on, dt) {
    const P = this.pu, F0 = _v3.copy(N.F);
    if (on) this._out(N);
    const w = _v.copy(N.F).sub(F0), a = P.length(), b = w.length();
    // (as it comes nearer, moved aside by just that much, however fast it comes; let go of, or the other way round: eased)
    if (b > a && (a < 0.3 || w.dot(P) > a * b * 0.5)) { w.sub(P); P.addScaledVector(w, Math.min(1, dt * 170 / (w.length() || 1))); } else P.lerp(w, 1 - Math.exp(-dt * (this.swift ? 42 : 20)));
    N.F.copy(F0).add(P);
  }
  // ... and what the reach of the arm brings back into them is turned out of them, about the fist that holds it
  _turn(N, on, dt) {
    const W = this.tu, all = _qb.identity(), Q0 = _qa.copy(N.Q), C = this.C;
    if (on) {
      const hi = (this.lash ? Math.min(this.M.f, 5.7) : this.M.f) - N.at, a = C.cW / 2 + 0.2, bz = C.cD / 2 + 0.3;
      for (let pass = 0; pass < 5; pass++) {
        _x.set(1, 0, 0).applyQuaternion(N.Q);
        let most = 0; const d = this._inHead(N.F, _x, 1.5, Math.max(1.5, hi), _y); if (d) most = d / this.ht;
        for (let t = 2.4; t <= hi; t += 0.8) {
          _v.copy(N.F).addScaledVector(_x, t);
          const f = clamp((_v.y + 7.5) * 0.8) * clamp((C.cH + 0.6 - _v.y) * 0.8); if (f <= 0) continue;
          const b = bz + (_v.y > 0 ? C.bu * 0.8 : 0), z = _v.z - 0.25, q = Math.sqrt((_v.x / a) ** 2 + (z / b) ** 2);
          if (q >= 1) continue;
          const k = (1 / Math.max(0.25, q) - 1) * f, l = Math.hypot(_v.x, z) * k / t; if (l > most) { most = l; _y.set(_v.x, 0, z); }
        }
        if (!this.lash && hi > 3) { const low = 0.1 - this._high(_v.copy(N.F).addScaledVector(_x, hi)); if (low > 0 && low / hi > most) { most = low / hi; _y.copy(this.up); } }
        if (most < 0.012) break;
        _z.crossVectors(_x, _y); if (_z.lengthSq() < 1e-6) break;
        _q.setFromAxisAngle(_z.normalize(), Math.min(0.5, most * 1.04)); N.Q.premultiply(_q); all.premultiply(_q);
      }
    }
    if (all.w < 0) all.set(-all.x, -all.y, -all.z, -all.w);
    const w = _v.set(all.x, all.y, all.z), s = w.length(); if (s > 1e-6) w.multiplyScalar(2 * Math.atan2(s, all.w) / s); else w.set(0, 0, 0);
    const l = W.length(), b = w.length();
    if (b > l && (l < 0.03 || w.dot(W) > l * b * 0.5)) { w.sub(W); W.addScaledVector(w, Math.min(1, dt * 16 / (w.length() || 1))); } else W.lerp(w, 1 - Math.exp(-dt * (this.swift ? 36 : 16)));
    const r = W.length(); if (r > 1e-4) N.Q.setFromAxisAngle(_z.copy(W).multiplyScalar(1 / r), r).multiply(Q0); else N.Q.copy(Q0);
  }
  _out(N) {
    this._face(N.F);
    if (!this.w) return;
    const C = this.C, M = this.M, lash = this.lash, hi = (lash ? Math.min(M.f, 5.7) : M.f) - N.at, lo = Math.min(0, Math.max(M.b, -6) - N.at + 1.5), H = this.hc;
    _x.set(1, 0, 0).applyQuaternion(N.Q); let t = 0, d = 0;
    if (this._inHead(N.F, _x, lo, hi, _y)) N.F.add(_y);
    if (typeof this.T.L === 'number') { _v.copy(N.F).addScaledVector(_x, this.T.L - N.at).sub(H); d = _v.length(); if (d < 6 && d > 0.3) N.F.addScaledVector(_v, (6 - d) / d); }      // (and the other fist on it)
    if (!lash) { const deep = 0.1 - Math.min(this._high(_v.copy(N.F).addScaledVector(_x, hi)), this._high(_v.copy(N.F).addScaledVector(_x, lo))); if (deep > 0) N.F.addScaledVector(this.up, Math.min(6, deep)); }
    // the trunk: an oval, as broad and as deep as they are, from the hips to the shoulders
    const a = C.cW / 2 + 0.4, bz = C.cD / 2 + 0.5; let best = 0, px = 0, pz = 0;
    for (t = Math.min(hi, 1.6); t <= hi; t += 0.8) {
      _v.copy(N.F).addScaledVector(_x, t);
      const f = clamp((_v.y + 7.5) * 0.8) * clamp((C.cH + 0.6 - _v.y) * 0.8); if (f <= 0) continue;
      const b = bz + (_v.y > 0 ? C.bu * 0.8 : 0), z = _v.z - 0.25, q = Math.sqrt((_v.x / a) ** 2 + (z / b) ** 2);
      if (q >= 1) continue;
      const k = (1 / Math.max(0.25, q) - 1) * f, l = Math.hypot(_v.x, z) * k; if (l > best) { best = l; px = _v.x * k; pz = z * k; }
    }
    if (best) { N.F.x += px; N.F.z += pz; }
  }

  // how a hold has it lying
  _lies(T, q) {
    _x.copy(T.D).normalize(); _y.copy(T.U).addScaledVector(_x, -T.U.dot(_x)); if (_y.lengthSq() < 0.01) _y.set(0, 0, 1).addScaledVector(_x, -_x.z); _y.normalize(); _z.crossVectors(_x, _y);
    q.setFromRotationMatrix(_m.makeBasis(_x, _y, _z));
    return T.roll ? q.multiply(_q.setFromAxisAngle(X1, T.roll)) : q;
  }
  // where it is going: what they do with it has moved on by the time it gets there
  _toward(N) {
    const a = this.act; if (!a || a.practice || this.swing || this.reload) return N;
    const H = this._ah || (this._ah = newHold()), G = this._ag || (this._ag = newPlace()), t = a.t;
    a.t += this.bd; a.at(H, this.C, this); a.t = t;
    G.F.copy(H.F); this._lies(H, G.Q); return G;
  }
  // how deep the weapon would be in its holder's trunk and head, lying so
  _deep(F, Q) {
    const C = this.C, M = this.M, H = this.hc, a = C.cW / 2 + 0.4, bz = C.cD / 2 + 0.4; let s = 0;
    _x.set(1, 0, 0).applyQuaternion(Q);
    for (let t = Math.max(M.b, -7); t <= M.f; t += 1) {
      if (t > -1.5 && t < 1.5) continue;
      _v.copy(F).addScaledVector(_x, t);
      const d = _v.distanceToSquared(H); if (d < 28) s += 0.3 + (5.3 - Math.sqrt(d)) * 0.4;
      else if (_v.y > -7.5 && _v.y < C.cH + 0.4) { const q = (_v.x / a) ** 2 + ((_v.z - 0.2) / bz) ** 2; if (q < 1) s += 0.3 + (1 - q) * 1.2; }
    }
    return s;
  }
  // from one hold into the next: the shortest way round for a weapon may be straight through whoever has it (a rifle from the
  // breast to the shoulder, a blade from the back to the guard).  If it is, by way of something else: up past the ear, out to
  // the side, down before them; and the hand itself wide of them, or well out in front
  _route(W, A, N, bulges) {
    W.k = -1; if (!this.w || !this.hc) return;
    const q = this._r0 || (this._r0 = new THREE.Quaternion()), F = this._rf || (this._rf = new THREE.Vector3()), n = bulges === FAR ? 9 : 7, V = W.Q, B = W.b, q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), qv = new THREE.Quaternion(), da = new THREE.Vector3(1, 0, 0).applyQuaternion(A.Q), db = new THREE.Vector3(1, 0, 0).applyQuaternion(N.Q);
    // (end for end: the shortest way round could be any of them, and would be another from one moment to the next)
    const over = da.dot(db) < -0.6; let best = 1e9, first = 1e9;
    for (let k = over ? 0 : -1; k < WAYS.length; k++) {
      let far = 0;
      if (k >= 0) { const w = WAYS[k]; far = Math.max(0, -0.55 - da.dot(w)) * 9 + Math.max(0, -0.55 - db.dot(w)) * 9; q1.setFromUnitVectors(da, w).multiply(A.Q); q2.setFromUnitVectors(db, w).multiply(N.Q); arc(q1, q2, 0.5, qv); }
      for (let g = 0; g < bulges.length; g++) {
        const b = bulges[g]; let s = far + (k < 0 ? 0 : 0.7) + (g ? 0.35 : 0);
        for (let i = 1; i < n && s < best; i++) { const u = i / n; F.lerpVectors(A.F, N.F, u).addScaledVector(b, 4 * u * (1 - u)); s += this._deep(F, k < 0 ? arc(A.Q, N.Q, u, q) : arc(arc(A.Q, qv, u, q1), arc(qv, N.Q, u, q2), u, q)); }
        if (k < 0 && !g) { first = s; if (s < 0.6) return; }
        if (s < best) { best = s; if (k >= 0) V.copy(qv); B.copy(b); W.k = k >= 0 ? 2 : 1; }
      }
    }
    if (best > first - 0.5) W.k = -1;
  }
  // ... and where along it: at u, 0..1
  _along(W, A, N, u, o) {
    if (W.k > 1) { const V = W.Q, a = arc(A.Q, V, u, _qa), b = arc(V, N.Q, u, _qb); arc(a, b, u, o.Q); } else arc(A.Q, N.Q, u, o.Q);
    o.F.lerpVectors(A.F, N.F, u); if (W.k > 0) o.F.addScaledVector(W.b, 4 * u * (1 - u));
  }

  // where the left hand goes: into N.L (a weapon too long for it to reach where it should have it comes over to that side)
  _leftTo(T, N, G, R, dt, placed) {
    const SL = this.m.j.shoulderL.position, A = this.w && this.w.anchors, p = _v2;
    let key = this.reload && this.feed ? 'feed' : T.L === null ? '' : typeof T.L === 'number' ? 'n' : T.L;
    if (!this.w && key !== 'at') key = '';
    if (key !== this.Lkey) { if (this.lt > 0) { this.lfrm.copy(this.placed ? N.L : G.L); this.lt = 0; this.lbd = Math.max(0.18, (1 - this.bt) * this.bd); } this.lx = null; this.Lkey = key; }
    if (key === 'feed') p.copy(this._feedHand(this.R, this._frame(N, _m2), R));
    else if (key === 'at') { p.copy(T.Lp); if (this.hc) this._face(p); } else if (key === '') p.copy(G.L);
    else {
     const F0 = this._F0 || (this._F0 = new THREE.Vector3()), sh = this.sh; F0.copy(N.F);
     for (let pass = 0; pass < 4; pass++) {
      // on the weapon: where it is meant to be, or as near to there as the arm goes (sliding along it, never leaving it)
      const fr = this._frame(N, _m2), k = 1 - Math.exp(-dt * (20 + 140 * (1 - this.lt) ** 3)); let e = 0;
      if (key === 'fore') {
        const fo = A.fore ? A.fore.position : _v3.set(-1.5, -4, -3.4), g0 = A.grip.position; let u = 1;
        for (; u >= 0.15; u -= 0.05) if (p.copy(g0).lerp(fo, u).applyMatrix4(fr).distanceTo(SL) <= R) break;
        u = Math.max(0.15, u); if (pass === 0) this.lx = this.lx === null ? u : this.lx + (u - this.lx) * k;
        p.copy(g0).lerp(fo, this.lx).applyMatrix4(fr);
      } else {
        let best = 1e9, x1 = T.L; const x0 = T.L, lim = Math.max(1.8, Math.abs(x0 - T.at) - 2.2);
        for (let i = 0; i < 19; i++) {
          const x = x0 + (i & 1 ? -1 : 1) * Math.ceil(i / 2) * 0.45; if (Math.abs(x - x0) > lim || x < this.M.b + 0.4 || x > this.M.f - 0.4) continue;
          _v.set(x / K, 0, 0).applyMatrix4(fr); const q = Math.max(0, _v.distanceTo(SL) - R) * 6 + Math.abs(x - x0) * 0.3;
          if (q < best) { best = q; x1 = x; if (q <= 0) break; }
        }
        if (pass === 0) this.lx = this.lx === null ? x1 : this.lx + (x1 - this.lx) * k;
        p.set(this.lx / K, 0, 0).applyMatrix4(fr);
      }
      e = p.distanceTo(SL) - R;
      if (pass === 3) break;
      // (over toward that shoulder, as far as the other arm lets it - eased, as it comes and goes)
      const need = placed && !(this.kind === 'long' && this.aiming && this.name === 'aim');
      if (e < 0.05 || !need || pass === 2) { _v.copy(N.F).sub(F0); if (!need) _v.set(0, 0, 0); if (_v.lengthSq() < 1e-6 && sh.lengthSq() < 1e-6) break; _v.multiplyScalar(ease(this.lt) * ease(this.bt)); sh.lerp(_v, 1 - Math.exp(-dt * 16)); N.F.copy(F0).add(sh); pass = 2; continue; }
      const SR = this.m.j.shoulderR.position; N.F.addScaledVector(_v.copy(SL).sub(p).normalize(), e); const C = this.C, zf = -C.cD / 2 - 0.9 - C.bu * 0.5; if (C.k < 1 && C.long && Math.abs(N.F.x) < C.cW / 2 + 0.4 && N.F.y < C.cH && N.F.z > zf && N.F.z < 2) N.F.z = zf; if (C.k < 1 && C.long && F0.x > 0 && N.F.x < 0.4) N.F.x = Math.min(F0.x, 0.4);      // (round them, not into them; and no further than the middle)
      const d = N.F.distanceTo(SR); if (d > R) N.F.sub(SR).multiplyScalar(R / d).add(SR);
     }
    }
    if (this.C.k < 1 && placed && this.C.long) { const SR = this.m.j.shoulderR.position, d = N.F.distanceTo(SR); if (d > R) N.F.sub(SR).multiplyScalar(R / d).add(SR); }
    if (key !== 'n' && key !== 'fore' && this.sh.lengthSq() > 1e-6) { this.sh.multiplyScalar(Math.exp(-dt * 16)); if (placed) N.F.add(this.sh); }
    const e = ease(this.lt);
    if (e < 1) p.lerpVectors(this.lfrm, _v3.copy(p), e);
    if (key !== '' || e < 1) this._off(p);
    const dl = p.distanceTo(SL); if (dl > R && key !== '') p.sub(SL).multiplyScalar(R / dl).add(SL);
    N.L.copy(p);
    this.lon = key !== '' && key !== 'at';
  }

  // back where it is carried
  _stow(G) {
    const z = this.stow, h = this.hol.get(z.wid), g = z.w.group; if (!h) return;
    const e = ease(z.t / z.dur), H = this._where(h.w.group), j = this.m.j;
    if (!z.F) { z.F = this.now.F.clone(); z.Q = this.now.Q.clone(); z.at = this.now.at; z.ay = this.now.ay; j.chest.add(g); }
    const P = this._P || (this._P = newPlace()); if (!z.way) { z.way = newWay(); if (z.M) { const M0 = this.M, w0 = this.w; this.M = z.M; this.w = z.w; this._heads(); this._route(z.way, z, H, FAR); this.M = M0; this.w = w0; } }
    this._along(z.way, z, H, e, P); P.at = z.at * (1 - e); P.ay = z.ay * (1 - e); P.air = 0;
    this._put(g, P);
    if (this.w || this.swing) return;
    // the hand sees it home, and comes away
    const SR = j.shoulderR.position, d = P.F.distanceTo(SR); if (d > this.C.R) P.F.sub(SR).multiplyScalar(this.C.R / d).add(SR);
    const k = clamp((z.dur - z.t) / 0.1); if (k < 1) P.F.lerp(G.R, 1 - k);
    solveArm(j.shoulderR, j.elbowR, this.m.B, P.F, P.pR.set(1, -0.5, 0.7));
    this.now.F.copy(P.F);
  }

  // down on the ground with it (fall.js, k: how far): loose in the fist, lying flat along the ground
  loose(k) {
    const g = this.w && this.w.group, j = this.m.j, par = g && g.parent;
    if (!par || k <= 0.001) return;
    this.m.group.updateMatrixWorld(true);
    const at = j.gripR.getWorldPosition(new THREE.Vector3()), x = at.clone().sub(j.elbowR.getWorldPosition(_v));
    x.y *= 0.12;
    if (x.lengthSq() < 1e-8) x.set(1, 0, 0);
    x.normalize();
    const z = new THREE.Vector3(0, 1, 0).addScaledVector(x, -x.y).normalize(), y = new THREE.Vector3().crossVectors(z, x);
    const qw = new THREE.Quaternion().setFromRotationMatrix(_m.makeBasis(x, y, z)), sc = g.getWorldScale(new THREE.Vector3());
    if (this.w.anchors.grip) at.sub(new THREE.Vector3().copy(this.w.anchors.grip.position).multiply(sc).applyQuaternion(qw));
    par.updateWorldMatrix(true, false);
    const pos = par.worldToLocal(at), q = par.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(qw);
    if (k > 0.999) { g.position.copy(pos); g.quaternion.copy(q); } else { g.position.lerp(pos, k); g.quaternion.slerp(q, k); }
  }

  // the last of it, once everything has moved the arms (a blow's reaction too: reactions.js): a whip's thong hangs from
  // the handle, sways, and follows through a crack
  finish() {
    if (this.w && this.lash) {
      this.m.group.updateMatrixWorld(true);
      const S = this.swing, wh = S && S.P.whip;
      let fwd = _v.set(0, 0, -1).applyQuaternion(this.m.group.getWorldQuaternion(_q));
      if (wh && S.where) { const p = S.where(); if (p) { const h = this.anchor('grip'); if (h) fwd = _v.copy(p).sub(h).normalize(); } }
      const A = this.act && this.act.lash;
      if (A !== undefined && A !== null && A >= 0) fwd = _v.set(0, -0.75, -0.65).applyQuaternion(this.m.group.getWorldQuaternion(_q));
      poseLash(this.w, this.t, wh ? S.phase() : A !== undefined && A !== null ? A : -1, null, fwd);
    }
  }

  // ---- a reload: the gun turned to show its feed, stood on its butt, broken open - as a hold
  _reloadHold(o, C) {
    const R = this.R, k = Math.max(R.tip, R.up), M = this.M;
    clearHold(o); o.L = 'feed'; o.b[EYES] = 0.75 * Math.max(R.tip, R.up * 0.8);
    if (this.hold === 'hand') {
      // a prod's battery changed: the prod brought up across the breast, its butt to the other hand
      hold(o, this.kind, 'side', C); o.L = 'feed'; o.w = Math.min(1, k * 1.6); o.F.set(2.4, 0.2, -C.cD / 2 - 3.4); o.D.set(0.45, 0.82, -0.3).normalize(); o.b[EYES] = 0.75 * k; o.pR.set(1, -0.8, 0.2);
      return o;
    }
    if (this.kind === 'long') {
      o.D.set(-0.35, -0.55, -0.75).normalize().lerp(_v.set(-0.15, this.feed === 'break' ? 0.05 : 0.25, -1).normalize(), k).normalize();
      o.F.set(C.cW / 2 - 0.2, C.cH - 1.7, -C.cD / 2 + 0.2).addScaledVector(o.D, -M.sx); o.F.y -= M.sy * 0.6; o.pR.set(1, -0.45, 0.55); o.b[TW] = -0.3 * k;
    } else if (this.kind === 'heavy') { hold(o, 'heavy', 'hang', C); o.L = 'feed'; o.b[EYES] = 0.6 * k; } else {
      o.F.set(C.cW / 2 - 0.5, C.cH - 6.5, -C.cD / 2 - 2.8).lerp(_v.set(1.5, C.cH - 3.5, -C.cD / 2 - 3.5 - C.bu * 0.4), k);
      o.D.set(0.05, -0.75, -0.65).normalize().lerp(_v.set(-0.3, 0.45, -1).normalize(), k).normalize(); o.pR.set(1, -1, 0.3);
    }
    o.roll = R.tip * (this.feed === 'break' ? 0.15 : 0.6);
    if (R.up > 0) {
      // loaded at the muzzle: stood on its butt before them, the mouth of it at the breast, that hand steadying the barrel as
      // far down it as it can reach
      const up = _x.set(-0.1, 1, -0.16).normalize(), at = _v2.set(0.6, this.kind === 'long' ? C.cH - 3.2 : C.cH - 0.6, -C.cD / 2 - 4 - C.bu * 0.4).addScaledVector(up, -M.mx);
      o.F.lerp(at, R.up); o.D.lerp(up, R.up).normalize(); o.U.set(0, 1 - R.up, R.up); o.roll *= 1 - R.up;
      const S = _v3.set(C.sx, C.sy, 0), near = clamp(_v.copy(S).sub(o.F).dot(o.D), 0, M.mx * 0.9), d = _v.copy(o.F).addScaledVector(o.D, near).distanceTo(S);
      if (d > C.R) o.F.addScaledVector(S.sub(_v), 1 - C.R / d);
      o.at = Math.max(0, near - Math.sqrt(Math.max(0, C.R * C.R - d * d))); o.F.addScaledVector(o.D, o.at);
    }
    return o;
  }

  // ---- the weapon's moving parts: a reload's, or whatever they are doing with it
  _parts() {
    if (this.reload && this.feed) this._feedParts(this.R);
    else if (this.act && this.act.R) this._feedParts(this.act.R);
  }
  // ---- a reload's moving parts, the other hand and what it brings, from where they are in it (reload.js)
  _feedParts(R) {
    const P = this.w.parts;
    if (P.mag) {
      const home = P.mag.userData.home;
      P.mag.visible = !R.gone;
      if (R.has !== 'mag') P.mag.position.set(home.x, home.y + this.magWay * (R.drop || 0), home.z);
    }
    if (P.cyl) { P.cyl.position.z = P.cyl.userData.home.z - (R.out || 0) * 6.5; P.cyl.rotation.x = R.turn || 0; }
    if (P.brk) P.brk.rotation.z = -0.62 * (R.open || 0);
    if (P.rod) P.rod.visible = R.has !== 'rod';
    const act = this.feed === 'tube' ? P.pump : P.bolt || P.slide;
    if (act) act.position.x = act.userData.home.x - (R.rack || 0) * 6;
  }

  // every moving part back where it belongs
  _settle() {
    if (!this.w) return;
    for (const p of Object.values(this.w.parts)) {
      if (!p.userData.home || (this.lash && this.lash.includes(p))) continue;
      p.position.copy(p.userData.home); p.visible = true;
      if (p !== this.w.parts.drum) p.rotation.set(0, 0, 0);
    }
  }

  // where the left hand is (the chest's frame), M the weapon's matrix in it
  _feedHand(R, M, reach) {
    const w = this.w, A = w.anchors, B = this.m.B, SL = this.m.j.shoulderL.position;
    const on = (x, y, z) => new THREE.Vector3(x, y, z).applyMatrix4(M);
    const well = () => { const p = (A.magwell || A.fore || A.grip).position; return on(p.x, p.y, p.z); };
    const belt = () => new THREE.Vector3(-(B.chestW / 2) + 0.4, -1.4, -B.chestD / 2 - 1.5);
    const grab = this.feed === 'battery' ? 0 : this.magWay * 3;
    const place = (name) => {
      if (name === 'belt') return belt();
      if (name === 'well') return well();
      if (name === 'mouth') { const m = (A.muzzle || A.tip || A.grip).position; return on(m.x + R.lift, m.y, m.z); }
      if (name === 'mag') {
        const mag = w.parts.mag;
        if (!mag) return well();
        const h = mag.userData.home;
        return on(h.x, h.y + this.magWay * (Math.min(14, R.drop) - Math.min(0, R.lift)) + grab, h.z);
      }
      // where that hand was: on the foregrip, as far along it as it can reach (a pistol, a prod: down at their side)
      const fore = A.fore && this.hold !== 'pistol' && this.hold !== 'hand' ? A.fore.position : null;
      if (!fore) return belt();
      let p = null;
      for (let t = 1; t >= 0.15; t -= 0.05) { const q = A.grip.position.clone().lerp(fore, t); p = on(q.x, q.y, q.z); if (p.distanceTo(SL) <= reach) break; }
      return p;
    };
    const a = place(R.a);
    const at = R.b === R.a ? a : a.lerp(place(R.b), R.u);
    // (no further than the arm goes)
    const d = at.distanceTo(SL);
    if (d > reach) at.sub(SL).multiplyScalar(reach / d).add(SL);
    if (R.has === 'mag' && w.parts.mag) {
      const q = at.clone().applyMatrix4(M.clone().invert());
      w.parts.mag.position.set(q.x, q.y - grab, q.z);
    }
    return at;
  }

  // what that hand is bringing, in the fist
  _feedProp(R, gun) {
    const has = R.has;
    this._prop(has === 'round' ? (this.feed === 'cylinder' ? 'one:round' : 'one:shell') : has === 'powder' || has === 'rod' ? 'one:' + has
      : has === 'load' ? this.spec.st.ammo : null);
    const o = this.prop;
    if (!o) return;
    if (has === 'round' || has === 'rod') {
      // its nose the way the barrel points, whatever the forearm is doing
      this.m.group.updateMatrixWorld(true);
      gun.getWorldQuaternion(o.quaternion).multiply(Q_NOSE);
      o.quaternion.premultiply(o.parent.getWorldQuaternion(_q).invert());
    } else if (has === 'powder') o.rotation.set(-1.2 * R.pour, 0, Math.PI);
    else o.rotation.set(0, 0, 0);
  }

  _prop(k) {
    if (k && k !== 'cloth' && !ammoSpec(k)) k = null;
    if (k === this.propKey) return;
    if (this.prop) { if (this.prop.parent) this.prop.parent.remove(this.prop); this.prop.userData.free(); this.prop = null; }
    this.propKey = k;
    const fist = this.m.j && this.m.j.gripL;
    if (!k || !fist) return;
    const o = this.prop = k === 'cloth' ? cloth() : ammoMesh(k, { 'one:shell': 1.7, 'one:round': 1.4, 'one:rod': 47 * K, 'one:powder': 3 }[k] || 2.6);
    o.position.set(0, k === 'cloth' ? -1.1 : -0.9, k === 'cloth' ? -0.2 : -0.5);
    fist.add(o);
  }
}

const _m2 = new THREE.Matrix4();
const GO = { across: [0.72, 0.3, -0.05], back: [-0.4, 0.05, 0.08], hip: [-0.1, 0.05, 0.1] };      // (_reaching)
// (the way the hand itself goes out of its way)
const BULGES = [[0, 0, 0], [2.6, 0.6, -0.6], [0.6, 0.4, -2.6], [2.2, -1.6, -1.2], [1.2, 2.4, -1.4]].map((a) => new THREE.Vector3(...a));
const FAR = [[0, 0, 0], [0.8, 0, -0.8], [-0.4, 0, -1.2], [3.2, 0, -0.6], [6.4, 0, 0], [6.0, 3.2, 0], [5.0, 5.0, -2.0], [7.6, -1.0, 0.6]].map((a) => new THREE.Vector3(...a));      // (from the back, from the hip)
const WAYS = [[0.15, 0.95, -0.35], [0.7, 0.7, -0.2], [0.85, 0.05, -0.55], [0.1, -0.7, -0.7], [-0.25, 0.6, -0.8], [0.8, -0.5, 0.2]].map((a) => new THREE.Vector3(...a).normalize());
const B_NECK = (m) => m.B.chestH;

// a rag, to wipe one down with
function cloth() {
  const g = new THREE.BoxGeometry(3.6, 0.7, 3.4), m = new THREE.MeshLambertMaterial({ color: 0xb8ab90 }), o = new THREE.Mesh(g, m);
  o.userData.free = () => { g.dispose(); m.dispose(); };
  return o;
}

// how somebody has a weapon when nothing is going on: as the server says (ai/handling.py: 'rest' or 'rest/aim'), or a way of
// their own
const _carry = new Map();
function CARRY(k) {
  let c = _carry.get(k);
  if (!c) { const [rest, aim] = String(k).split('/'); c = { rest, aim }; _carry.set(k, c); }
  return c;
}
const OWN = { long: ['low', 'low', 'port', 'shoulder', 'cradle', 'trail'], pistol: ['side', 'low', 'sul', 'side'], pistol2: ['low', 'side', 'shoulder'], sword: ['side', 'shoulder', 'cane'], great: ['shoulder', 'cane'],
  chop: ['side', 'shoulder'], club: ['side', 'shoulder', 'palm'], axe: ['across', 'shoulder', 'side'], spear: ['stand', 'shoulder'], knife: ['side', 'reverse', 'low'], prod: ['side', 'side', 'port'] };
function own(app, kind) { const L = OWN[kind]; return L ? { rest: L[(((app && app.seed) || 3) >>> 3) % L.length] } : { rest: null }; }
