// The Breeder's control panel (right-click the machine): docked on the right with the world still in view.  Who is in
// the canister and who is in the frame, where the cycle is, how many it has made, how far along she is, and a live
// Pain meter worked out by the very formula the machine drives through her (breeder_pose.js painFor, on the Fertility
// Time it can really reach); Fertility Time (faster is more painful), the pause between cycles, the switch, the accent
// colour, Run cycle now, Release (asks first), Reset.  Applied live (a local preview at once, sent to the server at
// most every 160 ms while dragging and once more on release).  Escape closes it; it closes itself when you walk off,
// the machine goes or you die.  The mirror of the server's panel protocol (sim/breeder.py _message).
import { h, panel, clear } from './util.js';
import { icon } from './icons.js';
import * as BP from './breeder_pose.js';

const SEND_MS = 160;          // at most one settings message this often while a control is dragged
const CLOSE_R = 10;           // the panel closes when you are farther than this from the machine
const BAND_COL = ['#01febd', '#cfe86a', '#ffb84a', '#ff4a62', '#c01c60'];
const COMPASS = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
const PHASE_WORD = { idle: 'Idle', impregnate: 'Inseminating', pregnant: 'Pregnant', birth: 'Giving birth', pause: 'Resting' };

const sgn = (v) => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v);

export function breederMenu(game, m) { return new BreederMenu(game, m); }

class BreederMenu {
  constructor(game, m) {
    this.game = game;
    this.kind = 'breeder';
    this.pos = (m.pos || [0, 0, 0]).map((v) => Math.floor(Number(v)));
    this.cfg = BP.cleanCfg(m.cfg).cfg;
    this.ctl = {};                 // cfg key -> {el, set(v), out, note}
    this.dragKey = null;           // the control the pointer is holding (another browser's echo never moves it)
    this.pending = {};
    this.sendT = 0;
    this.timer = null;
    this.tickT = 0;
    this.closed = false;
    this.male = null; this.female = null; this.maleName = null; this.femaleName = null;
    this.phase = 'idle'; this.cycles = 0; this.preg = 0; this.pain = 0; this.comfort = null;
    this.el = panel('Breeder', { id: 'breeder-panel', cls: 'docked', icon: 'birth' });
    this._build();
    this.refresh(m);
  }

  samePos(p) { return Array.isArray(p) && p.length >= 3 && Math.floor(p[0]) === this.pos[0] && Math.floor(p[1]) === this.pos[1] && Math.floor(p[2]) === this.pos[2]; }

  // ------------------------------------------------------------------------------------------- what the server says
  // breeder_open (the panel opened, or opened again): everything
  refresh(m) {
    if (!m) return;
    this.v = Number(m.v) || 0;
    this.creative = !!m.creative;
    this.canRelease = !!m.can_release;
    this.gone = false;
    if (!this.dragKey) this.cfg = BP.cleanCfg(m.cfg).cfg;
    this._readState(m);
    this._setControls();
    this._header();
  }

  // breeder_state (any browser's change, the server's clamping, the occupants, the cycle)
  onState(m) {
    if (!m || !this.samePos(m.pos)) return;
    if (m.gone) { this.gone = true; this._close(); return; }
    if (Number(m.v) < this.v) return;                               // (a late, older state)
    this.v = Number(m.v) || 0;
    const cfg = BP.cleanCfg(m.cfg).cfg;
    // what this panel has changed but not yet sent stays as it is shown; everything else follows the server
    for (const k of BP.KEYS) if (k !== this.dragKey && !(k in this.pending)) this.cfg[k] = cfg[k];
    this._readState(m);
    this._setControls();
    this._header();
  }

  _readState(m) {
    if (m.male !== undefined) this.male = m.male || null;
    if (m.female !== undefined) this.female = m.female || null;
    if (m.male_name !== undefined) this.maleName = m.male_name || null;
    if (m.female_name !== undefined) this.femaleName = m.female_name || null;
    if (typeof m.phase === 'string') this.phase = m.phase;
    if (Number.isFinite(m.cycles)) this.cycles = m.cycles;
    if (Number.isFinite(m.preg)) this.preg = m.preg;
    if (Number.isFinite(m.pain)) this.pain = m.pain;
    if (typeof m.comfort === 'string') this.comfort = m.comfort;
  }

  // ------------------------------------------------------------------------------------------- building it
  _build() {
    const b = this.el.body;
    b.classList.add('dp-body');
    // the header: who is in each slot, where the cycle is, how many, how far along, how it feels
    this.maleRow = h('div', { class: 'dp-who' });
    this.femaleRow = h('div', { class: 'dp-who' });
    this.phaseRow = h('div', { class: 'dp-act muted' });
    this.meterFill = h('div', { class: 'dp-fill' });
    this.meterTxt = h('span', { class: 'dp-mtxt' });
    this.meter = h('div', { class: 'dp-meter', title: 'The pain the machine drives through her at this Fertility Time: faster is more painful' },
      h('span', { class: 'dp-ml' }, 'Pain'), h('div', { class: 'dp-bar' }, this.meterFill), this.meterTxt);
    this.hint = h('div', { class: 'dp-hint' });
    b.appendChild(h('div', { class: 'dp-head' }, this.maleRow, this.femaleRow, this.phaseRow, this.meter, this.hint));
    const sec = (title, ic) => { const s = h('div', { class: 'dp-section' }, h('div', { class: 'dp-st' }, ic ? icon(ic) : null, title)); b.appendChild(s); return s; };
    // the cycle
    let s = sec('Cycle', 'birth');
    this._slider(s, 'fertility', 'Fertility Time', 5, 600, 1, 'How long she stays pregnant (the child’s time inside her). Faster is more painful.');
    this._slider(s, 'pause', 'Pause', 1, 120, 1, 'How long the machine rests between cycles (the few moments).');
    this._check(s, 'running', 'Running', 'Switched on: it needs a man in the canister and a woman in the frame');
    this.runBtn = h('button', { class: 'btn small primary', title: 'Start a cycle at once (needs both in, and the switch on)', onclick: () => this._run() }, icon('play'), 'Run cycle now');
    s.appendChild(h('div', { class: 'dp-prow' }, this.runBtn));
    // the look
    s = sec('Accent', 'spark');
    this._colour(s, 'color', 'Accent colour', 'The frame, the canister ring and the panel');
    const sw = h('div', { class: 'dp-swatches' });
    for (const [c, nm] of [['#ff5d8f', 'rose'], ['#63e6ff', 'cyan'], ['#7cff9a', 'green'], ['#ffd166', 'amber'], ['#ff5d5d', 'red'], ['#b388ff', 'violet']]) {
      sw.appendChild(h('button', { title: nm, style: { background: c }, onclick: () => this._edit({ color: c }, true) }));
    }
    s.appendChild(h('div', { class: 'dp-row' }, h('span', { class: 'dp-l' }), sw));
    // the slots
    s = sec('Slots', 'door');
    this.relMaleTxt = h('span', {}, 'Release man');
    this.relMaleBtn = h('button', { class: 'btn small danger', onclick: () => this._release('male') }, icon('door'), this.relMaleTxt);
    this.relFemaleTxt = h('span', {}, 'Release woman');
    this.relFemaleBtn = h('button', { class: 'btn small danger', onclick: () => this._release('female') }, icon('door'), this.relFemaleTxt);
    s.appendChild(h('div', { class: 'dp-prow' }, this.relMaleBtn, this.relFemaleBtn));
    // the footer
    b.appendChild(h('div', { class: 'dp-foot' },
      h('button', { class: 'btn', title: 'Every setting back to its default (the facing kept)', onclick: () => this._reset() }, icon('reset'), 'Reset'),
      h('div', { class: 'grow' }),
      h('button', { class: 'btn', onclick: () => this._close() }, icon('close'), 'Close')));
  }

  _slider(parent, k, label, lo, hi, step, tip) {
    const sp = BP.SPEC[k];
    const r = h('input', { type: 'range', min: lo, max: hi, step, 'data-k': k, title: tip || '' });
    const out = h('span', { class: 'dp-v' });
    const note = h('div', { class: 'dp-note' });
    const read = () => {
      const v = Number(r.value);
      return BP.roundD(Math.min(sp[2], Math.max(sp[1], v)), sp[4]);
    };
    r.addEventListener('pointerdown', () => { this.dragKey = k; });
    r.addEventListener('input', () => { this.dragKey = k; this._edit({ [k]: read() }, false); });
    r.addEventListener('change', () => { this.dragKey = null; this._edit({ [k]: read() }, true); });
    parent.appendChild(h('div', { class: 'dp-row' }, h('span', { class: 'dp-l', title: tip || '' }, label), h('div', { class: 'dp-ctl' }, r), out));
    parent.appendChild(note);
    this.ctl[k] = { el: r, out, note, set: (v) => { r.value = v; } };
  }

  _check(parent, k, label, tip) {
    const c = h('input', { type: 'checkbox', 'data-k': k, title: tip || '' });
    c.addEventListener('change', () => this._edit({ [k]: c.checked }, true));
    parent.appendChild(h('div', { class: 'dp-row' }, h('span', { class: 'dp-l', title: tip || '' }, label), h('div', { class: 'dp-ctl' }, c), h('span', { class: 'dp-v' })));
    this.ctl[k] = { el: c, set: (v) => { c.checked = !!v; } };
  }

  _colour(parent, k, label, tip) {
    const c = h('input', { type: 'color', 'data-k': k, title: tip || '' });
    const out = h('span', { class: 'dp-v mono' });
    const val = () => (/^#[0-9a-fA-F]{6}$/.test(c.value) ? c.value.toLowerCase() : null);
    c.addEventListener('input', () => { const v = val(); if (v) { this.dragKey = k; this._edit({ [k]: v }, false); } });
    c.addEventListener('change', () => { const v = val(); this.dragKey = null; if (v) this._edit({ [k]: v }, true); });
    parent.appendChild(h('div', { class: 'dp-row' }, h('span', { class: 'dp-l', title: tip || '' }, label), h('div', { class: 'dp-ctl' }, c), out));
    this.ctl[k] = { el: c, out, set: (v) => { c.value = v; } };
  }

  // ------------------------------------------------------------------------------------------- showing the values
  _setControls() {
    for (const k of BP.KEYS) {
      const c = this.ctl[k];
      if (!c || k === this.dragKey) continue;
      c.set(this.cfg[k]);
    }
    this._values();
  }

  _values() {
    const c = this.cfg;
    const out = (k, text, note) => { const x = this.ctl[k]; if (!x) return; if (x.out) x.out.textContent = text; if (x.note) { x.note.textContent = note || ''; x.note.style.display = note ? '' : 'none'; } };
    const pain = BP.painFor(c.fertility);
    out('fertility', Math.round(c.fertility) + ' s', c.fertility <= 10 ? 'agony: she will feel every second' : c.fertility >= 120 ? 'a slow, dull ache' : '');
    out('pause', Math.round(c.pause) + ' s', '');
    out('color', c.color);
    this._pain = pain;
  }

  _header() {
    if (this.closed) return;
    const name = (n) => n || 'nobody';
    this.maleRow.textContent = 'Canister: ' + (this.male ? (this.maleName || 'the man') : 'empty');
    this.femaleRow.textContent = 'Frame: ' + (this.female ? (this.femaleName || 'the woman') : 'empty');
    const pw = PHASE_WORD[this.phase] || this.phase;
    this.phaseRow.textContent = pw + '  ·  ' + this.cycles + ' cycle' + (this.cycles === 1 ? '' : 's') +
      (this.female && this.preg > 0 ? '  ·  ' + Math.round(this.preg * 100) + '% along' : '');
    const pain = this._pain !== undefined ? this._pain : BP.painFor(this.cfg.fertility);
    const band = BP.comfortBand(pain);
    this.meterFill.style.width = Math.round(pain * 100) + '%';
    this.meterFill.style.background = BAND_COL[band];
    this.meterTxt.textContent = Math.round(pain * 100) + '% · ' + BP.comfortWord(pain);
    this.meterTxt.style.color = BAND_COL[band];
    const hints = [];
    if (!this.male || !this.female) hints.push('J with a capsule selected puts someone in the slot their sex fits.');
    if (!this.cfg.running) hints.push('Switched off.');
    this.hint.textContent = hints.join('  ');
    this.relMaleBtn.disabled = !this.male;
    this.relFemaleBtn.disabled = !this.female;
    this.runBtn.disabled = !(this.cfg.running && this.male && this.female);
    if (!this.male && this._relArmM) this._disarm('male');
    if (!this.female && this._relArmF) this._disarm('female');
  }

  // ------------------------------------------------------------------------------------------- changing things
  // a change made here: shown at once (the machine and the pain meter too), sent - throttled while dragging
  _edit(patch, final) {
    if (this.closed) return;
    this.cfg = BP.cleanCfg(patch, this.cfg).cfg;
    if (this.game.breeders) this.game.breeders.preview(this.pos, patch);
    Object.assign(this.pending, patch);
    this._values();
    this._header();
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
    const keys = Object.keys(this.pending);
    if (!keys.length && !final) return;
    const [x, y, z] = this.pos;
    this.game.link.send({ t: 'breeder_cfg', x, y, z, cfg: this.pending, final: !!final });
    this.pending = {};
    this.sendT = performance.now();
  }

  _run() {
    this._flush(true);
    const [x, y, z] = this.pos;
    this.game.link.send({ t: 'breeder_run', x, y, z });
  }

  _reset() {
    this._flush(true);
    const patch = Object.assign({}, BP.DEFAULTS, { face: this.cfg.face });
    this.cfg = BP.cleanCfg(patch, this.cfg).cfg;
    if (this.game.breeders) this.game.breeders.preview(this.pos, patch);
    const [x, y, z] = this.pos;
    this.game.link.send({ t: 'breeder_cfg', x, y, z, cfg: patch, final: true });
    this._setControls();
    this._header();
  }

  _release(slot) {
    if (!this[slot]) return;
    const armKey = slot === 'male' ? '_relArmM' : '_relArmF';
    const txt = slot === 'male' ? this.relMaleTxt : this.relFemaleTxt;
    const btn = slot === 'male' ? this.relMaleBtn : this.relFemaleBtn;
    if (!this[armKey]) {
      this[armKey] = true;
      const nm = ((slot === 'male' ? this.maleName : this.femaleName) || 'them').split(' ')[0];
      txt.textContent = 'Release ' + nm + '?';
      btn.classList.add('armed');
      this['_relT_' + slot] = setTimeout(() => this._disarm(slot), 3000);
      return;
    }
    this._disarm(slot);
    this._flush(true);
    const [x, y, z] = this.pos;
    this.game.link.send({ t: 'breeder_release', x, y, z, slot });
  }

  _disarm(slot) {
    const armKey = slot === 'male' ? '_relArmM' : '_relArmF';
    this[armKey] = false;
    clearTimeout(this['_relT_' + slot]);
    const txt = slot === 'male' ? this.relMaleTxt : this.relFemaleTxt;
    const btn = slot === 'male' ? this.relMaleBtn : this.relFemaleBtn;
    txt.textContent = slot === 'male' ? 'Release man' : 'Release woman';
    btn.classList.remove('armed');
  }

  // every half second: close if you walked off, the machine went, you died, or the block is no longer a breeder
  tick(dt) {
    if (this.closed) return;
    this.tickT -= dt;
    if (this.tickT > 0) return;
    this.tickT = 0.5;
    const g = this.game, p = g.player && g.player.pos;
    const far = p ? Math.hypot(p[0] - (this.pos[0] + 0.5), p[1] - (this.pos[1] + 0.5), p[2] - (this.pos[2] + 0.5)) > CLOSE_R : false;
    const bid = g.breeders ? g.breeders.blockId : -1;
    const id = g.world ? g.world.get(this.pos[0], this.pos[1], this.pos[2]) : -1;
    if (far || this.gone || (g.player && g.player.dead) || (id >= 0 && bid >= 0 && id !== bid)) { this._close(); return; }
    this._header();
  }

  _close() {
    const w = this.game.ui && this.game.ui.find('breeder');
    if (w && w.obj === this) this.game.ui.close(w);
    else this.dispose();
  }

  // (the window closed: by Escape, the cross, Close, or itself)
  dispose() {
    if (this.closed) return;
    if (Object.keys(this.pending).length) this._flush(true);
    this.closed = true;
    clearTimeout(this.timer);
    clearTimeout(this._relT_male); clearTimeout(this._relT_female);
    const [x, y, z] = this.pos;
    try { this.game.link.send({ t: 'breeder_close', x, y, z }); } catch (e) { /* gone */ }
  }
}
