// Fast travel, in the browser: the screen shown while you are on the road. The server makes the journey
// (sentient/sim/travel.py) - the world waits while the hours pass - and tells us how it goes: 'depart' (where to, how
// long, the route), 'road' (how far, the clock, what you are doing) and 'arrive' (where you stand now, and how the
// journey went). The screen stays until the chunks around the new place are loaded, so you never see the void.
import { h, clamp, panel } from './util.js';
import { icon } from './icons.js';
import { drawStar } from './beacon.js';
import { drawRoute, drawPlate, drawGrid } from './mapicons.js';
import { landPlan, drawPlan } from './mapplan.js';

const STYLE = `
#travelfx, #travelfx.win { position: fixed; inset: 0; left: 0; top: 0; transform: none; max-width: none; max-height: none; z-index: 900; display: flex; align-items: center; justify-content: center; animation: none; filter: none;
  background: repeating-linear-gradient(180deg, rgba(0,0,0,.3) 0 1px, transparent 1px 3px), radial-gradient(ellipse at 50% 42%, rgba(4,26,21,.95) 0%, rgba(0,3,4,.99) 72%); transition: opacity .6s ease; }
#travelfx.gone { opacity: 0; pointer-events: none; }
#travelfx .card { width: min(820px, 94vw); max-height: 96vh; animation: win-in2 .3s cubic-bezier(.2,.8,.3,1); }
#travelfx .card > .pbody { overflow-y: auto; }
#travelfx .kick { display: flex; align-items: center; gap: 9px; font: 400 13px/1 var(--ext); text-transform: uppercase; color: var(--amber); }
#travelfx .kick .ri { width: 22px; height: 22px; }
#travelfx .jhead { background: var(--field); padding: 11px 15px 12px; }
#travelfx .jttl { font: 400 24px/1.2 var(--ext); color: var(--mint); margin: 9px 0 5px; }
#travelfx .sub { font: 400 14px/1.4 var(--head); color: #5fd9b8; }
#travelfx canvas { display: block; width: 100%; height: 270px; margin: 6px 0; background: #000; box-shadow: inset 0 0 0 1.5px #0b6f5c; image-rendering: auto; }
#travelfx .bar { height: 18px; border-color: var(--key-md); }
#travelfx .bar i { display: block; height: 100%; width: 0; background: repeating-linear-gradient(90deg, transparent 0 9px, #000 9px 11px), linear-gradient(180deg, #ffe9ad, #ffb43c 45%, #a4560d); box-shadow: 0 0 12px rgba(255,170,60,.45); transition: width .3s; }
#travelfx .clock { display: flex; align-items: center; gap: 9px; font: 400 16px/1.2 var(--ext); color: var(--mint2); margin-top: 11px; }
#travelfx .clock .ri { width: 22px; height: 22px; }
#travelfx .doing { font: 400 15px/1.4 var(--head); color: #7dfbd8; margin-top: 5px; min-height: 21px; }
#travelfx .with { display: flex; align-items: center; gap: 8px; color: var(--mint3); font: 500 14px/1.3 var(--font); margin-top: 7px; }
#travelfx .with:empty { display: none; }
#travelfx .with .ri { width: 20px; height: 20px; }
#travelfx .summary { margin-top: 9px; padding: 9px 14px; color: #7dfbd8; background: var(--field); font: 500 14.5px/1.5 var(--font); }
#travelfx .summary:empty { display: none; }
`;

function ensureStyle() {
  if (document.getElementById('travelfx-style')) return;
  const st = document.createElement('style');
  st.id = 'travelfx-style';
  st.textContent = STYLE;
  document.head.appendChild(st);
}

export class TravelOverlay {
  constructor(game) {
    this.game = game;
    this.active = false;          // on the road (or arriving): the overlay is up
    this.el = null;
    this.win = null;
    this.img = null;
    this.m = null;
    this.pos = null;              // where the travellers are now (world x, z)
    this.p = 0;
    this._raf = 0;
  }

  onMessage(m) {
    try {
      if (m.phase === 'depart') this._depart(m);
      else if (m.phase === 'road') this._road(m);
      else if (m.phase === 'arrive') this._arrive(m);
      else if (m.phase === 'refused') {
        const w = this.game.ui.find('map');
        if (w && w.obj && w.obj.onRefused) w.obj.onRefused(m);
      }
    } catch (e) { console.error('travel:', e); }
  }

  _depart(m) {
    ensureStyle();
    this.m = m;
    this.p = 0;
    this.pos = m.start ? [m.start[0], m.start[1]] : null;
    this.arrived = null;
    if (!this.img) { this.img = new Image(); this.img.src = '/api/worldmap.png?' + Date.now(); this.img.onload = () => { try { this.land = landPlan(this.img); } catch (e) { this.land = null; } this._draw(); }; }
    this._build(m);
    this.active = true;
    this._open();
    this._loop();
  }

  _build(m) {
    const g = this.game;
    this.canvas = h('canvas');
    this.bar = h('i');
    this.clockTxt = h('span', {}, (g.env && g.env.clock && g.env.clock.label) || '');
    this.clockEl = h('div', { class: 'clock' }, icon('hourglass'), this.clockTxt);
    this.doingEl = h('div', { class: 'doing' }, 'Setting off');
    this.titleEl = h('div', { class: 'jttl' }, (m.from ? m.from + '  →  ' : '') + m.to);
    const bits = [m.label, m.pace, m.nights ? (m.nights === 1 ? 'one night camping' : m.nights + ' nights camping') : null].filter(Boolean);
    this.subEl = h('div', { class: 'sub' }, m.instant ? 'At once (creative mode): no time passes on the way'
      : bits.join('  ·  ') + '  —  you arrive ' + (m.arrive || ''));
    const withYou = [...(m.party || []), ...(m.pets || [])];
    const lines = [];
    if (withYou.length) lines.push('With you: ' + withYou.join(', '));
    if (m.chain) lines.push(m.chain + ' comes along on your chain');
    this.withEl = h('div', { class: 'with' }, lines.length ? icon('party') : null, lines.join('  ·  '));
    this.sumEl = h('div', { class: 'summary' });
    this.kickTxt = h('span', {}, 'On the road');
    this.kickEl = h('div', { class: 'kick' }, icon('road'), this.kickTxt);
    const card = panel('Journey', { cls: 'card', noclose: true, icon: 'compass' });
    for (const el of [h('div', { class: 'jhead' }, this.kickEl, this.titleEl, this.subEl), this.canvas, h('div', { class: 'bar' }, this.bar), this.clockEl, this.doingEl, this.withEl, this.sumEl]) card.body.appendChild(el);
    this.el = h('div', { id: 'travelfx' }, card);
  }

  _open() {
    // a modal window of the UI: no walking about, the mouse is free, other windows close
    const ui = this.game.ui;
    let w = null;
    w = ui.open(this.el, { kind: 'travel', sticky: true, dim: false, onclose: () => this._closed(w) });
    w.obj = { el: this.el, kind: 'travel' };
    this.win = w;
  }

  _closed(w) {
    // closed by Esc while still on the road: it comes straight back (the journey goes on regardless)
    if (w && this.win && this.win !== w) return;          // (an older screen going)
    this.win = null;
    if (this.active && !this._closing) setTimeout(() => { if (this.active && !this.win && this.el) this._open(); }, 0);
  }

  onWelcome() {
    // joined again (a dropped connection): a journey on screen is over by now - or the server says 'depart' again
    if (this.active) this._finish();
  }

  _road(m) {
    if (!this.active) return;
    this.p = clamp(m.p ?? this.p);
    if (m.pos) this.pos = m.pos;
    if (this.bar) this.bar.style.width = Math.round(this.p * 100) + '%';
    if (m.clock && this.clockTxt) this.clockTxt.textContent = m.clock.label || '';
    if (m.doing && this.doingEl) this.doingEl.textContent = m.doing;
    if (m.clock && this.game.env) this.game.env.setClock(m.clock);
  }

  _arrive(m) {
    if (!this.el) return;
    const g = this.game;
    this.p = 1;
    if (this.bar) this.bar.style.width = '100%';
    if (m.pos) { g.player.setPos(m.pos); this.pos = [m.pos[0], m.pos[2]]; }
    if (typeof m.yaw === 'number') { g.player.yaw = m.yaw; g.player.pitch = 0; }
    if (m.clock) { this.clockTxt.textContent = m.clock.label || ''; if (g.env) g.env.setClock(m.clock); }
    this.kickTxt.textContent = 'Arrived';
    this.titleEl.textContent = m.to || this.titleEl.textContent;
    this.doingEl.textContent = 'Getting your bearings...';
    this.sumEl.textContent = m.summary || '';
    this.arrived = { t: performance.now(), pos: m.pos };
  }

  // every frame while up: the little map, and - once arrived - wait until the world around you is there to stand in
  _loop() {
    cancelAnimationFrame(this._raf);
    const step = () => {
      if (!this.active) return;
      this._draw();
      if (this.arrived) {
        const g = this.game, pos = this.arrived.pos;
        const age = performance.now() - this.arrived.t;
        let ready = false;
        try { ready = !pos || (g.world.loadedAt(Math.floor(pos[0]), Math.floor(pos[2])) && g.world.readyAround(pos[0], pos[2], 1)); } catch (e) { ready = true; }
        if ((ready && age > 2200) || age > 15000) { this._finish(); return; }
        if (ready && this.doingEl) this.doingEl.textContent = 'Here you are.';
      }
      this._raf = requestAnimationFrame(step);
    };
    this._raf = requestAnimationFrame(step);
  }

  _finish() {
    this.active = false;
    this._closing = true;
    cancelAnimationFrame(this._raf);
    const el = this.el, win = this.win;
    if (el) el.classList.add('gone');
    setTimeout(() => {
      if (win) this.game.ui.close(win);
      if (this.win === win) this.win = null;
      this._closing = false;
      if (el && el.isConnected) el.remove();
      if (this.el === el) this.el = null;
    }, 650);
  }

  _draw() {
    const c = this.canvas, m = this.m;
    if (!c || !m) return;
    const w = c.clientWidth, hh = c.clientHeight;
    if (!w || !hh) return;
    const pr = Math.min(2, window.devicePixelRatio || 1);
    if (c.width !== Math.round(w * pr) || c.height !== Math.round(hh * pr)) { c.width = Math.round(w * pr); c.height = Math.round(hh * pr); }
    const g = c.getContext('2d');
    g.setTransform(pr, 0, 0, pr, 0, 0);
    g.imageSmoothingEnabled = false;
    g.fillStyle = '#000'; g.fillRect(0, 0, w, hh);
    const pts = (m.route && m.route.length ? m.route : [m.start, m.goal]).filter(Boolean);
    if (!pts.length) return;
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (const q of [...pts, m.start, m.goal]) { if (!q) continue; x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); z0 = Math.min(z0, q[1]); z1 = Math.max(z1, q[1]); }
    const pad = Math.max(60, (x1 - x0 + z1 - z0) * 0.12);
    x0 -= pad; x1 += pad; z0 -= pad; z1 += pad;
    const sc = Math.min(w / (x1 - x0), hh / (z1 - z0));
    const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    const toX = (x) => w / 2 + (x - cx) * sc, toY = (z) => hh / 2 + (z - cz) * sc;
    const size = m.size || 4096;
    if (this.land) drawPlan(g, this.land, { w, h: hh, toX, toY, scale: sc, size });
    else if (this.img && this.img.complete && this.img.naturalWidth) g.drawImage(this.img, toX(0), toY(0), size * sc, size * sc);
    g.imageSmoothingEnabled = true;
    drawGrid(g, w, hh, cx, cz, sc, size);
    // the route: your journey, its dashes marching on while you travel
    drawRoute(g, pts, toX, toY, true, performance.now() / 1000);
    // where you set out, where you are going
    if (m.start) {
      const sx = toX(m.start[0]), sy = toY(m.start[1]);
      g.fillStyle = '#a8fff0'; g.strokeStyle = '#00100c'; g.lineWidth = 3;
      g.beginPath(); g.rect(sx - 4, sy - 4, 8, 8); g.stroke(); g.fill();
      if (m.from) drawPlate(g, m.from, sx, sy + 28, { size: 12 });
    }
    if (m.goal) {
      const gx = toX(m.goal[0]), gy = toY(m.goal[1]);
      drawStar(g, gx, gy, 11);
      drawPlate(g, m.to, gx, gy - 14, { tone: 'amber', size: 13 });
    }
    // the travellers
    if (this.pos) {
      const px = toX(this.pos[0]), py = toY(this.pos[1]);
      const pulse = 0.5 + 0.5 * Math.sin(performance.now() / 260);
      g.fillStyle = 'rgba(255,60,90,' + (0.2 + 0.22 * pulse) + ')';
      g.beginPath(); g.arc(px, py, 10 + pulse * 3, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#ff2f4e'; g.strokeStyle = '#ffd9d0'; g.lineWidth = 2.4;
      g.beginPath(); g.arc(px, py, 5, 0, Math.PI * 2); g.stroke(); g.fill();
    }
  }

  dispose() {
    this.active = false;
    cancelAnimationFrame(this._raf);
    try { if (this.win) this.game.ui.close(this.win); } catch (e) { /* torn down */ }
    if (this.el && this.el.isConnected) this.el.remove();
    this.el = null;
    this.win = null;
  }
}
