// A weapon nobody has hold of.  Let go of, thrown down, knocked out of a hand: over and over through the air, a knock on the
// ground, it rocks once or twice - and there it lies on its side, as large as it was in the hand, until somebody picks it up.
//
// Where it is, is the server's to say (sim/entities.py: a point that falls).  How it lies is found here: along the ground under
// both its ends, turned whichever way there is room for it, and with now and then a glint of light along it, or it would never be
// found again in the grass.
import * as THREE from 'three';
import { buildWeapon } from './wmodel.js';

export const UNIT = 0.2 / 18.9;                        // (metres a texel, in the hand of a grown-up: npcweapon.js K, person.js s)
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const { sin, cos, abs, max, min, PI, exp, hypot } = Math;
const X1 = new THREE.Vector3(1, 0, 0), Y1 = new THREE.Vector3(0, 1, 0), Z1 = new THREE.Vector3(0, 0, 1);
const _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _x = new THREE.Vector3(), _y = new THREE.Vector3(), _z = new THREE.Vector3(), _v = new THREE.Vector3();
const TURNS = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, -7, 8];
// what the knock on the ground sounds like
const SOUND = { club: 'wood', whip: 'leather', spear: 'wood', axe: 'wood', baton: 'wood' };

// (the outline of it as it lies there: so much of its length, so much of its width)
const OUT = [[0.5, 0], [-0.5, 0], [0.26, 0], [-0.26, 0], [0.46, 0.5], [0.46, -0.5], [-0.46, 0.5], [-0.46, -0.5], [0, 0.5], [0, -0.5]];
const NEAR = [[0, 0], [-0.02, 0], [0.02, 0], [0, -0.02], [0, 0.02], [-0.02, -0.02], [0.02, -0.02], [-0.02, 0.02], [0.02, 0.02]];
const ASIDE = [0, 0.05, -0.05, 0.1, -0.1, 0.16, -0.16, 0.24, -0.24], ALONG = [0, 0.07, -0.07, 0.15, -0.15, 0.25, -0.25, 0.37, -0.37, 0.5, -0.5];

// which way it comes to lie, about a point: at: where it came down; yaw: the way it points now; L, H: how long it is and how
// wide, on its side; floor(x, y, z): the top of the ground under a place
// -> {yaw, pitch, y: how far over the ground there its middle is held up, dx, dz: how far from there it slid to have room}
export function resting(at, yaw, L, H, floor) {
  const h0 = floor(at[0], at[1] + 0.3, at[2]), e = [0, 0, 0, 0];
  // how badly it would lie so: walls it would stick in, ends over an edge, uneven ground
  const ill = (th, s, p) => {
    const c = cos(th), z = sin(th); let k = 0;
    for (let i = 0; i < OUT.length; i++) {
      const t = OUT[i][0] * L + s, r = OUT[i][1] * H + p; let h = floor(at[0] + c * t + z * r, at[1] + 0.35, at[2] - z * t + c * r) - h0;
      if (!Number.isFinite(h)) h = 0;
      if (i < 4) e[i] = h;
      k += h > 0.2 ? 1 : h < -0.2 ? 0.12 * min(1, -h) : i < 4 ? abs(h) : 0;
    }
    return k;
  };
  let best = null;
  const see = (i, s, p) => { const th = yaw + i * PI / 8, k = ill(th, s, p) + 0.03 * abs(i) + 0.5 * abs(s) + abs(p); if (!best || k < best.k) best = { k, yaw: th, s, p, e: e.slice() }; return k; };
  for (const i of TURNS) if (see(i, 0, 0) < 0.01) break;
  if (best.k > 0.9) for (const i of TURNS) for (const p of ASIDE) for (const s of ALONG) if (0.03 * abs(i) + 0.5 * abs(s) * L + abs(p) < best.k) see(i, s * L, p);
  const b = best.e, f = abs(b[0]) <= 0.2 ? b[0] : 0, g = abs(b[1]) <= 0.2 ? b[1] : 0, c = cos(best.yaw), z = sin(best.yaw);           // (over an edge it stays level; a layer of snow lifts an end)
  return { yaw: best.yaw, pitch: Math.atan2(f - g, L), y: max(0, (f + g) / 2, b[2] > 0.2 ? 0 : b[2], b[3] > 0.2 ? 0 : b[3]), dx: c * best.s + z * best.p, dz: -z * best.s + c * best.p };
}

export class Lying {
  constructor(spec, arsenal, seed = 0) {
    this.spec = spec; this.arsenal = arsenal;
    const w = this.w = buildWeapon(spec), b = w.asset.bbox;
    this.L = (b.max.x - b.min.x) * UNIT; this.H = (b.max.y - b.min.y) * UNIT; this.T = (b.max.z - b.min.z) * UNIT;
    this.mid = new THREE.Vector3((b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2, (b.min.z + b.max.z) / 2);
    if (w.lash) {                                      // (a thong falls in loose turns)
      const n = w.lash.length; w.lash.forEach((p, i) => { p.quaternion.setFromAxisAngle(Z1, 0.2 + 0.62 * i / n); });
      this.mid.set(6, 0, 0); this.L = 0.45; this.H = 0.35;
    }
    w.group.scale.setScalar(UNIT); w.group.position.copy(this.mid).multiplyScalar(-UNIT);
    this.group = new THREE.Group(); this.group.add(w.group);
    this.seed = seed; this.down = -1; this.air = false; this.met = false; this.rest = null; this.fell = 0;
    this.ax = new THREE.Vector3(0, 0, 1); this.rate = 0; this.wait = 0.4 + (seed * 0.37) % 2.6;
    this.flat = new THREE.Quaternion(); this.q = new THREE.Quaternion(); this.off = [0, 0];
  }

  setLight(f) { this.w.material.color.setScalar(f); }
  update() {}
  dispose() { this.w.dispose(); }

  // already on its way when it is first drawn (thrown down by you: entities.js predictDrop has had it in the air)
  from(q, v) { this.q.copy(q); this.group.quaternion.copy(q); this.met = true; this.air = true; this._spin(v || null); }

  _spin(v) {
    // end over end, the way it goes; the long ones slowly
    const vx = v ? v[0] : 0, vz = v ? v[2] : 0, l = hypot(vx, vz);
    if (l > 0.3) this.ax.set(vz / l, 0.25, -vx / l).normalize(); else this.ax.set(sin(this.seed * 2.4), 0.25, cos(this.seed * 2.4)).normalize();
    this.rate = (6.5 + (this.seed * 1.7) % 3) / (0.55 + this.L);
  }

  // how far its middle is over whatever its lowest corner stands on
  _low(q) {
    _x.copy(X1).applyQuaternion(q); _y.copy(Y1).applyQuaternion(q); _z.copy(Z1).applyQuaternion(q);
    return (abs(_x.y) * this.L + abs(_y.y) * this.H + abs(_z.y) * this.T) / 2;
  }

  _rest(at, floor) {
    const k = this.rest;
    if (k && abs(k.at[0] - at[0]) + abs(k.at[1] - at[1]) + abs(k.at[2] - at[2]) < 0.04) return;
    _x.copy(X1).applyQuaternion(this.q); _z.copy(Z1).applyQuaternion(this.q);
    const r = resting(at, Math.atan2(-_x.z, _x.x), this.L, this.H, floor), up = _z.y >= 0 ? -1 : 1;                 // (on whichever side is nearer)
    this.rest = { at: at.slice(0, 3), y: r.y, dx: r.dx, dz: r.dz };
    this.flat.setFromAxisAngle(Y1, r.yaw).multiply(_q.setFromAxisAngle(Z1, r.pitch)).multiply(_q.setFromAxisAngle(X1, up * PI / 2));
  }

  // (where it is comes in whole centimetres: right up against a wall, that may be in it)
  _beside(at, floor) {
    for (const [x, z] of NEAR) { const h = floor(at[0] + x, at[1] + 0.3, at[2] + z); if (!(h - at[1] > 0.29)) { if (!x && !z) return at; const a = this.at || (this.at = [0, 0, 0]); a[0] = at[0] + x; a[1] = at[1]; a[2] = at[2] + z; return a; } }
    return at;
  }

  // e: {last: its newest snapshot (v: how it flies), dist}; at: where it is; floor(x, y, z): the top of the ground under a place
  lie(e, at, dt, floor) {
    const g = this.group, q = this.q, v = e.last && e.last.v; at = this._beside(at, floor);
    const ground = floor(at[0], at[1] + 0.3, at[2]), up = Number.isFinite(ground) ? at[1] - ground : v ? 9 : 0, S = this.off;            // (no ground anywhere near under it: it is falling)
    const air = up > 0.06 || (!!v && abs(v[1]) > 0.9);
    if (!this.met) {
      this.met = true;
      q.setFromAxisAngle(Y1, this.seed * 2.399).multiply(_q.setFromAxisAngle(X1, this.seed % 2 < 1 ? PI / 2 : -PI / 2));
      if (!air) { this._rest(at, floor); q.copy(this.flat); this.down = 9; S[0] = this.rest.dx; S[1] = this.rest.dz; }
    }
    if (air) {
      if (!this.air) { this.air = true; this.fell = 0; this._spin(v); }
      this.down = -1; this.fell = max(this.fell, v ? -v[1] : 0);
      q.premultiply(_q2.setFromAxisAngle(this.ax, this.rate * dt));
      const near = clamp(1 - up / max(0.3, this.L * 0.55));
      if (near > 0) {
        const k = 1 - exp(-dt * 15 * near);
        this._rest([at[0], ground, at[2]], floor); q.slerp(this.flat, k); S[0] += (this.rest.dx - S[0]) * k; S[1] += (this.rest.dz - S[1]) * k; this.rest = null;
      }
      // (over an edge the ground is gone from under it all at once: it is not let down all at once)
      const y = max(this.T / 2, this._low(q) - up); this.lift = max(y, (this.lift ?? y) - 2.5 * dt);
      g.position.set(S[0], this.lift, S[1]); g.quaternion.copy(q);
      return;
    }
    // (sent along the ground with a boot: round and round, flat on its side)
    const sp = v ? hypot(v[0], v[2]) : 0;
    if (sp > 0.35 && (this.down > 0.3 || this.skids) && !this.air) {
      if (!this.skids) { this.skids = v[0] * cos(this.seed) + v[2] * sin(this.seed) > 0 ? 1 : -1; if (this.down > 1) { q.copy(this.flat); } }
      q.premultiply(_q2.setFromAxisAngle(Y1, this.skids * min(13, sp * (2.2 / (0.45 + this.L))) * dt));
      S[0] *= exp(-dt * 6); S[1] *= exp(-dt * 6); this.rest = null; this.down = 0.8; this.hard = 0.15;
      g.quaternion.copy(q); g.position.set(S[0], this.lift = max(this.T / 2, this._low(q)) - clamp(up, -0.5, 0.06), S[1]);
      return;
    }
    this.skids = 0;
    if (this.air) { this.air = false; this.down = 0; this.hard = clamp((this.fell - 0.6) / 5, 0.15, 1); if (this.arsenal && this.arsenal.knock) this.arsenal.knock(this, this.hard, at); }
    this._rest(at, floor);
    const R = this.rest, y0 = R.y - clamp(up, -0.5, 0.06);
    if (this.down < 1.2) {
      this.down += dt;
      const k = 1 - exp(-dt * 20);
      q.slerp(this.flat, k); S[0] += (R.dx - S[0]) * k; S[1] += (R.dz - S[1]) * k;
      if (this.down >= 1.2) q.copy(this.flat);
      const r = this.down < 0.8 ? 0.24 * this.hard * exp(-7 * this.down) * sin(30 * this.down) : 0;        // (it rocks)
      g.quaternion.copy(q).multiply(_q.setFromAxisAngle(X1, r));
      g.position.set(S[0], y0 + max(this.T / 2, this._low(g.quaternion) - this.L * 0.5 * abs(_v.copy(X1).applyQuaternion(this.flat).y)), S[1]);
    } else { g.quaternion.copy(this.flat); g.position.set(R.dx, y0 + this.T / 2, R.dz); }
    this.lift = g.position.y;
    // a glint of light along it
    this.wait -= dt;
    if (this.wait <= 0) {
      this.wait = 2.2 + (this.seed * 1.31 + this.down) % 1.9;
      if (this.arsenal && this.arsenal.glint && (e.dist ?? 99) < 17) this.arsenal.glint(this._along((this.seed * 0.618 + at[0] + this.arsenal.glints++ * 0.382) % 1, at), this.spec);
    }
  }

  // a place along it, on top, in the world
  _along(k, at) { return _v.set((k - 0.5) * this.L * 0.8, 0, 0).applyQuaternion(this.group.quaternion).add(this.group.position).add(_x.set(at[0], at[1] + this.T / 2 , at[2])).clone(); }

  // where its grip is, and how it lies, in the world (for the hand that takes it up: npcweapon.js)
  grip(out = new THREE.Matrix4()) { this.w.group.updateWorldMatrix(true, false); return out.copy(this.w.group.matrixWorld); }
}

export const knockOf = (a) => SOUND[a] || 'metal';
