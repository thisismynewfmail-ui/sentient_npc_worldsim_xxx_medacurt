// The machines of the line: where they are taken in, hung up, turned out, drained, graded, peeled (sentient/androids/plant/stations.py says what each
// does and when; here is only what that looks like).  Each is
//
//   {make(S): its shapes and joints, step(S, dt, run): every frame, beat(S, run, what, arg): as each moment of a run falls due}
//
// S (view.js): S.R the rig, S.n its joints by name, S.t seconds, S.on 0..1 whether it runs, S.tok(run) who is in it, S.put / S.hang to hold them somewhere,
// S.fire / S.puff / S.sound at a point of its own frame.  Sixteenths of a block; the front is -z.
import { Arm, Cue, G, M, HOTC, keys, lerp, clamp, smooth, seeded, TAU, PAT, KIND, fin, withPat, U } from './rig.js';
import * as THREE from 'three';
import * as FX from './fx.js';
import { Dial } from './busy.js';
import { nape } from './act.js';

const m = (v) => v * 16;                                          // metres
const RAIL = m(3.7), NECK = m(2.92), mix3 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];

// ================================================================================================ the weighbridge
const scale = {
  make(S) {
    const { R } = S; R.node('base', '', [0, 0, 0], (K) => {
      K.box(0, 0.5, 0, 56, 1, 44, M.iron, { ch: 0.3 }); for (const s of [-1, 1]) { K.box(s * 25, 1.1, 0, 5, 0.6, 44, M.haz, { ch: 0.1 }); K.box(0, 1.1, s * 20, 46, 0.6, 4, M.haz, { ch: 0.1 }); }
      for (const s of [-1, 1]) { G.post(K, s * 40, 0, 24, 78, 9, M.rust, { haz: 20 }); G.pipe(K, [[s * 47, 0, 28], [s * 47, 60, 28], [s * 36, 70, 28]], 2.2, M.copper); G.loom(K, [s * 43, 74, 28], [s * 43, 10, 30], 4, 0.6, { sag: 0, w: 3, seed: 4 + s }); K.box(s * 40, 40, 17, 11, 16, 4, M.old, { ch: 0.6 }); G.gauge(K, s * 40, 41, 14.6, 3.4, 0.5); }
      G.beam(K, [-44, 78, 24], [44, 78, 24], 10, M.rust, { ribs: 9 }); K.box(0, 72, 20, 66, 5, 5, M.haz, { ch: 0.4 }); K.text('INTAKE', 0, 78, 18.6, 0.9, M.cream); G.spine(K, [-30, 83, 26], [30, 83, 26], 3.4, 11, M.bone);
    });
    // the plate, and what hangs over it: a dial the size of a cartwheel
    R.node('plate', '', [0, 1.1, 0], (K) => { K.box(0, 0.6, 0, 42, 1.2, 34, M.plate, { ch: 0.4 }); for (const a of [-1, 1]) for (const b of [-1, 1]) K.disc(a * 18, 1.25, b * 14, 1.1, M.dull, { r: [Math.PI / 2, 0, 0] }); K.box(0, 1.3, 0, 26, 0.3, 0.8, M.yellow); K.box(0, 1.3, 0, 0.8, 0.3, 22, M.yellow); });
    R.node('dial', '', [0, 60, 18], (K) => { K.disc(0, 0, 1.4, 11, M.iron, { th: 2.4 }); K.disc(0, 0, -0.1, 9.6, fin('#cfc4a4', { paint: 0.5 }), { th: 0.5 }); K.ring(0, 0, -0.6, 10, 0.8, M.brass, { r: [Math.PI / 2, 0, 0] }); for (let i = 0; i <= 20; i++) { const a = -2.4 + i * 0.24; K.box(-Math.sin(a) * 8.2, Math.cos(a) * 8.2, -0.5, i % 5 ? 0.3 : 0.6, i % 5 ? 1 : 2, 0.2, i > 16 ? M.red : M.black, { ch: 0, r: [0, 0, a] }); } K.text('KG', 0, -5, -0.55, 0.5, M.black); G.spine(K, [0, 11, 2], [0, 19, 4], 2, 3); });
    R.node('needle', 'dial', [0, 0, -1.1], (K) => { K.box(0, 3.6, 0, 0.7, 8.6, 0.3, M.red, { ch: 0.1, t: [0.3, 1] }); K.disc(0, 0, -0.2, 1.2, M.brass); });
    // callipers from above: they close round a chest
    R.node('calY', '', [0, 74, 6], (K) => { K.box(0, 0, 0, 30, 4, 7, M.iron, { ch: 0.5 }); G.motor(K, 0, 4, 0, 3.4, 9); }); R.link('base', [0, 78, 24], 'calY', [0, 2, 0], { r: 1.8, len: 16 });
    for (const s of [-1, 1]) { R.node('cal' + s, 'calY', [s * 12, 0, 0], (K) => { K.tube([[0, 0, 0], [s * 5, -8, 0], [s * 5, -18, -1], [s * -2, -26, -3]], (t) => 1.9 - t * 0.9, M.bone, { seg: 5 }); K.ball(s * -2, -26, -3, 1.6, M.rubber); K.ball(0, 0, 0, 2.6, M.iron); }); }
    R.node('stampY', '', [0, 74, -4], (K) => { K.rod([0, 0, 0], [0, 26, 0], 1.2, M.chrome); K.lathe([[0, 2.4], [-3, 2.4]], M.iron, { cap: true }); K.box(0, -3.6, 0, 3.6, 1.2, 2.6, M.red, { ch: 0.2 }); });
    // the shutter in the wall behind it
    for (let i = 0; i < 9; i++) R.node('sh' + i, '', [0, m(0.24) + i * 7.2, m(2.42)], (K) => { K.box(0, 0, 0, 63, 7, 1.6, withPat(M.old, [PAT.rivet, 5, 0, 0]), { ch: 0.4 }); if (i === 0) K.box(0, -1.6, -1, 63, 3, 1, M.haz, { ch: 0.1 }); });
    S.arms = [-1, 1].map((s) => new Arm(R, 'a' + s, '', [s * 30, 38, 22], { L1: 58, L2: 56, T: 17, h: 9, r: 4.2, tool: 'claw4', seed: 3 + s, rest: [s * 34, 24, 2], dir: [0, -1, -0.2], bend: -1 })); S.lamp = R.lamp('eyes', 'base', [0, 0, 0], (L) => { for (const s of [-1, 1]) { L.ball(s * 40, 56, 14.5, 1.6, M.glow(HOTC.amber)); L.box(s * 40, 33, 14.4, 5, 1.2, 0.3, M.glow(HOTC.red), { ch: 0 }); } });
    S.kg = 0; S.open = 0;
  },
  step(S, dt, run) {
    const { R, n } = S, T = run && S.tok(run), c = run && run.cue, t = run ? run.t : 0, busy = S.near(['in', 'in2'], 3.2); let cal = 0, st = 0, want = 0, open = busy ? 1 : 0;
    if (T) {
      const big = T.obj.big, reach = c.has('seize'), P0 = reach && T.d.from ? S.local(T.d.from) : [0, 2, 0], a = c.t('seize'), b = c.t('on'), s = run.name === 'reach_l' ? -1 : 1;
      if (reach) {
        // out of the wall for them: one arm first, then the other; they come up on their toes, and across
        const k = c.k(t, a + 0.25, b), lift = Math.sin(k * Math.PI) * 7, p = [lerp(P0[0], 0, k), lerp(P0[1], 2.4, k) + lift, lerp(P0[2], 0, k)], sh = T.obj.neck / U * 0.86, held = t > a - 0.05 && t < c.t('down') + 0.4;
        p[1] += 1.6 * c.k(t, c.t('open'), c.t('in')); S.put(T, p, { ry: lerp(0, Math.PI, 1 - k * 0), mode: t < a ? 'stand' : 'held', fear: 1, arms: [0.9 + Math.sin(t * 9) * 0.3, 1.0, 0.4, 0.9 - Math.sin(t * 8) * 0.3, 1.0, 0.4], legs: [0.2 + Math.sin(t * 10) * 0.3, -0.4, 0.2 - Math.sin(t * 10) * 0.3, -0.4] });
        S.arms.forEach((A, i) => { const q = i ? 1 : -1, first = q === s, go = t > (first ? 0 : 0.35), y = p[1] + sh; if (go && (held || t < a)) A.to(p[0] + q * 6.4, y, p[2] + (t < a ? -2 : 0), t < a ? (first ? 7 : 5) : 16).aim(-q * 0.75, -0.55, t < a ? -0.5 : 0.1).grip(t > a - 0.06 ? 0.86 : 0); else A.to(q * 34, 26 + Math.sin(S.t + q) * 1.5, 2, 4).aim(0, -1, -0.2).grip(0.2); });
      } else { S.put(T, [0, 2.4 + 1.6 * c.k(t, c.t('open'), c.t('in')), lerp(big ? -30 : -22, 0, smooth(t / 0.9))], { ry: Math.PI, mode: big ? 'stand' : 'sit', fear: 0.7 }); S.arms.forEach((A, i) => { const q = i ? 1 : -1; if (!big && c.has('down') && t > 0.3 && t < c.t('down') + 0.8 && q === (run.seed % 2 ? 1 : -1)) A.to(q * 3, T.obj.h / U + 5, 0, 8).aim(0, -1, 0).grip(0.4); else A.to(q * 30, 30 + Math.sin(S.t * 0.8 + q * 2) * 2, 4 + Math.sin(S.t * 0.5 + i) * 2, 3).aim(q * 0.2, -1, -0.2).grip(0.15 + 0.1 * Math.sin(S.t + i)); }); }
      cal = c.bump(t, c.t('down') - 0.1, c.t('stamp') - 0.35, 0.5); { const M1 = T.obj.m, hw = M1 ? M1.head.w * M1.s / U : 5, top = 2.4 + T.obj.h / U; S.calW = hw + 1.3; S.calH = big ? top - (M1 ? M1.head.h * M1.s / U * 0.5 : 4) : 2.4 + T.obj.h / U * 0.55; } if (t > c.t('down') + 0.42 && t < c.t('stamp') - 0.4) T.obj.jolt(dt * 1.2); want = t > c.t('read') - 0.5 ? T.d.kg || S.data.shows || 40 : 0; const u = c.t('stamp'); st = t > u - 0.35 && t < u + 0.5 ? 1 - Math.abs(clamp((t - u) / 0.35, -1, 1.4)) * 0.9 : 0; open = Math.max(open, c.k(t, c.t('open'), c.t('in'))); S.topH = T.obj.h / U;
    } else S.arms.forEach((A, i) => { const q = i ? 1 : -1; A.to(q * 33, 30 + Math.sin(S.t * 0.7 + q * 2) * 2.5, 6 + Math.sin(S.t * 0.43 + i) * 3, 2.4).aim(q * 0.15, -1, -0.3 + 0.2 * Math.sin(S.t * 0.6)).grip(0.18 + 0.14 * Math.sin(S.t * 1.1 + i)); });
    S.kg += (want - S.kg) * (1 - Math.exp(-dt * 5)); n.needle.rotation.z = 2.4 - clamp(S.kg / 160) * 4.8 + Math.sin(S.t * 21) * 0.02 * Math.min(1, Math.abs(want - S.kg)); n.plate.position.y = 1.1 - clamp(S.kg / 100) * 0.5;
    { const y0 = lerp(76, (S.calH || 30) + 25.6, smooth(cal * 1.5)), a = Math.asin(clamp((10 - (S.calW || 5)) / 26, -0.5, 0.5)), k = smooth(cal * 2.2 - 1.2); n.calY.position.y = y0; n['cal-1'].rotation.z = lerp(-0.55, a, k); n.cal1.rotation.z = lerp(0.55, -a, k); } n.stampY.position.y = lerp(76, (S.topH || 28) + 5, clamp(st)); S.open += (open - S.open) * (1 - Math.exp(-dt * 3.4)); for (let i = 0; i < 9; i++) n['sh' + i].position.y = Math.min(m(4.3), m(0.24) + i * 7.2 + S.open * 66); for (let i = 0; i < 9; i++) n['sh' + i].visible = n['sh' + i].position.y < m(4.25);
  },
  beat(S, run, what) { if (what === 'seize') { S.sound('clamp', 1); const T = S.tok(run); if (T) T.obj.jolt(0.8); } else if (what === 'on') S.sound('thud', 0.8); else if (what === 'stamp') { S.sound('stamp', 1); S.fire([0, 34, -6], 5, 0.5); } else if (what === 'open') S.sound('shutter', 0.8); else if (what === 'read') S.sound('ratchet', 0.6); else if (what === 'down') S.sound('hydraulic', 0.5); },
};

// ================================================================================================ the rigging gantry
const rigger = {
  make(S) {
    const { R } = S; R.node('base', '', [0, 0, 0], (K) => {
      G.floor(K, 92, 92); for (const a of [-1, 1]) for (const b of [-1, 1]) G.post(K, a * 40, 0, b * 40, 90, 9, M.rust, { haz: 18 }); for (const b of [-1, 1]) { G.beam(K, [-44, 88, b * 40], [44, 88, b * 40], 9, M.rust, { ribs: 7 }); G.beam(K, [b * 40, 88, -40], [b * 40, 88, 40], 9, M.rust, { ribs: 7 }); K.rod([-40, 6, b * 40], [40, 84, b * 40], 1, M.dull); }
      G.beam(K, [-40, 84, 0], [40, 84, 0], 8, M.iron); for (const s of [-1, 1]) { K.box(s * 40, 24, 0, 12, 48, 18, M.old, { ch: 1 }); G.motor(K, s * 40, 54, 0, 6, 14, { r: [0, 0, 0] }); G.gauge(K, s * 33.4, 34, 4, 3, 0.7, { r: [0, -s * Math.PI / 2, 0] }); G.pipe(K, [[s * 40, 62, 6], [s * 40, 82, 6], [s * 18, 82, 6]], 2, M.copper); } K.box(0, 1.2, -16, 26, 0.8, 26, M.dull, { ch: 0.2 });
      G.skull(K, S.R.kit(), 0, 80, -44, 1.5); for (let i = 0; i < 5; i++) K.tube([[-30 + i * 15, 84, 40], [-30 + i * 15, 70 - i % 2 * 8, 41], [-28 + i * 15, 60, 40]], 0.6, M.sinew, { seg: 4 });
    });
    R.lamp('eyes', 'base', [0, 0, 0], (L) => { for (const q of [-1, 1]) L.ball(q * 3.4, 80, -53, 1.2, M.glow(HOTC.red)); });
    S.arms = [-1, 1].map((s) => new Arm(R, 'a' + s, '', [s * 24, 82, 0], { hang: true, L1: 34, L2: 36, T: 14, h: 7, r: 3.8, tool: 'claw3', seed: 5 + s, rest: [s * 22, 46, -6], dir: [0, -1, 0], bend: 1 }));
    // the hook comes down on its chain, round behind them, and feels for the ring
    R.node('trol', '', [0, RAIL, m(0.6)], (K) => { K.box(0, 2, 0, 6, 3, 8, M.iron, { ch: 0.4 }); K.push(0, 1.4, 0, 0, 0, Math.PI / 2); K.lathe([[2.4, 2.2], [-2.4, 2.2]], M.steel, { cap: true }); K.pop(); }); R.node('hk', '', [0, RAIL - 6, m(0.6)], (K) => { K.ball(0, 4.2, 0, 0.9, M.iron); K.tube([[0, 4, 0], [0, 2.6, 1.4], [0, 0.6, 1.8], [0, -0.6, 0.6], [0, -0.4, -1.2]], 0.62, M.steel, { seg: 5 }); }); R.link('trol', [0, 0, 0], 'hk', [0, 5, 0], { kind: 'chain', r: 0.7, n: 40 }); S.gl = S.add(FX.sparks(50, { color: 0x9fd4ff, speed: 2.6, spread: 2.4, life: 0.25 }));
  },
  step(S, dt, run) {
    const { n } = S, T = run && S.tok(run), c = run && run.cue, t = run ? run.t : 0; let hk = [0, RAIL - 6, m(0.6)], zap = 0, own = 1;
    if (T) {
      const C = T.obj, neck = C.neck / U, z0 = -m(1), last = c.n('clamp') - 1, a = c.t('clamp', last), l = c.t('lift'), h = c.t('hook'), le = c.t('let'), fight = c.has('loose'), lo = fight ? c.t('loose') : 1e9, st = fight ? c.t('stun') : 1e9, f = fight && t > lo && t < st, out = fight && t >= st && t < a ? 1 : 0, first = c.t('clamp'), held = t > first && !(t > lo && t < a), one = run.name === 'hook_one' && t > l + 0.8 && t < h - 0.9 ? 1 : 0, ry0 = S.railYaw('in'), end = [0, NECK, m(0.6)], k = c.k(t, l, h - 0.4), spin = run.name === 'hook_turn' ? TAU * c.k(t, l + 0.2, h - 0.5) : 0, ry = ry0 + spin;
      S.one = (S.one || 0) + (one - (S.one || 0)) * Math.min(1, dt * 5);
      // under the arms.  (They go stiff; or they do not: then there is a current for it)
      const arms = (P) => { const w = C.act ? C.act.t : t; for (const [q, l2, s2] of [[P.L, P.l, -1], [P.R, P.r, 1]]) { if (f) { if (s2 > 0) { q[0] = 1.5 + 1.0 * Math.sin(w * 9); q[2] = 0.7; q[3] = 0.7 + 0.6 * Math.cos(w * 9); q[4] = 1.6; } else { q[0] = 0.9; q[2] = 1.0; q[3] = 1.2; } l2[0] = 0.3 + 0.5 * Math.sin(w * 7 + s2); l2[2] = 0.4 + 0.3 * Math.cos(w * 7 + s2); } else if (held) { const free = S.one * (s2 > 0 ? 0 : 1); q[0] = lerp(0.55, 1.4 + Math.sin(w * 6), free); q[1] = 0; q[2] = lerp(1.05, 0.5, free); q[3] = lerp(0.9, 0.5, free) + 0.15 * Math.sin(w * 4 + s2); q[4] = 0.4 + 0.5 * Math.max(0, Math.sin(w * 5 + s2)); } } if (f) { P.c[1] = 0.5 * Math.sin(w * 9); P.n[1] = 0.5; } P.spin = 0; P.up = 0; return out ? 0.05 : undefined; };
      const o = { fear: 1, near: 1, weak: out ? 0.08 : 1, ctl: t > first - 0.02 ? arms : undefined, expr: T.d.k === 'unit' ? [out ? 'seized' : f ? 'gritted' : t < first ? 'worried' : 'scared', 1] : undefined };
      if (t < first) S.put(T, [0, 4, z0], { ry, mode: 'stand', ...o }); else if (t < l) { const lean = f ? 0.1 * Math.sin(t * 9) : 0; S.put(T, [f ? Math.sin(t * 9) * 1.4 : 0, 4, z0], { ry: ry + (f ? 0.3 * Math.sin(t * 9) : 0), rz: lean, rx: out ? -0.12 : 0, mode: 'held', ...o }); } else { const p = mix3(T.at0 && T.at0.r === run ? T.at0.p : [0, 4 + neck * 0.98, z0], [0, NECK + 2 * (1 - c.k(t, h - 0.1, h + 0.25)), m(0.6)], k); S.hang(T, p, { ry, rz: S.one * 0.26, swing: t < le ? 0.45 : 1, hook: t > h, ...o, ctl: t < le ? arms : undefined }); }
      if (t < l) T.at0 = { r: run, p: S.local(C.m && C.big ? nape(C.m, new THREE.Vector3()).applyQuaternion(C.g.quaternion).add(C.g.position) : S.world([0, 4 + neck, z0])) };
      // the claws: on the upper arms, wherever those are
      S.arms.forEach((A, i) => {
        const q = i ? 1 : -1, flip = Math.cos(ry0) < 0 ? -1 : 1, X = q * flip < 0 ? 'L' : 'R', u = q, sh = C.m ? (C.m.arm[X] ? S.at(T, 'shoulder' + X, [0, -2.0, 0]) : S.at(T, 'chest', [q * flip * (C.m.B.chestW * 0.5), C.m.B.chestH * 0.5, 0])) : [q * 4, 4 + neck * 0.86, z0], P = sh, rt = X === 'R', away = f && rt || !rt && S.one > 0.05 && one; if (away) { A.to(u * 27, sh[1] + 15 + Math.sin(t * 5) * 3, -10, 8).aim(-u * 0.4, -0.8, 0.2).grip(0.1); return; }
        const t1 = t < first ? first : fight && rt && t > st && t < a ? a : !rt && one === 0 && run.name === 'hook_one' && t > h - 0.9 && t < h - 0.35 ? h - 0.35 : null; if (t1 !== null) A.by(P[0] + u * 0.8, P[1] + 0.4, P[2], t1 - t, 'c' + t1 + i, 5).aim(-u * 0.8, -0.5, 0.15).grip(0); else if (t < le) A.to(P[0] + u * 0.4, P[1] + 0.2, P[2], 70).aim(-u * 0.8, -0.5, 0.15).grip(0.9); else A.to(u * 25, 50 + Math.sin(S.t + q) * 2, -2, 4).aim(-u * 0.1, -1, 0).grip(0.1);
      });
      // the hook: down behind them, in under the hair, and up
      own = t < h ? 1 : 0; const ringN = C.m && C.big ? S.local(nape(C.m, new THREE.Vector3()).applyQuaternion(C.g.quaternion).add(C.g.position)) : end, bk = Math.cos(ry0) < 0 ? -1 : 1, k1 = c.k(t, h - 1.7, h - 0.7), k2 = c.k(t, h - 0.62, h - 0.04); hk = mix3([0, RAIL - 6, m(0.6)], [ringN[0], ringN[1] - 1.2, ringN[2] + bk * 6], k1); hk = mix3(hk, [ringN[0], ringN[1], ringN[2] + bk * 0.4], k2); zap = t > st - 0.02 && t < st + 0.5 ? 1 : 0; if (zap) C.jolt(dt * 9);
    } else S.arms.forEach((A, i) => { const q = i ? 1 : -1; A.to(q * (22 + Math.sin(S.t * 0.6 + i) * 3), 42 + Math.sin(S.t * 0.9 + q) * 4, -14 + Math.cos(S.t * 0.5 + i) * 4, 2).aim(q * 0.12, -1, -0.1).grip(0.3 + 0.3 * Math.sin(S.t * 1.3 + i * 2)); });
    n.hk.visible = own > 0; n.hk.position.set(hk[0], hk[1], hk[2]); S.gl.k = zap; if (zap) S.gl.at(S.world([0, 24, -16]), S.dir([0, 0.3, -1]));
  },
  beat(S, run, what) { const T = S.tok(run); if (what === 'clamp') { S.sound('clamp', 1); if (T) T.obj.jolt(0.7); } else if (what === 'loose') { S.sound('wrench', 1); S.fire([14, 44, -14], 12, 1); } else if (what === 'stun') { S.sound('zap', 1); if (T) T.obj.jolt(0.8); S.fire([0, 40, -12], 16, 1); } else if (what === 'lift') S.sound('winch', 0.9); else if (what === 'hook') { S.sound('clank', 1); S.sound('snap', 0.7); if (T) T.obj.jolt(1); } else if (what === 'let') S.sound('hydraulic', 0.5); },
};

// ================================================================================================ the strap table
const strapper = {
  make(S) {
    const { R } = S; R.node('base', '', [0, 0, 0], (K) => {
      K.box(0, 6.5, 0, 40, 13, 40, M.old, { ch: 1 }); K.box(0, 13.6, 0, 42, 1.4, 42, M.dull, { ch: 0.4 }); for (const s of [-1, 1]) K.box(0, 7, s * 20.4, 30, 5, 0.6, M.haz, { ch: 0.1 }); K.box(-18, 38, 0, 8, 52, 12, M.rust, { ch: 0.8 }); G.spine(K, [-13, 16, 0], [-13, 62, 0], 2.6, 0); G.skull(K, R.kit(), -12, 60, 0, 1.2, { r: [0, -Math.PI / 2, 0] });
      K.box(4, 62, 0, 40, 5, 9, M.iron, { ch: 0.6 }); for (let i = 0; i < 5; i++) K.tube([[-4 + i * 5, 60, 5], [-4 + i * 5, 50, 6 + i], [-5 + i * 5, 46 - i, 5]], 0.8, fin('#4a2a1a', { k: KIND.cloth, gloss: 0.2, pat: [PAT.leather, 0, 0, 0] }), { seg: 4, flat: [0.5, 1.6] }); for (const s of [-1, 1]) { K.rod([18, 14, s * 16], [18, 60, s * 6], 1.6, M.rust); }
    });
    R.lamp('eyes', 'base', [0, 0, 0], (L) => { for (const q of [-1, 1]) L.ball(-4.8, 60, q * 2.7, 1.0, M.glow(HOTC.amber)); L.box(4, 59, 0, 26, 0.6, 3, M.glow('#ffd9a0'), { ch: 0 }); });
    S.arms = [[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b], i) => new Arm(R, 'a' + i, '', [4 + a * 12, 60, b * 5], { hang: true, L1: 18, L2: 18, T: 8, h: 4, r: 1.6, tool: i % 2 ? 'jaws' : 'hand', seed: 7 + i, rest: [4 + a * 12, 36, b * 10], bend: 1, hose: i < 2 }));
    // what is drawn round them: two straps, a hand at one end of each and jaws at the other; and the ratchet that comes down on the buckle
    const L = fin('#4a2a1a', { k: KIND.cloth, gloss: 0.2, pat: [PAT.leather, 0, 0, 0] }); S.belt = [0, 1].map((j) => R.hose(S.arms[j * 2].W, [0, -6.6, 0], S.arms[j * 2 + 1].W, [0, -6.6, 0], { r: j ? 0.8 : 0.62, sag: 0, n: 11, f: L, da: [0, 0, 0], db: [0, 0, 0] }));
    S.rat = new Arm(R, 'rat', '', [4, 60, -9], { hang: true, L1: 17, L2: 17, T: 8, h: 4, r: 1.4, tool: 'driver', seed: 13, rest: [2, 40, -15], bend: 1, hose: false });
  },
  step(S, dt, run) {
    const T = run && S.tok(run), c = run && run.cue, t = run ? run.t : 0;
    if (T) {
      const z = t < c.t('set', 0) || !c.has('set') ? lerp(-m(1.1), 0, smooth(t / Math.max(0.5, c.has('set') ? c.t('set') : 1))) : lerp(0, m(1.1), c.k(t, run.dur - 0.7, run.dur)), H = T.obj.h / U, y = 14.4; const has = c.has('one'), W = T.obj.m && !T.obj.big ? T.obj.m.head.w * T.obj.m.s / U : 3.4, ti = c.t('tight'), tg = c.t('tag'), jaw = run.name === 'strap_jaw', blind = run.name === 'strap_blind', turn = has ? c.k(t, 0.1, c.t('set')) * (1 - c.k(t, run.dur - 0.7, run.dur)) : 0, sq = has ? c.bump(t, ti, tg, 0.2) : 0;
      S.put(T, [0, y, z], { ry: Math.PI * (1 - turn), mode: 'sit', fear: 0.8, expr: has ? (t > ti && t < tg ? ['agony', 1] : t > c.t('one') ? ['gritted', 0.9] : ['scared', 1]) : undefined }); if (T.obj.cr) T.obj.wear(!has ? 1 : t > ti + 0.35 ? (blind ? 2 : jaw ? 3 : 1) : 0); if (sq > 0.2) T.obj.jolt(dt * 5);
      S.arms.forEach((A, i) => { const a = i % 2 ? 1 : -1, b = i < 2 ? -1 : 1; if (!c.has('one')) { A.to(a * 6, y + 5, z + b * 5, 7).aim(-a * 0.4, -1, 0).grip(0.6); return; } const u = c.t(i < 2 ? 'one' : 'two'), hold = c.k(t, u - 0.55, u + 0.1), pull = c.bump(t, ti, tg, 0.22), jerk = pull * Math.max(0, Math.sin((t - ti) * 13)); const Y = y + 2.4 + (i < 2 ? (jaw ? 0.36 : 0.14) : blind ? 0.56 : 0.86) * (H - 2.8); if (t > u - 0.8 && t < tg) A.to(a * lerp(13, W + 2.6 + pull * 2.4 + jerk * 1.5, hold), Y + (1 - hold) * 7, z + lerp(b * 12, i < 2 ? 1.5 : 2.6, hold), t < u ? 9 : 16).aim(-a, -0.25, lerp(-b * 0.4, 0.2, hold)).grip(1); else A.to(4 + a * 12, 38 + Math.sin(S.t * 1.4 + i) * 2, b * 10, 5).aim(0, -1, 0).grip(0.1); });
      S.belt.forEach((h, j) => { const u = has ? c.t(j ? 'two' : 'one') : 1e9, on = t > u - 0.9 && t < ti + 0.36, k = c.k(t, u - 0.5, u + 0.1), D = -(W + 3.4) * lerp(0.6, 1.12, k); h.mesh.visible = on; h.da[2] = h.db[2] = D; h.sag = lerp(-6, 0, k); });
      { const u = ti, go = has && t > u - 0.7 && t < tg + 0.1; if (go) S.rat.to(0, y + H * 0.5, z - W - 1.2, 10).aim(0, -0.35, 1).twist(t > u ? (t - u) * 9 : 0); else S.rat.to(2, 40, -15, 4).aim(0, -1, 0.2).twist(0); }
    } else { S.belt.forEach((h) => { h.mesh.visible = false; }); S.rat.to(2 + Math.sin(S.t * 0.8) * 3, 40 + Math.sin(S.t * 1.3) * 2, -14, 2).aim(0, -1, 0.2).twist(0); }
    if (!T) S.arms.forEach((A, i) => { const a = i % 2 ? 1 : -1, b = i < 2 ? -1 : 1; A.to(4 + a * (9 + Math.sin(S.t * 0.9 + i * 2) * 3), 36 + Math.sin(S.t * 1.2 + i) * 3, b * (8 + Math.cos(S.t * 0.7 + i) * 3), 2.4).aim(a * 0.1, -1, 0).grip(0.4 + 0.4 * Math.sin(S.t * 1.7 + i)); });
  },
  beat(S, run, what) { if (what === 'one' || what === 'two') S.sound('strap', 0.7); else if (what === 'tight') { S.sound('ratchet', 0.8); const T = S.tok(run); if (T) T.obj.jolt(0.3); } else if (what === 'tag') S.sound('stamp', 0.6); },
};

// ================================================================================================ the turnout
const CLOTH = ['#7083cc', '#8a3a34', '#c9b48a', '#3f5a48', '#d8d0c0', '#5a4a6a', '#a87a3a'];
const turnout = {
  make(S) {
    const { R } = S; R.node('base', '', [0, 0, 0], (K) => {
      G.floor(K, 92, 62); for (const a of [-1, 1]) for (const b of [-1, 1]) G.post(K, a * 40, 0, b * 24, 92, 8, M.rust, { haz: 18 }); for (const b of [-1, 1]) G.beam(K, [-44, 90, b * 24], [44, 90, b * 24], 8, M.rust, { ribs: 7 });
      for (const s of [-1, 1]) { K.box(s * 40, 28, 0, 15, 56, 38, M.old, { ch: 1.2 }); K.box(s * 32, 26, 0, 1, 40, 30, withPat(M.iron, [PAT.vent, 12, 0.8, 0]), { ch: 0.2 }); for (let i = 0; i < 4; i++) K.box(s * 31.6, 50, -11 + i * 7.4, 1.4, 4, 5, i % 2 ? M.brass : M.dull, { ch: 0.3 }); G.pipe(K, [[s * 38, 56, 0], [s * 38, 78, 0], [s * 41.6, m(5.4), 0]], 4.6, s < 0 ? M.rust2 : M.copper); G.funnel(K, [[82, 9, 9, s * 24, 0], [70, 5, 5, s * 24, 0]], M.dull, {  }); G.pipe(K, [[s * 24, 80, 0], [s * 30, 88, 0], [s * 40, m(5.4), 0]], 4.2, s < 0 ? M.rust2 : M.copper); K.text(s < 0 ? 'BURN' : 'KEEP', s * 24, 78, -9, 0.6, s < 0 ? M.red : M.cream); }
      G.drain(K, 0, 0, 24, 20);
    });
    // rollers that turn them, at the hips; hooks on arms that go through everything
    for (const s of [-1, 1]) { R.node('rolA' + s, '', [s * 30, 40, 8], (K) => { K.box(s * -5, 0, 0, 12, 3, 3, M.iron, { ch: 0.4 }); }); R.node('rol' + s, 'rolA' + s, [s * -12, 0, 0], (K) => { K.lathe([[7, 2.6], [6, 3.4], [-6, 3.4], [-7, 2.6]], withPat(M.rubber, [PAT.rib, 1.6, 0.6, 0]), { cap: true }); }); R.link('base', [s * 33, 34, 14], 'rolA' + s, [s * -2, -1, 0], { r: 1.2, len: 8 }); }
    S.arms = [[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b], i) => new Arm(R, 'a' + i, '', [a * 31, i < 2 ? 58 : 20, b * 12], { L1: 24, L2: 24, T: 10, h: 5, r: 2.2, tool: i % 2 ? 'claw3' : 'hand', seed: 11 + i, rest: [a * 24, i < 2 ? 56 : 30, b * 14], bend: i < 2 ? -1 : 1, hose: i < 2 }));
    // what one of them has just taken
    S.bits = S.arms.map((A, i) => R.node('bit' + i, A.W, [0, -A.T - 1, 0], (K) => { const r = seeded(i + 3); for (let j = 0; j < 3; j++) K.box((r() - 0.5) * 2, -1 - j * 1.6, (r() - 0.5) * 2, 4.6 - j, 2.2, 3.4, fin(CLOTH[(i * 2 + j) % CLOTH.length], { k: KIND.cloth, gloss: 0.06 }), { ch: 0.5, r: [r(), r(), r()] }); })); S.bits.forEach((b) => { b.visible = false; }); R.lamp('ind', 'base', [0, 0, 0], (L) => { for (const s of [-1, 1]) L.box(s * 24, 74, -8.6, 8, 1, 0.4, M.glow(s < 0 ? HOTC.red : HOTC.green), { ch: 0 }); });
  },
  step(S, dt, run) {
    const { n } = S, T = run && S.tok(run), c = run && run.cue, t = run ? run.t : 0; let rol = 0;
    if (T) {
      const spins = run.name === 'strip_spin', takes = c.all('take'), first = takes.length ? takes[0][0] : 1e9, sk = c.t('shake'), ry = Math.PI + (spins ? smooth((t - 0.6) / (run.dur - 1.6)) * TAU * 2 : 0.5 * Math.sin(t * 1.1)), H = T.obj.neck / U; S.hang(T, [0, NECK, 0], { ry, fear: 0.75 }); rol = c.bump(t, 0.6, run.dur - 0.8, 0.5); const shake = c.bump(t, sk, sk + 0.9, 0.15); if (shake > 0.4) T.obj.jolt(dt * 6);
      S.arms.forEach((A, i) => {
        const a = i % 2 ? 1 : -1, b = i < 2 ? -1 : 1; let done = false;
        for (let j = i; j < takes.length; j += 4) { const u = takes[j][0]; if (t < u - 0.95 || t > u + 1.05) continue; const r = seeded(run.seed + j * 7), y = NECK - H * (0.12 + r() * 0.66), side = r() < 0.55 ? -1 : 1; if (t < u) A.to((r() - 0.5) * 6 + a * 2.4, y, b * 4.6, 9).aim(-a * 0.7, -0.2, -b * 0.7).grip(clamp((t - u + 0.16) / 0.14)); else A.to(side * 24, 86, 0, 6.5).aim(0, 1, 0).grip(t < u + 0.72 ? 1 : 0); S.bits[i].visible = t > u - 0.02 && t < u + 0.78; done = true; break; }
        if (done) return; S.bits[i].visible = false; if (shake > 0.05 && i > 1) { A.to(a * 4.4 + Math.sin(t * 22) * 2, NECK - H * 0.9, 0, 14).aim(-a, 0.2, 0).grip(1); return; }
        const pat = !takes.length || t < first; if (pat) A.to(a * 5.6, NECK - H * (0.24 + 0.5 * Math.abs(Math.sin(t * 1.7 + i))), b * 5, 7).aim(-a, -0.2, -b * 0.5).grip(0.4 + 0.3 * Math.sin(t * 9 + i)); else A.to(a * 19, (i < 2 ? 56 : 34) + Math.sin(S.t * 1.5 + i) * 3, b * 13, 5).aim(-a * 0.5, -0.6, -b * 0.4).grip(0.2);
      });
    } else S.arms.forEach((A, i) => { const a = i % 2 ? 1 : -1, b = i < 2 ? -1 : 1; S.bits[i].visible = false; A.to(a * (21 + Math.sin(S.t * 0.8 + i) * 3), (i < 2 ? 54 : 30) + Math.sin(S.t * 1.1 + i * 2) * 3, b * 14, 2).aim(-a * 0.4, -0.8, 0).grip(0.3 + 0.3 * Math.sin(S.t * 2.2 + i * 1.4)); });
    for (const s of [-1, 1]) { n['rolA' + s].position.x = s * lerp(30, 20, rol); n['rol' + s].rotation.y += dt * (2 + rol * 6) * S.on * s; }
  },
  beat(S, run, what, arg) { void arg; if (what === 'take') { S.sound('rip', 0.7); const T = S.tok(run); if (T) T.obj.jolt(0.25); } else if (what === 'shake') { S.sound('rattle', 1); } else if (what === 'none') S.sound('hydraulic', 0.5); else if (what === 'pat') S.sound('servo', 0.5); },
};

// ================================================================================================ the rag burner
const burner = {
  make(S) {
    const { R } = S; R.node('base', '', [0, 0, 0], (K) => {
      K.box(0, 3, 4, 32, 6, 40, M.iron, { ch: 0.8 }); K.lathe([[62, 5], [58, 8], [48, 13.4], [20, 15.6], [6, 15]], M.rust2, { cap: true, sides: 12 }); K.push(0, 0, 0); K.pop(); for (let i = 0; i < 6; i++) K.ring(0, 12 + i * 8, 0, 15.4 - Math.max(0, i - 3) * 1.6, 0.8, M.iron); G.pipe(K, [[0, 60, 0], [0, 96, 0]], 5, M.rust); for (const s of [-1, 1]) K.tube([[s * 13, 50, 6], [s * 19, 36, 8], [s * 17, 16, 10], [s * 12, 7, 12]], 1.6, M.sinew, { seg: 5 });
      G.skull(K, R.kit(), 0, 52, -10, 1.3); K.lathe([[34, 8.4, 3, 0, -13.6], [14, 8.4, 3, 0, -14.4]], M.iron); G.gauge(K, 11, 40, -11, 2.6, 0.8, { r: [0, -0.6, 0] });
    });
    R.lamp('fire', 'base', [0, 0, 0], (L) => { L.box(0, 24, -13.4, 13, 17, 2, M.glow('#ff7a24')); L.box(0, 21, -14.2, 9, 10, 1, M.glow('#ffd070')); for (const q of [-1, 1]) L.ball(q * 3, 52, -18, 1.1, M.glow(HOTC.red)); });
    R.node('door', '', [-8, 24, -15.2], (K) => { K.box(8, 0, 0, 17, 20, 2, M.rust, { ch: 0.8 }); for (let i = 0; i < 5; i++) K.box(8, 6 - i * 3.2, -0.9, 11, 1.4, 0.6, M.black, { ch: 0 }); K.ball(15, 0, -2, 1.6, M.brass); K.box(0.4, 7, -0.4, 2, 3, 3, M.iron); K.box(0.4, -7, -0.4, 2, 3, 3, M.iron); }); S.heat = 0.35; S.sp = S.add(FX.sparks(30, { speed: 2.2, spread: 0.8, life: 0.9 })); S.sm = S.add(FX.steam(14, 0x5a5048, { size: 0.4, speed: 0.8, alpha: 0.3 })); S.fl = S.add(FX.flame(26, { r: 0.24, h: 0.9, size: 0.36, life: 0.6 }));
  },
  step(S, dt, run) { const { n, R } = S, T = run && S.tok(run), t = run ? run.t : 0; let want = 0.35 + 0.1 * Math.sin(S.t * 3) + 0.05 * Math.sin(S.t * 11), open = 0; if (T) { open = run.cue.bump(t, 0.35, 1.7, 0.3); const k = smooth((t - 0.5) / 0.7); S.put(T, [0, lerp(30, 24, k), lerp(-30, -4, k)], { rx: -k * 1.1, hide: t > 1.25 }); if (t > 1) want = 1 - clamp((t - 2.6) / 1.8) * 0.6; } S.heat += (want * S.on - S.heat) * (1 - Math.exp(-dt * 6)); R.lit('fire', S.heat); n.door.rotation.y = -open * 1.9; S.fl.k = open * S.heat * 0.9; S.fl.at(S.world([0, 18, -15])); S.fl.wind(...S.dir([0, 0, -0.5 * open]).toArray()); S.sp.k = open * 0.8 * S.heat; S.sp.at(S.world([0, 24, -16]), S.dir([0, 0.5, -1])); S.sm.k = S.near_ ? 0.35 + S.heat * 0.5 : 0; S.sm.at(S.world([0, 97, 0])); S.hot([0, 24, -20], open * S.heat * 0.9); },
  beat(S, run, what) { if (what === 'in') S.sound('door', 0.7); else if (what === 'catch') { S.sound('whoosh', 0.9); S.fire([0, 26, -16], 14, 1); } },
};

// ================================================================================================ the bleeder
const COOL = '#3fb8a8';
const bleeder = {
  make(S) {
    const { R } = S; R.node('base', '', [0, 0, 0], (K) => {
      G.floor(K, 92, 46); for (const s of [-1, 1]) { K.box(s * 40, 48, 0, 15, 96, 46, M.old, { ch: 1.2 }); G.spine(K, [s * 32, 8, 17], [s * 32, 88, 17], 3, 0); K.box(s * 32, 12, 0, 6, 2, 40, M.iron, { ch: 0.3 }); K.box(s * 32, 42, 0, 6, 2, 40, M.iron, { ch: 0.3 }); for (let i = 0; i < 4; i++) { const z = -15 + i * 9; K.lathe([[43, 1.6, 1.6, s * 32, z], [40, 3.6, 3.6, s * 32, z]], M.brass, { cap: true }); K.tube([[s * 32, 43, z], [s * 32, 50, z], [s * 35, 56, z * 0.6], [s * 36, 62, 0]], 0.7, M.hose, { seg: 4 }); } G.gauge(K, s * 31.8, 58, -12, 3, 0.4, { r: [0, s * -Math.PI / 2, 0] }); }
      G.beam(K, [-40, 92, 0], [40, 92, 0], 9, M.rust, { ribs: 6 }); G.drain(K, 0, 0, 22, 18); K.lathe([[70, 5.4, 5.4, -36, 0], [58, 7, 7, -36, 0]], M.rust, { cap: true });
    });
    // jars: glass, and what is in them, and how much
    S.jars = []; for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { const z = -15 + i * 9; R.node(null, 'base', [s * 32, 13, z], (K) => { K.ring(0, 0.4, 0, 3.6, 0.5, M.iron); K.ring(0, 27, 0, 3.6, 0.5, M.iron); for (let j = 0; j < 4; j++) K.rod([Math.sin(j * 1.57 + 0.78) * 3.7, 0, Math.cos(j * 1.57 + 0.78) * 3.7], [Math.sin(j * 1.57 + 0.78) * 3.7, 27, Math.cos(j * 1.57 + 0.78) * 3.7], 0.25, M.dull); }); const q = R.lamp('cool', 'base', [s * 32, 13.4, z], (L) => { L.lathe([[26, 3.1], [0, 3.1]], M.glow(COOL, 0.75), { cap: true }); }, { k: 0.8 }); q.scale.y = 0.1; S.jars.push(q); }
    // a heart that is only a pump
    R.node('pump', '', [-31, 70, 0], (K) => { K.lathe([[7, 2], [5, 6], [0, 7.4], [-5, 5], [-8, 1.6]], M.sinew, { cap: true }); for (let i = 0; i < 4; i++) K.tube([[0, 6, 0], [Math.sin(i * 1.6) * 6, 10, Math.cos(i * 1.6) * 6], [Math.sin(i * 1.6) * 9, 6, Math.cos(i * 1.6) * 9]], 1, M.sinew, { seg: 4 }); });
    S.arms = [-1, 1].map((s) => new Arm(R, 'a' + s, '', [s * 31, 66, -8], { L1: 20, L2: 20, T: 11, h: 5, r: 2, tool: 'needle', seed: 21 + s, rest: [s * 20, 56, -10], dir: [-s, -0.2, 0.2], bend: -1 })); S.tub = S.arms.map((A, i) => R.hose(A.W, [0, -2, 0], 'pump', [i ? 4 : -3, 4, 0], { r: 0.8, sag: 9, f: M.hose })); S.lv = 0.3; S.drip = S.add(FX.sparks(18, { color: 0x4ad0c0, speed: 0.3, spread: 0.3, life: 0.5, size: 0.03 }));
  },
  step(S, dt, run) {
    const { n } = S, T = run && S.tok(run), c = run && run.cue, t = run ? run.t : 0; let flow = 0;
    if (T) { const H = T.obj.neck / U, high = run.name === 'bleed_high', y = NECK - H * (high ? 0.14 : 0.42), k = c.k(t, c.t('spike') - 0.5, c.t('spike')), out = c.k(t, c.t('seal'), c.t('seal') + 0.5); flow = c.bump(t, c.t('run'), c.t('dry'), 0.4); S.hang(T, [0, NECK, 0], { ry: Math.PI, fear: 0.7 }); S.arms.forEach((A, i) => { const q = i ? 1 : -1, late = run.name === 'bleed_two' && i ? 0.5 : 0, kk = c.k(t, c.t('spike') - 0.5 + late, c.t('spike') + late) * (1 - out), dip = high ? 0 : i * 3; A.to(q * lerp(15, 3.4, kk), y + dip + Math.sin(t * 3) * 0.3 * flow, lerp(-7, -1, kk), 9).aim(-q, high ? -0.6 : -0.15, 0.24); }); S.lv = Math.min(1, S.lv + flow * dt * 0.066); S.drip.k = flow * 0.6; S.drip.at(S.world([(run.seed % 2 ? 1 : -1) * 4, y - 1, -2]), S.dir([0, -1, 0])); void k; }
    else { S.arms.forEach((A, i) => { const q = i ? 1 : -1; A.to(q * 20, 55 + Math.sin(S.t * 0.9 + i) * 2, -10 + Math.sin(S.t * 0.5 + i) * 3, 2.4).aim(-q, -0.4, 0.2); }); S.drip.k = 0; S.lv = Math.max(0.12, S.lv - dt * 0.05); }
    S.jars.forEach((q, i) => { const w = clamp(S.lv * 1.5 - (i % 4) * 0.16); q.scale.y += (Math.max(0.04, w) - q.scale.y) * Math.min(1, dt * 2); }); const b = S.t * (3 + flow * 4), h = (Math.max(0, Math.sin(b)) ** 3) * 0.16 + (Math.max(0, Math.sin(b + 0.9)) ** 5) * 0.1; n.pump.scale.setScalar(1 + h * S.on * (0.4 + flow));
  },
  beat(S, run, what) { const T = S.tok(run); if (what === 'spike') { S.sound('stab', 0.9); if (T) T.obj.jolt(0.8); } else if (what === 'run') S.sound('gurgle', 0.8); else if (what === 'dry') S.sound('suck', 0.7); else if (what === 'seal') { S.sound('zap', 0.4); S.fire([0, 34, -4], 8, 0.7); } },
};

// ================================================================================================ the separator
const separator = {
  make(S) {
    const { R } = S; R.node('base', '', [0, 0, 0], (K) => {
      for (const s of [-1, 1]) { K.box(s * 18, 16, 0, 11, 32, 44, M.old, { ch: 1 }); K.box(s * 18, 48, 0, 8, 32, 9, M.rust, { ch: 0.8 }); G.spine(K, [s * 13, 33, 5], [s * 13, 63, 5], 2, 0); K.box(s * 12.2, 22, 0, 0.8, 9, 36, M.haz, { ch: 0.1 }); G.motor(K, s * 18, 36, 14, 4, 9, { r: [Math.PI / 2, 0, 0] }); } G.beam(K, [-22, 62, 0], [22, 62, 0], 7, M.rust, { ribs: 4 }); G.skull(K, R.kit(), 0, 70, 0, 1.2);
    });
    R.lamp('eyes', 'base', [0, 0, 0], (L) => { for (const q of [-1, 1]) L.ball(q * 2.7, 70, -7.2, 1, M.glow(HOTC.red)); });
    R.node('ring', '', [0, 52, 0], (K) => { K.ring(0, 0, 0, 9.4, 1.5, M.steel); for (let i = 0; i < 8; i++) { const a = i / 8 * TAU; K.box(Math.sin(a) * 9.4, 0, Math.cos(a) * 9.4, 2.6, 4, 2.6, M.iron, { ch: 0.4, r: [0, a, 0] }); } }); S.iris = []; for (let i = 0; i < 8; i++) { const a = i / 8 * TAU, q = R.node(null, 'ring', [Math.sin(a) * 9, 0, Math.cos(a) * 9], null, { r: [0, a, 0] }); S.iris.push(R.node(null, q, [0, 0, 0], (K) => { K.box(0, 0, -3.4, 3.6, 0.7, 7, M.chrome, { ch: 0.2, b: [1, 1] }); K.box(0, 0.5, -0.4, 2, 1, 2, M.brass); })); }
    R.node('low', '', [0, 26, 0], (K) => { K.ring(0, 0, 0, 10, 1.4, M.rust); for (let i = 0; i < 6; i++) { const a = i / 6 * TAU; K.box(Math.sin(a) * 8.4, 0, Math.cos(a) * 8.4, 2, 5, 4, M.rubber, { ch: 0.4, r: [0, a, 0] }); } }); for (const s of [-1, 1]) { R.link('base', [s * 13, 58, -8], 'ring', [s * 9.6, 0, -2], { r: 1.1, len: 8 }); R.link('base', [s * 14, 14, 0], 'low', [s * 10, 0, 0], { r: 1.1, len: 6 }); }
  },
  step(S, dt, run) {
    const { n } = S, T = run && S.tok(run), c = run && run.cue, t = run ? run.t : 0; let shut = 0, ringY = 54, low = 24, turn = 0;
    if (T) { if (!c.has('grip')) { S.put(T, [0, 14.4, 0], { ry: Math.PI, mode: 'sit' }); shut = 0.75 + 0.25 * Math.sin(t * 30); ringY = 14.4 + T.obj.h / U + 9; } else { const off = c.t('off'), B = S.toks((x) => x.at[0] === 's' && x.at[1] === S.id && x.at[2] === 'held')[0], neck = T.obj.big ? T.obj.neck / U : 0; shut = c.bump(t, c.t('grip'), run.dur - 0.7, 0.35); ringY = lerp(54, 14.4 + 24, shut); low = lerp(24, 28, shut); turn = c.k(t, c.t('turn'), off) * 1.57; if (t < off && T.obj.big) S.put(T, [0, 14.4 + 23 - neck, 0], { ry: Math.PI, mode: 'held', arms: [0.2, 0.2, 0.4, 0.2, 0.2, 0.4], body: turn, fear: 1 }); else { S.put(T, [0, 14.4 + 23 + 5 * c.k(t, off, off + 0.5) - 23 * c.k(t, c.t('by'), run.dur), lerp(0, 4, c.k(t, c.t('by'), run.dur))], { ry: Math.PI, mode: 'sit', fear: 1 }); if (B) S.put(B, [0, 14.4 + 6 - 6 * c.k(t, off, off + 0.4), 0], { ry: Math.PI + turn, mode: 'lie' }); } } }
    n.ring.position.y += (ringY - n.ring.position.y) * Math.min(1, dt * 8); n.low.position.y += (low - n.low.position.y) * Math.min(1, dt * 8); n.low.rotation.y = turn; for (const q of S.iris) q.position.z = -lerp(-1, 3.6, shut);
  },
  beat(S, run, what) { if (what === 'grip') S.sound('clamp', 0.8); else if (what === 'turn') S.sound('winch', 0.7); else if (what === 'off') { S.sound('snap', 1); S.fire([0, 36, 0], 14, 1); } },
};

// ================================================================================================ the assessor
const assessor = {
  make(S) {
    const { R } = S; R.node('base', '', [0, 0, 0], (K) => {
      G.floor(K, 92, 46); for (const s of [-1, 1]) { K.box(s * 40, 48, 0, 15, 96, 44, M.old, { ch: 1.4 }); for (let i = 0; i < 6; i++) K.box(s * 32.4, 14 + i * 13, 0, 1.6, 8, 32, withPat(M.iron, [PAT.vent, 5, 0.8, 0]), { ch: 0.2 }); G.loom(K, [s * 34, 92, 16], [s * 34, 6, 16], 5, 0.7, { sag: 0, w: 3, seed: 6 + s }); } G.beam(K, [-40, 94, 0], [40, 94, 0], 10, M.rust, { ribs: 7 }); K.box(0, 104, -8, 34, 16, 6, M.iron, { ch: 0.8 }); K.box(0, 104, -11.2, 30, 12, 0.6, M.black, { ch: 0.2 }); for (const a of [0, 1, 2]) { const q = a / 3 * TAU + 0.5; K.rod([Math.sin(q) * 24, 2, Math.cos(q) * 17], [Math.sin(q) * 24, 92, Math.cos(q) * 17], 1, withPat(M.chrome, [PAT.rib, 0.8, 0.6, 0])); }
    });
    R.node('ring', '', [0, 78, 0], (K) => { K.ring(0, 0, 0, 20, 2.2, M.iron, { Rz: 15 }); K.ring(0, 2.6, 0, 20, 0.7, M.brass, { Rz: 15 }); for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; K.box(Math.sin(a) * 19, 0, Math.cos(a) * 14.4, 3.4, 5, 3.4, M.old, { ch: 0.5, r: [0, a, 0] }); K.lathe([[0.9, 1.5], [-0.9, 1.9]].map(([y, r]) => [y, r, r, Math.sin(a) * 17, Math.cos(a) * 12.6]), M.brass); } for (const a of [0, 1, 2]) { const q = a / 3 * TAU + 0.5; K.lathe([[3, 2.4, 2.4, Math.sin(q) * 24, Math.cos(q) * 17], [-3, 2.4, 2.4, Math.sin(q) * 24, Math.cos(q) * 17]], M.steel, { cap: true }); } });
    R.lamp('lamps', 'ring', [0, 0, 0], (L) => { for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; L.ball(Math.sin(a) * 16.6, 0, Math.cos(a) * 12.2, 1.2, M.glow('#a8fff0')); } }); S.let = {}; for (const g of 'ABCDE') { S.let[g] = R.lamp('L' + g, 'base', [0, 104, -11.7], (L) => { L.text(g, 0, 0, 0, 2.1, M.glow(g < 'C' ? HOTC.green : g < 'D' ? HOTC.amber : HOTC.red)); }, { k: 0 }); }
    S.eye = new Arm(R, 'eye', '', [0, 92, 14], { hang: true, L1: 20, L2: 18, T: 8, h: 4, r: 1.8, tool: 'nozzle', seed: 31, rest: [0, 62, -16], dir: [0, -0.3, 1], bend: 1 });
  },
  step(S, dt, run) {
    const { n, R } = S, T = run && S.tok(run), c = run && run.cue, t = run ? run.t : 0; let y = 80, k = 0.15, L = null;
    if (T) { const H = T.obj.h / U, top = NECK + 8, bot = NECK - T.obj.neck / U, a = c.t('down'), b = c.t('read'), u = run.name === 'scan_twice' ? Math.abs(((clamp((t - a) / (b - a + 1.2)) * 2 + 1) % 2) - 1) : run.name === 'scan_slow' ? 1 - clamp((t - a) / (b - a + 1.4)) : keys(t, [[a, 1], [(a + b) / 2, 0], [b + 0.8, 1]]); y = lerp(bot, top, u); k = c.bump(t, a, b + 1.2, 0.4); S.hang(T, [0, NECK, 0], { ry: Math.PI + 0.3 * Math.sin(t), fear: 0.6 }); const sc = T.obj.fx.uScan.value; if (k > 0.3) { const w = S.world([0, y, 0]); sc.set(0, 1, 0, w.y); } else sc.set(0, 0, 0, 0); if (t > c.t('letter')) L = T.d.grade; S.eye.to(Math.sin(t * 1.4) * 8, y + 4, -17, 6).aim(-Math.sin(t * 1.4) * 0.4, -0.2, 1); void H; if (t > run.dur - 0.1) sc.set(0, 0, 0, 0); } else S.eye.to(Math.sin(S.t * 0.4) * 9, 64 + Math.sin(S.t * 0.7) * 4, -14, 2).aim(0, -0.5, 0.8);
    n.ring.position.y += (y - n.ring.position.y) * Math.min(1, dt * 7); R.lit('lamps', k); for (const g in S.let) { S.let[g].visible = g === (L || (run ? '' : S.data.shows)); R.lit('L' + g, g === L ? 1 : 0.3); }
  },
  beat(S, run, what) { if (what === 'down') S.sound('scan', 0.8); else if (what === 'letter') { S.sound('buzzer', 0.7); } },
};

// ================================================================================================ the peeler
const peeler = {
  make(S) {
    const { R } = S; R.node('base', '', [0, 0, 0], (K) => {
      G.floor(K, 92, 62); for (const s of [-1, 1]) { K.box(s * 34, 46, 0, 26, 92, 60, M.rust2, { ch: 2 }); for (let i = 0; i < 7; i++) K.ring(s * 34, 8 + i * 13, 0, 15, 1, M.iron, { Rz: 32 }); G.pipe(K, [[s * 44, 10, -24], [s * 44, 98, -24], [s * 20, 104, -24], [s * 20, 104, 10]], 3, M.copper); K.box(s * 20.6, 46, 0, 1, 80, 44, withPat(M.dull, [PAT.perf, 40, 3, 0]), { ch: 0.2 }); for (let i = 0; i < 6; i++) K.lathe([[0, 0.9], [-2.4, 1.6]].map(([y, r]) => [y, r]), M.brass); G.gauge(K, s * 34, 62, -31, 4, 0.85); }
      K.box(0, 97, 0, 94, 9, 60, M.old, { ch: 1.4 }); K.text('MIND THE BRUSHES', 0, 97, -30.6, 0.55, M.cream); G.drain(K, 0, 0, 34, 44); for (let i = 0; i < 4; i++) K.tube([[-24 + i * 16, 92, -28], [-26 + i * 16, 84, -33], [-22 + i * 16, 76, -31]], 1.4, M.sinew, { seg: 4 });
    });
    // (doors one can see in by: bars, wire behind them, and the wipers that keep it clean for whoever is watching)
    for (const z of [-1, 1]) for (const s of [-1, 1]) R.node('d' + z + s, '', [s * 11, 46, z * 29], (K) => { const P = withPat(M.rust, [PAT.rivet, 6, 0, 0]); K.box(0, 34.5, 0, 22, 23, 2.6, P, { ch: 0.6 }); K.box(0, -36, 0, 22, 20, 2.6, P, { ch: 0.6 }); K.box(s * -10, -1.5, 0, 2, 49, 2.6, M.haz, { ch: 0.2 }); K.box(s * 8, -1.5, 0, 6, 49, 2.6, P, { ch: 0.4 }); G.cage(K, s * -2, -1.5, z * -0.4, 14, 49, { p: 1.9 }); for (let i = 0; i < 6; i++) K.box(s * -2, -20.5 + i * 7.6, z * 1.1, 14.6, 1.1, 1.1, M.iron, { ch: 0.2 }); for (const y of [30, 38, -32, -40]) K.box(0, y, z * 1.6, 19, 2, 0.8, M.iron, { ch: 0.2 }); K.box(s * -6, 24.6, z * 2, 3, 3, 1.4, M.brass, { ch: 0.3 }); });
    // what does the face: a round brush on an arm out of the roof
    S.fa = new Arm(R, 'fa', '', [15, 90, -16], { hang: true, L1: 27, L2: 25, T: 8, h: 5, r: 2, seed: 41, rest: [12, 68, -18], dir: [0, -0.4, 1], bend: 1, hose: true }); S.fb = R.node('fb', S.fa.W, [0, -6.4, 0], (K) => { K.lathe([[1.2, 1], [0.6, 4], [-1.4, 4.3], [-1.8, 1]], fin('#8a8070', { k: KIND.hair, gloss: 0.2, pat: [PAT.fur, 0, 0, 0] }), { cap: true, disp: (a) => 0.9 + 0.1 * Math.sin(a * 7) }); K.lathe([[2.6, 1.6], [0.6, 2.2]], M.iron, { cap: true }); });
    S.br = []; for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { const q = R.node('br' + s + i, '', [s * 14, 26 + i * 17, (i % 2 ? 1 : -1) * 8], (K) => { K.lathe([[9, 1], [8.4, 4.4], [-8.4, 4.4], [-9, 1]], fin('#7a7264', { k: KIND.hair, gloss: 0.2, pat: [PAT.fur, 0, 0, 0] }), { cap: true, disp: (a, t) => 0.86 + 0.14 * Math.sin(a * 9 + t * 40) }); K.rod([0, -12, 0], [0, 12, 0], 0.9, M.chrome); }); S.br.push(q); }
    S.st = [-1, 1].map((s) => S.add(FX.steam(26, 0xd8d0c4, { speed: 2.2, size: 0.42, alpha: 0.5, spread: 0.4 }))); S.ex = S.add(FX.steam(20, 0xbfb6a8, { speed: 1.4, size: 0.6, alpha: 0.34 })); S.sp = S.add(FX.sparks(50, { speed: 1.6, spread: 2 })); S.open = 1; S.v = 0; R.lamp('glo', 'base', [0, 0, 0], (L) => { for (const s of [-1, 1]) L.box(s * 19.8, 46, 0, 0.5, 60, 30, M.glow('#ff6a2a', 0.6), { ch: 0 }); }, { k: 0.1 });
  },
  step(S, dt, run) {
    const { n, R } = S, T = run && S.tok(run), c = run && run.cue, t = run ? run.t : 0, peel = !!(c && c.has('shut')); let open = 1, hot = 0, v = 0.3, face = 0;
    if (T) { open = peel ? 1 - c.bump(t, c.t('shut') + 0.35, c.t('open') + 0.1, 0.4) : 1; hot = peel ? c.bump(t, c.t('hot'), c.t('open') - 0.3, 0.5) : 0; v = peel ? 1 + 12 * c.bump(t, c.t('brush'), c.t('open') - 0.8, 0.6) : 0.5; const f = peel ? c.t('face') : 0, op = peel ? c.t('open') : 0, b0 = peel ? c.t('hot') : 0, to = peel ? c.k(t, f - 0.5, f + 0.1) * (1 - c.k(t, op - 0.7, op - 0.1)) : 0; face = peel ? c.bump(t, f, op - 0.5, 0.45) : 0;
      // round and round between the brushes; then still, and turned to whoever is at the bars, for the face
      S.hang(T, [0, NECK, 0], { ry: Math.PI + (peel ? smooth((t - b0) / Math.max(0.5, f - 0.4 - b0)) * TAU * 2 + Math.PI * c.k(t, f - 0.5, f + 0.1) + Math.PI * c.k(t, op - 0.7, op - 0.1) : 0), fear: 1, swing: 1 - to * 0.7, expr: peel && t > b0 ? [face > 0.3 ? 'agony' : t > f - 0.5 ? 'pleading' : 'gritted', 1] : undefined, ctl: to > 0.05 ? (P) => { P.n[0] = lerp(P.n[0], -0.1, to); P.n[1] *= 1 - to; P.spin *= 1 - to; } : undefined }); if (peel && v > 5) T.obj.jolt(dt * (5 + face * 6)); const hd = S.at(T, 'head', [0, T.obj.m && T.obj.m.head ? T.obj.m.head.h * 0.45 : 3, 0]), w = t - f; if (face > 0.02) S.fa.to(hd[0] + Math.sin(w * 5) * 2.4 * face, hd[1] + Math.cos(w * 3.4) * 2 * face, hd[2] - lerp(12, 5.4, face), 12).aim(0, -0.12, 1); }
    if (!(face > 0.02)) S.fa.to(12 + Math.sin(S.t * 0.6) * 3, 68 + Math.sin(S.t * 0.9) * 2, -18, 3).aim(0, -0.5, 1); n.fb.rotation.y += dt * (1 + 34 * face) * S.on;
    S.open += (open - S.open) * Math.min(1, dt * 6); for (const z of [-1, 1]) for (const s of [-1, 1]) { n['d' + z + s].position.x = s * lerp(11, 33, S.open); n['d' + z + s].position.z = z * (29 + S.open * 3); } S.v += (v * S.on - S.v) * Math.min(1, dt * 3); S.br.forEach((q, i) => { const s = i < 3 ? -1 : 1; q.rotation.y += dt * S.v * 2 * s; const w = clamp((S.v - 1) / 9); q.position.x = s * lerp(16, 8.6, w * (1 - face * 0.7)); q.position.y = 26 + (i % 3) * 17 + Math.sin(S.t * 2.3 + i * 2.1) * 8 * w; }); S.st.forEach((q, i) => { const s = i ? 1 : -1; q.k = hot; q.at(S.world([s * 18, 52, 0]), S.dir([-s, 0.1, 0])); }); S.ex.k = hot * 0.9 + (peel && t > c.t('open') ? 1 : 0); S.ex.at(S.world([0, 88, -30]), S.dir([0, 0.5, -1])); S.sp.k = v > 5 ? 0.8 : 0; if (face > 0.3) S.sp.at(S.world([0, NECK + 3, -5]), S.dir([Math.sin(t * 9), 0.3, -0.6])); else S.sp.at(S.world([0, 40 + Math.sin(t * 2) * 14, 0]), S.dir([0, 0.2, -1])); R.lit('glo', 0.1 + hot * 0.9);
  },
  beat(S, run, what) { if (what === 'shut') S.sound('door', 1); else if (what === 'hot') S.sound('steam', 1); else if (what === 'brush') S.sound('grind', 1, 4); else if (what === 'face') { S.sound('grind', 1, 2.4); S.sound('servo', 0.6); } else if (what === 'open') { S.sound('door', 0.8); S.sound('steam', 0.7); } },
};

// ================================================================================================ the tip
const tip = {
  make(S) {
    const { R } = S; R.node('base', '', [0, 0, 0], (K) => {
      for (const a of [-1, 1]) for (const b of [-1, 1]) G.post(K, a * 27, 0, b * 19, 82, 7, M.rust, { haz: 16 }); for (const b of [-1, 1]) { K.rod([-27, 10, b * 19], [27, 76, b * 19], 0.9, M.dull); G.beam(K, [-30, 82, b * 19], [30, 82, b * 19], 7, M.rust); }
      const h = withPat(M.old, [PAT.rivet, 6, 0, 0]); G.funnel(K, [[158, 32, 24], [118, 31, 23], [92, 17, 13], [78, 11, 10]], h, { c: 0.2 }); K.lathe([[160, 34, 26], [156, 34, 26]], M.haz, { c: 0.2 }); for (let i = 0; i < 3; i++) K.lathe([[124 + i * 11, 32.6, 24.6], [122 + i * 11, 32.6, 24.6]], M.iron, { c: 0.2 }); G.motor(K, 22, 90, -14, 4, 10); G.pipe(K, [[-26, 82, 21], [-26, 150, 27], [-10, 164, 27]], 2.4, M.copper);
      const r = seeded(4); for (let i = 0; i < 14; i++) K.rod([(r() - 0.5) * 40, 146 + r() * 4, (r() - 0.5) * 28], [(r() - 0.5) * 46, 154 + r() * 14, (r() - 0.5) * 32], 1.4 + r(), [M.cream, M.old, M.dull, M.green, M.yellow][i % 5]);
    });
    for (const s of [-1, 1]) R.node('g' + s, '', [s * 9, 80, 0], (K) => { K.push(0, 0, 0, 0, 0, 0); K.box(-s * 5, -3, 0, 11, 1.6, 18, M.iron, { ch: 0.4, r: [0, 0, s * 0.35] }); K.rod([0, 0, -16], [0, 0, 16], 1.6, M.dull); for (const q of [-1, 1]) { K.box(s * 6, -1, q * 15, 15, 2, 2, M.steel, { ch: 0.3 }); K.box(s * 13.4, -1.4, q * 15, 5, 7, 5, M.iron, { ch: 0.6 }); } K.pop(); });
    for (const s of [-1, 1]) R.link('base', [s * 25, 98, -15], 'g' + s, [s * 11, 0, -15], { r: 1.6, len: 12 }); R.node('ec', '', [12.6, 90, -14], (K) => { K.push(0, 0, 0, 0, 0, Math.PI / 2); K.lathe([[2, 5], [-2, 5]].map(([y, q]) => [y, q, q, 0, 2]), M.iron, { cap: true, sides: 12 }); K.pop(); }); R.link('ec', [-1, -4, 2], 'base', [6, 96, -13.4], { kind: 'rod', r: 0.8 }); R.node('fw', '', [30, 90, -14], (K) => { K.push(0, 0, 0, 0, 0, Math.PI / 2); G.hoop(K, -1.4, 1.4, 8, 6, M.iron, 16); K.lathe([[2, 2], [-2, 2]], M.iron, { cap: true }); K.pop(); for (let i = 0; i < 4; i++) { const a = i / 4 * TAU; K.box(0, Math.cos(a) * 4, Math.sin(a) * 4, 1.2, 6, 1.4, M.rust, { ch: 0.2, r: [a, 0, 0] }); } }); S.di = new Dial(S, 'base', [0, 83, -23.2], 3.6); S.sa = 0;
    R.node('hop', '', [0, 118, 0]); S.op = 0; S.shake = 0; S.dust = S.add(FX.steam(14, 0x6a5a48, { size: 0.36, speed: 0.6, alpha: 0.3 })); R.lamp('w', 'base', [0, 0, 0], (L) => { for (const s of [-1, 1]) L.ball(s * 27, 88, -23, 1.8, M.glow(HOTC.amber)); });
  },
  step(S, dt, run) { const { n, R } = S, t = run ? run.t : 0; let op = 0; if (run) { const c = run.cue; for (const [u] of c.all('drop')) op = Math.max(op, c.bump(t, u - 0.15, u + 0.25, 0.14)); S.shake = run.name === 'tip_thump' ? Math.max(0, Math.sin(t * 7)) : run.name === 'tip_jam' && t < 1.8 ? Math.abs(Math.sin(t * 19)) : 0.2; } else S.shake *= Math.exp(-dt * 3); S.op += (op - S.op) * Math.min(1, dt * 16); S.sa += dt * (S.shake * 38 + (run ? 7 : 1.4)) * S.on; n.ec.rotation.x = n.fw.rotation.x = S.sa; S.di.step(0.2 + 0.5 * S.shake + 0.3 * S.op, dt, S.t); n['g-1'].rotation.z = -S.op * 1.1; n.g1.rotation.z = S.op * 1.1; n.base.position.x = Math.sin(S.t * 60) * S.shake * 0.4; S.dust.k = S.op; S.dust.at(S.world([0, 72, 0]), S.dir([0, -1, 0])); R.lit('w', run ? 0.5 + 0.5 * Math.sin(S.t * 8) : 0.2); },
  beat(S, run, what) { if (what === 'drop') S.sound('clatter', 0.9); },
};

export default { scale, rigger, strapper, turnout, burner, bleeder, separator, assessor, peeler, tip };
