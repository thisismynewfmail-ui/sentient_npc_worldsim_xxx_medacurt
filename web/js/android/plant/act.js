// A body in here, as something that has weight and somebody in it.  What it is trying to do is mimes.js's; this is how far it gets.
//
// Every joint is a motor and a hinge at once: the motor pulls it to where it is wanted (stiff and in steps in a Basic, slow and heavy in a labor robot), the
// hinge lets it fall to where it would hang.  tone says how much of either: 1 held, 0 dead weight - whose arms swing after it, and go on swinging when the
// trolley has stopped.  It hangs from the ring in its neck with its middle under the hook, so whoever draws their knees up tips back, and whoever kicks turns.
//
//   Act(m, dice)   .step(dt, mode, st)   one frame of somebody: chooses what to do, moves the joints, writes them on the model
//        mode      hang  lie  heap (thrown down somewhere)  fall  held (its limbs are the machine's business: st.ctl(P, t) says where they are)
//        st        on, fear, near 0..1 (how close the next machine is), cam, next, prev: [x, y, z] of who is watching, what is ahead, who is behind;  still: the works has
//                  stopped;  yaw, pitch, roll of the body;  ax, az: how what carries it speeds up;  expr, talk: what the server says;  ctl
//        .face .talk .look .up .tw     what the face, the voice, the eyes do; how far it has pulled itself up; how far it has turned on the hook
//        .startle(p, k)                something loud, there
//   ik(m, side, target, k, pole)       a hand (or, 'l' 'r', a foot) to a point of the world, as far as it goes: by whom it is held
import * as THREE from 'three';
import { ACTS, IS, GENERAL, LYING, BUILD, own, fresh, clear, kit } from '../mimes.js';
const { ss, cl, mix } = kit, abs = Math.abs, sin = Math.sin, cos = Math.cos, wrap = (a) => Math.atan2(sin(a), cos(a));

// thirty-six of them: two arms of eight, two legs of four, hips, spine, chest, neck
const N = 36, AT = { L: 0, R: 8, l: 16, r: 20, h: 24, s: 27, c: 30, n: 33 }, KIN = new Array(N), LO = new Float32Array(N), HI = new Float32Array(N);
//      [how stiff beside its class, how fast it swings loose, how soon that dies, least, most]
const set = (i, ...v) => { KIN[i] = v; LO[i] = v[3]; HI[i] = v[4]; };
for (const o of [0, 8]) { set(o, 1, 5.2, 1.5, -1.3, 3.35); set(o + 1, 1, 7, 3, -1.4, 1.5); set(o + 2, 1, 5.0, 1.6, -0.14, 2.3); set(o + 3, 1.05, 6.4, 1.7, 0, 2.5); set(o + 4, 1.5, 9, 9, 0, 1.7); set(o + 5, 1.3, 8, 2.4, -1.3, 1.4); set(o + 6, 1.3, 9, 5, -1.7, 1.7); set(o + 7, 1.3, 9, 3, -0.7, 0.7); }
for (const o of [16, 20]) { set(o, 0.86, 4.5, 1.2, -0.95, 2.45); set(o + 1, 0.9, 4.8, 1.6, -0.12, 0.75); set(o + 2, 0.95, 5.3, 1.3, 0, 2.55); set(o + 3, 1.2, 8, 4, -1.05, 0.6); }
for (const o of [24, 27, 30]) { set(o, 0.72, 7, 4, -0.7, 0.75); set(o + 1, 0.75, 6, 3, -0.7, 0.7); set(o + 2, 0.75, 7, 4, -0.35, 0.35); }
set(33, 0.95, 4.6, 1.7, -0.75, 0.9); set(34, 1.0, 5, 2.4, -1.35, 1.35); set(35, 0.95, 5, 2, -0.55, 0.55);

// what one needs to have, to do it.  (Everything else: at least one arm.)
const BARE = new Set(['nofloor', 'leanout', 'listen', 'playdead', 'giggle', 'lookaway', 'lamps', 'limp', 'still', 'look', 'stare', 'nod', 'thrash', 'loop', 'hope', 'lie', 'roll', 'kick', 'pedal', 'toes', 'curl', 'heels', 'curlup', 'moonwalk', 'skate', 'swingup', 'brace', 'situp']), LEGGED = new Set(['nofloor', 'drawup', 'kick', 'pedal', 'toes', 'curl', 'heels', 'moonwalk', 'skate', 'ballet', 'tuck', 'swingup', 'curlup']), BOTH = new Set(['clutch', 'unscrew', 'pump', 'callover', 'crawl', 'wide', 'pull', 'climb', 'cover', 'ears', 'wring', 'pray', 'hug', 'bars', 'haul', 'bend', 'swim', 'shield2']);
const LONG = { listen: [2.2, 4.6], holdhand: [4, 10], pump: [5, 11], crawl: [4, 9], plead: [4.2, 9], playdead: [5, 11], tidy: [6, 6.4], clutch: [3, 8], still: [3, 8], limp: [3, 9], lie: [3, 9], loop: [3, 7], thrash: [1.6, 3], startle: [0.6, 1.2], situp: [4, 4.6], kick: [1.6, 4], climb: [4.4, 9], pull: [3.4, 7] };
const V1 = new THREE.Vector3(), V2 = new THREE.Vector3(), V3 = new THREE.Vector3(), M1 = new THREE.Matrix4(), M2 = new THREE.Matrix4(), Q1 = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), DOWN = new THREE.Vector3(0, -1, 0);

export class Act {
  constructor(m, dice) {
    this.m = m; this.r = dice; const h = m.looks && m.looks.head, b = m.looks && m.looks.body; this.cls = h ? h.c : 'basic'; this.key = h ? h.key : ''; this.own = own(this.cls, h ? h.key : ''); this.bcls = b ? b.c : this.cls; this.build = BUILD[this.bcls] || BUILD.basic; this.bown = b && (b.c === 'tracked' || b.c === 'errand') ? own(b.c, b.key) : this.own; this.chassis = !!(m.P && m.P.torso && m.P.torso.tracked); this.sweeps = !!b && (b.key === 'sweeper' || b.key === 'scrubber');
    this.P = fresh(); this.T = new Float32Array(N); this.X = new Float32Array(N); this.V = new Float32Array(N); this.Hd = new Float32Array(N); this.t = dice() * 30; this.a = { k: '', t: 0, len: 0, q: null, sp: 1 }; this.up = this.upv = 0; this.tw = (dice() - 0.5) * 0.3; this.twv = 0; this.roll = 0; this.face = null; this.talk = 0; this.look = null; this.gz = { k: null, t: 0 }; this.boo = null; this.jt = 0; this.hx = this.hz = 0; this.run = { v: 0, t: 0, i: 0 }; this.first = true; this.fear = 0.5; this.mood = 0.85 + dice() * 0.3;
  }
  // somebody whose model has been made anew (they have a coat less): they go on with what they were doing
  take(o) { for (const k of ['X', 'V', 'Hd']) this[k].set(o[k]); for (const k of ['a', 't', 'up', 'upv', 'tw', 'twv', 'roll', 'fear', 'run', 'mood', 'gz', 'mode', 'was', 'heard', 'stood', 'sb']) this[k] = o[k]; this.first = o.first; return this; }
  arm(s) { return !!this.m.arm[s > 0 ? 'R' : 'L']; }
  leg(s) { return !!this.m.legs[s > 0 ? 'R' : 'L']; }
  can(k) { const two = this.arm(1) && this.arm(-1), one = this.arm(1) || this.arm(-1), legs = this.leg(1) || this.leg(-1); if (LEGGED.has(k) && !legs) return false; if (BOTH.has(k)) return two; return BARE.has(k) || one; }

  // ---- what now?
  choose(mode, st) {
    const lying = mode === 'lie', W = [], base = (lying ? LYING : GENERAL)[this.cls] || GENERAL.basic, g = this.own.g, near = st.near || 0, seen = st.camd !== undefined && st.camd < 8 ? 1 - st.camd / 10 : 0, alone = !st.next, heard = this.heard > 0 ? 1 : 0; let sum = 0;
    const add = (k, w) => { if (!(w > 0.01) || !this.can(k) || k === this.a.k && this.r() < 0.75) return; if ((k === 'tap' || k === 'slap' || k === 'whisper') && alone) return; if (k === 'back' && !st.prev) return; W.push([k, w]); sum += w; };
    // (where it hangs: how fast it rises, or sinks; round what bend; how hot it is there; whether there is a floor; who is within reach; whether the ceiling is talking)
    const rise = abs(st.rise || 0), hot = st.hot || 0, over = st.over ? 1 : 0, voice = st.voice || 0, close = st.close ? 1 : 0;
    const f = { clutch: 0.35 + 3.2 * rise, nofloor: 0.4 + 1.6 * rise + 1.1 * over, leanout: 0.15 + 3.6 * (st.turn || 0), drawup: 0.15 + 4.5 * hot, shadeface: 0.2 + 4 * hot, listen: 0.4 + 7 * voice, bargain: (alone ? 0.25 : 0.5) + 2.4 * near + 0.6 * seen, callover: 0.5 + 1.4 * over, holdhand: close ? 2.2 : 0.3, tidy: 1 - 0.7 * near, playdead: 0.7 + near + 1.2 * seen, giggle: 0.6 + 0.7 * st.fear, unscrew: 0.7 + 1.5 * near, pump: 0.9, lookaway: 0.3 + 2.6 * near, plead: 0.35 + 2.8 * seen, crawl: 0.8 + 1.8 * near, wide: 0.4 + 2.6 * near, knock: 1 - 0.6 * near, lamps: 1.1 - near,
      stare: 1 + 2.4 * near + heard, brace: 0.25 + 3.4 * near, thrash: (0.3 + 1.6 * near) * (0.4 + st.fear), hook: 1 + 1.2 * near, pull: 1 + 1.2 * near, kick: 1 + near, still: 1 - 0.7 * near, look: 1 - 0.4 * near + heard, loop: 1 - 0.3 * near, toes: 1 - 0.7 * near, wave: 0.25 + 3.4 * seen, reach: 0.3 + 3.0 * seen + near * 0.6, ears: 0.5 + 2.6 * heard, cover: 0.8 + 1.2 * heard + near, limp: 1 - 0.5 * near - 0.4 * seen, back: 0.8, grab: 0.4 + 2.4 * seen };
    if (st.still) Object.assign(f, { thrash: 0.1, brace: 0.05, stare: 0.4, limp: 0.4, hook: 2.4, pull: 2.2, look: 2, reach: 1 + 3 * seen, wave: 0.8 + 4 * seen, climb: 2.4, callover: 2.6, holdhand: close ? 3 : 0.3, unscrew: 2.2, pump: 2.4, plead: 1 + 3 * seen, clutch: 0.2, leanout: 0, bargain: 0.2, giggle: 1.4 });
    if (close) { const p = st.pos, d = (q) => (q ? Math.hypot(q[0] - p[0], q[2] - p[2]) : 99), q = d(st.next) < d(st.prev) ? st.next : st.prev; this.nb = q ? wrap(Math.atan2(-(q[0] - p[0]), -(q[2] - p[2])) - st.yaw - this.tw) : undefined; } else this.nb = undefined;
    for (const k in base) add(k, base[k] * (g[k] ?? 1) * (f[k] ?? 1)); for (const k in g) if (!(k in base) && (lying ? IS.lain.has(k) : !IS.lain.has(k))) add(k, g[k] * 0.55 * (f[k] ?? 1)); if (st.still && !lying) { add('hope', 3); add('whisper', 1.4); }
    // (what it was made for: until it can see what is ahead)
    const jobs = this.own.m; if (jobs.length && !this.chassis) { const w = sum * (st.still ? 0.25 : mix(lying ? 0.7 : 1.15, 0.12, ss(near * 1.2))) * (st.fear > 0.95 ? 0.5 : 1); jobs.forEach((k, i) => add(k, w * (i ? 0.38 : 0.62))); } else if (this.chassis) this.bown.m.forEach((k, i) => add(k, sum * (i ? 0.35 : 0.6)));
    let x = this.r() * W.reduce((a, q) => a + q[1], 0), k = lying ? 'lie' : 'still'; for (const q of W) { x -= q[1]; if (x <= 0) { k = q[0]; break; } } this.begin(k);
  }
  begin(k, len) { const L = LONG[k] || (IS.job.has(k) ? [4.5, 11] : [2.2, 5.6]), r = this.r, s = r() < 0.62 ? 1 : -1, side = this.arm(s) || !this.arm(-s) ? s : -s; this.a = { k, t: 0, len: len || L[0] + r() * (L[1] - L[0]), q: { s: side, r: [r(), r(), r(), r()], T: this.t, k: this.fear, b: this.nb }, sp: this.build.quick * this.own.q * (0.9 + r() * 0.22) * this.mood }; }
  // the ceiling is going to say something: in so many seconds it has taken that in, and stops whatever it is at
  hear(t) { this.hr = t; }
  startle(p, k) { if (!this.boo || this.boo.k < k) this.boo = { p, k, t: 0.06 + this.r() * 0.2 }; }
  kick(k) { const V = this.V; for (let i = 0; i < 24; i++) V[i] += (this.r() - 0.5) * k * (i < 16 ? 11 : 9) * (i % 8 < 4 ? 1 : 0.6); V[33] += (this.r() - 0.4) * k * 7; V[34] += (this.r() - 0.5) * k * 6; V[30] += (this.r() - 0.5) * k * 2.4; this.twv += (this.r() - 0.5) * k * 2.2; }

  // ---- one frame
  step(dt, mode, st) {
    const { P, T, X, V, m, build: B } = this, on = st.on, hung = mode === 'hang' || mode === 'held', lying = mode === 'lie' || mode === 'heap'; this.t += dt; this.fear += ((on ? st.fear : 0) - this.fear) * Math.min(1, dt * 2); this.heard = Math.max(0, (this.heard || 0) - dt);
    // something loud: it jumps, looks, and thinks again
    const b = this.boo; if (b && (b.t -= dt) <= 0) { this.boo = null; if (on) { const n = b.k * (this.cls === 'nandroid' ? 1.5 : this.cls === 'labor' ? 0.5 : this.cls === 'basic' ? 0.6 : 1); this.kick(n * 0.55); for (const o of [0, 8]) { V[o] += n * 5.5; V[o + 2] += n * 2.6; V[o + 3] += n * 5; } this.gz = { k: 'boo', t: 0.7 + this.r() * 1.1, p: b.p }; this.heard = 4; this.fr = Math.min(1, n); if (this.r() < 0.4 * n) this.a.len = Math.min(this.a.len, this.a.t + 0.2); } }
    this.fr = Math.max(0, (this.fr || 0) - dt * 0.9); if (this.hr > 0 && (this.hr -= dt) <= 0 && on && hung && !st.ctl) this.begin('listen');
    // what it is doing
    const A = this.a; if (mode !== this.mode) { const was = this.mode; this.mode = mode; if (was !== undefined && (lying || was === 'lie' || was === 'heap')) A.len = 0; } if (A.t >= A.len || !A.k || on !== this.was) { this.was = on; if (!on) this.begin('limp', 1e9); else this.choose(lying ? 'lie' : 'hang', st); }
    const a = this.a; a.t += dt; clear(P); if (a.q) { a.q.T = this.t; a.q.k = this.fear; } if (ACTS[a.k]) ACTS[a.k](P, a.t * a.sp, a.q); if (!on) { P.tone = 0; P.e = ['neutral', 0]; P.talk = 0; P.look = null; }
    let tone = P.tone * (st.weak ?? 1); this.bear(hung, a.k); if (st.ctl) { const q = st.ctl(P, this.t); if (typeof q === 'number') tone = Math.max(tone, q); }
    // where it looks
    this.eyes(dt, st, hung); const L = this.look; if (L && on) { const f = st.pos, yaw = st.yaw + this.tw + X[25] + X[28] + X[31], dx = L[0] - f[0], dy = L[1] - f[1], dz = L[2] - f[2], ya = wrap(Math.atan2(-dx, -dz) - yaw), d = Math.hypot(dx, dz); if (lying) { P.n[1] = cl(ya, -1, 1); P.n[0] = cl(P.n[0] * 0.5 + 0.3, 0, 0.8); } else { P.n[1] = cl(ya, -1.25, 1.25); if (abs(ya) > 1.3) P.c[1] += cl(ya * 0.25, -0.5, 0.5); P.n[0] = cl(-Math.atan2(dy, Math.max(0.2, d)) + (st.pitch || 0) - (X[24] + X[27] + X[30]), -0.7, 0.85); } P.n[2] *= 0.6; }
    // the targets, one after another
    let i = 0; for (const k of ['L', 'R', 'l', 'r', 'h', 's', 'c', 'n']) { const q = P[k]; for (let j = 0; j < q.length; j++) T[i++] = q[j]; }
    if (B.step && on && !st.ctl) { const s = B.step, H = this.Hd; for (let j = 0; j < N; j++) { if (j % 8 > 3 && j < 16) continue; if (abs(T[j] - H[j]) > s * 0.62) H[j] = Math.round(T[j] / s) * s; T[j] = H[j]; } }
    // where it would hang by itself
    const bp = lying ? 0 : st.pitch || 0, br = lying ? 0 : st.roll || 0, bow = X[24] + X[27] + X[30], lean = X[26] + X[29] + X[32], ax = hung ? st.ax || 0 : 0, az = hung ? st.az || 0 : 0; if (this.first) { this.first = false; if (this.stood) { this.read(X); V.fill(0); this.stood = 0; } else for (let j = 0; j < N; j++) X[j] = T[j] * tone; }
    const rest = (j) => { if (lying) return j === 33 ? 0.06 : j === 34 ? 0.3 : j < 16 && j % 8 === 2 ? 0.2 : j < 16 && j % 8 === 3 ? 0.22 : j === 18 || j === 22 ? 0.12 : 0; if (j < 16) { const q = j % 8; return q === 0 ? bow - bp : q === 2 ? 0.07 + (j < 8 ? lean + br : -lean - br) : q === 3 ? 0.14 : q === 4 ? 0.4 : 0; } if (j < 24) { const q = (j - 16) % 4; return q === 0 ? X[24] - bp - 0.03 : q === 1 ? 0.03 + (j < 20 ? X[26] + br : -X[26] - br) : q === 2 ? 0.1 + cl(X[j - 2] + bp - X[24], 0, 1.4) : -0.55; } return j === 33 ? 0.52 + bow * 0.3 : j === 30 ? 0.08 : 0; };
    const n = Math.max(1, Math.ceil(dt / 0.021)), h = dt / n, w0 = B.w, z0 = B.z; for (let j = 0; j < N; j++) {
      const K = KIN[j], w = w0 * K[0], wa = w * w * tone * (0.25 + 0.75 * tone), ca = 2 * z0 * w * tone, wp = K[1] * K[1] * (1 - tone * 0.88), cp = K[2] * (1 - tone * 0.6), g = rest(j), push = j < 16 ? (j % 8 === 0 ? -ax * 1.3 : j % 8 === 2 ? (j < 8 ? az : -az) * 1.1 : 0) : j < 24 ? ((j - 16) % 4 === 0 ? -ax * 1.1 : (j - 16) % 4 === 1 ? (j < 20 ? az : -az) * 0.9 : 0) : 0, F = push * (1 - tone * 0.75), lo = LO[j], hi = HI[j]; let x = X[j], v = V[j];
      for (let q = 0; q < n; q++) { v += (wa * (T[j] - x) + wp * (g - x) - (ca + cp) * v + F) * h; v = cl(v, -26, 26); x += v * h; if (x < lo) { x = lo; v *= -0.25; } else if (x > hi) { x = hi; v *= -0.25; } } X[j] = Number.isFinite(x) ? x : 0; V[j] = Number.isFinite(v) ? v : 0;
    }
    // up the hook, and round on it
    this.upv += ((P.up * tone - this.up) * 90 - this.upv * 13) * Math.min(dt, 0.04); this.up = cl(this.up + this.upv * Math.min(dt, 0.04), -0.02, 0.4); const lv = V[16] - V[20], hd = Math.min(dt, 0.04); if (hung) { this.twv += (-2.4 * wrap(this.tw) - 0.75 * this.twv + lv * 0.13 + (V[25] + V[31]) * -0.35 + (P.spin ? (P.spin - this.twv) * 6 : 0)) * hd; this.tw += this.twv * hd; if (!P.spin) this.tw = wrap(this.tw); } else { this.tw += -this.tw * Math.min(1, dt * 4); this.twv = 0; } this.roll += ((lying ? P.roll : 0) - this.roll) * Math.min(1, dt * 2.6);
    this.face = this.fr > 0.25 && on ? ['gasp', this.fr] : P.e; this.talk = P.talk; this.write(dt, st, tone);
  }
  // how each class carries itself, under whatever it is doing
  bear(hung, k) { const c = this.bcls, P = this.P; if (!hung) return; const f = c === 'labor' || c === 'basic' ? -0.12 : -0.5; for (const q of [P.l, P.r]) { if (q[3] === 0) q[3] = f; if (c === 'nandroid') q[1] -= 0.035; else if (c === 'labor') q[1] += 0.06; else if (c === 'fembot' && k !== 'still') q[2] += 0.05; } if (c === 'fembot') { P.r[2] += 0.1; P.h[2] += 0.05; P.s[2] -= 0.04; } else if (c === 'labor') { P.L[2] += 0.09; P.R[2] += 0.09; } }
  // ---- what it looks at: what it is doing asks for something, or its eyes go where anybody's would
  eyes(dt, st, hung) {
    const w = this.P.look, G = this.gz; G.t -= dt; let k = w; if (G.k === 'boo' && G.t > 0) { this.look = G.p; return; } if (st.look) { this.look = st.look; return; }
    if (!w) { if (G.t <= 0) { const L = [['none', 1.1], ['next', st.next ? 1.2 + 3 * (st.near || 0) : 0], ['cam', st.cam && st.camd < 10 ? 2.6 : 0], ['back', st.prev ? 0.4 : 0], ['down', hung ? 0.5 : 0]]; let x = this.r() * L.reduce((a, q) => a + q[1], 0); G.k = 'none'; for (const [n, v] of L) { x -= v; if (x <= 0) { G.k = n; break; } } G.t = (this.cls === 'nandroid' ? 0.5 : this.cls === 'labor' || this.cls === 'basic' ? 1.6 : 0.9) + this.r() * 2.4; } k = G.k; }
    const p = st.pos; this.look = k === 'cam' ? (st.cam && st.camd < 16 ? st.cam : null) : k === 'next' ? st.next || null : k === 'back' ? st.prev || null : k === 'hook' ? [p[0], p[1] + 2, p[2]] : k === 'down' ? [p[0] - sin(st.yaw) * 0.5, p[1] - 2.4, p[2] - cos(st.yaw) * 0.5] : null;
  }

  // ---- onto the model
  write(dt, st, tone) {
    const { X, m } = this, j = m.j, tr = this.build.tremble * this.fear * tone * 0.022, t = this.t, q = (f, k = 1) => sin(t * f) * tr * k;
    if (!this.chassis) { j.hips.position.y = m.B.legLen; j.hips.rotation.set(-X[24], X[25], X[26]); j.spine.rotation.set(-X[27], X[28], X[29]); j.chest.rotation.set(-X[30] + q(31, 0.6), X[31], X[32]); } j.neck.rotation.set(-X[33] * 0.42, X[34] * 0.38, X[35] * 0.4); j.head.rotation.set(-X[33] * 0.58 + q(27), X[34] * 0.62 + q(23), X[35] * 0.6 + sin(t * 0.9) * 0.02 * tone);
    j.shoulderL.rotation.set(X[0] + q(29), -X[1], -X[2]); j.elbowL.rotation.set(X[3] + q(33, 2), 0, 0); j.handL.rotation.set(X[5] + q(37, 3), -X[6], -X[7]); j.fingersL.rotation.z = X[4]; j.shoulderR.rotation.set(X[8] + q(28), X[9], X[10]); j.elbowR.rotation.set(X[11] + q(32, 2), 0, 0); j.handR.rotation.set(X[13] + q(36, 3), X[14], X[15]); j.fingersR.rotation.z = -X[12];
    if (!this.chassis) { j.hipL.rotation.set(X[16] + q(26), 0, -X[17]); j.kneeL.rotation.set(-X[18] + q(30), 0, 0); j.ankleL.rotation.set(X[19], 0, 0); j.hipR.rotation.set(X[20] + q(25), 0, X[21]); j.kneeR.rotation.set(-X[22] + q(31), 0, 0); j.ankleR.rotation.set(X[23], 0, 0); }
    void dt; void st;
  }
  // how its joints are now, whoever set them
  read(X) { const j = this.m.j, L = j.shoulderL.rotation, R = j.shoulderR.rotation, l = j.hipL.rotation, r = j.hipR.rotation; X.set([L.x, -L.y, -L.z, j.elbowL.rotation.x, j.fingersL.rotation.z, j.handL.rotation.x, -j.handL.rotation.y, -j.handL.rotation.z, R.x, R.y, R.z, j.elbowR.rotation.x, -j.fingersR.rotation.z, j.handR.rotation.x, j.handR.rotation.y, j.handR.rotation.z, l.x, -l.z, -j.kneeL.rotation.x, j.ankleL.rotation.x, r.x, r.z, -j.kneeR.rotation.x, j.ankleR.rotation.x, -j.hips.rotation.x, j.hips.rotation.y, j.hips.rotation.z, -j.spine.rotation.x, j.spine.rotation.y, j.spine.rotation.z, -j.chest.rotation.x, j.chest.rotation.y, j.chest.rotation.z, -j.neck.rotation.x - j.head.rotation.x, j.neck.rotation.y + j.head.rotation.y, j.neck.rotation.z + j.head.rotation.z]); return X; }
  // on its feet again (person.js moves it): from how it was held to how it stands, not all at once
  stand(dt) { if (this.mode !== 'stand') { this.mode = 'stand'; this.sb = 0; } this.a.len = 0; this.face = null; this.talk = 0; this.look = null; if (this.sb < 1 && !this.first) { this.sb = Math.min(1, this.sb + dt / 0.7); const Y = this.Y || (this.Y = new Float32Array(N)), hy = this.m.j.hips.position.y; this.read(Y); const k = ss(this.sb); for (let i = 0; i < N; i++) this.T[i] = mix(this.X[i], Y[i], k); const X = this.X; this.X = this.T; this.write(dt, null, 0); this.X = X; this.m.j.hips.position.y = hy; if (this.sb >= 1) { this.first = true; this.stood = 1; } } else { this.first = true; this.stood = 1; } }
  // how a chassis is told to run while it hangs there: [metres a second, what the frame does]
  drive(dt, on, near) { const R = this.run, o = this.bown, r = o.run || [0, 0]; if ((R.t -= dt) <= 0) { R.t = 1.2 + this.r() * 3.2; R.i = this.r() < 0.55 ? 0 : 1; R.go = this.r() < 0.72 || near > 0.4 ? 1 : 0; R.back = near > 0.45 && this.r() < 0.7 ? -1 : 1; } const f = on ? 1 : 0, want = r[R.i] * (R.go ? 1 : 0) * R.back * (1 + near * 0.8) * f; R.v += (want - R.v) * Math.min(1, dt * 3.2); return { v: R.v, act: on && R.go && o.act ? o.act[R.i] : 'idle', tool: on && R.go ? o.tool || 0 : 0 }; }
  // where its middle is, from under the ring, in metres: ahead, and to its left
  middle(out) {
    const { X, m } = this, s = m.s, B = m.B; if (this.chassis) { out[0] = 0; out[1] = 0; return out; } const a = X[16], b = X[20], ka = a - X[18], kb = b - X[22], A = B.thighLen, S = B.shinLen, U = B.upperArm, F = B.lowerArm; let f = 0, l = 0;
    if (m.legs.L) { f += 0.17 * (A * 0.78 * sin(a) + S * 0.24 * sin(ka)); l += 0.13 * sin(X[17]) * (A + S) * 0.5; } if (m.legs.R) { f += 0.17 * (A * 0.78 * sin(b) + S * 0.24 * sin(kb)); l -= 0.13 * sin(X[21]) * (A + S) * 0.5; } if (m.arm.L) { f += 0.055 * (U * 0.8 * sin(X[0]) + F * 0.3 * sin(X[0] + X[3])); l += 0.05 * sin(X[2]) * U; } if (m.arm.R) { f += 0.055 * (U * 0.8 * sin(X[8]) + F * 0.3 * sin(X[8] + X[11])); l -= 0.05 * sin(X[10]) * U; } f -= (X[24] * 0.6 + X[27] * 0.35) * B.torsoH * 0.5; out[0] = f * s + 0.07; out[1] = l * s; return out;
  }
}

// where the ring in its neck is, in the frame of the group it is drawn in (after its joints are set)
export function nape(m, out) { const j = m.j; out.set(0, 0.35, 1.5); let o = j.chest; out.add(j.neck.position); while (o && o !== m.group) { o.updateMatrix(); out.applyMatrix4(o.matrix); o = o.parent; } m.group.updateMatrix(); return out.applyMatrix4(m.group.matrix); }

// ------------------------------------------------------------------------------------------------- held by the hand, or by the foot
// which: 'L' 'R' a wrist, 'l' 'r' an ankle;  p: a point of the world;  k: how far toward it (0..1);  pole: the way its elbow (or its knee) goes, in the body's frame;  twist: about its own length.  -> how far it is short of it
export function ik(m, which, p, k = 1, pole = null, twist = 0) {
  const arm = which === 'L' || which === 'R', X = which.toUpperCase(), j = m.j, a = j[(arm ? 'shoulder' : 'hip') + X], b = j[(arm ? 'elbow' : 'knee') + X]; if (!a || !b) return 0; const U = -b.position.y, F = arm ? (m.arm[X] ? m.arm[X].L : m.B.lowerArm * 0.7) : m.B.shinLen; a.parent.updateWorldMatrix(true, false); V1.copy(p).applyMatrix4(M1.copy(a.parent.matrixWorld).invert()).sub(a.position); const D = V1.length(), d = cl(D, abs(U - F) + 0.2, U + F - 0.02), bend = Math.PI - Math.acos(cl((U * U + F * F - d * d) / (2 * U * F), -1, 1));
  // (its wrist, with only the elbow bent; then all of it turned to where that ought to be, and round, till the elbow is the way it wants to go)
  V2.set(0, -U - F * cos(bend), (arm ? -1 : 1) * F * sin(bend)).normalize(); V1.divideScalar(D || 1); Q1.setFromUnitVectors(V2, V1); V2.set(0, -1, 0).applyQuaternion(Q1); V3.set(...(pole || (arm ? [X === 'L' ? -0.5 : 0.5, -0.6, 0.6] : [0, 0.2, -1]))); V2.addScaledVector(V1, -V2.dot(V1)); V3.addScaledVector(V1, -V3.dot(V1)); if (V2.lengthSq() > 1e-5 && V3.lengthSq() > 1e-5 && bend > 0.02) { V2.normalize(); V3.normalize(); const c = cl(V2.dot(V3), -1, 1), s = V2.cross(V3).dot(V1); Q1.premultiply(Q2.setFromAxisAngle(V1, Math.atan2(s, c))); } if (twist) Q1.multiply(Q2.setFromAxisAngle(DOWN, twist));
  a.quaternion.slerp(Q1, k); b.rotation.set(mix(b.rotation.x, (arm ? 1 : -1) * bend, k), 0, 0); return Math.max(0, D - (U + F)) * m.s;
}
// where a joint of somebody is, in the world
export function joint(m, name, out, off) { const o = m.j[name]; o.updateWorldMatrix(true, false); return (off ? out.set(...off) : out.set(0, 0, 0)).applyMatrix4(o.matrixWorld); }
void M2;
