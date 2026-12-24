// The light in the hall of a works.  The building has light in its air and nothing that gives it (sentient/build/arch4/reclaim.py, the end of `inside`); what gives it is hung
// here: a lamp over every machine that somebody is worked on at, a caged one under every deck - a few of them are heads, as nothing is wasted - and between them it is dark.
//
//   Hall   .update(dt, seen)   .at(x, y, z) how much of the lamps' light falls there   .left(b) what is left in here of the light in the air (and DIRT: of the day)   .dispose()
//
// A map of the hall from above (two points to a block) says how much light comes down on the highest thing there, how high that is, and what the caged lamps give under it.  The
// blocks look it up themselves (world.js uHallMap), machines, cargo and people are told (at): so a deck throws its shadow, and whoever is carried out from under a lamp goes dark.
// Stopped, the lamps go out one after the other from the mains on, and every third comes back red.
import * as THREE from 'three';
import { Rig, G, M, PAT, fin, withPat, clamp, lerp, seeded, TAU, U, hash1 } from './rig.js';
import * as FX from './fx.js';
import { HOT } from '../mat.js';
import { play } from './sound.js';

// over which machine one hangs: 1 it burns, 2 it is dying, 0 it is dead;  how wide its light is where it falls (metres);  how far before the machine it hangs
const OVER = { rigger: [1, 4.0, 1.2], turnout: [0, 3.4, 0.4], bleeder: [2, 3.6, 1.2], assessor: [1, 4.0, 1.6], peeler: [1, 3.4, 1.4], tip: [2, 3.4, 0.6], arbiter: [1, 4.6, 3.2], unmaker: [1, 5.0, 1.6], gutter: [0, 3, 1], points: [2, 3.2, 1], vault: [1, 4.2, 3.4],
  oculist: [1, 3.2, 1.4], reader: [0, 3, 1.2], lattice: [1, 3.2, 1.4], jaw: [1, 4.6, 2.4], shredder: [1, 4.6, 2.4], forge: [1, 3.6, 1.4], magnet: [1, 4.6, 1.2], elevator: [2, 4.0, 1.4], hoist: [0, 3, 1] };
const UNDER = { strapper: 3.6, separator: 3.8, compactor: 4.0, stacker: 3.4, resurrector: 3.8, mains: 3.0, burner: 2.6 };
export const DIRT = 0.28;      // (how much of the day comes through glass nobody ever cleans: world.js has the same)
const RES = 2, DEEP = 8, TALL = 32, MOST = 32, WARM = [1.0, 0.74, 0.4], RED = [1.0, 0.13, 0.05];
const V = new THREE.Vector3(), step01 = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, rnd = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

export class Hall {
  constructor(view) {
    this.v = view; const b = view.box; this.x0 = Math.floor(b.min.x); this.z0 = Math.floor(b.min.z); this.w = Math.ceil(b.max.x) - this.x0; this.d = Math.ceil(b.max.z) - this.z0; this.y0 = Math.round(view.y0) - DEEP;
    const n = this.w * this.d, N = n * RES * RES; this.top = new Float32Array(n).fill(-1); this.next = new Float32Array(n).fill(-1); this.in = new Uint8Array(n); for (let j = 0; j < this.d; j++) for (let i = 0; i < this.w; i++) this.in[j * this.w + i] = view.inside(this.x0 + i + 0.5, this.z0 + j + 0.5) ? 1 : 0;
    this.up = new Float32Array(N); this.lo = new Float32Array(N); this.data = new Uint8Array(N * 4); this.tex = new THREE.DataTexture(this.data, this.w * RES, this.d * RES, THREE.RGBAFormat); this.tex.magFilter = this.tex.minFilter = THREE.LinearFilter; this.tex.isShared = true;
    this.lamps = []; this.k = new Float32Array(MOST); this.drawn = new Float32Array(MOST).fill(-1); this.col = new THREE.Color(...WARM); this.i = 0; this.hole = false; this.glass = new Map(); this.t = 0; this.wait = 0; this.off = 1e9; this.was = view.run ? 1 : 0; this.sol = new Map(); this.ready = false; this.dirty = false; this.dust = 0;
  }
  // does light stop at it?  (not at a grating, nor at bars or glass; at a machine, yes)
  stops(id) { let v = this.sol.get(id); if (v === undefined) { const b = this.v.game.reg.blocks[id], n = b ? String(b.name) : ''; v = !!b && (n === 'plant_hull' || !!b.solid && !/^k_|^plant_|grate|bars|glass|fence|rail|ladder|lattice|mesh/.test(n)); this.sol.set(id, v); } return v; }
  // some columns of it a frame, round and round: somebody may have built something, or taken it away.  -> has it been all the way round?
  scan(n) {
    const W = this.v.game.world; if (!W) return false; const hi = this.y0 + DEEP + 13, N = this.w * this.d;
    for (; n-- > 0; this.i++) {
      if (this.i >= N) { this.i = 0; const whole = !this.hole; this.hole = false; let d = 0; for (let q = 0; q < N; q++) if (Math.abs(this.next[q] - this.top[q]) > 0.01) d++; if (whole && d) { this.top.set(this.next); this.dirty = true; } return whole; }
      const c = this.i; if (!this.in[c]) { this.next[c] = 0; continue; } const x = this.x0 + c % this.w, z = this.z0 + Math.floor(c / this.w); let y = hi, id = W.get(x, y, z); if (id < 0) { this.hole = true; continue; }
      while (y > this.y0 && !(id > 0 && this.stops(id))) id = W.get(x, --y, z); this.next[c] = y + 1 - this.y0;
      if (!this.ready) for (let q = hi + 4; q < hi + 11; q++) { const g = W.get(x, q, z); if (g > 0) { const b = this.v.game.reg.blocks[g]; if (b && /glass/.test(b.name)) { this.glass.set(x + ',' + z, [x, q, z]); break; } } }
    }
    return false;
  }
  roof(x, y, z) { const W = this.v.game.world; for (let i = 1; i < 27; i++) { const id = W.get(Math.floor(x), Math.floor(y + i), Math.floor(z)); if (id > 0 && this.v.solid(id)) return Math.floor(y + i); } return null; }

  // ---- hung, once the building is there
  hang() {
    this.ready = true; const v = this.v, O = v.mid, L = this.lamps, cr = v.sta.get('ladle');
    for (const s of v.sta.values()) {
      const over = OVER[s.k], under = UNDER[s.k]; if (!over && !under || L.length >= MOST - 1) continue; const f = s.dir([0, 0, -1]).clone(), y = s.p[1]; let x = 0, z = 0, c = null;
      // before it, or where else beside it there is room for one: high enough over the floor for somebody to walk under
      for (const [q, e] of [[over ? over[2] : 1.2, 0], [0.6, 1.6], [0.6, -1.6], [0, 2.4], [0, -2.4], [2.6, 0], [-2.2, 0]]) { x = s.p[0] + f.x * q - f.z * e; z = s.p[2] + f.z * q + f.x * e; c = v.inside(x, z) ? this.roof(x, y - 0.4, z) : null; if (c !== null && c - y >= 3) break; c = null; } if (c === null) continue;
      if (c - y > 9.5) { if (!over) continue; if (cr && Math.hypot(x - cr.p[0], z - cr.p[2]) < 3) continue; const ly = Math.min(c - 1.4, v.y0 + 14.2 + (hash1(s.id) % 3) * 0.4); L.push({ hi: 1, x, y: ly, z, c, f: y, r: over[1], st: over[0], s }); } else L.push({ hi: 0, x, y: c - 0.55, z, c, f: y, r: under || 3, st: hash1(s.id) % 5 === 0 ? 2 : 1, s });
    }
    if (!L.length) return;      // (no roof to hang one from: then it is as light in there as the world says)
    const m = v.sta.get('mains'), M0 = m ? m.p : [O.x, 0, O.z]; L.forEach((l, i) => { l.i = i; l.k = 0; l.far = Math.hypot(l.x - M0[0], l.z - M0[2]); l.sw = [0, 0, 0, 0]; }); [...L].sort((a, b) => a.far - b.far).forEach((l, i) => { l.turn = i; }); this.rig(O); this.shafts(); this.on = 1; this.dirty = true;
  }
  rig(O) {
    const R = this.R = new Rig({ wear: 0.62, seed: 23 }), enam = fin('#3c4a40', { gloss: 0.3 }), brass = M.brass, rib = withPat(M.iron, [PAT.rib, 1.4, 0.5, 0]);
    for (const l of this.lamps) {
      const n = 'h' + l.i, H = (l.c - l.y) / U, at = [(l.x - O.x) / U, (l.c - O.y) / U, (l.z - O.z) / U]; l.skull = l.hi && l.st === 1 && l.i % 2 === 0;
      if (l.hi) {
        R.node(n, '', at, (K) => {
          K.box(0, -1, 0, 8, 2, 8, M.iron, { ch: 0.4 }); K.lathe([[-2, 2.4], [-5, 1.6]], M.rust, { cap: true }); K.rod([0, -4, 0], [0, -H + 17, 0], 0.55, M.black); K.push(0, -H, 0, 0, 0, 0); K.ring(0, 18.4, 0, 1.6, 0.5, M.steel, { r: [Math.PI / 2, 0, 0], seg: 4 });
          K.lathe([[17, 1.4], [15, 3], [11.6, 3.6]], rib, { cap: true }); K.lathe([[12, 3.6], [9, 6.6], [3, 12], [0, 14.6], [-1.4, 14.8]], enam, { sides: 14 }); K.lathe([[11.4, 3.2], [8.6, 6], [2.6, 11.4], [-1.4, 14.4]], fin('#8a8068', { gloss: 0.4 }), { sides: 14, inv: true }); K.pop();
        });
        if (l.skull) { // (whose it was: it still looks who goes there)
          const f = l.head = R.node('f' + l.i, n, [0, -H - 1, 0], (K) => { G.skull(K, R.kit(), 0, -1.6, 0, 1.3); K.lathe([[8.6, 1.8], [6, 3.4]], brass, { cap: true }); for (let j = 0; j < 4; j++) { const a = j / 4 * TAU + 0.5; K.tube([[Math.sin(a) * 2, 8, Math.cos(a) * 2], [Math.sin(a) * 6.4, 5, Math.cos(a) * 6.4], [Math.sin(a) * 6, 1, Math.cos(a) * 6]], 0.36, M.sinew, { seg: 4 }); } });
          R.lamp('b' + l.i, f, [0, -1.6, 0], (J) => { for (const q of [-1, 1]) J.ball(q * 3.0, 0, -7.4, [2.1, 1.8, 1.4], M.glow('#fff0c4')); J.box(0, -3.4, -7.2, 7.4, 0.9, 1.2, M.glow('#ffb24a'), { ch: 0.2 }); J.lathe([[-7.6, 2.4], [-8.6, 1]], M.glow('#fff0c4'), { cap: true }); }, { k: 0 });
        } else R.lamp('b' + l.i, n, [0, -H, 0], (J) => { J.ball(0, 3.2, 0, [3.4, 4.4, 3.4], M.glow('#ffeab8')); J.lathe([[9, 5.2], [5, 9.2]], M.glow('#9a6428'), { inv: true, sides: 12 }); }, { k: 0 });
      } else {
        R.node(n, '', at, (K) => { K.box(0, -0.8, 0, 7, 1.6, 7, M.iron, { ch: 0.3 }); G.lamp(K, R.kit(), 0, -6, 0, 4.2); K.rod([0, -1, 0], [0, -3, 0], 1.4, M.rust); });
        R.lamp('b' + l.i, n, [0, -6, 0], (J) => { J.ball(0, -0.5, 0, [3, 3.4, 3], M.glow('#ffd894')); }, { k: 0 });
      }
    }
    const v = this.v; v.group.add(R.root); R.place(O.x, O.y, O.z, 0); if (this.lamps.length) R.bake(v.group); R.setLight(0.42, 1);
    const hi = this.lamps.filter((l) => l.hi), at = (l) => [l.x, l.y - (l.skull ? 0.5 : -0.1), l.z]; this.beam = FX.beams(this.lamps.map((l) => ({ p: at(l), h: l.hi ? l.y - l.f - 0.2 : Math.max(1.4, l.y - l.f - 0.6), r0: l.hi ? 0.5 : 0.2, r1: l.r * (l.hi ? 0.98 : 0.7), k: l.hi ? 1 : 0.55 })), this.k, this.col); this.glare = FX.glares(this.lamps.map((l) => ({ p: at(l), r: l.hi ? 1.9 : 0.9 })), this.k, this.col); v.group.add(this.beam); v.group.add(this.glare); void hi;
  }
  // the sun, where the roof has glass in it: one sees it by what is in the air
  shafts() {
    const g = [...this.glass.values()]; if (g.length < 8) return; const X = new Set(g.map((q) => q[0])), Z = new Set(g.map((q) => q[2])), a = X.size <= Z.size ? 0 : 2, o = 2 - a, rows = new Map(); for (const q of g) { const r = rows.get(q[a]) || []; r.push(q); rows.set(q[a], r); } const L = [], r = seeded(31);
    for (const [k, q] of rows) { q.sort((s, t) => s[o] - t[o]); let p = q[0][o] + 1 + r() * 2; const e = q[q.length - 1][o]; while (p < e - 2 && L.length < 40) { const w = 1.0 + r() * 2.2, y = q[0][1] + 1.6, m = (t) => (a === 0 ? [k + 0.5, y, t] : [t, y, k + 0.5]); L.push([m(p), m(Math.min(e + 1, p + w)), 0.5 + r() * 0.5]); p += w + 1.2 + r() * 3.4; } }
    if (L.length) { this.sun = FX.shafts(L, this.v.y0 - 1); this.v.group.add(this.sun); }
  }

  // ---- how much falls where: every lamp's part of it, on what is highest there
  map() {
    const w = this.w * RES, d = this.d * RES, up = this.up, lo = this.lo, top = this.top; up.fill(0); lo.fill(0); this.dirty = false;
    for (const l of this.lamps) {
      const k = l.k; this.drawn[l.i] = k; if (k < 0.015) continue; const R = l.r * (l.hi ? 1.25 : 1.5), H = Math.max(2, l.y - l.f), ly = l.y - this.y0; const i0 = Math.max(0, Math.floor((l.x - R - this.x0) * RES)), i1 = Math.min(w - 1, Math.ceil((l.x + R - this.x0) * RES)), j0 = Math.max(0, Math.floor((l.z - R - this.z0) * RES)), j1 = Math.min(d - 1, Math.ceil((l.z + R - this.z0) * RES));
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
        const t = top[(j >> 1) * this.w + (i >> 1)], x = this.x0 + (i + 0.5) / RES - l.x, z = this.z0 + (j + 0.5) / RES - l.z, r = Math.sqrt(x * x + z * z), n = j * w + i;
        if (l.hi) { const dr = ly - t; if (dr < 0.4) continue; const q = r / (l.r * Math.max(0.16, dr / H)); if (q < 1.25) up[n] += k * (1 - step01(0.6, 1.25, q)) * (1.22 - 0.42 * Math.min(1, q * q)) * clamp(Math.pow(H / dr, 0.5), 0.8, 1.5); }
        else { const q = k * 0.95 / (1 + r * r * 0.22) * (1 - step01(0.7, 1, r / R)); if (t > ly - 0.4) lo[n] += q; else up[n] += q; }
      }
    }
    const D = this.data, W = this.w; for (let j = 0, n = 0; j < d; j++) for (let i = 0; i < w; i++, n++) { const c = (j >> 1) * W + (i >> 1), q = n * 4; D[q] = Math.min(255, up[n] * 128); D[q + 1] = clamp(top[c] / TALL) * 255; D[q + 2] = this.in[c] * 255; D[q + 3] = Math.min(255, lo[n] * 128); }
    this.tex.needsUpdate = true; this.dust = 0;
  }
  at(x, y, z) { const i = Math.floor((x - this.x0) * RES), j = Math.floor((z - this.z0) * RES); if (i < 0 || j < 0 || i >= this.w * RES || j >= this.d * RES || !this.on) return 0; const n = j * this.w * RES + i, t = this.top[(j >> 1) * this.w + (i >> 1)]; return y - this.y0 > t - 0.6 ? this.up[n] : this.lo[n]; }
  has(x, z) { const i = Math.floor(x) - this.x0, j = Math.floor(z) - this.z0; return this.on && i >= 0 && j >= 0 && i < this.w && j < this.d && this.in[j * this.w + i] === 1; }
  left(b) { return b * (0.07 + 0.55 * b); }

  update(dt, near) {
    this.t += dt; const v = this.v, g = v.game, S = g.world && g.world.materials && g.world.materials.shared; if (!near) { if (this.lit) { this.lit.uHallK.value.x = 0; this.lit = null; } return; }
    if (this.scan(this.ready ? 24 : 260) && !this.ready) this.hang(); if (!this.on || !S || !S.uHallK) return;
    // stopped, and started again
    const run = v.run ? 1 : 0; if (run !== this.was) { this.was = run; this.off = 0; } else this.off += dt; const red = !run && this.off > 0.6 + this.lamps.length * 0.13; const C = red ? RED : WARM; this.col.setRGB(...C); { const e = 1 - Math.exp(-dt * 4), u = HOT.uLampC.value, w = red ? [1.25, 0.34, 0.24] : [1, 1, 1]; u.setRGB(u.r + (w[0] - u.r) * e, u.g + (w[1] - u.g) * e, u.b + (w[2] - u.b) * e); } const a = g.audio, cam = v.cam;
    for (const l of this.lamps) {
      const mine = 0.25 + l.turn * (run ? 0.1 : 0.13); let w = 1; if (l.st === 0) w = 0; else if (l.st === 2) { const n = rnd(Math.floor(this.t * 13) + l.i * 57), long = rnd(Math.floor(this.t / 5.3 + l.i * 0.37) + l.i * 19); w = long > 0.78 ? (n > 0.93 ? 0.4 : 0.03) : n > 0.12 ? 0.62 + 0.2 * n : 0.1; } else w = 0.96 + 0.04 * Math.sin(this.t * 7.3 + l.i);
      if (!run) w = this.off < mine ? w : red && l.turn % 3 === 0 && l.st ? 0.5 + 0.45 * Math.max(0, Math.sin(this.t * 2.4)) : 0; else if (this.off < 6) { const q = this.off - mine; w = q < 0 ? 0 : q < 0.1 ? w * 0.7 : q < 0.24 ? 0.05 : q < 0.32 ? w * 0.9 : q < 0.42 ? 0.2 : w; }
      const was = l.k; l.k += (w - l.k) * (1 - Math.exp(-dt * (w < l.k ? 26 : 34))); if (Math.abs(l.k - w) < 0.004) l.k = w; this.k[l.i] = l.k; 
      // (a clack for each, and whoever is under it starts: the dark goes through the hall from one to the next, and so does that)
      if (cam && this.off < 8 && (!run && !red && was > 0.3 && l.k <= 0.3 || run && l.st === 1 && was < 0.45 && l.k >= 0.45 && this.off > mine + 0.3)) { play(a, 'clamp', 0.5 / (1 + 0.12 * Math.hypot(l.x - cam.x, l.y - cam.y, l.z - cam.z))); v.loud([l.x, l.f, l.z], run ? 0.3 : 0.5, null); }
      if (Math.abs(l.k - this.drawn[l.i]) > 0.045) this.dirty = true;
    }
    this.dust += dt; if (this.dirty && this.dust > 0.06) this.map();
    S.uHallMap.value = this.tex; S.uHallBox.value.set(this.x0, this.z0, 1 / this.w, 1 / this.d); this.in_ = Math.min(1, (this.in_ || 0) + dt * 0.8); S.uHallK.value.set(this.in_ * clamp((24 - v.far) / 7), this.y0, TALL, 0);      // (seen from the street through its windows it is as light as the building says; coming nearer one sees how dark it is)
    S.uHallC.value.copy(this.col); this.lit = S;
    if (this.sun) { const s = V.copy(S.uSunDir.value), day = clamp(S.uDaylight ? S.uDaylight.value : 1), k = clamp((s.y - 0.04) * 3); this.sun.set(s, S.uSunColor.value, (0.05 + 0.95 * day) * k * 0.3); }
    if (v.far > 2 && v.far > 6) { this.beam.visible = this.glare.visible = false; } else this.beam.visible = this.glare.visible = true;
    // they hang: what shakes the hall shakes them, and the ladle going by.  A head turns to whoever walks under it
    const R = this.R; for (const l of this.lamps) {
      R.lit('b' + l.i, clamp(l.k * 1.05), true); if (!l.hi) continue; const q = l.sw, n = R.n['h' + l.i]; const push = v.shake * 1.6; q[2] += (-7.2 * q[0] - 0.5 * q[2] + (Math.random() - 0.5) * push + Math.sin(this.t * 0.7 + l.i) * 0.02) * Math.min(dt, 0.05); q[3] += (-7.2 * q[1] - 0.5 * q[3] + (Math.random() - 0.5) * push + Math.cos(this.t * 0.6 + l.i * 2) * 0.02) * Math.min(dt, 0.05); q[0] = clamp(q[0] + q[2] * Math.min(dt, 0.05), -0.12, 0.12); q[1] = clamp(q[1] + q[3] * Math.min(dt, 0.05), -0.12, 0.12); n.rotation.set(q[0], 0, q[1]);
      if (l.head && cam) { const dx = cam.x - l.x, dz = cam.z - l.z, d = Math.hypot(dx, dz), see = d < 15 && l.k > 0.2; let y = see ? Math.atan2(-dx, -dz) : Math.sin(this.t * 0.17 + l.i * 1.7) * 1.4, x = see ? -clamp(Math.atan2(l.y - cam.y, d), -0.4, 1.25) : -0.75; const h = l.head.rotation, e = 1 - Math.exp(-dt * (see ? 2.6 : 0.8)); h.order = 'YXZ'; h.y += Math.atan2(Math.sin(y - h.y), Math.cos(y - h.y)) * e; h.x += (x - h.x) * e; }
    }
    R.step(dt); R.sync();
  }
  dispose() { if (this.lit) this.lit.uHallK.value.x = 0; this.lit = null; if (this.R) this.R.dispose(); for (const q of [this.beam, this.glare, this.sun]) if (q) { if (q.parent) q.parent.remove(q); q.free(); } this.tex.dispose(); }
}
