// One limb: from where it is, on somebody, to where it is laid.  A claw goes after the end of it, which does not hold still, and shuts on it; it is drawn out straight; a tool
// comes to the joint; the joint gives; what is left between the two is wire, and is cut; and then it swings from the claw by its own weight, and is put down.  (The Unmaking
// Frame does it so, st_unmake.js; here several of a machine's arms do it to several people at once: the Rosette.)
//
//   Taking(S, slot, claw, tool)   .step(dt, T, t, q, o)   q: {grab, cut, off, lay} when;  o: {id: whose, out: the way it goes by, wires: a hose of the machine's, ry}   -> {spark: 0..1, at}
//                                 .free()
import * as THREE from 'three';
import { lerp, clamp, smooth, U } from './rig.js';
import { Cargo } from './cargo.js';
import { Hold } from './st_unmake.js';

const V = () => new THREE.Vector3(), Va = V(), mix3 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
export const isArm = (s) => s.endsWith('arm'), sideOf = (s) => (s[0] === 'l' ? -1 : 1), X_ = (s) => (s[0] === 'l' ? 'L' : 'R'), JOINT = (s) => (isArm(s) ? 'shoulder' : 'hip') + X_(s), END = (s) => (isArm(s) ? 'hand' : 'ankle') + X_(s), WHICH = (s) => (isArm(s) ? X_(s) : s[0]);

export class Taking {
  constructor(S, slot, claw, tool) { this.S = S; this.slot = slot; this.claw = claw; this.tool = tool; this.tmp = null; this.hold = null; this.w0 = null; this.tip = null; this.bend = 0.2; this.off = false; this.dead = false; }
  free() { if (this.tmp) { this.tmp.free(); this.tmp = null; } this.dead = true; }
  // q as above; dir: which way it is pulled, in the machine's frame
  step(dt, T, t, q, o) {
    const { S, slot: s, claw: A, tool: B } = this, C = T && T.obj, si = sideOf(s), arm = isArm(s), whole = C && C.big && !!C.m, there = whole && C.m.P[s], out = { spark: 0, at: null, hurt: 0 }; if (t < q.grab - 0.9 || t > q.lay + 0.6) return out; out.busy = 1;
    if (t < q.off && there) {
      const e = S.at(T, END(s)), sh = S.at(T, JOINT(s)), L = (arm ? C.m.arm[X_(s)].U + C.m.arm[X_(s)].L : C.m.B.thighLen + C.m.B.shinLen) * C.m.s / U, d = o.dir, dl = Math.hypot(...d), pop = smooth((t - q.off + 0.3) / 0.3) * 1.4 * (C.m.s / U), full = [0, 1, 2].map((k) => sh[k] + d[k] / dl * (L * 0.985 + pop)); out.at = sh;
      if (t < q.grab) { A.by(e[0], e[1] + 0.4, e[2], q.grab - t, s + o.id, 5).aim(-d[0] * 0.4, -0.85, -d[2] * 0.4).grip(0); }
      else { if (!this.w0) this.w0 = e; const k = smooth((t - q.grab) / Math.max(0.3, q.cut - q.grab)), p = mix3(this.w0, full, k), on = t > q.cut; if (on) p[0] += Math.sin(t * 43) * 0.1; A.to(p[0], p[1], p[2], 60).aim(-d[0] * 0.35, -0.9, -d[2] * 0.35).grip(1); const g = A.p; S.pull(T, WHICH(s), [g.x, g.y, g.z], smooth((t - q.grab) / 0.12), null, B && B.sel === 2 && on ? si * 1.4 * smooth((t - q.cut) / (q.off - q.cut)) : 0); this.tip = [g.x, g.y, g.z]; this.bend = arm ? C.m.j['elbow' + X_(s)].rotation.x : -C.m.j['knee' + X_(s)].rotation.x; out.hurt = on ? 1 : 0.4;
        if (on) { out.spark = B && B.sel === 0 ? 1 : 0.5; C.jolt(dt * 1.6); } }
      if (B && t > q.cut - 0.7) { const b = [sh[0] + d[0] * 0.6, sh[1] + (arm ? 0.9 : 0.4), sh[2] + d[2] * 0.6]; if (t < q.cut) B.by(b[0], b[1], b[2], q.cut - t, s + 't' + o.id, 4); else B.to(b[0] + Math.sin(t * 31) * 0.2, b[1] - 0.8 * smooth((t - q.cut) / (q.off - q.cut)), b[2], 40); B.aim(-d[0] * 0.5, -0.7, -d[2] * 0.5).grip(t > q.cut - 0.05 ? 1 : 0.1); out.tool = 1; }
      return out;
    }
    if (t < q.off) return out;
    if (!this.off) { this.off = true; this.part(T, s, o); } const P = S.toks((x) => x.d.k === 'part' && x.at[0] === 's' && x.at[1] === S.id && (x.at[2] === 'held' && x.at[3] === s && x.at[4] === o.id || x.at[2] === 'out' && this.pid === x.d.id))[0] || null; if (P) this.pid = P.d.id; if (P && this.tmp) { P.obj.limb.e = this.tmp.limb.e; P.obj.limb.live = 1; this.tmp.free(); this.tmp = null; }
    const CC = P ? P.obj : this.tmp; if (!CC || !CC.limb || !this.hold) { if (t < q.lay) A.to(A.p.x, Math.max(A.p.y, 40), A.p.z, 5).grip(0.4); return out; } this.hold.C = CC;
    const way = P && P.d.to || o.out, Eo = S.E(way), yaw = S.yaw + S.railYaw(way, 0), lay = CC.lieAt(S.world([Eo.p[0], Eo.p[1] + 0.5, Eo.p[2]]), yaw, S.slope(way)), end = this.end || (this.end = { p: V(), q: new THREE.Quaternion() }); end.p.copy(lay.p); end.q.copy(lay.q); CC.limb.grip(this.hold.g, Va); const gp = S.local(Va.applyQuaternion(end.q).add(end.p)), P0 = this.p0, k = clamp((t - q.off) / (q.lay - q.off)), side = [P0[0] + o.dir[0] * 6, P0[1] + 5, P0[2] + o.dir[2] * 6], a = mix3(P0, side, smooth(k / 0.24)), kb = smooth((k - 0.2) / 0.8), p = mix3(a, gp, kb); p[1] += Math.sin(kb * Math.PI) * 11;
    if (t < q.lay + 0.05) { A.to(p[0], p[1], p[2], 90).aim(0, -1, 0).grip(1); this.last = p; } else A.to(gp[0], gp[1] + 22, gp[2], 5).aim(0, -1, 0).grip(0); const H = this.hold.step(dt, S.world(this.last || p), clamp((k - 0.12) * 3), end, smooth((t - q.lay + 0.8) / 0.75), { e: lerp(this.bend, 0.32, smooth(k * 1.4)) }); if (P) { if (P.at[2] !== 'out' || t < q.lay + 0.4) S.carry(P, H.at, H.out, { hold: H.hold }); } else { CC.now = S.view.t; CC.g.visible = true; CC.pose('raw', S.view.dt, { hold: H.hold }); CC.to(H.at, H.out, S.view.dt, 7, 12); CC.setLight(...(T && T.L || [0.7, 1])); }
    out.at = p; out.root = S.local(H.at); out.gone = t - q.off; return out;
  }
  // the moment it gives: it is a thing by itself, exactly where it was
  part(T, s, o) {
    const S = this.S, C = T && T.obj, m = C && C.m, j = m && m.j[JOINT(s)]; this.p0 = this.tip || [this.claw.p.x, this.claw.p.y, this.claw.p.z]; if (!m || !j || !m.P[s] && !this.tip) return; const was = String(T.d.k === 'unit' ? T.d.body : (T.d.of || [])[0]).split('+').slice(1).find((q) => q.split('.')[2] === s[0] + s[2]), tk = S.toks((x) => x.at[0] === 's' && x.at[1] === S.id && x.at[2] === 'held' && x.at[3] === s && x.at[4] === o.id)[0], look = was || tk && (tk.d.of || [])[0]; if (!look) return;
    const c = new Cargo({ id: 'tk' + s + o.id, k: 'part', of: [look] }); if (!c.limb) { c.free(); return; } S.group.add(c.g); this.tmp = c; const H = this.hold = new Hold(c, isArm(s) ? 0.84 : 0.8); H.from(j, this.bend); c.limb.e = this.bend; c.limb.live = 1; if (C.big && m.P[s]) C.lose(s);
  }
}
