// The androids of a running game: everything about them that is not a figure walking about (those are models, model.js, that
// entities.js makes as it makes anybody).  game.js makes one of these and calls it; loading this file is also what teaches
// HumanModel to make an android, and items to look like the part they are.
import * as THREE from 'three';
import './model.js';
import { Lamps } from './lamps.js';
import { YardSound } from './yard_sound.js';
import './icons.js';
import { AndroidWindow, LimbBoard, partCard } from './panel.js';
import { WorksWindow } from './works.js';
import { Fixtures } from './fixtures.js';
import { PlantView } from './plant/view.js';
import { HOT } from './mat.js';
import { DIRT } from './plant/hall.js';
import { Words } from './plant/words.js';
import { play as noise } from './plant/sound.js';
import { PlantPanel, IntakeWindow, StoreWindow } from './plant/windows.js';
import { DeskWindow } from './plant/desk.js';
import { uiConfirm } from '../dialog.js';
import { setSeen, lying, inHand, lookOf } from './held.js';
import { setWornSeen, setWind, Aloft } from './worn.js';
import { seeded } from './kit.js';

export class Androids {
  constructor(game) {
    this.game = game; this.t = 0; this.boards = new Map();
    this.fixtures = game.reg && game.scene ? new Fixtures(game) : null;                    // the machines, the bins, the pods
    this.lamps = game.scene ? new Lamps(game) : null;                                      // lights that go about with somebody
    this.yard = new YardSound(game);                                                       // ... and what one hears of them coming
    this.plants = new Map();                                                               // the reclamation plants near by, running (plant/view.js)
    this.words = game.scene ? new Words(game) : null;                                      // ... and what is said in there by nobody (plant/words.js)
    const who = (id) => { const e = game.entities && game.entities.map.get(id); return e && e.last ? (game.entities.speech.has(id) ? { ...e.last, speech: 1 } : e.last) : null; }; setSeen(who); setWornSeen(who); this.who = who;
    setWind(() => { const v = game.env && game.env.target; return v ? [v.windDir[0], v.windDir[1], v.wind] : [1, 0, 0.3]; });
  }
  update(dt) { this._plants(dt); if (this.words) this.words.update(dt); this.t += dt; if (this.lamps) this.lamps.update(dt); this.yard.update(dt); this._kite(dt); if (this.fixtures) this.fixtures.update(dt); if (this.weld) this._weld(dt); }

  // ---- the reclamation plants (sentient/androids/plant): what the server says of one goes to its view
  onPlant(m) {
    if (!this.game.scene) return; let p = this.plants.get(m.key);
    if (m.a === 'full') { if (p) p.dispose(); try { this.plants.set(m.key, new PlantView(this.game, m)); } catch (e) { console.error('a plant:', e); this.plants.delete(m.key); } }
    else if (!p) return; else if (m.a === 'ev') p.onEv(m.ev); else if (m.a === 'mv') p.onMv(m.l, m.r); else if (m.a === 'gone') { p.dispose(); this.plants.delete(m.key); }
  }
  _plants(dt) { let air = null; for (const p of this.plants.values()) { try { p.update(dt); } catch (e) { p.fail('a frame', e); } if (p.air.k > (air ? air.k : 0)) air = p.air; } this.air = air; }
  // somebody on a hook, a belt, a shelf: [x, y, z, how tall, how wide, are they to be seen], from their snapshot's ad.pl
  // how light it is somewhere, s and b: of the day and of the building's own light.  In the hall of a works that is the lamps' doing, and the fire's (plant/hall.js).  -> [s, b]
  glow(x, y, z, s, b) {
    for (const p of this.plants.values()) { const h = p.hall; if (!h || p.far > 1 || !h.has(x, z)) continue; let f = 0; for (const q of HOT.uHot.value) if (q.w > 0.02) f += q.w / (1 + 0.09 * ((q.x - x) ** 2 + (q.y - y) ** 2 + (q.z - z) ** 2)); return [s * DIRT, Math.min(1.1, h.left(b) + 0.66 * h.at(x, y, z) + 0.06 + 0.16 * f)]; }
    return [s, b];
  }
  whereIn(pl, id) { const p = pl && this.plants.get(pl[0]); return p ? p.where(id) : null; }
  // what takes whoever stands there with it: a running belt
  carry(pos) { for (const p of this.plants.values()) { const v = p.far < 1 ? p.carry(pos) : null; if (v) return v; } return null; }
  // the machines that are somebody (fixtures.js, dev/): one is told to do something; where one has hold of who is in it; somebody who is only being made
  // a machine begins.  Whoever set it going wants to see that, and not the window it was set going from: the window steps aside (what comes of it is said, shown or handed
  // over when the machine has got that far, and another E brings the window back).  A dial turned, a key pressed is over before one has looked up: for those it stays
  onOp(m) {
    const me = this.game.playerId || 'player';
    if (!m.end && m.dur >= 4.4 && (!m.by || m.by === me)) { const a = this.window(), w = this.works(); if (a && a.id === m.id) this._aside('android'); else if (w && (m.k === 'recycler_press' || m.k === 'assembly_cradle')) this._aside('works'); }
    if (this.fixtures) this.fixtures.onOp(m);
  }
  _aside(kind) { const ui = this.game.ui, w = ui.find(kind); if (!w || w.going) return; w.going = 1; if (w.el) w.el.classList.add('aside'); setTimeout(() => { if (ui.windows.includes(w)) ui.close(w); }, 230); }
  poseOf(id) { return this.fixtures ? this.fixtures.pose(id) : null; }
  hidden(id) { return !!this.fixtures && this.fixtures.hidden(id); }
  // the name of the machine a cell is part of
  // what one points at in a works: [its name, what a hand does there]
  pointed(b, t) {
    if (b.name === 'plant_stop') return ['Emergency Stop', 'press']; if (b.name === 'plant_cube') return ['Cube', 'look'];
    if (/belt|slat|sill/.test(b.name)) { for (const p of this.plants.values()) { const q = p.far < 1 && t.point ? p.lies(t.point) : null; if (q && q.name) return [q.name, q.who ? 'take hold' : q.k === 'part' || q.k === 'ingot' ? 'take' : 'look']; } return [b.label, 'look']; }
    return [this.machineAt(t.x, t.y, t.z) || b.label, 'look'];
  }
  machineAt(x, y, z) { const reg = (this.game.reg.androids || {}).plant || {}; for (const p of this.plants.values()) { const s = p.far < 1 ? p.label(x, y, z) : null; if (s && reg[s.k]) return reg[s.k].label; } return null; }

  // the room over the Well (plant/desk.js): somebody has sat down at the desk
  noise(name, v, d) { noise(this.game.audio, name, v, d); }
  onDesk(m) {
    const ui = this.game.ui, w = ui.find('desk'); if (m.a === 'close') { if (w) { w.obj.ended = true; ui.close(w); } return; } if (w && w.obj.key === m.key) { w.obj.refresh(m); return; }
    if (m.a !== 'open' || !this.plants.get(m.key)) return; if (w) { w.obj.ended = true; ui.close(w); } this.game.openWin(new DeskWindow(this.game, m), { dim: false, sticky: true });
  }
  // its windows (plant/windows.js): a machine's own, the counter's, the shop's - and what is asked before somebody who is awake goes in
  onPlantWindow(m) {
    const ui = this.game.ui, K = { plant_panel: ['plant', PlantPanel], plant_intake: ['plant_intake', IntakeWindow], plant_store: ['plant_store', StoreWindow] }[m.t], shut = (k) => { const w = ui.find(k); if (w) { w.obj.gone = true; ui.close(w); } };
    if (m.t === 'plant_close') { shut('plant_intake'); shut('plant_store'); return; } if (m.t === 'plant_sure') { const w = ui.find('plant_intake'); if (w && m.id === null) w.obj.sure(m); else this._feedSure(m); return; }
    const w = ui.find(K[0]); if (w && (K[0] !== 'plant' || (w.obj.m.k === 'mains') === (m.k === 'mains'))) { w.obj.refresh(m); return; } if (w) shut(K[0]); if (!m.first) return; this.game.openWin(new K[1](this.game, m), { dim: K[0] === 'plant' && m.k !== 'mains' ? false : undefined });
  }
  async _feedSure(m) { if (await uiConfirm(`${m.name} is awake, and has seen where you are taking them.`, { title: m.label, ok: 'Put them in', cancel: 'Let them be', danger: true, icon: 'warn' })) this.game.link.send({ t: 'plant_op', key: m.key, id: m.id, op: 'feed', arg: m.arg, sure: true }); }

  // your own kite, while it is up: the string goes from your hand
  _kite(dt) {
    const g = this.game, L = g.inv && g.inv.slots ? g.inv.slots : [], it = g.scene && g.camera ? [L[g.inv.hotbar]].find((q) => q && q.rig === 'kite' && q.rs && q.rs.up) : null;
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
    const au = this.game.audio, p = m.pos, me = this.game.player && this.game.player.pos, d = p && me ? Math.hypot(p[0] - me[0], p[1] - me[1], p[2] - me[2]) : 0;
    // (the ceiling of a works is heard on every floor of it; a voice in a machine is read where it comes from)
    if (m.a === 'tannoy' && m.text) { const P = this.plants.get(m.key); if (!P || P.far > 4) return; P.tannoy(); if (this.words) this.words.above(m.text, m.own); noise(au, 'tannoy', 0.8); return; }
    if (d > 30) return; if (m.a === 'mumble') { if (this.words && p) this.words.from(p, m.text, m.secs); this._mutter(au, m, d); return; } if (!au || !au.ensure) return;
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
      // (at a reclamation works: the red button, the hook that lets go, a lever, a shove)
      case 'estop': au._burst(300, 0.08, 0.9 * v, 1.2); au._tone(m.on ? 220 : 96, 0.5, 0.4 * v, 'square', m.on ? 0.3 : 1.8, 0.05); break;
      case 'unhook': au._burst(1900, 0.04, 0.5 * v, 6); au._tone(620, 0.4, 0.2 * v, 'triangle', 0.7, 0.03); au._burst(300, 0.2, 0.5 * v, 0.9, 'lowpass', 0.32); break;
      case 'lever': au._burst(900, 0.05, 0.5 * v, 3); au._tone(130, 0.12, 0.3 * v, 'square', 0.7, 0.06); au._burst(420, 0.1, 0.5 * v, 1.2, 'bandpass', 0.16); break;
      case 'shoved': au._burst(260, 0.14, 0.8 * v, 0.9, 'lowpass'); { const P = this.game.player; if (P && Array.isArray(m.v) && !P.noclip) { P.vel[0] += m.v[0]; P.vel[1] += m.v[1] || 0; P.vel[2] += m.v[2] || 0; P.camKick = (P.camKick || 0) + 0.05; } } break;      // (somebody who works there has pushed you: always at a machine)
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
      case 'strike': au._burst(180, 0.12, 0.8 * v, 1, 'lowpass'); au._tone(240, 0.5, 0.12 * v, 'triangle', 1 + 2.4 * (m.h || 0.5), 0.04); if (m.bell) { au._tone(1568, 1.6, 0.26 * v, 'sine', 0.995, 0.5); au._tone(2349, 0.9, 0.14 * v, 'sine', 0.99, 0.5); au._tone(3951, 0.4, 0.06 * v, 'sine', 0.98, 0.5); } au._burst(420, 0.08, 0.4 * v, 1.4, 'bandpass', 0.6 + Math.sqrt((m.h || 0.5) * 1.42 / 0.86 / 4.9)); break;
      case 'water': for (let i = 0; i < 5; i++) au._burst(900 + Math.random() * 900, 0.16, 0.16 * v, 1.2, 'bandpass', i * 0.13); for (let i = 0; i < 3; i++) au._tone(500 + i * 130, 0.07, 0.06 * v, 'sine', 1.7, 0.1 + i * 0.19); break;
      case 'fire': au._burst(320, 0.9, 0.34 * v, 0.6, 'lowpass'); for (let i = 0; i < 6; i++) au._burst(2400, 0.02, 0.2 * v, 4, 'bandpass', 0.1 + Math.random() * 0.8); break;
      case 'toast': au._burst(1800, 0.03, 0.22 * v, 4); au._tone(180, 0.05, 0.1 * v, 'square', 0.8); au._burst(2600, 0.04, 0.5 * v, 5, 'bandpass', 1.02); au._tone(320, 0.14, 0.2 * v, 'triangle', 2.2, 1.02); break;
      case 'tap': for (let i = 0; i < 3; i++) { au._tone(1250, 0.07, 0.16 * v, 'sine', 0.9, i * 0.16); au._burst(2600, 0.02, 0.16 * v, 5, 'bandpass', i * 0.16); } break;
      case 'pick': au._burst(1500, 0.05, 0.2 * v, 2); au._tone(660, 0.1, 0.06 * v, 'triangle', 1.4, 0.05); break;
      case 'work': this._worksound(m.k, au, v); break;
      // what people are made into, out in the world (sentient/sim/made.py)
      case 'organ': { const r = seeded((m.seed || 1) + 3), n0 = m.n || 0; if (m.count) for (let i = 0; i < m.count; i++) setTimeout(() => { if (this.game) { noise(au, 'voice', 0.9 * v, i % 2 ? 2 : 0); noise(au, 'breathe', 0.4 * v); } }, i * 1350); else { let t = 0; for (let i = 0; i < 6; i++) { const q = (n0 + [0, 3, 5, 2, 7, 0][i] + (r() < 0.3 ? 1 : 0)) % 8; setTimeout(() => { if (this.game) { noise(au, 'voice', 0.85 * v, q); if (i % 2 === 0) noise(au, 'chord', 0.8 * v, q); } }, t); t += 620 + r() * 560; } } break; }
      case 'grip': noise(au, 'clamp', 0.9 * v); noise(au, 'servo', 0.8 * v); setTimeout(() => { if (this.game) noise(au, 'creak', 0.5 * v); }, 500); if (m.who === (this.game.playerId || 'player') && this.game.player) { this.game.player.gripT = m.secs || 2.5; this.game.player.camKick = (this.game.player.camKick || 0) + 0.06; } break;
      case 'quorum': for (let i = 0; i < 5; i++) setTimeout(() => { if (this.game) this._mutter(au, { text: 'x'.repeat(14 + ((i * 7) % 20)) }, d); }, i * 260); noise(au, 'bubble', 0.6 * v); break;
      case 'shake': noise(au, 'servo', 0.6 * v); noise(au, 'creak', 0.2 * v); break;
      // (the shears, the mastiff, the kapellmeister's pipes: a works' own noises)
      case 'pipes': noise(au, 'chord', 1.2 * v * (m.k || 0.7), m.n || 0); noise(au, 'voice', 0.7 * v, m.n || 0); break;
      case 'snip': case 'whet': case 'bark': case 'growl': case 'horn': noise(au, m.a, 1.3 * v * (m.k || 0.7)); break;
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
    else if (a === 'wet' || a === 'squeak') { const q = a === 'squeak' ? 0.5 : 0; A.debris([p[0] + q, p[1] + (q || 0.15), p[2] + q], { n: 7, color: a === 'wet' ? 0x6d4a42 : 0x9aa8a4, size: 0.022, dir: up, push: 0.6, speed: 0.8, life: 0.8 }); if (a === 'wet') A.debris([p[0], p[1] + 0.1, p[2]], { n: 4, color: 0x3a1c18, size: 0.02, dir: up, push: 0.4, speed: 0.6, life: 0.7 }); }
    else if (a === 'saw') { A.sparks([p[0], p[1] + 0.35, p[2]], up, 0xffb060, 16); for (const t of [500, 1000, 1500]) setTimeout(() => { if (this.game) { A.sparks([p[0], p[1] + 0.35, p[2]], [0.4, 0.6, 0.2], 0xffb060, 12); A.debris([p[0], p[1] + 0.3, p[2]], { n: 4, color: 0x1c4650, size: 0.02, dir: up, push: 0.6, speed: 0.9, life: 0.9 }); } }, t); }
    else if (a === 'hook') A.debris([p[0], p[1] + 1.8, p[2]], { n: 3, color: 0x1c4650, size: 0.018, dir: up, push: 0.1, speed: 0.2, life: 1.1 });
    else if (a === 'bale') { A.debris([p[0], p[1] + 0.6, p[2]], { n: 10, color: 0x55301f, size: 0.035, dir: up, push: 0.9, speed: 1.1, life: 1.0, bounce: true }); A.smoke([p[0], p[1] + 0.5, p[2]], { n: 2, size: 0.2, life: 1.0, grow: 1.8, color: 0x4a4038 }); }
    else if (a === 'drawer') { const q = Number.isInteger(p[0]) ? 0.5 : 0; A.smoke([p[0] + q, p[1] + 0.5, p[2] + q], { n: 5, size: 0.16, life: 1.7, grow: 2.2, color: 0xdfeaf0, rise: -0.12 }); }
    else if (a === 'cry') A.smoke([p[0], p[1] - 0.2, p[2]], { n: 3, size: 0.24, life: 1.2, grow: 2.4, color: 0xb8a89a, rise: 0.05 });
    else if (a === 'pour') A.smoke([p[0], p[1] + 0.9, p[2]], { n: 3, size: 0.08, life: 1.3, grow: 2.0, color: 0xf2f2f2, rise: 0.5 });
    else if (a === 'soot') { const q = Number.isInteger(p[0]) ? 0.5 : 0; A.smoke([p[0] + q, p[1] + 0.6, p[2] + q], { n: 5, size: 0.18, life: 1.8, grow: 2.2, color: 0x2a2624, rise: 0.4 }); }
    else if (a === 'thump') { const q = Number.isInteger(p[0]) ? 0.5 : 0; A.smoke([p[0] + q, p[1] + (q ? 1.05 : 0.05), p[2] + q], { n: 2, size: 0.16, life: 0.7, grow: 1.8, color: 0xb8ae9a, rise: 0.12 }); }
    else if (a === 'shear') A.debris([p[0] + 0.4, p[1] + 0.5, p[2] + 0.4], { n: 8, color: 0x93793c, size: 0.028, dir: up, push: 0.9, speed: 1.0, life: 0.9 });
    else if (a === 'shriek') { A.sparks([p[0], p[1] + 0.1, p[2]], up, 0xffa040, 14); A.sparks([p[0], p[1] + 0.7, p[2]], up, 0xffd890, 8); }
    else if (a === 'spot') A.sparks([p[0], p[1] + 0.2, p[2]], up, 0xfff2c0, 14);
    else if (a === 'hammer') { for (const t of [0, 450, 900, 1350]) setTimeout(() => { if (this.game) A.sparks([p[0] + 0.5, p[1] + 0.5, p[2] + 0.5], up, 0xdff4ff, 7); }, t); }
    else if (a === 'puff') A.smoke(p, { n: 2, size: 0.16, life: 2.2, grow: 2.6, color: 0xcfc9c0, rise: 0.35 });
    else if (a === 'snap2') { A.debris([p[0], p[1] + 0.1, p[2]], { n: 9, color: 0x5a4a34, size: 0.03, dir: up, push: 1.0, speed: 1.4, life: 0.9 }); A.sparks([p[0], p[1] + 0.2, p[2]], up, 0xffd070, 6); }
    else if (a === 'coin') A.sparks([p[0], p[1] + 1.0, p[2]], up, 0xffe08a, 4);
    else if (a === 'snip') A.debris(p, { n: 5, color: [0x8a4a3a, 0x3a3436, 0xc8b48a][Math.floor(Math.random() * 3)], size: 0.02, dir: up, push: 0.5, speed: 0.6, life: 1.1 });
    else if (a === 'whet') { for (const t of [0, 420, 840]) setTimeout(() => { if (this.game) A.sparks(p, up, 0xffd890, 6); }, t); }
    else if (a === 'horn' || a === 'pipes') A.smoke([p[0], p[1] + 0.5, p[2]], { n: a === 'horn' ? 3 : 1, size: 0.12, life: 1.5, grow: 2.2, color: 0xd8d4cc, rise: 0.5 });
    else if (a === 'bark') A.debris(p, { n: 3, color: 0x2a2c30, size: 0.02, dir: up, push: 0.8, speed: 1.2, life: 0.6 });
    else if (a === 'bite') A.debris([p[0], p[1] + 0.2, p[2]], { n: 5, color: 0x6a1a16, size: 0.022, dir: up, push: 0.6, speed: 0.8, life: 0.7 });
    else if (m.k && String(m.k).startsWith('head_')) {
      if (this.fixtures) this.fixtures.work(p);
      if (a === 'strike') { const e = this.game.entities && this.game.entities.map.get(m.id); if (e && e.model) e.model.up = { t: 0, h: Math.min(1.42, (m.h || 0.5) / 0.86 * 1.42) }; if (m.bell) setTimeout(() => { if (this.game) A.sparks([p[0], p[1] + 1.9, p[2]], up, 0xffe08a, 16); }, 500); }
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
  // the yard machines at their work (sentient/androids/errand.py).  True: it was one of theirs
  _smallsound(m, au, v) {
    const T = (...a) => au._tone(...a), N = (...a) => au._burst(...a), R = Math.random;
    switch (m.a) {
      // a light, out of one hand and into the dark
      case 'glint': N(2600, 0.09, 0.3 * v, 1.2); N(320, 0.4, 0.2 * v, 0.8, 'lowpass', 0.08); T(1760, 0.6, 0.03 * v, 'sine', 1.0, 0.1); break;
      // palms, and then the blade
      case 'squeak': for (let i = 0; i < 3; i++) N(520 + R() * 160, 0.05, 0.3 * v, 1.4, 'bandpass', i * 0.12); for (let i = 0; i < 4; i++) T(940 + (i % 2) * 220, 0.3, 0.035 * v, 'triangle', i % 2 ? 0.7 : 1.35, 0.5 + i * 0.62); break;
      // teeth on stone, and what comes up going down
      case 'wet': for (let i = 0; i < 5; i++) N(2500 + R() * 500, 0.06, 0.16 * v, 3, 'bandpass', i * 0.19); for (let i = 0; i < 3; i++) { N(420 + R() * 200, 0.26, 0.24 * v, 1, 'bandpass', 0.1 + i * 0.3); T(120, 0.2, 0.1 * v, 'sine', 0.55, 0.2 + i * 0.3); } break;
      case 'pour': for (let i = 0; i < 6; i++) T(170 + i * 16, 0.16, 0.1 * v, 'sine', 0.7, 0.1 + i * 0.2); N(4200, 1.3, 0.05 * v, 0.7, 'highpass', 0.1); break;
      // swallowed: and the tube takes it
      case 'post': N(700, 0.06, 0.5 * v, 2); N(1500, 0.6, 0.18 * v, 0.7, 'bandpass', 0.08); N(320, 0.09, 0.4 * v, 1.2, 'lowpass', 0.66); break;
      // the drum comes round, a face at a time; and it clears somebody's throat
      case 'face': for (let i = 0; i < 6; i++) N(1900 - i * 90, 0.02, 0.34 * v, 5, 'bandpass', i * 0.09); T(150, 0.7, 0.05 * v, 'sawtooth', 0.92, 0.7); T(226, 0.6, 0.03 * v, 'sawtooth', 1.05, 0.74); N(900, 0.5, 0.06 * v, 1, 'bandpass', 0.72); break;
      case 'snatch': for (let i = 0; i < 9; i++) N(1500 + i * 60, 0.014, 0.24 * v, 5, 'bandpass', i * 0.022); N(420, 0.08, 0.5 * v, 1.4, 'bandpass', 0.24); N(900, 0.03, 0.4 * v, 2, 'bandpass', 0.5); break;
      case 'bale': T(48, 1.2, 0.3 * v, 'sawtooth', 0.8); for (let i = 0; i < 7; i++) N(700 + R() * 1400, 0.07, 0.3 * v, 2, 'bandpass', 0.15 + i * 0.12); N(180, 0.2, 0.8 * v, 0.9, 'lowpass', 1.15); break;
      case 'spot': N(1300, 0.03, 0.5 * v, 4); for (let i = 0; i < 3; i++) { T(330, 0.26, 0.09 * v, 'sawtooth', 1, 0.1 + i * 0.42); T(311, 0.26, 0.09 * v, 'sawtooth', 1, 0.1 + i * 0.42); } break;
      // it breathes in, for some time; and then
      case 'cry': N(620, 0.95, 0.22 * v, 0.7); [174.6, 207.7, 261.6].forEach((f, i) => { T(f, 1.3, 0.1 * v, 'sawtooth', 0.97, 0.95 + i * 0.03); T(f * 1.006, 1.3, 0.05 * v, 'square', 0.97, 0.97); }); N(1100, 1.1, 0.08 * v, 0.8, 'bandpass', 0.95); break;
      // eight ribs, one after another
      case 'lid2': for (let i = 0; i < 8; i++) { N(1250 - i * 40, 0.025, 0.4 * v, 5, 'bandpass', i * 0.11); T(300 - i * 9, 0.06, 0.05 * v, 'triangle', 0.8, i * 0.11); } N(150, 0.4, 0.5 * v, 0.8, 'lowpass', 0.9); break;
      case 'thump': N(105, 0.22, 1.0 * v, 0.9, 'lowpass'); T(58, 0.26, 0.4 * v, 'sine', 0.6); N(900, 0.03, 0.24 * v, 2); N(1500, 0.1, 0.08 * v, 1, 'bandpass', 0.05); break;
      // the torch
      case 'hammer': for (let i = 0; i < 16; i++) N(3600 + R() * 1600, 0.05, 0.16 * v, 2, 'bandpass', i * 0.13 + R() * 0.05); T(100, 2.0, 0.05 * v, 'sawtooth', 1.0); break;
      case 'rung': N(1500, 0.035, 0.36 * v, 4); T(470, 0.09, 0.06 * v, 'triangle', 0.9); break;
      case 'bite': N(2600, 0.05, 0.5 * v, 4); N(460, 0.14, 0.5 * v, 1.2, 'bandpass', 0.03); for (let i = 0; i < 3; i++) N(1200, 0.04, 0.2 * v, 3, 'bandpass', 0.12 + i * 0.06); T(110, 0.4, 0.1 * v, 'sine', 0.5, 0.2); break;
      case 'shear': for (let i = 0; i < 2; i++) { N(3600, 0.1, 0.2 * v, 2.4, 'bandpass', i * 0.22); N(640, 0.04, 0.36 * v, 2, 'bandpass', 0.08 + i * 0.22); } break;
      case 'unfurl': T(78, 0.7, 0.07 * v, 'sawtooth', 1.6); for (let i = 0; i < 7; i++) N(1100, 0.02, 0.2 * v, 5, 'bandpass', i * 0.07); N(380, 0.16, 0.6 * v, 0.8, 'lowpass', 0.55); break;
      // a drawer, on runners; the cold comes out of it
      case 'drawer': N(210, 0.6, 0.34 * v, 0.9, 'lowpass'); for (let i = 0; i < 6; i++) N(1700, 0.014, 0.12 * v, 4, 'bandpass', i * 0.08); N(260, 0.09, 0.6 * v, 1.2, 'lowpass', 0.58); N(5200, 0.7, 0.03 * v, 0.6, 'highpass', 0.5); break;
      case 'shriek': for (const [f, t] of [[1180, 0], [1236, 0.02], [905, 0.5]]) T(f, 0.6, 0.06 * v, 'sawtooth', 0.8, t); for (let i = 0; i < 9; i++) N(2700 + R() * 1200, 0.03, 0.26 * v, 6, 'bandpass', 0.05 + i * 0.1); T(74, 0.9, 0.12 * v, 'sawtooth', 1.1); break;
      case 'soot': for (let i = 0; i < 7; i++) N(2500 + R() * 700, 0.14, 0.16 * v, 1.2, 'bandpass', i * 0.24); N(260, 0.7, 0.24 * v, 0.8, 'lowpass', 1.3); break;
      // into the palm; and it closes
      case 'coin': T(2093, 0.3, 0.08 * v, 'sine', 1.0); N(3400, 0.03, 0.2 * v, 6); for (let i = 0; i < 4; i++) N(1500, 0.02, 0.24 * v, 5, 'bandpass', 0.3 + i * 0.06); break;
      // two notes, that want answering
      case 'tone': T(247, 0.5, 0.12 * v, 'sine', 1.0); T(370, 0.5, 0.05 * v, 'sine', 1.0); T(233, 0.9, 0.12 * v, 'sine', 0.99, 0.55); break;
      case 'saw': T(180, 0.5, 0.07 * v, 'sawtooth', 2.4); T(430, 1.7, 0.06 * v, 'sawtooth', 0.86, 0.5); for (let i = 0; i < 9; i++) N(3000 + R() * 900, 0.16, 0.2 * v, 1.6, 'bandpass', 0.55 + i * 0.17); T(380, 0.7, 0.05 * v, 'sawtooth', 0.3, 2.2); break;
      case 'hook': for (let i = 0; i < 5; i++) N(3200 + R() * 1300, 0.025, 0.22 * v, 8, 'bandpass', i * 0.07); N(520, 0.07, 0.4 * v, 1.6, 'bandpass', 0.34); T(196, 0.12, 0.05 * v, 'triangle', 0.8, 0.34); break;
      case 'choir': this._choir(m, v); break;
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
  // Nine hymns, on thirteen throats.  Four parts, slow; each voice a little out from the next, as people are; and all of them stop for breath at
  // the same time, because there is only the one lung
  _choir(m, v) {
    const au = this.game.audio, r = seeded(5209 + (m.tune || 0) * 977), root = 98 * 2 ** (Math.floor(r() * 6) / 12), S = r() < 0.75 ? [0, 2, 3, 5, 7, 8, 10] : [0, 1, 3, 5, 7, 8, 10], beat = 0.82 + r() * 0.24, vol = 0.03 * v, at = (d) => { const o = Math.floor(d / 7); return root * 2 ** (o + S[((d % 7) + 7) % 7] / 12); };
    const walk = [0, 3, 4, 0, 5, 3, 4, 0].map((d) => (r() < 0.2 ? (d + 2) % 7 : d)); let t = 0.1, top = 11 + Math.floor(r() * 3);
    for (let p = 0; p < 4; p++) {
      N2(520, 0.6, 0.1 * v, t); t += 0.55;
      for (let k = 0; k < 4; k++) {
        const c = walk[(p * 4 + k) % 8], long = k === 3 ? 1.9 : 1, d = beat * long; top += [-1, 0, 1, 1, -2][Math.floor(r() * 5)]; top = Math.max(9, Math.min(15, top)); const near = [c + 7, c + 9, c + 11, c + 14].reduce((a, b) => (Math.abs(b - top) < Math.abs(a - top) ? b : a));
        [[c, 1.3], [c + 4, 0.8], [c + 9, 0.75], [near, 1.1]].forEach(([n, g], i) => { const f = at(n); for (const q of [-0.0032, 0.0041]) au._tone(f * (1 + q * (1 + i * 0.3)), d * 1.04, vol * g * 0.8, 'triangle', 0.996, t + Math.random() * 0.03); au._tone(f * 1.002, d * 1.0, vol * g * 0.16, 'sawtooth', 0.994, t + 0.02); }); t += d;
      }
    }
    // (one of them goes on for a moment after the others)
    au._tone(at(9), 1.6, vol * 0.7, 'triangle', 0.97, t - 0.1); function N2(f, d, g, w) { au._burst(f, d, g, 0.7, 'bandpass', w); }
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
  // somebody in a machine, through all that is round them: the length of what they say, low, with no edges to it
  _mutter(au, m, d) {
    if (!au || !au.ensure || !m.text || d > 18 || !au.ensure()) return; const v = 0.5 / (1 + d * 0.3), n = Math.min(14, Math.ceil(m.text.length / 5)), f = 150 + (m.text.length * 37) % 130;
    for (let i = 0; i < n; i++) { const t = i * 0.17 + Math.random() * 0.05; au._tone(f * (0.86 + Math.random() * 0.34), 0.15, 0.16 * v, 'triangle', 0.9, t); au._burst(620 + Math.random() * 420, 0.1, 0.2 * v, 2.4, 'bandpass', t); }
  }
  // the cradle at work: a star at the tip, a spray of sparks every so often, for as long as it takes
  _weld(dt) { const w = this.weld; if (!w) return; w.t -= dt; w.n -= dt; if (w.n <= 0) { w.n = 0.13 + Math.random() * 0.12; const q = [w.p[0] + 0.1, w.p[1] + 0.5, w.p[2] - 0.05]; this.game.arsenal.sparks(q, [(Math.random() - 0.5) * 0.8, 0.5, (Math.random() - 0.5) * 0.8], 0xfff0c8, 5); } if (w.t <= 0) this.weld = null; }
  dispose() { setSeen(null); if (this.words) this.words.dispose(); this.words = null; if (this.fixtures) this.fixtures.dispose(); this.fixtures = null; this.game = null; this.boards.clear(); }
}
