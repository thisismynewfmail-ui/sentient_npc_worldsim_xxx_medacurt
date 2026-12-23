// The androids of a running game: everything about them that is not a figure walking about (those are models, model.js, that
// entities.js makes as it makes anybody).  game.js makes one of these and calls it; loading this file is also what teaches
// HumanModel to make an android, and items to look like the part they are.
import './model.js';
import './icons.js';
import { AndroidWindow, LimbBoard, partCard } from './panel.js';
import { WorksWindow } from './works.js';
import { Fixtures } from './fixtures.js';

export class Androids {
  constructor(game) {
    this.game = game; this.t = 0; this.boards = new Map();
    this.fixtures = game.reg && game.scene ? new Fixtures(game) : null;                    // the machines, the bins, the pods
  }
  update(dt) { this.t += dt; if (this.fixtures) this.fixtures.update(dt); }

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
    switch (m.a) {
      case 'on': au._tone(320, 0.22, 0.16 * v, 'triangle', 2.4); au._tone(980, 0.12, 0.09 * v, 'sine', 1.2, 0.16); break;
      case 'off': au._tone(620, 0.34, 0.16 * v, 'triangle', 0.32); break;
      case 'clonk': case 'kick': au._burst(420, 0.09, 0.5 * v, 1.4); au._tone(150, 0.1, 0.22 * v, 'square', 0.6); break;
      case 'mount': case 'pickup': au._burst(1700, 0.05, 0.3 * v, 3); au._tone(240, 0.08, 0.14 * v, 'square', 0.8, 0.04); break;
      case 'sever': au._burst(900, 0.16, 0.6 * v, 0.9); au._burst(3200, 0.12, 0.35 * v, 4, 'bandpass', 0.05); break;
      case 'spark': for (let i = 0; i < 4; i++) au._burst(3800 + i * 500, 0.03, 0.35 * v, 5, 'bandpass', i * 0.05); break;
      case 'weld': for (let i = 0; i < 6; i++) au._burst(4200, 0.05, 0.2 * v, 3, 'bandpass', i * 0.09); break;
      case 'press': au._tone(70, 0.9, 0.5 * v, 'sawtooth', 0.5); au._burst(260, 0.6, 0.6 * v, 0.7, 'lowpass', 0.3); break;
      case 'tend': au._burst(1300, 0.08, 0.25 * v, 2); break;
      case 'dust': au._burst(2600, 0.14, 0.07 * v, 0.6); break;
      default: break;
    }
  }
  dispose() { if (this.fixtures) this.fixtures.dispose(); this.fixtures = null; this.game = null; this.boards.clear(); }
}
