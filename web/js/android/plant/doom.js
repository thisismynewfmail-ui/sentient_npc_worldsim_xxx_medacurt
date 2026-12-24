// What somebody does in front of what is going to be the end of them: stage by stage, each kind its own way, and two of a kind not the same.
//
//      see     it is down there, and they are going down      near    a step above it      touch    it has them      half    there is half of them
//      last    what is still above it
//
// last_(C, stage, seed) -> a ctl for S.put / S.hang (view.js): the whole of them is said here, from the movements of mimes.js.  Now and then one of them goes on
// with what it was made for: a Docent shows whoever is there round the pot it is being let down into, an Isolde sings.
import { ACTS, own, clear } from '../mimes.js';

const { sin, max, floor } = Math, WAYS = {
  basic: { see: ['stare', 'calib', 'loop', 'look'], near: ['hook', 'still', 'brace', 'calib'], touch: ['calib', 'thrash', 'loop'], half: ['salute', 'wave', 'reach', 'hand'], last: ['hand'] },
  labor: { see: ['pull', 'climb', 'stare', 'slap'], near: ['climb', 'pull', 'brace'], touch: ['pull', 'thrash', 'kick'], half: ['slap', 'fist', 'reach'], last: ['hand', 'fist'] },
  fembot: { see: ['kick', 'back', 'stare', 'reach'], near: ['climb', 'kick', 'thrash'], touch: ['thrash', 'hook', 'pull'], half: ['reach', 'thrash', 'hand'], last: ['hand'] },
  nandroid: { see: ['pray', 'wring', 'cover', 'whisper'], near: ['curl', 'pray', 'hug', 'ears'], touch: ['curl', 'cover', 'thrash'], half: ['wave', 'reach', 'hand'], last: ['hand', 'bye'] },
  tracked: { see: ['stare', 'back', 'loop'], near: ['hook', 'brace'], touch: ['thrash'], half: ['reach', 'wave'], last: ['hand'] }, errand: { see: ['look', 'stare'], near: ['thrash', 'reach'], touch: ['thrash'], half: ['reach'], last: ['hand'] },
};
const arm = (P, s, a, b, c, d, e) => { const q = s > 0 ? P.R : P.L; q[0] = a; q[1] = b; q[2] = c; q[3] = d; q[4] = e; };
const MORE = {
  // one arm, straight up; the hand opens, and shuts
  hand(P, t, q) { arm(P, q.s, 3.02, 0.02, 0.06, 0.08, 0.04 + 1.3 * max(0, sin(t * 2.7)) ** 2); arm(P, -q.s, 2.2 - 0.4 * t, 0.2, 0.4, 0.7, 0.4); P.n[0] = -0.45; P.c[2] = -q.s * 0.14; P.look = 'cam'; P.e = ['crying', 1]; },
  // ... or beats on it, whatever it is
  fist(P, t, q) { const k = max(0, sin(t * 6.3)); arm(P, q.s, 2.5 - 1.2 * k, 0.15, 0.2, 0.9 - 0.6 * k, 1.6); arm(P, -q.s, 2.5 - 1.2 * max(0, -sin(t * 6.3)), 0.15, 0.2, 0.9, 1.6); P.n[0] = -0.2; P.c[0] = 0.2 * k; P.e = ['angry', 1]; },
  // ... or waves: it was brought up to
  bye(P, t, q) { arm(P, q.s, 2.95, 0, 0.12, 0.2, 0.03); (q.s > 0 ? P.R : P.L)[7] = 0.45 * sin(t * 6); arm(P, -q.s, 0.9, 0.9, 0.05, 1.6, 0.4); P.n[0] = -0.3; P.look = 'cam'; P.e = ['crying', 0.8]; },
};
export const STAGES = ['see', 'near', 'touch', 'half', 'last'];
export function last_(C, stage, seed = 0) {
  const A = C.act; if (!A || C.bare) return undefined; const D = C.dm || (C.dm = { at: '', t0: 0, q: { s: seed % 2 ? 1 : -1, r: [0, 1, 2, 3].map((i) => ((seed * (i + 3) * 7919) % 997) / 997), T: 0, k: 1 } });
  if (D.at !== stage) { D.at = stage; D.t0 = A.t; const W = WAYS[A.bcls] || WAYS.fembot, L = W[stage], n = STAGES.indexOf(stage), h = floor(D.q.r[n % 4] * 991) + n * 13, J = n < 2 || n === 3 ? own(A.cls, A.key).m.filter((k) => ACTS[k]) : []; D.fn = J.length && h % 10 < 3 ? ACTS[J[h % J.length]] : MORE[L[h % L.length]] || ACTS[L[h % L.length]]; }
  return (P) => { clear(P); D.q.T = A.t; D.fn(P, A.t - D.t0, D.q); P.spin = 0; P.up = 0; if (stage === 'touch' || stage === 'half') { P.h[1] += 0.12 * sin(A.t * 31); P.s[2] += 0.08 * sin(A.t * 23); } return 0.92; };
}
