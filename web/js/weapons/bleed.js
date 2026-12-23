// What a wound goes on doing after the blow: an open artery spurts with the beat of the heart until somebody binds it (the
// harder the heart works, the quicker; the emptier they are, the feebler), an open wound drips, and somebody hit in the
// lungs or the throat coughs - a fit of it, bent over it with a fist at the mouth, and blood in it.
//
// Where they are bleeding from is the server's word: bd.x in the snapshot (sim/struck.py lasting), [[part, face, u, v, how
// much], ...], and the marks on the skin that still bleed (marks.js); a cough is an event (sim/struck.py cough).
import * as THREE from 'three';

const RED = 0x9c0a0c, DARK = 0x6e0709;
const _p = new THREE.Vector3(), _n = new THREE.Vector3();

export class Bleed {
  constructor(ars, sound) { this.ars = ars; this.sound = sound; this.of = new Map(); this.t = 0; }

  // a place on them, a little off the skin, and which way is out of it
  _at(M, part, f, u, v) { const p = M.skinPoint ? M.skinPoint({ part, f, u, v }, _p, _n) : null; return p ? p.addScaledVector(_n, 0.015) : null; }

  step(dt) {
    const ars = this.ars, E = ars.game && ars.game.entities;
    this.t += dt;
    if (!E || !E.map || !ars.gore()) return;
    for (const id of this.of.keys()) if (!E.map.has(id)) this.of.delete(id);
    for (const [id, e] of E.map) {
      const s = e.last, M = e.model;
      if (!s || !M || !M.skinPoint || M._drawn === false || (e.dist ?? 99) > 26) continue;
      const art = s.bd && s.bd.x, open = M.open;
      if (!art && !(open && open.length)) { if (this.of.size) this.of.delete(id); continue; }
      let r = this.of.get(id);
      if (!r) this.of.set(id, r = { beat: 0, drip: 0 });
      // (some hundred and twenty to the minute, and quicker when they run)
      if (art) {
        r.beat -= dt;
        if (r.beat <= 0) {
          r.beat = 0.52 - Math.min(0.14, (s.speed || 0) * 0.03) + Math.random() * 0.03;
          for (const a of art) this.spurt(M, a);
        }
      }
      if (open && open.length && !s.dead) {
        r.drip -= dt;
        if (r.drip <= 0) {
          const w = open[Math.floor(Math.random() * open.length)];
          r.drip = (0.35 + Math.random() * 0.8) / (0.4 + w.k) * (e.dist > 14 ? 2 : 1);
          const p = this._at(M, w.part, w.f, w.u, w.v);
          if (p) ars.debris(p.toArray(), { n: 1, color: DARK, size: 0.022 + 0.012 * w.k, speed: 0.12, life: 0.95 });
        }
      }
    }
  }

  // one beat of it: out along the skin's way out, up a little, and down
  spurt(M, [part, f, u, v, k = 0.6]) {
    const p = this._at(M, part, f, u, v);
    if (!p) return;
    const push = 0.7 + 1.9 * k, d = [_n.x, _n.y * 0.6 + 0.42, _n.z], at = p.toArray();
    this.ars.debris(at, { n: 3 + Math.round(5 * k), color: RED, size: 0.026, dir: d, push, speed: 0.22 + 0.2 * k, life: 0.85 });
    this.ars.debris(at, { n: 1 + Math.round(2 * k), color: DARK, size: 0.036, dir: d, push: push * 0.55, speed: 0.2, life: 0.95 });
  }

  // {id, k: how bad 0..1, b: 1 if there is blood in it}
  cough(m) {
    const ars = this.ars, g = ars.game, k = Math.max(0.2, Math.min(1, m.k || 0.4)), n = 2 + Math.round(k * 2 + Math.random());
    const at = [0.2 + Math.random() * 0.12];
    while (at.length < n) at.push(at[at.length - 1] + 0.24 + Math.random() * 0.13 + (at.length === 2 ? 0.16 : 0));
    const au = g.audio;
    if (m.id && (m.id === 'player' || m.id === g.playerId)) {
      // your own: the view jerks with it
      const v = { f: 150, kid: false };
      at.forEach((t, i) => ars._later(t, () => { this.sound(au, 'cough', 0, { k: k * (1 - i * 0.1), wet: !!m.b, f: v.f }); const P = g.player, J = P && P.jolt; if (J && J.kick) J.kick(-0.05 * k, (Math.random() - 0.5) * 0.02, (Math.random() - 0.5) * 0.02); }));
      return;
    }
    const e0 = ars._entity(m.id), M0 = e0 && e0.model, s0 = e0 && e0.last;
    if (!M0 || !s0 || s0.dead) return;
    const free = !s0.pose && !s0.sit && !s0.dn && !s0.uncon && !s0.sleep;
    if (free && M0.rx && M0.rx.cough) M0.rx.cough(at, k, !!m.b);
    at.forEach((t, i) => ars._later(t, () => {
      const e = ars._entity(m.id), M = e && e.model, s = e && e.last;
      if (!M || !s || s.dead) return;
      const d = ars._distTo(e.pos), q = k * (1 - i * 0.1);
      if (d < 34) this.sound(au, 'cough', d, { k: q, wet: !!m.b, f: M.voice ? M.voice().f : 150 });
      if (M.rx && M.rx.kick) { M.rx.kick('nod', 0.2 * q); M.rx.kick('bow', 0.1 * q); M.rx.kick('shrug', 0.3 * q); }
      if (!m.b || d > 24 || !ars.gore() || !M.skinPoint) return;
      const p = this._at(M, 'head', 0, 0.5, 0.86);
      if (p) ars.debris(p.toArray(), { n: 2 + Math.round(3 * q), color: i ? DARK : RED, size: 0.02, dir: [_n.x, _n.y - 0.15, _n.z], push: 0.9, speed: 0.3, life: 0.7 });
    }));
  }
}
