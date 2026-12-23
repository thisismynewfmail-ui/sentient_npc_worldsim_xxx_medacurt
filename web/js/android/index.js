// The androids of a running game: everything about them that is not a figure walking about (those are models, model.js, that
// entities.js makes as it makes anybody).  game.js makes one of these and calls it; loading this file is also what teaches
// HumanModel to make an android, and items to look like the part they are.
import './model.js';
import './icons.js';
import { AndroidWindow, LimbBoard, partCard } from './panel.js';
import { WorksWindow } from './works.js';
import { Fixtures } from './fixtures.js';
import { setSeen, lying, inHand } from './held.js';
import { seeded } from './kit.js';

export class Androids {
  constructor(game) {
    this.game = game; this.t = 0; this.boards = new Map();
    this.fixtures = game.reg && game.scene ? new Fixtures(game) : null;                    // the machines, the bins, the pods
    setSeen((id) => { const e = game.entities && game.entities.map.get(id); return e && e.last ? (game.entities.speech.has(id) ? { ...e.last, speech: 1 } : e.last) : null; });
  }
  update(dt) { this.t += dt; if (this.fixtures) this.fixtures.update(dt); if (this.weld) this._weld(dt); }

  // ---- the window (sentient/androids/menu.py): opened on one in any state, kept up to date while it is open
  window() { const w = this.game.ui.find('android'); return w && w.obj; }
  onMenu(m) {
    const w = this.window();
    if (w && w.id === m.id) { w.refresh(m); return; }
    if (w) { w.gone = true; this.game.ui.close(this.game.ui.find('android')); }
    this.game.openWin(new AndroidWindow(this.game, m), { dim: false });
  }
  onState(m) { const w = this.window(); if (w && w.id === m.id) w.refresh(m); }
  onClose(m) { const w = this.game.ui.find('android'); if (w && w.obj && (!m || w.obj.id === m.id)) { w.obj.gone = true; this.game.ui.close(w); } }
  // it is in your hands: the window has nothing more to say
  onPicked(m) { this.onClose(m); if (this.game.audio) this.game.audio.pickup(); }
  // an answer to something said.  True: the window has it
  onReply(m) { const w = this.window(); if (!w || w.id !== m.id) return false; w.reply(m); return true; }
  onInv() { const w = this.window(); if (w) w.refresh(); }

  // ---- the factory's desk and cradle, the recycler's press (works.js)
  works() { const w = this.game.ui.find('works'); return w && w.obj; }
  onWorks(m) { const w = this.works(); if (w && w.m.key === m.key) { if (m.first && m.tab) w.tab = m.tab; w.refresh(m); } else this.game.openWin(new WorksWindow(this.game, m)); }
  onWorksClose() { const w = this.game.ui.find('works'); if (w) { w.obj.gone = true; this.game.ui.close(w); } }
  onSure(m) { const w = this.works(); if (w) w.sure(m); }

  // ---- the same sockets in the overseer's view (F6) and the inspector (F2)
  board(st, o = {}) {
    const k = (o.f6 ? 'f6' : 'f2') + ':' + st.id; let b = this.boards.get(k);
    if (!b) { if (this.boards.size > 4) this.boards.clear(); b = new LimbBoard(this.game, Object.assign({ small: true }, o)); this.boards.set(k, b); }
    b.update(st); return b.el;
  }
  card(it, box) { partCard(it, box); }

  // ---- on the ground, in your hand (held.js)
  lying(look, body, id) { return lying(look, body, id, this.game.arsenal); }
  inHand(it) { try { return inHand(it, (id) => this.game.entities.speech.has(id)); } catch (e) { console.error('in hand:', e); return null; } }

  // ---- in the hand: put down where you point, or into a machine; at nothing (or crouched): its window
  useHeld(player, held, t) {
    if (!held || held.k !== 'android_head') return false;
    const g = this.game;
    if (t && !player.crouch) g.link.send({ t: 'android_place', x: t.x, y: t.y, z: t.z, face: t.face, hit: t.point });
    else g.link.send({ t: 'android_held' });
    return true;
  }

  // what happens to them and with them, as the server tells it: {a: pickup | mount | kick | clonk | on | off | sever | spark | weld | press ...}
  onFx(m) {
    const au = this.game.audio; if (!au || !au.ensure) return;
    const p = m.pos, me = this.game.player && this.game.player.pos, d = p && me ? Math.hypot(p[0] - me[0], p[1] - me[1], p[2] - me[2]) : 0; if (d > 30) return;
    const v = 1 / (1 + d * 0.22);
    if (p) { try { this._show(m, p); } catch (e) { console.error('android fx:', e); } }
    switch (m.a) {
      // (a part on or off: a quarter turn and a click)
      case 'on': if (m.slot) { au._burst(1500, 0.04, 0.34 * v, 4); au._tone(210, 0.07, 0.16 * v, 'square', 1.3, 0.05); au._burst(2600, 0.03, 0.3 * v, 6, 'bandpass', 0.12); break; } au._tone(320, 0.22, 0.16 * v, 'triangle', 2.4); au._tone(980, 0.12, 0.09 * v, 'sine', 1.2, 0.16); break;
      case 'off': if (m.slot) { au._burst(2400, 0.03, 0.3 * v, 6); au._tone(260, 0.09, 0.14 * v, 'square', 0.6, 0.05); au._burst(500, 0.12, 0.26 * v, 1.2, 'lowpass', 0.1); break; } au._tone(620, 0.34, 0.16 * v, 'triangle', 0.32); break;
      case 'clonk': case 'kick': au._burst(420, 0.09, 0.5 * v, 1.4); au._tone(150, 0.1, 0.22 * v, 'square', 0.6); break;
      case 'mount': case 'pickup': au._burst(1700, 0.05, 0.3 * v, 3); au._tone(240, 0.08, 0.14 * v, 'square', 0.8, 0.04); break;
      case 'sever': au._burst(900, 0.16, 0.6 * v, 0.9); au._burst(3200, 0.12, 0.35 * v, 4, 'bandpass', 0.05); break;
      case 'spark': for (let i = 0; i < 4; i++) au._burst(3800 + i * 500, 0.03, 0.35 * v, 5, 'bandpass', i * 0.05); break;
      case 'weld': for (let i = 0; i < 6; i++) au._burst(4200, 0.05, 0.2 * v, 3, 'bandpass', i * 0.09); break;
      case 'press': au._tone(70, 0.9, 0.5 * v, 'sawtooth', 0.5); au._burst(260, 0.6, 0.6 * v, 0.7, 'lowpass', 0.3); break;
      case 'tend': au._burst(1300, 0.08, 0.25 * v, 2); break;
      case 'sing': this._sing(m, v); break;
      case 'vend': au._burst(900, 0.05, 0.4 * v, 2); au._burst(260, 0.16, 0.6 * v, 0.9, 'lowpass', 0.45); au._tone(520, 0.08, 0.1 * v, 'square', 1.5, 0.02); break;
      case 'bought': [523, 659, 784].forEach((f, i) => au._tone(f, 0.16, 0.1 * v, 'triangle', 1, i * 0.09)); break;
      case 'dust': au._burst(2600, 0.14, 0.07 * v, 0.6); break;
      default: break;
    }
  }
  // A songbox's song: fourteen tunes, each its own steps and its own time; theirs is the voice (a doll's reed, a Basic's square one), how
  // true they sing it is how good they are at it, and slow is how they feel
  _sing(m, v) {
    const au = this.game.audio, r = seeded(977 + (m.tune || 0) * 131), minor = m.slow || r() < 0.3, S = minor ? [0, 3, 5, 7, 10, 12, 15] : [0, 2, 4, 7, 9, 12, 14, 16], root = 196 * 2 ** (Math.floor(r() * 6) / 12), beat = (m.slow ? 0.36 : 0.2 + r() * 0.07), sk = m.sk ?? 0.6;
    const e = this.game.entities && this.game.entities.map.get(m.id), cls = e && e.model && e.model.cls, wave = { nandroid: 'triangle', fembot: 'sine', basic: 'square', labor: 'sawtooth' }[cls] || 'triangle', up = { nandroid: 2, fembot: 1, labor: 0.5 }[cls] || 1, vol = (wave === 'square' || wave === 'sawtooth' ? 0.05 : 0.12) * v;
    // (a phrase, the same again with another end, a middle, the phrase)
    const line = (n) => { const o = []; let i = 2 + Math.floor(r() * 3); for (let k = 0; k < n; k++) { i = Math.max(0, Math.min(S.length - 1, i + [-2, -1, -1, 0, 1, 1, 2][Math.floor(r() * 7)])); o.push([i, r() < 0.24 ? 2 : r() < 0.16 ? 0 : 1]); } return o; }, a = line(7), b = line(8), all = [...a, [0, 2], ...a, [S.length > 7 ? 5 : 4, 2], ...b, ...a, [0, 4]];
    let t = 0.05; all.forEach(([i, l], k) => { if (l) { const off = Math.random() > sk + 0.45 ? 1 + (Math.random() - 0.5) * 0.05 : 1, f = root * up * 2 ** (S[i] / 12) * off, d = beat * l; au._tone(f, d * 0.92, vol, wave, 1.004, t); if (k % 4 === 0) au._tone(root / 2 * 2 ** ((k % 8 ? (minor ? 7 : 5) : 0) / 12), beat * 1.8, 0.1 * v, 'triangle', 0.99, t); if (k % 2) au._burst(5200, 0.02, 0.05 * v, 3, 'bandpass', t); } t += beat * Math.max(1, l); });
  }
  // and what is seen of it: sparks where a joint lets go, the cradle's arc, the ram coming down, dust off a shelf
  _show(m, p) {
    const A = this.game.arsenal; if (!A) return; const up = [0, 0.7, 0], a = m.a;
    if (a === 'sever') { A.sparks(p, up, 0xffd070, 18); A.debris(p, { n: 7, color: 0x8a8f94, size: 0.03, dir: up, push: 1.2, speed: 1.6, life: 1.1, bounce: true }); A.debris(p, { n: 4, color: 0x2a2c30, size: 0.02, dir: up, push: 0.7, speed: 1, life: 0.9 }); A.smoke(p, { n: 2, size: 0.12, life: 0.8, grow: 1.8, color: 0x9a9a9a }); }
    else if (a === 'spark' || a === 'zap') { A.sparks(p, up, 0xbfe8ff, 12); A.smoke(p, { n: 1, size: 0.08, life: 0.7, grow: 1.7 }); }
    else if (a === 'mount' || a === 'pickup') A.sparks(p, [0, 0.4, 0], 0xffe6b0, a === 'mount' ? 6 : 2);
    else if (a === 'clonk' || a === 'kick') { if ((m.k || 0.5) > 0.35) A.sparks(p, up, 0xffd070, 4); A.smoke([p[0], p[1], p[2]], { n: 1, size: 0.1, life: 0.4, grow: 1.6, color: 0xc4baa6, rise: 0.1 }); }
    else if (a === 'weld') { this.weld = { p, t: Math.min(9, m.secs || 2.2), n: 0 }; if (this.fixtures) this.fixtures.work(p); }
    else if (a === 'press') { if (this.fixtures) this.fixtures.work(p); setTimeout(() => { if (!this.game) return; A.debris([p[0], p[1] + 0.2, p[2]], { n: 14, color: 0x9aa1a8, size: 0.035, dir: up, push: 1.6, speed: 1.8, life: 1.2, bounce: true }); A.sparks([p[0], p[1] + 0.2, p[2]], up, 0xffb050, 14); A.smoke([p[0], p[1] + 0.3, p[2]], { n: 4, size: 0.24, life: 1.1, grow: 1.9, color: 0xa89a8a }); }, 680); }
    else if (a === 'dust') A.smoke(p, { n: 1, size: 0.09, life: 0.7, grow: 1.9, color: 0xd8ccb0, rise: 0.05 });
    else if (a === 'vend' && this.fixtures) this.fixtures.work(p);
  }
  // the cradle at work: a star at the tip, a spray of sparks every so often, for as long as it takes
  _weld(dt) { const w = this.weld; if (!w) return; w.t -= dt; w.n -= dt; if (w.n <= 0) { w.n = 0.13 + Math.random() * 0.12; const q = [w.p[0] + 0.1, w.p[1] + 0.5, w.p[2] - 0.05]; this.game.arsenal.sparks(q, [(Math.random() - 0.5) * 0.8, 0.5, (Math.random() - 0.5) * 0.8], 0xfff0c8, 5); } if (w.t <= 0) this.weld = null; }
  dispose() { setSeen(null); if (this.fixtures) this.fixtures.dispose(); this.fixtures = null; this.game = null; this.boards.clear(); }
}
