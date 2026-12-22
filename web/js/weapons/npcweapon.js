// People and their weapons (third person): how a weapon sits in someone's hands, on their hip or across their back,
// how it moves when they use it, and how their body takes a blow.
//
// Holding (posed after the body's own animation, every frame - web/js/person.js calls update last):
//   * a long gun (rifle, sniper, shotgun, blunderbuss, railgun, plasma) is placed against the right shoulder and pointed
//     where they look (aimed) or down and across the body (at the ready); the upper body turns into a bladed stance so
//     the support shoulder comes forward, and both arms are solved onto the weapon itself (two-bone IK: the shoulder
//     turned and the elbow bent so the fist lands exactly on the grip anchor; the support hand on the foregrip anchor,
//     or - where the arm cannot reach that far, these blocky arms being what they are - the nearest point along the
//     handguard it can reach: the hand is always on the gun);
//   * a pistol is held out in both hands (aimed) or low in the right (at the ready); an SMG in both;
//   * a heavy gun (a minigun, a projector) is carried at the hip in both hands;
//   * someone who can't work the gun they hold (wst 'awk') holds it at the hip, wrong, the muzzle wandering;
//   * a blade, a club, a prod or a whip sits in the right fist and moves with the arm; a swing (fx 'melee') plays a
//     slash, a chop, a thrust, a prod's jab or a whip's crack (its thong following through);
//   * a shot kicks the weapon back and up; a reload (wst 'rl') goes as the weapon feeds (reload.js, the same account of it
//     your own hands follow): the magazine out and a fresh one in, a revolver filled round by round, a double gun broken
//     open, a blunderbuss stood on its butt and loaded down the muzzle, a prod's battery changed - the round, the horn, the
//     ramrod in the other hand (ammo.js).
// Carrying: weapons not in hand are holstered - a pistol on the right hip, a blade on the left, a long gun slung across
// the back, a spear upright on the back, a prod at the hip.
// A blow (arsenal onHit -> react): what the body does depends on where it landed and what did it - the head snaps
// away, a blow to the belly doubles them over, an arm struck flies back and is clutched, a leg buckles, a shot rocks
// them; electricity locks the muscles (the arm it touched rigid and shaking, the hand open; to the body, the back arching,
// everything rigid and trembling) and leaves a tremor; a lash or a burn makes them jerk away and clutch at it.
import * as THREE from 'three';
import { buildWeapon, poseLash, WEAPON_TEXELS_PER_SKIN_PX } from './wmodel.js';
import { feedOf, reloadAt, reloadSounds, trips } from './reload.js';
import { ammoSpec, ammoMesh } from './ammo.js';

let ARS = null;
export function setArsenal(a) { ARS = a; }

const K = 1 / WEAPON_TEXELS_PER_SKIN_PX;       // weapon texels -> skin pixels
const _v = new THREE.Vector3(), _v2 = new THREE.Vector3(), _v3 = new THREE.Vector3(), _q = new THREE.Quaternion(), _m = new THREE.Matrix4();
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const ease = (t) => t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
const _m2 = new THREE.Matrix4();
const Q_NOSE = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), -Math.PI / 2);     // a round's nose along the barrel
const LONG = new Set(['rifle', 'sniper', 'shotgun', 'blunderbuss', 'railgun', 'plasma']);
// a weapon in the fist: across it (+X out of the front of the fist: a blade up when the forearm is raised) or along the
// forearm (+X on out past the knuckles: a prod or a spear levelled, a blade in the line of a swing or a thrust)
const Q_ACROSS = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI / 2, 0));
const Q_ALONG = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, -1, 0), new THREE.Vector3(0, 0, -1), new THREE.Vector3(1, 0, 0)));
// the right arm on guard (shoulder Euler 'ZXY' x y z - x raises the arm forward, y swings it across to the left, z out to
// the side - and the elbow's bend): a blade or a club up before them; a prod or a spear levelled
const GUARD_ACROSS = [0.95, 0.25, 0.12, 0.75], GUARD_ALONG = [1.3, 0.12, 0.1, 0.25];
// swings, between the guard and back: [f, shoulder x, y, z, elbow]
const SWING_KEYS = {
  slash: [[0.3, 1.9, -0.6, 0.6, 1.1], [0.5, 1.15, 0.95, 0.05, 0.2]],          // wound up high on the right, swept across and down
  chop: [[0.38, 2.9, 0.1, 0.15, 1.5], [0.58, 0.55, 0.1, 0.1, 0.2]],           // up over the head, brought down hard
  thrust: [[0.28, 0.95, 0.05, 0.1, 1.7], [0.48, 1.45, 0.08, 0.05, 0.02]],     // drawn back, driven out
  whip: [[0.35, 2.8, 0.1, 0.25, 1.3], [0.58, 0.8, 0.1, 0.2, 0.3]],            // up and back, then thrown forward and down
};
const HEAVY = new Set(['minigun', 'projector']);
const PISTOL = new Set(['pistol', 'revolver', 'raygun', 'smg']);

// a world-space weapon material lit like the person holding it (its colour scaled by their light, its glow its own)
function weaponMaterial(A) {
  return new THREE.MeshLambertMaterial({ map: A.tex, emissiveMap: A.gtex || null, emissive: A.gtex ? new THREE.Color(1, 1, 1) : new THREE.Color(0, 0, 0) });
}

// ------------------------------------------------------------------------------------------------- two-bone IK
// Turn a shoulder and bend its elbow so the grip point of the arm lands on `target` (in the shoulder's parent frame).
// pole: which way the elbow points.  Sets shoulder.quaternion and elbow.rotation.x.  Returns how far short it fell.
export function solveArm(shoulder, elbow, B, target, pole) {
  const S = shoulder.position;
  const L1 = Math.max(0.5, B.upperArm - 1.5);
  const fy = B.lowerArm - 1.3, fz = 0.3;
  const L2 = Math.hypot(fy, fz);
  const alpha = Math.atan2(fz, fy);                    // the fist sits a little in front of the forearm's line
  const d = _v.copy(target).sub(S);
  let D = d.length();
  const short = Math.max(0, D - (L1 + L2 - 0.05));
  D = clamp(D, Math.abs(L1 - L2) + 0.05, L1 + L2 - 0.05);
  const dh = d.normalize();
  // the elbow's interior angle, and the angle at the shoulder between the reach and the upper arm
  const cosE = clamp((L1 * L1 + L2 * L2 - D * D) / (2 * L1 * L2), -1, 1);
  const interior = Math.acos(cosE);
  const cosB = clamp((L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), -1, 1);
  const beta = Math.acos(cosB);
  // the bend plane: from the reach toward the pole
  const p = _v2.copy(pole).addScaledVector(dh, -_v2.copy(pole).dot(dh));
  if (p.lengthSq() < 1e-6) p.set(0, -1, 0).addScaledVector(dh, -dh.y);
  p.normalize();
  const u = _v3.copy(dh).multiplyScalar(Math.cos(beta)).addScaledVector(p, Math.sin(beta)).normalize();   // shoulder -> elbow
  // where the forearm goes from the elbow, to find the plane's normal
  const E = S.clone().addScaledVector(u, L1);
  const f = target.clone().sub(E).normalize();
  // the upper arm's frame: -Y along the arm, -Z toward where the forearm bends, X the hinge
  const yl = u.clone().negate();
  let zl = f.clone().addScaledVector(u, -f.dot(u));
  if (zl.lengthSq() < 1e-6) zl = p.clone();
  zl.normalize().negate();
  const xl = new THREE.Vector3().crossVectors(yl, zl).normalize();
  zl.crossVectors(xl, yl).normalize();
  _m.makeBasis(xl, yl, zl);
  shoulder.quaternion.setFromRotationMatrix(_m);
  elbow.rotation.set(Math.max(0, Math.PI - interior - alpha), 0, 0);
  return short;
}

// ------------------------------------------------------------------------------------------------- the person's arms
export class NpcArms {
  constructor(model) {
    this.m = model;
    this.w = null; this.wid = null; this.hold = null;
    this.hol = new Map();                   // wid -> {w, slot}
    this.kick = 0; this.kickV = 0;
    this.swing = null;                      // {style, t, dur}
    this.reload = null;                     // {t, dur, n (rounds that go in), sound(name, where, how many)}
    this.R = {};                            // ... and where in it they are (reload.js)
    this.prop = null; this.propKey = null;  // what the other hand is bringing to the gun
    this.reacts = [];                       // [{r, part, dir, sev, dt, t, dur}]
    this.tremor = 0;
    this.t = 0;
    this.dropT = -1;
  }

  dispose() {
    this._prop(null);
    if (this.w) { this.w.dispose(); this.w = null; }
    for (const h of this.hol.values()) h.w.dispose();
    this.hol.clear();
  }

  _spec(wid) { return wid && ARS ? ARS.get(wid) : null; }

  _setWeapon(wid) {
    if (wid === this.wid && (this.w || !wid)) return;
    if (this.w) { this.w.dispose(); this.w = null; }
    this._prop(null);
    this.wid = wid;
    if (!wid) return;
    const spec = this._spec(wid);
    if (!spec) { this.wid = null; return; }            // (asked for; tried again next frame)
    this.spec = spec;
    this.w = buildWeapon(spec, { material: weaponMaterial });
    this.w.group.scale.setScalar(K);
    const a = spec.a;
    this.hold = LONG.has(a) ? 'long' : HEAVY.has(a) ? 'heavy' : PISTOL.has(a) ? (a === 'smg' ? 'pistol2' : 'pistol') : 'hand';
    const j = this.m.j;
    if (this.hold === 'hand') {
      j.gripR.add(this.w.group);
      this.w.group.position.set(0, 0, 0);
      this.along = a === 'shockstick' || a === 'spear';
      this.w.group.quaternion.copy(this.along ? Q_ALONG : Q_ACROSS);
    } else j.chest.add(this.w.group);
    this.lash = this.w.lash || null;
    this.feed = spec.st.ammo ? feedOf(spec, this.w.parts) : null;
    this.magWay = this.w.anchors.pan ? 1 : -1;                    // (a pan lifts off the top; the rest drop out below)
  }

  _setHolsters(list) {
    const want = new Set((list || []).filter((id) => id && id !== this.wid));
    for (const [id, h] of this.hol) if (!want.has(id)) { h.w.dispose(); this.hol.delete(id); }
    let i = 0;
    for (const id of want) {
      if (this.hol.has(id)) { i++; continue; }
      const spec = this._spec(id);
      if (!spec) continue;
      const w = buildWeapon(spec, { material: weaponMaterial });
      w.group.scale.setScalar(K);
      this._holster(w, spec, i++);
      this.hol.set(id, { w, spec });
    }
  }

  _holster(w, spec, i) {
    const j = this.m.j, B = this.m.B, a = spec.a;
    const g = w.group;
    if (LONG.has(a) || HEAVY.has(a)) {
      // slung across the back, muzzle up over the left shoulder
      j.chest.add(g);
      g.position.set(0.5, B.chestH * 0.45, B.chestD / 2 + 1.1);
      g.rotation.set(0, Math.PI, -0.95);
      const c = w.asset.bbox;
      g.position.x += ((c.min.x + c.max.x) / 2) * K * Math.cos(0.95) * 0.6;
    } else if (a === 'spear') {
      // upright across the back, the head up over the right shoulder, the butt behind the left knee
      j.chest.add(g);
      const X = new THREE.Vector3(0.2, 1, 0.06).normalize(), Y = new THREE.Vector3(0, 0, 1);
      _m.makeBasis(X, Y, new THREE.Vector3().crossVectors(X, Y));
      g.quaternion.setFromRotationMatrix(_m);
      g.position.set(-0.4, B.chestH * 0.2, B.chestD / 2 + 0.9);
    } else if (PISTOL.has(a) || a === 'shockstick') {
      // a holster on the right hip: muzzle down, grip up and back
      j.hips.add(g);
      g.position.set(B.hipsW / 2 + 0.9, B.hipsH * 0.55, 0.4);
      g.rotation.set(0, 0, -Math.PI / 2 + 0.12);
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
      const X = new THREE.Vector3(-0.08, -0.78, 0.62).normalize(), Y = new THREE.Vector3(0, 0.62, 0.78).normalize();
      Y.addScaledVector(X, -Y.dot(X)).normalize();
      _m.makeBasis(X, Y, new THREE.Vector3().crossVectors(X, Y));
      g.quaternion.setFromRotationMatrix(_m);
      g.position.set(-(B.hipsW / 2 + 0.7), B.hipsH * 0.45, -0.6);
    }
    void i;
  }

  // ---------------------------------------------------------------------------------------------- events
  kickWeapon(rec) { this.kickV += clamp(rec / 6, 0.2, 1.4) * 12; }
  startSwing(a) {
    const style = a === 'knife' || a === 'spear' || a === 'shockstick' ? 'thrust' : a === 'whip' ? 'whip' : a === 'axe' || a === 'mace' || a === 'club' ? 'chop' : 'slash';
    this.swing = { style, t: 0, dur: style === 'thrust' ? 0.32 : style === 'whip' ? 0.55 : 0.42 };
  }
  startReload(time, n, sound) { this.reload = { t: 0, dur: Math.max(0.5, time), n, sound }; }
  dropped() { this.dropT = 0; }
  react(r, part, dir, sev, dt, ev) {
    const dur = r === 'convulse' ? 0.9 + sev * 0.8 : r === 'spasm_arm' ? 1.1 : r === 'double' ? 1.2 : r === 'arm_hit' ? 1.4 : r === 'leg_hit' || r === 'buckle' ? 1.0 : 0.55;
    this.reacts.push({ r, part: part || 'chest', dir: dir || [0, 0], sev: clamp(sev || 0.3), dt, t: 0, dur });
    if (this.reacts.length > 4) this.reacts.shift();
    if (dt === 'shock' || dt === 'neural') this.tremor = Math.max(this.tremor, 3 + sev * 6);
    void ev;
  }

  // the world position of one of the drawn weapon's anchors
  anchor(name) {
    if (!this.w || !this.w.anchors[name]) return null;
    this.m.group.updateMatrixWorld(true);
    return this.w.anchors[name].getWorldPosition(new THREE.Vector3());
  }

  // ---------------------------------------------------------------------------------------------- per frame
  update(dt, s) {
    const m = this.m, j = m.j, B = m.B;
    if (!j) return;
    this.t += dt;
    const out = s.dead || s.uncon || s.disp || (s.hold && typeof s.hold === 'object') || s.sleep;
    this._setWeapon(!out ? s.hw || null : null);
    this._setHolsters(s.dead ? [] : s.hol);
    for (const h of this.hol.values()) h.w.material.color.setScalar(clamp(m.lightF, 0.08, 1.15));
    // springs
    this.kickV -= this.kick * 150 * dt; this.kickV *= Math.exp(-dt * 14); this.kick += this.kickV * dt;
    if (this.swing) { this.swing.t += dt; if (this.swing.t >= this.swing.dur) this.swing = null; }
    if (s.wst && s.wst[0] === 'rl' && !this.reload && s.wst[2] > 0.25) this.reload = { t: Math.max(0, s.wst[1] - s.wst[2]), dur: s.wst[1] };
    const rl = this.reload;
    if (rl) {
      const f0 = rl.t / rl.dur;
      rl.t += dt;
      const f = clamp(rl.t / rl.dur), n = rl.n || (this.spec && this.spec.st.mag) || 5;
      if (this.w && this.feed) {
        reloadAt(this.feed, f, n, !!this.w.parts.mag, this.R);
        if (rl.sound) for (const k of reloadSounds(this.feed, f0, f, n)) rl.sound(k === 'test' ? 'shock' : k, k === 'empties' ? this.anchor(this.feed === 'break' ? 'magwell' : 'cylAxis') : null, trips(this.feed, n));
      }
      if (rl.t >= rl.dur || out || !this.w || !this.feed) { this.reload = null; this._prop(null); this._settle(); }
    }
    this.tremor = Math.max(0, this.tremor - dt);
    if (this.w) {
      this.w.material.color.setScalar(clamp(m.lightF, 0.08, 1.15));
      if (this.hold === 'hand') this._inHand(dt, s);
      else this._gun(dt, s);
    }
    this._reactions(dt, s);
    // a whip's thong hangs from the handle (after everything else has moved the arm), sways, and follows through a crack
    if (this.w && this.lash) {
      this.m.group.updateMatrixWorld(true);
      const fwd = _v.set(0, 0, -1).applyQuaternion(this.m.group.getWorldQuaternion(_q));
      poseLash(this.w, this.t, this.swing && this.swing.style === 'whip' ? clamp(this.swing.t / this.swing.dur) : -1, null, fwd);
    }
  }

  // where they are aiming, in the chest's frame (or null: at the ready)
  _aimLocal(s, ctx) {
    const j = this.m.j;
    if (!s.look || s.look[0] === 'yaw' || !(s.anim === 'aim' || s.anim === 'fight_stance' || (s.wst && s.wst[0] === 'aim'))) return null;
    this.m.group.updateMatrixWorld(true);
    return j.chest.worldToLocal(_v.set(s.look[0], s.look[1] - 0.25, s.look[2])).clone();
    void ctx;
  }

  _gun(dt, s) {
    const m = this.m, j = m.j, B = m.B;
    const w = this.w;
    const awk = s.wst && s.wst[0] === 'awk';
    const aimT = this._aimLocal(s);
    const aiming = !!aimT && !this.reload && !awk;
    const R = this.reload ? this.R : null, rl = R ? R.tip : -1;
    // the stance: a long gun aimed turns the shoulders (the support side forward)
    const blade = (this.hold === 'long' && (aiming || rl >= 0)) ? -0.55 : this.hold === 'pistol2' && aiming ? -0.2 : 0;
    this.blade = (this.blade ?? 0) + (blade - (this.blade ?? 0)) * (1 - Math.exp(-dt * 10));
    j.chest.rotation.y += this.blade;
    j.spine.rotation.y -= this.blade * 0.15;
    m.group.updateMatrixWorld(true);
    // the grip's place and the weapon's direction, in the chest frame
    const cW = B.chestW, cH = B.chestH, cD = B.chestD;
    let grip, dir;
    if (this.hold === 'long') {
      const stockAt = new THREE.Vector3(cW / 2 - 0.2, cH - 1.7, -cD / 2 + 0.2);
      if (aiming) dir = aimT.clone().sub(stockAt).normalize();
      else if (awk) dir = new THREE.Vector3(Math.sin(this.t * 1.3) * 0.25, -0.05 + Math.sin(this.t * 0.9) * 0.1, -1).normalize();
      else dir = new THREE.Vector3(-0.35, -0.55, -0.75).normalize();
      if (awk) stockAt.set(cW / 2 - 0.5, -1.5, -cD / 2 - 1.5);             // at the hip, wrong
      if (R) { dir = new THREE.Vector3(-0.35, -0.55, -0.75).normalize().lerp(new THREE.Vector3(-0.15, this.feed === 'break' ? 0.05 : 0.25, -1).normalize(), Math.max(rl, R.up)).normalize(); }
      // the stock at the shoulder: the grip is the stock's distance along the weapon from it
      const st = w.anchors.stock ? w.anchors.stock.position : new THREE.Vector3(-20, 0, 0);
      grip = stockAt.clone().addScaledVector(dir, -st.x * K).add(new THREE.Vector3(0, -st.y * K * 0.6, 0));
    } else if (this.hold === 'heavy') {
      dir = aiming ? aimT.clone().sub(new THREE.Vector3(cW / 2, -1, -cD / 2 - 3)).normalize() : new THREE.Vector3(0, -0.12, -1).normalize();
      grip = new THREE.Vector3(cW / 2 - 0.5, -2.5, -cD / 2 - 3.5);
    } else {
      // a pistol: out in front at arm's length (aimed), or low at the right side
      if (aiming) {
        grip = new THREE.Vector3(0.6, cH - 2.2, -cD / 2 - 4.6);
        dir = aimT.clone().sub(grip).normalize();
      } else {
        grip = new THREE.Vector3(cW / 2 - 0.5, cH - 6.5, -cD / 2 - 2.8);
        dir = new THREE.Vector3(0.05, -0.75, -0.65).normalize();
      }
      if (R) { grip.lerp(new THREE.Vector3(1.5, cH - 3.5, -cD / 2 - 3.5), Math.max(rl, R.up)); dir.lerp(new THREE.Vector3(-0.3, 0.45, -1).normalize(), Math.max(rl, R.up)).normalize(); }
    }
    // loaded at the muzzle: stood on its butt before them, the mouth of it at the breast
    const mz = w.anchors.muzzle ? w.anchors.muzzle.position : null;
    if (R && R.up > 0 && mz) {
      const up = new THREE.Vector3(-0.1, 1, -0.16).normalize();
      const at = new THREE.Vector3(0.6, this.hold === 'long' ? cH - 3.2 : cH - 0.6, -cD / 2 - 4).addScaledVector(up, -mz.x * K);
      grip.lerp(at, R.up); dir.lerp(up, R.up).normalize();
    }
    // the kick: back along the weapon, the muzzle up
    const kick = this.kick;
    if (kick) { grip.addScaledVector(dir, -kick * 1.2); dir.y += kick * 0.25; dir.normalize(); }
    // orientation: +X along dir, +Y up (as near as it can be), +Z completing - tipped onto its side to reload
    const up = new THREE.Vector3(0, 1, 0);
    const yb = up.clone().addScaledVector(dir, -up.dot(dir)).normalize();
    const zb = new THREE.Vector3().crossVectors(dir, yb).normalize();
    _m.makeBasis(dir, yb, zb);
    w.group.quaternion.setFromRotationMatrix(_m);
    if (R) w.group.rotateX(rl * (this.feed === 'break' ? 0.15 : 0.6));
    if (awk) w.group.rotateX(Math.sin(this.t * 2.1) * 0.12);
    // the right fist must reach the grip: if it can't, the weapon comes back toward them until it can
    const SR = j.shoulderR.position;
    const reach = (B.upperArm - 1.5) + Math.hypot(B.lowerArm - 1.3, 0.3) - 0.1;
    const dg = grip.distanceTo(SR);
    if (dg > reach && !(R && R.up > 0)) grip.addScaledVector(dir, -(dg - reach) * 1.05);
    w.group.position.copy(grip);
    w.group.updateMatrix();
    // (stood on its butt: that hand steadies the barrel, as far down it as it can reach)
    const gripAt = w.anchors.grip.position.clone();
    if (R && R.up > 0 && mz && dg > reach) {
      for (let t = 0; t <= 0.9; t += 0.05) { gripAt.copy(w.anchors.grip.position).lerp(mz, t); if (gripAt.clone().applyMatrix4(w.group.matrix).distanceTo(SR) <= reach) break; }
    }
    if (R) this._feedParts(R);
    // the right arm onto the grip
    const gripLocal = gripAt.applyMatrix4(w.group.matrix);
    solveArm(j.shoulderR, j.elbowR, B, gripLocal, this.hold === 'long' ? new THREE.Vector3(1, -0.45, 0.55) : new THREE.Vector3(1, -1, 0.3));
    // the left hand: the foregrip (slid back along the weapon to where the arm can reach), the magazine while reloading,
    // or (a pistol at the ready) hanging free
    const SL = j.shoulderL.position;
    let foreLocal = null;
    if (R) foreLocal = this._feedHand(R, w.group.matrix, reach);
    else if (this.hold !== 'pistol' || aiming) {
      const fore = w.anchors.fore ? w.anchors.fore.position : new THREE.Vector3(-1.5, -4, -3.4);
      const gripP = w.anchors.grip.position;
      for (let t = 1; t >= 0.15; t -= 0.05) {
        const p = gripP.clone().lerp(fore, t).applyMatrix4(w.group.matrix);
        foreLocal = p;
        if (p.distanceTo(SL) <= reach) break;
      }
    }
    if (foreLocal) solveArm(j.shoulderL, j.elbowL, B, foreLocal, new THREE.Vector3(-0.8, -1, 0.2));
    if (R) this._feedProp(R, w.group);
    // a minigun's barrels spin while it fires
    if (w.parts.drum) { this.spin = (this.spin || 0) + (this.kick > 0.02 ? 30 : 0) * dt; w.parts.drum.rotation.x = this.spin; }
  }

  // ---- a reload's moving parts, the other hand and what it brings, from where they are in it (reload.js)
  _feedParts(R) {
    const P = this.w.parts;
    if (P.mag) {
      const home = P.mag.userData.home;
      P.mag.visible = !R.gone;
      if (R.has !== 'mag') P.mag.position.set(home.x, home.y + this.magWay * R.drop, home.z);
    }
    if (P.cyl) { P.cyl.position.z = P.cyl.userData.home.z - R.out * 6.5; P.cyl.rotation.x = R.turn; }
    if (P.brk) P.brk.rotation.z = -0.62 * R.open;
    if (P.rod) P.rod.visible = R.has !== 'rod';
    const act = this.feed === 'tube' ? P.pump : P.bolt || P.slide;
    if (act) act.position.x = act.userData.home.x - R.rack * 6;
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
    if (k && !ammoSpec(k)) k = null;
    if (k === this.propKey) return;
    if (this.prop) { if (this.prop.parent) this.prop.parent.remove(this.prop); this.prop.userData.free(); this.prop = null; }
    this.propKey = k;
    const fist = this.m.j && this.m.j.gripL;
    if (!k || !fist) return;
    const o = this.prop = ammoMesh(k, { 'one:shell': 1.7, 'one:round': 1.4, 'one:rod': 47 * K, 'one:powder': 3 }[k] || 2.6);
    o.position.set(0, -0.9, -0.5);
    fist.add(o);
  }

  _inHand(dt, s) {
    const j = this.m.j;
    const w = this.w;
    if (this.dropT >= 0) { this.dropT += dt; if (this.dropT > 0.6) this.dropT = -1; }
    // a swing: the arm's own path, keyframed from where the arm was (the guard, on guard) and back to it
    const sw = this.swing;
    const guard = s.anim === 'fight_stance' || s.anim === 'aim';
    const G = this.along ? GUARD_ALONG : GUARD_ACROSS;
    if (sw) {
      const f = clamp(sw.t / sw.dur);
      const sh = j.shoulderR, el = j.elbowR;
      if (!sw.base) sw.base = guard ? G : [sh.rotation.x, sh.rotation.y, sh.rotation.z, el.rotation.x];
      const keys = [[0, ...sw.base], ...SWING_KEYS[sw.style], [1, ...sw.base]];
      let i = 0;
      while (i < keys.length - 2 && f > keys[i + 1][0]) i++;
      const a = keys[i], b = keys[i + 1];
      const u = ease(clamp((f - a[0]) / (b[0] - a[0])));
      sh.rotation.set(a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, a[3] + (b[3] - a[3]) * u, 'ZXY');
      el.rotation.x = a[4] + (b[4] - a[4]) * u;
    }
    // through a swing the weapon comes into the line of the forearm (a slash sweeps the blade, a chop brings it down
    // edge first, a stab drives the point) and settles back into the fist after
    if (w) {
      const f = sw ? clamp(sw.t / sw.dur) : 0;
      const tilt = sw ? (f < 0.25 ? ease(f / 0.25) : f < 0.75 ? 1 : 1 - ease((f - 0.75) / 0.25)) : 0;
      w.group.quaternion.slerpQuaternions(this.along ? Q_ALONG : Q_ACROSS, Q_ALONG, this.along ? 0 : tilt * 0.9);
    }
    // a prod's battery changed: the prod brought up across the breast, its butt to the other hand
    if (this.reload && this.feed && !sw) {
      const R = this.R, k = R.tip;
      const mix = (a, b) => a + (b - a) * k;
      const sh = j.shoulderR, el = j.elbowR, B = this.m.B;
      const from = guard ? G : [sh.rotation.x, sh.rotation.y, sh.rotation.z, el.rotation.x];
      sh.rotation.set(mix(from[0], 0.55), mix(from[1], 0.55), mix(from[2], 0.05), 'ZXY');
      el.rotation.x = mix(from[3], 1.75);
      this._feedParts(R);
      this.m.group.updateMatrixWorld(true);
      const M = _m2.copy(j.chest.matrixWorld).invert().multiply(w.group.matrixWorld);
      const at = this._feedHand(R, M, (B.upperArm - 1.5) + Math.hypot(B.lowerArm - 1.3, 0.3) - 0.1);
      solveArm(j.shoulderL, j.elbowL, B, at, new THREE.Vector3(-0.8, -1, 0.2));
      this._feedProp(R, w.group);
      return;
    }
    // on guard: the forearm forward - a prod or a spear levelled at them, a blade or a club up before them; at rest the
    // arm hangs and the weapon with it
    if (guard) {
      if (!sw) { j.shoulderR.rotation.set(G[0], G[1], G[2], 'ZXY'); j.elbowR.rotation.x = G[3]; }
      if (!this.along) { j.shoulderL.rotation.set(0.75, -0.35, -0.1, 'ZXY'); j.elbowL.rotation.x = 1.3; }
    }
    void w;
  }

  _reactions(dt, s) {
    const j = this.m.j;
    if (!this.reacts.length && this.tremor <= 0) return;
    for (let i = this.reacts.length - 1; i >= 0; i--) {
      const R = this.reacts[i];
      R.t += dt;
      const f = R.t / R.dur;
      if (f >= 1) { this.reacts.splice(i, 1); continue; }
      // a hard, fast onset and a slower return
      const env = f < 0.08 ? f / 0.08 : Math.pow(1 - (f - 0.08) / 0.92, 1.5);
      const k = env * (0.4 + 0.6 * R.sev);
      const side = R.part && R.part.startsWith('l_') ? 'L' : 'R';
      const sx = side === 'L' ? -1 : 1;
      const hard = R.dt === 'shock' || R.dt === 'neural';
      const shake = hard ? Math.sin(this.t * 58) * 0.1 * env + Math.sin(this.t * 41) * 0.06 * env : 0;
      switch (R.r) {
        case 'head_snap':
          j.head.rotation.y += (R.dir[0] >= 0 ? -1 : 1) * 0.6 * k; j.head.rotation.z += 0.3 * k; j.neck.rotation.x -= 0.25 * k;
          j.chest.rotation.x -= 0.15 * k; break;
        case 'double':
          j.spine.rotation.x += 0.55 * k; j.chest.rotation.x += 0.35 * k; j.head.rotation.x += 0.3 * k;
          j.kneeL.rotation.x -= 0.35 * k; j.kneeR.rotation.x -= 0.35 * k; j.hips.position.y -= 0.8 * k;
          if (!this.w) {
            // both hands to the belly: the forearms across it
            for (const sd of ['L', 'R']) { const x = sd === 'L' ? -1 : 1; j['shoulder' + sd].rotation.set(0.35 * k + j['shoulder' + sd].rotation.x * (1 - k), x * 0.65 * k, -x * 0.05, 'ZXY'); j['elbow' + sd].rotation.x = j['elbow' + sd].rotation.x * (1 - k) + 1.55 * k; }
          }
          break;
        case 'stagger':
          j.spine.rotation.x -= 0.35 * k; j.chest.rotation.x -= 0.2 * k; j.head.rotation.x -= 0.2 * k; break;
        case 'arm_hit': {
          const sh = j['shoulder' + side], el = j['elbow' + side];
          const fling = f < 0.35 ? k : 0;
          sh.rotation.x -= 1.0 * fling; sh.rotation.z += sx * 0.5 * fling;
          if (f > 0.25 && !this.w) {
            // the other hand comes to clutch it
            const o = side === 'L' ? 'R' : 'L';
            j['shoulder' + o].rotation.x += 0.9 * env; j['shoulder' + o].rotation.y += -sx * 0.6 * env; j['elbow' + o].rotation.x += 1.5 * env;
          }
          j.chest.rotation.y += sx * 0.25 * k; el.rotation.x *= 1 - 0.5 * fling;
          break;
        }
        case 'leg_hit': case 'buckle':
          j['knee' + side].rotation.x -= 1.1 * k; j['hip' + side].rotation.x += 0.5 * k; j.hips.position.y -= 1.6 * k; j.spine.rotation.x += 0.25 * k;
          if (hard) j['hip' + side].rotation.z += shake;
          break;
        case 'spasm_arm': {
          // the current through the arm: it locks out rigid, the hand open, shaking
          const sh = j['shoulder' + side], el = j['elbow' + side];
          sh.rotation.z += sx * 1.05 * env; sh.rotation.x -= 0.55 * env; sh.rotation.x += shake; el.rotation.x = el.rotation.x * (1 - env) + (0.08 + shake) * env;
          j.chest.rotation.z -= sx * 0.12 * env; j.chest.rotation.y += sx * 0.2 * env;
          j.chest.rotation.x -= 0.2 * env; j.head.rotation.x -= 0.25 * env; j.head.rotation.z += shake * 0.5;
          break;
        }
        case 'convulse':
          // through the body: everything rigid, the back arching, the head thrown back, trembling
          j.spine.rotation.x -= 0.45 * env + shake * 0.4; j.chest.rotation.x -= 0.3 * env; j.head.rotation.x -= 0.45 * env; j.neck.rotation.x -= 0.2 * env;
          for (const sd of ['L', 'R']) {
            const x = sd === 'L' ? -1 : 1;
            j['shoulder' + sd].rotation.z += x * 0.45 * env + shake; j['elbow' + sd].rotation.x = j['elbow' + sd].rotation.x * (1 - env) + 0.35 * env;
            j['knee' + sd].rotation.x *= 1 - env * 0.8;
          }
          break;
        case 'recoil':
          j.spine.rotation.x -= 0.25 * k; j.chest.rotation.y += (R.dir[0] >= 0 ? 1 : -1) * 0.35 * k; j.head.rotation.x -= 0.2 * k;
          if (!this.w) { const o = side === 'L' ? 'R' : 'L'; j['shoulder' + o].rotation.x += 0.8 * env; j['elbow' + o].rotation.x += 1.3 * env; }
          break;
        default:
          j.chest.rotation.x -= 0.3 * k; j.head.rotation.x -= 0.25 * k;
          j.shoulderL.rotation.z -= 0.15 * k; j.shoulderR.rotation.z += 0.15 * k;
          break;
      }
    }
    // the tremor a shock leaves: a fine shaking in the shoulders, the hands, the head
    if (this.tremor > 0) {
      const a = Math.min(1, this.tremor / 4) * 0.035;
      j.shoulderL.rotation.x += Math.sin(this.t * 37) * a; j.shoulderR.rotation.x += Math.sin(this.t * 43 + 1) * a;
      j.elbowL.rotation.x += Math.sin(this.t * 51) * a; j.elbowR.rotation.x += Math.sin(this.t * 47 + 2) * a;
      j.head.rotation.z += Math.sin(this.t * 29) * a * 0.5;
    }
    void s;
  }
}
