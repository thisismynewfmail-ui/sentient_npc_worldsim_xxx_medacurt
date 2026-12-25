// What is said in a works by nobody one could look at: a voice out of a machine, and the one out of the ceiling.
//   Words(game)   .from(pos, text, secs)   words that hang in the air where they came from, letter by letter, and go as steam goes
//                 .above(text, own)        the tannoy: a strip of bulbs under the roof of the picture, three strokes of the gong first
//                 .update(dt)  .dispose()
import * as THREE from 'three';
import { h } from '../../util.js';

const V = new THREE.Vector3(), MOST = 5, FAR = 22;
export class Words {
  constructor(game) { this.game = game; this.L = []; this.box = null; this.strip = null; this.line = null; this.queue = []; }
  _box() { if (!this.box) { this.box = h('div', { class: 'pw-words' }); (document.getElementById('ui') || document.body).appendChild(this.box); } return this.box; }
  from(pos, text, secs = 4) {
    const S = this.game.settings; if (!text || S && S.gameplay && S.gameplay.show_bubbles === false) return; const same = this.L.find((q) => Math.hypot(q.p[0] - pos[0], q.p[1] - pos[1], q.p[2] - pos[2]) < 0.6); if (same) this._drop(same);
    if (this.L.length >= MOST) this._drop(this.L[0]); const el = h('div', { class: 'pw-word' }); this._box().appendChild(el); this.L.push({ p: pos.slice(), text, el, t: 0, T: Math.max(2.6, secs), n: -1 });
  }
  _drop(q) { q.el.remove(); const i = this.L.indexOf(q); if (i >= 0) this.L.splice(i, 1); }
  above(text, own) { this.queue.push([String(text || ''), own ? 1 : 0]); if (this.queue.length > 3) this.queue.shift(); }
  _above(dt) {
    let s = this.line; if (!s) { const q = this.queue.shift(); if (!q) return; const el = h('div', { class: 'pw-tannoy' + (q[1] ? ' own' : '') }, h('i', {}), h('span', {}), h('i', {})); this._box().appendChild(el); s = this.line = { el, sp: el.children[1], text: q[0], t: 0, n: -1, T: 2.6 + q[0].length * 0.075 }; requestAnimationFrame(() => el.classList.add('on')); }
    s.t += dt; const n = Math.max(0, Math.min(s.text.length, Math.floor((s.t - 1.1) * 22))); if (n !== s.n) { s.n = n; s.sp.textContent = s.text.slice(0, n) + (n < s.text.length ? '\u2588' : ''); } if (s.t > s.T) s.el.classList.remove('on'); if (s.t > s.T + 0.6) { s.el.remove(); this.line = null; }
  }
  update(dt) {
    if (this.line || this.queue.length) this._above(dt); else if (this.box && !this.L.length) { this.box.remove(); this.box = null; } if (!this.L.length) return; const cam = this.game.camera, W = window.innerWidth, H = window.innerHeight;
    for (const q of [...this.L]) {
      q.t += dt; if (q.t > q.T) { this._drop(q); continue; } V.set(q.p[0], q.p[1] + q.t * 0.08, q.p[2]); const d = cam ? V.distanceTo(cam.position) : 0; if (cam) V.project(cam); const out = !cam || V.z > 1 || d > FAR; if (out) { if (!q.hid) { q.hid = 1; q.el.style.display = 'none'; } continue; }
      if (q.hid) { q.hid = 0; q.el.style.display = ''; } const n = Math.min(q.text.length, Math.floor(q.t * 26)); if (n !== q.n) { q.n = n; q.el.textContent = q.text.slice(0, n); }
      const k = Math.min(1, q.t * 4, (q.T - q.t) * 1.4) * Math.min(1, Math.max(0.25, 1.5 - d / FAR * 1.3)); q.el.style.opacity = k.toFixed(2); q.el.style.transform = `translate(-50%, -100%) translate(${((V.x * 0.5 + 0.5) * W).toFixed(1)}px, ${((-V.y * 0.5 + 0.5) * H).toFixed(1)}px)`;
    }
  }
  dispose() { if (this.box) this.box.remove(); this.box = null; this.L = []; this.queue = []; this.line = null; }
}
