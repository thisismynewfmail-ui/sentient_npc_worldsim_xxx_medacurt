// How androids move.  They stand, walk, sit, work, fight and fall by the same rules as people (person.js, gait.js,
// weapons/): this is what is different about a machine - and about each kind of machine.
//
//   (what each model was made for, it does also when nobody has asked it to: mimes.js - a Docent shows people round an empty street, a Welder looks for something
//   to mend.  And no two models of a class walk quite alike: STEP)
//   stance   how it holds itself: a Basic square and still, its joints going from one stop to the next; a labor robot wide
//            and heavy; a fembot's weight on one hip; a nandroid's elbows in, hands before her, toes together - and what she
//            does with herself when nobody needs anything (attitudes: a hand offered, hands behind her, a finger to the chin)
//   work     what androids do that people don't: sweep, dust, read aloud, curtsey, stand on the charger, fit a limb, beg - and what
//            keeping a place asks of them: wipe, stamp, water, stoke, make a bed, reach up, offer, point, wring their hands
//   walk     a doll's and a fembot's: the feet nearly on one line, the hips over each leg in turn, a heel thrown up behind, the chest
//            up and turned against the hips, the arms held out and always a little late; run, and down off a jump
//   gaits    on one leg; on two hands; on tracks
//   after    what a current, a flat cell, a failing joint does to all of it (over the finished pose, so nothing hides it)
//
// p: person.js's pose targets.  A positive lean, spineX or chestX bows forward here, as everywhere before person.js tips them.
import { clamp, lerp } from './kit.js';
import { ACTS, IS, own, fresh, clear } from './mimes.js';

const TAU = Math.PI * 2, smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const pulse = (t, a, b, c, d) => smooth((t - a) / Math.max(0.001, b - a)) * (1 - smooth((t - c) / Math.max(0.001, d - c)));

// arms as a pose sets them: [shoulder x, y, z, elbow] for the left, the right mirrored
const arms = (p, L, R, k = 1) => {
  if (L) { p.shLX = lerp(p.shLX, L[0], k); p.shLY = lerp(p.shLY || 0, -L[1], k); p.shLZ = lerp(p.shLZ, -L[2], k); p.elL = lerp(p.elL, L[3], k); }
  if (R) { p.shRX = lerp(p.shRX, R[0], k); p.shRY = lerp(p.shRY || 0, R[1], k); p.shRZ = lerp(p.shRZ, R[2], k); p.elR = lerp(p.elR, R[3], k); }
};

// what a nandroid does with herself; each a function of how far into it she is (0..1), with her hands' own turn
const ATTITUDES = {
  clasped: { p: (p) => { arms(p, [0.34, 0.86, -0.02, 0.86], [0.34, 0.86, -0.02, 0.86]); p.headZ = 0.05; }, h: [0.3, 0, 0.4], c: 0.9 },
  behind: { p: (p) => { arms(p, [-0.62, 1.62, 0.14, 1.12], [-0.7, 1.62, 0.14, 1.02]); p.chestX -= 0.07; p.headZ = -0.07; }, h: [0, 0, 0.3], c: 0.7 },
  offer: { p: (p, t) => { arms(p, null, [0.62, -0.35, 0.5, 1.15 + Math.sin(t * 5) * 0.05]); arms(p, [-0.1, 0.1, 0.32, 0.3], null); p.headZ = 0.12; p.pelvisZ += 0.05; }, hr: [0, -1.4, 0.3], c: 0.12 },
  chin: { p: (p) => { arms(p, [0.5, 1.2, 0.0, 1.62], [0.84, 0.62, 0.0, 2.36]); p.headZ = -0.1; p.headX = (p.headX || 0) - 0.03; }, h: [0, 0, 0.5], hr: [-0.5, 0.3, 0.3], c: 0.5 },
  cuffs: { p: (p, t) => { arms(p, [0.7, 0.9, 0.05, 1.3], [0.66 + Math.sin(t * 9) * 0.03, 0.95, 0.1, 1.42 + Math.sin(t * 9) * 0.05]); p.headX = 0.3; }, h: [0, 0, 0.6], c: 0.8 },
  apron: { p: (p, t) => { const k = Math.sin(t * 4.2); arms(p, [0.32 + k * 0.05, 0.3, 0.02, 0.7 - k * 0.2], [0.32 - k * 0.05, 0.3, 0.02, 0.7 + k * 0.2]); p.headX = 0.34; }, h: [0.4, 0, 0.2], c: 0.3 },
  tiptoe: { p: (p, t) => { const k = Math.max(0, Math.sin(t * 2.4)); arms(p, [-0.2, 0.1, 0.34, 0.24], [-0.2, 0.1, 0.34, 0.24]); p.headX = (p.headX || 0) - 0.12 * k; p.headY = Math.sin(t * 1.3) * 0.5; }, dy: (t) => 0.5 * Math.max(0, Math.sin(t * 2.4)), h: [0, 0, -0.5], c: 0.05 },
  crossed: { p: (p) => { arms(p, [0.42, 1.25, 0, 1.95], [0.42, 1.25, 0, 1.85]); p.pelvisZ += 0.07; p.headZ = 0.08; }, h: [0, 0, 0.3], c: 0.6 },
};
// how each of them walks.  roll, turn: the hips tipped and turned (radians); arm: how far the arms swing, out: how far from her sides, el:
// how bent; lean: how far into it she leans; narrow, kick, hips: gait.js's
const GAIT = {
  nandroid: { roll: 0.13, turn: 0.17, back: 0.1, arm: 0.36, out: 0.3, el: 0.46, lean: 0.11, up: 0.15, narrow: 0.8, kick: 0.92, hips: 1.5 },
  fembot: { roll: 0.17, turn: 0.21, back: 0.09, arm: 0.42, out: 0.15, el: 0.24, lean: 0.05, up: 0.1, narrow: 0.92, kick: 0.5, hips: 2.0 },
  basic: { roll: 0.055, turn: 0.03, back: 0.02, arm: 0.46, out: 0.07, el: 0.3, lean: 0.015, up: 0.02, narrow: 0, kick: 0, hips: 0.4 },
  labor: { roll: 0.085, turn: 0.12, back: 0.15, arm: 0.4, out: 0.26, el: 0.5, lean: 0.1, up: -0.05, narrow: -0.12, kick: 0, hips: 1.7 },
};
// ... and what is each model's own in that: how much more or less of it (r roll, t turn, a arms), and how much besides (o out, e elbows, l lean, u chest up, h the head: [down, aside], b: how it bobs)
const STEP = {
  abacus: { a: 0.6, h: [0.12, 0] }, ledger: { a: 0.7, e: 0.2 }, tanbark: { r: 1.6, h: [0, 0.07], b: 0.2 }, vectrex: { a: 1.5, e: 0.4, l: 0.05, b: 0.3 }, clerkmate: { a: 0.35, e: 0.7, h: [0.12, 0] }, porter: { a: 0.25, e: -0.2, u: 0.06 }, tinman: { r: 2.2, a: 1.2, e: 0.2, b: 0.4 }, mimeo: { r: 1.8, a: 1.3, h: [0, 0.06], b: 0.3 }, pylon: { a: 1.4, u: 0.05 },
  plainface: { r: 0.1, a: 0.15, t: 0.2 }, stratus: { r: 0.3, a: 0.4, u: 0.03 }, dressform: { r: 1.6, t: 2.4, a: 0.5, u: 0.08 }, helio: { r: 0.6, a: 0.6, h: [0, 0.09] }, graphite: { r: 0.4, t: 2, a: 0.7, l: 0.04 }, canton: { r: 2.0, a: 1.4, e: 0.5, b: 0.5 }, loomhand: { a: 0.5, e: 0.5, h: [0.14, 0] }, docent: { a: 0.5, u: 0.08, h: [-0.05, 0] }, civitas: { a: 1.1, l: 0.03 }, kiosk: { r: 0.6, a: 0.3, e: 0.7 }, zero: { r: 1.4, a: 0.9, h: [0.06, 0.05], b: 0.2 },
  aurora: { r: 1.1, a: 1.1 }, celeste: { r: 0.8, u: 0.05, h: [-0.05, 0] }, vivienne: { r: 1.35, t: 1.3, a: 0.6, u: 0.07, h: [-0.06, 0] }, chromia: { r: 1.4, t: 1.4, a: 1.2 }, solstice: { a: 0.9, h: [-0.05, 0.03] }, vesper: { r: 1.2, a: 0.8, h: [0, 0.07] }, valkyr: { r: 0.5, t: 0.7, a: 1.3, e: 0.3, l: 0.06, o: 0.08 }, onyx: { r: 0.6, t: 0.6, a: 0.3, u: 0.05 }, rosalind: { a: 0.9, e: 0.3 }, isolde: { r: 0.9, a: 0.8, u: 0.05, h: [-0.04, 0.05] },
  marquise: { r: 0.8, a: 0.4, e: 0.5, u: 0.1, h: [-0.12, 0] }, peregrine: { a: 0.8, u: 0.08 }, nova: { r: 1.1, a: 1.5, e: 0.3, b: 0.4 }, delphine: { r: 1.1, t: 1.4, a: 1.1, o: 0.1 }, tempest: { r: 0.8, a: 1.3, l: 0.08, e: 0.2 }, opaline: { a: 0.6, h: [0.05, 0.05] }, sable: { r: 1.0, a: 1.0, l: 0.04, o: 0.06 }, juno: { a: 1.3, e: 0.3, u: 0.05 }, harlow: { r: 1.5, t: 1.3, a: 0.8, h: [-0.05, 0.06] }, mirelle: { r: 0.6, a: 0.8, l: 0.05, h: [0.1, 0] },
  clementine: { h: [0.02, 0.06] }, marigold: { r: 1.2, a: 1.3, b: 0.4 }, rosemary: { r: 0.8, a: 0.6, h: [0.05, 0.05] }, beatrix: { a: 0.7, e: 0.5, l: 0.04, h: [0.08, 0] }, tabitha: { r: 1.3, t: 1.2, a: 0.8, h: [-0.08, 0.05] }, winifred: { r: 0.4, t: 0.5, a: 0.3, e: 0.4, u: 0.08, h: [-0.04, 0] }, odette: { r: 0.6, a: 0.7, o: 0.18, u: 0.06, b: 0.9, h: [-0.06, 0] }, philippa: { a: 1.4, l: 0.05, b: 0.4 }, cordelia: { a: 1.2, l: 0.04 }, dorothea: { r: 0.7, a: 0.7 },
  henrietta: { a: 0.4, e: 0.6, h: [0.12, 0] }, josephine: { r: 1.3, a: 1.4, o: 0.08, b: 0.3 }, lavinia: { r: 1.2, a: 0.7, h: [-0.03, 0.08] }, millicent: { r: 1.2, a: 0.8, b: 0.3, h: [0, 0.07] }, ottilie: { r: 0.4, t: 0.4, a: 1.1, b: 0.2 }, prudence: { a: 0.5, e: 0.5, l: 0.05, h: [0.08, 0] }, susannah: { r: 1.5, t: 1.3, a: 1.2 }, theodora: { r: 0.6, a: 0.5 }, verity: { r: 0.6, a: 0.9, u: 0.04 }, wilhelmina: { r: 0.5, a: 0.3, e: 0.5, u: 0.1, h: [-0.12, 0] },
  hauler: { l: 0.05, r: 1.1 }, pioneer: { r: 1.3, a: 1.4, o: 0.1, b: 1.1, l: -0.05 }, ironclad: { r: 1.7, t: 0.6, a: 0.8, b: 0.3 }, stevedore: { r: 1.6, a: 1.2, o: 0.1 }, girder: { r: 0.6, a: 1.1, t: 0.7 }, mason: { r: 0.8, a: 0.7 }, warden: { r: 0.5, a: 0.8, u: 0.06, l: -0.05 }, bastion: { r: 0.8, a: 0.6, e: 0.4, l: 0.05 }, sentry: { r: 0.4, a: 1.2, e: 0.1, u: 0.06, l: -0.03 }, grenadier: { r: 1.4, t: 1.3, a: 0.9, o: 0.12, b: 0.4 },
  foreman: { a: 1.3, u: 0.06, l: -0.03 }, driller: { r: 1.2, a: 0.6, l: 0.05, h: [0.1, 0] }, welder: { a: 0.8, h: [0.1, 0] }, fireline: { a: 1.2, l: 0.06 }, harvester: { r: 1.3, a: 1.0, l: 0.02 }, dockhand: { r: 1.3, a: 1.5, e: -0.2, l: 0.08 }, wrecker: { r: 1.5, a: 1.0, o: 0.14, l: 0.05 }, paladin: { r: 0.6, a: 0.9, u: 0.07, l: -0.04 }, quarry: { r: 1.2, a: 0.8, l: 0.12, h: [0.12, 0] }, goliath: { r: 0.7, a: 0.5, e: 0.3, l: 0.1, h: [0.1, 0], b: 0.2 },
};
// (standing on a floor there are things one does not do)
const AFOOT = new Set([...IS.job].filter((k) => !['swim', 'skate', 'swingup', 'moonwalk', 'bars', 'tuck', 'lift', 'bend', 'exits'].includes(k)));
const WHO = { nandroid: ['clasped', 'behind', 'offer', 'chin', 'cuffs', 'apron', 'tiptoe'], fembot: ['crossed', 'behind', 'chin', 'clasped'] };

export class Moves {
  constructor(m, cls) {
    this.m = m; this.cls = cls; this.flat = cls === 'basic' || cls === 'tracked';
    this.servo = { basic: 9, labor: 6.5, fembot: 11, nandroid: 13, tracked: 7, errand: 10 }[cls] || 10;
    this.gait = null; this.t = 0; this.act = null; this.at = 0; this.hop = 0; this.hand = { L: [0, 0, 0], R: [0, 0, 0], cL: 0.3, cR: 0.3 }; this.tw = 0; this.twitch = [0, 0, 0, 0, 0, 0];
    this.rest = 3 + (m.app && m.app.seed || 1) % 7; this.att = null; this.step = {}; this.prop = null; this.o = { lean: 0, dy: 0, lie: 0, spin: 0 }; this.P = fresh(); this.key = null; this.know();
  }
  // which model it is: whose head it has
  know() { const h = this.m.looks && this.m.looks.head, k = h ? h.key : ''; if (k === this.key) return; this.key = k; this.own = own(this.cls, k); this.jobs = (this.own.foot ? this.own.foot.split(' ') : this.own.m).filter((q) => AFOOT.has(q)); const g = GAIT[this.cls], s = STEP[k] || {}; if (g) this.g = { ...g, roll: g.roll * (s.r ?? 1), turn: g.turn * (s.t ?? 1), arm: g.arm * (s.a ?? 1), out: g.out + (s.o || 0), el: Math.max(0.05, g.el + (s.e || 0)), lean: g.lean + (s.l || 0), up: g.up + (s.u || 0), h: s.h || null, bob: s.b || 0 }; else this.g = null; }

  // what is its own about the stride (gait.js)
  style(o) { const q = GAIT[this.cls]; o.narrow = q ? q.narrow : this.cls === 'labor' ? -0.12 : 0; o.kick = q ? q.kick : 0; o.hips = q ? q.hips : this.cls === 'labor' ? 1.7 : 0.4; }

  // the rest of the body with each step
  walk(p, s, q) {
    const m = this.m, G = m.gait, f = m.phase || 0, run = G.run, ahead = s.mv ? clamp(s.mv[0] / Math.max(0.2, s.speed || 0), -1, 1) : 1, k = smooth((s.speed || 0) / 0.8) * (ahead < 0 ? 0.4 : 1), lo = (x) => (x[2] < 1 ? Math.sin(Math.PI * x[2]) : 0), load = lo(G.R) - lo(G.L);
    // (the pose follows its targets a moment late: the hips are asked for early, the arms are let be late)
    const w = Math.sin(f + 0.4), a = Math.sin(f - 0.12), b = Math.sin(f - 0.75), T = (n, v) => { p[n] = lerp(p[n] || 0, v, k); }, A = lerp(q.arm, 0.6, run), out = lerp(q.out, 0.42, run), sweep = -0.5 * run;
    T('pelvisZ', load * q.roll * (1 - run * 0.55)); T('spineZ', -load * q.roll * 0.95 * (1 - run * 0.55)); T('chestZ', -load * 0.035); T('pelvisY', -w * q.turn); T('chestY', w * (q.turn * 0.5 + q.back + run * 0.08));
    T('shLX', -a * A + sweep); T('shRX', a * A + sweep); T('shLZ', Math.min(p.shLZ, -out - Math.max(0, a) * 0.05)); T('shRZ', Math.max(p.shRZ, out + Math.max(0, -a) * 0.05)); T('elL', q.el + Math.max(0, -b) * 0.34 + run * 0.3); T('elR', q.el + Math.max(0, b) * 0.34 + run * 0.3);
    p.chestX -= q.up * k * (1 - run * 0.4); const H = this.hand; H.L[0] = -0.42 - b * 0.22; H.R[0] = -0.42 + b * 0.22; if (this.cls === 'nandroid') { H.L[2] = 0.24; H.R[2] = -0.24; } H.cL = Math.max(H.cL, 0.12); H.cR = Math.max(H.cR, 0.12);
    if (q.h) { p.headX = (p.headX || 0) + q.h[0] * k; p.headZ = (p.headZ || 0) + q.h[1] * k; } this.bob = q.bob ? Math.abs(Math.sin(f)) * q.bob * k : 0;
    return lerp(q.lean, 0.3, run) * k * Math.max(0, ahead);
  }

  // the gait the body has: null walks as people do
  shape(l, whole) { this.gait = whole && (l === 'hop' || l === 'crawl' || l === 'track') ? l : null; }

  // ---- an activity (person.js, after its own list of them).  Returns what it adds to the lean and the height
  work(p, anim, s, dt, moving, w) {
    this.t += dt;
    const o = this.o, t = this.t, H = this.hand, m = this.m, B = m.B, nan = this.cls === 'nandroid';
    o.lean = o.dy = o.lie = o.spin = 0; H.L[0] = H.L[1] = H.L[2] = H.R[0] = H.R[1] = H.R[2] = 0; H.cL = H.cR = 0.32; this.prop = null;
    if (this.act !== anim) { if (this.act === 'jump') this.land = 0.46; this.act = anim; this.at = 0; } else this.at += dt;
    if (this.land > 0) this.landing(p, o, dt);
    const a = this.at, S1 = (f, k) => Math.sin(t * f) * k;
    switch (anim) {
      case 'sweep': {
        // both hands on the broom, long strokes from the waist
        const k = Math.sin(t * 3.1); arms(p, [0.72 + k * 0.1, 0.62, 0.02, 0.72], [0.98 - k * 0.12, 0.2, 0.05, 1.12]); p.chestY = k * 0.3; p.pelvisY = -k * 0.1; p.headX = 0.32; o.lean = 0.2; H.cL = H.cR = 1.2; this.prop = 'broom'; break;
      }
      case 'dust': {
        // up on her toes to the top shelf; a little flourish at the end of each stroke
        const k = Math.sin(t * 7.4) * (Math.sin(t * 1.1) > -0.3 ? 1 : 0.15); arms(p, [-0.25, 0.1, 0.24, 0.5], [1.95 + k * 0.16, 0.1 + k * 0.25, 0.12, 0.62 - k * 0.2]); p.headX = -0.2; p.headY = 0.12; H.R[2] = k * 0.5; H.cR = 1.1; o.dy = nan ? 0.25 + Math.max(0, Math.sin(t * 1.1)) * 0.3 : 0; this.prop = 'duster'; break;
      }
      case 'read': {
        const turn = pulse(t % 6.5, 5.2, 5.5, 5.8, 6.2); arms(p, [0.82, 0.32, 0.0, 1.42], [0.8 + turn * 0.12, 0.5 + turn * 0.5, 0.05, 1.42 - turn * 0.1]); p.headX = 0.36; p.headY = Math.sin(t * 1.25) * 0.09; H.L[1] = -1.1; H.R[1] = 1.1; H.cL = 0.7; H.cR = 0.5; o.lean = 0.05; this.prop = 'book'; break;
      }
      case 'curtsey': {
        // the skirt out to either side between finger and thumb, one foot behind, down and up again
        const k = pulse(a, 0.05, 0.75, 1.5, 2.4); arms(p, [0.1, -0.1, 0.62, 0.32], [0.1, -0.1, 0.62, 0.32], k); p.hipLX = 0.62 * k; p.knL = -1.05 * k; p.hipRX = -0.22 * k; p.knR = -1.0 * k; p.anL = 0.42 * k; p.anR = 0.72 * k; p.hipRZ = -0.16 * k; p.headX = 0.42 * k; p.headZ = 0.08 * k; p.chestX += 0.1 * k; H.L[0] = H.R[0] = -0.5 * k; H.cL = H.cR = lerp(0.3, 1.1, k); this.skirt = k; break;
      }
      case 'charge': p.headX = 0.32 + S1(0.9, 0.02); arms(p, [0.02, 0, 0.08, 0.1], [0.02, 0, 0.08, 0.1]); H.cL = H.cR = 0.5; break;
      case 'fit': {
        // one hand to the other shoulder: the socket found, the quarter turn, the click
        const k = (a % 2.6) / 2.6, tw = pulse(k, 0.3, 0.45, 0.55, 0.7); arms(p, [0.1, 0.1, 0.12 + tw * 0.2, 0.2 + tw * 0.4], [1.12, 1.22, 0.12, 1.7 + tw * 0.2]); p.headY = 0.75; p.headX = 0.3; p.chestY = -0.12 - tw * 0.08; H.cR = 0.6 + tw * 0.8; H.R[1] = tw * 0.8; if (k > 0.68 && k < 0.75) p.shLZ -= 0.22; break;
      }
      case 'beg': {
        // hands together before the face; the voice is doing the same
        const q = S1(11, 0.03); arms(p, [1.12 + q, 0.98, 0.04, 1.78], [1.12 - q, 0.98, 0.04, 1.78]); p.headX = -0.16; p.headZ = 0.1; p.chestX += 0.14; H.cL = H.cR = 0.9; if (!this.gait) { p.hipLX = 1.32; p.hipRX = 1.32; p.knL = -2.62; p.knR = -2.62; p.anL = p.anR = 1.15; } o.lean = 0.12; break;
      }
      case 'carry': arms(p, [0.92, 0.34, 0.06, 0.92 + w * 0.02], [0.92, 0.34, 0.06, 0.92 - w * 0.02]); p.chestX -= 0.1; H.cL = H.cR = 0.7; H.L[1] = -1.2; H.R[1] = 1.2; break;
      case 'wave': H.cR = 0.05; H.R[2] = S1(9, 0.3); break;
      case 'jump': {
        // up: the arms thrown out to either side, the toes let go
        const k = smooth(a / 0.16); arms(p, [0.12, 0, 1.42, 0.18], [0.12, 0, 1.42, 0.18], k); p.chestX -= 0.12 * k; p.headX = -0.14 * k; p.hipLX = 0.2 * k; p.knL = -0.42 * k; p.anL = -0.4 * k; p.anR = -0.4 * k; H.cL = H.cR = 0.06; break;
      }
      case 'wipe': {
        // a cloth under the flat of the hand, round and round and along; the other hand on the edge
        const r = t * 5.4, al = Math.sin(t * 0.9) * 0.3; arms(p, [0.62, 0.1, 0.24, 0.5], [0.98 + Math.sin(r) * 0.16, 0.16 + Math.cos(r) * 0.24 + al, 0.1, 0.62 - Math.sin(r) * 0.22]); p.chestY = -al * 0.4; p.headX = 0.46; p.headY = -al * 0.4; o.lean = 0.3; H.R[0] = -0.75; H.cR = 0.1; H.L[0] = -0.6; this.prop = 'cloth'; break;
      }
      case 'stamp': {
        // ink; paper; the next one: bang, and a look at it
        const c = (t * 1.15) % 1, dn = pulse(c, 0.52, 0.62, 0.7, 0.86), ink = pulse(c, 0.05, 0.18, 0.28, 0.42); arms(p, [0.72, 0.4, 0.04, 1.05 + pulse(c, 0.86, 0.92, 0.95, 1) * 0.2], [0.9 - dn * 0.18, 0.15 - ink * 0.6, 0.06, 1.32 - dn * 0.62 - ink * 0.4]); p.headX = 0.42; o.lean = 0.14 + dn * 0.04; H.cR = 1.2; H.cL = 0.2; H.L[0] = -0.4; this.prop = 'stamp'; break;
      }
      case 'water': {
        const k = Math.sin(t * 1.7); arms(p, [0.3, 0.4, 0.02, 0.9], [0.98, 0.1 + k * 0.2, 0.18, 0.62 + k * 0.05]); p.headX = 0.4; p.headY = -0.1 - k * 0.12; p.headZ = 0.08; o.lean = 0.12; H.cR = 1.3; H.R[0] = 0.5 + k * 0.08; this.prop = 'can'; break;
      }
      case 'stoke': {
        // down to it, the poker in and turned, the face away from the heat
        const k = pulse((t * 0.8) % 1, 0.1, 0.35, 0.55, 0.85); arms(p, [0.5, 0.3, 0.1, 0.9], [0.72 + k * 0.32, 0.12, 0.05, 1.15 - k * 0.7]); p.hipLX = 0.95; p.hipRX = 0.6; p.knL = -1.35; p.knR = -1.3; p.anL = 0.42; p.anR = 0.7; p.headY = 0.24; p.headX = 0.2; o.lean = 0.26 + k * 0.08; H.cR = 1.4; H.R[2] = k * 0.6; this.prop = 'poker'; break;
      }
      case 'make_bed': {
        // taken by the hem, up and out over it, smoothed to either side, the corner tucked
        const c = (t * 0.42) % 1, up = pulse(c, 0.02, 0.16, 0.24, 0.4), sm = c > 0.4 && c < 0.8 ? Math.sin((c - 0.4) / 0.4 * TAU) : 0; arms(p, [0.72 + up * 0.9, 0.2 - Math.abs(sm) * 0.5, 0.08 + Math.abs(sm) * 0.3, 0.5 + up * 0.2], [0.72 + up * 0.9, 0.2 - Math.abs(sm) * 0.5, 0.08 + Math.abs(sm) * 0.3, 0.5 + up * 0.2]); p.chestY = sm * 0.35; p.headX = 0.42 - up * 0.3; o.lean = 0.5 - up * 0.28; H.cL = H.cR = up > 0.2 ? 1.2 : 0.1; H.L[0] = H.R[0] = -0.5; break;
      }
      case 'reach_up': {
        const k = smooth(a / 0.5), q = Math.sin(t * 2.2) * 0.05; arms(p, [-0.1, 0.1, 0.24, 0.5], [2.45 + q, 0.12, 0.06, 0.28 - q], k); p.headX = -0.34 * k; p.chestX -= 0.1 * k; p.anL = p.anR = -0.36 * k; o.dy = (nan ? 0.85 : 0.5) * k; H.cR = 0.5 + Math.max(0, Math.sin(t * 2.2)) * 0.6; break;
      }
      case 'offer': {
        // both hands out with it, a little bow, the eyes up again to see whether it is right
        const k = smooth(a / 0.45), b2 = pulse(a, 0.3, 0.8, 1.1, 1.7); arms(p, [0.92, 0.34, 0.02, 0.86], [0.92, 0.34, 0.02, 0.86], k); p.headX = b2 * 0.34 - 0.04; p.headZ = 0.08 * k; o.lean = 0.05 + b2 * 0.16; H.cL = H.cR = 0.35; H.L[1] = -1.2; H.R[1] = 1.2; break;
      }
      case 'point': {
        const k = smooth(a / 0.3), q = Math.sin(a * 7) * 0.05 * Math.exp(-a); arms(p, [0.06, 0.2, 0.12, 0.7], [1.42 + q, -0.06, 0.12, 0.1], k); p.chestY = 0.12 * k; p.headX = -0.03; H.cR = 0.22; H.cL = 0.6; break;
      }
      case 'fret': {
        // wringing her hands, a step this way, a step that way, a look at it and away
        const q = S1(6.4, 0.06), side = Math.sin(t * 1.9); arms(p, [0.82 + q, 1.0, 0.02, 1.5 - q], [0.82 - q, 1.0, 0.02, 1.5 + q]); p.pelvisZ += side * 0.07; p.spineZ -= side * 0.06; if (side > 0) p.knL -= 0.26 * side; else p.knR += 0.26 * side; p.headY = Math.sin(t * 1.3) * 0.42; p.headX = 0.14 + S1(2.7, 0.06); p.headZ = side * 0.07; H.cL = H.cR = 0.9 + S1(6.4, 0.3); H.L[2] = S1(6.4, 0.3); H.R[2] = S1(6.4, 0.3); break;
      }
      case 'cry': case 'cower': case 'pray': H.cL = H.cR = 0.5; break;
      case 'rage': case 'fight_stance': case 'mine': case 'hammer': case 'chop': case 'build': case 'saw': H.cL = H.cR = 1.5; break;
      case 'idle': case 'talk': case 'stand_guard': if (!moving && !s.pose && !s.sit && !s.wp && !s.hw && this.cls !== 'tracked' && this.cls !== 'errand') { this.know(); this.attitude(p, s, dt, o); } else this.job = null; break;
      default: break;
    }
    if (s.pose && s.pose !== null) { const q = { hands_clasped: 0.9, arms_crossed: 0.6, arms_behind_back: 0.8, thinking: 0.7, hug_self: 0.4 }[s.pose]; if (q) H.cL = H.cR = q; }
    if (s.held || s.hw) H.cR = Math.max(H.cR, s.hw ? 1.6 : 1.1);
    if (this.gait === 'hop') this.onOneLeg(p, s, dt, moving, o);
    void B;
    return o;
  }

  // down off a jump: taken up in the knees, the arms coming down after
  landing(p, o, dt) {
    this.land = Math.max(0, this.land - dt); const u = 1 - this.land / 0.46, k = Math.sin(Math.PI * Math.min(1, u * 1.15)) * (u < 0.87 ? 1 : 0.4), up = 1 - smooth(u * 1.3);
    p.hipLX += 0.72 * k; p.hipRX += 0.72 * k; p.knL -= 1.3 * k; p.knR -= 1.3 * k; p.anL += 0.56 * k; p.anR += 0.56 * k; o.lean += 0.26 * k; p.shLZ = Math.min(p.shLZ, -0.3 - up * 0.9); p.shRZ = Math.max(p.shRZ, 0.3 + up * 0.9); p.shLX -= 0.3 * k; p.shRX -= 0.3 * k;
  }

  // what she does with herself when there is nothing to do: one thing for a while, then arms at her sides, then another
  attitude(p, s, dt, o) {
    const list = WHO[this.cls], em = s.em ? s.em[0] : null, H = this.hand, low = s.em && s.em[1] > 0.55 && ['sadness', 'grief', 'fear', 'shame', 'anger'].includes(em);
    this.rest -= dt; const J = this.job; if (J) { J.t += dt; const k = Math.min(1, J.t / 0.5, Math.max(0, this.rest) / 0.5); if (this.rest <= 0 || low) { this.job = null; this.rest = 4 + Math.random() * 9; return; } const P = clear(this.P); J.q.T = this.t; ACTS[J.k](P, J.t * J.sp, J.q); return this.mime(p, P, smooth(k), o); }
    if (this.rest <= 0 && !this.att && this.jobs.length && !low && !s.held && Math.random() < (list ? 0.5 : 0.62)) { const n = this.jobs.length; this.job = { k: this.jobs[Math.random() < 0.6 ? 0 : Math.floor(Math.random() * n)], t: 0, sp: this.own.q * (0.85 + Math.random() * 0.2) * (this.flat ? 0.85 : 1), q: { s: Math.random() < 0.65 ? 1 : -1, r: [Math.random(), Math.random(), Math.random(), Math.random()], T: 0, k: 0 } }; this.rest = 5 + Math.random() * 9; return; }
    if (!list) { if (this.rest <= 0) this.rest = 4 + Math.random() * 8; return; }
    if (this.rest <= 0) { if (this.att) { this.att = null; this.rest = 3 + Math.random() * 6; } else { let k = list[Math.floor(Math.random() * list.length)]; if (em === 'fear' || em === 'anxiety') k = 'clasped'; else if (em === 'joy' && Math.random() < 0.5) k = 'tiptoe'; else if (em === 'boredom') k = 'behind'; this.att = k; this.rest = 5 + Math.random() * 8; } }
    const A = this.att && ATTITUDES[this.att]; if (!A || s.em && s.em[1] > 0.55 && ['sadness', 'grief', 'fear', 'shame', 'anger'].includes(em)) return;
    A.p(p, this.t); if (A.dy) o.dy += A.dy(this.t); const h = A.h || [0, 0, 0], r = A.hr || h; H.L[0] = h[0]; H.L[1] = -h[1]; H.L[2] = -h[2]; H.R[0] = r[0]; H.R[1] = r[1]; H.R[2] = r[2]; H.cL = A.hr ? 0.3 : A.c; H.cR = A.c;
  }

  // a movement of mimes.js, on a body that is standing on its own feet: its arms, its back and its head
  mime(p, P, k, o) {
    const H = this.hand, L = P.L, R = P.R, A = this.m.arm, T = (n, v) => { p[n] = lerp(p[n] || 0, v, k); }; if (A.L) { T('shLX', L[0]); T('shLY', -L[1]); T('shLZ', -L[2]); T('elL', L[3]); H.cL = lerp(H.cL, L[4], k); H.L[0] = L[5] * k; H.L[1] = -L[6] * k; H.L[2] = -L[7] * k; } if (A.R) { T('shRX', R[0]); T('shRY', R[1]); T('shRZ', R[2]); T('elR', R[3]); H.cR = lerp(H.cR, R[4], k); H.R[0] = R[5] * k; H.R[1] = R[6] * k; H.R[2] = R[7] * k; }
    p.headX = (p.headX || 0) + P.n[0] * k; p.headY = (p.headY || 0) + P.n[1] * k; p.headZ = (p.headZ || 0) + P.n[2] * k; p.chestX = (p.chestX || 0) + P.c[0] * k; p.chestY = (p.chestY || 0) + P.c[1] * k; p.spineZ = (p.spineZ || 0) + (P.s[2] + P.c[2]) * k; p.pelvisZ = (p.pelvisZ || 0) + P.h[2] * k; o.lean += (P.h[0] + P.s[0]) * k * 0.6;
  }

  onOneLeg(p, s, dt, moving, o) {
    const left = this.m.legs.L, X = left ? 'L' : 'R', Y = left ? 'R' : 'L', g = left ? -1 : 1;
    p['hip' + Y + 'X'] = 1.5; p['kn' + Y] = -2.4; p['hip' + Y + 'Z'] = 0;
    if (moving) {
      this.hop = (this.hop + dt * (s.speed || 0) / 0.5) % 1000; const f = this.hop % 1, up = Math.sin(Math.PI * clamp((f - 0.28) / 0.72)), load = 1 - smooth(f / 0.28) * 1 + smooth((f - 0.86) / 0.14);
      o.dy = up * 1.9; p['hip' + X + 'X'] = lerp(0.42, -0.25, smooth(f / 0.3)) + up * 0.35; p['kn' + X] = -0.25 - 0.62 * clamp(load) - up * 0.4; p['an' + X] = 0.2; o.lean = 0.16 - up * 0.1;
      arms(p, [0.1 + up * 0.3, 0, 0.62 + up * 0.35, 0.5], [0.1 + up * 0.3, 0, 0.62 + up * 0.35, 0.5]);
    } else { const k = Math.sin(this.t * 1.7) * 0.06 + Math.sin(this.t * 4.3) * 0.02; p['kn' + X] = -0.1; p.pelvisZ = g * 0.1 + k; p.spineZ = -g * 0.07 - k * 1.4; arms(p, [0.05, 0, 0.3 + k * 2, 0.24], [0.05, 0, 0.3 - k * 2, 0.24], 0.7); }
  }

  // ---- how it holds itself, laid over whatever it is doing.  Returns more lean
  stance(p, s, moving, busy) {
    const c = this.cls, t = this.t;
    if (busy || s.dead || s.uncon) return 0;
    if (this.m.wide > 2.5) {
      // (a full skirt: the arms hang outside it, not through it)
      const a = this.m.arm.R || this.m.arm.L, L = a ? a.U + a.L : 8, x = this.m.j.shoulderR.position.x, k = Math.asin(clamp((this.m.wide + 0.55 - x) / L, 0, 0.7));
      if (p.shLX < 0.9 && p.elL < 0.9) p.shLZ = Math.min(p.shLZ, -k); if (p.shRX < 0.9 && p.elR < 0.9) p.shRZ = Math.max(p.shRZ, k);
    }
    this.bob = 0; this.know(); const G = this.g; if (G && moving && !this.gait && !s.sit && !s.crouch && !s.duck && !s.called) { const l = this.walk(p, s, G); if (c === 'basic') { p.pelvisY *= 0.4; } if (this.bob) this.o.dy += this.bob; return l; }
    if (c === 'nandroid') {
      if (moving) { p.shLZ -= 0.12; p.shRZ += 0.12; }
      else if (!s.sit && !this.att && !s.pose) { if (this.job) return 0; p.shLZ -= 0.05; p.shRZ += 0.05; this.hand.L[2] = 0.35; this.hand.R[2] = -0.35; this.hand.cL = this.hand.cR = 0.14; }
      if (!moving && !s.sit && !this.gait) { p.hipLZ = (p.hipLZ || 0) + 0.035; p.hipRZ = (p.hipRZ || 0) - 0.035; p.headZ = (p.headZ || 0) + Math.sin(t * 0.43 + 1) * 0.05; }
      return 0;
    }
    if (c === 'fembot') { if (!moving && !s.sit && !this.gait) { const k = Math.sin(t * 0.21 + (this.rest | 0)) > 0 ? 1 : -1; p.pelvisZ += 0.06 * k; p.spineZ -= 0.05 * k; if (k > 0) p.knL -= 0.14; else p.knR += -0.14; } return 0; }
    if (this.job) return 0;
    if (c === 'labor') {
      p.shLZ -= 0.16; p.shRZ += 0.16; p.elL = Math.max(p.elL, 0.36); p.elR = Math.max(p.elR, 0.36); p.hipLZ = (p.hipLZ || 0) - 0.05; p.hipRZ = (p.hipRZ || 0) + 0.05; p.shLY += 0.12; p.shRY -= 0.12;
      if (moving) { p.chestY *= 1.8; p.chestZ = Math.sin(this.m.phase || 0) * 0.05; } else { p.knL -= 0.06; p.knR -= 0.06; }
      return moving ? 0.1 : 0.05;
    }
    if (c === 'basic') { p.shLZ = Math.min(p.shLZ, -0.05); p.shRZ = Math.max(p.shRZ, 0.05); p.elL = Math.max(p.elL, 0.2); p.elR = Math.max(p.elR, 0.2); p.pelvisY *= 0.2; p.pelvisZ *= 0.2; return 0; }
    if (c === 'tracked' || c === 'errand' || this.gait === 'track') { p.shLX = Math.max(p.shLX, 0.35); p.shRX = Math.max(p.shRX, 0.35); p.elL = Math.max(p.elL, 0.9); p.elR = Math.max(p.elR, 0.9); p.shLZ -= 0.16; p.shRZ += 0.16; return 0; }
    return 0;
  }

  // ---- over the finished pose: stops, stutters, what is failing (j: the joints; ad: the snapshot's own of an android)
  after(j, dt, s, ad) {
    const c = this.cls, gl = clamp(ad.g || 0), ch = ad.c ?? 1, on = !(s.uncon || s.dead), t = this.t;
    if (this.flat && on) {
      // a servo has stops: it goes to one, and then to the next
      const q = (o, k, n) => { const v = o.rotation[k], id = n + k, step = 0.11, st = this.step[id] ?? (this.step[id] = v), want = Math.round(v / step) * step; const nx = st + clamp(want - st, -dt * 5.2, dt * 5.2); this.step[id] = nx; o.rotation[k] = nx; };
      for (const n of ['neck', 'head', 'chest', 'shoulderL', 'shoulderR', 'elbowL', 'elbowR']) { const o = j[n]; if (!o) continue; q(o, 'x', n); if (n !== 'elbowL' && n !== 'elbowR') q(o, 'y', n); }
    }
    // against its will (sentient/androids/bond.py): the head down, the shoulders with it; ashamed, it looks nowhere; sulking, anywhere else
    const G = on && ad.gr && !this.flat ? ad.gr : null; this.gr = (this.gr || 0) + ((G ? G[0] : 0) - (this.gr || 0)) * Math.min(1, dt * 2.5);
    if (this.gr > 0.04) { const k = this.gr, w = G ? this.gw = G[1] : this.gw; if (w === 'sulk') { j.head.rotation.y += 0.34 * k; j.head.rotation.x += 0.1 * k; j.chest.rotation.x -= 0.04 * k; } else { const sigh = Math.max(0, Math.sin(t * 0.55)) ** 6; j.head.rotation.x -= (w === 'shame' ? 0.42 : w === 'cold' ? 0.08 : 0.28) * k; j.chest.rotation.x -= (0.12 + 0.1 * sigh) * k; j.shoulderL.rotation.z += 0.05 * k; j.shoulderR.rotation.z -= 0.05 * k; if (w === 'fear') j.head.rotation.y += Math.sin(t * 2.3) * 0.12 * k; } }
    // a head gone heavy, an arm slow to follow: the cell is nearly flat
    if (on && ch < 0.16) { const k = 1 - ch / 0.16; j.head.rotation.x -= 0.34 * k + Math.sin(t * 0.8) * 0.05 * k; j.chest.rotation.x -= 0.12 * k; }
    // the current in the lattice: joints that jump, a head that ticks to one side; a nandroid's whole body rings with it
    if (gl > 0.08 && on || gl > 0.5) {
      const hard = { nandroid: 1.7, fembot: 1.05, basic: 0.8, labor: 0.4, tracked: 0.5, errand: 0.9 }[c] || 1;
      this.tw -= dt; if (this.tw <= 0) { this.tw = 0.05 + Math.random() * (gl > 0.45 ? 0.09 : 0.9 / Math.max(0.2, gl * 3)); for (let i = 0; i < 6; i++) this.twitch[i] = (Math.random() - 0.5) * 2 * gl * hard; }
      else for (let i = 0; i < 6; i++) this.twitch[i] *= Math.exp(-dt * (gl > 0.45 ? 4 : 11));
      const T = this.twitch, big = gl > 0.45 ? 1 : 0.6, buzz = gl > 0.35 ? Math.sin(t * 71) * 0.07 * gl * hard : 0;
      j.head.rotation.z += T[0] * 0.5 * big + buzz; j.head.rotation.y += T[1] * 0.7 * big; j.chest.rotation.y += T[2] * 0.16 * big + buzz * 0.4;
      j.shoulderL.rotation.x += T[3] * 0.7 * big + buzz; j.shoulderR.rotation.x += T[4] * 0.7 * big - buzz; j.shoulderL.rotation.z -= Math.abs(T[5]) * 0.6 * big * (gl > 0.45 ? 1 : 0.3); j.shoulderR.rotation.z += Math.abs(T[2]) * 0.6 * big * (gl > 0.45 ? 1 : 0.3); j.elbowL.rotation.x += Math.abs(T[4]) * 0.6 * big; j.elbowR.rotation.x += Math.abs(T[3]) * 0.6 * big;
    }
  }
}
export { ATTITUDES, TAU };
