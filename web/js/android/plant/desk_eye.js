// The eye of the desk (desk.js): where the picture in the middle of it is taken from.  There is a lens in every corner of the house; there is one on a wire that
// goes along with whoever is on a hook; and whoever is still switched on has two of their own.
//
//   DeskEye(game, view, info)    view(): the works as it runs in here (view.js PlantView), or null;  info: what the desk was told when somebody sat down at it
//      .set({k, id})   k: cam (one of the fixed ones: id its number)  st (a machine)  unit (somebody on the line)  eyes (out of their own head)  staff (somebody who works here)
//      .frame(cam, dt)  puts the camera there (admin.js: eye)     .hole(x, y, w, h)  where on the screen the picture is
//      .drag(dx, dy)  .wheel(d)     turned about it, nearer
//      .at(x, y)      what is there in the picture: {st} | {unit} | {staff} | null
//      .name          what it is of
import * as THREE from 'three';
import { clamp } from './rig.js';

const V = new THREE.Vector3(), W = new THREE.Vector3(), Q = new THREE.Quaternion(), M = new THREE.Matrix4(), UP = new THREE.Vector3(0, 1, 0), wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
export class DeskEye {
  constructor(game, view, info) {
    this.game = game; this.view = view; this.info = info; this.m = null; this.yaw = this.pitch = 0; this.near = 1; this.t = 0; this.e = new THREE.Vector3(); this.g = new THREE.Vector3(); this.snap = true; this.lost = 0; this.rect = null; this.spots = new Map(); this.onmove = null; this.fov = 52; this.shake = 0;
  }
  hole(x, y, w, h) { this.rect = [x, y, w, h]; }
  set(m) { if (this.m && this.m.k === m.k && this.m.id === m.id) return; this.m = m; this.yaw = this.pitch = 0; this.near = 1; this.snap = true; this.lost = 0; if (this.onmove) this.onmove(m); }
  drag(dx, dy) { const k = this.m && (this.m.k === 'cam' || this.m.k === 'eyes') ? 0.0028 : 0.0052; this.yaw -= dx * k; this.pitch = clamp(this.pitch - dy * k, -1.1, 1.1); if (this.m && this.m.k !== 'st' && this.m.k !== 'unit' && this.m.k !== 'staff') this.yaw = clamp(this.yaw, -1.3, 1.3); }
  wheel(d) { this.near = clamp(this.near * Math.exp(d * 0.0011), 0.32, 2.4); }

  // ---- what stands in the way
  solid(x, y, z) { const w = this.game.world, v = this.view(); if (!w || !v) return false; const id = w.get(Math.floor(x), Math.floor(y), Math.floor(z)); return id > 0 && v.solid(id); }
  // from a, toward b: how far one gets
  free(a, b) { const d = W.copy(b).sub(a), L = d.length(), n = Math.ceil(L / 0.22); for (let i = 1; i <= n; i++) { const k = i / n; if (this.solid(a.x + d.x * k, a.y + d.y * k, a.z + d.z * k)) return Math.max(0, (i - 1) / n) * L; } return L; }
  // how much room one takes, along the world's own two ways (it is told as the building lies on paper)
  ext(d) { return (this.info.rot || 0) % 2 ? [d.d, d.w] : [d.w, d.d]; }
  // does one look through another machine, from a to b?  (it stands on p, so wide and deep to either side, so high)
  through(a, b, p, wx, wz, hi) {
    let t0 = 0, t1 = 1; for (const [o, q, lo, up] of [[a.x, b.x, p[0] - wx, p[0] + wx], [a.y, b.y, p[1], p[1] + hi], [a.z, b.z, p[2] - wz, p[2] + wz]]) { const d = q - o; if (Math.abs(d) < 1e-6) { if (o < lo || o > up) return false; continue; } const u = (lo - o) / d, v = (up - o) / d; t0 = Math.max(t0, Math.min(u, v)); t1 = Math.min(t1, Math.max(u, v)); if (t0 > t1) return false; } return true;
  }
  // the best place to look at a machine from: before it, a little above it, where nothing else is
  spot(id) {
    let s = this.spots.get(id); if (s) return s; const v = this.view(), q = v && v.sta.get(id), d = this.info.st.find((x) => x.id === id); if (!q || !d) return null; const hi = Math.min(9, d.hi || 4), r = Math.max(d.w, d.d) * 0.5, c = new THREE.Vector3(q.p[0], q.p[1] + Math.min(hi * 0.42, 3), q.p[2]), front = q.yaw; let best = null;
    for (const a of [0, 0.5, -0.5, 0.95, -0.95, 1.5, -1.5, 2.2, -2.2, Math.PI]) for (const h of [0.42, 0.75, 0.12]) for (const f of [1, 0.72]) {
      const D = (r + 2.6 + hi * 0.42) * f, e = new THREE.Vector3(c.x - Math.sin(front + a) * D, c.y + hi * h, c.z - Math.cos(front + a) * D); if (this.solid(e.x, e.y, e.z) || this.solid(e.x, e.y + 0.4, e.z)) continue;
      // (from there to all over it, as far as its own skin - what is inside it is no wall: how much of the picture is behind something)
      const [wx, wz] = this.ext(d), n = e.clone().sub(c).setY(0).normalize(), s1 = new THREE.Vector3(-n.z, 0, n.x), pw = Math.abs(s1.x) * wx + Math.abs(s1.z) * wz, skin = (Math.abs(n.x) * wx + Math.abs(n.z) * wz) * 0.5 + 0.35; let bad = 0; for (const u of [0, -0.2, 0.2, -0.42, 0.42]) for (const q of [-0.1, 0.25]) { const T = c.clone().addScaledVector(s1, u * pw).setY(c.y + q * Math.min(6, hi)); if (this.free(e.clone(), T) < e.distanceTo(T) - skin) bad += u ? 0.45 : 0.9; }
      for (const x of v.sta.values()) { if (x === q || !x.p) continue; const y = this.info.st.find((z) => z.id === x.id); if (!y) continue; const [wx, wz] = this.ext(y); if (Math.abs(e.x - x.p[0]) < wx * 0.5 + 0.3 && Math.abs(e.z - x.p[2]) < wz * 0.5 + 0.3 && e.y > x.p[1] - 0.4 && e.y < x.p[1] + y.hi) bad += 4; else if (this.through(e, c, x.p, wx * 0.5 - 0.2, wz * 0.5 - 0.2, y.hi)) bad += 2; }
      const cost = bad + Math.abs(a) * 0.55 + (h === 0.42 ? 0 : 0.35) + (f < 1 ? 0.5 : 0); if (!best || cost < best.cost) best = { cost, e, c };
    }
    if (!best) best = { e: new THREE.Vector3(c.x, c.y + hi, c.z - r - 4), c }; this.spots.set(id, best); return best;
  }

  token(id) { const v = this.view(); return v ? v.tok.get(id) : null; }
  // (in a cube: out of the face on the front of it)
  box(T) { const o = T && T.obj; if (!o || !o.g.visible || T.d.k !== 'cube') return null; o.g.updateWorldMatrix(true, false); return [V.set(0, o.h * 0.55, -0.72).applyMatrix4(o.g.matrixWorld).clone(), W.set(0, 0, -1).applyQuaternion(o.g.getWorldQuaternion(Q)).clone()]; }
  // somebody's head, as it is this moment
  head(T) { const m = T && T.obj && T.obj.m, o = m && m.j && m.j.head; if (!o || !T.obj.g.visible) return null; o.updateWorldMatrix(true, false); return o; }

  get name() {
    const m = this.m, I = this.info; if (!m) return ''; if (m.k === 'cam') return (I.cams[m.id] || [''])[0]; if (m.k === 'st') { const s = I.st.find((x) => x.id === m.id); return s ? s.label : ''; } const T = this.token(m.id); if (m.k === 'staff') { const e = this.game.entities.map.get(m.id); return e && e.last ? e.last.name || '' : ''; } return T && T.d.nm ? T.d.nm : '';
  }

  // ---- every frame
  frame(cam, dt) {
    const r = this.rect || [0, 0, window.innerWidth, window.innerHeight], WW = window.innerWidth, HH = window.innerHeight, m = this.m, now = performance.now(); dt = Math.min(0.7, (now - (this.was || now - 16)) / 1000); this.was = now; this.dt = dt; this.t += dt; let fov = 52, e = null, g = null, hold = false, soft = 0;
    if (m && m.k === 'cam') {
      const c = this.info.cams[m.id]; if (c) { e = V.set(...c[1]).clone(); g = W.set(...c[2]).clone(); const d = g.clone().sub(e), L = d.length(), y = Math.atan2(-d.x, -d.z) + this.yaw + Math.sin(this.t * 0.21) * 0.035, p = clamp(Math.asin(clamp(d.y / L, -1, 1)) + this.pitch + Math.sin(this.t * 0.13) * 0.012, -1.45, 1.45); g.set(e.x - Math.sin(y) * Math.cos(p) * L, e.y + Math.sin(p) * L, e.z - Math.cos(y) * Math.cos(p) * L); fov = clamp(58 * this.near, 16, 84); }
    } else if (m && m.k === 'st') { const s = this.spot(m.id); if (s) { g = s.c.clone(); e = this.round(g, s.e, 1); soft = 1; } } else if (m && m.k === 'unit') {
      const T = this.token(m.id), o = T && this.head(T), at = T && T.at; if (T && T.pos) {
        g = o ? new THREE.Vector3().setFromMatrixPosition(o.matrixWorld) : T.obj && T.obj.g.visible ? T.obj.g.position.clone().setY(T.obj.g.position.y + T.obj.h * 0.6) : T.pos.clone(); if (o) g.y -= 0.22; const s = at && at[0] === 's' ? this.spot(at[1]) : null;
        // on the line: before them, going backwards, so that one sees their face;  in a machine: from where that is looked at, but closer
        if (s) { const d = s.e.clone().sub(g), L = d.length(); e = this.round(g, g.clone().addScaledVector(d.normalize(), Math.min(L, 3.1)), 1); } else e = this.about(g, T.yaw ?? 0, 2.5, 0.35); soft = 1;
      }
    } else if (m && m.k === 'staff') {
      const q = this.game.entities && this.game.entities.map.get(m.id); if (q && q.pos) { const H = q.model && q.model.dims ? q.model.dims.H : 1.7, y = q.model && q.model.group ? (q.model.group.getWorldQuaternion(Q), W.set(0, 0, -1).applyQuaternion(Q), Math.atan2(-W.x, -W.z)) : 0; g = new THREE.Vector3(q.pos[0], q.pos[1] + H * 0.68, q.pos[2]); const R = Math.max(2.4, H * 1.6); e = this.about(g, y, R, H * 0.2); soft = 1; }
    } else if (m && m.k === 'eyes') {
      const T = this.token(m.id), bx = this.box(T), o = bx ? null : this.head(T); if (bx) { e = bx[0]; const f = bx[1], y = Math.atan2(-f.x, -f.z) + this.yaw, pi = Math.asin(clamp(f.y, -1, 1)) + this.pitch; g = new THREE.Vector3(e.x - Math.sin(y) * Math.cos(pi), e.y + Math.sin(pi), e.z - Math.cos(y) * Math.cos(pi)); fov = clamp(74 * this.near, 24, 96); hold = true; } else if (o) {
        const h = T.obj.m.head, s = T.obj.m.s, p = V.set(0, h.h * 0.55, -(h.w + 1.6)).applyMatrix4(o.matrixWorld); e = p.clone(); o.getWorldQuaternion(Q); const f = W.set(0, 0, -1).applyQuaternion(Q), y = Math.atan2(-f.x, -f.z) + this.yaw, pi = Math.asin(clamp(f.y, -1, 1)) + this.pitch; g = new THREE.Vector3(e.x - Math.sin(y) * Math.cos(pi), e.y + Math.sin(pi), e.z - Math.cos(y) * Math.cos(pi)); fov = clamp(74 * this.near, 24, 96); hold = true; void s;
      }
    }
    // (whoever it was after is not to be seen any more: it stays where it was, and after a while one is told)
    if (!e) { this.lost += dt; if (this.snap) { const c = this.info.cams[0]; if (c) { this.e.set(...c[1]); this.g.set(...c[2]); } } } else { this.lost = 0; const k = this.snap ? 1 : hold ? 1 - Math.exp(-dt * 16) : soft ? 1 - Math.exp(-dt * 5) : 1 - Math.exp(-dt * 9); if (!this.snap && this.e.distanceTo(e) > 14) { this.e.copy(e); this.g.copy(g); } else { this.e.lerp(e, k); this.g.lerp(g, this.snap ? 1 : hold ? 1 - Math.exp(-dt * 13) : 1 - Math.exp(-dt * 7)); } this.snap = false; }
    this.fov += (fov - this.fov) * (1 - Math.exp(-dt * 9)); cam.position.copy(this.e); M.lookAt(this.e, this.g, UP); cam.quaternion.setFromRotationMatrix(M); if (m && m.k === 'eyes' && e) { const T = this.token(m.id), o = T.d.k === 'cube' ? null : this.head(T); if (o) { o.getWorldQuaternion(Q); const f = V.set(0, 1, 0).applyQuaternion(Q), s = W.set(1, 0, 0).applyQuaternion(cam.quaternion); cam.rotateZ(clamp(-f.dot(s), -0.6, 0.6) * 0.8); } }
    // the picture is a hole in the desk: its middle is the middle of that, and the rest is not drawn at all
    cam.aspect = WW / HH; cam.fov = 2 * Math.atan(Math.tan(this.fov * Math.PI / 360) * HH / Math.max(60, r[3])) * 180 / Math.PI; cam.near = 0.05; cam.setViewOffset(WW, HH, WW / 2 - (r[0] + r[2] / 2), HH / 2 - (r[1] + r[3] / 2), WW, HH); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true);
    const R = this.game.renderer; if (R) { R.setScissorTest(true); R.setScissor(Math.max(0, r[0]), Math.max(0, HH - r[1] - r[3]), Math.max(1, r[2]), Math.max(1, r[3])); } this.cam = cam; return true;
  }
  // round somebody who goes about: from ahead of them, or from wherever there is room to stand back
  about(g, y, R, up) {
    const now = this.t, S = this.sidew || (this.sidew = { a: 0.5, t: -9, id: null }), at = (a) => new THREE.Vector3(g.x - Math.sin(y + a) * R, g.y + up, g.z - Math.cos(y + a) * R); if (S.id !== this.m.id || now - S.t > 1.6) { S.t = now; const was = S.id === this.m.id ? S.a : null; S.id = this.m.id; let b = null; for (const a of [0.5, -0.5, 1.1, -1.1, 1.9, -1.9, 2.8]) { const f = Math.min(R, this.free(g, at(a))) / R, c = f * 3 - Math.abs(a) * 0.35 + (a === was ? 0.5 : 0); if (!b || c > b[0]) b = [c, a]; } S.a = b[1]; } return this.round(g, at(S.a), 1);
  }
  // about something: from where it is usually looked at, turned as far as one has dragged it, and never through a wall
  round(g, e0, k) { const d = e0.clone().sub(g), L = Math.max(0.6, d.length() * this.near) * k, y = Math.atan2(d.x, d.z) + this.yaw, p = clamp(Math.asin(clamp(d.y / Math.max(0.01, d.length()), -1, 1)) - this.pitch, -0.9, 1.35), e = new THREE.Vector3(g.x + Math.sin(y) * Math.cos(p) * L, g.y + Math.sin(p) * L, g.z + Math.cos(y) * Math.cos(p) * L), f = this.m && this.m.k === 'st' ? L : this.free(g, e); return f < L - 0.05 ? g.clone().lerp(e, Math.max(0.12, (f - 0.25) / L)) : e; }

  // ---- what is under the pointer
  screen(p, out) { const c = this.cam; if (!c) return null; V.copy(p).project(c); if (V.z > 1) return null; out[0] = (V.x * 0.5 + 0.5) * window.innerWidth; out[1] = (-V.y * 0.5 + 0.5) * window.innerHeight; return out; }
  at(x, y) {
    const v = this.view(), c = this.cam; if (!v || !c) return null; let best = null; const s = [0, 0], see = (p, r, o, w = 1) => { const q = this.screen(p, s); if (!q) return; const d = W.copy(p).distanceTo(c.position), px = Math.max(12, r / d * window.innerHeight / (2 * Math.tan(c.fov * Math.PI / 360))), k = Math.hypot(q[0] - x, q[1] - y) / px; if (k < 1 && d < 60 && (!best || (k * 0.6 + d * 0.05) * w < best.c)) best = { ...o, c: (k * 0.6 + d * 0.05) * w }; };
    for (const T of v.tok.values()) if (T.obj && T.obj.g.visible && (T.d.aid || T.d.k === 'unit')) { const o = T.obj.g.position; see(new THREE.Vector3(o.x, o.y + T.obj.h * 0.55, o.z), 0.8, { unit: T.d.id }, 0.7); }
    const S = this.staff || []; for (const id of S) { const e = this.game.entities && this.game.entities.map.get(id); if (e && e.pos && e.obj && e.obj.visible) see(new THREE.Vector3(e.pos[0], e.pos[1] + 0.9, e.pos[2]), 0.8, { staff: id }, 0.7); }
    if (best) return best; for (const q of this.info.st) { const z = v.sta.get(q.id); if (z && z.ready && z.seen !== false) see(new THREE.Vector3(z.p[0], z.p[1] + Math.min(q.hi, 6) * 0.45, z.p[2]), Math.max(1, Math.min(q.hi, Math.max(q.w, q.d)) * 0.5), { st: q.id }); } return best;
  }
  free_() { const R = this.game.renderer; if (R) R.setScissorTest(false); if (this.cam) { this.cam.clearViewOffset(); this.cam.near = 0.1; this.cam.updateProjectionMatrix(); } this.cam = null; }
}
export { wrap };
