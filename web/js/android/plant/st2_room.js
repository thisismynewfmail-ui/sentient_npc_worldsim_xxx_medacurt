// About the room in the middle: the Window (one arm to hold somebody up to it, one to hold the lamp), the Console that all of it is run from, and - a floor
// above - the bench where whoever is missing among those who work here is put together again (st_line.js for what a station is;  stations2.py for when).
import * as THREE from 'three';
import { Arm, G, M, HOTC, keys, lerp, clamp, smooth, seeded, TAU, PAT, KIND, fin, withPat, U, hash1 } from './rig.js';
import { m, mix3, arc, NECK } from './st2_top.js';
import { WARE, RED, SKINS, Q as QF, hand, limb, skin } from './wares.js';
import * as FX from './fx.js';
import { Dial } from './busy.js';
import { Making } from './made.js';

const PI = Math.PI, V = new THREE.Vector3(), PAPER = fin('#d8cfb4', { paint: 0.4 });
const WHERE = [['ru', 'TO PIECES'], ['care', 'WITH CARE'], ['x', 'THE BOX'], ['rc', 'THE WELL'], ['rl', 'FLAT'], ['free', 'LET GO']], GC = { A: '#7dffb0', B: '#b8f08a', C: '#ffd36a', D: '#ff9a4a', E: '#ff5a2c', F: '#ff3018' };
// a pane with something drawn on it: {m, draw(fn)}
const pane = (S, w, h, p, ry, rx, px, py, o = {}) => { const c = document.createElement('canvas'); c.width = px; c.height = py; const x = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.magFilter = THREE.NearestFilter; t.colorSpace = THREE.SRGBColorSpace; const q = new THREE.Mesh(new THREE.PlaneGeometry(w * U, h * U), new THREE.MeshBasicMaterial({ map: t, side: o.two ? THREE.DoubleSide : THREE.FrontSide, toneMapped: false })), g = new THREE.Group(); g.position.copy(S.world(p)); g.rotation.set(0, S.yaw + ry, 0); q.rotation.x = rx; g.add(q); S.group.add(g); const s = { m: g, x, w: px, h: py, draw(f) { f(x, px, py); t.needsUpdate = true; }, free() { t.dispose(); q.geometry.dispose(); q.material.dispose(); } }; (S.panes || (S.panes = [])).push(s); return s; };
const unpane = (S) => { for (const p of S.panes || []) p.free(); S.panes = []; };

// ================================================================================================ the Window
const GZ = 72, SHOWN = [0, m(2.02), 44], NEAR = [0, m(1.98), 60];
const assize = {
  make(S) {
    const { R } = S; R.node('base', '', [0, 0, 0], (K) => {
      // what is round the glass: lids, as an eye has
      for (const s of [-1, 1]) { K.box(s * 62, 60, GZ + 2, 14, 126, 12, withPat(M.rust, [PAT.rivet, 7, 0, 0]), { ch: 2 }); K.tube([[s * 58, 18, GZ - 3], [s * 34, 6, GZ - 6], [0, 2, GZ - 7]], 3.4, M.bone, { seg: 6 }); K.tube([[s * 58, 80, GZ - 3], [s * 34, 94, GZ - 7], [0, 99, GZ - 8]], 3.8, M.bone, { seg: 6 }); for (let i = 0; i < 6; i++) { const t = (i + 0.7) / 6.4, x = s * lerp(52, 6, t), y = lerp(83, 97, Math.sin(t * PI / 2)); K.tube([[x, y, GZ - 7], [x * 1.05, y - 5, GZ - 13], [x * 1.08, y - 7, GZ - 18]], (q) => 0.9 - 0.7 * q, M.iron, { seg: 4 }); } G.pipe(K, [[s * 66, 4, GZ - 2], [s * 72, 50, GZ - 2], [s * 66, 110, GZ - 2], [s * 30, 116, GZ - 2]], 2.6, M.copper); }
      K.box(0, 112, GZ + 2, 126, 16, 20, M.rust, { ch: 2.4 }); K.box(0, 102, GZ - 6, 100, 6, 6, M.iron, { ch: 1 }); K.box(0, 118, GZ - 2, 34, 12, 34, M.iron, { ch: 2 }); G.skull(K, R.kit(), 0, 121, GZ - 20, 2.4); K.box(0, -5, GZ - 14, 60, 4, 30, withPat(M.iron, [PAT.plate, 0, 0, 0]), { ch: 0.6 }); for (const s of [-1, 1]) K.rod([s * 28, -4, GZ - 28], [s * 28, 2, GZ + 2], 1.2, M.steel);
      // a rod with inches on it, to be stood against
      K.box(-34, 34, GZ - 10, 3, 66, 1.6, M.cream, { ch: 0.2 }); for (let i = 0; i < 16; i++) K.box(-34 + (i % 4 ? 0.6 : 0), 4 + i * 4, GZ - 11, i % 4 ? 1.4 : 2.6, 0.5, 0.3, M.black, { ch: 0 });
    });
    WHERE.forEach(([k, w], i) => { const x = -45 + i * 18; R.node(null, 'base', [x, 104, GZ - 10], (K) => { K.box(0, 0, 0, 16, 8.4, 3, M.black, { ch: 0.6 }); K.text(w, 0, -2.2, -1.8, 0.2, M.cream); }); R.lamp('to_' + k, 'base', [x, 105.6, GZ - 12.4], (L) => { L.box(0, 0, 0, 12, 3, 0.8, M.glow(k === 'free' ? '#7dffb0' : k === 'care' ? '#ffd36a' : '#ff4a1c'), { ch: 0.2 }); }, { k: 0.05 }); });
    // the big one, that has them by the neck
    S.A = new Arm(R, 'big', '', [0, 112, GZ - 16], { hang: true, L1: 78, L2: 74, T: 17, h: 14, r: 5.6, tool: 'claw3', seed: 71, rest: [36, 74, 0], bend: 1 });
    // ... and the one with the glass and the lamp, that wants to see their teeth
    S.B = new Arm(R, 'lens', '', [-56, 40, GZ - 8], { L1: 42, L2: 40, T: 12, h: 9, r: 3, seed: 72, rest: [-40, 66, 30], bend: 1 }); R.node('ln', S.B.W, [0, -7, 0], (K) => { K.ring(0, -4.4, 0, 5, 0.8, M.brass, { r: [PI / 2, 0, 0], seg: 6 }); K.rod([0, 4, 0], [0, 0.6, 0], 0.9, M.brass); K.ring(0, -4.4, 0, 3.4, 0.24, M.steel, { r: [PI / 2, 0, 0], seg: 4 }); for (const s of [-1, 1]) K.tube([[0, 2, 0], [s * 5, 1, 2], [s * 7, -4, 2]], 0.7, M.steel, { seg: 4 }); }); R.lamp('lm', 'ln', [0, 0, 0], (L) => { for (const s of [-1, 1]) L.ball(s * 7, -5.4, 2, [2, 1.6, 2], M.glow('#fff1c4')); }, { k: 0.1 }); S.F = [0, 1, 2].map((i) => R.node('pk' + i, 'ln', [Math.sin(i * 2.1) * 5, -4, Math.cos(i * 2.1) * 5], (K) => { K.tube([[0, 0, 0], [0, -4, 0.6], [0, -8, -0.4]], (q) => 0.6 - 0.4 * q, M.chrome, { seg: 4 }); }));
    S.beam = S.add(FX.halo(1.1, 0xfff1c4, 0)); S.fog = S.add(FX.steam(16, 0xd8e0e0, { size: 0.22, speed: 0.3, alpha: 0.5, life: 1.2 })); S.fog.at(S.world([0, m(2.3), GZ - 4]), S.dir([0, 0.2, 0.2])); S.pn = pane(S, 24, 18, [33, 45, GZ + 6.4], 0, 0, 128, 96, { two: true }); S.was = null; S.tw = 0;
  },
  // the letter: seen from both sides of the glass
  card(S, t) {
    const d = S.data.shows || [], ask = S.data.asks !== undefined, k = `${d[0]}|${d[1]}|${d[2]}|${ask ? Math.floor(t * 2) % 2 : 0}|${t > 0 ? 1 : 0}`; if (k === S.was) return; S.was = k; const g = t > 0 ? d[0] || '' : ''; S.pn.draw((x, w, h) => { x.fillStyle = '#0c0a08'; x.fillRect(0, 0, w, h); x.strokeStyle = '#5a4a2a'; x.lineWidth = 3; x.strokeRect(2, 2, w - 4, h - 4); if (!g) { x.fillStyle = '#4a3a20'; x.font = 'bold 20px monospace'; x.textAlign = 'center'; x.fillText('NEXT', w / 2, h / 2 + 7); return; } x.fillStyle = GC[g] || '#ffd36a'; x.textAlign = 'center'; x.font = 'bold 58px monospace'; x.fillText(g, w / 2, 54); x.font = 'bold 13px monospace'; x.fillText((d[2] || '').slice(0, 14), w / 2, 71); const to = (WHERE.find((q) => q[0] === d[1]) || [])[1]; x.fillStyle = to ? '#ff7a3a' : ask && Math.floor(t * 2) % 2 ? '#ff3a18' : '#7a5a2a'; x.fillText(to || (ask ? 'WELL?' : '. . .'), w / 2, 88); });
  },
  step(S, dt, run) {
    const { n, R } = S, T = run && S.tok(run), c = run && run.cue, t = run ? run.t : 0; let lamp = 0.08, a = false, b = false, fog = 0, pick = 0.2, lit = null; const P0 = S.port('hook');
    if (T && c.has('place')) {
      const ta = c.t('take'), gl = c.t('glass'), la = c.t('lamp'), le = c.t('letter'), sa = c.t('say'), pl = c.t('place'), to = c.arg('say') || 'ru', nm = run.name, from = [P0[0], P0[1] - m(0.78), P0[2]], at = nm === 'show_close' ? mix3(SHOWN, NEAR, c.k(t, la, la + 0.8) * (1 - c.k(t, sa, sa + 0.6))) : SHOWN; lit = t > sa ? to : null; let ring, yaw = S.railYaw('hook'); const C = T.obj, about = (a, b, k) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * k;
      // up to it, turned about, let slip once, shaken awake
      const k1 = smooth((t - ta) / (gl - ta)), go = smooth((t - sa - 0.35) / (pl - sa - 0.45)), E = to === 'free' ? [36, m(1.8), 20] : S.E(to).p, end = to === 'free' ? E : [E[0], E[1] - m(0.78), E[2]]; ring = t < ta ? from : t < sa + 0.35 ? arc(from, at, k1, 10) : arc(at, end, go, 16); const back = PI, turn = nm === 'show_turn' ? TAU * smooth((t - la - 0.1) / (le - la)) : 0, slip = nm === 'show_drop' ? c.bump(t, la + 0.3, la + 0.62, 0.12) : 0; ring[1] -= 9 * slip; yaw = about(yaw, back, k1) + turn; if (t > sa + 0.35) yaw = about(back, to === 'free' ? PI / 2 : S.railYaw(to, 0), go); const rock = t > ta && t < pl ? Math.sin(t * 2.3) * 0.05 : 0;
      const told = t > sa, ex = told ? (to === 'free' ? ['surprised', 1] : to === 'rc' || to === 'rl' ? ['scream', 1] : to === 'care' ? ['worried', 1] : ['crying', 1]) : t > la && t < le ? ['gasp', 0.8] : t > gl ? ['scared', 1] : undefined; S.hang(T, ring, { ry: yaw + rock, hook: t < ta || t > pl - 0.05 && to !== 'free' ? undefined : false, fear: 1, near: 1, swing: 1.3, look: t > gl && t < sa ? S.world([Math.sin(t * 0.7) * 16, m(2.1), GZ + 40]) : undefined, expr: ex }); if (slip > 0.5) C.jolt(dt * 6); fog = nm === 'show_close' && t > la + 0.4 && t < sa ? 0.7 : 0;
      if (t > ta - 0.9) { a = true; const hy = ring[1] + 3; if (t < ta) S.A.by(ring[0] + 1, hy, ring[2] + 3, ta - t, 'g', 12).aim(-0.1, -1, -0.24).grip(0); else if (t < pl) S.A.to(ring[0] + 1, hy, ring[2] + (slip ? 2 : 3), 60).aim(-0.1, -1, -0.24).grip(slip > 0.3 ? 0.4 : 1); else S.A.to(ring[0] + 8, hy + 12, ring[2] + 8, 5).aim(0, -1, 0).grip(0); }
      // the lamp in its face; its lip lifted; and it is written down
      const h = S.at(T, 'head', [0, C.m && C.m.head ? C.m.head.h * 0.55 : 4, 0]); if (h && t > la - 0.8 && t < sa + 0.2) { b = true; const look = c.k(t, la, le); const q = [h[0] - 17 + 5 * look, h[1] + 4 - 6 * look + Math.sin(t * 3) * 0.6, h[2] + 9]; if (t < la) S.B.by(q[0], q[1], q[2], la - t, 'l', 6).aim(h[0] - q[0], h[1] - q[1], h[2] - q[2]); else S.B.to(q[0], q[1], q[2], 9).aim(h[0] - q[0], h[1] - q[1], h[2] - q[2]); lamp = t > la ? 1 : 0.3; pick = t > la && t < le ? 0.5 + 0.5 * Math.sin(t * 9) : 0; S.beam.position.copy(S.world([q[0], q[1], q[2] - 1])); }
      this.card(S, t > le ? t : 0);
    } else this.card(S, 0);
    // (between one and the next it cleans its claw, looks in at the window, looks up to see who is coming)
    if (!a) { const u = (S.t * 0.09) % 1; if (u < 0.3) S.A.to(-18 + Math.sin(S.t * 6) * 1.2, 72, 24, 4).aim(-0.6, -0.6, 0.3).grip(0.5 + 0.5 * Math.sin(S.t * 4)); else if (u < 0.6) S.A.to(Math.sin(S.t * 0.7) * 24, 52 + Math.sin(S.t) * 3, GZ - 22, 3).aim(0, -0.1, 1).grip(0.2); else S.A.to(P0[0] - 14, P0[1] - 4, P0[2] + 8, 3).aim(0.7, -0.3, -0.6).grip(0.1); } if (!b) { const k = !a && (S.t * 0.09) % 1 < 0.3; if (k) S.B.to(-26 + Math.sin(S.t * 3), 66, 26, 4).aim(0.8, 0.2, -0.1); else S.B.to(-42 + Math.sin(S.t * 0.6) * 4, 60 + Math.sin(S.t * 0.9) * 4, 34, 3).aim(0.4, -0.9, -0.2); lamp = Math.max(lamp, k ? 0.4 : 0.1); } S.F.forEach((q, i) => { q.rotation.x = 0.5 + 0.3 * Math.sin(S.t * 5 + i * 2) * pick; q.rotation.z = Math.cos(S.t * 4 + i) * 0.3 * pick; }); for (const [k] of WHERE) R.lit('to_' + k, k === lit ? 0.5 + 0.5 * Math.sin(S.t * 12) : 0.05); R.lit('lm', lamp); S.beam.set(b ? lamp * 0.4 : 0); S.fog.k = fog; void n;
  },
  gone(S) { unpane(S); },
  beat(S, run, what, arg) { const T = S.tok(run); if (what === 'take') { S.sound('clamp', 0.8); if (T) T.obj.jolt(0.5); } else if (what === 'glass') S.sound('hydraulic', 0.6); else if (what === 'lamp') S.sound('iris', 0.7); else if (what === 'letter') S.sound('teletype', 0.8, 0.8); else if (what === 'say') { S.sound(arg === 'free' ? 'bell' : 'stamp', 0.9); if (arg !== 'free') S.sound('buzzer', 0.5); } else if (what === 'place') S.sound('clonk', 0.7); },
};

// ================================================================================================ the Console
const LEV = [24, 12, 0, -12], console_ = {
  make(S) {
    const { R } = S; R.node('base', '', [0, 0, 0], (K) => {
      const w = withPat(M.old, [PAT.rivet, 6, 0, 0]); K.box(0, 7, 6, 110, 14, 30, w, { ch: 1.4 }); K.hexa([[-54, 14, -8], [54, 14, -8], [-54, 13, 23], [54, 13, 23], [-54, 21, -8], [54, 21, -8], [-54, 15.4, 23], [54, 15.4, 23]], M.iron, { ch: 0.6 }); G.spine(K, [-40, 4, 22.4], [40, 4, 22.4], 2.2, PI / 2); for (const s of [-1, 1]) { K.box(s * 48, 14, -16, 13, 28, 14, w, { ch: 1.4 }); K.lathe([[40, 7.6], [33, 3.4], [28, 2.6]].map(([y, r]) => [y, r, r, s * 48, -16]), M.brass, { sides: 12 }); for (let i = 0; i < 3; i++) K.tube([[s * (44 - i * 5), 14, -14], [s * (43 - i * 5), 24, -20], [s * (40 - i * 5), 18, -10]], 0.8, i % 2 ? RED : M.black, { seg: 4 }); }
      // the frame the glasses sit in, low enough to be looked over
      K.box(0, 25, -9, 84, 12, 7, M.black, { ch: 1.4 }); K.box(0, 32, -9, 88, 2, 9, M.iron, { ch: 0.8 }); for (let i = 0; i < 4; i++) { const x = -40.5 + i * 27; K.tube([[x, 33.4, -13], [x, 34.4, -6], [x, 30, -3.2], [x, 24, -3.0], [x, 18.4, -2.4]], (q) => 1.5 - 0.5 * q, M.bone, { seg: 6 }); } for (let i = 0; i < 3; i++) for (let j = 0; j < 5; j++) { const x = -27 + i * 27 + (j - 2) * 4.6; K.tube([[x, 33.2, -11], [x, 33.6, -6], [x, 31.6, -4.4]], (q) => 0.7 - 0.4 * q, M.bone, { seg: 4 }); }
      // what one speaks into: it was made for speaking
      G.skull(K, R.kit(), 17, 21.4, 7, 0.62, { r: [-0.5, PI - 0.2, 0] }); K.tube([[17, 18, 9], [17, 20, 5], [17, 22, 3]], 0.7, M.brass, { seg: 5 });
      // ... and a hand, let into the desk palm up: it takes whoever lays theirs in it by the wrist, to see who it is
      K.box(-14.5, 16.9, 13.5, 13, 0.8, 12, M.brass, { ch: 0.4 }); K.push(-14.5, 17.6, 19.4, PI / 2 + 0.05, 0, 0); hand(K, QF, 1, 2.3, M.black, 0.18, { bare: true }); K.pop(); for (const s of [-1, 1]) K.tube([[-14.5 + s * 3.4, 17, 18], [-14.5 + s * 3.8, 20, 18.4], [-14.5 + s * 1.2, 21.2, 18.6]], 0.5, M.steel, { seg: 4 }); for (let i = 0; i < 26; i++) { const x = -50 + i * 4, r = i % 3; K.lathe([[17.6, 0.7], [16.8, 0.9]].map(([y, q]) => [y + 0.7, q, q, x, 5 + (i % 2) * 4]), [M.red, M.cream, M.yellow][r], { cap: true, sides: 8 }); } for (let i = 0; i < 40; i++) K.box(-4 + (i % 10) * 2.3, 16.6 - Math.floor(i / 10) * 0.32, 12 + Math.floor(i / 10) * 2.2, 1.8, 0.8, 1.7, i % 7 === 3 ? M.red : M.cream, { ch: 0.2 });
    });
    // levers that go where the belts go: each stands as its floor does
    S.lv = LEV.map((h, i) => R.node('lv' + i, '', [26 + i * 6, 17, 12], (K) => { K.rod([0, 0, 0], [0, 7, 0], 0.5, M.steel); K.ball(0, 7.6, 0, 1.3, i === 3 ? M.red : M.black); })); R.node('big', '', [-38, 17, 13], (K) => { K.rod([-2.4, 0, 0], [-2.4, 9, 0], 0.7, M.steel); K.rod([2.4, 0, 0], [2.4, 9, 0], 0.7, M.steel); K.box(0, 9.4, 0, 7, 1.8, 1.8, M.red, { ch: 0.4 }); });
    S.keys = [0, 1, 2, 3, 4].map((i) => R.lamp('kb' + i, 'base', [-50 + i * 4.4, 18.2, 1], (L) => { L.box(0, 0, 0, 3, 0.9, 2, M.glow(['#7dffb0', '#ffd36a', '#ff5a2c', '#7fc8ff', '#ff3018'][i]), { ch: 0.2 }); }, { k: 0.2 })); for (const s of [-1, 1]) R.lamp('hr' + s, 'base', [s * 48, 41, -16], (L) => { L.ball(0, 0, 0, 2.2, M.glow(HOTC.red)); }, { k: 0.05 }); S.pa = [-27, 0, 27].map((x) => pane(S, 24, 9.6, [x, 25, -4.3], 0, -0.08, 160, 64)); S.ph = 0; S.tk = 0; S.hist = new Array(80).fill(0);
    // two dials: how much of it is at work, and how much of it is waiting;  and what one speaks into has a jaw
    S.di = [-1, 1].map((s) => new Dial(S, 'base', [s * 48, 20, -23.4], 4)); R.node('mj', '', [17, 19.6, 7.6], (K) => { K.box(0, -0.6, 2.4, 3.6, 1, 3, M.bone, { ch: 0.3 }); for (let i = -2; i <= 2; i++) K.box(i * 0.7, 0.2, 3.6 - Math.abs(i) * 0.2, 0.5, 0.9, 0.5, M.dull, { ch: 0.1 }); }, { r: [-0.5, -0.2, 0], order: 'YXZ' }); S.wk = 0; S.wt = 0;
  },
  step(S, dt) {
    const v = S.view, { n, R } = S; S.lv.forEach((q, i) => { q.rotation.x = lerp(0.6, -0.5, clamp(this.sp(v, LEV[i]))) + 0.02 * Math.sin(S.t * 9 + i); }); n.big.rotation.x += ((v.run ? -0.4 : 0.9) - n.big.rotation.x) * Math.min(1, dt * 5); for (let i = 0; i < 5; i++) R.lit('kb' + i, 0.2 + 0.8 * (Math.sin(S.t * (1.3 + i * 0.7) + i * 2) > 0.3 ? 1 : 0) * S.on); const call = v.sta.get('assize'), ask = call && call.data.asks !== undefined ? 1 : 0; for (const s of [-1, 1]) R.lit('hr' + s, ask ? 0.5 + 0.5 * Math.sin(S.t * 10) : v.run ? 0.05 : 0.6);
    S.di[0].step(S.wk, dt, S.t); S.di[1].step(S.wt, dt, S.t); n.mj.rotation.x = -0.5 + (ask ? 0.34 * Math.abs(Math.sin(S.t * 8.3) * Math.sin(S.t * 2.9)) : 0.03 * Math.sin(S.t * 1.1));
    if (!S.near_ || (S.tk -= dt) > 0) return; S.tk = 0.22; S.ph++; let live = 0, bad = 0; for (const s of v.sta.values()) { if (s.runs.length) live++; if (s.data.broken) bad++; } S.hist.push(live); S.hist.shift(); S.wk = clamp(live / 60) * S.on; S.wt = clamp(v.tok.size / 420);
    // which of them is at work: every machine there is, one lamp each, by the floor it is on
    S.pa[0].draw((x, w, h) => { x.fillStyle = '#070b07'; x.fillRect(0, 0, w, h); const L = S.plan || (S.plan = this.plan(S)); for (const [s, a, b] of L) { const on = s.data.on !== 0 && s.on > 0.1, br = s.data.broken; x.fillStyle = br ? (S.ph % 2 ? '#ff3018' : '#5a1408') : !on ? '#6a2a14' : s.runs.length ? '#8dff9a' : '#2f6a3a'; x.fillRect(a, b, 3, 3); } x.fillStyle = '#3f7a4a'; x.font = '7px monospace'; ['+2', '+1', '0', '-1'].forEach((q, i) => x.fillText(q, 2, 12 + i * 15)); });
    // how many are in hand, over the last while; and how it sounds
    S.pa[1].draw((x, w, h) => { x.fillStyle = '#0b0805'; x.fillRect(0, 0, w, h); x.strokeStyle = '#ffb24a'; x.lineWidth = 1.4; x.beginPath(); for (let i = 0; i < w; i += 2) { const a = Math.sin(i * 0.11 + S.t * 7) * Math.sin(i * 0.031 - S.t * 2.1) * (6 + (v.shake || 0) * 40) * (v.run ? 1 : 0.1); i ? x.lineTo(i, 20 + a) : x.moveTo(i, 20 + a); } x.stroke(); x.fillStyle = '#c0581c'; S.hist.forEach((q, i) => { const k = q / 60 * 26; x.fillRect(i * 2, h - k, 1.4, k); }); x.fillStyle = '#ffd894'; x.font = '9px monospace'; x.fillText(`${live} AT WORK  ${v.tok.size} IN HAND${bad ? '  ' + bad + ' BROKEN' : ''}`, 4, 46 - 14 + 6); });
    // who is at the Window
    S.pa[2].draw((x, w, h) => { const d = call ? call.data.shows || [] : [], r = call && call.runs[0]; x.fillStyle = '#0c0606'; x.fillRect(0, 0, w, h); x.textAlign = 'left'; x.fillStyle = GC[d[0]] || '#7a4a2a'; x.font = 'bold 46px monospace'; x.fillText(r ? d[0] || '?' : '-', 8, 46); x.font = '11px monospace'; x.fillText((r ? d[2] || 'SOMEBODY' : 'NOBODY').slice(0, 15).toUpperCase(), 48, 22); x.fillStyle = ask && S.ph % 2 ? '#ff3018' : '#a0683a'; x.fillText(!r ? 'AT THE GLASS' : d[1] ? (WHERE.find((q) => q[0] === d[1]) || [])[1] || '' : ask ? 'IT IS WAITING' : 'LOOKING', 48, 38); x.fillStyle = '#5a3018'; for (let i = 0; i < 6; i++) x.fillRect(8 + i * 24, 54, 20, 4); const i = WHERE.findIndex((q) => q[0] === d[1]); if (r && i >= 0) { x.fillStyle = '#ff5a2c'; x.fillRect(8 + i * 24, 54, 20, 4); } });
  },
  sp(v, h) { let a = 0, n = 0; const y0 = v.m && v.m.lay ? v.m.lay.y ?? 0 : 0; for (const e of v.ed.values()) { if (e.k !== 'belt' && e.k !== 'rail') continue; const y = e.pts[0][1]; if (v._y0 === undefined) { let lo = 1e9; for (const s of v.sta.values()) if (s.k === 'well') lo = s.p[1]; v._y0 = lo === 1e9 ? y0 : lo + 12; } const f = y - v._y0; if (f < h - 1 || f > h + 11) continue; a += (v.sp[e.id] ?? 1); n++; } return n ? a / n * 0.75 * (v.run ? 1 : 0) : 0; },
  plan(S) { const v = S.view, c = S.p, out = []; const L = [...v.sta.values()]; let x0 = 1e9, x1 = -1e9; for (const s of L) { x0 = Math.min(x0, s.p[0]); x1 = Math.max(x1, s.p[0]); } let by = -1e9; for (const s of L) if (s.k === 'console') by = s.p[1]; const row = {}; for (const s of L.sort((a, b) => a.p[0] - b.p[0])) { const f = clamp(Math.floor((s.p[1] - by + 24 - 12 + 1) / 12) + 0, -1, 2), i = 2 - Math.max(-1, f), k = i + ':' + Math.round((s.p[0] - x0) / Math.max(1, x1 - x0) * 34); row[k] = (row[k] || 0) + 1; out.push([s, 18 + Math.round((s.p[0] - x0) / Math.max(1, x1 - x0) * 34) * 4, 4 + i * 15 + ((row[k] - 1) % 3) * 4]); } void c; return out; },
  gone(S) { unpane(S); }, beat() {},
};

// ================================================================================================ the Recruiting Bench
const recruit = {
  make(S) {
    const { R } = S, r = seeded(R.seed); R.node('base', '', [0, 0, 0], (K) => {
      K.box(0, 24, 32, 110, 48, 28, withPat(M.old, [PAT.rivet, 7, 0, 0]), { ch: 2 }); K.box(0, 49, 30, 112, 3, 34, M.iron, { ch: 0.8 }); for (let i = 0; i < 12; i++) { const x = -45 + (i % 6) * 18, y = 12 + Math.floor(i / 6) * 20; K.box(x, y, 17.6, 15, 16, 1.6, i % 5 === 2 ? M.rust2 : M.iron, { ch: 0.5 }); K.box(x, y + 2, 16.4, 6, 1.2, 1.4, M.brass, { ch: 0.2 }); K.box(x, y - 3.6, 16.6, 8, 3, 0.4, M.cream, { ch: 0 }); } for (const s of [-1, 1]) { G.post(K, s * 48, 0, -40, 92, 9, M.rust, { haz: 16 }); G.beam(K, [s * 48, 92, -40], [s * 48, 92, 40], 7, M.rust, { ribs: 8 }); G.post(K, s * 48, 50, 40, 42, 7, M.rust2, { foot: false }); } G.beam(K, [-52, 92, 0], [52, 92, 0], 9, M.rust, { ribs: 12 }); G.beam(K, [-52, 92, 40], [52, 92, 40], 7, M.rust2, { ribs: 9 });
      // on the wall, waiting for somebody to be: arms, and legs, and what goes on the end of them
      K.box(0, 70, 42, 96, 38, 2, M.rust2, { ch: 0.6 }); for (let i = 0; i < 9; i++) { const x = -42 + i * 10.4, l = i % 3 !== 1, f = skin(SKINS[Math.floor(r() * 10)]); if (i === 4) continue; K.rod([x, 86, 41], [x, 86, 37], 0.7, M.steel); limb(K, QF, l ? 'upper' : 'thigh', [x, 85, 37.6], [x, 72, 37.4], l ? 1.5 : 2, f, {}); if (l) { limb(K, QF, 'fore', [x, 71.6, 37.4], [x, 60, 36.6], 1.3, f, {}); K.push(x, 59, 36.6); hand(K, QF, i % 2 ? 1 : -1, 1.5, f, 0.3 + r() * 0.5); K.pop(); } else limb(K, QF, 'shin', [x, 71.6, 37.4], [x, 56, 37], 1.6, f, {}); } K.box(0, 88, 38, 34, 7, 1.6, M.iron, { ch: 0.4 }); K.text('WE ARE HIRING', 0, 88, 36.9, 0.42, M.cream);
      K.box(0, 0.8, -4, 44, 1.6, 44, M.iron, { ch: 0.4 }); K.box(0, 1.8, -4, 38, 0.4, 38, M.black, { ch: 0 }); for (const s of [-1, 1]) { K.box(s * 21, 2.2, -4, 2, 1.4, 44, M.haz, { ch: 0.2 }); K.box(0, 2.2, -4 + s * 21, 44, 1.4, 2, M.haz, { ch: 0.2 }); }
      // where the hand goes, and the paper
      K.box(-34, 15, -26, 10, 30, 10, M.old, { ch: 1 }); K.hexa([[-41, 30, -32], [-27, 30, -32], [-41, 34, -19], [-27, 34, -19], [-41, 31.6, -32], [-27, 31.6, -32], [-41, 35.6, -19], [-27, 35.6, -19]], M.brass, { ch: 0.3 });
    });
    for (const s of [-1, 1]) R.node('fl' + s, '', [s * 9.5, 2.4, -4], (K) => { K.box(0, 0, 0, 19, 0.8, 38, withPat(M.iron, [PAT.plate, 0, 0, 0]), { ch: 0.2 }); }); R.node('plate', '', [0, -60, -4], (K) => { K.lathe([[1.4, 13], [0, 13.6]], M.steel, { cap: true, sides: 20 }); K.lathe([[0, 3], [-50, 3]], M.chrome); });
    // who it is going to be
    S.A = [-1, 1].map((s) => new Arm(R, 'ar' + s, '', [s * 40, 50, 22], { L1: 34, L2: 32, T: 12, h: 8, r: 3, tool: s > 0 ? 'claw3' : 'jaws', seed: 81 + s, rest: [s * 34, 72, 4], bend: -1 })); S.H = new Arm(R, 'hd', '', [0, 90, 14], { hang: true, L1: 30, L2: 28, T: 12, h: 8, r: 3, tool: 'claw4', seed: 84, rest: [0, 70, 6], bend: 1 }); S.D = new Arm(R, 'dv', '', [22, 90, 10], { hang: true, L1: 26, L2: 26, T: 12, h: 6, r: 2.4, tool: 'driver', seed: 85, rest: [22, 66, 8], bend: 1 });
    R.node('pp', '', [-34, 35, -25.5], (K) => { K.box(0, 0, 0, 9, 0.3, 11, M.cream, { ch: 0, r: [-0.3, 0, 0] }); for (let i = 0; i < 6; i++) K.box(-0.6 + (i % 2) * 0.6, 0.24 + (i - 2.5) * 0.42, 1.6 * (i - 2.5) * 0.9, 5 + (i % 3), 0.05, 0.3, M.black, { ch: 0, r: [-0.3, 0, 0] }); }); R.node('sm', '', [-34, 52, -25], (K) => { K.box(0, 0, 0, 6, 2, 6, M.brass, { ch: 0.4 }); K.rod([0, 1, 0], [0, 7, 0], 0.9, M.iron); K.ball(0, 8, 0, 1.8, M.black); }); S.zp = S.add(FX.sparks(60, { color: 0x9fd8ff, speed: 2.4, spread: 1.6, life: 0.4 })); S.st = S.add(FX.steam(22, 0xb8a898, { size: 0.5, speed: 0.8, alpha: 0.4 })); S.st.at(S.world([0, 4, -4]), S.dir([0, 1, 0])); S.sp = S.add(FX.sparks(40, { speed: 2.4, spread: 1.4, life: 0.4 })); S.hl = S.add(FX.halo(0.6, 0xff7a3a, 0)); S.py = -60;
  },
  // (who: [head, body, whoever it is to be].  A run from before that was sent has nobody in it: the plate comes up, and goes down again)
  who(S, w) {
    const k = Array.isArray(w) && w[1] ? w.join('|') : null; if (S.mkk === k) return S.mk; if (S.mk) S.mk.free(); S.mk = k ? new Making(S, w, 1 + hash1(k) % 80) : null; S.mkk = k; return S.mk;
  },
  over(S) { this.who(S, null); }, gone(S) { this.who(S, null); },
  step(S, dt, run) {
    const { n, R } = S, c = run && run.cue, t = run ? run.t : 0, busy = [0, 0, 0, 0]; let py = -60, op = 0, zap = 0, st = 0, stamp = 0, paper = 0, lit = 0;
    if (run && c.has('go')) {
      const fr = c.t('frame'), sp = c.t('spine'), a0 = c.t('arm', 0), a1 = c.t('arm', 1), to = c.t('tool'), he = c.t('head'), sc = c.t('screw'), li = c.t('light'), oa = c.t('oath'), go = c.t('go'), slow = run.name === 'enlist_slow', w = c.arg('frame'), mk = this.who(S, w);
      op = smooth((t - 0.2) / 0.8) * (1 - smooth((t - go - 2.4) / 0.8)); py = keys(t, [[0.4, -46], [fr + 0.5, 2.4], [go + 1.9, 2.4], [run.dur - 0.7, -52]]); const base = S.py + 1.5;
      if (mk) {
        if (!mk.L) { mk.build(S.d < 9 ? 9 : 5); if (mk.L) mk.plan([[fr + 0.5, sp + 0.7], [sp + 0.4, a0 - 0.1], [a0 - 0.6, a1], [a1 - 0.5, to], [to - 0.5, he - 0.7], [he - 1.5, he + 0.4]]); }
        mk.at([0, 0, -4], base); mk.setLight(S.Lc[0], S.Lc[1]); mk.hide(t < fr + 0.2 || t > run.dur - 0.8);
        if (mk.L) {
          const hd = mk.n[5][0], top = hd ? [hd.c.x / U, hd.c.y / U + base, hd.c.z / U - 4, hd.r / U] : [0, base + 30, -4, 4];
          // each piece by whatever hand is nearest: from under, what comes from the board; from over it, the back and the head
          if (t < li) mk.step(dt, t); const N_ = mk.now, side = (q, i) => { const s = i ? 1 : -1; busy[i] = 1; S.A[i].to(q[0] + s * (q[3] * 0.55 + 1), q[1] + q[3] * 0.25, q[2] + 1, 26).aim(-s * 0.85, -0.45, -0.1).grip(q[4] > 0.97 ? 0 : 1); };
          if (N_[0]) side(N_[0], N_[0][0] > 0 ? 1 : 0); if (N_[2]) side(N_[2], 0); if (N_[4]) side(N_[4], N_[4][0] < 0 ? 0 : 1); if (N_[3]) side(N_[3], 1); const up = N_[5] || N_[1]; if (up) { busy[2] = 1; S.H.to(up[0], up[1] + up[3] * 0.8 + 1, up[2], 26).aim(0, -1, 0).grip(up[4] > 0.97 ? 0 : 1); }
          for (const [k, p, r, i] of mk.hits) { S.hit = 0.34; S.zp.at(S.world(p), S.dir([k === 2 ? -1 : k === 3 ? 1 : 0.3 - (i % 3) * 0.3, 0.7, -0.4])); if (S.view.speaks !== 0) S.sound(k === 5 ? 'thud' : r > 0.16 ? 'clamp' : i % 2 ? 'clonk' : 'pop', k === 5 ? 0.7 : 0.3 + Math.min(0.4, r)); }
          S.hit = Math.max(0, (S.hit || 0) - dt); if (S.hit > 0) zap = 0.9;
          // the collar, with the driver: once round, and it is not going to come off again
          if (t > sc - 0.9 && t < sc + 2.0) { busy[3] = 1; const u = clamp((t - sc) / 1.8); S.D.by(top[0] + 2.2, top[1] - top[3] * 0.62, top[2] - 1.6, Math.max(0, sc - t), 'sc', 4).aim(-0.55, -0.72, 0.42).grip(t > sc ? 1 : 0); if (!mk.lit) mk.m.j.head.rotation.y = TAU * u * (slow ? 2 : 1); if (t > sc) { st = 0.7; S.sp.at(S.world([top[0], top[1] - top[3] * 0.7, top[2]]), S.dir([0, 0.6, -0.6])); } }
          // and the light goes on in it.  (Not always at the first time of asking: then it is slapped)
          const l1 = li, sl = slow ? li + 1.3 : li; lit = t < l1 ? 0 : slow && t < sl ? (Math.sin(t * 40) > 0.4 ? 0.7 : 0.1) : 1; const fit = c.bump(t, l1, sl + 1.1, 0.1); zap = Math.max(zap, fit * 0.8); if (fit > 0.3) S.zp.at(S.world([top[0], top[1], top[2]]), S.dir([Math.sin(t * 9), 0.7, -0.4]));
          if (slow && t > li + 0.6 && t < sl + 0.3) { busy[0] = 1; const u = c.bump(t, sl - 0.35, sl + 0.02, 0.18); S.A[0].to(top[0] - top[3] - 14 + 12 * u, top[1] + 1, top[2], 18).aim(0.95, -0.2, 0).grip(1); }
          // it looks at what it has for hands; it says what one says; it is given a sheet of paper, and something to stamp it with; and it goes to work
          const oath = c.bump(t, oa - 0.4, go - 0.6, 0.5), cam = S.view.game.camera && S.view.game.camera.position; if (t >= l1) mk.live(dt, { c: lit, glitch: fit * 0.8, anim: t < sl + 0.7 ? 'idle' : t < oa - 0.4 ? (t < sl + 1.9 ? 'examine' : 'work') : t < oa + 2.0 ? 'wave' : t < go - 0.4 ? 'write' : 'bow', expr: fit > 0.3 ? ['scared', 0.9] : t < oa ? ['surprised', 0.7] : ['content', 0.5], talk: oath > 0.5 && t < oa + 2.3 ? 1 : 0, look: cam && S.d < 7 ? [cam.x, cam.y, cam.z] : null });
          paper = oath; stamp = c.bump(t, oa + 2.4, oa + 2.56, 0.16); S.hl.position.copy(S.world([top[0], top[1] + top[3] + 6, top[2] - 2])); S.hl.set(lit * 0.42 * (1 - smooth((t - sl - 1.2) / 1.4)));
          // whoever it is now walks about: what stood here is them, and there is only one of them
          if (t > go + 0.15) { const es = S.view.game.entities, e = es && es.map && w[2] && es.map.get(w[2]); if (e && e.model || t > go + 1.7) mk.hide(true); }
        }
      }
    } else { this.who(S, null); S.hl.set(0); }
    S.py += (py - S.py) * Math.min(1, dt * 12); n.plate.position.y = S.py; n.plate.visible = S.py > -45; S.op = (S.op || 0) + (op - (S.op || 0)) * Math.min(1, dt * 7); for (const s of [-1, 1]) { n['fl' + s].scale.x = Math.max(0.04, 1 - 0.95 * S.op); n['fl' + s].position.x = s * lerp(9.5, 18.6, S.op); } S.zp.k = zap; S.sp.k = st; S.st.k = S.op * 0.6; n.pp.position.y = 35 + 2 * paper; n.sm.position.y = lerp(52, 38, stamp);
    S.A.forEach((q, i) => { if (!busy[i]) q.to((i ? 1 : -1) * (32 + 3 * Math.sin(S.t * 0.6 + i)), 72 + Math.sin(S.t * 0.8 + i * 2) * 3, 8, 4).aim(0, -1, -0.2).grip(0.4 + 0.3 * Math.sin(S.t * 1.7 + i)); }); if (!busy[2]) S.H.to(Math.sin(S.t * 0.5) * 6, 74 + Math.sin(S.t * 0.9) * 2, 8, 4).aim(0, -1, 0).grip(0.2); if (!busy[3]) S.D.to(24, 68 + Math.sin(S.t) * 1.6, 8, 4).aim(0, -1, 0).grip(0);
  },
  beat(S, run, what) { if (what === 'frame') S.sound('hydraulic', 0.8); else if (what === 'spine') S.sound('winch', 0.5); else if (what === 'arm') S.sound('zap', 0.5); else if (what === 'tool') { S.sound('weld', 0.7, 0.5); } else if (what === 'head') S.sound('winch', 0.4); else if (what === 'screw') S.sound('ratchet', 0.9); else if (what === 'light') { S.sound('zap', 1); S.sound('startall', 0.5); } else if (what === 'oath') { S.sound('voice', 0.7, 1); S.sound('stamp', 0.5); } else if (what === 'go') { S.sound('bell', 0.5); S.sound('hydraulic', 0.8); } },
};
export default { assize, console: console_, recruit };
void NECK; void PAPER; void WARE; void hash1;
