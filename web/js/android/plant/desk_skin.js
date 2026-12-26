// What the desk is made of (desk.js): gunmetal that has been leaned on, two steel backs that hold the picture up between them, and round the picture a lid, above and below,
// that shuts when it looks somewhere else.  Painted by hand, three dots of the screen to one of the brush.
//   skin(canvas, W, H, holes)     holes: [{x, y, w, h, k: eye | glass | keys}] -> {spines: [{x, y, h, n}]}  (screen px)
//   Lids(canvas)   .shut(s)  .open()  .draw(dt)
import { clamp, seeded } from './rig.js';

const S = 3, RUST = ['#0d0c0c', '#161413', '#201c1a', '#2b241f', '#382c23', '#4a3626'], IRON = ['#101114', '#1b1c20', '#26282e', '#31333a', '#41434c'], BONE = ['#17181c', '#35373e', '#6b6e7d', '#a9adbc', '#dfe4ea'], GUM = ['#050607', '#101114', '#26282e', '#4a4c55', '#7d8092', '#35373e', '#08090b'];
export function skin(cv, W, H, holes) {
  const w = Math.ceil(W / S), h = Math.ceil(H / S), b = document.createElement('canvas'); b.width = w; b.height = h; const x = b.getContext('2d'), r = seeded(77), px = (c, i, j, a = 1, d = 1) => { x.fillStyle = c; x.fillRect(Math.round(i), Math.round(j), a, d); };
  const N = Array.from({ length: 64 * 64 }, () => r()), n2 = (i, j) => { const a = Math.floor(i), c = Math.floor(j), u = i - a, v = j - c, q = (p, s) => N[((p % 64 + 64) % 64) + ((s % 64 + 64) % 64) * 64], f = (t) => t * t * (3 - 2 * t), k = f(u), l = f(v); return (q(a, c) * (1 - k) + q(a + 1, c) * k) * (1 - l) + (q(a, c + 1) * (1 - k) + q(a + 1, c + 1) * k) * l; };
  // plates, and what has come through the paint
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const a = n2(i / 23, j / 19) * 0.55 + n2(i / 7, j / 9) * 0.3 + r() * 0.22, P = a > 0.66 ? RUST : IRON; px(P[clamp(Math.floor(a > 0.66 ? (a - 0.66) * 16 : a * 6.4), 0, P.length - 1)], i, j); }
  for (let i = 0; i < w; i += 58) { x.globalAlpha = 0.8; px('#050403', i, 0, 1, h); px('#5d606c', i + 1, 0, 1, h); x.globalAlpha = 1; for (let j = 5; j < h; j += 13) { px('#050607', i + 4, j, 3, 3); px('#a9adbc', i + 4, j, 2, 1); px('#4a4c55', i + 4, j + 1, 2, 1); if (r() < 0.4) for (let k = 0; k < 3 + r() * 9; k++) { x.globalAlpha = 0.5 - k * 0.04; px('#0e0c0b', i + 5, j + 3 + k); } x.globalAlpha = 1; } }
  // hoses: from edge to edge, behind everything
  const hose = (P, R, C) => { const at = (t) => { const u = 1 - t; return [u * u * u * P[0] + 3 * u * u * t * P[2] + 3 * u * t * t * P[4] + t * t * t * P[6], u * u * u * P[1] + 3 * u * u * t * P[3] + 3 * u * t * t * P[5] + t * t * t * P[7]]; }, L = 240; for (const [o, c, q] of [[1, '#030202', 0], [0, C[0], 0], [-1, C[1], -0.3], [-R + 1, C[2], -0.6]]) for (let i = 0; i <= L; i++) { const [a, d] = at(i / L), R2 = Math.max(0.5, R + o); x.fillStyle = (i % 9 < 2 && o <= 0) ? '#050607' : c; x.beginPath(); x.arc(a + q * 1.0, d + q * 1.2, R2, 0, 7); x.fill(); } };
  const E = holes.find((q) => q.k === 'eye') || holes[0], ex = E.x / S, ey = E.y / S, ew = E.w / S, eh = E.h / S; for (let i = 0; i < 9; i++) { const a = r() < 0.5, y0 = r() * h, y1 = r() * h, R = 1.6 + r() * 2.6, C = r() < 0.34 ? ['#24010a', '#6d0a22', '#c01c3c'] : r() < 0.5 ? ['#0a0b0d', '#1c1d21', '#4a4c55'] : ['#01281e', '#04503b', '#0faa83']; hose(a ? [-4, y0, w * 0.3, y0 + 30 - r() * 60, w * 0.6, y1, w + 4, y1 + 20 - r() * 40] : [r() * w, -4, r() * w, h * 0.4, r() * w, h * 0.7, r() * w, h + 4], R, C); }
  // two backs, and their ribs, which go round the picture
  const spines = [], vert = (cx, y, m) => { const q = (i, j, a, c) => px(BONE[c], cx + (m ? -i - a + 1 : i), y + j, a, 1); q(-3, 0, 6, 1); q(-4, 1, 8, 3); q(-4, 2, 8, 4); q(-4, 3, 8, 3); q(-3, 4, 6, 2); q(-6, 1, 2, 2); q(4, 1, 2, 2); q(-7, 2, 3, 3); q(4, 2, 3, 3); q(-1, 1, 2, 1); q(-1, 2, 2, 0); px('#050607', cx - 3, y + 5, 6, 1); };
  for (const m of [0, 1]) {
    const cx = Math.round(m ? ex + ew + 7.5 : ex - 7.5), y0 = Math.round(ey + 3), n = Math.floor((eh - 6) / 7); x.fillStyle = '#050607'; x.fillRect(cx - 8, ey - 3, 16, eh + 6);
    for (let i = 0; i < n; i += 2) { const y = y0 + i * 7 + 3, g = m ? -1 : 1, up = i < n / 2; for (let t = 0; t <= 1; t += 0.02) { const X = cx - g * (4 + 11 * t), Y = y + (up ? -1 : 1) * (t * t * 9); px(BONE[t < 0.15 ? 1 : 2], X, Y - 1, 2, 1); px(BONE[3], X, Y, 2, 1); px(BONE[0], X, Y + 1, 2, 1); } }
    for (let i = 0; i < n; i++) vert(cx, y0 + i * 7, m); spines.push({ x: (cx - 4) * S, y: y0 * S, h: n * 7 * S, n, w: 8 * S, step: 7 * S });
  }
  // round every pane: its bezel, stepping in, and round the picture the teeth the lids close on
  for (const q of holes) {
    const X = q.x / S, Y = q.y / S, A = q.w / S, B = q.h / S, n = q.k === 'eye' ? 6 : q.k === 'keys' ? 2 : 4; for (let i = n; i >= 0; i--) { x.fillStyle = GUM[q.k === 'keys' ? [6, 5, 0][i] : Math.min(GUM.length - 1, Math.round(i * (GUM.length - 1) / n))]; x.fillRect(X - i, Y - i, A + i * 2, B + i * 2); }
    if (q.k === 'eye') for (const t of [0, 1]) { let i = X + 3; while (i < X + A - 6) { const a = 3 + Math.floor(r() * 3), l = 2 + Math.floor(r() * 2), c = Math.abs((i - X) / A - 0.5); if (c > 0.06 || r() < 0.4) for (let k = 0; k < l; k++) { px(BONE[k === 0 ? 2 : 3 + (r() < 0.3 ? 1 : 0)], i + (k > 1 ? 1 : 0), t ? Y + B + 1 - 0 + (l - 1 - k) : Y - 2 - (l - 1 - k), a - (k > 1 ? 2 : 0), 1); } i += a + 1 + (r() < 0.12 ? 3 : 0); } }
    else for (const [i, j] of [[X - 3, Y - 3], [X + A + 1, Y - 3], [X - 3, Y + B + 1], [X + A + 1, Y + B + 1]]) { px('#08090b', i - 1, j - 1, 4, 4); px('#8c90a1', i, j, 2, 2); px('#dfe4ea', i, j, 1, 1); }
  }
  // what is written on it
  x.font = '7px monospace'; x.textBaseline = 'top'; x.fillStyle = 'rgba(200,205,218,.6)'; x.fillText('SIT UP', 5, h - 9); x.fillText('DO NOT LEAN ON THE GLASS', Math.max(5, w * 0.5 - 50), h - 9); x.fillText('No. 1', w - 26, h - 9);
  for (let i = 0; i < w * h * 0.012; i++) { x.globalAlpha = 0.25 + r() * 0.3; px(r() < 0.7 ? '#050607' : '#6b6e7d', r() * w, r() * h, 1 + (r() < 0.2 ? Math.floor(r() * 7) : 0), 1); } x.globalAlpha = 1;
  for (const q of holes) x.clearRect(Math.round(q.x / S), Math.round(q.y / S), Math.round(q.w / S), Math.round(q.h / S));
  cv.width = W; cv.height = H; const c = cv.getContext('2d'); c.imageSmoothingEnabled = false; c.clearRect(0, 0, W, H); c.drawImage(b, 0, 0, w * S, h * S); for (const q of holes) c.clearRect(q.x, q.y, q.w, q.h);
  // the light of the glass on what is round it
  for (const q of holes) if (q.k !== 'keys') { const g = c.createRadialGradient(q.x + q.w / 2, q.y + q.h / 2, Math.min(q.w, q.h) * 0.4, q.x + q.w / 2, q.y + q.h / 2, Math.max(q.w, q.h) * 0.72); g.addColorStop(0, 'rgba(1,254,189,.17)'); g.addColorStop(1, 'rgba(1,254,189,0)'); c.globalCompositeOperation = 'source-atop'; c.fillStyle = g; c.fillRect(q.x - 60, q.y - 60, q.w + 120, q.h + 120); c.globalCompositeOperation = 'source-over'; }
  return { spines };
}

// the lids of it.  They shut when it looks away, and now and then for no reason
export class Lids {
  constructor(cv) { this.cv = cv; this.k = 1; this.want = 1; this.next = 6; this.t = 0; this.fast = 10; }
  shut() { this.want = 1; } open() { this.want = 0; }
  blink() { this.k = Math.max(this.k, 0.96); this.want = 0; this.fast = 7; }
  draw(dt) {
    this.t += dt; if (this.want === 0 && (this.next -= dt) <= 0) { this.next = 7 + Math.random() * 16; this.dip = 0.22; } if (this.dip > 0) { this.dip -= dt; } const goal = this.want || (this.dip > 0.1 ? 1 : 0); const was = this.k; this.k += (goal - this.k) * (1 - Math.exp(-dt * (goal > this.k ? 22 : this.fast))); if (this.k < 0.004) this.k = 0;
    if (was === 0 && this.k === 0) return; const c = this.cv, r = c.getBoundingClientRect(), w = Math.max(20, Math.round(r.width / S)), h = Math.max(20, Math.round(r.height / S)); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } const x = c.getContext('2d'); x.clearRect(0, 0, w, h); const k = this.k; if (k <= 0.004) return;
    for (let i = 0; i < w; i++) { const u = (i / w - 0.5) * 2, arc = 1 - u * u, y = h * 0.5 * k * (1 + 0.0 * u) + (k - 1) * arc * h * 0.16, yb = h - y; for (const [y0, y1, d] of [[0, y, 1], [yb, h, -1]]) { if (y1 - y0 <= 0) continue; const e = d > 0 ? y1 : y0; x.fillStyle = '#1c1d21'; x.fillRect(i, y0, 1, y1 - y0); for (let q = 1; q < 7; q++) { const yy = e - d * (q * q * 1.3 + 2 + 1.4 * Math.sin(i * 0.05 + q)); if (d > 0 ? yy > y0 : yy < y1) { x.fillStyle = q % 2 ? '#3b3d45' : '#08090b'; x.fillRect(i, yy, 1, q % 2 ? 2 : 1); } } x.fillStyle = '#8c90a1'; x.fillRect(i, e - (d > 0 ? 2 : 0), 1, 2); x.fillStyle = '#050607'; x.fillRect(i, e - (d > 0 ? 1 : 1), 1, 1); if (i % 5 === 2) { x.fillStyle = '#c3c7d4'; x.fillRect(i, d > 0 ? e : e - 3, 1, 3); } } }
  }
}
