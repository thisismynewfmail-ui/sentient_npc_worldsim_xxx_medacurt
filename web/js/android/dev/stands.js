// What a whole one stands in: the dock that feeds it, and the case it is sold from.  Neither has anybody of its own; each looks for whoever is there.
import { DEV, M, HOTC, G, KIND, PAT, fin, withPat, clamp, lerp, smooth, seeded, TAU, FX, THREE, U } from './device.js';
import { F, ribs, wheel, steam, horn } from './parts.js';
import { pane } from './house.js';

const sin = Math.sin, cos = Math.cos;
// is anybody standing in it (looked at a few times a second)
function someone(D, dt) {
  D.lk = (D.lk || 0) - dt; if (D.lk > 0) return D.sm; D.lk = 0.4; D.sm = null; const E = D.game && D.game.entities; if (!E || !E.map) return null; const [x, y, z] = D.pos;
  for (const e of E.map.values()) { const s = e.last; if (s && s.ad && !s.ad.m && !s.ad.car && e.pos && Math.abs(e.pos[0] - x) < 0.55 && Math.abs(e.pos[2] - z) < 0.55 && Math.abs(e.pos[1] - y) < 0.7) { D.sm = e; break; } } return D.sm;
}

// ================================================================================================ the dock: it closes on them, and something goes in at the nape
DEV.charge_dock = {
  light: [0.5, 0.95, 1],
  make(D) {
    const { R } = D; D.at = [0, 14, 0]; R.node('body', '', [0, 0, 0], (K) => {
      K.box(0, 0.5, -0.4, 15.6, 1.0, 15, M.iron, { ch: 0.3 }); K.box(0, 1.1, -1.0, 13.6, 0.4, 12.6, M.plate, { ch: 0.1 }); K.box(0, 0.6, -7.7, 13.4, 0.8, 0.5, M.haz, { ch: 0 }); G.spine(K, [0, 1, 7.0], [0, 33, 6.2], 1.7, 0); for (const s of [-1, 1]) { K.box(s * 3.2, 15, 7.2, 1.2, 29, 1.2, M.rust, { ch: 0.2 }); G.pipe(K, [[s * 4.8, 1, 7], [s * 5.4, 12, 7.2], [s * 3.4, 26, 7.0]], 0.5, M.copper); K.box(s * 2.4, 1.6, -0.6, 3.4, 0.7, 6.2, M.dull, { ch: 0.2 }); } K.box(0, 33.4, 5.6, 6.6, 2.4, 3.6, M.iron, { ch: 0.5 }); G.loom(K, [0, 32, 7.4], [0, 25, 6.4], 7, 0.3, { sag: 0.6, w: 3, seed: 4 });
    });
    for (let i = 0; i < 9; i++) R.lamp('c' + i, '', [0, 0, 0], (L) => { for (const s of [-1, 1]) L.box(s * 3.2, 4 + i * 2.8, 6.5, 0.6, 1.7, 0.2, M.glow('#7fe9ff'), { ch: 0 }); }, { k: 0.1 }); D.rb = ribs(D, { n: 4, y0: 12.6, y1: 20.4, r: 6.2, z: 6.0, arc: 2.2, w: 0.62, drop: -0.8 }); for (const s of [-1, 1]) R.node('an' + s, '', [s * 4.6, 2.6, -0.4], (K) => { K.tube([[0, 0, 2.4], [-s * 1.4, 0.4, 1.4], [-s * 1.8, 0.4, -1.0], [-s * 0.8, 0.2, -2.2]], 0.42, M.steel, { seg: 5 }); K.box(s * 0.4, -0.4, 1.8, 1.4, 1.8, 1.6, M.iron, { ch: 0.2 }); }); R.node('jack', '', [0, 24.6, 6.0], (K) => { K.rod([0, 0, 0.6], [0, 0, -1.4], 0.5, M.chrome); K.rod([0, 0, -1.4], [0, 0, -2.6], 0.16, M.chrome); K.box(0, 0, 0.8, 2.4, 1.8, 1.4, M.brass, { ch: 0.2 }); }); R.lamp('ja', 'jack', [0, 0, 0], (L) => { L.ring(0, 0, 0, 0.8, 0.2, M.glow('#7fe9ff'), { r: [Math.PI / 2, 0, 0] }); }); D.occ = false;
  },
  step(D, dt) {
    const { n, R } = D, t = D.t, e = someone(D, dt), k = D.go('k', e ? 1 : 0, 3.4), ch = e && e.last.ad ? e.last.ad.c ?? 1 : 0; if (!!e !== !!D.pe) { D.pe = e; D.sound(e ? 'clamp' : 'hydraulic', 0.5); } D.rb.set(0.3 + 0.62 * k, 0.03 + 0.03 * (1 - k)); for (const s of [-1, 1]) n['an' + s].position.x = s * lerp(5.8, 4.4, k); n.jack.position.z = lerp(7.6, 4.0, smooth((k - 0.7) / 0.3)); for (let i = 0; i < 9; i++) R.lit('c' + i, D.on * (e ? (i / 9 < ch ? 0.7 : 0.08) + 0.4 * Math.max(0, sin(t * 5 - i * 0.8)) : 0.12 + 0.2 * Math.max(0, sin(t * 0.9 - i * 0.5)))); R.lit('ja', k); if (e && sin(t * 0.7) > 0.995) { D.sound('zap', 0.2); D.fire([0, 24.6, 3], 3, 0.3); }
  }, ops: {},
};

// ================================================================================================ the case: turned slowly, so that one can see how little is wrong with them
DEV.android_pod = {
  light: [1, 0.9, 0.95],
  make(D) {
    const { R } = D, hue = ['#5a2430', '#2c3f4a', '#4a4228'][D.sc - 1]; D.at = [0, 14, 0]; R.node('body', '', [0, 0, 0], (K) => {
      K.lathe([[1.2, 7.4], [0.2, 7.8]], M.iron, { cap: true, seg: 16 }); K.box(0, 17.6, 7.2, 14.6, 34, 1.2, F.shell(hue), { ch: 0.4 }); K.box(0, 17.6, 6.5, 12.4, 31, 0.3, F.cloth('#241418'), { ch: 0 }); for (const s of [-1, 1]) { G.spine(K, [s * 7.0, 1, 6.2], [s * 7.0, 33, 6.2], 0.9, 0, F.gold); K.box(s * 6.9, 17.6, -5.6, 0.7, 33, 0.7, M.brass, { ch: 0.1 }); } K.box(0, 35.0, 0.8, 15.6, 1.8, 14.4, F.shell(hue), { ch: 0.5 }); K.box(0, 35.0, -6.6, 11, 1.4, 0.4, M.brass, { ch: 0.1 }); K.text('AS NEW', 0, 35.05, -6.9, 0.15, F.ink); for (let i = 0; i < 9; i++) { const a = i / 9 * TAU; K.disc(sin(a) * 6.6, 1.25, cos(a) * 6.6, 0.4, M.brass, { th: 0.2, r: [Math.PI / 2, 0, 0] }); }
    });
    R.node('tab', '', [0, 1.3, 0], (K) => { K.lathe([[0.5, 5.6], [0, 5.9]], M.steel, { cap: true, seg: 16 }); for (let i = 0; i < 6; i++) { const a = i / 6 * TAU; K.box(sin(a) * 4.6, 0.55, cos(a) * 4.6, 0.3, 0.1, 1.4, M.black, { ch: 0, r: [0, a, 0] }); } }); R.node('ring', '', [0, 30, 0], (K) => { K.ring(0, 0, 0, 6.2, 0.34, M.brass); for (let i = 0; i < 4; i++) { const a = i / 4 * TAU + 0.78; K.rod([sin(a) * 6.2, 0, cos(a) * 6.2], [sin(a) * 4.9, 0, cos(a) * 4.9], 0.14, M.chrome); } }); R.lamp('rl', 'ring', [0, 0, 0], (L) => { L.ring(0, -0.3, 0, 5.9, 0.18, M.glow('#ffe8d0')); }); R.lamp('top', '', [0, 0, 0], (L) => { L.box(0, 33.9, 0, 9, 0.3, 7, M.glow('#fff0e0'), { ch: 0 }); }); R.node('tag', '', [4.8, 33.4, -5.6], (K) => { K.rod([0, 0, 0], [0, -4.4, 0], 0.06, F.paper); K.box(0, -5.6, 0, 3.0, 2.4, 0.12, F.paper, { ch: 0 }); K.text('SALE', 0, -5.5, -0.1, 0.11, M.red); }); pane(D, [-6.9, 17.6, 0.4], 0.1, 32, 11.6, 0xc8dcd8, 0.12); pane(D, [6.9, 17.6, 0.4], 0.1, 32, 11.6, 0xc8dcd8, 0.12); D.st = steam(D, { alpha: 0.12, size: 0.3, speed: 0.2, life: 2.2 }); D.occ = false;
  },
  step(D, dt) { const { n, R } = D, t = D.t, e = someone(D, dt), near = D.d < 4; n.tab.rotation.y += dt * 0.25 * D.on * (e ? 0 : 1); const y = D.go('ry', e && near ? 17 + 14 * sin(t * 1.1) : 31, 4); n.ring.position.y = y; n.ring.rotation.y = t * 0.6; R.lit('rl', e ? (near ? 1 : 0.5) : 0.15); R.lit('top', (e ? 1 : 0.4) * D.on); n.tag.rotation.z = 0.14 * sin(t * 1.3); n.tag.rotation.y = 0.5 * sin(t * 0.7); D.st.k = 0.5; D.st.at(D.world([0, 1.4, -4]), D.dir([0, 0.1, -1])); if (e && near) D.hot([0, y, -4], 0.16); }, ops: {},
};
void HOTC; void KIND; void PAT; void withPat; void clamp; void seeded; void FX; void THREE; void U; void wheel; void horn; void fin;
