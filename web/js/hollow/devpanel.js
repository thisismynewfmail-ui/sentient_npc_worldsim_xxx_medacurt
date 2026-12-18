// The Hollow's device panel (docs/hollow.md "The device panel"): right-click or E on a device's anchor, or "Device" in a held
// captive's menu. Docked on the right with the world still in view, like the Display Stand's (displaymenu.js): what the
// device is and does, the hive's power and the device's own state, each occupant's condition (who she is, what she is
// doing, meters for blood, fear and consciousness and the device's own - the plasma a frame has drawn, a cocoon's hold on
// her bones, a cradle's hush, a crowned worker's energy), the actions the server offers (enabled, or disabled with the
// reason; freeing her asks for a second click within 3 s), and the device's cosmetic settings (colour, ranges, checks)
// applied live - sent at most every 160 ms while dragging and once more on release, a value being dragged never moved by
// an echo. It closes itself beyond 9 m, when the device goes or when you die; closing tells the server.
import { h, panel, clear } from '../util.js';
import { icon } from '../icons.js';

const SEND_MS = 160;          // at most one settings message this often while a control is dragged
const CLOSE_R = 9;            // the panel closes when you are farther than this from the device
const ARM_MS = 3000;          // a free action waits this long for its second click
const STYLE_ID = 'hdev-panel-style';

// what each device is for, in a line or two
const DESC = {
  berth: 'A stasis pod in the hive\'s rack. Whoever lies in it is held in a cold sleep: nothing about her changes while the pod runs. If the hive\'s power fails, the pod fails and she wakes inside it.',
  frame: 'Clamps a woman upright and draws her blood up into the Lumen Gland, which keeps the plasma and grows a gem from it; the rest flows back. Long sessions leave her pale, cold and faint.',
  cocoon: 'Seals her in amber resin to the face. The resin leaches minerals from her bones and grows crystal geodes on its shell over days.',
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
  count: 'Counting under her breath to stay calm', claustro: 'Fighting the closeness of the shell', listen: 'Listening',
  shield: 'Holding a memory back', drift: 'Drifting, murmuring', relive: 'Reliving something', haze: 'Fighting the haze',
  calm: 'Flat and calm, drugged', hum: 'Humming as she is made to', break: 'Breaking the chord', speak: 'Speaking as she is made to',
  silence: 'Holding her silence', work: 'Working, her hands not her own', resist: 'Resisting the crown', walk: 'Walking the wheel',
  slump: 'Slumped, driven on', terror: 'Terrified',
};
// ... and as a kind of its own has it (the server's words, captive_mind.WORDS): the echo seated under its bell, the Maw's
// search, the Memory Loom's filaments. Keyed by the mode her snapshot carries (hold.m), which is not always the mind's own:
// captive_mind.SPEC shows a mode by its first field, so the echo's rage arrives as 'struggle' (the people suite checks every
// mode of these kinds against the server's tables)
const KIND_WORDS = {
  'echo.speak': 'Made to speak', 'echo.silence': 'Holding her voice back', 'echo.struggle': 'Raging at the bell',
  'echo.despair': 'Weeping under the bell',
  'maw.terror': 'Rigid with terror', 'maw.struggle': 'Struggling in the arch',
  'memory.shield': 'Shielding her home from the filaments', 'memory.panic': 'Panicking under the filaments',
  'memory.plead': 'Begging it to stop', 'memory.relive': 'Reliving what it reads', 'memory.drift': 'Drifting, emptied',
  'memory.despair': 'Weeping under the halo',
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

export function devicePanel(game, m) { return new DevicePanel(game, m || {}); }

class DevicePanel {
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
    }
    this.actEl.style.display = general ? '' : 'none';
  }

  _fields() {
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
        this.arm = { btn, txt, label: txt.textContent };
        txt.textContent = this.arm.label.replace(/[.?!]*$/, '') + '?';
        btn.classList.add('armed');
        this.arm.t = setTimeout(() => this._disarm(), ARM_MS);
        return;
      }
      this._disarm();
    }
    this._flush(true);
    this.game.link.send({ t: 'hdev_act', pos: this.pos.slice(), a: a.a, slot: num(a.slot) ?? null });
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
