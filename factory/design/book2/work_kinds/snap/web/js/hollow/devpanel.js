// The Hollow's device panel (docs/hollow.md "The device panel"; CONTROLS 2, 5 and 6.3; CLIENT 9; integration P-3): right-
// click or E on a device's anchor or console, or "Device" in a held captive's menu. Docked on the right with the world
// still in view, like the Display Stand's (displaymenu.js).
//
// devicePanel(game, m) renders what the server sends:
//  * a panel v2 spec (hdev_open with pv 2: CONTROLS' protocol, verbatim - no adapter) through DevicePanel: the hive's
//    instrument in black chitin and bone - a header (the device's name in the Hollow's glyphs with its translation, its
//    state and the deck's power, its own gauge, who is held, for how long and doing what), the tabs Held, Machine, Hive,
//    Tamper, Looks and Find, a result line and the foot. It is built once per spec signature and updated in place: the
//    live values (hdev_live, twice a second) set each widget (widgets.js), a refresh with the same sig changes values
//    only, and a new sig rebuilds what changed - keeping the tab, the place in focus, the scroll, a dial being dragged,
//    an armed key and a hold in progress. Acts go out as hdev_act {pos, a, slot, arg, ph, rid} and every answer
//    (hdev_result) is shown on the result line; dials send once, on release; holds go down, then up (or cancel);
//    focus and tab changes go out as hdev_focus (debounced); cosmetics as hdev_cfg (160 ms, and once on release),
//    presets as hdev_preset, the census as hdev_find (hdev_found back), Mark as the map's own map_marker.
//  * a v1 spec (wave 0's panel_spec: no pv) through LegacyPanel, today's layout: what the device is and does, the
//    hive's power and the device's own state, each occupant's condition, the actions the server offers (freeing her asks
//    for a second click within 3 s), the cosmetic settings - kept until every kind's panel is v2 (WP-21).
// Either closes itself beyond 9 m, when the device goes or when you die; closing tells the server (hdev_close).
import { h, panel, clear } from '../util.js';
import { icon } from '../icons.js';
import { itemIcon as spriteIcon } from '../sprites.js';
import * as PM from './panel_math.js';
import { makeWidget, ensureStyle as ensureStyleV2, glyphLine, pict, toneCol, unwrap, fin, fmt, logOnce, setServerRt, CLASSES } from './widgets.js';
const SEND_MS = 160;          // at most one settings message this often while a control is dragged
const CLOSE_R = 9;            // the panel closes when you are farther than this from the device
const ARM_MS = 3000;          // a free action waits this long for its second click
const STYLE_ID = 'hdev-panel-style';

// what each device is for, in a line or two
const DESC = {
  berth: 'A stasis pod in the hive\'s rack. Whoever lies in it is held in a cold sleep: nothing about her changes while the pod runs. If the hive\'s power fails, the pod fails and she wakes inside it.',
  frame: 'Clamps a woman upright and draws her blood up into the Lumen Gland, which keeps the plasma and grows a gem from it; the rest flows back. Long sessions leave her pale, cold and faint.',
  cocoon: 'Stands her before an upright back-shell of ribbed amber resin and holds her still in cold bands of it - at her hips, her shins and her upper arms, her face and her front free. The resin leaches the minerals from her bones and grows them into crystal geodes on its flanks and crown over days.',
  loom: 'A crowned worker sits here with her forearms in graft sleeves that move her hands, assembling the hive\'s parts.',
  memory: 'Fine contact filaments resting on her hair read out what she knows - her town, its roads, the faces of her kin - for the hive\'s use.',
  cradle: 'A chrysalis that sedates and mends. The newly taken are calmed in it; the hurt and the drained recover.',
  organ: 'She is made to hum into the organ\'s pipes. The chord carries the hive\'s will far afield; fighting it breaks the chord.',
  dynamo: 'Crowned captives walk the great wheel. Its turning powers the hive; jam it and every device falters.',
  maw: 'The hive\'s intake, an arch of fused ribs like a jaw: what is in her pockets goes into its tray, a pale light scans her, and a band of black chitin closes round her left wrist - the hive\'s tally of her.',
  echo: 'A bell of dark glass over a low bone seat. The resonator plate resting at the side of her jaw makes her speak, and the bell keeps her voice for the Masks to call with.',
  vine: 'Grey-green gel weeps from its pods: the captives\' only food and water.',
  skinvat: 'Grows the faces the Masks wear.',
  rest: 'Where the Hollow stand to regenerate.',
  nexus: 'The Cantor\'s dais: the centre of the hive, where its will is decided.',
};
// what she is doing (hold.m), in words
const MODE_WORDS = {
  struggle: 'Struggling against the restraints', panic: 'Panicking', plead: 'Pleading to be let go', call: 'Calling out for help',
  defiant: 'Defiant', endure: 'Enduring it, jaw set', watch: 'Watching, wide-eyed', talk: 'Talking', sag: 'Sagging, worn out',
  despair: 'In despair', doze: 'Dozing', limp: 'Hanging limp', engaged: 'Held fast', dream: 'Dreaming in stasis', faint: 'Fainting',
  count: 'Counting under her breath to stay calm', claustro: 'Panicking, held too tight', listen: 'Listening',
  shield: 'Holding a memory back', drift: 'Drifting, murmuring', relive: 'Reliving something', haze: 'Fighting the haze',
  calm: 'Flat and calm, drugged', hum: 'Humming as she is made to', break: 'Breaking the chord', speak: 'Speaking as she is made to',
  silence: 'Holding her silence', work: 'Working, her hands not her own', resist: 'Resisting the crown', walk: 'Walking the wheel',
  slump: 'Slumped, driven on', terror: 'Terrified',
};
// ... and as a kind of its own has it (the server's words, captive_mind.WORDS): the echo seated under its bell, the Maw's
// search, the Memory Loom's filaments, the Lithic Cocoon's bands. Keyed by the mode her snapshot carries (hold.m), which is
// not always the mind's own: captive_mind.SPEC shows a mode by its first field, so the echo's rage arrives as 'struggle', a
// cocoon captive's calling as 'call' and her numbness as 'drift' (the people suite, and the panel client suite for the
// cocoon, check every mode of these kinds against the server's tables)
const KIND_WORDS = {
  'echo.speak': 'Made to speak', 'echo.silence': 'Holding her voice back', 'echo.struggle': 'Raging at the bell',
  'echo.despair': 'Weeping under the bell',
  'maw.terror': 'Rigid with terror', 'maw.struggle': 'Struggling in the arch',
  'memory.shield': 'Shielding her home from the filaments', 'memory.panic': 'Panicking under the filaments',
  'memory.plead': 'Begging it to stop', 'memory.relive': 'Reliving what it reads', 'memory.drift': 'Drifting, emptied',
  'memory.despair': 'Weeping under the halo',
  'cocoon.claustro': 'Panicking in the bands', 'cocoon.endure': 'Holding still in the bands',
  'cocoon.call': 'Calling to anyone who can hear', 'cocoon.plead': 'Begging to be cut loose',
  'cocoon.listen': 'Listening to the crystals grow behind her', 'cocoon.drift': 'Gone numb and far away',
  'cocoon.despair': 'Weeping in the bands',
};
// the device's own meter for its occupant: [vit key, label, colour, the warning and when it shows] (the frame's is the
// deficit itself - vit.deficit, dev_frame.vitals - and it warns from the Cantor's rotation at 0.55; vit.plasma is what is left)
const OWN = {
  frame: ['deficit', 'Plasma deficit', '#ffb347', 'dangerous', (v) => v >= 0.55], cocoon: ['bone', 'Bone', '#e8dcc0', 'brittle', (v) => v < 0.75],
  cradle: ['hush', 'Hush', '#b388ff', 'deep', (v) => v > 0.75], loom: ['energy', 'Energy', '#79e07a', 'exhausted', (v) => v < 0.25],
  dynamo: ['energy', 'Energy', '#79e07a', 'exhausted', (v) => v < 0.25],
};
const IMG_WORDS = { town: 'her town', face: 'a face', road: 'a road', map: 'a map', home: 'her home', kin: 'her kin', river: 'a river' };
// an occupant's failing vital (the server's vital floor has eased the device: docs/hollow.md "The safety layer")
const FAIL_WORDS = { blood: 'blood loss', water: 'thirst', food: 'hunger', air: 'breath', cold: 'cold', heat: 'fever' };

const own = (o, k) => o && Object.prototype.hasOwnProperty.call(o, k) ? o[k] : undefined;
// what she is doing in words, from the device's kind and her snapshot's mode (hold.m): the kind's own words, else the mode's
export function doingWords(dev, mode) { return own(KIND_WORDS, dev + '.' + mode) || own(MODE_WORDS, mode); }
const pct = (v) => Math.round(v * 100) + '%';
const num = (v) => (typeof v === 'number' && Number.isFinite(v) ? v : null);
const c01 = (v) => Math.max(0, Math.min(1, v));

// the panel for a spec: v2 (pv 2) or the v1 legacy layout
export function devicePanel(game, m) { return isV2(m) ? new DevicePanel(game, m) : new LegacyPanel(game, m || {}); }
const isV2 = (m) => !!(m && typeof m === 'object' && m.pv === 2);

// ==================================================================================================== the v1 layout
class LegacyPanel {
  constructor(game, m) {
    ensureStyle();
    this.game = game;
    this.kind = 'hdev';
    this.pos = (Array.isArray(m.pos) ? m.pos : [0, 0, 0]).map((v) => Math.floor(Number(v)) || 0);
    this.dev = String(m.kind || '');
    this.v = -1;
    this.cfg = {};
    this.ctl = {};                 // cfg key -> {el, out, set(v)}
    this.dragKey = null;           // the control the pointer is holding (an echo never moves it)
    this.pending = {};
    this.sendT = 0;
    this.timer = null;
    this.tickT = 0;
    this.closed = false;
    this.arm = null;               // the free action asking for its second click: {btn, txt, label, t}
    this.el = panel(m.label || 'Device', { id: 'hdev-panel', icon: 'station' });
    this.el.body.classList.add('hdp-body');
    this.descEl = h('div', { class: 'hdp-desc' });
    this.stateEl = h('div', { class: 'hdp-state' });
    this.occEl = h('div', { class: 'hdp-occs' });
    this.actEl = h('div', { class: 'hdp-acts' });
    this.fieldsEl = h('div', { class: 'hdp-fields' });
    this.fieldSec = h('div', { class: 'hdp-section' }, h('div', { class: 'hdp-st' }, icon('spark'), 'Settings'), this.fieldsEl);
    this.el.body.append(this.descEl, this.stateEl, this.occEl, this.actEl, this.fieldSec,
      h('div', { class: 'hdp-foot' }, h('div', { class: 'grow' }), h('button', { class: 'btn', onclick: () => this._close() }, icon('close'), 'Close')));
    this.refresh(m);
  }

  samePos(p) { return Array.isArray(p) && p.length >= 3 && Math.floor(p[0]) === this.pos[0] && Math.floor(p[1]) === this.pos[1] && Math.floor(p[2]) === this.pos[2]; }

  // ------------------------------------------------------------------------------------------- what the server says
  // hdev_open (opened, or opened again): everything
  refresh(m) {
    if (!m || this.closed) return;
    if (isV2(m)) { swapPanel(this, m); return; }            // (the server speaks panel v2 now: the v2 renderer takes over)
    if (m.label) this.el.setTitle(String(m.label));
    if (m.kind) this.dev = String(m.kind);
    this.st = m.st && typeof m.st === 'object' ? m.st : {};
    this.pw = num(m.pw) === null ? 1 : c01(m.pw);
    if (Number.isFinite(Number(m.v))) this.v = Number(m.v);
    this.occ = Array.isArray(m.occ) ? m.occ : [];
    this.actions = Array.isArray(m.actions) ? m.actions.filter((a) => a && typeof a.a === 'string') : [];
    this.fields = Array.isArray(m.fields) ? m.fields.filter((f) => f && typeof f.k === 'string') : [];
    const cfg = m.cfg && typeof m.cfg === 'object' ? m.cfg : {};
    for (const f of this.fields) if (!(f.k in cfg) && f.value !== undefined) cfg[f.k] = f.value;
    this._takeCfg(cfg);
    this.descEl.textContent = own(DESC, this.dev) || 'A device of the Hollow.';
    this._state();
    this._occupants();
    this._actions();
    this._fields();
  }

  // hdev_state: the device's tile changed (any browser's settings, its state, its occupants, the hive's power)
  onState(m) {
    if (!m || this.closed || !this.samePos(m.pos)) return;
    if (m.gone || m.tile === null) { this.gone = true; this._close(); return; }
    const t = m.tile;
    if (!t || typeof t !== 'object') return;
    if (Number.isFinite(Number(t.v)) && this.v >= 0 && Number(t.v) < this.v) return;      // (a late, older state)
    if (Number.isFinite(Number(t.v))) this.v = Number(t.v);
    if (t.st && typeof t.st === 'object') this.st = t.st;
    if (num(t.pw) !== null) this.pw = c01(t.pw);
    if (t.cfg && typeof t.cfg === 'object') { this._takeCfg(t.cfg); this._setControls(); }
    // somebody put in or taken out: her block follows (the server's next hdev_open brings her condition)
    if (Array.isArray(t.occ)) {
      const ids = this.occ.map((o) => (o ? o.id : null)).join(',');
      if (t.occ.map((id) => id || null).join(',') !== ids) {
        const was = new Map(this.occ.filter(Boolean).map((o) => [o.id, o]));
        this.occ = t.occ.map((id, i) => (id ? was.get(id) || { slot: i, id, name: this._nameOf(id) } : null));
        this._occupants();
        this._actions();                                                   // (the actions for each place go back into its block)
      }
    }
    this._state();
  }

  // the cfg as shown: what this panel has changed but not yet sent, and the control being dragged, keep their values
  _takeCfg(cfg) {
    for (const k in cfg) if (k !== this.dragKey && !(k in this.pending)) this.cfg[k] = cfg[k];
  }

  // ------------------------------------------------------------------------------------------- building it
  // the hive's power and the device's own state, as rows
  _state() {
    const rows = [];
    const p = this.pw;
    rows.push(this._meter('Hive power', p, p < 0.3 ? '#ff5a48' : '#79e07a', pct(p) + (p < 0.3 ? ' · failing' : ''),
      'The hive\'s power: as it fails its devices falter, its pods open and its belts stop'));
    const st = this.st || {}, on = st.on !== false && st.on !== 0;
    const line = (k, v) => rows.push(h('div', { class: 'hdp-kv' }, h('span', { class: 'hdp-k' }, k), h('span', { class: 'hdp-v' }, v)));
    const n = (k) => num(st[k]);
    switch (this.dev) {
      case 'berth': line('Stasis', on ? 'holding' : 'off'); if (n('fog') !== null) line('Mist', pct(c01(n('fog')))); break;
      case 'frame': {
        line('Draw', on && (n('flow') || 0) > 0 ? 'drawing (' + pct(c01(n('flow'))) + ')' : 'stopped');
        if (n('gem') !== null) line('Gem', pct(c01(n('gem'))) + ' grown' + (typeof st.gk === 'string' ? ' · ' + st.gk.replace(/^gem_/, '') : ''));
        break;
      }
      case 'cocoon': line('Growth', pct(c01(n('grow') || 0))); line('Crystals', String(Math.max(0, Math.round(n('cr') || 0))) + ' clusters'); break;
      case 'cradle': line('Hush', on ? 'breathing its vapour' : 'still'); break;
      case 'organ': {
        line('Hum', pct(c01(n('hum') || 0)) + ' · ' + Math.max(0, Math.round(n('n') || 0)) + ' voice' + (Math.round(n('n') || 0) === 1 ? '' : 's'));
        line('Chord', (n('brk') || 0) > 0.05 ? 'breaking (' + pct(c01(n('brk'))) + ')' : 'whole');
        break;
      }
      case 'dynamo': line('Wheel', Math.abs(n('spin') || 0) > 0.02 ? (n('spin')).toFixed(2) + ' rad/s' : 'still'); line('Walking', String(Math.max(0, Math.round(n('n') || 0)))); break;
      case 'maw': line('Maw', st.busy ? 'at work: search, scan, band' : 'still'); break;
      case 'echo': line('Bell', on && st.on ? 'she is made to speak' : 'quiet'); break;
      case 'memory': {
        const im = Array.isArray(st.img) ? st.img.map((x) => own(IMG_WORDS, x) || 'something she will not give up') : [];
        line('Reading', on && im.length ? im.join(', ') : on ? 'nothing yet' : 'still');
        break;
      }
      case 'vine': line('Pods', pct(c01(n('pods') === null ? 0.5 : n('pods'))) + ' full'); break;
      case 'skinvat': line('Skin', pct(c01(n('grow') || 0)) + ' grown'); break;
      default: break;
    }
    clear(this.stateEl).append(...rows);
  }

  _occupants() {
    clear(this.occEl);
    this.occBlocks = [];
    const list = this.occ || [];
    if (!list.some(Boolean)) {
      this.occEl.appendChild(h('div', { class: 'hdp-occ hdp-empty' }, h('div', { class: 'hdp-doing muted' }, list.length > 1 ? 'Every place here is empty.' : 'Nobody is held here.')));
      return;
    }
    list.forEach((o, i) => {
      if (!o) {
        if (list.length > 1) this.occEl.appendChild(h('div', { class: 'hdp-occ hdp-empty' }, h('div', { class: 'hdp-doing muted' }, 'Place ' + (i + 1) + ': empty')));
        return;
      }
      const vit = o.vit && typeof o.vit === 'object' ? o.vit : {};
      const doing = h('div', { class: 'hdp-doing' });
      const blk = h('div', { class: 'hdp-occ', 'data-slot': String(num(o.slot) ?? i) },
        h('div', { class: 'hdp-name' }, String(o.name || this._nameOf(o.id) || 'Someone')), doing);
      const meters = [];
      const hp = num(vit.hp);
      if (hp !== null) meters.push(this._meter('Health', c01(hp > 1 ? hp / 100 : hp), '#ff8a65', pct(c01(hp > 1 ? hp / 100 : hp))));
      if (num(vit.blood) !== null) meters.push(this._meter('Blood', c01(vit.blood), '#e0303c', pct(c01(vit.blood)), 'How much of her blood she still has'));
      if (num(vit.fear) !== null) meters.push(this._meter('Fear', c01(vit.fear), '#ffb347', fearWord(c01(vit.fear))));
      if (num(vit.conscious) !== null) meters.push(this._meter('Conscious', c01(vit.conscious), '#62d3e6', wakeWord(c01(vit.conscious))));
      const ow = own(OWN, this.dev);
      if (ow && num(vit[ow[0]]) !== null) {
        const v = c01(vit[ow[0]]);
        meters.push(this._meter(ow[1], v, ow[2], pct(v) + (ow[4](v) ? ' · ' + ow[3] : '')));
      }
      blk.append(...meters);
      if (typeof o.failing === 'string' && o.failing)
        blk.appendChild(h('div', { class: 'hdp-fail' }, 'Her body is failing (' + (own(FAIL_WORDS, o.failing) || 'her body') + '): the device has eased and the hive is to move her.'));
      const acts = h('div', { class: 'hdp-acts in' });
      blk.appendChild(acts);
      this.occEl.appendChild(blk);
      this.occBlocks.push({ id: o.id, slot: num(o.slot) ?? i, mode: o.mode, words: o.words, doing, acts });
      this._doing(this.occBlocks[this.occBlocks.length - 1]);
    });
  }

  // what she is doing: the server's words, else her mode from her newest snapshot (followed live in tick)
  _doing(b) {
    const e = this.game.entities && this.game.entities.map && b.id ? this.game.entities.map.get(b.id) : null;
    const hold = e && e.last && e.last.hold;
    const mode = hold && typeof hold.m === 'string' ? hold.m : b.mode;
    let words = mode !== b.mode || !b.words ? doingWords(this.dev, mode) : b.words;
    if (!words) words = typeof mode === 'string' && mode ? mode[0].toUpperCase() + mode.slice(1) : '';
    if (e && e.last && !hold) words = 'No longer held here';
    if (b.doing.textContent !== words) b.doing.textContent = words;
  }

  _actions() {
    // (a free asking for its second click stays armed through a refresh that still offers it: the server re-sends the
    // whole v1 panel after every act and push, which must not quietly take the question back)
    const was = this.arm && this.arm.until > performance.now() ? { key: this.arm.key, until: this.arm.until } : null;
    clear(this.actEl);
    for (const b of this.occBlocks || []) clear(b.acts);
    this._disarm();
    let general = 0;
    for (const a of this.actions) {
      const slot = num(a.slot);
      const blk = slot !== null && (this.occBlocks || []).find((b) => b.slot === slot);
      const txt = h('span', {}, String(a.label || a.a));
      const enabled = a.enabled !== false;
      const btn = h('button', { class: 'btn small' + (a.a === 'free' ? ' danger' : ''), 'data-a': a.a, disabled: !enabled, title: enabled ? '' : String(a.why || '') },
        icon(a.a === 'free' ? 'door' : a.a === 'halt' ? 'pause' : a.a === 'jam' ? 'lock' : 'hand'), txt);
      btn.addEventListener('click', () => this._act(a, btn, txt));
      const cell = h('div', { class: 'hdp-act' }, btn, !enabled && a.why ? h('div', { class: 'hdp-why' }, String(a.why)) : null);
      if (blk) blk.acts.appendChild(cell);
      else { this.actEl.appendChild(cell); general++; }
      if (was && enabled && a.a === 'free' && was.key === 'free|' + (slot ?? '-')) this._armOn(btn, txt, was.key, was.until);
    }
    this.actEl.style.display = general ? '' : 'none';
  }

  _fields() {
    // the same settings as shown: their values only (a slider being dragged is never replaced under the pointer)
    const fkey = JSON.stringify(this.fields.map((f) => [f.k, f.type, f.label, f.min, f.max, f.step]));
    if (fkey === this.fkey && Object.keys(this.ctl).length) { this._setControls(); return; }
    this.fkey = fkey;
    clear(this.fieldsEl);
    this.ctl = {};
    for (const f of this.fields) {
      const k = f.k, label = String(f.label || k);
      if (f.type === 'color') {
        const c = h('input', { type: 'color', 'data-k': k });
        const out = h('span', { class: 'hdp-v mono' });
        const val = () => (/^#[0-9a-fA-F]{6}$/.test(c.value) ? c.value.toLowerCase() : null);
        c.addEventListener('input', () => { const v = val(); if (v) { this.dragKey = k; this._edit(k, v, false); } });
        c.addEventListener('change', () => { const v = val(); this.dragKey = null; if (v) this._edit(k, v, true); });
        this.fieldsEl.appendChild(h('div', { class: 'hdp-row' }, h('span', { class: 'hdp-l' }, label), h('div', { class: 'hdp-ctl' }, c), out));
        this.ctl[k] = { el: c, set: (v) => { if (typeof v === 'string' && /^#[0-9a-fA-F]{6}$/.test(v)) { c.value = v.toLowerCase(); out.textContent = v.toLowerCase(); } } };
      } else if (f.type === 'range') {
        const lo = num(f.min) ?? 0, hi = num(f.max) ?? 1, step = num(f.step) > 0 ? num(f.step) : 0.01;
        const dec = (String(step).split('.')[1] || '').length;                // (values on the step, without float noise)
        const r = h('input', { type: 'range', min: lo, max: hi, step, 'data-k': k });
        const out = h('span', { class: 'hdp-v' });
        const fmt = (v) => (hi <= 1 && lo >= 0 ? pct(v) : Number(v).toFixed(dec));
        const read = () => { const v = Math.min(hi, Math.max(lo, Number(r.value))); return +(Math.round(v / step) * step).toFixed(dec); };
        r.addEventListener('pointerdown', () => { this.dragKey = k; });
        r.addEventListener('input', () => { this.dragKey = k; const v = read(); out.textContent = fmt(v); this._edit(k, v, false); });
        r.addEventListener('change', () => { this.dragKey = null; const v = read(); out.textContent = fmt(v); this._edit(k, v, true); });
        r.addEventListener('pointerup', () => { if (this.dragKey === k) this.dragKey = null; });
        r.addEventListener('blur', () => { if (this.dragKey === k) this.dragKey = null; });
        this.fieldsEl.appendChild(h('div', { class: 'hdp-row' }, h('span', { class: 'hdp-l' }, label), r, out));
        this.ctl[k] = { el: r, set: (v) => { if (num(v) !== null) { r.value = v; out.textContent = fmt(v); } } };
      } else if (f.type === 'check') {
        const c = h('input', { type: 'checkbox', 'data-k': k });
        c.addEventListener('change', () => this._edit(k, !!c.checked, true));
        this.fieldsEl.appendChild(h('div', { class: 'hdp-row' }, h('span', { class: 'hdp-l' }, label), h('div', { class: 'hdp-ctl' }, c), h('span', { class: 'hdp-v' })));
        this.ctl[k] = { el: c, set: (v) => { c.checked = !!v; } };
      }
    }
    this.fieldSec.style.display = Object.keys(this.ctl).length ? '' : 'none';
    this._setControls();
  }

  _setControls() {
    for (const k in this.ctl) if (k !== this.dragKey && k in this.cfg) this.ctl[k].set(this.cfg[k]);
  }

  // a meter: label, bar, value in words
  _meter(label, v, col, text, tip) {
    const fill = h('div', { class: 'hdp-fill', style: { width: Math.round(c01(v) * 100) + '%', background: col } });
    return h('div', { class: 'hdp-meter', title: tip || '' }, h('span', { class: 'hdp-ml' }, label), h('div', { class: 'hdp-bar' }, fill), h('span', { class: 'hdp-mv' }, text));
  }

  _nameOf(id) {
    const e = id && this.game.entities && this.game.entities.map ? this.game.entities.map.get(id) : null;
    return e && e.last && e.last.name ? String(e.last.name) : null;
  }

  // ------------------------------------------------------------------------------------------- changing things
  _act(a, btn, txt) {
    if (this.closed || btn.disabled) return;
    if (a.a === 'free') {
      // freeing her asks first: the button asks again ("Unclamp her?") for 3 s, and a second click does it
      if (!this.arm || this.arm.btn !== btn) {
        this._disarm();
        this._armOn(btn, txt, 'free|' + (num(a.slot) ?? '-'), performance.now() + ARM_MS);
        return;
      }
      this._disarm();
    }
    this._flush(true);
    this.game.link.send({ t: 'hdev_act', pos: this.pos.slice(), a: a.a, slot: num(a.slot) ?? null });
  }

  _armOn(btn, txt, key, until) {
    this.arm = { btn, txt, label: txt.textContent, key, until };
    txt.textContent = this.arm.label.replace(/[.?!]*$/, '') + '?';
    btn.classList.add('armed');
    this.arm.t = setTimeout(() => this._disarm(), Math.max(0, until - performance.now()));
  }

  _disarm() {
    const a = this.arm;
    this.arm = null;
    if (!a) return;
    clearTimeout(a.t);
    a.txt.textContent = a.label;
    a.btn.classList.remove('armed');
  }

  // a setting changed here: shown at once on the device (its preview), sent - throttled while dragging
  _edit(k, v, final) {
    if (this.closed) return;
    this.cfg[k] = v;
    this.pending[k] = v;
    const dv = this.game.hollow && this.game.hollow.devices;
    if (dv && dv.preview) dv.preview(this.pos, { [k]: v });
    if (final) this._flush(true);
    else {
      const now = performance.now();
      if (now - this.sendT >= SEND_MS) this._flush(false);
      else if (!this.timer) this.timer = setTimeout(() => { this.timer = null; this._flush(false); }, SEND_MS - (now - this.sendT));
    }
  }

  _flush(final) {
    clearTimeout(this.timer);
    this.timer = null;
    if (!Object.keys(this.pending).length) return;
    this.game.link.send({ t: 'hdev_cfg', pos: this.pos.slice(), cfg: this.pending, final: !!final });
    this.pending = {};
    this.sendT = performance.now();
  }

  // ------------------------------------------------------------------------------------------- every frame (devices.js)
  tick(dt) {
    if (this.closed) return;
    this.tickT -= dt;
    if (this.tickT > 0) return;
    this.tickT = 0.5;
    const g = this.game, p = g.player && g.player.pos;
    const far = p ? Math.hypot(p[0] - (this.pos[0] + 0.5), p[1] - (this.pos[1] + 0.5), p[2] - (this.pos[2] + 0.5)) > CLOSE_R : false;
    const id = g.world && g.world.get ? g.world.get(this.pos[0], this.pos[1], this.pos[2]) : -1;
    const b = id >= 0 && g.reg && g.reg.blocks ? g.reg.blocks[id] : null;
    const gone = id >= 0 && !(b && typeof b.name === 'string' && b.name.startsWith('hdev_'));
    if (far || gone || this.gone || (g.player && g.player.dead)) { this._close(); return; }
    for (const b2 of this.occBlocks || []) this._doing(b2);
  }

  _close() {
    const w = this.game.ui && this.game.ui.find && this.game.ui.find('hdev');
    if (w && w.obj === this) this.game.ui.close(w);
    else this.dispose();
  }

  // (the window closed: by Escape, the cross, Close, or itself)
  dispose() {
    if (this.closed) return;
    if (Object.keys(this.pending).length) this._flush(true);
    this.closed = true;
    clearTimeout(this.timer);
    this._disarm();
    if (this.superseded) return;                            // (replaced by the v2 panel of the same device: still open there)
    try { this.game.link.send({ t: 'hdev_close', pos: this.pos.slice() }); } catch (e) { /* the link is gone */ }
  }
}

function fearWord(v) { return v < 0.15 ? 'calm' : v < 0.4 ? 'uneasy' : v < 0.65 ? 'afraid' : v < 0.85 ? 'terrified' : 'beside herself'; }
function wakeWord(v) { return v > 0.85 ? 'awake' : v > 0.55 ? 'drowsy' : v > 0.25 ? 'fading' : 'unconscious'; }

// the panel's look, added to the page once (beside the Display Stand panel's own rules in style.css)
function ensureStyle() {
  if (typeof document === 'undefined' || !document.getElementById || document.getElementById(STYLE_ID)) return;
  const st = document.createElement('style');
  st.id = STYLE_ID;
  st.textContent = `
#hdev-panel.win { position: fixed; left: auto; right: 16px; top: 72px; transform: none; width: 368px; max-height: calc(100vh - 110px); animation: adm-right .45s cubic-bezier(.25, 1.35, .5, 1); }
#hdev-panel .pbody { overflow-y: auto; padding: 10px 16px 14px; }
.hdp-desc { color: var(--muted); font-size: 12px; line-height: 1.38; margin-bottom: 8px; }
.hdp-state { padding: 7px 10px 8px; border-radius: 14px; background: rgba(0, 0, 0, .25); }
.hdp-kv { display: grid; grid-template-columns: 86px 1fr; gap: 8px; font-size: 12px; min-height: 19px; align-items: center; }
.hdp-k { color: var(--muted); font: 700 10px var(--font); text-transform: uppercase; letter-spacing: 1px; }
.hdp-v { color: var(--amber); font: 11.5px var(--mono); }
.hdp-occ { padding: 8px 10px 9px; border-radius: 14px; background: rgba(0, 0, 0, .25); margin-top: 8px; }
.hdp-name { font: 600 15px var(--head); color: var(--brass2); letter-spacing: .5px; }
.hdp-doing { font-size: 12px; min-height: 16px; color: var(--text); }
.hdp-meter { display: grid; grid-template-columns: 86px 1fr 92px; gap: 8px; align-items: center; margin-top: 5px; }
.hdp-bar { height: 10px; border-radius: 999px; position: relative; overflow: hidden; border: 1.5px solid transparent;
  background: linear-gradient(#070605, #15130f) padding-box, linear-gradient(180deg, #a88450, #4e3618) border-box; box-shadow: 0 0 0 1px var(--ink), inset 0 2px 3px #000; }
.hdp-fill { position: absolute; left: 0; top: 0; bottom: 0; border-radius: 999px; transition: width .2s; box-shadow: inset 0 1px 0 rgba(255, 255, 255, .35); }
.hdp-ml { color: var(--muted); font: 700 10px var(--font); text-transform: uppercase; letter-spacing: 1px; }
.hdp-mv { font: 11px var(--mono); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; color: var(--text); }
.hdp-acts { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
.hdp-acts.in { margin-top: 8px; }
.hdp-acts.in:empty { display: none; }
.hdp-act { display: flex; flex-direction: column; gap: 2px; max-width: 100%; }
.hdp-why { color: var(--muted); font-size: 10px; max-width: 300px; }
.hdp-fail { color: #ffb347; font-size: 11px; margin-top: 6px; }
.hdp-section { margin-top: 12px; }
.hdp-st { display: flex; align-items: center; gap: 6px; font: 600 11.5px var(--head); color: var(--brass2); letter-spacing: 1.6px; text-transform: uppercase;
  border-bottom: 1px solid var(--line2); padding-bottom: 3px; margin-bottom: 5px; }
.hdp-st .ri { width: 17px; height: 17px; }
.hdp-row { display: grid; grid-template-columns: 110px 1fr 56px; gap: 6px; align-items: center; min-height: 26px; }
.hdp-row .hdp-l { color: var(--text); font-size: 12px; line-height: 1.15; }
.hdp-row .hdp-v { text-align: right; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.hdp-row > input[type=range] { width: 100%; min-width: 0; }
.hdp-ctl { display: flex; align-items: center; gap: 6px; min-width: 0; }
#hdev-panel input[type=color] { width: 38px; height: 24px; border: 1.5px solid #4a4030; background: none; padding: 0; cursor: pointer; }
.hdp-foot { display: flex; gap: 6px; align-items: center; margin-top: 12px; padding-top: 9px; border-top: 1px solid var(--line2); }
.hdp-foot .grow { flex: 1; }
`;
  document.head.appendChild(st);
}

// The NPC menu of a held woman whose device lets her out by a sequence (CONTROLS 3.7: her menu's free carries
// free_panel): "free" opens that device's panel on her place, Held tab - hdev_open {pos, focus, tab} - instead of asking
// the server to free her at once. Her device and place come with free_panel ({pos, slot}) or from her snapshot's hold
// (at, s). game.js calls it with the menu's window (P.NPCMenu, whose buttons call its act).
export function freePanel(game, win, m) {
  const fp = m && (m.free_panel || (m.labels && typeof m.labels === 'object' && m.labels.free_panel));
  if (!fp || !win || !win.obj || typeof win.obj.act !== 'function') return false;
  const act = win.obj.act.bind(win.obj);
  win.obj.act = (a) => {
    if (a !== 'free') return act(a);
    const e = game.entities && game.entities.map ? game.entities.map.get(m.id) : null;
    const hold = e && e.last && e.last.hold;
    const pos = fp && Array.isArray(fp.pos) ? fp.pos : hold && Array.isArray(hold.at) ? hold.at : null;
    const slot = fp && Number.isInteger(fp.slot) ? fp.slot : hold && Number.isInteger(hold.s) ? hold.s : 0;
    if (!pos || pos.length < 3) return act(a);
    game.link.send({ t: 'hdev_open', pos: pos.slice(0, 3).map((v) => Math.floor(Number(v)) || 0), focus: slot, tab: 'held' });
    return undefined;
  };
  return true;
}

// the other renderer takes over the same device's window (a v1 panel given a v2 spec, or the reverse): the old one
// stays open on the server - it is not "closed", only drawn anew
function swapPanel(p, m) {
  const g = p.game;
  if (!g || typeof g.openWin !== 'function') return;
  p.superseded = true;
  g.openWin(devicePanel(g, m), { sticky: true, dim: false });
}

// ==================================================================================================== panel v2
const FOCUS_MS = 100;         // hdev_focus goes out this long after the last change of place or tab
const ANSWER_S = 2;           // a control greys until its answer, at most this long ("No answer.")
const RESULT_S = 4;           // the result line shows an answer this long
const TAB_PICT = { body: 'body', gears: 'gears', hive: 'hive', warn: 'warn', appearance: 'appearance', search: 'search' };
const LOOK_GROUPS = [
  ['Light', ['lk_hue', 'lk_light', 'lk_pulse', 'lk_hall']],
  ['Air and membrane', ['lk_haze', 'lk_membrane', 'lk_vein', 'lk_sparks']],
  ['Sound', ['lk_hum']],
];
const SWATCHES = ['#5dff8a', '#7affb0', '#c8b8ff', '#ffb347', '#ff5a48', '#c0303a', '#e8c070', '#d8f0ff'];
const PREVIEW_UNITS = { hb_gdl: ['Hb at the end', 'g/dL', 1], plt_count: ['platelets at the end', '', 0], temp: ['warmth', '\u00b0C', 1],
  trough: ['trough', '\u00b0C', 1], air_c: ['air', '\u00b0C', 0], speed: ['speed', 'x', 2], rhythm: ['rhythm', '', 2], canopy: ['canopy', '', 2] };
const nowS = () => (typeof performance !== 'undefined' && performance.now ? performance.now() / 1000 : Date.now() / 1000);
const cellOf = (p) => (Array.isArray(p) ? p.slice(0, 3) : [0, 0, 0]).concat([0, 0, 0]).slice(0, 3).map((v) => Math.floor(Number(v)) || 0);
const intOr = (v, d) => (Number.isInteger(v) ? v : d);
const sstr = (v, n = 80) => (typeof v === 'string' ? v.slice(0, n) : '');
function store(kind) {
  const pre = 'hdev.' + String(kind || 'any') + '.';
  return {
    get(k, d) { try { const v = globalThis.localStorage && globalThis.localStorage.getItem(pre + k); return v === null || v === undefined ? d : JSON.parse(v); } catch (e) { return d; } },
    set(k, v) { try { if (globalThis.localStorage) globalThis.localStorage.setItem(pre + k, JSON.stringify(v)); } catch (e) { /* none here */ } },
  };
}
// game time held, in words (a game hour is 50 clock seconds)
function leftWords(s) {
  if (!fin(s) || s <= 0) return null;
  const mins = Math.round(s * 60 / PM.GAME_HOUR);
  return mins < 60 ? mins + ' min' : Math.floor(mins / 60) + ' h' + (mins % 60 ? ' ' + (mins % 60) + ' min' : '');
}
// the structure of a widget (its spec without its kids): a widget whose structure is unchanged is kept through a rebuild
function structKey(spec) {
  if (!spec || typeof spec !== 'object') return 'x';
  try { return JSON.stringify(spec, (k, v) => (k === 'kids' ? undefined : v)); } catch (e) { return 'x' + Math.random(); }
}

// a gauge beside another gauge pairs with it (two to a row); a gauge alone in its row lays its words out beside it
function pairGauges(box) {
  const kids = (box.childNodes || []).filter ? box.childNodes.filter((n) => n && n.classList) : Array.from(box.childNodes || []).filter((n) => n && n.classList);
  kids.forEach((n, i) => {
    if (!n.classList.contains('hv-gauge')) return;
    const near = (j) => j >= 0 && j < kids.length && kids[j].classList.contains('hv-gauge');
    const pair = near(i - 1) || near(i + 1);
    n.classList.toggle('hv-pair', pair);
    n.classList.toggle('hv-solo', !pair);
  });
}

class DevicePanel {
  constructor(game, m) {
    ensureStyleV2();
    this.game = game;
    this.kind = 'hdev';
    this.pv = 2;
    this.pos = cellOf(m.pos);
    this.closed = false;
    this.sig = null;
    this.v = -1;
    this.dkind = sstr(m.kind, 40);
    this.slots = 0;
    this.focus = null;
    this.tab = null;
    this.tabIds = [];
    // (maps keyed by the server's ids are made without a prototype: an id such as 'constructor' is a widget like any
    // other, and a '__proto__' key in vals is only a key)
    this.widgets = Object.create(null);   // widget id -> {el, set(v), ...}: the panel's widgets (the tests read it)
    this.wkeys = Object.create(null);
    this.wtab = Object.create(null);      // widget id -> the tab it is on ('head' for the header)
    this.vals = Object.create(null);      // the last value each widget was given
    this.queued = Object.create(null);    // values that came while the player had the widget in hand
    this.easing = new Map();      // element -> the brightness it eases to (at most 0.2 a frame)
    this.acts = new Map();        // rid -> {w, a, slot, t0, hold}
    this.rid = 0;
    this.armedKeys = new Map();   // verb|place -> real time the question lapses
    this.hold = null;             // the hold in progress: {key, w, a, slot, arg, need, t0, rid, ring, btn, done, hum}
    this.rtOff = null;
    this.cfg = {};
    this.cosF = [];
    this.presets = [];
    this.pendingCfg = {};
    this.dragKey = null;
    this.sendT = -1e9;
    this.cfgTimer = null;
    this.focusTimer = null;
    this.resultT = 0;
    this.tickT = 0;
    this.askT = -1e9;
    this.store = store(this.dkind);
    this.cosCtl = {};
    // the player's system asks for less motion (prefers-reduced-motion): the stylesheet stops what CSS moves, and the
    // widgets read ctx.calm() to draw their traces still, hide the flow's beads, set needles at once and swap a lock's
    // pulse for words; kept up to date if the setting changes while the panel is open
    this.calm = false;
    this._mq = null;
    this._onMq = (e) => { this.calm = !!(e && e.matches); };
    try {
      const mm = typeof globalThis.matchMedia === 'function' ? globalThis.matchMedia('(prefers-reduced-motion: reduce)') : null;
      if (mm) {
        this._mq = mm;
        this.calm = !!mm.matches;
        if (typeof mm.addEventListener === 'function') mm.addEventListener('change', this._onMq);
        else if (typeof mm.addListener === 'function') mm.addListener(this._onMq);
      }
    } catch (e) { this.calm = false; }
    this.el = panel(sstr(m.label, 40) || 'Device', { id: 'hdev-panel', icon: 'station' });
    this.el.classList.add('hv2');
    this.el.setAttribute('tabindex', '-1');
    this.titleG = h('span', { class: 'hv-titleg' });
    const ttl = this.el.querySelector('.ttl');
    if (ttl && ttl.parentNode && ttl.parentNode.insertBefore) ttl.parentNode.insertBefore(this.titleG, ttl);
    // the header
    this.alienG = h('span', { class: 'hv-alieng' });
    this.alienName = h('b', {});
    this.alienTr = h('span', {});
    this.hiveName = h('span', { class: 'hv-hivename' });
    this.lampsEl = h('div', { class: 'hv-lamps' });
    this.gaugesEl = h('div', { class: 'hv-headgauges' });
    this.whoEl = h('div', { class: 'hv-who' });
    this.headMore = h('div', { class: 'hv-headmore' });
    this.descEl = h('div', { class: 'hv-desc', title: 'What it does' });
    this.descEl.addEventListener('click', () => this.descEl.classList.toggle('open'));
    this.headEl = h('div', { class: 'hv-head' }, h('div', { class: 'hv-alien' }, this.alienG, this.alienName, this.alienTr, this.hiveName),
      h('div', { class: 'hv-headrow' }, this.gaugesEl, h('div', { class: 'hv-headside' }, this.whoEl, this.lampsEl)), this.headMore, this.descEl);
    this.tabsEl = h('div', { class: 'hv-tabs', role: 'tablist', 'aria-label': 'Panel' });
    this.scrollEl = h('div', { class: 'hv-scroll' });
    this.resultEl = h('div', { class: 'hv-result', role: 'status', 'aria-live': 'polite' });
    this.compactBtn = h('button', { class: 'hv-footbtn', type: 'button', title: 'Smaller gauges, one row of vitals' }, 'Compact');
    this.compactBtn.addEventListener('click', () => this._compact(!this.el.classList.contains('hv-compact'), true));
    this.el.body.append(this.headEl, this.tabsEl, h('div', { class: 'hv-tabbar-rule' }), this.scrollEl, this.resultEl,
      h('div', { class: 'hv-foot' }, this.compactBtn, h('div', { class: 'grow' }),
        h('button', { class: 'hv-footbtn', type: 'button', onclick: () => this._close() }, 'Close')));
    // the grip on the left edge: the width, 360-720 px, kept per kind; two columns from 600 px
    this.grip = h('div', { class: 'hv-grip', title: 'Drag to widen' });
    this.el.appendChild(this.grip);
    this._wireGrip();
    this.ctx = this._ctx();
    this._onKeyEl = (e) => { if (this._key(e)) { if (e.preventDefault) e.preventDefault(); if (e.stopPropagation) e.stopPropagation(); } };
    this.el.addEventListener('keydown', this._onKeyEl);
    // keys pressed with nothing focused (the body, the game's canvas) reach the panel too while it is the top window
    this._onKeyWin = (e) => {
      if (this.closed || !e || this._inside(e.target)) return;
      const t = e.target, tag = t && t.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (t && t.isContentEditable)) return;
      const top = this.game.ui && this.game.ui.top ? this.game.ui.top() : null;
      if (top && top.obj && top.obj !== this) return;
      if (this._key(e)) { if (e.preventDefault) e.preventDefault(); if (e.stopPropagation) e.stopPropagation(); }
    };
    if (typeof window !== 'undefined' && window.addEventListener) window.addEventListener('keydown', this._onKeyWin, true);
    const w = this.store.get('width', null);
    if (fin(w)) this._width(w);
    this._compact(this.store.get('compact', false) === true, false);
    this.refresh(m);
  }

  samePos(p) { return Array.isArray(p) && p.length >= 3 && Math.floor(p[0]) === this.pos[0] && Math.floor(p[1]) === this.pos[1] && Math.floor(p[2]) === this.pos[2]; }
  _inside(t) { for (let n = t; n; n = n.parentNode) if (n === this.el) return true; return false; }
  _now() { return nowS(); }
  rtNow() { return this._now() + (this.rtOff === null ? 0 : this.rtOff); }
  _rt(rt) {
    if (!fin(rt)) return;
    const off = rt - this._now();
    this.rtOff = this.rtOff === null ? off : this.rtOff + (off - this.rtOff) * 0.2;
    setServerRt(this.rtOff);
  }

  // ------------------------------------------------------------------------------------------- what widgets may do
  _ctx() {
    const P = this;
    return {
      get kind() { return P.dkind; },
      pos: () => P.pos.slice(),
      focus: () => P.focus,
      compact: () => P.el.classList.contains('hv-compact'),
      calm: () => P.calm,
      act: (w, a, slot, arg) => P._act(w, a, slot, arg, 'tap'),
      pending: (w) => P._pendingW(w),
      dropQueued: (w) => { if (typeof w === 'string') delete P.queued[w]; },
      peekQueued: (w) => (typeof w === 'string' && w in P.queued ? P.queued[w] : undefined),
      holdDown: (o) => P._holdDown(o),
      holdUp: (key) => P._holdUp(key),
      holdCancel: (key) => P._holdCancel(key),
      armed: (key) => (P.armedKeys.get(key) || 0) > P._now(),
      arm: (key) => { P.armedKeys.set(key, P._now() + 3); },
      disarm: (key) => { P.armedKeys.delete(key); },
      focusPlace: (i) => P.setFocus(i, true),
      preview: (p, v, from) => P._preview(p, v, from),
      previewNote: (p, v) => P._previewNote(p, v),
      sound: (name) => P._sound(name),
      ease: (el, want) => { if (el && el.style) { if (el.style.opacity === '') el.style.opacity = String(want); else P.easing.set(el, want); } },
      rt: () => P.rtNow(),
      now: () => P._now(),
      find: (q, by, page) => P._find(q, by, page),
      mark: (row) => P._mark(row),
      itemIcon: (k) => P._itemIcon(k),
      store: P.store,
    };
  }

  // ------------------------------------------------------------------------------------------- what the server says
  // hdev_open: built once per signature; the same signature changes values only
  refresh(m) {
    if (!m || this.closed) return;
    if (!isV2(m)) { swapPanel(this, m); return; }
    this._rt(m.rt);
    const first = this.sig === null;
    const sig = typeof m.sig === 'string' ? m.sig.slice(0, 16) : '';
    this.slots = Number.isInteger(m.slots) && m.slots > 0 ? Math.min(m.slots, 32) : 0;
    if (first || sig !== this.sig) {
      const scroll = this.scrollEl.scrollTop || 0;
      this._build(m);
      this.sig = sig;
      if (!first) this.scrollEl.scrollTop = scroll;
      this._checkHold();
    }
    this._head(m);
    this._looksValues(m);
    if (Number.isInteger(m.v)) this.v = Math.max(this.v, m.v);
    // the view: a fresh opening (refresh false) takes the server's (the menu's "Device" asks for her place); a re-send
    // keeps the player's and tells the server
    const fresh = first || m.refresh === false;
    const wantF = fresh ? m.focus : this.focus;
    const wantT = fresh ? m.tab : this.tab;
    this.setFocus(this._validFocus(wantF) ? wantF : this._validFocus(m.focus) ? m.focus : (this.slots ? 0 : null), false);
    this.setTab(this.tabIds.includes(wantT) ? wantT : this.tabIds.includes(m.tab) ? m.tab : this.tabIds[0], false);
    this._apply(m.vals, m.focus === this.focus || (this.slots === 0));
    if (this.focus !== (Number.isInteger(m.focus) ? m.focus : null) || this.tab !== m.tab) this._sendFocus();
  }

  // hdev_live: the values that changed (a place's own only if they are for the place in focus here)
  onLive(m) {
    if (!m || this.closed || !this.samePos(m.pos)) return;
    if (typeof m.sig === 'string' && this.sig !== null && m.sig !== this.sig) { this._askAgain(); return; }
    this._rt(m.rt);
    if (Number.isInteger(m.v)) this.v = Math.max(this.v, m.v);
    const fm = (Number.isInteger(m.focus) ? m.focus : null) === this.focus || this.slots === 0;
    this._apply(m.vals, fm);
  }

  // hdev_result: the answer to an act or a find
  onResult(m) {
    if (!m || this.closed || !this.samePos(m.pos)) return;
    const rid = Number.isInteger(m.rid) ? m.rid : null;
    const rec = rid !== null ? this.acts.get(rid) : null;
    if (rec) { this.acts.delete(rid); this._pending(rec.w, false); }
    const code = typeof m.code === 'string' ? m.code : '';
    const hd = this.hold;
    if (hd && rid !== null && rid === hd.rid) {
      if (code === 'holding') { if (fin(m.need) && m.need > 0) hd.need = m.need; }
      else this._holdEnd(false);
    }
    // the lock or find the act was for hears its own answer
    const w = rec && rec.w ? this.widgets[rec.w] : null;
    if (w && w.onResult) { try { w.onResult(m); } catch (e) { logOnce('a widget answer', e); } }
    else if (m.a === 'find' && this.widgets.find && this.widgets.find.onResult) this.widgets.find.onResult(m);
    else if (rec && !w) for (const x of Object.values(this.widgets)) if (x.spec && x.spec.type === 'lock' && x.spec.a === m.a && x.onResult) x.onResult(m);
    if (code === 'holding') { this._result(sstr(m.text, 160) || 'Hold it...', true); return; }
    if (code === 'stale') this._result(sstr(m.text, 160) || 'The panel had changed: look again.', false);
    else this._result(sstr(m.text, 160) || (m.ok ? 'Done.' : 'Nothing happens.'), !!m.ok);
  }

  // hdev_found: the census answers (the find widget's)
  onFound(m) {
    if (!m || this.closed || !this.samePos(m.pos)) return;
    const f = this.widgets.find;
    if (f && f.onFound) { try { f.onFound(m); } catch (e) { logOnce('the find rows', e); } }
  }

  // hdev_presets: the kind's presets (after a save or a delete)
  onPresets(m) {
    if (!m || this.closed || (typeof m.kind === 'string' && m.kind !== this.dkind)) return;
    this.presets = (Array.isArray(m.list) ? m.list : []).filter((p) => p && typeof p.name === 'string').slice(0, 40);
    this._paintPresets();
  }

  // hdev_state: the tile (another browser's looks; the device gone)
  onState(m) {
    if (!m || this.closed || !this.samePos(m.pos)) return;
    if (m.gone || m.tile === null) { this.gone = true; this._close(); return; }
    const t = m.tile;
    if (t && typeof t === 'object' && t.cfg && typeof t.cfg === 'object') { this._takeCfg(t.cfg); this._paintCos(); }
  }

  // ------------------------------------------------------------------------------------------- building it
  _build(m) {
    const old = this.widgets, oldKeys = this.wkeys;
    this.widgets = Object.create(null);
    this.wkeys = Object.create(null);
    this.wtab = Object.create(null);
    clear(this.lampsEl); clear(this.gaugesEl); clear(this.whoEl); clear(this.headMore); clear(this.tabsEl); clear(this.scrollEl);
    // the header's widgets: the lamps, the kind's own gauges, who is held, anything else under them
    for (const spec of (Array.isArray(m.head) ? m.head : []).slice(0, 12)) {
      if (!spec || typeof spec !== 'object') continue;
      if (spec.w === 'h.who') { this._mountWho(spec); continue; }
      const parent = spec.type === 'lamp' ? this.lampsEl : spec.type === 'gauge' ? this.gaugesEl : this.headMore;
      this._mount(spec, parent, old, oldKeys, 'head', spec.type === 'gauge' ? { head: true } : undefined);
    }
    if (!this.widgets['h.who'] && this.slots > 0) this._mountWho({ w: 'h.who', type: 'readout', scope: 'slot' });
    // the tabs and their panes
    this.tabIds = [];
    this.panes = {};
    this.tabBtns = {};
    const tabs = (Array.isArray(m.tabs) ? m.tabs : []).filter((t) => t && typeof t.id === 'string' && /^[a-z]+$/.test(t.id)).slice(0, 8);
    tabs.forEach((t, i) => {
      if (this.tabIds.includes(t.id)) return;
      this.tabIds.push(t.id);
      const pic = TAB_PICT[t.icon] || TAB_PICT[t.id] || 'info';
      const b = h('button', { class: 'hv-tab', type: 'button', role: 'tab', 'data-tab': t.id, 'aria-selected': 'false', 'aria-controls': 'hv-pane-' + t.id, tabindex: '-1' },
        h('span', { class: 'hv-tabn' }, String(i + 1)), pict(pic, 15), h('span', { class: 'hv-tablab' }, sstr(t.label, 20) || t.id));
      b.addEventListener('click', () => { this.setTab(t.id, true); this._sound('click'); });
      this.tabsEl.appendChild(b);
      this.tabBtns[t.id] = b;
      const pane = h('div', { class: 'hv-pane', id: 'hv-pane-' + t.id, role: 'tabpanel', 'data-pane': t.id, 'aria-label': sstr(t.label, 20) });
      pane.hidden = true;
      this.panes[t.id] = pane;
      this.scrollEl.appendChild(pane);
      for (const spec of (Array.isArray(t.kids) ? t.kids : []).slice(0, 64)) this._mount(spec, pane, old, oldKeys, t.id);
      pairGauges(pane);
      if (t.id === 'looks') this._buildLooks(pane, m);
      if (!pane.childNodes.length) pane.appendChild(h('div', { class: 'hv-paneempty' }, 'Nothing to read on this face of it.'));
    });
    if (!this.tabIds.length) {
      const pane = h('div', { class: 'hv-pane', 'data-pane': 'none' }, h('div', { class: 'hv-paneempty' }, 'The panel is dark.'));
      this.scrollEl.appendChild(pane);
    }
    // what is no longer there goes (a hold on a control that went is cancelled by the server, and said so)
    for (const id in old) { try { old[id].dispose(); } catch (e) { /* gone */ } }
    this._wideLayout();
  }

  // a widget into place: kept as it was when its structure is unchanged (a dragged dial, an armed key stay in hand)
  _mount(spec, parent, old, oldKeys, tab, opts) {
    if (!spec || typeof spec !== 'object') { parent.appendChild(makeWidget(spec, this.ctx).el); return null; }
    const id = typeof spec.w === 'string' ? spec.w : null;
    const key = structKey(spec);
    let w = null;
    if (id && old[id] && oldKeys[id] === key) { w = old[id]; delete old[id]; }
    else w = makeWidget(spec, this.ctx, opts);
    if (!w) return null;
    if (id && this.widgets[id]) { logOnce('two widgets share the id ' + id); parent.appendChild(w.el); return w; }
    parent.appendChild(w.el);
    if (id && !w.bad) { this.widgets[id] = w; this.wkeys[id] = key; this.wtab[id] = tab; }
    if (spec.type === 'section' && w.kids) {
      clear(w.kids);
      for (const kid of (Array.isArray(spec.kids) ? spec.kids : []).slice(0, 48)) this._mount(kid, w.kids, old, oldKeys, tab);
      pairGauges(w.kids);
    }
    return w;
  }

  // who is held: her name, how long, what she is doing, and the vital floor's word when it has eased her
  _mountWho(spec) {
    const name = h('div', { class: 'hv-whoname' });
    const forEl = h('div', { class: 'hv-whofor' });
    const doing = h('div', { class: 'hv-whodoing' });
    const fail = h('div', { class: 'hv-failing' });
    const empty = h('div', { class: 'hv-whoempty' });
    const el = h('div', { class: 'hv-w hv-whow', 'data-w': 'h.who' }, name, forEl, doing, fail, empty);
    this.whoEl.appendChild(el);
    const P = this;
    const w = {
      el, spec, type: 'readout',
      set(raw) {
        const { v, hidden } = unwrap(raw);
        el.style.display = hidden ? 'none' : '';
        const ok = v && typeof v === 'object' && typeof v.name === 'string';
        name.style.display = ok ? '' : 'none';
        forEl.style.display = ok ? '' : 'none';
        doing.style.display = ok ? '' : 'none';
        empty.style.display = ok ? 'none' : '';
        if (ok) {
          name.textContent = v.name.slice(0, 60);
          forEl.textContent = (P.slots > 1 && P.focus !== null ? 'place ' + (P.focus + 1) + ' of ' + P.slots + ' \u00b7 ' : '') + (typeof v.for === 'string' && v.for ? 'held ' + v.for.slice(0, 30) : '');
          const d = typeof v.doing === 'string' ? v.doing.slice(0, 80) : '';
          doing.textContent = d ? d.charAt(0).toUpperCase() + d.slice(1) : '';
        }
        empty.textContent = ok ? '' : P.slots > 1 && P.focus !== null ? 'Place ' + (P.focus + 1) + ' is empty.' : 'Nobody is held here.';
        const f = ok && typeof v.failing === 'string' && v.failing ? v.failing.slice(0, 40) : null;
        fail.style.display = f ? '' : 'none';
        fail.textContent = f ? 'Failing: ' + f + ' - the device has eased' : '';
      },
      busy: () => false, tick() {}, dispose() {},
    };
    this.widgets['h.who'] = w;
    this.wkeys['h.who'] = 'who';
    this.wtab['h.who'] = 'head';
    w.set(null);
  }

  _head(m) {
    if (typeof m.label === 'string' && m.label) this.el.setTitle(m.label.slice(0, 40));
    const a = m.alien && typeof m.alien === 'object' ? m.alien : null;
    const gk = a && Array.isArray(a.g) ? a.g.join(',') : '';
    if (gk !== this.glyphKey) {                                // (drawn again only when the name's glyphs change)
      this.glyphKey = gk;
      clear(this.titleG);
      if (gk) this.titleG.appendChild(glyphLine(a.g, 12, { sw: 1.4 }));
    }
    this.alienName.textContent = a ? sstr(a.name, 40) : '';
    this.alienTr.textContent = a && a.tr ? '\u2014 ' + sstr(a.tr, 60) : '';
    this.hiveName.textContent = sstr(m.hive, 40);
    this.descEl.textContent = sstr(m.describe, 400);
    this.descEl.style.display = this.descEl.textContent ? '' : 'none';
    this.devId = sstr(m.dev, 40);
  }

  // ------------------------------------------------------------------------------------------- values
  _apply(vals, focusMatches) {
    if (!vals || typeof vals !== 'object') return;
    for (const id in vals) {
      const w = this.widgets[id];
      if (!w) continue;
      const slotScoped = (w.spec && w.spec.scope === 'slot') || id === 'h.who';
      if (slotScoped && !focusMatches) continue;
      if (w.busy && w.busy()) { this.queued[id] = vals[id]; continue; }
      this._set(id, w, vals[id]);
    }
    if (focusMatches) this._stale(false);
    this._checkHold();
  }
  // a hold whose control is no longer offered (gone, disabled, its step no longer ready) ends here as it ended there
  _checkHold() {
    const hd = this.hold;
    if (!hd) return;
    const w = this.widgets[hd.w];
    let offered = !!w;
    if (w) {
      const v = hd.w in this.queued ? this.queued[hd.w] : this.vals[hd.w];
      const t = w.spec && w.spec.type;
      if (t === 'button' || t === 'chips' || t === 'toggle' || t === 'phrases') offered = !!(v && v.en === true);
      else if (t === 'seq') {
        const i = (Array.isArray(w.spec.steps) ? w.spec.steps : []).findIndex((x) => x && x.a === hd.a);
        const st = v && Array.isArray(v.st) ? v.st[i] : null;
        offered = i >= 0 && Array.isArray(st) && st[0] === 'ready';
      }
    }
    if (!offered) { this._holdEnd(false); this._result('The panel changed under your hand.', false); }
  }
  _set(id, w, v) {
    this.vals[id] = v;
    delete this.queued[id];
    try { w.set(v); } catch (e) { logOnce('a value of ' + id + ' could not be shown', e); }
  }
  _stale(on) {
    for (const id in this.widgets) {
      const w = this.widgets[id];
      if ((w.spec && w.spec.scope === 'slot') || id === 'h.who') w.el.classList.toggle('hv-stale', !!on);
    }
  }
  _validFocus(f) { return this.slots > 0 && Number.isInteger(f) && f >= 0 && f < this.slots; }

  // ------------------------------------------------------------------------------------------- the view: place and tab
  setFocus(i, user) {
    const f = this._validFocus(i) ? i : this.slots > 0 ? (this._validFocus(this.focus) ? this.focus : 0) : null;
    const changed = f !== this.focus;
    this.focus = f;
    const sm = this.widgets.slots;
    if (sm && sm.select) sm.select(f);
    for (const id in this.widgets) {
      const w = this.widgets[id];
      if (w.spec && w.spec.scope === 'slot' && w.el.querySelectorAll) for (const b of w.el.querySelectorAll('[data-a]')) b.setAttribute('data-slot', f === null ? '' : String(f));
    }
    if (changed && user) {
      this._stale(true);
      if (this.hold) this._holdCancel(this.hold.key);
      this._sendFocus();
      this._sound('tick');
    }
  }
  setTab(id, user) {
    if (!this.tabIds.includes(id)) return;
    const changed = id !== this.tab;
    this.tab = id;
    for (const t of this.tabIds) {
      const on = t === id;
      this.tabBtns[t].classList.toggle('on', on);
      this.tabBtns[t].setAttribute('aria-selected', on ? 'true' : 'false');
      this.tabBtns[t].setAttribute('tabindex', on ? '0' : '-1');
      this.panes[t].hidden = !on;
      this.panes[t].style.display = on ? '' : 'none';
    }
    if (changed && user) { this.scrollEl.scrollTop = 0; this._sendFocus(); }
  }
  _sendFocus() {
    clearTimeout(this.focusTimer);
    this.focusTimer = setTimeout(() => {
      this.focusTimer = null;
      if (this.closed) return;
      this.game.link.send({ t: 'hdev_focus', pos: this.pos.slice(), slot: this.focus, tab: this.tab });
    }, FOCUS_MS);
  }
  _askAgain() {
    const t = this._now();
    if (t - this.askT < 2) return;
    this.askT = t;
    this.game.link.send({ t: 'hdev_open', pos: this.pos.slice(), focus: this.focus, tab: this.tab, reopen: true });
  }

  // ------------------------------------------------------------------------------------------- acts
  // A control greys until its answer (CONTROLS 2.2 step 4: at most 2 s, then "No answer.") and is inert meanwhile: a
  // second press of anything in the same widget sends nothing (a double-click on Take takes one thing). The rest of a
  // hold always goes (its up or cancel while its down waits for the server's "holding").
  _act(w, a, slot, arg, ph) {
    if (this.closed || typeof a !== 'string' || !a) return null;
    const phase = ph || 'tap';
    if ((phase === 'tap' || phase === 'down') && this._pendingW(w)) return null;
    this._flushCfg(true);
    const rid = ++this.rid;
    this.game.link.send({ t: 'hdev_act', pos: this.pos.slice(), a, slot: Number.isInteger(slot) ? slot : null, arg: arg === undefined ? null : arg, ph: phase, rid });
    this.acts.set(rid, { w: typeof w === 'string' ? w : null, a, slot, t0: this._now() });
    this._pending(w, true);
    return rid;
  }
  // an act of this widget still waiting for its answer (the 2 s of ANSWER_S at most: tick drops the late ones)
  _pendingW(w) {
    if (typeof w !== 'string') return false;
    for (const rec of this.acts.values()) if (rec.w === w) return true;
    return false;
  }
  _pending(id, on) {
    const w = typeof id === 'string' ? this.widgets[id] : null;
    if (!w || !w.el) return;
    w.el.classList.toggle('hv-pending', on ? true : this._pendingW(id));
  }
  _holdDown(o) {
    if (this.hold) { this._result('Something else is under your hand.', false); if (o.done) o.done(); return; }
    const rid = this._act(o.w, o.a, o.slot, o.arg, 'down');
    if (rid === null) { if (o.done) o.done(); return; }
    this.hold = Object.assign({}, o, { rid, t0: this._now(), full: false, hum: this._hum(o.need) });
    if (o.btn) o.btn.classList.add('hv-holding');
    this._ring(0);
  }
  _holdUp(key) {
    const hd = this.hold;
    if (!hd || hd.key !== key) return;
    this._act(hd.w, hd.a, hd.slot, null, 'up');
    this._holdEnd(true);
  }
  _holdCancel(key) {
    const hd = this.hold;
    if (!hd || (key !== undefined && hd.key !== key)) return;
    this._act(hd.w, hd.a, hd.slot, null, 'cancel');
    this._holdEnd(true);
    this._result('You let go.', false);
  }
  _holdEnd(sent) {
    const hd = this.hold;
    if (!hd) return;
    this.hold = null;
    if (hd.hum) hd.hum.stop();
    if (hd.btn) hd.btn.classList.remove('hv-holding');
    if (hd.ring) { hd.ring.setAttribute('data-prog', '0'); if (hd.ring.style.setProperty) hd.ring.style.setProperty('--p', '0'); }
    if (hd.done) hd.done();
    if (!sent) { const w = this.widgets[hd.w]; if (w && w.released) w.released(); }
  }
  _ring(p) {
    const hd = this.hold;
    if (!hd || !hd.ring) return;
    hd.ring.setAttribute('data-prog', p.toFixed(2));
    if (hd.ring.style.setProperty) hd.ring.style.setProperty('--p', p.toFixed(3));
  }
  _result(textS, ok) {
    this.resultEl.textContent = textS;
    this.resultEl.classList.toggle('ok', !!ok);
    this.resultEl.classList.toggle('no', !ok);
    this.resultT = RESULT_S;
  }

  // ------------------------------------------------------------------------------------------- previews (a dragged dial)
  _proj(p, v) {
    const tv = this.vals.toll && typeof this.vals.toll === 'object' ? this.vals.toll : null;
    let kind = null;
    for (const id in this.widgets) { const s = this.widgets[id].spec; if (s && s.type === 'gauge' && typeof s.proj === 'string') { kind = s.proj; break; } }
    if (!kind) return null;
    const x = Object.assign({}, tv && tv.x && typeof tv.x === 'object' ? tv.x : {});
    x[p] = v;
    try { const pr = PM.proj(kind, x); return pr && Object.assign({}, pr, { toll: PM.pace(kind, x) }); } catch (e) { return null; }
  }
  _preview(p, v) {
    const pr = v === null || v === undefined ? null : this._proj(p, v);
    for (const id in this.widgets) {
      const w = this.widgets[id];
      if (!w.spec || w.spec.type !== 'gauge' || typeof w.spec.proj !== 'string' || !w.ghost) continue;
      const g = !pr ? null : id === 'toll' ? pr.toll : pr.head;
      w.ghost(fin(g) ? g : null);
    }
  }
  _previewNote(p, v) {
    const pr = this._proj(p, v);
    if (!pr) return '';
    const out = [];
    if (fin(pr.head)) {
      for (const id in this.widgets) {
        const s = this.widgets[id].spec;
        if (s && s.type === 'gauge' && s.proj && id !== 'toll') { out.push(sstr(s.label, 30) + ' ' + fmt(pr.head, intOr(s.dec, 2)) + (s.unit ? ' ' + sstr(s.unit, 10) : '')); break; }
      }
    }
    for (const k in PREVIEW_UNITS) if (fin(pr[k])) { const [lab, unit, dec] = PREVIEW_UNITS[k]; out.push(lab + ' ' + fmt(pr[k], dec) + (unit ? ' ' + unit : '')); }
    if (fin(pr.left_s)) { const l = leftWords(pr.left_s); if (l) out.push(l + ' left'); }
    if (fin(pr.toll)) out.push('load ' + (PM.loadWord(pr.toll) || '').toLowerCase());
    return out.length ? 'Here: ' + out.join(', ') : '';
  }

  // ------------------------------------------------------------------------------------------- find, Mark, items
  _find(q, by, page) {
    if (this.closed) return null;
    const rid = ++this.rid;
    this.game.link.send({ t: 'hdev_find', pos: this.pos.slice(), q, by, page, rid });
    return rid;
  }
  _mark(row) {
    if (!row || !Array.isArray(row.pos)) return;
    this.game.link.send({ t: 'map_marker', x: row.pos[0], z: row.pos[1] });
    this._result('Marked on your map: ' + sstr(row.name, 40) + '.', true);
  }
  // an item's sprite (items.py's, drawn by sprites.js - imported with the module, so the rows a tray has when the panel
  // opens get theirs at once; without a canvas, as in Node, the row keeps its drawn loot picture)
  _itemIcon(k) {
    if (typeof k !== 'string' || !k) return null;
    try { const url = spriteIcon({ k }); return typeof url === 'string' && url.startsWith('data:image/') ? url : null; } catch (e) { return null; }
  }

  // ------------------------------------------------------------------------------------------- the looks (cos)
  _buildLooks(pane, m) {
    this.cosF = (Array.isArray(m.cos) ? m.cos : []).filter((f) => f && typeof f.k === 'string' && /^[a-z][a-z0-9_]*$/.test(f.k)).slice(0, 32);
    this.cosCtl = {};
    this.presetKey = null;
    const byKey = new Map(this.cosF.map((f) => [f.k, f]));
    const used = new Set();
    const groups = [];
    for (const [title, keys] of LOOK_GROUPS) {
      const fs = keys.filter((k) => byKey.has(k)).map((k) => byKey.get(k));
      fs.forEach((f) => used.add(f.k));
      if (title === 'Sound') for (const f of this.cosF) if (!used.has(f.k) && /volume|sound|hear|hum|peal|beat/i.test(String(f.label))) { fs.push(f); used.add(f.k); }
      if (fs.length) groups.push([title, fs]);
    }
    const ownF = this.cosF.filter((f) => !used.has(f.k));
    if (ownF.length) groups.splice(0, 0, ['Its own', ownF]);
    for (const [title, fs] of groups) {
      const sec = h('div', { class: 'hv-section hv-cosgroup' }, h('div', { class: 'hv-sechead' }, glyphLine(PM.glyphWord(title), 8, { cls: 'hv-secg' }),
        h('span', { class: 'hv-secrow' }, h('span', { class: 'hv-sectxt' }, title))));
      for (const f of fs) this._cosRow(sec, f);
      pane.appendChild(sec);
    }
    // presets, as the Display Stand's: built-in and your own, Load, Delete, Save under a name, Reset
    this.presetSel = h('select', { 'data-k': 'preset', 'aria-label': 'Presets' });
    this.presetSel.addEventListener('change', () => this._presetButtons());
    this.loadBtn = h('button', { class: 'hv-key hv-small hv-c-cosmetic', type: 'button', 'data-op': 'load' }, h('span', { class: 'hv-keytxt' }, 'Load'));
    this.delBtn = h('button', { class: 'hv-key hv-small hv-c-cosmetic', type: 'button', 'data-op': 'delete' }, h('span', { class: 'hv-keytxt' }, 'Delete'));
    this.nameIn = h('input', { type: 'text', maxlength: PM.PRESET_NAME_MAX, placeholder: 'Name these looks...', 'data-k': 'presetname' });
    this.saveBtn = h('button', { class: 'hv-key hv-small hv-c-cosmetic', type: 'button', 'data-op': 'save' }, h('span', { class: 'hv-keytxt' }, 'Save'));
    this.resetBtn = h('button', { class: 'hv-key hv-small hv-c-cosmetic', type: 'button', 'data-op': 'reset', title: 'Every look back to the hive\'s own' }, h('span', { class: 'hv-keytxt' }, 'Reset'));
    this.loadBtn.addEventListener('click', () => this._presetLoad());
    this.delBtn.addEventListener('click', () => this._presetDelete());
    this.saveBtn.addEventListener('click', () => this._presetSave());
    this.resetBtn.addEventListener('click', () => this._presetReset());
    this.nameIn.addEventListener('keydown', (e) => { if (e.key === 'Enter') this._presetSave(); if (e.key !== 'Escape' && e.stopPropagation) e.stopPropagation(); });
    pane.appendChild(h('div', { class: 'hv-section hv-cosgroup' }, h('div', { class: 'hv-sechead' }, glyphLine(PM.glyphWord('Presets'), 8, { cls: 'hv-secg' }),
      h('span', { class: 'hv-secrow' }, h('span', { class: 'hv-sectxt' }, 'Presets'))),
    h('div', { class: 'hv-prow' }, this.presetSel, this.loadBtn, this.delBtn), h('div', { class: 'hv-prow' }, this.nameIn, this.saveBtn, this.resetBtn),
    h('div', { class: 'hv-tip', style: { marginLeft: '0' } }, 'What you see and hear of it - never what she feels.')));
  }
  _cosRow(parent, f) {
    const k = f.k, label = sstr(f.label, 40) || k;
    const out = h('span', { class: 'hv-cosv' });
    const lab = h('span', { class: 'hv-cosl', title: sstr(f.tip, 140) }, label);
    let ctl = null, set = () => {};
    if (f.type === 'color' || f.type === 'swatch') {
      const list = f.type === 'swatch' && Array.isArray(f.list) ? f.list.filter((c) => typeof c === 'string' && /^#[0-9a-fA-F]{6}$/.test(c)).slice(0, 8) : SWATCHES;
      const sw = h('div', { class: 'hv-swatches' });
      const btns = list.map((c) => {
        const b = h('button', { class: 'hv-swatch', type: 'button', title: c, 'data-k': f.type === 'swatch' ? k : null, 'data-col': c.toLowerCase() });
        b.style.background = c;
        b.addEventListener('click', () => this._edit(k, c.toLowerCase(), true));
        sw.appendChild(b);
        return b;
      });
      let input = null;
      if (f.type === 'color') {
        input = h('input', { type: 'color', 'data-k': k, title: sstr(f.tip, 140) });
        const val = () => (/^#[0-9a-fA-F]{6}$/.test(input.value) ? input.value.toLowerCase() : null);
        input.addEventListener('input', () => { const v = val(); if (v) { this.dragKey = k; this._edit(k, v, false); } });
        input.addEventListener('change', () => { const v = val(); this.dragKey = null; if (v) this._edit(k, v, true); });
      }
      ctl = h('div', { class: 'hv-cosctl' }, input);
      parent.appendChild(h('div', { class: 'hv-cosrow', 'data-cos': k }, lab, ctl, out));
      parent.appendChild(h('div', { class: 'hv-cosrow' }, h('span', {}), sw));
      set = (v) => {
        if (typeof v !== 'string' || !/^#[0-9a-fA-F]{6}$/.test(v)) return;
        if (input) input.value = v.toLowerCase();
        out.textContent = v.toLowerCase();
        for (const b of btns) b.classList.toggle('on', b.getAttribute('data-col') === v.toLowerCase());
      };
    } else if (f.type === 'range') {
      const lo = fin(f.lo) ? f.lo : 0, hi = fin(f.hi) && f.hi > lo ? f.hi : lo + 1;
      const step = fin(f.step) && f.step > 0 ? f.step : (hi - lo) / 100;
      const dec = PM.cosDec ? PM.cosDec(f) : 2;
      const unit = sstr(f.unit, 8);
      const r = h('input', { type: 'range', min: lo, max: hi, step, 'data-k': k, title: sstr(f.tip, 140), 'aria-label': label });
      const words = (v) => (unit ? fmt(v, dec) + ' ' + unit : lo >= 0 && hi <= 1 ? Math.round(v * 100) + '%' : fmt(v, dec));
      const read = () => { const v = Math.min(hi, Math.max(lo, Number(r.value))); return PM.roundD(Math.round((v - lo) / step) * step + lo, dec); };
      r.addEventListener('pointerdown', () => { this.dragKey = k; });
      r.addEventListener('input', () => { this.dragKey = k; const v = read(); out.textContent = words(v); this._edit(k, v, false); });
      r.addEventListener('change', () => { this.dragKey = null; const v = read(); out.textContent = words(v); this._edit(k, v, true); });
      r.addEventListener('pointerup', () => { if (this.dragKey === k) this.dragKey = null; });
      r.addEventListener('blur', () => { if (this.dragKey === k) this.dragKey = null; });
      r.addEventListener('keydown', (e) => { if (e.key !== 'Escape' && e.stopPropagation) e.stopPropagation(); });
      ctl = r;
      parent.appendChild(h('div', { class: 'hv-cosrow', 'data-cos': k }, lab, r, out));
      set = (v) => { if (fin(v)) { r.value = String(v); out.textContent = words(v); } };
    } else if (f.type === 'check') {
      const c = h('input', { type: 'checkbox', 'data-k': k, title: sstr(f.tip, 140), 'aria-label': label });
      c.addEventListener('change', () => this._edit(k, !!c.checked, true));
      ctl = c;
      parent.appendChild(h('div', { class: 'hv-cosrow', 'data-cos': k }, lab, h('div', { class: 'hv-cosctl' }, c), out));
      set = (v) => { c.checked = !!v; out.textContent = v ? 'on' : 'off'; };
    } else if (f.type === 'enum') {
      const list = (Array.isArray(f.list) ? f.list : []).filter((x) => typeof x === 'string').slice(0, 6);
      const box = h('div', { class: 'hv-enum', role: 'radiogroup', 'data-k': k });
      const btns = list.map((x) => {
        const b = h('button', { type: 'button', role: 'radio', 'data-v': x }, x);
        b.addEventListener('click', () => this._edit(k, x, true));
        box.appendChild(b);
        return b;
      });
      ctl = box;
      parent.appendChild(h('div', { class: 'hv-cosrow', 'data-cos': k }, lab, box, out));
      set = (v) => { for (const b of btns) { const on = b.getAttribute('data-v') === v; b.classList.toggle('on', on); b.setAttribute('aria-checked', on ? 'true' : 'false'); } };
    } else return;
    if (f.tip) parent.appendChild(h('div', { class: 'hv-tip' }, sstr(f.tip, 140)));
    this.cosCtl[k] = { el: ctl, set };
  }
  _looksValues(m) {
    if (m.cfg && typeof m.cfg === 'object') this._takeCfg(m.cfg);
    if (Array.isArray(m.presets)) this.presets = m.presets.filter((p) => p && typeof p.name === 'string').slice(0, 40);
    this._paintCos();
    this._paintPresets();
  }
  // the looks as shown: what this panel has changed but not yet sent, and the control being dragged, keep their values
  _takeCfg(cfg) {
    let clean = cfg;
    try { clean = PM.cleanCos(this.cosF, cfg, this.cfg)[0] || cfg; } catch (e) { clean = cfg; }
    for (const k in clean) if (k !== this.dragKey && !(k in this.pendingCfg)) this.cfg[k] = clean[k];
  }
  _paintCos() { for (const k in this.cosCtl) if (k !== this.dragKey && k in this.cfg) this.cosCtl[k].set(this.cfg[k]); }
  _paintPresets() {
    const sel = this.presetSel;
    if (!sel) return;
    const key = JSON.stringify(this.presets.map((p) => [p.name, !!p.builtin]));
    if (key !== this.presetKey) {                            // (the options made again only when the list changes)
      this.presetKey = key;
      const keep = sel.value;
      clear(sel);
      for (const p of this.presets) sel.appendChild(h('option', { value: p.name }, p.name + (p.builtin ? ' (the hive\'s)' : '')));
      if (this.presets.some((p) => p.name === keep)) sel.value = keep;
      else if (this.presets.length) sel.value = this.presets[0].name;
    }
    this._presetButtons();
  }
  _presetButtons() {
    if (!this.presetSel) return;
    const p = this.presets.find((x) => x.name === this.presetSel.value) || null;
    this.loadBtn.disabled = !p;
    this.delBtn.disabled = !p || !!p.builtin;
  }
  _edit(k, v, final) {
    if (this.closed) return;
    this.cfg[k] = v;
    this.pendingCfg[k] = v;
    const dv = this.game.hollow && this.game.hollow.devices;
    if (dv && dv.preview) { try { dv.preview(this.pos, { [k]: v }); } catch (e) { /* the device is not drawn */ } }
    if (this.cosCtl[k] && k !== this.dragKey) this.cosCtl[k].set(v);
    if (final) this._flushCfg(true);
    else {
      const now = this._now() * 1000;
      if (now - this.sendT >= 160) this._flushCfg(false);
      else if (!this.cfgTimer) this.cfgTimer = setTimeout(() => { this.cfgTimer = null; this._flushCfg(false); }, 160 - (now - this.sendT));
    }
  }
  _flushCfg(final) {
    clearTimeout(this.cfgTimer);
    this.cfgTimer = null;
    if (!Object.keys(this.pendingCfg).length) return;
    this.game.link.send({ t: 'hdev_cfg', pos: this.pos.slice(), cfg: this.pendingCfg, final: !!final });
    this.pendingCfg = {};
    this.sendT = this._now() * 1000;
  }
  _presetLoad() {
    const p = this.presets.find((x) => x.name === this.presetSel.value);
    if (!p) return;
    this._flushCfg(true);
    try {
      const [cfg] = PM.cleanCos(this.cosF, p.cfg, this.cfg);
      if (cfg) { this.cfg = Object.assign({}, cfg); const dv = this.game.hollow && this.game.hollow.devices; if (dv && dv.preview) dv.preview(this.pos, cfg); }
    } catch (e) { /* the server's answer brings it */ }
    this._paintCos();
    this.game.link.send({ t: 'hdev_preset', pos: this.pos.slice(), op: 'load', name: p.name });
    this._sound('click');
  }
  _presetSave() {
    const name = PM.presetName(this.nameIn.value);
    if (!name) { this._result('A preset\'s name is 1 to 24 plain characters.', false); return; }
    if (this.presets.some((p) => p.builtin && p.name === name)) { this._result('That name belongs to a built-in preset.', false); return; }
    this._flushCfg(true);
    this.game.link.send({ t: 'hdev_preset', pos: this.pos.slice(), op: 'save', name });
    this.nameIn.value = '';
    this._sound('click');
  }
  _presetDelete() {
    const p = this.presets.find((x) => x.name === this.presetSel.value);
    if (!p || p.builtin) return;
    this.game.link.send({ t: 'hdev_preset', pos: this.pos.slice(), op: 'delete', name: p.name, kind: this.dkind });
    this._sound('click');
  }
  _presetReset() {
    this._flushCfg(true);
    try {
      const d = PM.cosDefault(this.cosF);
      if (d) { this.cfg = Object.assign({}, d); const dv = this.game.hollow && this.game.hollow.devices; if (dv && dv.preview) dv.preview(this.pos, d); }
    } catch (e) { /* the server's answer brings it */ }
    this._paintCos();
    this.game.link.send({ t: 'hdev_preset', pos: this.pos.slice(), op: 'reset', name: '' });
    this._sound('click');
  }

  // ------------------------------------------------------------------------------------------- keys (CONTROLS 5.5)
  _key(e) {
    if (!e || this.closed) return false;
    const k = e.key;
    if (k === 'Escape') {
      if (this.hold) { this._holdCancel(this.hold.key); if (this.game.input) this.game.input.escUsed = true; return true; }
      return false;                                         // (the game closes the window: ui's own Escape)
    }
    const t = e.target, tag = t && t.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return false;
    if (e.ctrlKey && (k === 'f' || k === 'F')) return this._findFocus();
    if (e.ctrlKey || e.altKey || e.metaKey) return false;
    if (k === '[' || k === ']') {
      const i = this.tabIds.indexOf(this.tab);
      if (i < 0 || this.tabIds.length < 2) return false;
      this.setTab(this.tabIds[(i + (k === ']' ? 1 : this.tabIds.length - 1)) % this.tabIds.length], true);
      if (this.tabBtns[this.tab] && this.tabBtns[this.tab].focus) this.tabBtns[this.tab].focus();
      this._sound('click');
      return true;
    }
    if (k === '/') return this._findFocus();
    if (/^[0-9]$/.test(k) && this.slots > 1) {
      const i = k === '0' ? 9 : Number(k) - 1;
      if (i < this.slots) { this.setFocus(i, true); return true; }
      return false;
    }
    if ((k === 'ArrowLeft' || k === 'ArrowRight') && t && t.getAttribute && t.getAttribute('role') === 'tab') {
      const i = this.tabIds.indexOf(this.tab);
      this.setTab(this.tabIds[(i + (k === 'ArrowRight' ? 1 : this.tabIds.length - 1)) % this.tabIds.length], true);
      if (this.tabBtns[this.tab].focus) this.tabBtns[this.tab].focus();
      return true;
    }
    return false;
  }
  _findFocus() {
    const f = this.widgets.find;
    if (!f || !f.focusQuery) return false;
    if (this.wtab.find && this.wtab.find !== this.tab) this.setTab(this.wtab.find, true);
    f.focusQuery();
    return true;
  }

  // ------------------------------------------------------------------------------------------- the frame, the sounds
  _compact(on, save) {
    this.el.classList.toggle('hv-compact', !!on);
    this.compactBtn.classList.toggle('on', !!on);
    if (save) this.store.set('compact', !!on);
    for (const id in this.widgets) if (this.widgets[id].refit) this.widgets[id].refit();
  }
  _width(w) {
    const px = Math.max(360, Math.min(720, Math.round(w)));
    this.el.style.width = px + 'px';
    this.widePx = px;
    this._wideLayout();
  }
  _wideLayout() {
    const wide = (this.widePx || 420) >= 600;
    for (const id in this.panes || {}) this.panes[id].classList.toggle('hv-wide', wide);
  }
  _wireGrip() {
    let x0 = 0, w0 = 0, on = false;
    const move = (e) => { if (on) this._width(w0 + (x0 - e.clientX)); };
    const up = () => {
      if (!on) return;
      on = false;
      this.store.set('width', this.widePx || 420);
      if (typeof window !== 'undefined') { window.removeEventListener('pointermove', move); window.removeEventListener('pointerup', up); }
    };
    this.grip.addEventListener('pointerdown', (e) => {
      on = true;
      x0 = e.clientX;
      let r = null;
      try { r = this.el.getBoundingClientRect(); } catch (err) { r = null; }
      w0 = r && r.width ? r.width : this.widePx || 420;
      if (typeof window !== 'undefined') { window.addEventListener('pointermove', move); window.addEventListener('pointerup', up); }
    });
  }
  // quiet sounds of the interface (audio.js, at the player's effects volume; nothing without a sound card)
  _sound(name) {
    const au = this.game && this.game.audio;
    if (!au || !au.ctx || typeof au._tone !== 'function') return;
    try {
      if (name === 'click') { au._burst(2600, 0.022, 0.05, 6); au._tone(820, 0.03, 0.02, 'triangle'); }
      else if (name === 'tick') au._burst(3400, 0.014, 0.025, 9);
      else if (name === 'clunk') { au._burst(150, 0.12, 0.12, 1.4, 'lowpass'); au._tone(68, 0.12, 0.05, 'sine', 0.7); }
      else if (name === 'clack') { au._burst(1300, 0.05, 0.1, 4); au._burst(640, 0.07, 0.08, 3, 'bandpass', 0.045); }
      else if (name === 'thrum') { au._tone(58, 0.55, 0.06, 'sine', 0.92); au._tone(116, 0.4, 0.02, 'triangle', 0.92); }
      else if (name === 'found') { au._tone(392, 0.14, 0.025, 'sine', 1.5); au._tone(587, 0.18, 0.02, 'sine', 1.3, 0.09); }
    } catch (e) { /* no sound */ }
  }
  // a low hum rising while a key is held, cut off when it is let go
  _hum(need) {
    const au = this.game && this.game.audio;
    if (!au || !au.ctx || !au.master) return null;
    try {
      const c = au.ctx, t = c.currentTime;
      const o = c.createOscillator(), g = c.createGain();
      o.type = 'sine';
      o.frequency.setValueAtTime(52, t);
      o.frequency.linearRampToValueAtTime(104, t + Math.max(0.3, need || 1));
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(0.045 * (au.vol && fin(au.vol.effects) ? au.vol.effects : 1), t + 0.15);
      o.connect(g); g.connect(au.master);
      o.start(t);
      return { stop: () => { try { const t2 = c.currentTime; g.gain.setTargetAtTime(0, t2, 0.04); o.stop(t2 + 0.25); } catch (e) { /* stopped */ } } };
    } catch (e) { return null; }
  }

  // ------------------------------------------------------------------------------------------- every frame (devices.js)
  tick(dt) {
    if (this.closed) return;
    const d = fin(dt) && dt > 0 ? Math.min(dt, 0.25) : 0;
    const now = this._now();
    this.tickT -= d;
    if (this.tickT <= 0) {
      this.tickT = 0.5;
      const g = this.game, p = g.player && g.player.pos;
      const far = p ? Math.hypot(p[0] - (this.pos[0] + 0.5), p[1] - (this.pos[1] + 0.5), p[2] - (this.pos[2] + 0.5)) > CLOSE_R : false;
      const id = g.world && g.world.get ? g.world.get(this.pos[0], this.pos[1], this.pos[2]) : -1;
      const b = id >= 0 && g.reg && g.reg.blocks ? g.reg.blocks[id] : null;
      const gone = id >= 0 && !(b && typeof b.name === 'string' && b.name.startsWith('hdev_')) && !this._console(id, b);
      if (far || gone || this.gone || (g.player && g.player.dead)) { this._close(); return; }
    }
    // the hold's ring, from this browser's clock
    if (this.hold) {
      const p = Math.min(1, (now - this.hold.t0) / Math.max(0.05, this.hold.need || 1));
      this._ring(p);
      if (p >= 1 && !this.hold.full) this.hold.full = true;
    }
    // acts unanswered for 2 s: the control comes back, and says so
    for (const [rid, rec] of this.acts) {
      if (now - rec.t0 < ANSWER_S) continue;
      this.acts.delete(rid);
      this._pending(rec.w, false);
      if (this.hold && this.hold.rid === rid) continue;
      this._result('No answer.', false);
    }
    if (this.resultT > 0) { this.resultT -= d; if (this.resultT <= 0) this.resultEl.textContent = ''; }
    for (const [key, until] of this.armedKeys) if (until <= now) this.armedKeys.delete(key);
    // values that waited for the player to let go
    for (const id in this.queued) { const w = this.widgets[id]; if (!w) { delete this.queued[id]; continue; } if (!w.busy()) this._set(id, w, this.queued[id]); }
    // brightness eases toward its target, at most 0.2 a frame (the light rule)
    if (this.easing.size) {
      const k = Math.min(0.2, 0.2 * d * 60);
      for (const [el, want] of this.easing) {
        const cur = Number(el.style.opacity);
        const c = fin(cur) ? cur : want;
        const nx = Math.abs(want - c) <= k ? want : c + Math.sign(want - c) * k;
        el.style.opacity = nx.toFixed(3);
        if (nx === want) this.easing.delete(el);
      }
    }
    for (const id in this.widgets) {
      const w = this.widgets[id];
      const tab = this.wtab[id];
      try { w.tick(d, now, tab === 'head' || tab === this.tab); } catch (e) { logOnce('a widget\'s frame', e); }
    }
  }
  // a console cell of the device (LAYOUT's hollow_socket: CONTROLS 2.3's reference cell of a big or hanging device)
  _console(id, b) { return !!(b && b.name === 'hollow_socket'); }

  _close() {
    const w = this.game.ui && this.game.ui.find && this.game.ui.find('hdev');
    if (w && w.obj === this) this.game.ui.close(w);
    else this.dispose();
  }

  // (the window closed: by Escape, the cross, Close, or itself)
  dispose() {
    if (this.closed) return;
    if (this.hold) this._holdCancel(this.hold.key);
    this._flushCfg(true);
    this.closed = true;
    clearTimeout(this.cfgTimer);
    clearTimeout(this.focusTimer);
    if (typeof window !== 'undefined' && window.removeEventListener) window.removeEventListener('keydown', this._onKeyWin, true);
    if (this._mq) {
      try { if (typeof this._mq.removeEventListener === 'function') this._mq.removeEventListener('change', this._onMq); else if (typeof this._mq.removeListener === 'function') this._mq.removeListener(this._onMq); } catch (e) { /* gone */ }
      this._mq = null;
    }
    for (const id in this.widgets) { try { this.widgets[id].dispose(); } catch (e) { /* gone */ } }
    if (this.superseded) return;
    try { this.game.link.send({ t: 'hdev_close', pos: this.pos.slice() }); } catch (e) { /* the link is gone */ }
  }
}
