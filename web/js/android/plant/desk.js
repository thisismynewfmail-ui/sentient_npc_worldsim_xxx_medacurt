// The master desk of a great works: the room that hangs over the Well, the chair, and a pane of glass one can reach every machine in the house through
// (sentient/androids/plant/control.py is the other half of it).
//
// What is in the middle is no picture of the works, it is the works: the lens is there, now, and whoever it looks at may look back.  Round it, on the left, the
// house with its four floors open and everybody in it a spark; on the right whatever one has put one's hand on; below, the paper it writes everything down on, what the
// desk itself has to say, and the tube one speaks into.
//
//   DeskWindow(game, m)   m: {a: "open", ...}      .refresh(m)  {a: "live" | "who" | "open"}      .dispose()
//      pages      house (every machine, by floor)  machine  window (who goes where)  making (shares, belts, what has come of it)  them  us  book
//      keys       Tab the next page   1-4 a floor, 0 all of them   arrows the next lens, or the next machine   Space stop, go   H by hand   G the next step   F whoever is in it
//                 E out of their eyes   T the tube   Q W E R T Y at the window: what is to become of them
import { h, clear, clamp, fmtMoney } from '../../util.js';
import { icon } from '../../icons.js';
import { later } from '../icons.js';
import { figure } from '../works.js';
import { uiConfirm } from '../../dialog.js';
import { play } from './sound.js';
import { DeskEye } from './desk_eye.js';
import { DeskPlan, WHO } from './desk_plan.js';
import { skin, Lids } from './desk_skin.js';
import { words, CALLS } from './desk_words.js';
import { BEATS_OF } from './windows.js';

const KIND = { b: 'Basic', f: 'Fembot', n: 'Nandroid', l: 'Labor', t: 'Tracked', o: 'Yard frame' }, FATES = [['ru', 'To pieces', 'Q'], ['care', 'With care', 'W'], ['x', 'The box', 'E'], ['rc', 'The Well', 'R'], ['rl', 'Rolled flat', 'T'], ['free', 'Let go', 'Y']], FATE = Object.fromEntries(FATES.map((q) => [q[0], q[1]]));
const PAGES = [['house', 'House'], ['machine', 'Machine'], ['window', 'Window'], ['making', 'Making'], ['them', 'Them'], ['us', 'Us'], ['book', 'Book']], ORDER = 'ABCDEF', pct = (v) => Math.round(v * 100) + ' %', plain = (w) => String(w || '').replace(/_/g, ' ');
const COUNT = { in: 'came in', ended: 'ended', freed: 'let go', made: 'put together', cubes: 'boxed', ingots: 'bars poured', shipped: 'on the wagons', wagons: 'wagons sent', to_ru: 'sent to pieces', to_care: 'taken apart with care', to_x: 'sent to the box', to_rc: 'sent to the Well', to_rl: 'sent to be rolled', to_free: 'let go at the glass' };

export class DeskWindow {
  constructor(game, m) {
    this.game = game; this.kind = 'desk'; this.m = m; this.key = m.key; this.live = null; this.page = 'house'; this.sel = null; this.unit = null; this.who = null; this.man = null; this.floor = null; this.way = null; this.t = 0; this.lines = []; this.said = []; this.voice = null; this.idle = 16; this.S = new Map(m.st.map((s) => [s.id, s])); this.sig = '';
    // (where there are five of a kind each has its number, from the roof down)
    const by = {}; for (const s of [...m.st].sort((a, b) => b.h - a.h || a.x - b.x || a.z - b.z)) (by[s.k] = by[s.k] || []).push(s); for (const k in by) if (by[k].length > 1) by[k].forEach((s, i) => { s.label += ' ' + (i + 1); }); this.upd = null; this.filter = 'all'; this.ended = false;
    this.view = () => (game.androids ? game.androids.plants.get(this.key) : null); this.eye = new DeskEye(game, this.view, m); this.eye.onmove = () => { this.lids.blink(); this.snd('shutterclick', 0.5); };
    this._dom(); this.plan = new DeskPlan(this.planC, m, this.view); this.lids = new Lids(this.lidC); this.lids.open(); this.lidC.style.opacity = 1; this.eye.set({ k: 'cam', id: Math.max(0, m.cams.findIndex((c) => /Chandelier|Helix/.test(c[0]))) });
    this.onkey = (e) => this._key(e); this.onsize = () => { clearTimeout(this.rs); this.rs = setTimeout(() => this.layout(), 60); }; window.addEventListener('keydown', this.onkey, true); window.addEventListener('resize', this.onsize); document.body.classList.add('desk-on'); game.admin.eye = this; const pv = this.view(); if (pv) pv.lens = 0.3; requestAnimationFrame(() => this.layout());
    this.tabs(); this.render(); this.say('hello'); this.snd('startall', 0.35); this.snd('teletype', 0.5);
  }
  dispose() { this.over = true; window.removeEventListener('keydown', this.onkey, true); window.removeEventListener('resize', this.onsize); document.body.classList.remove('desk-on'); if (this.game.admin && this.game.admin.eye === this) this.game.admin.eye = null; const pv = this.view(); if (pv) pv.lens = 1; this.eye.free_(); if (!this.ended) this.game.link.send({ t: 'plant_close' }); this.snd('lever', 0.5); }
  snd(n, v = 0.6, d) { play(this.game.audio, n, v, d); }
  op(op, id, arg, say, v) { this.game.link.send({ t: 'plant_op', key: this.key, op: 'd_' + op, id: id ?? '', arg }); this.snd(op === 'power' ? 'lever' : op === 'go' ? 'clamp' : 'pop', op === 'power' ? 1 : 0.45); if (say) this.say(say, v); }

  // ================================================================ what it is made of
  _dom() {
    const K = (t, fn, o = {}) => this.k(t, fn, o); this.skinC = h('canvas', { class: 'dk-skin' }); this.lidC = h('canvas', { class: 'dk-lids' }); this.planC = h('canvas', { class: 'dk-planc' });
    this.camName = h('b', {}); this.camSub = h('span', {}); this.camT = h('span', { class: 'dk-rec' }); this.cross = h('div', { class: 'dk-cross' }); this.pulse = h('canvas', { class: 'dk-pulse', width: 220, height: 40 });
    this.hole = h('div', { class: 'dk-hole' }, h('div', { class: 'dk-scan' }), h('div', { class: 'dk-retina' }), h('div', { class: 'dk-snow' }, 'NO PICTURE'), this.cross, h('div', { class: 'dk-cap tl' }, this.camName, this.camSub), h('div', { class: 'dk-cap tr' }, this.camT), h('div', { class: 'dk-cap bl' }, this.pulse, this.thought = h('i', {})),
      h('div', { class: 'dk-cap br' }, K('◄', () => this.cam(-1), { title: 'The lens before' }), K('►', () => this.cam(1), { title: 'The next lens' }), this.eyeB = K('Out of their eyes', () => this.eyes(), { cls: 'wide' })), this.lidC);
    this.hole.addEventListener('pointerdown', (e) => { if (e.target.closest('button')) return; this.drag = [e.clientX, e.clientY, 0]; this.hole.setPointerCapture(e.pointerId); }); this.hole.addEventListener('pointermove', (e) => { const d = this.drag; if (d) { const x = e.clientX - d[0], y = e.clientY - d[1]; d[2] += Math.abs(x) + Math.abs(y); d[0] = e.clientX; d[1] = e.clientY; if (d[2] > 4) this.eye.drag(x, y); } else this.over_ = [e.clientX, e.clientY]; }); this.hole.addEventListener('pointerup', (e) => { const d = this.drag; this.drag = null; if (d && d[2] <= 4) this.take(this.eye.at(e.clientX, e.clientY)); }); this.hole.addEventListener('pointerleave', () => { this.over_ = null; }); this.hole.addEventListener('wheel', (e) => { e.preventDefault(); this.eye.wheel(e.deltaY); }, { passive: false }); this.hole.addEventListener('contextmenu', (e) => e.preventDefault());
    // the top of it
    this.lever = h('button', { class: 'dk-lever', title: 'Everything, on or off', onclick: () => this.power() }, h('i', {}), h('span', {})); this.nums = h('div', { class: 'dk-nums' }); this.alarm = h('button', { class: 'dk-alarm', onclick: () => this.trouble() }); this.top = h('div', { class: 'dk-pane dk-top' }, this.lever, h('div', { class: 'dk-title' }, h('b', {}, this.m.name), this.state = h('span', {})), this.nums, this.alarm, this.k('Get up', () => this.shut(), { cls: 'wide', title: 'Esc' }));
    // the house
    this.floorB = h('div', { class: 'dk-floors' }); this.planE = h('div', { class: 'dk-pane dk-plan' }, this.floorB, this.planC); const at = (e) => { const r = this.planC.getBoundingClientRect(); return this.plan.pick(e.clientX - r.left, e.clientY - r.top); };
    this.planC.addEventListener('pointermove', (e) => { this.plan.hover = at(e); this.planC.style.cursor = this.plan.hover ? 'pointer' : 'default'; }); this.planC.addEventListener('pointerleave', () => { this.plan.hover = null; }); this.planC.addEventListener('click', (e) => { const q = at(e); if (q && q.floor !== undefined) this.setFloor(this.plan.floors[q.floor]); else if (q) this.take(q); else if (this.floor !== null) this.setFloor(null); });
    // the page
    this.tabE = h('div', { class: 'dk-tabs' }); this.body = h('div', { class: 'dk-body' }); this.side = h('div', { class: 'dk-pane dk-side' }, this.tabE, this.body);
    // the paper, the voice, the tube
    this.paper = h('div', { class: 'dk-paper' }); this.voiceE = h('div', { class: 'dk-voice' }, h('span', {})); this.tube = h('input', { type: 'text', maxlength: 160, placeholder: 'Speak into the tube: the whole house hears it', class: 'dk-tube' }); this.tube.addEventListener('keydown', (e) => { e.stopPropagation(); if (e.key === 'Enter') this.speak(); if (e.key === 'Escape') this.tube.blur(); });
    this.bot = h('div', { class: 'dk-pane dk-bot' }, h('div', { class: 'dk-roll' }, this.paper), h('div', { class: 'dk-talk' }, this.voiceE, h('div', { class: 'dk-tuberow' }, h('i', { class: 'dk-mouth' }), this.tube, this.k('Say it', () => this.speak(), { cls: 'wide' }), this.k('…', () => { this.tube.value = CALLS[Math.floor(Math.random() * CALLS.length)]; this.tube.focus(); }, { title: 'What is usually said' }))));
    this.spL = h('canvas', { class: 'dk-spine' }); this.spR = h('canvas', { class: 'dk-spine' }); this.el = h('div', { class: 'dk' }, this.hole, this.skinC, this.spL, this.spR, this.top, this.planE, this.side, this.bot); this.floors();
  }
  // a key; a slider; a dial
  k(t, fn, o = {}) { const b = h('button', { class: 'dk-key' + (o.cls ? ' ' + o.cls : '') + (o.on ? ' on' : ''), title: o.title || null, disabled: o.off || null, onclick: (e) => { e.currentTarget.blur(); this.snd('clonk', 0.3); fn(e); } }, o.icon ? icon(o.icon) : null, h('span', {}, t)); return b; }
  fader(v, lo, hi, fn, o = {}) {
    const knob = h('i', {}), fill = h('u', {}), val = h('span', {}), tr = h('div', { class: 'dk-track' }, fill, knob), el = h('div', { class: 'dk-fader' }, h('label', {}, o.label || ''), tr, val), show = (x) => { const k = clamp((x - lo) / (hi - lo)); knob.style.left = k * 100 + '%'; fill.style.width = k * 100 + '%'; val.textContent = o.fmt ? o.fmt(x) : Math.round(x); }; let cur = v, on = false, sent = v, tm = null, held = -1e9;
    const at = (e) => { const r = tr.getBoundingClientRect(); let x = lo + clamp((e.clientX - r.left) / r.width) * (hi - lo); if (o.snap !== undefined && Math.abs(x - o.snap) < (hi - lo) * 0.03) x = o.snap; cur = o.step ? Math.round(x / o.step) * o.step : x; show(cur); clearTimeout(tm); tm = setTimeout(send, 140); }, send = () => { held = performance.now(); if (Math.abs(cur - sent) < 1e-6) return; sent = cur; fn(cur); };
    tr.addEventListener('pointerdown', (e) => { on = true; tr.setPointerCapture(e.pointerId); at(e); }); tr.addEventListener('pointermove', (e) => { if (on) at(e); }); tr.addEventListener('pointerup', () => { on = false; clearTimeout(tm); send(); this.snd('ratchet', 0.25); }); tr.addEventListener('dblclick', () => { if (o.snap !== undefined) { cur = o.snap; show(cur); send(); } }); tr.addEventListener('wheel', (e) => { e.preventDefault(); cur = clamp(cur - Math.sign(e.deltaY) * (o.step || (hi - lo) / 40), lo, hi); show(cur); clearTimeout(tm); tm = setTimeout(send, 200); }, { passive: false });
    show(v); el.set = (x) => { if (!on && performance.now() - held > 1300 && Math.abs(x - cur) > 1e-6) { cur = sent = x; show(x); } }; return el;
  }

  // where everything is, and the iron round it
  layout() {
    if (this.over) return; const W = window.innerWidth, H = window.innerHeight, g = 12, top = 54, bot = clamp(H * 0.17, 104, 168), L = clamp(W * 0.245, 268, 470), R = clamp(W * 0.265, 312, 470), sp = 46, box = (e, x, y, w, q) => { Object.assign(e.style, { left: x + 'px', top: y + 'px', width: w + 'px', height: q + 'px' }); return { x, y, w, h: q }; };
    const y = g + top + 14, hh = H - y - bot - g * 2 - 18, P = [{ ...box(this.top, g, g, W - g * 2, top), k: 'keys' }, { ...box(this.planE, g, y, L, hh), k: 'glass' }, { ...box(this.hole, g + L + sp, y + 8, W - L - R - g * 2 - sp * 2, hh - 16), k: 'eye' }, { ...box(this.side, W - g - R, y, R, hh), k: 'glass' }, { ...box(this.bot, g, H - g - bot - 6, W - g * 2, bot), k: 'keys' }];
    const q = skin(this.skinC, W, H, P); this.eye.hole(P[2].x, P[2].y, P[2].w, P[2].h); q.spines.forEach((s, i) => { const c = i ? this.spR : this.spL; c.width = Math.round(s.w); c.height = Math.round(s.h); Object.assign(c.style, { left: s.x + 'px', top: s.y + 'px' }); c.sp = s; });
  }

  // ================================================================ every frame (admin.js: eye)
  // (by the clock, and not by the frame: where frames are few and far between it still writes as fast as it writes)
  frame(cam, dt) {
    if (this.over) return false; this.eye.frame(cam, dt); dt = this.eye.dt; this.t += dt; this.lids.draw(dt); const T = this.t;
    // (the picture has lost whoever it was of)
    if (this.eye.lost > 2.2 && this.eye.m && this.eye.m.k !== 'cam') { this.say('lost'); this.eye.lost = 0; this.eye.set({ k: 'cam', id: 0 }); }
    this.pt = (this.pt || 0) - dt; if (this.pt <= 0) { this.pt = 0.05; this.plan.draw(0.05, { live: this.live, sel: this.sel, unit: this.unit, staff: this.man, floor: this.floor, way: this.way, eye: [this.eye.e.toArray(), this.eye.g.toArray()] }); this.spines(); this.caps(); }
    // it writes what has happened, and it talks
    const v = this.voice; if (v) { v.t += dt; const n = Math.min(v.s.length, Math.floor(v.t * 34)); if (n !== v.n) { v.n = n; this.voiceE.firstChild.textContent = v.s.slice(0, n); if (n % 3 === 0 && v.s[n - 1] !== ' ') this.snd('iris', 0.05); } if (v.t > v.s.length / 34 + 0.2) this.voice = null; } else if (this.said.length) { this.voice = { s: this.said.shift(), t: 0, n: -1 }; } else if ((this.idle -= dt) <= 0) { this.idle = 26 + Math.random() * 30; this.say('idle'); }
    const w = this.lines[0]; if (w) { w.t += dt; const n = Math.min(w.s.length, Math.floor(w.t * (this.lines.length > 4 ? 190 : 70))); w.e.textContent = w.s.slice(0, n); if (n >= w.s.length) this.lines.shift(); }
    void T; return true;
  }
  say(key, v) { const s = words(key, v); if (!s) return; if (key !== 'idle') this.idle = 22 + Math.random() * 24; this.said = this.said.slice(-1); this.said.push(s); }
  // steam up one back, the street coming in up the other
  spines() {
    const L = this.live, go = L && L.run ? 1 : 0, a = [L ? L.steam ?? 1 : 0, L ? clamp((L.rate ?? 1) / 2.5) * go : 0]; [this.spL, this.spR].forEach((c, i) => { const s = c.sp; if (!s) return; const x = c.getContext('2d'); x.clearRect(0, 0, c.width, c.height); const n = s.n, k = a[i] * n; for (let j = 0; j < n; j++) { const up = n - 1 - j, on = up < k - 0.5 ? 1 : up < k + 0.5 ? 0.5 + 0.5 * Math.sin(this.t * 7) : 0; if (on <= 0) continue; const w = 0.65 + 0.35 * Math.sin(this.t * 3 - up * 0.5); x.fillStyle = i ? `rgba(120,255,190,${0.5 * on * w})` : `rgba(255,${a[0] < 0.4 ? 60 : 160},50,${0.62 * on * w})`; x.fillRect(3, Math.round(j * s.step) + 3, c.width - 6, 9); } });
    this.spL.title = 'Steam: ' + pct(a[0]); this.spR.title = 'How fast they come: ' + (L ? (L.rate ?? 1).toFixed(1) : '') + ' times';
  }
  // what is written on the picture
  caps() {
    const m = this.eye.m || {}, T = m.k === 'unit' || m.k === 'eyes' ? this.eye.token(m.id) : null, name = this.eye.name; this.camName.textContent = (m.k === 'eyes' ? name + ', from inside' : name || 'No picture').toUpperCase(); this.camSub.textContent = m.k === 'cam' ? 'lens ' + (m.id + 1) + ' of ' + this.m.cams.length : m.k === 'st' ? this.doing(m.id) : T ? this.where(T.at) : m.k === 'staff' ? this.duty(m.id) : ''; const s = Math.floor(this.t); this.camT.textContent = (s % 2 ? '● ' : '○ ') + String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0'); this.hole.classList.toggle('eyes', m.k === 'eyes'); this.hole.classList.toggle('lost', this.eye.lost > 0.5);
    this.eyeB.style.display = this.unit && this.eye.token(this.unit) ? '' : 'none'; this.eyeB.classList.toggle('on', m.k === 'eyes'); const u = this.unit && this.live ? this.live.units.find((q) => q[0] === this.unit) : null;
    // a heart, if there is one to look at: it goes as they do
    const c = this.pulse, x = c.getContext('2d'), nerve = this.who && this.who.nerve !== undefined ? this.who.nerve : 0.5, on = u ? 1 : 0; c.style.display = on ? '' : 'none'; if (on) { this.beat = (this.beat || 0) + 0.05 * (1.1 + (1 - nerve) * 1.3); const b = this.beat % 1, y = (q) => { const d = (q % 1); return d < 0.06 ? -6 * d / 0.06 : d < 0.12 ? -6 + 30 * (d - 0.06) / 0.06 : d < 0.18 ? 24 - 40 * (d - 0.12) / 0.06 : d < 0.26 ? -16 + 16 * (d - 0.18) / 0.08 : d > 0.4 && d < 0.55 ? 5 * Math.sin((d - 0.4) / 0.15 * 3.14) : 0; }; x.clearRect(0, 0, c.width, c.height); x.strokeStyle = m.k === 'eyes' ? '#ff6a4a' : '#8dffb0'; x.lineWidth = 1.6; x.beginPath(); for (let i = 0; i <= 110; i++) { const q = i / 40 + b; const yy = 24 - y(q) * 0.72; if (i) x.lineTo(i * 2, yy); else x.moveTo(0, yy); } x.stroke(); if (b < (this.lb ?? 0) && m.k === 'eyes') this.snd('heart', 0.35); this.lb = b; } this.thought.textContent = on && this.who && this.who.id === this.unit && this.who.thinks ? '\u201c' + String(this.who.thinks).slice(0, 120) + '\u201d' : '';
    // under the pointer: a ring round what one would take hold of
    const q = this.over_ && !this.drag ? this.eye.at(...this.over_) : null; if (q && this.over_) { const r = this.hole.getBoundingClientRect(); Object.assign(this.cross.style, { display: '', left: this.over_[0] - r.left + 'px', top: this.over_[1] - r.top + 'px' }); this.cross.textContent = q.st ? this.S.get(q.st).label : q.unit ? (this.uname(q.unit) || '') : this.sname(q.staff); } else this.cross.style.display = 'none';
  }
  uname(id) { const u = this.live && this.live.units.find((q) => q[0] === id), T = this.eye.token(id); return u ? u[1] : T && T.d.nm; }
  sname(id) { const s = this.live && this.live.staff.find((q) => q[0] === id); return s ? s[1] : ''; }
  where(at) { if (!at) return ''; if (at[0] === 's') { const s = this.S.get(at[1]); return s ? 'in ' + s.label : ''; } if (at[0] === 'e') { const e = this.m.ed.find((q) => q.id === at[1]), s = e && this.S.get(e.b); return s ? 'on the way to ' + s.label : 'on the line'; } return ''; }
  place(id) { const s = this.S.get(id); if (s) return s.label; const e = this.m.ed.find((q) => q.id === id), b = e && this.S.get(e.b); return b ? '\u2192 ' + b.label : '\u2014'; }
  duty(id) { const s = this.live && this.live.staff.find((q) => q[0] === id); return s ? (this.m.beats[s[2]] || plain(s[2])) + (s[6] ? ': ' + s[6] : '') : ''; }
  doing(id) { const q = this.live && this.live.st[id], s = this.S.get(id); if (!q || !s) return ''; if (q[7]) return 'broken'; if (!q[0]) return 'stopped'; if (q[6]) return q[10] ? 'waiting for you: ' + this.beatOf(s.k, q[10]) : 'by hand'; if (q[1]) return q[10] ? this.beatOf(s.k, q[10]) : 'busy'; return q[2] ? 'has somebody ready' : 'waiting'; }
  beatOf(k, w) { return (BEATS_OF[k] || {})[w] || plain(w); }

  // ================================================================ what the hands do
  take(q) { if (!q) return; if (q.st) this.machine(q.st); else if (q.unit) this.person(q.unit); else if (q.staff) this.staffer(q.staff); }
  machine(id, look = true) { this.sel = id; this.way = null; const s = this.S.get(id); if (look) this.eye.set({ k: 'st', id }); this.go('machine'); if (s) this.say('st', { M: s.label, D: s.words }); }
  person(id, look = true) { this.unit = id; this.who = null; this.op('look', '', id); if (look) this.eye.set({ k: 'unit', id }); this.go('them'); const n = this.uname(id); if (n) this.say('who', { W: n }); }
  staffer(id) { this.man = id; this.eye.set({ k: 'staff', id }); this.go('us'); }
  eyes() { if (!this.unit) return; if (this.eye.m && this.eye.m.k === 'eyes') { this.eye.set({ k: 'unit', id: this.unit }); return; } const T = this.eye.token(this.unit); if (!T || !T.obj || !this.eye.head(T) && !this.eye.box(T)) { this.say('lost'); return; } this.eye.set({ k: 'eyes', id: this.unit }); this.say('eyes', { W: this.uname(this.unit) || '' }); }
  cam(d) { const n = this.m.cams.length, i = this.eye.m && this.eye.m.k === 'cam' ? this.eye.m.id : 0; this.eye.set({ k: 'cam', id: (i + d + n) % n }); }
  next(d) { const s = this.S.get(this.sel), L = this.m.st.filter((q) => !s || q.f === s.f).sort((a, b) => a.x - b.x || a.z - b.z); if (!L.length) return; this.machine(L[(L.findIndex((q) => q.id === this.sel) + d + L.length) % L.length].id); }
  setFloor(f) { this.floor = this.floor === f ? null : f; this.floors(); this.snd('ratchet', 0.4); if (this.page === 'house') this.render(true); }
  power() { const on = !(this.live && this.live.run); this.op('power', '', on ? 1 : 0, on ? 'power_on' : 'power_off'); }
  trouble() { const L = this.live; if (!L) return; const b = Object.keys(L.st).find((k) => L.st[k][7]); if (b) this.machine(b); }
  speak() { const t = this.tube.value.trim(); if (!t) { this.tube.focus(); return; } this.op('call', '', t, 'call'); this.tube.value = ''; this.tube.blur(); }
  shut() { const w = this.game.ui.find('desk'); if (w) this.game.ui.close(w); }
  go(p) { const was = this.page; this.page = p; this.tabs(); this.render(was !== p); }
  _key(e) {
    if (this.over || e.code === 'Escape' || e.ctrlKey || e.metaKey) return; const t = e.target; if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA')) return; const top = this.game.ui.top && this.game.ui.top(); if (top && top.kind !== 'desk') return; const L = this.live, q = L && this.sel && L.st[this.sel], c = e.code; let ok = true;
    if (this.page === 'window' && L && L.ask) { const F = FATES.find((f) => 'Key' + f[2] === c); if (F) { e.preventDefault(); e.stopImmediatePropagation(); this.decide(F[0]); return; } }
    if (c === 'Tab') { const i = PAGES.findIndex((p) => p[0] === this.page); this.go(PAGES[(i + (e.shiftKey ? PAGES.length - 1 : 1)) % PAGES.length][0]); } else if (/^Digit[1-4]$/.test(c)) { const f = this.m.levels[+c[5] - 1]; if (f) this.setFloor(f[0]); } else if (c === 'Digit0') { this.floor = null; this.floors(); } else if (c === 'ArrowLeft' || c === 'ArrowRight') { const d = c === 'ArrowLeft' ? -1 : 1; if (this.eye.m && this.eye.m.k === 'st') this.next(d); else this.cam(d); } else if (c === 'Space') { if (q) this.op('on', this.sel, q[0] ? 0 : 1, q[0] ? 'off' : 'on', { M: this.S.get(this.sel).label }); } else if (c === 'KeyH') { if (q) this.op('hand', this.sel, q[6] ? 0 : 1, q[6] ? 'unhand' : 'hand', { M: this.S.get(this.sel).label }); } else if (c === 'KeyG' || c === 'Enter') { if (q) this.op('go', this.sel, 1, 'go'); } else if (c === 'KeyF') { const u = L && L.units.find((x) => x[4] === this.sel); if (u) this.person(u[0]); } else if (c === 'KeyE') this.eyes(); else if (c === 'KeyT') this.tube.focus(); else ok = !/^F\d/.test(c);
    if (ok) { e.preventDefault(); e.stopImmediatePropagation(); }
  }

  // ================================================================ what comes from the house
  refresh(m) {
    if (m.a === 'open') { this.m.cams = m.cams; return; } if (m.a === 'who') { if (m.id === this.unit) { this.who = m; if (this.page === 'them') this.render(); } return; } if (m.a !== 'live') return; const was = this.live; this.live = m;
    this.lever.className = 'dk-lever' + (m.run ? ' on' : ''); this.lever.lastChild.textContent = m.run ? 'RUNNING' : 'STANDING'; const run = Object.values(m.st).filter((q) => q[1]).length, bad = Object.keys(m.st).filter((k) => m.st[k][7]), off = Object.values(m.st).filter((q) => !q[0]).length; this.state.textContent = !m.run ? 'everything is standing' : run + ' of ' + this.m.st.length + ' machines have somebody in them' + (off ? ', ' + off + ' stopped' : '');
    clear(this.nums).append(...[['in the house', m.units.length], ['yours', m.units.filter((u) => u[5]).length], ['steam', pct(m.steam)], ['let go', (m.count && m.count.freed) || 0]].map(([a, b]) => h('div', {}, h('b', {}, String(b)), h('span', {}, a)))); this.alarm.style.display = bad.length ? '' : 'none'; if (bad.length) { this.alarm.textContent = this.S.get(bad[0]).label + ' is broken'; if (!was || !was.st[bad[0]] || !was.st[bad[0]][7]) { this.say('broken', { M: this.S.get(bad[0]).label }); this.snd('buzzer', 0.8); } } if (was && was.steam >= 0.4 && m.steam < 0.4) this.say('nosteam');
    this.eye.staff = m.staff.map((s) => s[0]); this.log(m.log); if (this.eye.m && this.eye.m.k === 'unit' && this.t - (this.asked || 0) > 4) { this.asked = this.t; this.game.link.send({ t: 'plant_op', key: this.key, op: 'd_look', id: '', arg: this.unit }); }
    if (m.ask && (!was || !was.ask || was.ask.id !== m.ask.id) && m.judge === 'hand') { this.snd('bell', 0.6); if (this.page !== 'window') this.tabE.classList.add('call'); } if (!m.ask) this.tabE.classList.remove('call'); this.render();
  }
  log(L) { const seen = this.seen || (this.seen = new Set()); for (const [ago, k, w, at] of L) { const id = at + w; if (seen.has(id)) continue; seen.add(id); const e = h('div', { class: 'k-' + k }), d = new Date(Date.now() - ago * 1000), t = String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0') + ':' + String(d.getSeconds()).padStart(2, '0'); this.paper.prepend(e); this.lines.push({ e, s: t + '  ' + String(w), t: 0 }); while (this.paper.children.length > 60) this.paper.lastChild.remove(); if (this.t > 2 && this.lines.length < 3) this.snd('teletype', 0.12); } if (seen.size > 600) this.seen = new Set(L.map((q) => q[3] + q[2])); while (this.lines.length > 8) { const q = this.lines.shift(); q.e.textContent = q.s; } }

  // ================================================================ the pages
  tabs() { clear(this.tabE).append(...PAGES.map(([k, t]) => h('button', { class: 'dk-tab' + (this.page === k ? ' on' : '') + ' p-' + k, onclick: (e) => { e.currentTarget.blur(); this.snd('clonk', 0.35); if (k === 'window' && this.live) this.eyeAtWindow(); this.go(k); } }, t))); }
  floors() { clear(this.floorB).append(...this.m.levels.map(([f, l, w], i) => h('button', { class: 'dk-floor' + (this.floor === f ? ' on' : ''), title: w + ' (' + (i + 1) + ')', onclick: (e) => { e.currentTarget.blur(); this.setFloor(f); } }, l))); }
  eyeAtWindow() { const i = this.m.cams.findIndex((c) => /Window/.test(c[0])); if (i >= 0) this.eye.set({ k: 'cam', id: i }); }
  // built anew only when what it is made of has changed;  else only its numbers move
  render(force) { const f = this['p_' + this.page], sig = this.page + '|' + (f.sig ? '' : '') + this['s_' + this.page](); if (force || sig !== this.sig) { this.sig = sig; const top = this.body.scrollTop; clear(this.body); this.upd = null; f.call(this, this.body); if (!force) this.body.scrollTop = top; else this.body.scrollTop = 0; } if (this.upd && this.live) this.upd(this.live); }

  // ---- every machine there is
  s_house() { return this.floor + '|' + (this.live ? 1 : 0); }
  p_house(b) {
    const F = this.m.levels.filter((l) => this.floor === null || l[0] === this.floor), rows = []; for (const [f, , w] of F) {
      const L = this.m.st.filter((s) => Math.abs(this.plan.floors[s.f] - f) < 1).sort((a, c) => a.label.localeCompare(c.label)), kinds = new Map(); for (const s of L) kinds.set(s.k, (kinds.get(s.k) || 0) + 1); b.append(h('div', { class: 'dk-h' }, h('span', {}, w), this.k('Stop', () => this.op('floor', f, 0, 'kind_off'), { cls: 'sm' }), this.k('Go', () => this.op('floor', f, 1, 'kind_on'), { cls: 'sm' })));
      for (const s of L) { const lamp = h('i', { class: 'dk-lamp' }), d = h('span', { class: 'dk-do' }), sw = h('button', { class: 'dk-sw', title: 'Stop it, or let it go', onclick: (e) => { e.stopPropagation(); e.currentTarget.blur(); const q = this.live && this.live.st[s.id]; if (q) this.op('on', s.id, q[0] ? 0 : 1, q[0] ? 'off' : 'on', { M: s.label }); } }, h('i', {})), r = h('div', { class: 'dk-row' + (this.sel === s.id ? ' sel' : ''), onclick: () => this.machine(s.id) }, lamp, h('b', {}, s.label), d, sw); rows.push([s, lamp, d, sw]); b.append(r); }
    }
    this.upd = (L) => { for (const [s, l, d, sw] of rows) { const q = L.st[s.id]; if (!q) continue; l.className = 'dk-lamp ' + this.lamp(q, L); const t = this.doing(s.id); if (d.textContent !== t) d.textContent = t; sw.classList.toggle('on', !!q[0]); } };
  }
  lamp(q, L) { return q[7] ? 'bad' : !q[0] || !L.run ? 'off' : q[6] ? 'hand' : q[1] ? 'go' : 'idle'; }

  // ---- one of them, and everything it can be told
  inside(id) { return this.live ? this.live.units.filter((u) => u[4] === id) : []; }
  s_machine() { const q = this.live && this.live.st[this.sel]; return this.sel + '|' + (q ? [q[0], q[6], q[7], q[11], this.live.run].join() : '') + '|' + this.inside(this.sel).map((u) => u[0] + u[6]).join() + '|' + (this.way || ''); }
  p_machine(b) {
    const s = this.S.get(this.sel), q = this.live && this.live.st[this.sel]; if (!s || !q) { b.append(h('p', { class: 'dk-p' }, 'Put a finger on something: on the plan, in the picture, or in the list of the house.')); return; } const M = { M: s.label }, lamp = h('i', { class: 'dk-lamp big ' + this.lamp(q, this.live) }), no = h('span', { class: 'dk-no' }), line = h('div', { class: 'dk-prog' }, h('u', {}), h('span', {})), g = h('div', { class: 'dk-gauge' }, h('label', {}), h('div', {}, h('u', {})), h('span', {})), same = this.m.st.filter((x) => x.k === s.k).length;
    b.append(h('div', { class: 'dk-mh' }, lamp, h('div', {}, h('b', {}, s.label), h('span', {}, s.words + '.')), no), line, g,
      h('div', { class: 'dk-keys' }, this.k(q[0] ? 'Stop it' : 'Let it go', () => this.op('on', s.id, q[0] ? 0 : 1, q[0] ? 'off' : 'on', M), { cls: q[0] ? 'red' : 'green', on: !q[0], title: 'Space' }), this.k('Open it, and out with whoever is in it', () => this.op('eject', s.id, 1, 'eject', M), { cls: 'amber' }), same > 1 ? this.k('All ' + same + ': stop', () => this.op('kind', s.k, 0, 'kind_off', M)) : null, same > 1 ? this.k('All ' + same + ': go', () => this.op('kind', s.k, 1, 'kind_on', M)) : null));
    const pace = this.fader(q[5] ?? 1, 0.25, 2.5, (v) => this.op('pace', s.id, +v.toFixed(2), Math.abs(v - 1) < 0.04 ? 'even' : v > 1 ? 'fast' : 'slow', M), { label: 'How fast it works', snap: 1, fmt: (v) => v.toFixed(2) + '\u00d7' }), nx = h('span', {}); b.append(h('div', { class: 'dk-h' }, h('span', {}, 'At what pace, and by whose hand')), pace, h('div', { class: 'dk-keys' }, this.k(q[6] ? 'By hand: every step is yours' : 'Take it by hand', () => this.op('hand', s.id, q[6] ? 0 : 1, q[6] ? 'unhand' : 'hand', M), { on: !!q[6], title: 'H' }), q[6] ? h('button', { class: 'dk-key step', title: 'G', onclick: (e) => { e.currentTarget.blur(); this.op('go', s.id, 1, 'go'); } }, h('b', {}, 'Go on'), nx) : null));
    if (s.ways.length) b.append(h('div', { class: 'dk-h' }, h('span', {}, 'In what way')), h('div', { class: 'dk-keys' }, this.k('as it pleases', () => this.op('way', s.id, '', 'anyway', M), { on: !q[11] }), ...s.ways.map(([k, w]) => this.k(w, () => this.op('way', s.id, k, 'way', { ...M, W: w }), { on: q[11] === k })))); if (s.now.length) b.append(h('div', { class: 'dk-h' }, h('span', {}, 'Now')), h('div', { class: 'dk-keys' }, ...s.now.map(([k, w]) => this.k(w, () => { const ok = this.live.run && this.live.st[s.id][0]; this.op('now', s.id, k, ok ? 'now' : 'now_no', { ...M, W: w }); }, { cls: 'amber' }))));
    const U = this.inside(s.id); b.append(h('div', { class: 'dk-h' }, h('span', {}, U.length ? 'In it' : 'Nobody is in it'))); for (const u of U) b.append(this.urow(u)); const E = this.m.ed.filter((e) => e.a === s.id || e.b === s.id); if (E.length) { b.append(h('div', { class: 'dk-h' }, h('span', {}, 'What comes, and what goes'))); for (const e of E) { const o = e.a === s.id, other = this.S.get(o ? e.b : e.a), f = this.fader((this.live.sp || {})[e.id] ?? 1, 0, 2.2, (v) => this.op('speed', e.id, +v.toFixed(2), v < 0.02 ? 'halt' : 'speed'), { label: (o ? '\u2192 ' : '\u2190 ') + (other ? other.label : 'the street'), snap: 1, fmt: (v) => (v < 0.02 ? 'stopped' : v.toFixed(1) + '\u00d7') }); f.addEventListener('pointerenter', () => { this.way = e.id; }); f.addEventListener('pointerleave', () => { this.way = null; }); b.append(f); } }
    this.upd = (L) => { const p = L.st[s.id]; if (!p) return; lamp.className = 'dk-lamp big ' + this.lamp(p, L); no.textContent = 'No. ' + String(p[4]).padStart(5, '0'); line.firstChild.style.width = (p[1] ? p[9] * 100 : 0) + '%'; line.lastChild.textContent = p[1] ? (this.wayOf(s, p[8]) + (p[10] ? ' \u2014 next: ' + this.beatOf(s.k, p[10]) : '')) : this.doing(s.id); nx.textContent = p[10] ? this.beatOf(s.k, p[10]) : 'nothing to do'; pace.set(p[5] ?? 1); const G = p[12]; g.style.display = G ? '' : 'none'; if (G) { g.className = 'dk-gauge g-' + G[0]; g.firstChild.textContent = { steel: 'What is in it, molten', fire: 'The fire', blue: 'Coolant', minds: 'Minds in the jar', pipes: 'Pipes with somebody in them', hooks: 'On its hooks', wagon: 'On the wagon', limbs: 'On the floor of it', legs: 'Legs ready', bobbins: 'Bobbins', arms: 'Arms on it', faces: 'Faces on it', wait: 'Till the next' }[G[0]] || G[0]; g.children[1].firstChild.style.width = clamp(G[1] / G[2]) * 100 + '%'; g.lastChild.textContent = G[1] + ' / ' + G[2]; } };
  }
  wayOf(s, n) { const w = s.ways.find((q) => q[0] === n); return w ? w[1] : plain(n); }
  urow(u, big) { return h('div', { class: 'dk-row u' + (this.unit === u[0] ? ' sel' : '') + (u[5] ? ' mine' : ''), onclick: () => this.person(u[0]) }, h('i', { class: 'dk-dot', style: { background: WHO[u[2]] || '#ccc' }, title: KIND[u[2]] || '' }), h('b', {}, u[1] || '?'), u[3] ? h('em', { class: 'g' + u[3] }, u[3]) : null, h('span', { class: 'dk-do' }, big ? this.place(u[4]) : KIND[u[2]] || ''), u[6] ? h('span', { class: 'dk-mark ' + (u[6] === 'free' ? 'free' : '') }, FATE[u[6]] || u[6]) : null); }

  // ---- held up to the glass
  s_window() { const L = this.live, a = L && L.ask; return (L ? L.judge : '') + '|' + (a ? a.id + a.rule : ''); }
  p_window(b) {
    const L = this.live; if (!L) return; const a = L.ask, hand = L.judge === 'hand', left = h('div', { class: 'dk-left' }); b.append(h('div', { class: 'dk-keys two' }, this.k('By the rule', () => this.op('judge', '', 'rule', 'rule'), { on: !hand }), this.k('By you', () => { this.op('judge', '', 'hand', 'judge'); this.eyeAtWindow(); }, { on: hand, cls: 'red' })), h('p', { class: 'dk-p' }, hand ? 'One at a time they are held up to the glass behind you, and it waits. If nothing is said the rule decides.' : 'The rule reads the letter on their tag. You may watch.'));
    if (!a) { b.append(h('div', { class: 'dk-noone' }, 'Nobody is at the glass.')); return; } const app = a.body || a.head ? { head: a.head, body: a.body, outfit: a.outfit || {} } : null;
    b.append(h('div', { class: 'dk-ask' }, app ? later(190, 250, () => figure(app, 190, 250), 'dk-fig') : null, h('div', {}, h('b', {}, a.nm || '?'), a.grade ? h('em', { class: 'g' + a.grade }, a.grade) : null, h('span', {}, a.model || ''), a.kg ? h('span', {}, (+a.kg).toFixed(1) + ' kg') : null, h('span', {}, a.story || ''), a.thinks ? h('i', {}, '\u201c' + a.thinks + '\u201d') : null)), left,
      h('div', { class: 'dk-fates' }, ...FATES.map(([k, t, key]) => h('button', { class: 'dk-fate f-' + k + (a.rule === k ? ' rule' : ''), title: k === a.rule ? 'What the rule says' : null, onclick: (e) => { e.currentTarget.blur(); this.decide(k); } }, h('b', {}, t), h('span', {}, key)))));
    this.upd = (M) => { const q = M.ask; left.textContent = q && q.wait ? 'It waits: ' + Math.ceil(q.left) + ' s' : hand ? 'They are being lifted.' : 'The rule says: ' + (FATE[a.rule] || 'nothing yet') + '.'; left.style.setProperty('--k', q && q.wait ? clamp(q.left / 40) : 0); };
  }
  decide(k) { const a = this.live && this.live.ask; if (!a) return; this.op('decide', '', k, k, { W: a.nm || '' }); this.snd('stamp', 0.9); }

  // ---- how much of what, and how fast all of it goes
  s_making() { const L = this.live; return L ? Object.keys(L.wares || {}).join() + '|' + Object.keys(L.stock || {}).length : ''; }
  p_making(b) {
    const L = this.live; if (!L) return; const R = [['ru', 'To pieces'], ['care', 'With care'], ['rl', 'Rolled flat'], ['rc', 'The Well'], ['x', 'The box']], F = []; b.append(h('div', { class: 'dk-h' }, h('span', {}, 'Of a hundred, how many go where'))); for (const [k, t] of R) { const f = this.fader(L.routes[k] ?? 0, 0, 100, (v) => this.op('routes', k, Math.round(v), 'routes'), { label: t }); F.push([f, (M) => M.routes[k] ?? 0]); b.append(f); }
    b.append(h('div', { class: 'dk-h' }, h('span', {}, 'What becomes of their arms'))); for (const [k, t] of [['rail', 'To hold on: the Grasp'], ['sinew', 'To be strung: the Sinew']]) { const f = this.fader(L.orders[k] ?? 0, 0, 100, (v) => this.op('orders', k, Math.round(v), 'orders'), { label: t }); F.push([f, (M) => M.orders[k] ?? 0]); b.append(f); }
    const rate = this.fader(L.rate ?? 1, 0, 2.5, (v) => this.op('rate', '', +v.toFixed(2), 'rate'), { label: 'The doors to the street', snap: 1, fmt: (v) => (v < 0.02 ? 'shut' : v.toFixed(1) + '\u00d7') }), all = this.fader(1, 0, 2.2, (v) => this.op('speed', '', +v.toFixed(2), v < 0.02 ? 'halt' : 'speed'), { label: 'Every rail and belt', snap: 1, fmt: (v) => (v < 0.02 ? 'stopped' : v.toFixed(1) + '\u00d7') }); F.push([rate, (M) => M.rate ?? 1]); b.append(h('div', { class: 'dk-h' }, h('span', {}, 'How fast')), rate, all);
    const W = Object.entries(this.m.wares), n = []; b.append(h('div', { class: 'dk-h' }, h('span', {}, 'Made here, and in the shop now'))); const T = h('div', { class: 'dk-wares' }); for (const [k, t] of W) { const e = h('b', {}, '0'); n.push([k, e]); T.append(h('div', {}, e, h('span', {}, t))); } b.append(T); const S = Object.entries(L.stock || {}).filter((q) => q[1] > 0); if (S.length) b.append(h('div', { class: 'dk-h' }, h('span', {}, 'Poured, and picked out'))); const Z = h('div', { class: 'dk-wares' }), z = []; for (const [k] of S) { const e = h('b', {}, '0'); z.push([k, e]); Z.append(h('div', {}, e, h('span', {}, plain(k)))); } b.append(Z);
    this.upd = (M) => { for (const [f, g] of F) f.set(g(M)); for (const [k, e] of n) e.textContent = (M.wares || {})[k] || 0; for (const [k, e] of z) e.textContent = (M.stock || {})[k] || 0; };
  }

  // ---- everybody who is on the line
  s_them() { const L = this.live; if (!L) return ''; return this.filter + '|' + this.unit + '|' + (this.who ? this.who.id + this.who.spare + this.who.fate + this.who.where + (this.who.thinks || '') : '') + '|' + this.list().map((u) => u[0] + u[4] + u[6]).join(); }
  list() { const f = this.filter; return this.live.units.filter((u) => (f === 'all' || f === 'mine' && u[5] || f === 'marked' && u[6] || f === 'whole' && !u[7]) && u[8] !== 'cube').sort((a, b) => b[5] - a[5] || ORDER.indexOf(a[3] || 'F') - ORDER.indexOf(b[3] || 'F') || String(a[1]).localeCompare(String(b[1]))); }
  p_them(b) {
    const L = this.live; if (!L) return; const w = this.who, u = this.unit && L.units.find((q) => q[0] === this.unit); if (u) b.append(this.card(u, w && w.id === this.unit ? w : null)); else if (this.unit) b.append(h('p', { class: 'dk-p' }, 'There is nobody by that number any more.')); b.append(h('div', { class: 'dk-keys' }, ...[['all', 'All ' + L.units.length], ['mine', 'Yours'], ['marked', 'Marked'], ['whole', 'Still dressed']].map(([k, t]) => this.k(t, () => { this.filter = k; this.render(true); }, { on: this.filter === k })))); const T = this.list(); for (const q of T.slice(0, 90)) b.append(this.urow(q, true)); if (!T.length) b.append(h('p', { class: 'dk-p' }, 'None.'));
  }
  card(u, w) {
    const T = this.eye.token(u[0]), d = (T && T.d) || {}, app = (w && w.body || d.body) ? { head: (w && w.head) || d.head, body: (w && w.body) || d.body, outfit: (w && w.outfit) || d.outfit || {} } : null, key = app ? app.head + app.body + u[0] : ''; if (this.figk !== key) { this.figk = key; this.fig = app ? later(120, 172, () => figure(app, 120, 172), 'dk-fig') : null; } const W = { W: u[1] || '' }, N = w ? w.nerve : null;
    return h('div', { class: 'dk-card' }, h('div', { class: 'dk-cl' }, this.fig || h('div', { class: 'dk-fig none' }, 'in pieces'), h('div', { class: 'dk-ct' }, h('b', {}, u[1] || '?'), u[3] ? h('em', { class: 'g' + u[3] }, u[3]) : null, h('span', {}, [KIND[u[2]], w && w.model].filter(Boolean).join(', ')), h('span', {}, this.place(u[4])), w && w.by ? h('span', {}, 'brought in by ' + w.by) : null, N !== null && N !== undefined ? h('div', { class: 'dk-nerve', title: 'How much nerve they have left' }, h('u', { style: { width: pct(clamp(N)) } })) : null, w && w.thinks ? h('i', {}, '\u201c' + w.thinks + '\u201d') : null)), w && w.story ? h('p', { class: 'dk-p' }, w.story) : null, w && (w.hist || []).length ? h('ul', { class: 'dk-hist' }, ...w.hist.map((t) => h('li', {}, t))) : null,
      h('div', { class: 'dk-keys' }, this.k('Go along with them', () => this.eye.set({ k: 'unit', id: u[0] }), { on: this.eye.m && this.eye.m.k === 'unit' }), this.k('Out of their eyes', () => this.eyes(), { on: this.eye.m && this.eye.m.k === 'eyes', title: 'E' }), this.k('Let them down, now', () => this.down(u), { cls: 'green' })), h('div', { class: 'dk-h' }, h('span', {}, 'Write on their tag')), h('div', { class: 'dk-keys marks' }, this.k('nothing', () => this.op('fate', u[0], '', 'unmark', W), { on: !u[6] }), ...FATES.map(([k, t]) => this.k(t, () => this.op('fate', u[0], k, k === 'free' ? 'spare' : 'mark', { ...W, T: t }), { on: u[6] === k, cls: k === 'free' ? 'green' : '' }))));
  }
  async down(u) { this.op('spare', u[0], 1, 'down', { W: u[1] || '' }); void uiConfirm; }

  // ---- everybody who works here
  s_us() { const L = this.live; return L ? this.man + '|' + L.staff.map((s) => s[0]).join() : ''; }
  p_us(b) {
    const L = this.live; if (!L) return; b.append(h('p', { class: 'dk-p' }, 'Those who work here. They know when they are looked at. Most of them like it.')); const R = []; for (const s of [...L.staff].sort((a, c) => String(this.m.beats[a[2]] || a[2]).localeCompare(String(this.m.beats[c[2]] || c[2])))) { const d = h('span', { class: 'dk-do' }), r = h('div', { class: 'dk-row s' + (this.man === s[0] ? ' sel' : ''), onclick: () => this.staffer(s[0]) }, h('i', { class: 'dk-tri' }), h('b', {}, s[1]), h('span', { class: 'dk-sub' }, this.m.beats[s[2]] || plain(s[2])), d); R.push([s[0], d]); b.append(r); } this.upd = (M) => { for (const [id, d] of R) { const s = M.staff.find((q) => q[0] === id); if (s) d.textContent = s[6] || ''; } };
  }

  // ---- what it has come to
  s_book() { return this.live ? Object.keys(this.live.count || {}).length + '|' + (this.live.calls || []).length : ''; }
  p_book(b) {
    const L = this.live; if (!L) return; const N = [], T = h('div', { class: 'dk-wares' }); for (const k of Object.keys(L.count || {})) { if (typeof L.count[k] !== 'number') continue; const e = h('b', {}, '0'); N.push([k, e]); T.append(h('div', {}, e, h('span', {}, COUNT[k] || (k.startsWith('w_') ? this.m.wares[k.slice(2)] || plain(k.slice(2)) : plain(k))))); } b.append(h('div', { class: 'dk-h' }, h('span', {}, 'Since it was opened')), T); if ((L.calls || []).length) b.append(h('div', { class: 'dk-h' }, h('span', {}, 'Said into the tube')), ...L.calls.slice().reverse().map((c) => h('p', { class: 'dk-p call' }, '\u201c' + c[2] + '\u201d ', h('span', {}, c[1])))); const W = h('div', { class: 'dk-log' }); b.append(h('div', { class: 'dk-h' }, h('span', {}, 'The book')), W); let was = ''; void fmtMoney;
    this.upd = (M) => { for (const [k, e] of N) e.textContent = M.count[k]; const s = M.log.length + (M.log.length ? M.log[M.log.length - 1][2] : ''); if (s === was) return; was = s; clear(W).append(...M.log.slice().reverse().map(([a, k, t]) => h('div', { class: 'k-' + k }, h('span', {}, a < 60 ? Math.round(a) + ' s' : Math.round(a / 60) + ' min'), t))); };
  }
}
