// The androids of a running game: everything about them that is not a figure walking about (those are models, model.js, that
// entities.js makes as it makes anybody).  game.js makes one of these and calls it; loading this file is also what teaches
// HumanModel to make an android, and items to look like the part they are.
import * as THREE from 'three';
import './model.js';
import { Lamps } from './lamps.js';
import './icons.js';
import { AndroidWindow, LimbBoard, partCard } from './panel.js';
import { WorksWindow } from './works.js';
import { Fixtures } from './fixtures.js';
import { setSeen, lying, inHand, lookOf } from './held.js';
import { setWornSeen, setWind, Aloft } from './worn.js';
import { seeded } from './kit.js';

export class Androids {
  constructor(game) {
    this.game = game; this.t = 0; this.boards = new Map();
    this.fixtures = game.reg && game.scene ? new Fixtures(game) : null;                    // the machines, the bins, the pods
    this.lamps = game.scene ? new Lamps(game) : null;                                      // lights that go about with somebody
    const who = (id) => { const e = game.entities && game.entities.map.get(id); return e && e.last ? (game.entities.speech.has(id) ? { ...e.last, speech: 1 } : e.last) : null; }; setSeen(who); setWornSeen(who); this.who = who;
    setWind(() => { const v = game.env && game.env.target; return v ? [v.windDir[0], v.windDir[1], v.wind] : [1, 0, 0.3]; });
  }
  update(dt) { this.t += dt; if (this.lamps) this.lamps.update(dt); this._kite(dt); if (this.fixtures) this.fixtures.update(dt); if (this.weld) this._weld(dt); }

  // your own kite, while it is up: the string goes from your hand
  _kite(dt) {
    const g = this.game, L = g.inv && g.inv.slots ? g.inv.slots : [], it = g.scene && g.camera ? L.slice(0, 9).find((q) => q && q.rig === 'kite' && q.rs && q.rs.up) : null;
    if (!it) { if (this.kite) { this.kite.dispose(); this.kite = null; } return; }
    if (this.kite && this.kite.look !== it.look) { this.kite.dispose(); this.kite = null; } if (!this.kite) { this.kite = new Aloft(it.look, g.scene); this.kite.look = it.look; }
    const c = g.camera.position, y = g.player.yaw || 0, q = this.who(it.aid) || {}; this.kite.step(dt, new THREE.Vector3(c.x + Math.cos(y) * 0.28 - Math.sin(y) * 0.45, c.y - 0.3, c.z - Math.sin(y) * 0.28 - Math.cos(y) * 0.45), Math.max(0.12, g.env ? g.env.daylight : 1), { expr: q.expr || ['scared', 0.6], speech: q.speech ? 1 : 0, uncon: !!q.uncon, yaw: 0, ad: { c: 1, f: 'head', car: 1 } });
  }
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
  lookOf(it) { return lookOf(it); }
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
    if (m.a === 'remember') this._remember(m);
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
      // the machines of devices.js: what each sounds like when it is asked
      case 'bell': for (let i = 0; i < Math.min(12, m.count || 3); i++) { au._tone(392, 1.5, 0.16 * v, 'sine', 0.995, i * 1.1); au._tone(987, 0.8, 0.06 * v, 'sine', 0.99, i * 1.1); au._burst(2200, 0.03, 0.12 * v, 5, 'bandpass', i * 1.1); } break;
      case 'siren': for (let i = 0; i < 3; i++) { au._tone(380, 1.0, 0.24 * v, 'sawtooth', 2.1, i * 1.9); au._tone(800, 0.9, 0.24 * v, 'sawtooth', 0.48, i * 1.9 + 0.95); } break;
      case 'arcade': (m.win ? [523, 659, 784, 1047, 1319] : [440, 392, 330, 247]).forEach((f, i) => au._tone(f, 0.1, 0.09 * v, 'square', 1, i * 0.08)); break;
      case 'strike': au._burst(180, 0.12, 0.8 * v, 1, 'lowpass'); au._tone(240, 0.5, 0.12 * v, 'triangle', 1 + 2.4 * (m.h || 0.5), 0.04); if (m.bell) { au._tone(1568, 1.6, 0.26 * v, 'sine', 0.995, 0.5); au._tone(2349, 0.9, 0.14 * v, 'sine', 0.99, 0.5); au._tone(3951, 0.4, 0.06 * v, 'sine', 0.98, 0.5); } au._burst(420, 0.08, 0.4 * v, 1.4, 'bandpass', 0.6 + Math.sqrt((m.h || 0.5) * 2.4 / 4.9)); break;
      case 'water': for (let i = 0; i < 5; i++) au._burst(900 + Math.random() * 900, 0.16, 0.16 * v, 1.2, 'bandpass', i * 0.13); for (let i = 0; i < 3; i++) au._tone(500 + i * 130, 0.07, 0.06 * v, 'sine', 1.7, 0.1 + i * 0.19); break;
      case 'fire': au._burst(320, 0.9, 0.34 * v, 0.6, 'lowpass'); for (let i = 0; i < 6; i++) au._burst(2400, 0.02, 0.2 * v, 4, 'bandpass', 0.1 + Math.random() * 0.8); break;
      case 'toast': au._burst(1800, 0.03, 0.22 * v, 4); au._tone(180, 0.05, 0.1 * v, 'square', 0.8); au._burst(2600, 0.04, 0.5 * v, 5, 'bandpass', 1.02); au._tone(320, 0.14, 0.2 * v, 'triangle', 2.2, 1.02); break;
      case 'tap': for (let i = 0; i < 3; i++) { au._tone(1250, 0.07, 0.16 * v, 'sine', 0.9, i * 0.16); au._burst(2600, 0.02, 0.16 * v, 5, 'bandpass', i * 0.16); } break;
      case 'pick': au._burst(1500, 0.05, 0.2 * v, 2); au._tone(660, 0.1, 0.06 * v, 'triangle', 1.4, 0.05); break;
      case 'work': this._worksound(m.k, au, v); break;
      default: if (!this._smallsound(m, au, v)) this._darksound(m, au, v); break;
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
    else if (a === 'glint') A.sparks([p[0] + 0.5, p[1] + 0.6, p[2] + 0.5], up, 0xffe6a0, 9);
    else if (a === 'wet' || a === 'squeak') A.debris([p[0] + (a === 'squeak' ? 0.5 : 0), p[1] + (a === 'squeak' ? 0.5 : 0.15), p[2] + (a === 'squeak' ? 0.5 : 0)], { n: 9, color: 0xa8d8ea, size: 0.022, dir: up, push: 0.6, speed: 0.8, life: 0.8 });
    else if (a === 'pour') A.smoke([p[0], p[1] + 0.9, p[2]], { n: 3, size: 0.08, life: 1.3, grow: 2.0, color: 0xf2f2f2, rise: 0.5 });
    else if (a === 'soot') { const q = Number.isInteger(p[0]) ? 0.5 : 0; A.smoke([p[0] + q, p[1] + 0.6, p[2] + q], { n: 5, size: 0.18, life: 1.8, grow: 2.2, color: 0x2a2624, rise: 0.4 }); }
    else if (a === 'thump') { const q = Number.isInteger(p[0]) ? 0.5 : 0; A.smoke([p[0] + q, p[1] + (q ? 1.05 : 0.05), p[2] + q], { n: 2, size: 0.16, life: 0.7, grow: 1.8, color: 0xb8ae9a, rise: 0.12 }); }
    else if (a === 'snip') A.debris([p[0] + 0.4, p[1] + 0.5, p[2] + 0.4], { n: 6, color: 0x7aa84a, size: 0.026, dir: up, push: 0.7, speed: 0.8, life: 0.9 });
    else if (a === 'flap') A.debris([p[0], p[1] + 1.0, p[2]], { n: 8, color: 0xd9b454, size: 0.03, dir: up, push: 1.0, speed: 1.0, life: 1.2 });
    else if (a === 'spot') A.sparks([p[0], p[1] + 0.2, p[2]], up, 0xfff2c0, 14);
    else if (a === 'hammer') A.sparks([p[0] + 0.5, p[1] + 0.5, p[2] + 0.5], up, 0xffd070, 4);
    else if (a === 'puff') A.smoke(p, { n: 2, size: 0.16, life: 2.2, grow: 2.6, color: 0xcfc9c0, rise: 0.35 });
    else if (a === 'snap2') { A.debris([p[0], p[1] + 0.1, p[2]], { n: 9, color: 0x5a4a34, size: 0.03, dir: up, push: 1.0, speed: 1.4, life: 0.9 }); A.sparks([p[0], p[1] + 0.2, p[2]], up, 0xffd070, 6); }
    else if (a === 'coin') A.sparks([p[0], p[1] + 1.0, p[2]], up, 0xffe08a, 4);
    else if (a === 'bite') A.debris([p[0], p[1] + 0.2, p[2]], { n: 5, color: 0x6a1a16, size: 0.022, dir: up, push: 0.6, speed: 0.8, life: 0.7 });
    else if (m.k && String(m.k).startsWith('head_')) {
      if (this.fixtures) this.fixtures.work(p);
      if (a === 'strike') { const e = this.game.entities && this.game.entities.map.get(m.id); if (e && e.model) e.model.up = { t: 0, h: Math.min(2.42, (m.h || 0.5) / 0.86 * 2.42) }; if (m.bell) setTimeout(() => { if (this.game) A.sparks([p[0], p[1] + 2.9, p[2]], up, 0xffe08a, 16); }, 500); }
      else if (a === 'water') A.debris([p[0], p[1] + 0.05, p[2]], { n: 10, color: 0x9fd8ea, size: 0.022, dir: up, push: 0.7, speed: 1.1, life: 0.7 });
      else if (a === 'fire') { A.sparks([p[0], p[1] - 0.1, p[2]], up, 0xffa040, 8); A.smoke([p[0], p[1] + 1.3, p[2]], { n: 3, size: 0.16, life: 1.6, grow: 2.2, color: 0x8a8a8a, rise: 0.6 }); }
      else if (a === 'toast') setTimeout(() => { if (this.game) A.debris([p[0], p[1] + 0.1, p[2]], { n: 6, color: 0x8a5a28, size: 0.02, dir: up, push: 1, speed: 1.1, life: 0.7 }); }, 1020);
      else if (a === 'pick') A.debris(p, { n: 5, color: 0x6aa84a, size: 0.025, dir: up, push: 0.6, speed: 0.7, life: 0.9 });
      else if (a === 'arcade' && m.win) A.sparks(p, up, 0x8affc0, 14);
      else if (a === 'crush') { A.debris([p[0], p[1] + 0.4, p[2]], { n: 12, color: 0x9aa1a8, size: 0.03, dir: up, push: 1.2, speed: 1.4, life: 1.1, bounce: true }); A.sparks([p[0], p[1] + 0.4, p[2]], up, 0xffb050, 10); }
      else if (a === 'grind') A.debris([p[0] - 0.3, p[1] + 0.2, p[2]], { n: 6, color: 0x7a7468, size: 0.03, dir: up, push: 0.6, speed: 0.8, life: 0.8 });
      else if (a === 'scrape') A.debris([p[0], p[1] + 0.3, p[2]], { n: 7, color: 0x4a3826, size: 0.03, dir: up, push: 0.6, speed: 0.7, life: 0.8 });
    }
  }
  // somebody else's afternoon, for as long as it lasts
  _remember(m) {
    const bad = (m.v || 0) < 0, el = document.createElement('div'); el.className = 'and-mem' + (bad ? ' bad' : ''); const t = document.createElement('div'), s = document.createElement('small'), w = String(m.text || '');
    t.textContent = '\u201c' + w.charAt(0).toUpperCase() + w.slice(1) + '.\u201d'; s.textContent = 'It is not yours. It was ' + (m.who || 'somebody') + '\u2019s.'; t.appendChild(s); el.appendChild(t); document.body.appendChild(el);
    requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add('on'))); setTimeout(() => el.classList.remove('on'), 6200); setTimeout(() => el.remove(), 7900);
    const au = this.game.audio; if (au && au.ensure) (bad ? [220, 207, 196, 147] : [392, 494, 587, 784, 740]).forEach((f, i) => au._tone(f, 1.8, 0.07, 'sine', 0.998, i * 0.5));
  }
  // the small ones at their work (sentient/androids/errand.py).  True: it was one of theirs
  _smallsound(m, au, v) {
    const T = (...a) => au._tone(...a), N = (...a) => au._burst(...a), R = Math.random;
    switch (m.a) {
      case 'glint': T(1760, 0.5, 0.05 * v, 'sine', 1.01); T(2637, 0.4, 0.03 * v, 'sine', 1.0, 0.06); N(400, 0.12, 0.12 * v, 0.8, 'lowpass'); break;
      case 'squeak': for (let i = 0; i < 6; i++) T(1100 + (i % 2) * 260, 0.16, 0.05 * v, 'triangle', i % 2 ? 0.8 : 1.3, i * 0.5 + R() * 0.05); break;
      case 'wet': for (let i = 0; i < 4; i++) N(700 + R() * 500, 0.22, 0.2 * v, 1.0, 'bandpass', i * 0.24); break;
      case 'pour': for (let i = 0; i < 9; i++) T(380 + i * 45, 0.14, 0.04 * v, 'sine', 1.15, 0.1 + i * 0.14); N(1600, 1.4, 0.1 * v, 0.8, 'bandpass', 0.1); T(2200, 0.3, 0.04 * v, 'triangle', 1, 1.7); break;
      case 'post': N(900, 0.05, 0.4 * v, 2); T(300, 0.1, 0.08 * v, 'square', 0.7, 0.05); N(2200, 0.08, 0.2 * v, 3, 'bandpass', 0.16); break;
      case 'lick': T(240, 0.16, 0.16 * v, 'sine', 2.6); N(1200, 0.08, 0.3 * v, 1.4, 'bandpass', 0.14); T(420, 0.12, 0.16 * v, 'sine', 0.4, 0.3); break;
      case 'cough': N(320, 0.22, 0.5 * v, 0.9, 'lowpass'); T(130, 0.24, 0.16 * v, 'sawtooth', 0.6); for (let i = 0; i < 4; i++) N(1500 + R() * 900, 0.04, 0.3 * v, 3, 'bandpass', 0.24 + i * 0.08); break;
      case 'spot': for (let i = 0; i < 4; i++) T(i % 2 ? 1480 : 1180, 0.15, 0.14 * v, 'square', 1, i * 0.17); break;
      case 'cry': [392, 523, 392, 523].forEach((f, i) => { T(f, 0.24, 0.12 * v, 'sawtooth', 1.01, i * 0.2); T(f * 1.5, 0.22, 0.05 * v, 'square', 1, i * 0.2); }); break;
      case 'lid2': N(200, 0.4, 0.5 * v, 0.8, 'lowpass'); T(82, 1.6, 0.2 * v, 'sine', 0.99, 0.3); break;
      case 'thump': N(120, 0.16, 0.9 * v, 0.9, 'lowpass'); T(74, 0.2, 0.34 * v, 'sine', 0.6); N(900, 0.03, 0.2 * v, 2); break;
      case 'hammer': for (let i = 0; i < 4; i++) { N(2100, 0.03, 0.5 * v, 4, 'bandpass', i * 0.42); T(620, 0.08, 0.1 * v, 'triangle', 0.8, i * 0.42); } break;
      case 'rung': N(1300, 0.04, 0.34 * v, 3); T(440, 0.08, 0.08 * v, 'triangle', 1.1); break;
      case 'bite': N(2600, 0.05, 0.6 * v, 4); N(500, 0.1, 0.4 * v, 1.2, 'bandpass', 0.03); break;
      case 'snip': for (let i = 0; i < 2; i++) { N(4200, 0.03, 0.3 * v, 5, 'bandpass', i * 0.16); N(2900, 0.03, 0.2 * v, 5, 'bandpass', i * 0.16 + 0.05); } break;
      case 'creak': T(210, 0.5, 0.06 * v, 'sawtooth', 1.4); T(250, 0.5, 0.06 * v, 'sawtooth', 0.7, 0.9); [660, 880, 990].forEach((f, i) => T(f, 0.3, 0.03 * v, 'sine', 1, 0.1 + i * 0.5)); break;
      case 'fwump': N(260, 0.2, 0.7 * v, 0.7, 'lowpass'); N(1400, 0.1, 0.3 * v, 1, 'bandpass', 0.02); break;
      case 'ding': T(1568, 1.1, 0.14 * v, 'sine', 0.996); T(3136, 0.6, 0.05 * v, 'sine', 0.99); break;
      case 'flap': for (let i = 0; i < 7; i++) N(700 + (i % 2) * 300, 0.06, 0.4 * v, 1.4, 'bandpass', i * 0.13); for (let i = 0; i < 5; i++) N(1900, 0.03, 0.3 * v, 5, 'bandpass', 0.05 + i * 0.19); break;
      case 'soot': for (let i = 0; i < 5; i++) N(1100 + R() * 700, 0.24, 0.14 * v, 0.7, 'bandpass', i * 0.34); break;
      case 'coin': T(2093, 0.3, 0.1 * v, 'sine', 1.0); T(3136, 0.25, 0.07 * v, 'sine', 1, 0.07); N(3400, 0.03, 0.2 * v, 6); break;
      case 'bark': for (let i = 0; i < 2; i++) { T(330, 0.1, 0.24 * v, 'sawtooth', 0.55, i * 0.26); N(700, 0.09, 0.4 * v, 1.2, 'bandpass', i * 0.26); } break;
      case 'organ': this._organ(m, v); break;
      // what one carries (rigs.js)
      case 'ping': T(420 + (m.f || 0) * 1500, 0.14, 0.1 * v, 'sine', 1.0); T(840 + (m.f || 0) * 3000, 0.08, 0.03 * v, 'sine', 1.0); break;
      case 'puff': N(520, 0.7, 0.06 * v, 0.6, 'lowpass'); break;
      case 'snap2': N(1500, 0.05, 1.0 * v, 3); N(240, 0.18, 0.9 * v, 1, 'lowpass', 0.01); T(170, 0.3, 0.2 * v, 'square', 0.5, 0.01); for (let i = 0; i < 4; i++) N(2400, 0.03, 0.3 * v, 5, 'bandpass', 0.08 + i * 0.05); break;
      case 'tapstick': for (const t of [0, 0.34]) { N(620, 0.05, 0.5 * v, 2, 'bandpass', t); T(180, 0.07, 0.12 * v, 'triangle', 0.7, t); } T(1568, 0.5, 0.05 * v, 'sine', 1, 0.05); T(1975, 0.4, 0.04 * v, 'sine', 1, 0.1); break;
      case 'bark2': T(880, 0.1, 0.12, 'square', 1); T(660, 0.14, 0.12, 'square', 1, 0.12); break;
      case 'kite': N(700, 1.6, 0.2 * v, 0.5, 'bandpass'); T(300, 1.4, 0.05 * v, 'sine', 2.2, 0.1); for (let i = 0; i < 6; i++) N(1200, 0.06, 0.16 * v, 1.4, 'bandpass', 0.4 + i * 0.2); break;
      default: return false;
    }
    return true;
  }
  // nine tunes on forty-one pipes: a bass that goes oom-pah-pah (or oom-pah), a tune over it that breathes a little out of true
  _organ(m, v) {
    const au = this.game.audio, r = seeded(4111 + (m.tune || 0) * 977), three = r() < 0.6, beat = 0.24 + r() * 0.08, root = 261.6 * 2 ** (Math.floor(r() * 5) / 12), S = r() < 0.3 ? [0, 2, 3, 5, 7, 8, 11, 12, 14, 15] : [0, 2, 4, 5, 7, 9, 11, 12, 14, 16], n = three ? 3 : 4, bars = Math.floor(20 / (beat * n)), ch = [0, 0, 5, 7, 0, 5, 7, 0], vol = 0.05 * v;
    const phrase = (o) => { const p = []; let i = o; for (let b = 0; b < 4; b++) for (let k = 0; k < n; k++) { if (k && r() < 0.24) { p.push(null); continue; } i = Math.max(0, Math.min(S.length - 1, i + [-2, -1, -1, 1, 1, 2, 3][Math.floor(r() * 7)])); p.push(i); } p[p.length - 1] = null; return p; }, A = phrase(3), B = phrase(5), all = [A, A, B, A];
    for (let b = 0; b < bars; b++) {
      const t0 = 0.05 + b * n * beat, c = ch[b % 8], ph = all[Math.floor(b / 4) % 4];
      au._tone(root / 2 * 2 ** (c / 12), beat * 0.9, vol * 1.5, 'triangle', 1, t0); for (let k = 1; k < n; k++) for (const q of [0, 4, 7]) au._tone(root * 2 ** ((c + q) / 12), beat * 0.42, vol * 0.42, 'square', 1, t0 + k * beat);
      for (let k = 0; k < n; k++) { const q = ph[(b % 4) * n + k]; if (q === null || q === undefined) continue; const f = root * 2 * 2 ** (S[q] / 12); au._tone(f, beat * 0.95, vol, 'square', 1.002, t0 + k * beat); au._tone(f * 2.006, beat * 0.9, vol * 0.34, 'triangle', 0.998, t0 + k * beat); }
      if (b % 2 === 0) au._burst(6000, 0.05, 0.05 * v, 3, 'bandpass', t0);
    }
  }
  // the darker ones.  Most of them are quiet
  _darksound(m, au, v) {
    const T = (...a) => au._tone(...a), N = (...a) => au._burst(...a), R = Math.random, e = this.game.entities && this.game.entities.map.get(m.id), cls = e && e.model && e.model.cls, up = { nandroid: 1.7, fembot: 1.25, labor: 0.6, basic: 1 }[cls] || 1, wave = cls === 'basic' ? 'square' : 'sawtooth', q = cls === 'basic' ? 0.05 : 0.07;
    switch (m.a) {
      case 'drip': for (let i = 0; i < 3; i++) T(1500 - i * 120, 0.09, 0.2 * v, 'sine', 0.55, i * 0.7); break;
      case 'lid': N(180, 0.3, 0.9 * v, 0.9, 'lowpass'); T(90, 0.6, 0.24 * v, 'square', 0.7); for (let i = 0; i < 4; i++) N(1900, 0.03, 0.3 * v, 5, 'bandpass', 0.5 + i * 0.14); break;
      case 'screw': for (let i = 0; i < 7; i++) N(1200 + i * 90, 0.05, 0.16 * v, 6, 'bandpass', i * 0.08); T(620, 0.6, 0.05 * v, 'triangle', 1.12, 0.05); break;
      case 'copy': for (let i = 0; i < 12; i++) N(2600, 0.06, 0.12 * v, 4, 'bandpass', i * 0.24 + R() * 0.05); T(180, 3, 0.05 * v, 'triangle', 1.5); T(181.5, 3, 0.05 * v, 'triangle', 1.5, 0.4); break;
      case 'laugh': { const n = m.empty ? 9 : 8, f0 = 270 * up; for (let i = 0; i < n; i++) { const t = i * (m.empty ? 0.3 + R() * 0.14 : 0.155); if (m.empty) N(700 + R() * 200, 0.16, 0.24 * v, 1.4, 'bandpass', t); else { T(f0 * (1.32 - i * 0.045), 0.12, q * 1.5 * v, wave, 0.72, t); N(900, 0.05, 0.1 * v, 1.2, 'bandpass', t); } } if (m.empty) T(f0 * 0.8, 2.6, 0.02 * v, wave, 0.5, 0.4); break; }
      case 'reel': for (let i = 0; i < 26; i++) N(1500 + (i % 3) * 200, 0.02, 0.18 * v, 4, 'bandpass', i * 0.06); break;
      case 'gasp': N(1500, 0.35, 0.3 * v, 0.9); T(500 * up, 0.5, q * v, wave, 1.5, 0.12); break;
      case 'zap': for (let i = 0; i < 5; i++) N(3200 + R() * 1500, 0.04, 0.4 * v, 5, 'bandpass', i * 0.05); T(70, 0.36, 0.2 * v, 'sawtooth', 0.8); T(430 * up, 0.4, q * v, wave, 0.7, 0.1); break;
      case 'breath': N(520, 1.4, 0.17 * v, 0.7, 'bandpass'); N(360, 1.5, 0.15 * v, 0.7, 'bandpass', 1.75); T(52, 0.12, 0.2 * v, 'sine', 0.7, 0.4); T(46, 0.12, 0.16 * v, 'sine', 0.7, 0.66); break;
      case 'stamp': N(300, 0.08, 0.6 * v, 1.2, 'lowpass', 0.5); T(1250, 0.05, 0.1 * v, 'square', 1); T(1250, 0.05, 0.1 * v, 'square', 1, 0.12); break;
      case 'grind': for (let i = 0; i < 9; i++) N(200 + R() * 260, 0.22, 0.36 * v, 0.9, 'bandpass', i * 0.16); T(58, 1.7, 0.18 * v, 'sawtooth', 0.9); break;
      case 'knell': for (let i = 0; i < 3; i++) { T(110, 4.4, 0.34 * v, 'sine', 0.995, i * 2.6); T(277, 2.8, 0.14 * v, 'sine', 0.99, i * 2.6); T(329, 2.2, 0.08 * v, 'sine', 0.99, i * 2.6); T(660, 0.9, 0.05 * v, 'sine', 0.98, i * 2.6); N(900, 0.05, 0.3 * v, 2, 'bandpass', i * 2.6); } break;
      case 'whistle': T(2100, 0.7, 0.16 * v, 'sine', 1.02); T(2160, 0.7, 0.12 * v, 'sine', 1.0, 0.01); break;
      case 'sob': for (let i = 0; i < 5; i++) { T(330 * up * (1 - i * 0.05), 0.42, 0.03 * v, 'triangle', 0.8, i * 0.75 + R() * 0.2); N(1100, 0.12, 0.05 * v, 1, 'bandpass', i * 0.75 + 0.45); } break;
      case 'tannoy': T(659, 0.4, 0.14 * v, 'sine', 1); T(523, 0.7, 0.14 * v, 'sine', 1, 0.4); N(1500, 0.5, 0.06 * v, 0.8, 'bandpass', 1.0); break;
      case 'blink': for (const [t, d] of [[0, 0.07], [0.2, 0.07], [0.4, 0.07], [0.7, 0.2], [1.0, 0.2]]) N(3600, d * 0.4, 0.07 * v, 8, 'bandpass', t); break;
      case 'clack': N(900, 0.04, 0.7 * v, 3); N(200, 0.1, 0.6 * v, 1.2, 'lowpass', 0.01); T(140, 0.2, 0.12 * v, 'square', 0.6, 0.02); break;
      case 'ratchet': for (let i = 0; i < 9; i++) N(1400 + i * 60, 0.03, 0.36 * v, 5, 'bandpass', i * 0.09); break;
      case 'crush': N(160, 0.7, 0.9 * v, 0.7, 'lowpass'); for (let i = 0; i < 6; i++) N(2200 + R() * 1200, 0.05, 0.4 * v, 4, 'bandpass', 0.1 + i * 0.07); T(60, 0.9, 0.3 * v, 'sawtooth', 0.5); break;
      case 'gavel': for (let i = 0; i < 2; i++) { N(520, 0.06, 0.8 * v, 2, 'bandpass', i * 0.34); N(160, 0.1, 0.5 * v, 1, 'lowpass', i * 0.34); } break;
      case 'weave': for (let i = 0; i < 6; i++) { N(420, 0.07, 0.3 * v, 1.6, 'bandpass', i * 0.34); N(1700, 0.05, 0.12 * v, 3, 'bandpass', i * 0.34 + 0.17); } T(740 * up, 1.6, 0.02 * v, 'sine', 0.94, 0.2); break;
      case 'pinch': N(2600, 0.2, 0.2, 2); T(90, 0.5, 0.2, 'sine', 0.8); break;
      case 'scrape': for (let i = 0; i < 4; i++) N(1300 + (i % 2) * 500, 0.16, 0.3 * v, 1, 'bandpass', i * 0.2); break;
      case 'cord': N(1100, 0.05, 0.3 * v, 3); T(300, 0.2, 0.06 * v, 'triangle', 1.6, 0.04); break;
      case 'static': N(2400, 1.4, 0.12 * v, 0.5, 'bandpass'); T(1000, 0.16, 0.07 * v, 'sine', 1, 0.2); T(1000, 0.16, 0.07 * v, 'sine', 1, 0.5); T(1000, 0.5, 0.07 * v, 'sine', 1, 0.8); break;
      case 'snap': N(3000, 0.05, 0.7 * v, 4); T(900, 0.7, 0.1 * v, 'sine', 0.3, 0.02); break;
      case 'hum': T(55, 3.2, 0.3 * v, 'sine', 1.04); T(82.6, 3.2, 0.16 * v, 'triangle', 0.98); T(233, 2.4, 0.03 * v, 'sawtooth', 1.06, 0.5); N(300, 2.6, 0.12 * v, 0.6, 'lowpass', 0.3); break;
      // a string, and under it the voice that it is tied to
      case 'note': { const f = 196 * 2 ** ([0, 2, 3, 5, 7, 8, 11, 12][m.i || 0] / 12) * (up > 1.2 ? 2 : 1); T(f, 1.6, 0.16 * v, 'triangle', 0.998); T(f * 2.003, 0.9, 0.05 * v, 'sine', 0.996); T(f * (1 + (1 - (m.sk ?? 0.6)) * (R() - 0.5) * 0.05), 1.1, q * 0.75 * v, wave, 0.985, 0.05); N(f * 3, 0.03, 0.14 * v, 6); break; }
      default: break;
    }
  }
  // what a machine sounds like at its work, when it has no sound of its own above
  _worksound(k, au, v) {
    if (k === 'head_press') { for (let i = 0; i < 5; i++) { au._burst(240, 0.1, 0.4 * v, 1, 'lowpass', i * 0.24); au._burst(1500, 0.04, 0.24 * v, 3, 'bandpass', i * 0.24 + 0.1); } }
    else if (k === 'head_mender') for (let i = 0; i < 18; i++) au._burst(1700, 0.02, 0.2 * v, 4, 'bandpass', i * 0.07);
    else if (k === 'head_switch') { for (let i = 0; i < 2; i++) { au._tone(440, 0.4, 0.07 * v, 'sine', 1, i * 0.9); au._tone(480, 0.4, 0.07 * v, 'sine', 1, i * 0.9); } au._burst(2300, 0.03, 0.3 * v, 5); }
    else if (k === 'head_safe') { for (let i = 0; i < 6; i++) au._burst(2600, 0.02, 0.2 * v, 6, 'bandpass', i * 0.11); au._burst(180, 0.2, 0.6 * v, 0.9, 'lowpass', 0.8); au._tone(110, 0.5, 0.12 * v, 'triangle', 0.8, 0.85); }
    else if (k === 'head_clock') for (let i = 0; i < 4; i++) au._burst(i % 2 ? 1500 : 1900, 0.03, 0.24 * v, 5, 'bandpass', i * 0.5);
    else if (k === 'head_tutor') for (let i = 0; i < 8; i++) au._burst(3400, 0.05, 0.1 * v, 3, 'bandpass', i * 0.12 + Math.random() * 0.04);
    else if (k === 'head_chess') for (let i = 0; i < 3; i++) au._burst(700, 0.04, 0.34 * v, 3, 'bandpass', i * 0.5);
    else if (k === 'head_examiner') { au._tone(1200, 0.06, 0.08 * v, 'sine', 1); au._tone(110, 0.5, 0.06 * v, 'sine', 1, 0.05); }
    else if (k === 'head_appraiser') { au._tone(1900, 0.3, 0.05 * v, 'sine', 1.01); au._burst(3000, 0.03, 0.14 * v, 6, 'bandpass', 0.1); }
    else if (k === 'head_vane') au._tone(620, 0.4, 0.06 * v, 'triangle', 0.7);
    else { au._burst(1300, 0.05, 0.24 * v, 3); au._tone(330, 0.12, 0.07 * v, 'triangle', 1.3, 0.05); }
  }
  // the cradle at work: a star at the tip, a spray of sparks every so often, for as long as it takes
  _weld(dt) { const w = this.weld; if (!w) return; w.t -= dt; w.n -= dt; if (w.n <= 0) { w.n = 0.13 + Math.random() * 0.12; const q = [w.p[0] + 0.1, w.p[1] + 0.5, w.p[2] - 0.05]; this.game.arsenal.sparks(q, [(Math.random() - 0.5) * 0.8, 0.5, (Math.random() - 0.5) * 0.8], 0xfff0c8, 5); } if (w.t <= 0) this.weld = null; }
  dispose() { setSeen(null); if (this.fixtures) this.fixtures.dispose(); this.fixtures = null; this.game = null; this.boards.clear(); }
}
