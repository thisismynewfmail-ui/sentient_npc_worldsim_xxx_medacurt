// The house on the desk (desk.js): all four floors of it, one over the other, cut open - every machine a block with a light in it, every way a thread, and everybody
// who is on one a spark that goes along it.  Nothing in it is drawn from a list of what ought to be: the sparks are where the people are.
//
//   DeskPlan(canvas, info, view)     view(): the works as it runs in here (view.js PlantView)
//      .draw(dt, o)      o: {live, sel: machine, unit, staff, eye: [x, h, z] of the camera and where it looks, floor: null (the tower) | a height (that floor by itself, from above)}
//      .pick(x, y)       {st} | {unit} | {floor} | null       .hover
//      .toLocal(p)       from the world into the house
import { clamp, lerp } from './rig.js';

export const WHO = { b: '#9fb4c8', f: '#ff7ab8', n: '#ffe2c4', l: '#d8c04a', t: '#86c27a', o: '#c8875a' };
const GO = [255, 176, 74], IDLE = [122, 86, 44], OFF = [96, 26, 18], BAD = [255, 60, 34], HAND = [150, 220, 255], rgb = (c, k = 1, a = 1) => `rgba(${c.map((v) => Math.round(clamp(v * k, 0, 255))).join(',')},${a})`;
export class DeskPlan {
  constructor(cv, info, view) {
    this.cv = cv; this.x = cv.getContext('2d'); this.info = info; this.view = view; this.t = 0; this.floors = info.levels.map((l) => l[0]).sort((a, b) => a - b); this.hover = null; this.hits = []; this.flat = 0; this.S = new Map(info.st.map((s) => [s.id, s])); this.lev = (h) => { let b = 0; this.floors.forEach((f, i) => { if (Math.abs(f - h) < Math.abs(this.floors[b] - h)) b = i; }); return b; };
    for (const s of info.st) s.f = this.lev(s.h + 0.5); for (const e of info.ed) { e.f0 = this.lev(e.pts[0][1] - 1); e.f1 = this.lev(e.pts[e.pts.length - 1][1] - 1); }
    this.fit = null;
  }
  // which way round the house stands in the world: as its machines are
  toLocal(p) {
    if (!this.fit) { const v = this.view(); if (!v) return null; const L = this.info.st.filter((s) => v.sta.has(s.id)).slice(0, 40); if (L.length < 3) return null; for (let r = 0; r < 4; r++) { const c = [1, 0, -1, 0][r], n = [0, 1, 0, -1][r]; let o = null, ok = true; for (const s of L) { const q = v.sta.get(s.id).p, x = q[0] * c + q[2] * n, z = -q[0] * n + q[2] * c, a = [s.x - x, s.h - q[1], s.z - z]; if (!o) o = a; else if (Math.abs(o[0] - a[0]) + Math.abs(o[2] - a[2]) > 0.6) { ok = false; break; } } if (ok && o) { this.fit = [c, n, o]; break; } } if (!this.fit) return null; }
    const [c, n, o] = this.fit; return [p[0] * c + p[2] * n + o[0], p[1] + o[1], -p[0] * n + p[2] * c + o[2]];
  }
  size() { const r = this.cv.getBoundingClientRect(), k = Math.min(2, window.devicePixelRatio || 1), w = Math.max(40, Math.round(r.width)), h = Math.max(40, Math.round(r.height)); if (this.cv.width !== Math.round(w * k) || this.cv.height !== Math.round(h * k)) { this.cv.width = Math.round(w * k); this.cv.height = Math.round(h * k); } this.W = w; this.H = h; this.k = k; }
  // a place in the house, on the glass.  In the tower: from a corner, one floor over the other;  by itself: from above
  at(x, h, z) {
    const { W, H } = this, I = this.info, f = this.flat, n = this.floors.length, i = (h - this.floors[0]) / 12, sum = I.w + I.d, c = Math.min(W * 0.97 / sum, 2.6), s = c * 0.37, lh = Math.min((H * 0.93 - sum * s) / Math.max(1, n - 1), sum * s * 0.95), tx = W / 2 + (x - z - (I.w - I.d) / 2) * c, ty = H * 0.965 - (sum - (x + z)) * s - i * lh; if (f <= 0) return [tx, ty];
    const turn = H > W * 1.05, k = turn ? Math.min(W * 0.95 / I.d, H * 0.95 / I.w) : Math.min(W * 0.95 / I.w, H * 0.94 / I.d), fx = W / 2 + (turn ? I.d / 2 - z : x - I.w / 2) * k, fy = H / 2 + (turn ? x - I.w / 2 : z - I.d / 2) * k; return [lerp(tx, fx, f), lerp(ty, fy, f)];
  }
  path(P, close) { const x = this.x; x.beginPath(); P.forEach((p, i) => (i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1]))); if (close) x.closePath(); }
  colour(id, live) { const q = live && live.st && live.st[id]; if (!q) return [IDLE, 0.5, 0]; const T = this.t; if (q[7]) return [BAD, 0.55 + 0.45 * Math.sin(T * 9), 2]; if (!q[0] || !live.run) return [OFF, 0.8, 0]; if (q[6]) return [HAND, 0.75 + 0.25 * Math.sin(T * 3), 1]; if (q[1]) return [GO, 0.72 + 0.28 * Math.sin(T * 4.4 + (id.length * 7 + id.charCodeAt(id.length - 1)) % 6), 1]; return [IDLE, q[2] ? 1.15 : 0.8, 0]; }

  draw(dt, o) {
    this.t += dt; this.size(); const { x, W, H, k } = this, I = this.info, want = o.floor === null || o.floor === undefined ? 0 : 1; this.flat += (want - this.flat) * (1 - Math.exp(-dt * 9)); if (Math.abs(this.flat - want) < 0.004) this.flat = want; const only = want ? this.lev(o.floor) : this.flat > 0.02 ? this.last_ ?? -1 : -1; if (want) this.last_ = only;
    x.setTransform(k, 0, 0, k, 0, 0); x.clearRect(0, 0, W, H); this.hits.length = 0; x.lineJoin = 'round'; const v = this.view(), live = o.live, focus = only >= 0 ? only : o.sel && this.S.get(o.sel) ? this.S.get(o.sel).f : -1, f = this.flat;
    for (let i = 0; i < this.floors.length; i++) {
      if (only >= 0 && i !== only && f > 0.98) continue; const h = this.floors[i], a = only >= 0 ? (i === only ? 1 : 1 - f) : focus < 0 || focus === i ? 1 : 0.62; x.globalAlpha = a;
      // the slab, and the hole in the middle of it
      const V = I.void || [], P = I.pod || [], R = (x0, z0, x1, z1) => [this.at(x0, h, z0), this.at(x1, h, z0), this.at(x1, h, z1), this.at(x0, h, z1)], slab = R(0, 0, I.w, I.d); this.path(slab, true); const lit = this.hover && this.hover.floor === i; x.fillStyle = i === 0 ? 'rgba(74,22,8,.55)' : 'rgba(38,26,16,.55)'; x.fill(); x.strokeStyle = lit ? '#ffcf8a' : i === focus ? 'rgba(255,190,110,.85)' : 'rgba(150,104,56,.6)'; x.lineWidth = i === focus ? 1.4 : 1; x.stroke();
      if (V.length === 4) { const q = R(V[0], V[1], V[2] + 1, V[3] + 1); this.path(q, true); x.fillStyle = i === 0 ? `rgba(255,${90 + 26 * Math.sin(this.t * 1.7) | 0},24,${0.34 + 0.08 * Math.sin(this.t * 2.3)})` : 'rgba(4,2,1,.7)'; x.fill(); x.strokeStyle = 'rgba(190,120,60,.5)'; x.lineWidth = 1; x.stroke(); }
      if (P.length === 4 && h === 12) { const q = R(P[0], P[1], P[2] + 1, P[3] + 1); this.path(q, true); x.fillStyle = 'rgba(160,240,190,.14)'; x.fill(); x.strokeStyle = '#8dffb0'; x.stroke(); }
      const [lx, ly] = this.at(0, h, I.d); void lx; void ly;
      // what runs through it
      for (const e of I.ed) { if (e.f0 !== i && e.f1 !== i || e.f0 !== e.f1 && Math.max(e.f0, e.f1) !== i) continue; const on = live && live.run ? (live.sp && live.sp[e.id] !== undefined ? live.sp[e.id] : 1) : 0; this.path(e.pts.map((p) => this.at(p[0], p[1], p[2]))); const sel = o.way === e.id; x.strokeStyle = sel ? '#fff0c8' : e.k === 'rail' ? `rgba(255,150,60,${0.22 + 0.24 * Math.min(1, on)})` : e.k === 'tube' ? 'rgba(140,220,255,.3)' : `rgba(178,170,140,${0.16 + 0.2 * Math.min(1, on)})`; x.lineWidth = sel ? 2.2 : e.k === 'rail' ? 1 : 1.5; x.stroke(); }
      // the machines, the furthest first
      const L = I.st.filter((s) => s.f === i).sort((p, q) => p.x + p.z - q.x - q.z); for (const s of L) this.block(s, o, live, f);
    }
    x.globalAlpha = 1; if (v) this.sparks(v, o, only, f); this.eye(o, only, f);
    // what the pointer is on, by name
    const hv = this.hover && this.hover.st && this.S.get(this.hover.st), s = hv || o.sel && this.S.get(o.sel); if (s && (only < 0 || s.f === only)) { const [cx, cy] = this.at(s.x, s.h + (1 + Math.min(s.hi, 8) * 0.36) * (1 - f), s.z), t = s.label.toUpperCase(); x.font = '700 11px ui-monospace, Menlo, Consolas, monospace'; const w = x.measureText(t).width + 12, bx = clamp(cx - w / 2, 2, W - w - 2), by = clamp(cy - 30, 2, H - 20); x.strokeStyle = '#ffcf8a'; x.lineWidth = 1; x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx, by + 16); x.stroke(); x.fillStyle = 'rgba(14,9,5,.92)'; x.fillRect(bx, by, w, 17); x.strokeRect(bx + 0.5, by + 0.5, w - 1, 16); x.fillStyle = '#ffd79a'; x.textBaseline = 'middle'; x.fillText(t, bx + 6, by + 9); }
  }
  block(s, o, live, f) {
    const x = this.x, w = s.w / 2 - 0.25, d = s.d / 2 - 0.25, hi = (1 + Math.min(s.hi || 3, 8) * 0.36) * (1 - f), [c, k, glow] = this.colour(s.id, live), sel = o.sel === s.id, hv = this.hover && this.hover.st === s.id, P = (a, b, h) => this.at(s.x + a * w, s.h + h, s.z + b * d), t = [P(-1, -1, hi), P(1, -1, hi), P(1, 1, hi), P(-1, 1, hi)];
    if (hi > 0.2) { this.path([P(1, -1, hi), P(1, 1, hi), P(1, 1, 0), P(1, -1, 0)], true); x.fillStyle = rgb(c, k * 0.34, 0.92); x.fill(); this.path([P(-1, 1, hi), P(1, 1, hi), P(1, 1, 0), P(-1, 1, 0)], true); x.fillStyle = rgb(c, k * 0.5, 0.92); x.fill(); }
    this.path(t, true); x.fillStyle = rgb(c, k * 0.82, 0.95); x.fill(); x.strokeStyle = sel ? '#fffbe8' : hv ? '#ffe1ae' : rgb(c, k * 1.35, 0.8); x.lineWidth = sel ? 2 : 1; x.stroke(); if (glow === 2 || sel) { x.save(); x.shadowColor = glow === 2 ? '#ff3a1c' : '#ffd79a'; x.shadowBlur = 9; x.stroke(); x.restore(); }
    // how far it has got with whoever is in it: along its front edge
    const q = live && live.st && live.st[s.id]; if (q && q[1] && q[9] > 0) { const a = t[3], b = t[2]; x.strokeStyle = '#fff2d0'; x.lineWidth = 2; x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(lerp(a[0], b[0], q[9]), lerp(a[1], b[1], q[9])); x.stroke(); }
    if (f > 0.6) { x.save(); x.globalAlpha *= (f - 0.6) / 0.4; x.font = '9px ui-monospace, Menlo, Consolas, monospace'; x.fillStyle = 'rgba(12,7,3,.85)'; const cx = (t[0][0] + t[2][0]) / 2, cy = (t[0][1] + t[2][1]) / 2, n = s.label.replace(/^The /, '').toUpperCase(), wd = Math.abs(t[1][0] - t[0][0]) - 4; let q2 = n; while (q2.length > 2 && x.measureText(q2).width > wd) q2 = q2.slice(0, -1); x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(q2, cx, cy); x.restore(); }
    const xs = t.map((p) => p[0]), ys = t.map((p) => p[1]), b = P(1, 1, 0); this.hits.push({ st: s.id, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys, b[1]), f: s.f });
  }
  sparks(v, o, only, f) {
    const x = this.x, U = o.live && o.live.units ? o.live.units : [], by = this.by || (this.by = new Map()); if (this.seen !== U) { this.seen = U; by.clear(); for (const u of U) by.set(u[0], u); }
    for (const T of v.tok.values()) { const u = by.get(T.d.id), at = T.at; if (!T.pos || !at || at[0] === 'h' || at[0] === 'x') continue; const p = T.obj && T.obj.g.visible ? T.obj.g.position : T.pos, l = this.toLocal([p.x, p.y, p.z]); if (!l) return; const i = this.lev(l[1] - 1.4); if (only >= 0 && i !== only && f > 0.98) continue; const [a, b] = this.at(l[0], l[1], l[2]), sel = o.unit === T.d.id, r = u ? (sel ? 4 : u[5] ? 3 : 1.9) : 1.1; x.globalAlpha = only >= 0 && i !== only ? 1 - f : 1; x.fillStyle = u ? (u[6] === 'free' ? '#8dffb0' : WHO[u[2]] || '#ffd7a0') : 'rgba(190,176,150,.7)'; x.beginPath(); x.arc(a, b, r, 0, 7); x.fill(); if (u && (sel || u[5])) { x.strokeStyle = sel ? '#fffbe8' : '#ffd25a'; x.lineWidth = 1.2; x.beginPath(); x.arc(a, b, r + 2.4 + (sel ? 1.2 * Math.sin(this.t * 6) : 0), 0, 7); x.stroke(); } if (u) this.hits.push({ unit: T.d.id, x0: a - 5, x1: a + 5, y0: b - 5, y1: b + 5 }); }
    x.globalAlpha = 1; for (const s of (o.live && o.live.staff) || []) { const i = this.lev(s[4] + 0.2); if (only >= 0 && i !== only) continue; const [a, b] = this.at(s[3], s[4] + 0.8, s[5]), sel = o.staff === s[0]; x.strokeStyle = sel ? '#ffffff' : '#ff5a3a'; x.lineWidth = sel ? 2.2 : 1.5; x.beginPath(); x.moveTo(a - 3.4, b + 2.6); x.lineTo(a, b - 4); x.lineTo(a + 3.4, b + 2.6); x.closePath(); x.stroke(); this.hits.push({ staff: s[0], x0: a - 6, x1: a + 6, y0: b - 6, y1: b + 6 }); }
  }
  // where the picture is taken from: a wedge of light
  eye(o, only, f) {
    if (!o.eye) return; const a = this.toLocal(o.eye[0]), b = this.toLocal(o.eye[1]); if (!a || !b) return; const i = this.lev(a[1] - 2); if (only >= 0 && i !== only && f > 0.98) return; const x = this.x, d = [b[0] - a[0], b[2] - a[2]], L = Math.hypot(...d) || 1, R = 9, y = Math.atan2(d[0], d[1]), P = (q, r) => this.at(a[0] + Math.sin(y + q) * r, a[1], a[2] + Math.cos(y + q) * r), p = this.at(a[0], a[1], a[2]); void L; this.path([p, P(-0.42, R), P(0.42, R)], true); x.fillStyle = 'rgba(190,255,214,.2)'; x.fill(); x.strokeStyle = '#8dffb0'; x.lineWidth = 1.2; x.stroke(); x.fillStyle = '#d8ffe6'; x.fillRect(p[0] - 2, p[1] - 2, 4, 4);
  }
  pick(px, py) {
    let b = null; for (let i = this.hits.length - 1; i >= 0; i--) { const q = this.hits[i]; if (px < q.x0 || px > q.x1 || py < q.y0 || py > q.y1) continue; if (q.unit) return { unit: q.unit }; if (q.staff) return { staff: q.staff }; if (!b) b = { st: q.st }; } if (b) return b;
    // (nothing there but the floor: which)
    if (this.flat < 0.5) for (let i = this.floors.length - 1; i >= 0; i--) { const h = this.floors[i], I = this.info, P = [this.at(0, h, 0), this.at(I.w, h, 0), this.at(I.w, h, I.d), this.at(0, h, I.d)]; let inn = false; for (let a = 0, c = 3; a < 4; c = a++) if (P[a][1] > py !== P[c][1] > py && px < (P[c][0] - P[a][0]) * (py - P[a][1]) / (P[c][1] - P[a][1]) + P[a][0]) inn = !inn; if (inn) return { floor: i }; } return null;
  }
}
