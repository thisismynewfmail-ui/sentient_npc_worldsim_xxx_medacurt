// A body with a current through it, held in a Display Stand (sentient/sim/voltage.py is the current, current.js draws it): what
// the muscles do, laid over the pose the cuffs hold them in (display_pose.js) after everything that is smoothed there - nothing
// here is slowed down, it hits them within a few hundredths of a second.
//
//   dread     they hear the field charge, or know the beat of it by now: the shoulders up, the arms pulled in, the face turned
//             aside, the toes curled under, the breath held
//   lock      every muscle on the way of it at once, and the strong ones win: the back arched, the head thrown back, the elbows
//             drawn in, the legs driven straight and the toes pointed, the whole of them twisted toward the cuff it comes in at and
//             lifted a hand's breadth - and all of it shaking, surging, as long as it runs
//   jerks     it lets go of them in blows, each weaker and later than the one before, never on both sides alike
//   after     hanging from the wrists, the chin on the chest, the chest heaving; shivers, a limb that twitches by itself; the
//             head comes up slowly, if it does
//   between   two of them they plead with whoever stands there, shaking their head, heave at the cuffs, throw their head back and
//             scream for help, rock and mutter, tear at it like an animal - or only hang there, and sob (MANNER)
//   a fit     rigid for some seconds, the eyes rolled up; then beaten by it, faster and then slower, and limp
//   the heart stopped: nothing moves at all, until the field shocks it back - and the first breath
//
// No drawing in here and nothing of the scene: the joints are plain numbers, so a test can run it (tests/test_weapon_client.py).
// What of it can be heard is left in `said` for current.js: a breath in, a breath out, a jerk, the teeth.

const TAU = Math.PI * 2;
const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (x) => { const t = clamp(x); return t * t * (3 - 2 * t); };
const NONE = Object.freeze({});
// the pose envelope of the stand holds here too (display_pose.js): the thighs no further forward, or back, than that
const THIGH = [-0.36, 0.86];

// small repeatable random numbers: a jolt looks the same to everybody who sees it
function rng(a) {
  a >>>= 0;
  return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
// a muscle's jerk: there at once, gone slower
const blow = (x, fall = 0.09) => (x <= 0 ? 0 : x < 0.03 ? x / 0.03 : Math.exp(-(x - 0.03) / fall));
// shaking: fast (the current: 14 to 22 Hz, no two joints alike) and slow (what is left of it: 8 to 11)
const F1 = [14.3, 17.9, 21.1, 15.7, 19.3, 16.6, 22.4, 13.7, 18.4, 20.2, 15.1, 17.2], F2 = [8.2, 9.1, 10.3, 8.7, 9.7, 10.9, 8.4, 9.4, 10.6, 8.9, 9.9, 11.2];
const buzz = (t, i) => (Math.sin(t * TAU * F1[i] + i * 1.7) + 0.6 * Math.sin(t * TAU * F1[(i + 5) % 12] * 1.13 + i)) / 1.6;
const shiver = (t, i) => Math.sin(t * TAU * F2[i] + i * 2.3) * (0.62 + 0.38 * Math.sin(t * 0.9 + i));

// what they do between two of them (ai/shocked.py MODES), over the pose the cuffs hold them in.  lean: toward whoever is there;
// shake, nod: the head [how far, how often a second]; heave: both arms and the back against the cuffs, all their weight in it;
// tear: each limb by itself; call: the head back and out with it; rock; sob: the chest caught by it; hang: how much of them is left
const MANNER = {
  volt_beg: { lean: 0.11, shake: [0.24, 0.6], nod: [0.06, 1.3], heave: [0.3, 0.32], sob: 0.6 },
  volt_bargain: { lean: 0.09, nod: [0.11, 1.15], shake: [0.09, 0.4], heave: [0.16, 0.25], sob: 0.15 },
  volt_rage: { lean: 0.07, shake: [0.15, 1.5], heave: [1, 0.55], tear: 0.35 },
  volt_call: { call: [0.34, 0.4], heave: [0.45, 0.4], shake: [0.1, 0.8], tear: 0.15 },
  volt_pray: { lean: 0.05, rock: [0.07, 0.42], nod: [0.05, 1.7], sob: 0.2 },
  volt_panic: { shake: [0.42, 1.25], heave: [0.5, 0.95], tear: 1, sob: 0.3 },
  volt_broken: { rock: [0.045, 0.17], sob: 0.35, hang: 0.45 },
  volt_spent: { rock: [0.02, 0.21], sob: 0.25, hang: 0.2 },
  volt_brace: { nod: [0.03, 2.2] },
};
const TEAR = [1.9, 2.3, 1.55, 1.75];

const LEFT = (c) => (c === 0 || c === 2 ? -1 : c === 4 ? 0 : 1);

export class VoltBody {
  constructor(M) {
    this.M = M;
    this.t = Math.random() * 40;
    this.J = null;                          // the jolt that has them
    this.ch = null;                         // ... and the one the field is charging for
    this.fit = null;
    this.K = { dose: 0, br: 0, tr: 0, dread: 0, slump: 0, heart: 1, limp: 0 };
    this.H = [0, 0, 0]; this.Hv = [0, 0, 0];      // the head on its neck: nod (back +), turn, roll
    this.tw = [];                           // limbs that twitch by themselves
    this.bp = 0;                            // breathing
    this.since = 99;                        // how long since the last one let go of them
    this.hairK = 0;                         // hair on end
    this.F = [0, 0, 0, 0];                  // how far each limb is jerked in: left arm, right arm, left leg, right leg
    this.W = {};                            // how much of each manner there is in them
    this.g = { lean: 0, turn: 0, nod: 0, heave: 0, rock: 0, sob: 0, hang: 0 };
    this.sobT = 0; this.sobN = 0; this.heft = 0; this.cries = 0;
    this.o = { lock: 0, trunk: 0, yaw: 0, roll: 0, hop: 0, tw: 0, vib: 0, breath: 0, lift: 0, fit: 0 };
    this.aside = 1;
    this.said = [];
    this.live = false;
    this.seen = 0;                          // (the jolts this body has shown: the newest one's number)
  }

  // the field charges: it comes in s seconds, that strong
  charge(m) { this.ch = { t: 0, s: Math.max(0.05, Number(m.s) || 0.3), p: clamp(Number(m.p) || 0.5) }; this.live = true; }

  // the jolt: m as the server tells of it (fx display_jolt); late: how long it has been running already
  jolt(m, late = 0) {
    const r = rng((m.sd | 0) + 77), p = clamp(Number(m.p) || 0.5), a = Array.isArray(m.a) ? m.a : [0], z = Array.isArray(m.z) ? m.z : [1];
    const d = clamp(Number(m.d) || 0.5, 0.05, 4), c = clamp(Number(m.c) || 0.4, 0.05, 4);
    const via = [0, 0, 0, 0, 0];
    for (const k of a) via[k] = 1;
    for (const k of z) via[k] = Math.max(via[k] || 0, 0.85);
    const J = this.J = { t: Math.max(0, late), d, c, p, a, z, via, seed: m.sd | 0, back: !!m.back, out: !!m.out, k: Number(m.k) || 0, stop: !!m.stop, fit: Number(m.fit) || 0, ko: !!m.ko,
      side: a.length > 1 ? 0 : LEFT(a[0]), up: a[0] < 2 || z[0] < 2 ? 1 : 0.55, ev: [], face: Math.floor(r() * 3) };
    // the blows it lets go of them in
    let at = d + 0.015, gap = 0.13 + r() * 0.05, A = 1;
    while (at < d + c * 1.1) {
      const w = [r(), r(), r(), r()].map((x) => 0.35 + 0.65 * x), one = Math.floor(r() * 4);
      w[one] = 1;
      J.ev.push({ at, A: A * (0.8 + r() * 0.4) * (0.5 + 0.5 * p), w, h: r() * 2 - 1, y: r() * 2 - 1, hit: at < late });
      at += gap; gap *= 1.2 + r() * 0.25; A *= 0.8;
    }
    if (late < 0.1) {
      const k = (J.back ? 1.6 : 0.65 + 0.55 * p) * J.up;
      this.Hv[0] += (J.out ? 9 : 6.5) * k; this.Hv[1] += J.side * 3.2 * k; this.Hv[2] += (r() - 0.5) * 7 * k;
    }
    this.aside = r() < 0.5 ? -1 : 1;
    this.ch = null;
    this.since = 0;
    this.live = true;
  }

  // each frame. el: the snapshot's disp.el, out: out cold; d: disp
  step(dt, el, d, out) {
    dt = clamp(dt, 0, 0.1);
    const t = this.t += dt, K = this.K, o = this.o, F = this.F;
    el = el || NONE;
    const to = (k, v, rate) => { K[k] += (v - K[k]) * (1 - Math.exp(-dt * rate)); };
    const n = (v) => (Number.isFinite(v) ? v : 0);
    const still = el.h === 2;                                           // (the heart stands still)
    to('dose', n(el.k), 4); to('br', n(el.b), 5); to('tr', n(el.t), 5); to('heart', still ? 0 : 1, still ? 2.5 : 6); to('limp', out ? 1 : 0, 6);
    // somebody who comes into view of it in the middle of one: from there on
    if (el.j && !this.J && el.q !== this.seen) this.jolt({ a: el.j[0], z: el.j[1], p: el.j[2], d: el.j[4], c: el.j[5], sd: el.j[6], out }, n(el.j[3]));
    if (el.q !== undefined) this.seen = el.q;
    // ---- the next one is coming
    let dread = n(el.d);
    if (this.ch) { this.ch.t += dt; dread = Math.max(dread, smooth(this.ch.t / (this.ch.s * 0.7 + 0.02))); if (this.ch.t > this.ch.s + 0.6) this.ch = null; }
    to('dread', out || still ? 0 : dread, 10);
    // ---- it runs through them
    const J = this.J;
    let lock = 0, hop = 0, trunk = 0, yaw = 0, roll = 0;
    F[0] = F[1] = F[2] = F[3] = 0;
    o.tw = 0;
    if (J) {
      J.t += dt;
      const p = J.p;
      lock = smooth(J.t / 0.055) * (1 - smooth((J.t - J.d) / 0.1)) * (0.55 + 0.45 * p) * (J.back ? 1.25 : 1);
      lock *= 0.9 + 0.1 * Math.sin(t * TAU * 7.3 + J.seed) + 0.05 * Math.sin(t * TAU * 4.1);       // (it surges)
      hop = J.t < 0.19 ? Math.sin((J.t / 0.19) * Math.PI) * (0.9 + 1.5 * p) * (J.back ? 1.9 : 1) : 0;
      o.tw = J.side;
      for (const e of J.ev) {
        const x = J.t - e.at;
        if (x <= 0) continue;
        if (!e.hit) {
          e.hit = true;
          this.Hv[0] -= 6.5 * e.A; this.Hv[1] += e.h * 7 * e.A; this.Hv[2] += e.y * 5 * e.A;      // (the head comes after)
          if (!out) this.said.push(['jerk', e.A]);
        }
        const b = blow(x) * e.A;
        for (let i = 0; i < 4; i++) F[i] += b * e.w[i];
        trunk += b; yaw += b * e.y; roll += b * e.h * 0.6;
      }
      if (J.t > J.d + J.c + 0.5) this.J = null;
      if (J.t > J.d) this.since = J.t - J.d;
    } else this.since += dt;
    // ---- a fit
    o.fit = 0;
    if (Array.isArray(el.z)) {
      const f = this.fit || (this.fit = { t: n(el.z[0]), n: Math.max(3, n(el.z[1])), ph: 0, k: 0 });
      if (Math.abs(f.t - n(el.z[0])) > 0.7) f.t = n(el.z[0]);
      f.t += dt;
      const T1 = f.n * 0.24;
      if (f.t < T1 + 0.3) lock = Math.max(lock, 0.92 * smooth(f.t / 0.35) * (1 - smooth((f.t - T1) / 0.3)));
      const u = clamp((f.t - T1) / (f.n - T1));
      if (f.t > T1) {
        const was = Math.floor(f.ph / TAU);
        f.ph += dt * TAU * lerp(3.6, 1.15, u);
        const A = lerp(1, 0.62, u) * smooth((f.t - T1) / 0.5) * (1 - smooth((u - 0.92) / 0.08));
        const b = Math.pow(Math.max(0, Math.sin(f.ph)), 2.5) * A;
        if (Math.floor(f.ph / TAU) !== was) { this.Hv[0] += (this.fitS = -(this.fitS || 1)) * 5.5 * A; this.Hv[1] += (Math.random() - 0.5) * 6 * A; this.said.push(['beat', A]); }
        F[0] += b; F[1] += b * 0.92; F[2] += b * 0.7; F[3] += b * 0.75; trunk += b * 0.8; yaw += b * 0.25 * Math.sin(t * 1.3);
      }
      o.fit = f.t < T1 ? 1 : 1 + u;
    } else this.fit = null;
    // ---- by themselves
    if (!still) {
      const rate = K.tr * 0.7 + K.dose * 0.9 + 2.4 * Math.exp(-this.since / 1.3) * (this.since < 6 ? 1 : 0);
      if (!J && Math.random() < rate * dt) this.tw.push({ t: 0, i: Math.floor(Math.random() * 6), A: 0.18 + 0.42 * Math.random() * (0.5 + 0.5 * K.dose), s: Math.random() < 0.5 ? -1 : 1 });
    }
    for (let k = this.tw.length - 1; k >= 0; k--) {
      const q = this.tw[k];
      q.t += dt;
      const b = blow(q.t, 0.11) * q.A;
      if (q.i < 4) F[q.i] += b; else if (q.i === 4) { yaw += b * q.s; trunk += b * 0.5; } else if (q.t - dt <= 0) this.Hv[2] += q.s * 6 * q.A;
      if (q.t > 0.8) this.tw.splice(k, 1);
    }
    // ---- between two of them
    const g = this.g, free = (1 - clamp(lock * 2)) * (1 - 0.75 * K.dread) * K.heart * (out ? 0 : 1) * (this.fit ? 0 : 1);
    g.lean = g.turn = g.nod = g.heave = g.rock = g.sob = g.hang = 0;
    let heft = 0, cry = 0;
    for (const name in MANNER) {
      const on = d && d.m === name ? 1 : 0;
      let w = this.W[name] || 0;
      if (!on && w < 0.004) continue;
      w = this.W[name] = w + (on - w) * (1 - Math.exp(-dt * 3.5));
      const q = MANNER[name], k = w * free, own = 0.8 + 0.4 * ((this.M.app && this.M.app.seed || 7) % 11) / 11;       // (everybody at their own pace)
      g.lean += k * (q.lean || 0); g.hang += k * (q.hang || 0);
      if (q.shake) g.turn += k * q.shake[0] * Math.sin(t * TAU * q.shake[1] * own) * (0.55 + 0.45 * Math.sin(t * 0.83 + 1));
      if (q.nod) g.nod += k * q.nod[0] * Math.sin(t * TAU * q.nod[1] * own);
      if (q.rock) g.rock += k * q.rock[0] * Math.sin(t * TAU * q.rock[1] * own);
      if (q.heave) { const u = (t * q.heave[1] * own) % 1; heft += k * q.heave[0] * (u < 0.12 ? smooth(u / 0.12) : u < 0.42 ? 1 : 1 - smooth((u - 0.42) / 0.16)); }     // (into it, hold it, and down)
      if (q.call) { const u = (t * q.call[1] * own) % 1, c = u < 0.1 ? smooth(u / 0.1) : u < 0.55 ? 1 : 1 - smooth((u - 0.55) / 0.2); g.nod -= k * q.call[0] * c; cry += k * c; }
      if (q.tear) for (let i = 0; i < 4; i++) F[i] += k * q.tear * 0.62 * Math.pow(Math.max(0, Math.sin(t * TAU * TEAR[i] * 0.5 * own + i * 2.1)), 3);
      if (q.sob) g.sob += k * q.sob;
    }
    if (heft > 0.5 && this.heft <= 0.5) this.said.push(['heave', heft]);
    if (cry > 0.5 && this.cries <= 0.5) this.said.push(['call', cry]);
    this.heft = heft; this.cries = cry;
    g.heave = heft;
    // a sob: three or four catches of the breath, and a while without
    if (g.sob > 0.05) {
      this.sobT -= dt;
      if (this.sobT <= 0) { if (this.sobN-- > 0) { this.sobT = 0.21 + Math.random() * 0.08; this.sobA = 1; this.said.push(['sob', g.sob]); } else { this.sobN = 2 + Math.floor(Math.random() * 3); this.sobT = 0.7 + Math.random() * 1.9; } }
    }
    this.sobA = (this.sobA || 0) * Math.exp(-dt * 11);
    // ---- breathing: held as long as it runs, torn afterwards
    const br = K.br * K.heart;
    let breath = 0;
    if (lock < 0.25 && !still) {
      const was = this.bp;
      this.bp += dt * TAU * (0.27 + 1.15 * br);
      if (br > 0.22) { if (Math.floor(was / TAU) !== Math.floor(this.bp / TAU)) this.said.push(['in', br]); else if (Math.floor((was + Math.PI) / TAU) !== Math.floor((this.bp + Math.PI) / TAU)) this.said.push(['out', br]); }
    }
    breath = Math.sin(this.bp) * (0.012 + 0.06 * br) * K.heart * (1 - clamp(lock * 2));
    o.breath = breath;
    if (J && J.back && J.t > J.d + 0.1) o.breath += 0.26 * smooth((J.t - J.d - 0.1) / 0.35) * (1 - smooth((J.t - J.d - 0.9) / 0.7));      // (the first one again)
    // ---- hanging there
    const up = { volt_rage: 0.3, volt_call: 0.45, volt_panic: 0.5, defiant: 0.3, struggle: 0.5, engaged: 0.6 }[d && d.m] ?? 1;
    to('slump', this.fit ? 0.12 : clamp((0.2 * K.dose + 0.9 * br) * up - K.dread * 0.75 + g.hang - 0.5 * g.heave + (out ? 0.8 : 0) + (still ? 0.6 : 0)) * (1 - clamp(lock * 1.4)), lock > 0.2 ? 30 : 5);
    // ---- the head on its neck
    for (let left = dt; left > 1e-5; left -= 1 / 120) {
      const h = Math.min(left, 1 / 120), k = lerp(210, 95, K.limp), c = lerp(12, 6.5, K.limp);
      for (let i = 0; i < 3; i++) { this.Hv[i] += (-this.H[i] * k - this.Hv[i] * c) * h; this.H[i] = clamp(this.H[i] + this.Hv[i] * h, -0.75, 0.75); }
    }
    // ---- hair: it stands up with the charge, and comes down again
    const want = Math.max(J && J.t < J.d ? 1 : 0, this.ch ? 0.35 + 0.65 * smooth(this.ch.t / this.ch.s) : 0, K.dose * 0.35 * (el.k ? 1 : 0));
    this.hairK += (want - this.hairK) * (1 - Math.exp(-dt * (want > this.hairK ? 14 : 1.6)));
    o.lock = lock; o.hop = hop; o.trunk = trunk; o.yaw = yaw; o.roll = roll;
    o.vib = lock * (0.026 + 0.036 * (J ? J.p : 0.6));
    o.sh = (K.tr * 0.013 + K.dread * 0.008 * (0.4 + K.tr)) * K.heart * (1 - 0.6 * K.limp);
    this.live = !!(J || this.ch || this.fit || this.tw.length || el.q || K.br > 0.01 || K.tr > 0.01 || K.slump > 0.01 || this.hairK > 0.01 || K.dose > 0.01 || (d && MANNER[d.m]));
    if (this.said.length > 12) this.said.splice(0, this.said.length - 12);
  }

  // the joints, after the pose is on them (person.js: once they are set, before the look-at)
  body() {
    const j = this.M.j, B = this.M.B, o = this.o, K = this.K, F = this.F, J = this.J, t = this.t;
    const L = o.lock, V = o.vib, Q = o.sh, S = K.slump, D = K.dread, tw = o.tw;
    const g = this.g, P = g.heave, sob = (this.sobA || 0) * g.sob;
    const q = (i, k = 1) => (V > 0.0005 ? buzz(t, i) * V * k : 0) + (Q > 0.0005 ? shiver(t, i) * Q * k : 0);
    const wL = J ? J.via[0] : 0.6, wR = J ? J.via[1] : 0.6;
    // the back: arched by it, doubled by the blows, hanging after them
    j.spine.rotation.x += L * 0.20 - o.trunk * 0.10 - S * 0.10 - D * 0.05 - g.lean * 0.5 - P * 0.10 - sob * 0.05 + o.breath * 0.4 + q(0, 0.6);
    j.chest.rotation.x += L * 0.17 - o.trunk * 0.14 - S * 0.12 - D * 0.08 - g.lean * 0.7 - P * 0.16 - sob * 0.13 + o.breath + q(1, 0.7) + P * Math.sin(t * 71) * 0.012;
    j.chest.rotation.y += L * tw * 0.17 + o.yaw * 0.15 + g.turn * 0.18 + (F[0] - F[1]) * 0.10 + q(2, 0.6);
    j.spine.rotation.z += L * tw * 0.07 + o.roll * 0.06 + S * 0.05 * this.aside + g.rock + q(3, 0.5);
    j.hips.rotation.y += L * tw * 0.05 + o.yaw * 0.06;
    j.hips.position.y += o.hop + P * 1.0 + sob * 0.25 + L * 0.35 - Math.min(1, o.trunk) * 0.35 - S * 1.05 + (V > 0.0005 ? buzz(t, 4) * V * 3 : 0);
    // the shoulders up round the ears
    const sy = L * 0.55 + P * 0.5 + sob * 0.7 + D * 0.85 + Math.max(0, o.breath) * 6 - S * 0.25;
    j.shoulderL.position.y += clamp(sy, -0.4, 1.3); j.shoulderR.position.y += clamp(sy, -0.4, 1.3);
    // the arms: drawn in against the cuffs as far as they will go (the one it goes through harder), hanging from them after
    const arm = (sh, el, s, w, f, i) => {
      sh.rotation.z += s * (L * (0.10 + 0.14 * w) + D * 0.13 + P * 0.20 + f * 0.20 - S * 0.17) + q(i, 0.9);
      sh.rotation.x += -L * 0.12 + D * 0.12 + P * 0.26 + f * 0.24 + q(i + 1, 0.9);
      sh.rotation.y += -s * L * 0.28;
      const e = el.rotation.x * (1 - S * 0.55) + L * (0.30 + 0.38 * w) + D * 0.30 + P * (0.62 + 0.03 * Math.sin(t * 67 + i)) + f * 0.55 + q(i + 2, 1.5);
      el.rotation.x = clamp(e, 0, 2.3);
    };
    arm(j.shoulderL, j.elbowL, 1, wL, F[0], 5); arm(j.shoulderR, j.elbowR, -1, wR, F[1], 8);
    // the legs: driven straight, the toes pointed; drawn up by the blows
    const leg = (hip, knee, an, f, i) => {
      hip.rotation.x = clamp(hip.rotation.x - L * 0.17 + D * 0.12 + P * 0.20 + f * 0.30 + S * 0.05 + q(i, 0.8), THIGH[0], THIGH[1]);
      hip.rotation.z *= 1 - 0.4 * clamp(L);
      knee.rotation.x = clamp(knee.rotation.x * (1 - 0.92 * clamp(L)) - f * 0.55 - D * 0.20 - P * 0.36 - S * 0.20 + q(i + 1, 0.9), -2.2, 0.02);
      an.rotation.x = clamp(an.rotation.x - L * 0.60 + f * 0.30 + D * 0.42 - S * 0.12 + q(i + 2 > 11 ? 0 : i + 2, 1.2), -1.15, 0.6);
    };
    leg(j.hipL, j.kneeL, j.ankleL, F[2], 1); leg(j.hipR, j.kneeR, j.ankleR, F[3], 9);
    return B;
  }

  // the head (after the look-at has had it)
  head() {
    const j = this.M.j, o = this.o, K = this.K, H = this.H, t = this.t;
    const L = o.lock * (1 - 0.35 * K.limp), S = K.slump, D = K.dread, V = o.vib + o.sh;
    const hold = clamp(L * 1.1 + S * 0.8 + K.limp);                                   // (nobody looks at anybody in the middle of it)
    j.neck.rotation.y *= 1 - 0.85 * hold; j.head.rotation.y *= 1 - 0.85 * hold;
    j.neck.rotation.x += L * 0.22 - S * 0.24 - D * 0.10 + H[0] * 0.4;
    const g = this.g, sob = (this.sobA || 0) * g.sob;
    j.head.rotation.x += L * 0.42 - S * 0.36 - D * 0.18 - g.nod - g.heave * 0.16 - sob * 0.10 + H[0] * 0.6 + buzz(t, 6) * V * 1.1;
    j.neck.rotation.y += H[1] * 0.4 + g.turn * 0.4 + D * 0.12 * this.aside; j.head.rotation.y += H[1] * 0.6 + g.turn * 0.6 + D * 0.24 * this.aside + buzz(t, 7) * V * 0.8;
    j.neck.rotation.z += H[2] * 0.4 + S * 0.05 * this.aside; j.head.rotation.z += H[2] * 0.6 + g.rock * 1.4 + S * 0.12 * this.aside + buzz(t, 3) * V * 0.8;
    j.neck.rotation.x = clamp(j.neck.rotation.x, -0.62, 0.7);
    j.head.rotation.x = clamp(j.head.rotation.x, -0.95, 0.95); j.head.rotation.y = clamp(j.head.rotation.y, -1.15, 1.15); j.head.rotation.z = clamp(j.head.rotation.z, -0.75, 0.75);
  }

  // the face they pull: [expression, how much, the lids (null: as the server has them)] or null
  face(out) {
    const J = this.J, K = this.K, o = this.o;
    if (o.fit) return o.fit < 1.01 ? ['seized', 1, 1] : ['rolled', 1, 0.75];
    if (K.heart < 0.4) return ['dazed', 1, 0.5];
    if (J && J.t < J.d + J.c) {
      if (out) return o.lock > 0.2 ? ['gritted', 1, 0.35] : null;
      if (J.back && J.t > J.d) return ['gasp', 1, 1];
      if (J.t < 0.05) return ['gasp', 1, 1];
      if (J.t < J.d) { const f = (J.face + Math.floor(J.t / 0.3)) % 3; return [f === 0 ? 'seized' : f === 1 ? 'agony' : J.t > 0.3 ? 'rolled' : 'seized', 1, 1]; }
      return [J.t < J.d + 0.3 ? 'scream' : 'agony', 1, 1];
    }
    if (out) return null;
    if (K.dread > 0.5) return [K.dread > 0.82 ? 'gritted' : 'wince', 1, 1];
    if (this.g.heave > 0.55) return ['gritted', 1, null];
    if (this.cries > 0.4) return ['scream', 1, 1];
    if (K.br > 0.34 && this.since < 5) return [Math.sin(this.bp) > 0.1 ? 'winded' : 'dazed', 1, this.since < 0.8 ? 0.6 : 0.8];
    return null;
  }

  // where a lock of hair hangs (person.js: from which angle), with a charge on it
  hang(h, at) {
    const k = this.hairK;
    if (k < 0.02) return at;
    const own = (h.k % 1 + 1) % 1, fl = Math.sin(this.t * TAU * (5 + own * 3) + h.k) * 0.1;
    return h.cape ? at - 0.35 * k + fl * 0.6 * k : lerp(at, -(0.75 + 0.55 * own) + fl, k);
  }
}
