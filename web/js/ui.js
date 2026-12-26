// The HUD - a ship's instruments in gunmetal, along the edges of the picture - and the window manager, item slots with drag
// & drop, and tooltips.
//
// Bottom left, the bio monitor (chassis.js draws its metal): three bars - health in mint, blood in red, stamina in amber -
// each with its figure in a black well; the test tube (folds the vitals panel away, or out again), ? (how to play) and MAP;
// your purse under the amber light; and the three modes, Live, Overseer (the F6 view) and Creative (F4), the one you are in
// lit. Over it the vitals panel: your portrait, live (selfview.js: breathing, blinking, glancing the way you turn, its face
// and body showing how you are and what just happened to you, a thought beside it with what troubles you most), your
// wellbeing as a figure and a word, and a key for each of your six needs - its icon, its name, its value in clear figures,
// a bar from red to mint, arrows while it rises or falls; and over that the conditions you are in (pain, bleeding, drink...).
// The middle of the lower edge: the hotbar, nine black cells in a rail. Bottom right, the kit: the log, the people with you,
// your pack - and what is in your hand, with the rounds in it. In creative mode the vitals fold away and the bars draw back.
// Top: the compass with the time on its left and the weather on its right, and under it the message line: what you are
// looking at - while four corner marks frame it in the world. Top right: the deck plan of what is round you (minimap.js),
// the town and what people call you. Top left: the notices, what the world has to say; what is said near you runs up over
// your conditions.
// The keys drawn on the HUD can be pressed whenever the mouse is free: the HUD lies over the dimmed picture, under a window.
import { h, clear, clamp, fmtMoney, titleCase } from './util.js';
import { itemIcon } from './sprites.js';
import { keyName } from './input.js';
import { Portrait } from './portrait.js';
import { SelfView } from './selfview.js';
import { icon, kindIcon, weatherIcon, SEASON_ICON } from './icons.js';
import { VITALS, KIT, RAIL, TOP, vitalsChassis, kitChassis, railChassis, topChassis } from './chassis.js';
import { MiniMap } from './minimap.js';

// your needs, as the panel shows them: [key, label, icon, how well it is going (1: all is well)]
const NEEDS = [
  ['hunger', 'Food', 'food', (u) => u.hunger ?? 1],
  ['thirst', 'Water', 'water', (u) => u.thirst ?? 1],
  ['energy', 'Energy', 'energy', (u) => u.energy ?? 1],
  ['temp', 'Warmth', 'warmth', (u) => clamp(1 - Math.abs((u.temp ?? 37) - 37) / 4)],
  ['hygiene', 'Hygiene', 'hygiene', (u) => u.hygiene ?? 1],
  ['bladder', 'Bladder', 'bladder', (u) => 1 - (u.bladder || 0)],
];
// the bio monitor's bars: [key, icon (in black on the lit bar), what it is]
const BARS = [['hp', 'mark_cross', 'Health'], ['bl', 'mark_drop', 'Blood'], ['st', 'mark_bolt', 'Stamina']];
const BAD_TAGS = ['thief', 'murderer', 'thug', 'enemy', 'traitor', 'kidnapper', 'captor'];
const GOOD_TAGS = ['hero', 'friend', 'benefactor', 'healer'];
const TREND_S = 6;                                // the needs' arrows: their slope over this many seconds
const COMPASS_W = TOP.compass[2], DEG_PX = 2;     // the compass strip: 2 px a degree (beacon.js places the marker likewise)
const CARD = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
const FOLD_STORE = 'rb_vitals_folded';

// red (0) - amber - mint (1): the colour itself, and a bar's fill of it (lit from above)
function goodRgb(v) {
  const stops = [[0, [226, 20, 58]], [0.3, [244, 124, 40]], [0.52, [240, 196, 74]], [0.74, [42, 214, 156]], [1, [4, 222, 168]]];
  v = clamp(v);
  let i = 0;
  while (i < stops.length - 2 && v > stops[i + 1][0]) i++;
  const [a0, c0] = stops[i], [a1, c1] = stops[i + 1];
  const t = (v - a0) / (a1 - a0);
  return c0.map((x, k) => Math.round(x + (c1[k] - x) * t));
}
function goodColour(v) {
  const c = goodRgb(v);
  const hi = c.map((x) => Math.min(255, Math.round(x + (255 - x) * 0.35)));
  const lo = c.map((x) => Math.round(x * 0.62));
  return `linear-gradient(180deg, rgb(${hi}) 0%, rgb(${c}) 40%, rgb(${lo}) 100%)`;
}
// how it is going on the whole, in a word (the wellbeing readout)
const MOODS = [[0.85, 'Thriving'], [0.68, 'Content'], [0.5, 'Getting by'], [0.32, 'Uneasy'], [0.16, 'Struggling'], [-1, 'Miserable']];
const moodWord = (v) => MOODS.find(([t]) => v >= t)[1];

// the day wheel: a dial that turns behind the horizon - the sun up by day, the moon and stars by night
function dayWheelSvg() {
  const stars = [[12, 30], [27, 33], [20, 36], [8, 25], [32, 26]].map(([x, y]) => `<rect x="${x - 0.6}" y="${y - 0.6}" width="1.2" height="1.2" fill="#bfeaff"/>`).join('');
  const ticks = Array.from({ length: 24 }, (_, k) => { const a = k * Math.PI / 12, r = k % 6 ? 17.6 : 16; return `M${(20 + Math.cos(a) * r).toFixed(1)} ${(20 + Math.sin(a) * r).toFixed(1)}L${(20 + Math.cos(a) * 19.4).toFixed(1)} ${(20 + Math.sin(a) * 19.4).toFixed(1)}`; }).join('');
  return `<svg viewBox="0 0 40 40" aria-hidden="true">
  <defs><linearGradient id="rbSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a7a5f"/><stop offset="1" stop-color="#2fd8a6"/></linearGradient>
    <radialGradient id="rbSun"><stop offset="0" stop-color="#fffbe6"/><stop offset=".55" stop-color="#ffc766"/><stop offset="1" stop-color="#cf771b"/></radialGradient></defs>
  <g class="disc"><circle cx="20" cy="20" r="20" fill="#02120e"/><path d="M0 20A20 20 0 0 1 40 20z" fill="url(#rbSky)" opacity=".55"/>
    <path d="${ticks}" stroke="#01febd" stroke-width=".9" opacity=".55"/>
    <circle cx="20" cy="8.6" r="4.6" fill="url(#rbSun)"/><path d="M19.4 27.2a4.8 4.8 0 1 0 4.4 7 3.9 3.9 0 0 1-4.4-7z" fill="#d6f4ff"/>${stars}</g>
  <path d="M0 22.5h12l2.4-2.6h4.4l1.8 2.6H40V40H0z" fill="#000"/><path d="M0 22.5h12l2.4-2.6h4.4l1.8 2.6H40" fill="none" stroke="#01febd" stroke-width="1.3"/>
</svg>`;
}

// the icon for each thing that can be hurt inside
const INSIDE = { artery: 'bleeding', inside: 'bleeding', heart: 'health', throat: 'air', lung: 'air', head: 'spark', legs: 'pain', jaw: 'pain', eyes: 'eye' };
// a place in a chassis, as a style
const at = (r) => ({ left: r[0] + 'px', top: r[1] + 'px', width: r[2] + 'px', height: r[3] + 'px' });

export class UI {
  constructor(game) {
    this.game = game;
    this.root = document.getElementById('ui');
    this.windows = [];
    this.drag = null;
    this.trend = {};             // need -> [[time, value]...]: how fast each need is moving (the arrows)
    this.condEls = new Map();    // condition key -> its chip
  }

  init() {
    const g = this.game;
    this.hud = h('div', { id: 'hud', class: 'hidden' },
      h('div', { id: 'vignette' }), h('div', { id: 'underwater' }), h('div', { id: 'damageflash' }), h('div', { id: 'hurt-flash' }), h('div', { id: 'blackout' }),
      this.crosshair = h('div', { id: 'crosshair' }, h('i', { class: 'ch-t' }), h('i', { class: 'ch-r' }), h('i', { class: 'ch-b' }), h('i', { class: 'ch-l' }), h('i', { class: 'ch-d' })),
      // the four corner marks round what you are looking at (game.js says where it is on the screen)
      this.brackets = h('div', { id: 'brackets', class: 'hidden' }, h('i'), h('i'), h('i'), h('i')),
      this.breakbar = h('div', { id: 'breakbar', class: 'hidden' }, h('div')),
      this.topbar = h('div', { id: 'topbar' }, h('div', { class: 'ch', html: topChassis() }),
        h('div', { class: 'pod pod-clock', style: at(TOP.clock) }, this.dayWheel = h('div', { class: 'daywheel', html: dayWheelSvg() }),
          h('div', { class: 'pod-txt' }, this.clockEl = h('div', { class: 'pod-main' }, '--:--'), this.dateEl = h('div', { class: 'pod-sub' }))),
        this.compass = h('div', { id: 'compass', style: at(TOP.compass) }, this.strip = h('div', { class: 'strip' }), h('div', { class: 'needle' })),
        this.headingEl = h('div', { class: 'heading' }, 'N 0°'),
        h('div', { class: 'pod pod-weather', style: at(TOP.wx) }, this.wxIcon = icon('sun'),
          h('div', { class: 'pod-txt' }, this.weatherEl = h('div', { class: 'pod-main' }, ''), this.tempEl = h('div', { class: 'pod-sub' }))),
        // the message line under it: what you are looking at
        this.targetEl = h('div', { id: 'target' }),
        this.modestyEl = h('div', { id: 'modesty' })),
      this.rightCol = h('div', { id: 'rightcol' },
        this.miniEl = h('div', { id: 'minimap' }, this.miniCv = h('canvas')),
        this.status = h('div', { id: 'status' }),
        this.creativeEl = h('div', { id: 'creativebadge', class: 'hidden' }, icon('creative'), h('span', { class: 'cb-t' }, 'CREATIVE'),
          h('span', { class: 'fly' }, icon('fly'), this.flyTxt = h('span')))),
      this.notes = h('div', { id: 'notify' }),
      this.subtitle = h('div', { id: 'subtitle' }),
      this.heldName = h('div', { id: 'helditem' }),
      this.meters = h('div', { id: 'meters' }),
      this.hotbar = h('div', { id: 'hotbar' }, h('div', { class: 'ch', html: railChassis() })),
      this.kitEl = h('div', { id: 'kit' }, h('div', { class: 'ch', html: kitChassis() })),
      this.sleepEl = h('div', { id: 'sleepfx' }, icon('sleep'), h('div', { class: 'stamp' }, 'Sleeping'), h('div', { class: 'zz' }, 'z  z  z')),
      this.canister = h('div', { id: 'canister', class: 'hidden' },
        h('div', { class: 'can-title' }, icon('capsule'), 'Capsules'), this.canSlots = h('div', { class: 'can-slots' }), this.canHint = h('div', { class: 'can-hint' })),
      this.viewEl = h('div', { id: 'viewshift' }, h('div', { class: 'vs-ring' }), h('div', { class: 'vs-blades' })),
      this.modeCardEl = h('div', { id: 'modecard' }));
    this.root.appendChild(this.hud);
    this._buildCompass();
    this._buildCluster();
    this._buildKit();
    this.hslots = [];
    for (let i = 0; i < 9; i++) {
      const el = h('div', { class: 'hslot', style: at([RAIL.x + i * (RAIL.cell + 2), RAIL.y, RAIL.cell, RAIL.cell]) }, h('span', { class: 'key' }, i + 1));
      this.hslots.push(el);
      this.hotbar.appendChild(el);
    }
    try { this.minimap = new MiniMap(g, this.miniEl, this.miniCv); } catch (e) { console.error('minimap:', e); this.minimap = null; }
    // chat input
    this.chatIn = h('input', { id: 'chatin', type: 'text', class: 'hidden', maxlength: 300, placeholder: 'Say something (or /command)...' });
    this.chatIn.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        const v = this.chatIn.value.trim();
        if (v) this.game.link.send({ t: 'chat', text: v });
        this.closeChat();
        e.preventDefault();
      } else if (e.key === 'Escape') { this.closeChat(); e.preventDefault(); }
      e.stopPropagation();
    });
    this.meters.insertBefore(this.chatIn, this.conds);
    // drag icon and tooltip
    this.dragIcon = h('div', { id: 'dragicon', class: 'hidden' }, h('div', { class: 'icon' }), h('span', { class: 'cnt' }));
    this.tooltip = h('div', { id: 'tooltip', class: 'hidden' });
    document.body.appendChild(this.dragIcon);
    document.body.appendChild(this.tooltip);
    window.addEventListener('mousemove', (e) => {
      if (this.drag) { this.dragIcon.style.left = (e.clientX - 20) + 'px'; this.dragIcon.style.top = (e.clientY - 20) + 'px'; }
      if (!this.tooltip.classList.contains('hidden')) this._placeTip(e.clientX, e.clientY);
    });
    window.addEventListener('mouseup', (e) => {
      if (!this.drag) return;
      const tgt = document.elementFromPoint(e.clientX, e.clientY);
      const slot = tgt && tgt.closest ? tgt.closest('.slot') : null;
      const d = this.drag;
      this.drag = null;
      this.dragIcon.classList.add('hidden');
      if (slot && slot.dataset.addr) {
        if (slot.dataset.addr !== d.addr) this.game.link.send({ t: 'inv', op: 'xfer', a: d.addr, b: slot.dataset.addr, n: d.n });
      } else if (!tgt || !tgt.closest || !tgt.closest('.panel')) {
        this.game.link.send({ t: 'inv', op: 'drop_ref', a: d.addr, n: d.n });
      }
    });
    this._layout = () => this.layout();
    this.setCreative(!!g.creative);
  }

  // the compass strip: cardinal letters, the points between, a tick every 15 degrees - five turns of it, so it never runs out
  _buildCompass() {
    const frag = [];
    for (let i = -2; i < 3; i++) {
      for (let k = 0; k < 8; k++) {
        const d = k * 45 + i * 360;
        frag.push(h('span', { class: 'cm' + (k === 0 ? ' n' : '') + (k % 2 ? ' ic' : ''), style: { left: (d * DEG_PX) + 'px' } }, CARD[k]));
        for (const t of [15, 30]) frag.push(h('span', { class: 'tk' + (t === 30 ? '' : ' m'), style: { left: ((d + t) * DEG_PX) + 'px' } }));
      }
    }
    for (const el of frag) this.strip.appendChild(el);
  }

  // a key of the HUD's own metal: pressed with the mouse whenever it is free (its keyboard key is in its hint)
  _hudKey(cls, rect, hint, fn, ...kids) {
    const b = h('div', { class: cls + ' hud-click', title: hint, style: rect ? at(rect) : null }, ...kids);
    b.addEventListener('mousedown', (e) => { e.preventDefault(); e.stopPropagation(); if (e.button) return; try { fn(); } catch (err) { console.error(err); } });
    return b;
  }

  // what is bound to an action now, for a hint: "MAP (M)"
  _bound(action, d) { const k = ((this.game.settings.controls.keys || {})[action] || [])[0]; return keyName(k || d); }

  // the bio monitor and the vitals panel over it
  _buildCluster() {
    const g = this.game, act = (a) => () => g.input.emit('action', a, null);
    this.vitals = h('div', { id: 'vitals' }, h('div', { class: 'ch', html: vitalsChassis() }));
    // the bars: the lit length, and where it was a moment ago fading after it
    this.bars = {};
    BARS.forEach(([k, ic, label], i) => {
      const fill = h('div', { class: 'vfill' }), ghost = h('div', { class: 'vghost' });
      const el = h('div', { class: 'vbar ' + k, title: label, style: at(VITALS.bars[i]) }, ghost, fill, h('i', { class: 'vline' }), icon(ic, 'vmark'), h('i', { class: 'vnotch' }));
      const num = h('div', { class: 'vnum ' + k, title: label, style: at(VITALS.nums[i]) }, '100');
      this.bars[k] = { el, fill, ghost, num };
      this.vitals.appendChild(el);
      this.vitals.appendChild(num);
    });
    this.vitals.appendChild(h('div', { class: 'vheld' }, 'Creative'));
    // the keys: the test tube (the vitals panel), how to play, the map
    this.bioKey = this._hudKey('hk bio', VITALS.bio, 'Vitals panel: fold it away, or out again', () => this.foldVitals(!this._folded), icon('tube'));
    this.helpKey = this._hudKey('hk help', VITALS.help, 'How to play', () => g.openJournal('help'), h('span', { class: 'stamp' }, '?'));
    this.mapKey = this._hudKey('hk map', VITALS.map, 'Map', act('map'), h('span', { class: 'stamp' }, 'Map'));
    this.walletEl = h('div', { class: 'wallet', title: 'Your purse', style: at(VITALS.purse) }, icon('purse'), this.walletAmt = h('span', { class: 'amt' }, fmtMoney(0)));
    // the modes
    const mode = (kind, ic, i, hint, fn) => { const b = this._hudKey('mode-btn', VITALS.modes[i], hint, fn, icon(ic), h('span', { class: 'k' })); b.dataset.kind = kind; return b; };
    this.modeBtns = {
      live: mode('live', 'live', 0, 'Live: first person', () => { if (g.admin && g.admin.active) g.admin.toggle(); }),
      overseer: mode('overseer', 'overseer', 1, 'Overseer view', () => { if (g.admin && !g.admin.active) g.admin.toggle(); }),
      creative: mode('creative', 'creative', 2, 'Creative mode', () => g.link.send({ t: 'creative', on: !g.creative })),
    };
    // (the keys on the buttons follow the bindings, rebound in Settings)
    this.modeKeys = () => {
      for (const [b, t] of [[this.modeBtns.live, 'LIVE'], [this.modeBtns.overseer, this._bound('admin', 'F6')], [this.modeBtns.creative, this._bound('creative', 'F4')]]) {
        if (b.lastChild.textContent !== t) b.lastChild.textContent = t;
      }
      const hint = 'Map (' + this._bound('map', 'KeyM') + ')';
      if (this.mapKey.title !== hint) this.mapKey.title = hint;
    };
    this.modeKeys();
    this.modeBtns.live.classList.add('on');
    for (const el of [this.bioKey, this.helpKey, this.mapKey, this.walletEl, ...Object.values(this.modeBtns)]) this.vitals.appendChild(el);
    // the vitals panel: your portrait, your wellbeing, a key for each need
    this.portraitCv = h('canvas', { width: 160, height: 208 });
    this.portraitName = h('div', { class: 'pname' }, '');
    // (your live portrait, a layer for its looks - frost, a flush, a flash - and beside it a thought)
    this.thought = h('div', { class: 'thought hidden' }, this.thoughtIc = h('i', { class: 'ri ri-sun' }));
    this.portraitEl = h('div', { class: 'portrait hud-look' }, h('div', { class: 'pframe' }, this.portraitCv, h('div', { class: 'pfx' })), this.portraitName, this.thought);
    const gauge = (cls, ic, label) => {
      const fill = h('div', { class: 'fill' }), num = h('span', { class: 'val' }), tr = h('span', { class: 'tr' });
      return { fill, num, tr, el: h('div', { class: cls }, icon(ic), h('span', { class: 'lab' }, label), tr, num, h('div', { class: 'tube' }, fill)) };
    };
    this.wellWord = h('span', { class: 'word' }, '');
    this.wellNum = h('span', { class: 'val' });
    this.wellFill = h('div', { class: 'fill' });
    this.wellEl = h('div', { class: 'wb', title: 'Wellbeing: every need, your health, your blood, pain and sickness, weighed together' }, this.wellNum, this.wellWord, h('div', { class: 'tube' }, this.wellFill));
    this.wellEl.style.setProperty('--i', '0');
    this.needEls = {};
    const gauges = h('div', { class: 'gauges' }, this.wellEl);
    NEEDS.forEach(([k, label, ic], i) => {
      const n = gauge('need', ic, label);
      n.el.dataset.k = k;
      n.el.style.setProperty('--i', String(i + 1));
      this.needEls[k] = { row: n.el, fill: n.fill, num: n.num, tr: n.tr };
      gauges.appendChild(n.el);
    });
    this.tray = h('div', { class: 'tray panel' },
      h('div', { class: 'ptitle' }, this._hudKey('x', null, 'Fold the vitals panel away (the test tube brings it back)', () => this.foldVitals(true), icon('close')), h('span', { class: 'ttl' }, 'Vitals')),
      h('div', { class: 'pbody' }, this.portraitEl, gauges));
    this.conds = h('div', { class: 'conds' });
    for (const el of [this.chatEl = h('div', { id: 'chat' }), this.conds, this.tray, this.vitals]) this.meters.appendChild(el);
    let folded = false;
    try { folded = localStorage.getItem(FOLD_STORE) === '1'; } catch (e) { /* private mode */ }
    this.foldVitals(folded, true);
  }

  // the vitals panel folded away behind the bio monitor, or out again (kept in this browser)
  foldVitals(on, first) {
    this._folded = !!on;
    if (this.hud) this.hud.classList.toggle('folded', this._folded);
    if (this.bioKey) this.bioKey.classList.toggle('on', !this._folded);
    if (first) return;
    try { localStorage.setItem(FOLD_STORE, this._folded ? '1' : '0'); } catch (e) { /* private mode */ }
  }

  // the kit at the bottom right: the log, the people with you, your pack; and what is in your hand on its screen
  _buildKit() {
    const g = this.game, act = (a) => () => g.input.emit('action', a, null);
    const dev = (cls, r, ic, hint, fn) => this._hudKey('kdev ' + cls, r, hint, fn, icon(ic));
    this.kitEl.appendChild(dev('log', KIT.wells[0], 'pda', 'Journal', () => { const w = this.find('journal'); if (w) this.close(w); else g.openJournal(); }));
    this.kitEl.appendChild(dev('kin', KIT.wells[1], 'comm', 'Party & reputation', act('party')));
    this.kitEl.appendChild(dev('pack', KIT.wells[2], 'suit', 'Inventory', act('inventory')));
    this.kitScreen = h('div', { class: 'kscreen', style: at(KIT.screen) });
    this.kitEl.appendChild(this.kitScreen);
  }

  // what is in your hand: its picture, its name, and the figure that matters of it - the rounds in it, how many, how worn
  _kit(inv) {
    const g = this.game, it = (inv.slots || [])[inv.hotbar] || null, st = it && it.w && it.w.st;
    const have = st && st.ammo ? (inv.slots || []).reduce((c, s) => c + (s && s.k === st.ammo ? s.n : 0), 0) : 0;
    const drawn = !!(g.hud && g.hud.drawn);
    const key = it ? [it.k, it.n, it.ld, it.d, it.v, it.col, it.name, have, drawn].join('|') : '';
    if (key === this._kitKey) return;
    this._kitKey = key;
    const s = clear(this.kitScreen);
    if (!it) { s.appendChild(h('div', { class: 'k-none' }, 'Empty hand')); return; }
    const d = g.reg.items[it.k], dur = d && d.tool ? d.tool.dur : st ? st.dur : null;
    const worn = it.d !== undefined && dur ? clamp(it.d / dur) : null;
    let big = null, sub = null, low = false;
    if (st && st.mag && st.ammo) { big = String(it.ld || 0); sub = '/' + st.mag + '  +' + have; low = !(it.ld > 0); } else if (it.n > 1) { big = String(it.n); sub = 'held'; } else if (worn !== null) { big = Math.round(worn * 100); sub = '%'; low = worn < 0.2; }
    s.appendChild(h('div', { class: 'k-ic' }, h('div', { class: 'icon', style: { backgroundImage: `url(${itemIcon(it)})` } })));
    s.appendChild(h('div', { class: 'k-fig' }, big !== null ? h('div', { class: 'k-big' + (low ? ' low' : '') }, big) : null, sub ? h('div', { class: 'k-sub' }, sub) : null));
    if (st && st.mag && st.ammo) s.appendChild(this._hudKey('k-key', null, 'Reload (' + this._bound('thoughts', 'KeyR') + ')', () => g.link.send({ t: 'reload' }), 'Reload'));
    // (at the end of its name: a weapon out or put away; how sound a tool still is)
    const word = st ? [drawn ? 'Drawn' : 'Stowed', drawn ? ' on' : '', (drawn ? 'In your hand, and seen there' : 'Holstered') + ' (' + this._bound('holster', 'KeyH') + ')']
      : worn !== null ? (worn >= 0.6 ? ['Sound', '', ''] : worn >= 0.2 ? ['Worn', ' on', ''] : ['Failing', ' bad', '']) : null;
    s.appendChild(h('div', { class: 'k-line' }, h('div', { class: 'k-nm' }, itemName(g, it)), word ? h('div', { class: 'k-state' + word[1], title: word[2] }, word[0]) : null));
  }

  // sizes: the whole HUD scales with the window (and on a narrow one leaves your portrait and the kit out, so the rest is
  // as large as can be), so the monitor on the left, the hotbar in the middle and the kit on the right never meet
  layout() {
    if (!this.hud) return;
    const vw = window.innerWidth, vh = window.innerHeight;
    const fit = (w, gap) => Math.min(1.6, (vw - gap) / w, vh / 900);
    let s = fit(2 * VITALS.w + RAIL.w, 24), compact = false;              // (the rail is in the middle: the monitor has to fit beside its half)
    if (s < 0.72) { s = fit(VITALS.w + RAIL.w, 20); compact = true; }     // (... and there the rail stands at the right, where the kit was)
    s = Math.max(0.6, s);
    this.root.style.setProperty('--hs', s.toFixed(3));        // (on the page's own root: the notices stand there while a window is open)
    this.root.style.setProperty('--hud-b', Math.round(VITALS.h * s + 6) + 'px');      // (windows keep clear of the bars along the lower edge)
    this.hud.classList.toggle('compact', compact);
    this._cHalf = 0;                                   // (the compass's window, measured again on the next frame)
    if (this.minimap) this.minimap.resize(s);
  }

  show(on) {
    this.hud.classList.toggle('hidden', !on);
    if (on) {
      window.addEventListener('resize', this._layout);
      this.layout();
      this.updatePortrait(true);
    } else { window.removeEventListener('resize', this._layout); this.root.style.removeProperty('--hud-b'); this.root.style.removeProperty('--hs'); }
  }

  // ------------------------------------------------------------------ windows
  isOpen() { return this.windows.length > 0 || !!this.game.watching || !this.chatIn.classList.contains('hidden'); }

  // the world is played in another browser just now (game.js _wheel): a plate that says so, with the key that takes the controls
  watchBar(on) {
    if (this.watchEl) { this.watchEl.remove(); this.watchEl = null; }
    this.hud.classList.toggle('watching', !!on);           // (its keys are not to be pressed meanwhile)
    if (!on) return;
    const g = this.game;
    this.watchEl = h('div', { id: 'watchbar' }, icon('overseer'), h('div', { class: 'wb-t' }, h('b', {}, 'Looking on'), h('span', {}, 'This world is being played in another browser.')),
      h('button', { class: 'btn primary', title: 'Play here; the other browser looks on', onclick: () => g.takeOver() }, icon('hand'), 'Take over'),
      h('button', { class: 'btn', title: 'Back to the menu; the world goes on', onclick: () => g.quitToMenu() }, icon('door'), 'Leave'));
    this.root.appendChild(this.watchEl);
  }

  // the HUD makes room for a window: with one in the middle only the bars along the lower edge stay (and can be pressed);
  // beside one docked at the right, all but what stands there. The notices keep their place at the top left and come up
  // over the window: what the game has to say about what is done in it can be read while it is open
  _stage() {
    if (!this.hud) return;
    const is = (w, q) => !!w.el && !!w.el.matches && w.el.matches(q);
    const mid = this.windows.some((w) => !!w.dim || is(w, ':not(.docked)')), docked = this.windows.some((w) => !w.dim && is(w, '.docked'));
    this.hud.classList.toggle('windowed', mid);
    this.hud.classList.toggle('talking', this.windows.some((w) => w.veil === 'talk'));       // (a conversation lies where the bars are)
    this.hud.classList.toggle('docked', docked);
    const home = mid ? this.root : this.hud;
    if (this.notes && this.notes.parentNode !== home) home.appendChild(this.notes);
  }

  open(el, opts = {}) {
    // one modal at a time unless stacked explicitly (swapping one window for another never hands the mouse back to
    // the game in between - that would lock the pointer just as the new window opens)
    this.game.input.uiMode = true;
    if (!opts.stack) { this._swapping = true; try { this.closeAll(true); } finally { this._swapping = false; } }
    const dim = opts.dim === false ? null : h('div', { class: 'dimmer' + (opts.veil ? ' ' + opts.veil : ''), onmousedown: () => { if (!opts.sticky) this.close(win); } });
    const win = { el, dim, onclose: opts.onclose, kind: opts.kind, veil: opts.veil || '' };
    el.classList.add('win');
    // (the HUD lies between the dimmed picture, 1, and the window, 3 - style.css; one stacked on another dims that one too)
    const n = this.windows.length;
    if (n && el.style) { el.style.zIndex = String(4 + 2 * n); if (dim) dim.style.zIndex = String(3 + 2 * n); }
    if (dim) this.root.appendChild(dim);
    this.root.appendChild(el);
    if (el.closeBtn) el.closeBtn.addEventListener('click', () => this.close(win));
    this.windows.push(win);
    this._stage();
    this.game.input.uiMode = true;
    this.game.input.unlock();
    const af = el.querySelector('[autofocus]');
    if (af) { af.focus(); setTimeout(() => af.focus(), 60); }
    return win;
  }

  close(win) {
    const i = this.windows.indexOf(win);
    if (i < 0) return;
    this.windows.splice(i, 1);
    win.el.remove();
    if (win.dim) win.dim.remove();
    this.hideTip();
    this._stage();
    if (win.onclose) win.onclose();
    if (!this.windows.length && !this._swapping) this.game.onUIClosed();
  }

  closeAll(silent) {
    // every window goes, even if one of them fails to clean up after itself
    for (const w of [...this.windows]) {
      try { this.close(w); } catch (e) {
        console.error('close:', e);
        const i = this.windows.indexOf(w);
        if (i >= 0) this.windows.splice(i, 1);
        if (w.el) w.el.remove();
        if (w.dim) w.dim.remove();
        this._stage();
      }
    }
    this.hideTip();
    this.cancelDrag();
  }

  // every frame: nothing left floating that belongs to something no longer there (a tooltip whose slot was redrawn
  // under the mouse never gets its mouseleave; a drag whose window closed never gets its mouseup). The guard asks the
  // drag's own root - a window OR a panel (the F6 panel is a panel, not a window, and its slots rebuild on every
  // poll, so the slot element itself is not the thing to watch)
  tick() {
    if (!this.tooltip.classList.contains('hidden') && (!this._tipSrc || !this._tipSrc.isConnected)) this.hideTip();
    if (this.drag && this.drag.root && !this.drag.root.isConnected) this.cancelDrag();
    if (this.minimap) this.minimap.tick();
  }

  cancelDrag() {
    this.drag = null;
    if (this.dragIcon) this.dragIcon.classList.add('hidden');
  }

  top() { return this.windows[this.windows.length - 1] || null; }
  find(kind) { return this.windows.find((w) => w.kind === kind) || null; }

  openChat(prefix = '') {
    this.chatIn.classList.remove('hidden');
    this._chatFit();
    this.chatIn.value = prefix;
    this.game.input.uiMode = true;
    this.game.input.unlock();
    setTimeout(() => this.chatIn.focus(), 10);
  }
  closeChat() {
    this.chatIn.classList.add('hidden');
    this.chatIn.blur();
    if (!this.windows.length) this.game.onUIClosed();
  }

  // ------------------------------------------------------------------ HUD updates
  breakProgress(f) {
    this.breakbar.classList.toggle('hidden', f <= 0);
    this.breakbar.firstChild.style.width = Math.round(clamp(f) * 100) + '%';
  }

  notify(kind, text) {
    // the same notice again while it is still showing (a creature biting again and again, a repeated warning):
    // one line with a count that stays up, not a column of copies pushing everything else away
    const key = (kind || '') + '|' + text;
    this._noteLive = this._noteLive || new Map();
    const live = this._noteLive.get(key);
    if (live && live.el.isConnected) {
      live.n += 1;
      live.badge.textContent = '×' + live.n;
      live.badge.style.display = '';
      live.el.style.opacity = '1';
      this.notes.appendChild(live.el);            // the newest goes to the bottom
      this._noteTimers(live, key);
      if (live.entry) { live.entry.text = text + ' (×' + live.n + ')'; live.entry.t = Date.now(); }
      return;
    }
    if (this.selfView) this.selfView.notice(kind);            // (a gift, a death, a discovery: your portrait's face for a moment)
    const badge = h('span', { class: 'count', style: { display: 'none' } });
    const n = h('div', { class: 'note ' + (kind || '') }, icon(kindIcon(kind), 'note-ic'), text, badge);
    this.notes.appendChild(n);
    while (this.notes.children.length > 7) this.notes.firstChild.remove();
    // (they have the upper quarter of the left side and what is said the rest - style.css #notify, #chat: the oldest makes room)
    const tall = () => (this.notes.getBoundingClientRect ? this.notes.getBoundingClientRect().height : 0);
    while (this.notes.children.length > 1 && tall() > window.innerHeight * 0.26 - 10) this.notes.firstChild.remove();
    const entry = { kind, text, t: Date.now() };
    const rec = { el: n, badge, n: 1, entry, timers: [] };
    this._noteLive.set(key, rec);
    this._noteTimers(rec, key);
    this.game.journal && this.game.journal.push(entry);
  }

  _noteTimers(rec, key) {
    for (const t of rec.timers) clearTimeout(t);
    rec.timers = [
      setTimeout(() => { rec.el.style.opacity = '0'; rec.el.style.transform = 'translateX(24px)'; }, 5500),
      setTimeout(() => { rec.el.remove(); if (this._noteLive.get(key) === rec) this._noteLive.delete(key); }, 6400),
    ];
    if (rec.el.style) rec.el.style.transform = '';
  }

  chat(who, text, cls = '') {
    if (this.selfView && who && who === this.game.playerName) this.selfView.speak(text);     // (your portrait says it too)
    const line = h('div', { class: 'line ' + cls }, h('span', { class: 'who' }, who + ': '), text);
    this.chatEl.appendChild(line);
    while (this.chatEl.children.length > 9) this.chatEl.firstChild.remove();
    this._chatFit();
    setTimeout(() => { line.style.opacity = '0'; }, 15000);
    setTimeout(() => line.remove(), 16500);
  }

  // (what there is no room for whole goes: a line is never cut in half)
  _chatFit() { while (this.chatEl.children.length > 1 && this.chatEl.firstChild.offsetTop < 0) this.chatEl.firstChild.remove(); }

  say(name, text) {
    if (this.game.settings.gameplay.subtitles === false) return;
    clear(this.subtitle).appendChild(h('span', {}, h('span', { class: 'who' }, name + ': '), text));
    clearTimeout(this._subT);
    this._subT = setTimeout(() => clear(this.subtitle), 2500 + text.length * 55);
  }

  damageFlash(v) {
    const el = document.getElementById('damageflash');
    el.style.transition = 'none'; el.style.opacity = String(clamp(v));
    requestAnimationFrame(() => { el.style.transition = 'opacity 0.8s'; el.style.opacity = '0'; });
  }

  updateHotbar(inv) {
    const slots = inv.slots || [];
    for (let i = 0; i < 9; i++) {
      const el = this.hslots[i];
      el.classList.toggle('sel', i === inv.hotbar);
      const it = slots[i];
      const key = it ? it.k + ':' + it.n + ':' + (it.d ?? '') + ':' + (it.col || '') : '';
      if (el.dataset.key !== key) {
        if (el.dataset.key && it && el.dataset.key.split(':')[0] === it.k && +el.dataset.key.split(':')[1] < it.n) { el.classList.remove('bump'); void el.offsetWidth; el.classList.add('bump'); }
        el.dataset.key = key;
        for (const c of [...el.children]) if (!c.classList.contains('key')) c.remove();
        if (it) for (const c of slotContent(this.game, it)) el.appendChild(c);
      }
    }
    const held = slots[inv.hotbar];
    const nm = held ? itemName(this.game, held) : '';
    if (nm !== this._heldName) {
      this._heldName = nm;
      this.heldName.textContent = nm;
      this.heldName.style.opacity = '1';
      clearTimeout(this._heldT);
      this._heldT = setTimeout(() => { this.heldName.style.opacity = '0'; }, 2200);
    }
    this._kit(inv);
    if (inv.outfit) this.updatePortrait(false);
  }

  // the capsule canister: people caught with J, the last one caught set down first. Creative mode's own: out of it the rack is put
  // away, whoever is in it (they are there again with the next F4)
  updateCanister(list, creative, sel) {
    list = list || [];
    sel = sel === undefined || sel === null ? list.length - 1 : sel;
    this.setCreative(creative);
    this.creativeEl.classList.toggle('hidden', !creative);
    this.canister.classList.toggle('hidden', !creative);
    const key = list.map((c) => c.id).join(',') + '|' + (creative ? 1 : 0) + '|' + sel;
    if (this._canKey && this._canKey.split('|')[0] === key.split('|')[0] && this._canKey.split('|')[1] === key.split('|')[1]) {
      // only the selection moved: re-highlight without redrawing the portraits
      [...this.canSlots.children].forEach((el, i) => el.classList.toggle('next', i === sel && i < list.length));
      this._canKey = key;
      return;
    }
    if (this._canKey === key) return;
    this._canKey = key;
    clear(this.canSlots);
    list.forEach((c, i) => {
      const cv = h('canvas', { class: 'can-face' });
      this.canSlots.appendChild(h('div', { class: 'can-slot' + (i === sel ? ' next' : '') },
        h('div', { class: 'can-glass' }, cv), h('div', { class: 'can-name' }, (c.name || '?').split(' ')[0])));
      if (c.app) {
        // a still portrait: a few frames from the shared portrait renderer, then it lets go (the picture stays)
        requestAnimationFrame(() => {
          try {
            const pt = new Portrait(cv, { fov: 22, mode: 'bust' });
            pt.setApp(c.app);
            pt.setState({ anim: 'idle', expr: ['content', 0.3] });
            setTimeout(() => pt.dispose(), 700);
          } catch (e) { /* no picture, just the name */ }
        });
      }
    });
    for (let i = list.length; i < 6; i++) this.canSlots.appendChild(h('div', { class: 'can-slot empty' }, h('div', { class: 'can-glass' })));
    const keys = (this.game.settings.controls.keys || {});
    const kn = (a, d) => keyName(((keys[a] || [])[0]) || d);
    this.canHint.textContent = list.length ? kn('capsule_prev', 'PageUp') + ' / ' + kn('capsule_next', 'PageDown') + ': choose. ' + kn('capsule', 'KeyJ') + ': set the chosen one down where you look, put them in a Display Stand\'s field, or catch someone'
        : kn('capsule', 'KeyJ') + ': look at someone to catch them';
  }

  // F4: creative mode on or off - the vitals panel folds away behind the monitor (or comes out of it), the bars draw back
  setCreative(on) {
    on = !!on;
    if (this._creative === on) return;
    const first = this._creative === undefined;
    this._creative = on;
    if (!this.hud) return;
    this.hud.classList.toggle('creative', on);
    if (this.modeBtns) this.modeBtns.creative.classList.toggle('on', on);
    this.trend = {};                                   // (held full, or let go: no trend across the change)
    if (first) return;
    if (!on && this.tray) {
      this.tray.classList.remove('unfold');
      void this.tray.offsetWidth;
      this.tray.classList.add('unfold');
      clearTimeout(this._unfoldT);
      this._unfoldT = setTimeout(() => this.tray && this.tray.classList.remove('unfold'), 1200);
    }
    this.modeCard(on ? 'creative' : 'live', on ? 'Creative mode' : 'Survival', on ? 'Your needs are held full - build, fly, catch' : 'Your needs are your own again');
  }

  // creative flight: the badge says so
  setFlying(on) {
    if (!this.creativeEl) return;
    this.creativeEl.classList.toggle('flying', !!on);
    this.flyTxt.textContent = on ? ' · FLYING' : '';
  }

  // F6: the overseer's view or your own eyes - the mode buttons follow, a card says which, the iris turns
  setOverseer(on) {
    if (!this.modeBtns) return;
    this.modeBtns.overseer.classList.toggle('on', !!on);
    this.modeBtns.live.classList.toggle('on', !on);
    this.viewShift();
    if (on) this.modeCard('overseer', 'Overseer view', keyName(((this.game.settings.controls.keys || {}).admin || [])[0] || 'F6') + ' or the Live button to return');
    else this.modeCard('live', 'First person', 'Back in your own eyes');
  }

  viewShift() {
    const v = this.viewEl;
    if (!v) return;
    v.classList.remove('go');
    void v.offsetWidth;
    v.classList.add('go');
  }

  modeCard(ic, title, sub) {
    const c = this.modeCardEl;
    if (!c) return;
    clear(c);
    c.appendChild(icon(ic));
    c.appendChild(h('div', {}, h('div', { class: 'mc-t' }, title), h('div', { class: 'mc-s' }, sub || '')));
    c.classList.remove('go');
    void c.offsetWidth;
    c.classList.add('go');
  }

  updateHud(hud, clock, weather) {
    if (!hud) return;
    this._vitals(hud);
    this._needs(hud);
    if (this.selfView) this.selfView.update(hud, this._wb ?? 1);
    this._conditions(hud);
    this._wallet(hud.wallet || 0);
    if (clock) this._clock(clock);
    if (weather) this._weather(weather, clock || this._lastClock);
    this._status(hud);
    const mod = +hud.modesty || 0;
    const mtxt = mod > 0.6 ? 'You are practically naked - people will stare' : mod > 0.25 ? 'You are not properly dressed' : '';
    if (this._modTxt !== mtxt) {
      this._modTxt = mtxt;
      clear(this.modestyEl);
      if (mtxt) { this.modestyEl.appendChild(icon('garment')); this.modestyEl.appendChild(document.createTextNode(mtxt)); }
    }
    document.getElementById('vignette').style.opacity = String(0.55 + (1 - hud.health) * 0.9);
    document.getElementById('blackout').style.opacity = String(clamp(1 - (hud.conscious ?? 1) * 1.15));
    if (this.modeKeys) this.modeKeys();
  }

  // the bio monitor: health, blood and stamina, each a lit length and a figure
  _vitals(u) {
    const set = (k, v, warn, title) => {
      const b = this.bars[k], n = Math.round(clamp(v) * 100), w = (clamp(v) * 100).toFixed(1) + '%';
      if (b.w !== w) { b.w = w; b.fill.style.width = w; b.ghost.style.width = w; }
      const txt = String(n);
      if (b.num.textContent !== txt) b.num.textContent = txt;
      b.el.classList.toggle('warn', !!warn);
      b.num.classList.toggle('low', !!warn);
      if (b.title !== title) { b.title = title; b.el.title = title; b.num.title = title; }
    };
    const hp = u.health ?? 1, bl = u.blood ?? 1, st = u.stamina ?? 1;
    set('hp', hp, hp < 0.3, 'Health ' + Math.round(hp * 100) + '%');
    set('bl', bl, (u.bleed || 0) > 0.05 || bl < 0.7, 'Blood ' + Math.round(bl * 100) + '%' + ((u.bleed || 0) > 0.05 ? ' - bleeding' : ''));
    set('st', st, st < 0.15, 'Stamina ' + Math.round(st * 100) + '%' + (st < 0.25 ? ' - winded' : ''));
  }

  // the vitals panel: six needs with their trend, and your wellbeing over them all
  _needs(u) {
    const now = performance.now() / 1000;
    for (const [k, label, , val] of NEEDS) {
      const el = this.needEls[k];
      const v = clamp(val(u));
      this._gauge(el, v);
      // the figure beside the name: a percentage - and the warmth in degrees (37 is as it should be)
      const temp = k === 'temp';
      const txt = temp ? (u.temp ?? 37).toFixed(1) : String(Math.round(v * 100));
      if (el.txt !== txt) {
        el.txt = txt;
        clear(el.num).appendChild(document.createTextNode(txt));
        el.num.appendChild(h('small', {}, temp ? '°' : '%'));
        el.row.title = label + ': ' + txt + (temp ? ' °C (37 is as it should be)' : '%');
      }
      el.row.classList.toggle('alert', v < 0.2);
      // how fast it is moving: the slope over the last few seconds (the server rounds to a thousandth, so a single
      // step is no trend; a jump - a respawn, a change of mode - starts the reckoning afresh)
      const hist = this.trend[k] || (this.trend[k] = []);
      const last = hist[hist.length - 1];
      if (last && Math.abs(v - last[1]) > 0.35) hist.length = 0;
      if (!last || now - last[0] > 0.05) hist.push([now, v]);
      while (hist.length > 2 && now - hist[0][0] > TREND_S) hist.shift();
      const span = hist.length > 1 ? hist[hist.length - 1][0] - hist[0][0] : 0;
      const r = span >= 1.4 ? (hist[hist.length - 1][1] - hist[0][1]) / span : 0, a = Math.abs(r);
      const n = a > 0.03 ? 3 : a > 0.006 ? 2 : a > 0.0012 ? 1 : 0;
      const arrows = n ? (r > 0 ? '▲' : '▼').repeat(n) : '';
      if (el.tr.textContent !== arrows) { el.tr.textContent = arrows; el.tr.className = 'tr' + (n ? (r > 0 ? ' up' : ' down') : ''); }
    }
    // wellbeing: how it is going on the whole - every need, your health, your blood, pain and sickness, weighed
    const parts = [[u.health ?? 1, 3], [clamp(((u.blood ?? 1) - 0.6) / 0.4), 1.5], [1 - (u.pain || 0), 1.5], [1 - (u.nausea || 0), 0.4]];
    for (const [k, , , val] of NEEDS) parts.push([clamp(val(u)), k === 'thirst' ? 1.2 : k === 'hygiene' || k === 'bladder' ? 0.5 : 1]);
    let sw = 0, sv = 0;
    for (const [v, w] of parts) { sv += clamp(v) * w; sw += w; }
    const wb = sw ? sv / sw : 1;
    this._gauge(this._wbGauge || (this._wbGauge = { fill: this.wellFill, row: this.wellEl }), wb);
    this._wb = wb;
    const pct = String(Math.round(wb * 100)), word = moodWord(wb);
    if (this.wellNum.dataset.v !== pct) { this.wellNum.dataset.v = pct; clear(this.wellNum).appendChild(document.createTextNode(pct)); this.wellNum.appendChild(h('small', {}, '%')); }
    if (this.wellWord.textContent !== word) this.wellWord.textContent = word;
    // the mood's colour: the figure and its word
    const c = goodRgb(wb).join(',');
    if (this._moodC !== c) { this._moodC = c; this.tray.style.setProperty('--mood', `rgb(${c})`); this.tray.style.setProperty('--mood-glow', `rgba(${c},.42)`); }
  }

  // a bar: filled to v, coloured red to mint, glowing its own colour
  _gauge(el, v) {
    el.fill.style.width = (v * 100).toFixed(1) + '%';
    const col = goodColour(v);
    if (el.col !== col) {
      el.col = col;
      el.fill.style.background = col;
      el.fill.style.setProperty('--glow', `rgba(${goodRgb(v).join(',')},.55)`);
    }
  }

  // what you are going through just now, as chips over the vitals: [key, icon, words, colour, urgent]
  _conditions(u) {
    const pct = (v) => Math.round(clamp(v) * 100) + '%';
    const list = [];
    if ((u.pain || 0) > 0.02) list.push(['pain', 'pain', 'Pain ' + pct(u.pain), '#ff9a3c', u.pain > 0.6]);
    if ((u.bleed || 0) > 0.05) list.push(['bleed', 'bleeding', u.bleed > 0.6 ? 'Bleeding badly' : 'Bleeding', '#ff3a5a', u.bleed > 0.6]);
    // what is hurt inside (life/anatomy.py signs)
    for (const [k, words, bad] of u.inside || []) list.push(['in:' + k, INSIDE[k] || 'pulse', words, bad ? '#ff3a5a' : '#ffb84a', !!bad]);
    if ((u.breath ?? 1) < 0.995) list.push(['air', 'air', 'Air ' + pct(u.breath ?? 1), '#6bf0f9', (u.breath ?? 1) < 0.3]);
    if ((u.shock || 0) > 0) list.push(['shock', 'pulse', 'Shock ' + ['', 'I', 'II', 'III'][Math.min(3, u.shock)], '#ff4a62', u.shock >= 2]);
    if ((u.conscious ?? 1) < 0.8) list.push(['daze', 'spark', 'Dazed', '#ffd984', (u.conscious ?? 1) < 0.4]);
    if ((u.bac || 0) > 0.005) list.push(['bac', 'alcohol', (u.bac < 0.05 ? 'Tipsy' : u.bac < 0.15 ? 'Drunk' : 'Very drunk') + ' ' + u.bac.toFixed(2), '#c08cff', u.bac > 0.25]);
    if ((u.nausea || 0) > 0.15) list.push(['nausea', 'nausea', 'Nauseous', '#9be36a', u.nausea > 0.6]);
    if ((u.temp ?? 37) < 35) list.push(['cold', 'cold', 'Freezing', '#8fd8ff', u.temp < 33.5]);
    else if ((u.temp ?? 37) > 38.8) list.push(['hot', 'hot', 'Overheating', '#ff7a2c', u.temp > 40]);
    if ((u.wet || 0) > 0.3) list.push(['wet', 'wet', u.wet > 0.7 ? 'Soaked' : 'Wet', '#5ab8f0', false]);
    if (u.drawn) list.push(['drawn', 'weapon', 'Weapon drawn', '#ffb84a', false]);
    if (u.sitting) list.push(['sit', 'sitting', 'Seated', '#36d3a6', false]);
    if (u.sleeping) list.push(['sleep', 'sleep', 'Asleep', '#9fc4ff', false]);
    if (u.god && !u.creative) list.push(['god', 'god', 'God mode', '#fde9a6', false]);
    for (const e of u.effects || []) list.push(['fx:' + e, 'effect', titleCase(e), '#c08cff', false]);
    const keep = new Set(list.map((c) => c[0]));
    for (const [k, el] of this.condEls) if (!keep.has(k)) { el.remove(); this.condEls.delete(k); }
    for (const [k, ic, text, col, urgent] of list) {
      let el = this.condEls.get(k);
      if (!el) {
        el = h('div', { class: 'cond' }, icon(ic), h('span'));
        el.style.setProperty('--cc', col);
        this.condEls.set(k, el);
        this.conds.appendChild(el);
      }
      if (el.lastChild.textContent !== text) el.lastChild.textContent = text;
      el.classList.toggle('urgent', !!urgent);
    }
  }

  _wallet(v) {
    const txt = fmtMoney(v);
    if (this.walletAmt.textContent === txt) return;
    const up = this._walletV !== undefined && v > this._walletV, down = this._walletV !== undefined && v < this._walletV;
    this._walletV = v;
    this.walletAmt.textContent = txt;
    this.walletEl.classList.toggle('long', txt.length > 8);
    if (up || down) {
      this.walletEl.classList.remove('up', 'down');
      void this.walletEl.offsetWidth;
      this.walletEl.classList.add(up ? 'up' : 'down');
    }
  }

  // the day wheel turns with the time of day; the time, the date and the season beside it (and the speed, if it is not x1)
  _clock(c) {
    this._lastClock = c;
    const m = /(\d{1,2}):(\d{2})/.exec(c.label || '');
    const time = m ? m[1].padStart(2, '0') + ':' + m[2] : (c.label || '--:--');
    if (this.clockEl.textContent !== time) this.clockEl.textContent = time;
    const date = String(c.label || '').split(' - ')[0];
    const key = date + '|' + (c.season_i ?? '') + '|' + (c.paused ? 'p' : c.scale);
    if (this._dateKey !== key) {
      this._dateKey = key;
      clear(this.dateEl);
      if (c.season_i !== undefined) this.dateEl.appendChild(icon(SEASON_ICON[c.season_i] || 'spring'));
      this.dateEl.appendChild(document.createTextNode(date));
      if (c.paused) this.dateEl.appendChild(h('span', { class: 'speed paused' }, 'PAUSED'));
      else if (c.scale && Math.abs(c.scale - 1) > 0.01) this.dateEl.appendChild(h('span', { class: 'speed' }, '×' + (+c.scale).toFixed(c.scale < 10 ? 1 : 0)));
    }
    if (typeof c.tod === 'number') {
      const disc = this.dayWheel.querySelector('.disc');
      if (disc) {
        // noon: the sun at the top; six in the morning: rising on the left; six at night: setting on the right
        let deg = (c.tod - 0.5) * 360;
        const prev = this._wheelDeg;
        if (prev !== undefined) { while (deg - prev > 180) deg -= 360; while (deg - prev < -180) deg += 360; }
        this._wheelDeg = deg;
        disc.style.transform = `rotate(${deg.toFixed(2)}deg)`;
      }
    }
  }

  _weather(w, clock) {
    const night = clock ? ((clock.sun ?? 1) < -0.05 || (clock.light ?? 1) < 0.22) : false;
    const ic = weatherIcon(w.label, night);
    if (this._wxIc !== ic) { this._wxIc = ic; this.wxIcon.className = 'ri ri-' + ic; }
    const label = w.label || '';
    if (this.weatherEl.textContent !== label) this.weatherEl.textContent = label;
    const temp = w.temp !== undefined ? Math.round(w.temp) + '°C' : '';
    const windy = (w.speed || 0) > 7;
    const key = temp + (windy ? 'w' : '');
    if (this._tempKey !== key) {
      this._tempKey = key;
      clear(this.tempEl);
      if (windy) this.tempEl.appendChild(icon('wind'));
      this.tempEl.appendChild(document.createTextNode((windy ? 'Windy · ' : '') + temp));
    }
  }

  // top right: the town you are in and how you stand there, what people call you, a bounty on your head
  _status(u) {
    const g = this.game;
    const tags = Object.entries(g.tags || {}).filter(([, v]) => v > 0.15).sort((a, b) => b[1] - a[1]).slice(0, 4);
    const key = [g.townName || '', g.standing || '', tags.map((t) => t[0]).join(','), Math.round(u.bounty || 0)].join('|');
    if (this._statusKey === key) return;
    this._statusKey = key;
    const st = clear(this.status);
    if (!g.townName && !tags.length && !(u.bounty > 0)) return;
    const standing = String(g.standing || '');
    const sdCls = /hero|ally|friend|honou?red|beloved|trusted|liked|welcome/.test(standing) ? 'good' : /hated|enemy|outlaw|wanted|despised|hostile|disliked/.test(standing) ? 'bad' : 'neutral';
    st.appendChild(h('div', { class: 'st-plate' },
      g.townName ? h('div', { class: 'st-town' }, icon('town'), h('span', { class: 'tn' }, g.townName), standing ? h('span', { class: 'sd ' + sdCls }, titleCase(standing)) : null) : null,
      tags.length ? h('div', { class: 'st-tags' }, tags.map(([k]) => {
        const bad = BAD_TAGS.includes(k), good = GOOD_TAGS.includes(k);
        return h('span', { class: 'tag' + (bad ? ' bad' : good ? ' good' : '') }, icon(bad ? 'brand' : good ? 'laurel' : 'scroll'), titleCase(k));
      })) : null,
      u.bounty > 0 ? h('div', { class: 'st-bounty' }, icon('bounty'), 'Bounty ' + fmtMoney(u.bounty)) : null));
  }

  // your own portrait in the tray, live (selfview.js): made once, its figure built anew when your clothes or your look
  // change (force: anew in any case). It draws itself while it can be seen - never while the tray is folded away or
  // left out of a narrow window - and as soon as it can.
  updatePortrait(force) {
    const g = this.game;
    if (!this.portraitCv) return;
    if (this.portraitName) {
      const nm = g.playerName || 'You';
      if (this.portraitName.textContent !== nm) this.portraitName.textContent = nm;
    }
    let app;
    try { app = Object.assign({}, g.playerApp(), { outfit: (g.inv && g.inv.outfit) || {} }); } catch (e) { return; }
    const key = JSON.stringify([app.sex, app.skin, app.hair, app.hairstyle, app.eye, app.form, app.fat, app.h, app.outfit]);
    if (!this.selfView) {
      try {
        this.selfView = new SelfView(this.portraitCv, g, { root: this.portraitEl, bubble: this.thought, bubbleIcon: this.thoughtIc });
      } catch (e) { console.error('portrait:', e); return; }
      if (g.hud) this.selfView.update(g.hud, this._wb ?? 1);
      force = true;
    }
    if (!force && key === this._portraitKey) return;
    this._portraitKey = key;
    try { this.selfView.setApp(app); } catch (e) { console.error('portrait:', e); }
  }

  // the game is over: your portrait stops (its frames, its figure) and the HUD, the tooltip and the drag icon leave the
  // page (the next game makes its own)
  dispose() {
    if (this.selfView) { try { this.selfView.dispose(); } catch (e) { /* gone */ } this.selfView = null; }
    window.removeEventListener('resize', this._layout);
    if (this.minimap) { this.minimap.dispose(); this.minimap = null; }
    if (this.root && this.root.style) for (const k of ['--hud-b', '--hs']) this.root.style.removeProperty(k);
    for (const el of [this.hud, this.notes, this.tooltip, this.dragIcon, this.watchEl]) if (el && el.parentNode) el.remove();       // (the notices stand on the page itself while a window is open)
  }

  updateCompass(yaw) {
    // yaw 0 faces north; heading in degrees clockwise from north
    let hd = (-yaw * 180 / Math.PI) % 360;
    if (hd < 0) hd += 360;
    // (centred on the needle: half the strip's window inside its rim, as beacon.js measures it too)
    if (!this._cHalf) this._cHalf = this.compass.clientWidth / 2;      // (measured once a layout - layout() - while shown)
    const half = this._cHalf || COMPASS_W / 2;
    this.strip.style.transform = `translateX(${(half - hd * DEG_PX).toFixed(1)}px)`;
    const deg = Math.round(hd) % 360;
    if (deg !== this._hdg) {
      this._hdg = deg;
      this.headingEl.textContent = CARD[Math.round(deg / 45) % 8] + ' ' + deg + '°';
    }
  }

  // the message line under the compass: what you are looking at (and the crosshair's colour for it)
  setTarget(text, sub, cls) {
    const key = (text || '') + '|' + (sub || '') + '|' + (cls || '');
    if (key !== this._targetKey) {
      this._targetKey = key;
      if (text) {
        clear(this.targetEl);
        this.targetEl.className = 'on ' + (cls || '');
        this.targetEl.appendChild(h('div', {}, text));
        if (sub) this.targetEl.appendChild(h('div', { class: 'sub' }, sub));
      } else this.targetEl.classList.remove('on');       // (its words fade out with it)
    }
    if (this.crosshair.className !== (cls || '')) this.crosshair.className = cls || '';
  }

  // the corner marks round it: r is [left, top, right, bottom] on the screen, in pixels - or null for none
  setBrackets(r, cls) {
    const b = this.brackets;
    if (!r) { if (!this._brOff) { this._brOff = true; b.className = 'hidden'; } return; }
    const c = 'on ' + (cls || '');
    if (this._brOff !== false || this._brCls !== c) { this._brOff = false; this._brCls = c; b.className = c; }
    const S = b.style;
    S.transform = `translate(${Math.round(r[0])}px, ${Math.round(r[1])}px)`;
    S.width = Math.round(r[2] - r[0]) + 'px'; S.height = Math.round(r[3] - r[1]) + 'px';
  }

  sleepOverlay(on) { this.sleepEl.style.opacity = on ? '0.95' : '0'; }

  clickToPlay(on) {
    if (!this._ctp) {
      this._ctp = h('div', { class: 'ctp' }, icon('mouse'), 'Click to play');
      this.hud.appendChild(this._ctp);
    }
    this._ctp.style.display = on ? '' : 'none';
  }

  // ------------------------------------------------------------------ slots
  slot(addr, item, opts = {}) {
    const el = h('div', { class: 'slot' + (opts.cls ? ' ' + opts.cls : '') + (item ? '' : ' empty-slot'), 'data-addr': addr, 'data-hint': opts.sil ? '' : opts.hint || '', title: !item && opts.sil && opts.hint ? opts.hint : null });
    if (item) for (const c of slotContent(this.game, item)) el.appendChild(c); else if (opts.sil) el.appendChild(icon(opts.sil, 'sil'));
    el.addEventListener('mousedown', (e) => {
      if (!item) return;
      e.preventDefault();
      if (e.shiftKey && e.button === 0) { this.game.link.send({ t: 'inv', op: 'quick', a: addr }); return; }
      if (opts.onclick && e.button === 0 && opts.clickOnly) { opts.onclick(e); return; }
      const n = e.button === 2 ? Math.ceil(item.n / 2) : null;
      this.drag = { addr, n, item, root: el.closest('.win') || el.closest('.panel') };   // (the tick guard watches root: a window OR a panel - the F6 panel is not a window, and drags there must survive)
      this.dragIcon.classList.remove('hidden');
      this.dragIcon.firstChild.style.backgroundImage = `url(${itemIcon(item)})`;
      this.dragIcon.lastChild.textContent = (n || item.n) > 1 ? (n || item.n) : '';
      this.dragIcon.style.left = (e.clientX - 20) + 'px'; this.dragIcon.style.top = (e.clientY - 20) + 'px';
      this.hideTip();
    });
    el.addEventListener('dblclick', () => { if (opts.ondbl && item) opts.ondbl(item); });
    el.addEventListener('mouseenter', () => { if (item && !this.drag) { this.showTip(item, undefined, el); this.sayIn(el, itemName(this.game, item) + (item.n > 1 ? ' ×' + item.n : '')); } });
    el.addEventListener('mouseleave', () => { this.hideTip(); this.sayIn(el, null); });
    return el;
  }

  // the message line in the head of a window's deck (deck()): what the mouse is on - or, with nothing to say, how things
  // are done here
  sayIn(el, text) {
    const w = el.closest && (el.closest('.win') || el.closest('.panel')), m = w && w.querySelector('.msgline');
    if (!m) return;
    m.firstChild.textContent = text || m.dataset.idle || '';
    m.classList.toggle('idle', !text);
  }

  showTip(item, extra, src) {
    clear(this.tooltip).appendChild(tooltipContent(this.game, item, extra));
    this.tooltip.classList.remove('hidden');
    this._tipSrc = src || (this.windows.length ? this.windows[this.windows.length - 1].el : null);
  }
  // beside the mouse, and always whole on the screen
  _placeTip(x, y) {
    const t = this.tooltip, w = t.offsetWidth || 300, hh = t.offsetHeight || 160;
    t.style.left = Math.max(4, x + 18 + w > window.innerWidth - 4 ? x - w - 12 : x + 18) + 'px';
    t.style.top = Math.max(4, Math.min(window.innerHeight - hh - 6, y + 14)) + 'px';
  }
  hideTip() { this.tooltip.classList.add('hidden'); this._tipSrc = null; }
}

// a deck: cells sunk in a piece of metal, its name stamped in the head of it - and, with opts.msg, a line beside the name that
// says what the mouse is on (opts.msg itself while it is on nothing); opts.extra: what else stands in the head
export function deck(title, opts, ...kids) {
  return h('div', { class: 'deck' + (opts.cls ? ' ' + opts.cls : '') },
    h('div', { class: 'dh' }, h('span', { class: 'stamp' }, title), opts.msg ? h('div', { class: 'msgline idle', 'data-idle': opts.msg }, h('span', {}, opts.msg)) : null, opts.extra || null),
    ...kids);
}

// what a piece of the kit is called in one of its looks (sentient/world/kit.py label_of), and how many looks it has
const words = (s) => String(s).replace(/_/g, ' ').replace(/^./, (c) => c.toUpperCase());
export function kitLooks(reg, b) {
  const K = reg.kit || {}, L = { mat: K.mats, color: K.dyes, food: K.foods, drink: K.drinks, goods: K.goods, pic: K.pics, trade: K.trades, book: K.books, letter: K.letters, load: K.loads, cargo: K.cargo }[b.vt];
  return b.vt === 'style' ? 1 + (K.styles || []).length * (K.classes || []).length : b.vt === 'form' ? 8 : L ? L.length : 1;
}
export function kitLabel(reg, b, v) {
  const K = reg.kit || {}, at = (l) => (l && l[v] !== undefined ? words(Array.isArray(l[v]) ? l[v][0] : l[v]) : null); if (b.vt === 'style') { if (!v) return b.label; const n = K.classes.length; return `${K.classes[(v - 1) % n]} ${K.style_labels[Math.floor((v - 1) / n)]} ${b.label}`; }
  if (b.vt === 'mat') return K.mats[v] ? `${K.mats[v][1]} ${b.label}` : b.label; if (b.vt === 'color') return at(K.dyes) ? `${at(K.dyes)} ${b.label}` : b.label;
  if (b.vt === 'food' || b.vt === 'drink' || b.vt === 'book') return at({ food: K.foods, drink: K.drinks, book: K.books }[b.vt]) || b.label;
  const t = at({ goods: K.goods, pic: K.pics, trade: K.trades, letter: K.letters, load: K.loads, cargo: K.cargo }[b.vt]); return t && !(v === 0 && (b.vt === 'load' || b.vt === 'cargo')) ? `${b.label} (${t})` : b.vt === 'form' && v ? `${b.label} ${v + 1}` : b.label;
}
export function itemName(game, it) {
  if (!it) return '';
  if (it.name && (it.k.startsWith('cloth:') || it.author || it.k === 'deed' || it.w || it.look || it.v)) return it.name;
  const d = game.reg.items[it.k];
  return d ? d.name : it.k;
}

export function slotContent(game, it) {
  const out = [h('div', { class: 'icon', style: { backgroundImage: `url(${itemIcon(it)})` } })];
  if (it.n > 1) out.push(h('span', { class: 'cnt' }, it.n));
  const d = game.reg.items[it.k];
  const dur = d && d.tool ? d.tool.dur : it.w && it.w.st ? it.w.st.dur : null;
  if (it.w && it.w.st) {
    // the arsenal: a rarity tint behind the icon, rounds in the magazine (or charges in the battery)
    out[0].style.setProperty('--rar', RARITY_COL[it.w.r] || '#8c90a1');
    out[0].classList.add('rar');
    if (it.w.st.mag && it.w.st.ammo) out.push(h('span', { class: 'cnt' + ((it.ld || 0) > 0 ? '' : ' none') }, String(it.ld || 0)));
  }
  if (it.d !== undefined && dur) {
    const f = clamp(it.d / dur);
    if (f < 0.999) out.push(h('div', { class: 'dur' }, h('div', { style: { width: (f * 100) + '%', background: f > 0.5 ? '#04d4a0' : f > 0.2 ? '#ffb84a' : '#e2143a' } })));
  }
  if (it.k.startsWith('cloth:') && it.q > 1) out.push(h('span', { class: 'qual', style: { color: ['', '#01febd', '#a8e08c', '#ffb84a', '#ff7a4a', '#ff3a5a'][it.q] } }, 'Q' + it.q));
  return out;
}

const QUAL = ['', 'New', 'Good', 'Worn', 'Shabby', 'Filthy & torn'];

const RARITY_COL = ['#b9cfc9', '#1fe08c', '#4fb4ff', '#b98cff', '#ffae3c'];
const RARITY_NAME = ['Common', 'Uncommon', 'Rare', 'Epic', 'Legendary'];
const DT_NAME = { bullet_lo: 'ballistic', bullet_hi: 'high-velocity', pellet: 'buckshot', kinetic: 'kinetic', plasma: 'plasma', shock: 'electric shock',
  whip: 'lash', cut: 'slashing', chop: 'hacking', pierce: 'piercing', blunt: 'blunt', burn: 'fire', cryo: 'cryo', toxin: 'corrosive', neural: 'neural' };
const AMMO_NAME = { ammo_pistol: 'Pistol Rounds', ammo_rifle: 'Rifle Rounds', ammo_heavy: 'Heavy Rounds', shell: 'Shotgun Shells', ammo_scrap: 'Scrap Slugs',
  lead_shot: 'Lead Shot', cartridge: 'Cartridges', cell_energy: 'Energy Cells', lumen_cell: 'Lumen Cells', rail_slug: 'Rail Slugs', battery_pack: 'Shock Batteries' };

// the arsenal's card: rarity, maker, the numbers that matter for its kind, its traits, its element, its flavour
function weaponCard(game, it, box) {
  const w = it.w, st = w.st || {};
  const col = RARITY_COL[w.r] || '#b9cfc9';
  box.firstChild.style.color = col;
  box.appendChild(h('div', { class: 'tt-cat', style: { color: col } }, `${RARITY_NAME[w.r] || ''} ${titleCase((w.a || '').replace('shockstick', 'shock stick'))}`));
  box.appendChild(h('div', { class: 'tt-line muted' }, w.mf || ''));
  const row = (a, b, c) => h('div', { class: 'tt-line tt-row' }, h('span', { class: 'tt-k' }, a + ' '), b + (c ? ' ' : ''), c ? h('span', { class: 'muted' }, c) : '');
  const melee = !st.rng;
  box.appendChild(row('Damage', String(Math.round(st.dmg * 10) / 10) + (st.pel > 1 ? ' ×' + st.pel : ''), DT_NAME[st.dt] || st.dt));
  if (melee) {
    box.appendChild(row('Speed', (Math.round((st.spd || 1) * 100) / 100) + '/s', 'reach ' + Math.round((st.reach || 2.5) * 10) / 10 + ' m'));
    if (w.a === 'shockstick') box.appendChild(row('Charge', `${it.ld ?? st.mag}/${st.mag}`, 'power ' + Math.round((st.shk || 0.5) * 100) + '%'));
  } else {
    box.appendChild(row('Rate', (Math.round(st.rof * 10) / 10) + '/s', st.auto ? 'automatic' : 'semi-automatic'));
    box.appendChild(row('Magazine', `${it.ld ?? 0}/${st.mag}`, 'reload ' + Math.round(st.rl * 10) / 10 + ' s'));
    box.appendChild(row('Accuracy', String(Math.round(100 * Math.exp(-(st.spr || 1) / 6))), 'range ' + Math.round(st.rng) + ' m'));
  }
  if (st.ammo) {
    const n = game.inv && game.inv.slots ? game.inv.slots.reduce((c, s) => c + (s && s.k === st.ammo ? s.n : 0), 0) : 0;
    // (an energy cell is several shots, a battery pack a prod's whole charge)
    const each = w.a === 'shockstick' ? ', each a full charge' : st.per > 1 ? `, ${st.per} shots each` : '';
    box.appendChild(row('Ammo', AMMO_NAME[st.ammo] || st.ammo, `(${n} carried${each})`));
  }
  if (w.el) box.appendChild(h('div', { class: 'tt-line', style: { color: w.pc || '#6bf0f9' } }, titleCase(w.el) + ' element'));
  for (const t of (w.tr || [])) box.appendChild(h('div', { class: 'tt-line tt-good' }, '+ ' + titleCase(t)));
  if (w.fl) box.appendChild(h('div', { class: 'tt-line tt-say' }, '"' + w.fl + '"'));
  box.appendChild(h('div', { class: 'tt-line muted' }, `Weight ${st.wt} kg` + (it.d !== undefined ? ` — condition ${Math.round(100 * it.d / (st.dur || 1))}%` : '')));
  box.appendChild(h('div', { class: 'tt-line tt-val' }, icon('purse'), 'Value ' + fmtMoney(it.value || 0)));
}

export function tooltipContent(game, it, extra) {
  const d = game.reg.items[it.k];
  const box = h('div');
  box.appendChild(h('div', { class: 'tt-name' }, itemName(game, it) + (it.n > 1 ? ' ×' + it.n : '')));
  if (it.w && it.w.st) {
    weaponCard(game, it, box);
    if (it.fav) box.appendChild(h('div', { class: 'tt-line tt-fav' }, icon('star'), 'A treasured possession'));
    if (extra) box.appendChild(extra);
    return box;
  }
  if (it.look && (it.k === 'android_head' || it.k === 'android_part') && game.androids) {
    game.androids.card(it, box);                               // (a head, a limb: how it is - android/panel.js)
    if (extra) box.appendChild(extra);
    return box;
  }
  if (it.k.startsWith('cloth:')) {
    const t = game.reg.clothes[it.k.split(':')[1]];
    box.appendChild(h('div', { class: 'tt-cat' }, 'Clothing — ' + titleCase(it.slot || (t && t.slot) || '')));
    box.appendChild(h('div', { class: 'tt-line' }, 'Condition: ' + (QUAL[it.q || 1] || '')));
    if (it.pat && it.pat !== 'solid') box.appendChild(h('div', { class: 'tt-line' }, 'Pattern: ' + it.pat));
    box.appendChild(h('div', { class: 'tt-line muted' }, 'Selling or trading lowers its condition by one step.'));
  } else if (d) {
    box.appendChild(h('div', { class: 'tt-cat' }, titleCase(d.cat)));
    if (d.tool) box.appendChild(h('div', { class: 'tt-line' }, `Tool: ${d.tool.kind} (tier ${d.tool.tier})` + (it.d !== undefined ? ` — ${it.d}/${d.tool.dur}` : '')));
    if (d.weapon) box.appendChild(h('div', { class: 'tt-line' }, `Damage ${d.weapon.dmg} ${d.weapon.type}, reach ${d.weapon.reach}` + (d.weapon.ammo ? `, ammo: ${game.reg.items[d.weapon.ammo]?.name || d.weapon.ammo}` : '')));
    if (d.food) box.appendChild(h('div', { class: 'tt-line' }, `Nutrition ${d.food.nutrition || 0}, water ${d.food.hydration || 0}` + (d.food.alcohol ? `, alcohol ${Math.round(d.food.alcohol * 100)}%` : '')));
    if (d.potion) box.appendChild(h('div', { class: 'tt-line' }, 'Effects: ' + (d.potion.effects || []).map((e) => e[0].replace(/_/g, ' ')).join(', ')));
    if (d.seed) box.appendChild(h('div', { class: 'tt-line' }, 'Plant on ' + (d.seed.plant === 'crop' ? 'tilled farmland' : 'soil') + ' (right click).'));
    if (d.tags && d.tags.length) box.appendChild(h('div', { class: 'tt-line muted' }, d.tags.slice(0, 6).join(', ')));
    box.appendChild(h('div', { class: 'tt-line tt-val' }, icon('purse'), 'Value ' + fmtMoney(d.value * (it.n || 1))));
  }
  if (it.g) box.appendChild(h('div', { class: 'tt-line tt-gene' }, icon('dna'), 'Carries a genome — breedable'));
  if (it.author) box.appendChild(h('div', { class: 'tt-line muted' }, 'by ' + it.author));
  if (it.text) box.appendChild(h('div', { class: 'tt-line tt-say' }, it.text.slice(0, 140) + (it.text.length > 140 ? '…' : '')));
  if (it.fav) box.appendChild(h('div', { class: 'tt-line tt-fav' }, icon('star'), 'A treasured possession'));
  if (extra) box.appendChild(extra);
  return box;
}

export function keyHint(game, action) {
  const k = game.settings.controls.keys[action] || [];
  return k.filter(Boolean).map(keyName).join(' / ');
}
