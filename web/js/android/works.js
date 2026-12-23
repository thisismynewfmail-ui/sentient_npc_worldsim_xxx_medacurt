// The Android Factory's window and the Recycling Centre's (sentient/androids/works.py sends what is in them, and does what they ask).
//
//   factory    For sale: the ones in the pods and the crates, each as they are - who came out of the mould is on the card.   Made to
//              order: a class, a model, a name.   Parts: a limb or a body off the shelf.   The bench: every part you have with you, and
//              every part of every android with you, and what it costs to have it one better or as new
//   recycler   The racks: heads, and the day on the tag.   The yard: what is in the bins.   Sell: by weight - or into the press
import { h, clear, clamp, panel, titleCase, fmtMoney } from '../util.js';
import { icon } from '../icons.js';
import { later, partLater, warm } from './icons.js';
import { Portrait, still } from '../portrait.js';
import { AndroidModel } from './model.js';
import { pips, Q_NAME, Q_COL, SLOT_NAME } from './panel.js';
import { uiConfirm } from '../dialog.js';

const CODE = { basic: 'b', fembot: 'f', nandroid: 'n', labor: 'l', tracked: 't' }, SC = { head: 'h', torso: 't', l_arm: 'la', r_arm: 'ra', l_leg: 'll', r_leg: 'rl' };
const lookOf = (cls, mdl, slot, q = 5) => `${CODE[cls]}.${mdl}.${SC[slot]}.${q}.777777700000`;
const bodyOf = (cls, mdl) => ['torso', 'l_arm', 'r_arm', 'l_leg', 'r_leg'].filter((s) => cls !== 'tracked' || !s.endsWith('leg')).map((s) => lookOf(cls, mdl, s)).join('+');

// a whole one, standing, as a picture
const seen = new Map();
export function figure(app, w = 150, hgt = 210) {
  const key = [app.head, app.body, JSON.stringify(app.outfit || {}), w, hgt].join('|'); let c = seen.get(key); if (c) return c;
  warm();
  try {
    const m = new AndroidModel(Object.assign({ android: 1, sex: 'f', age: 30, seed: 3, dirt: 0, outfit: {} }, app)); m.power = 1;
    for (let i = 0; i < 3; i++) m.update(0.05, { anim: 'idle', ad: { f: 'whole', c: 1, g: 0, l: undefined }, yaw: 0 }, {});
    m.group.updateMatrixWorld(true); c = still(m.group, { w, h: hgt, fit: 0.95, yaw: Math.PI - 0.42, pitch: 0.06 }); m.dispose();
  } catch (e) { console.error('android figure:', e); c = document.createElement('canvas'); }
  if (seen.size > 120) seen.delete(seen.keys().next().value);
  seen.set(key, c); return c;
}
const pic = (app) => later(104, 150, () => figure(app, 104, 150));
const part = (look, cls = '', dark = false) => partLater(look, null, 96, !dark, 'wk-ic' + (cls ? ' ' + cls : ''));

export class WorksWindow {
  constructor(game, m) {
    this.game = game; this.kind = 'works'; this.m = m; this.tab = m.tab || (m.kind === 'factory' ? 'buy' : 'racks'); this.sel = null; this.cls = 'nandroid'; this.mdl = 0; this.slot = 'r_arm'; this.fs = ''; this.names = {};
    this.el = panel(m.name || (m.kind === 'factory' ? 'Android Factory' : 'Recycling Centre'), { cls: 'works-win', style: { width: '1080px' }, icon: m.kind === 'factory' ? 'gears' : 'trash' });
    this.head = h('div', { class: 'wk-head' }); this.tabs = h('div', { class: 'tabs' }); this.box = h('div', { class: 'wk-box' });
    this.el.body.append(this.head, this.tabs, this.box);
    this.stage = h('canvas', { width: 250, height: 340, class: 'npc-live wk-live' }); this.live = null;
    this.render(); this.tick = setInterval(() => this._jobs(), 200);
  }
  dispose() { clearInterval(this.tick); if (this.live) this.live.dispose(); if (!this.gone) this.game.link.send({ t: 'andw_close' }); }
  send(t, o) { this.game.link.send(Object.assign({ t }, o || {})); if (this.game.audio) this.game.audio.click(); }
  refresh(m) { if (m) { this.m = m; this.got = performance.now(); } this.render(); }

  render() {
    const m = this.m, fac = m.kind === 'factory', own = m.own;
    clear(this.head).append(h('span', { class: 'muted' }, own ? 'Your own ' + (fac ? 'cradle: it works for scrap metal.' : 'press.') : fac ? 'Units, bodies and limbs, made and mended' + (m.town ? ' · ' + m.town : '') + '.' : 'Heads and parts by weight' + (m.town ? ' · ' + m.town : '') + '.'), h('span', { class: 'right wk-purse' }, icon('coin'), fmtMoney(m.wallet || 0)));
    const T = fac ? [['buy', 'For sale', 'figure'], ['order', 'Made to order', 'craft'], ['parts', 'Parts', 'gear'], ['repair', 'Repair bench', 'heal']].filter(([k]) => !own || k === 'repair') : [['racks', 'The racks', 'warn'], ['yard', 'The yard', 'crate'], ['sell', 'Sell or scrap', 'scales']].filter(([k]) => !own || k === 'sell');
    if (!T.some(([k]) => k === this.tab)) this.tab = T[0][0];
    clear(this.tabs).append(...T.map(([k, l, i]) => h('div', { class: 'tab' + (this.tab === k ? ' active' : ''), onclick: () => { this.tab = k; this.sel = null; this.render(); } }, icon(i), l)));
    const top = this.list ? this.list.scrollTop : 0; this.list = null; clear(this.box); this[{ buy: '_buy', order: '_order', parts: '_parts', repair: '_repair', racks: '_racks', yard: '_yard', sell: '_sell' }[this.tab]]();
    if (this.list) this.list.scrollTop = top;
  }

  // the one that is picked out, on its feet, looking at you
  _stage(app, key) {
    if (!this.live) this.live = new Portrait(this.stage, { mode: 'full', fov: 26 });
    if (this._sk !== key) { this._sk = key; this.live.setApp(app); this.live.setState({ anim: 'idle', expr: ['content', 0.3], ad: { f: 'whole', c: 1, g: 0 } }); }
    return this.stage;
  }
  _price(v, k = 'Buy') { const can = this.game.creative || (this.m.wallet || 0) >= v; return { can, text: `${k} · ${fmtMoney(v)}` }; }

  // ---------------------------------------------------------------------------------------- the factory
  _buy() {
    const L = this.m.units || [];
    if (!L.length) { this.box.appendChild(h('div', { class: 'muted wk-none' }, 'Nothing in the pods and nothing in the crates today.')); return; }
    if (!this.sel || !L.some((u) => u.id === this.sel)) this.sel = L[0].id;
    const u = L.find((q) => q.id === this.sel), nm = h('input', { type: 'text', maxlength: 24, value: this.names[u.id] ?? u.name, style: { width: '170px' } }), P = this._price(u.price);
    nm.addEventListener('input', () => { this.names[u.id] = nm.value; }); nm.addEventListener('keydown', (e) => e.stopPropagation());
    this.list = h('div', { class: 'wk-cards scroll' }, L.map((q) => h('div', { class: 'wk-card' + (q.id === this.sel ? ' sel' : ''), onclick: () => { this.sel = q.id; this.render(); } }, pic(q.app), h('b', {}, q.name), h('span', { class: 'muted' }, q.model), h('span', { class: 'price' }, fmtMoney(q.price)), q.pod ? h('span', { class: 'tag good' }, 'in the light') : null)));
    this.box.append(h('div', { class: 'wk-two' }, this.list, h('div', { class: 'wk-side' }, this._stage(u.app, 'u' + u.id), h('div', { class: 'wk-txt' },
      h('div', { class: 'and-model' }, h('b', {}, u.name), h('span', { class: 'muted' }, ` ${u.model} · ${u.label}`)), h('div', { class: 'muted' }, `${u.maker}, ${u.made} · ${u.q}`), h('p', {}, '“' + u.blurb + '”'),
      h('div', {}, (u.tags || []).map((t) => h('span', { class: 'tag' }, t.replace(/_/g, ' ')))), (u.traits || []).length ? h('div', { class: 'wk-odd' }, 'Not like the others: ', u.traits.map((t) => h('span', { class: 'tag bad' }, t))) : null,
      h('div', { class: 'row wk-go' }, h('span', { class: 'muted' }, 'Call it'), nm, h('button', { class: 'btn primary', disabled: !P.can, onclick: () => this.send('andw_buy', { id: u.id, name: (this.names[u.id] || '').trim() || undefined }) }, icon('coin'), P.text)),
      P.can ? null : h('div', { class: 'muted' }, 'You haven\'t the money.')))));
  }

  _classes(only) { const C = (this.game.reg.androids || {}).classes || []; return only ? C.filter(only) : C; }
  _pickClass(C) { return h('div', { class: 'wk-cls' }, C.map((c) => h('button', { class: 'btn small' + (this.cls === c.key ? ' on' : ''), title: c.blurb, onclick: () => { this.cls = c.key; this.mdl = 0; this.render(); } }, c.short || c.label))); }

  _order() {
    const C = this._classes(), c = C.find((q) => q.key === this.cls) || C[0]; if (!c) return; this.cls = c.key; const md = c.models[this.mdl] || c.models[0], pr = ((this.m.prices || {})[c.key] || [])[this.mdl] || 0, P = this._price(pr, 'Have it made');
    const app = (i) => ({ android: 1, cls: c.key, head: lookOf(c.key, i, 'head'), body: bodyOf(c.key, i), outfit: {}, seed: 7 + i, sex: 'f', age: 30 });
    const nm = h('input', { type: 'text', maxlength: 24, placeholder: 'a name (or theirs)', value: this.names.order || '', style: { width: '180px' } }); nm.addEventListener('input', () => { this.names.order = nm.value; }); nm.addEventListener('keydown', (e) => e.stopPropagation());
    this.list = h('div', { class: 'wk-cards scroll' }, c.models.map((q, i) => h('div', { class: 'wk-card' + (i === this.mdl ? ' sel' : ''), onclick: () => { this.mdl = i; this.render(); } }, pic(app(i)), h('b', {}, q.name), h('span', { class: 'muted' }, q.maker + ', ' + q.year))));
    this.box.append(this._pickClass(C), h('div', { class: 'wk-two' }, this.list, h('div', { class: 'wk-side' }, this._stage(app(this.mdl), 'o' + c.key + this.mdl), h('div', { class: 'wk-txt' }, h('div', { class: 'and-model' }, h('b', {}, md.name), h('span', { class: 'muted' }, ' ' + c.label)), h('div', { class: 'muted' }, `${md.maker}, since ${md.year}`), h('p', {}, '“' + md.blurb + '”'), h('p', { class: 'muted' }, c.blurb),
      h('p', { class: 'muted' }, 'The model decides the shape and the likely temper. Who comes out of the mould is anybody\'s guess.'), h('div', { class: 'row wk-go' }, nm, h('button', { class: 'btn primary', disabled: !P.can, onclick: () => this.send('andw_order', { cls: c.key, mdl: this.mdl, name: (this.names.order || '').trim() || undefined }) }, icon('craft'), P.text))))));
  }

  _parts() {
    const C = this._classes(), c = C.find((q) => q.key === this.cls) || C[0]; if (!c) return; this.cls = c.key; if (c.key === 'tracked' && this.slot.endsWith('leg')) this.slot = 'torso';
    const S = ['torso', 'l_arm', 'r_arm', 'l_leg', 'r_leg'].filter((s) => c.key !== 'tracked' || !s.endsWith('leg')), pr = (((this.m.pprices || {})[c.key] || {})[this.slot]) || [];
    this.list = h('div', { class: 'wk-cards small scroll' }, c.models.map((q, i) => { const look = lookOf(c.key, i, this.slot), P = this._price(pr[i] || 0); return h('div', { class: 'wk-card' }, part(look), h('b', {}, q.name), h('span', { class: 'muted' }, SLOT_NAME[this.slot]), h('button', { class: 'btn small primary', disabled: !P.can, onclick: () => this.send('andw_part', { cls: c.key, mdl: i, slot: this.slot }) }, P.text)); }));
    this.box.append(this._pickClass(C), h('div', { class: 'wk-cls' }, S.map((s) => h('button', { class: 'btn small' + (this.slot === s ? ' on' : ''), onclick: () => { this.slot = s; this.render(); } }, SLOT_NAME[s]))), this.list);
  }

  _repair() {
    const L = this.m.repairs || [], J = this.m.jobs || [], busy = new Set(J.map((j) => j.ref)), bad = L.filter((r) => (r.q < 5 || r.hp < 0.995) && !busy.has(r.ref)), all = bad.reduce((a, r) => a + r.full, 0), unit = (v) => this.m.own ? Math.max(1, Math.round(v / 25)) + ' scrap' : fmtMoney(v);
    this.jobs = h('div', { class: 'wk-jobs' }); this._jobs();
    this.list = h('div', { class: 'wk-rows scroll' }, L.length ? L.map((r) => h('div', { class: 'li wk-row' + (r.q <= 0 ? ' dead' : '') }, part(r.look, 's'),
      h('div', { class: 'grow' }, h('b', {}, r.name), h('div', { class: 'muted' }, r.where + ' · ' + SLOT_NAME[r.slot])), pips(r.q), h('span', { class: 'wk-q', style: { color: Q_COL[r.q] } }, Q_NAME[r.q]),
      busy.has(r.ref) ? h('span', { class: 'tag good' }, 'in the cradle') : r.q >= 5 && r.hp >= 0.995 ? h('span', { class: 'muted' }, 'nothing to do') : [r.q < 4 ? h('button', { class: 'btn small', onclick: () => this.send('andw_repair', { refs: [r.ref] }) }, 'One better · ' + unit(r.one)) : null, h('button', { class: 'btn small primary', onclick: () => this.send('andw_repair', { refs: [r.ref], full: true }) }, 'As new · ' + unit(r.full))]))
      : h('div', { class: 'muted wk-none' }, 'The cradle finds no parts: none in your pack, and no android of yours near it. Bring one, or carry its head in.'));
    this.box.append(this.jobs, h('div', { class: 'row wk-all' }, h('span', { class: 'muted' }, `${L.length} part${L.length === 1 ? '' : 's'} found, ${bad.length} that could be better.`), bad.length > 1 ? h('button', { class: 'btn primary right', onclick: () => this.send('andw_repair', { refs: bad.map((r) => r.ref), full: true }) }, icon('heal'), 'Everything as new · ' + unit(all)) : null), this.list);
  }
  _jobs() {
    if (!this.jobs || !this.jobs.isConnected && this.tab !== 'repair') return; const J = this.m.jobs || [], dt = (performance.now() - (this.got || performance.now())) / 1000; this.got = this.got || performance.now();
    clear(this.jobs).append(...J.map((j) => { const left = Math.max(0, j.left - dt); return h('div', { class: 'wk-job' }, h('span', {}, j.name), h('div', { class: 'progress' }, h('div', { style: { width: clamp(1 - left / Math.max(0.1, j.secs)) * 100 + '%', transition: 'none' } })), h('span', { class: 'muted' }, left > 0.05 ? left.toFixed(1) + ' s' : 'done')); }));
  }

  // ---------------------------------------------------------------------------------------- the recycler
  _racks() {
    const L = this.m.heads || [];
    if (!L.length) { this.box.appendChild(h('div', { class: 'muted wk-none' }, 'The racks are empty. The press is warm.')); return; }
    this.list = h('div', { class: 'wk-heads scroll' }, L.map((r) => { const P = this._price(r.price, 'Take them down'); return h('div', { class: 'wk-headrow' }, part(r.look, 'h' + (r.dark ? ' dark' : ''), r.dark),
      h('div', { class: 'grow' }, h('div', { class: 'and-model' }, h('b', {}, r.name), h('span', { class: 'muted' }, ` ${r.model} · ${r.label}, ${r.made}`)), h('div', {}, pips(r.q), h('span', { class: 'tag ' + (r.days < 1.5 ? 'bad' : '') }, icon('hourglass'), r.days < 0.1 ? 'the press, today' : `the press in ${r.days} day${r.days === 1 ? '' : 's'}`), h('span', { class: 'tag' }, r.dark ? 'dark' : 'awake')), h('p', { class: 'wk-story' }, r.story + (r.story && r.story.length >= 219 ? '…' : ''))),
      h('button', { class: 'btn primary', disabled: !P.can, onclick: () => this.send('andw_take', { id: r.id }) }, icon('hand'), P.text)); }));
    this.box.append(h('p', { class: 'muted' }, 'Each has a day of the week tied through the jaw. The ones that are awake can read it.'), this.list);
  }

  _yard() {
    const all = this.m.yard || [], S = ['', 'torso', 'l_arm', 'r_arm', 'l_leg', 'r_leg'], L = all.filter((r) => !this.fs || r.slot === this.fs);
    this.list = h('div', { class: 'wk-cards small scroll' }, L.length ? L.map((r) => { const P = this._price(r.price); return h('div', { class: 'wk-card' + (r.q <= 0 ? ' dead' : '') }, part(r.look), h('b', {}, r.name), h('span', {}, pips(r.q)), h('button', { class: 'btn small primary', disabled: !P.can, onclick: () => this.send('andw_take', { ref: r.ref }) }, P.text)); }) : h('div', { class: 'muted wk-none' }, 'Nothing like that in the bins.'));
    this.box.append(h('div', { class: 'wk-cls' }, S.map((s) => h('button', { class: 'btn small' + (this.fs === s ? ' on' : ''), onclick: () => { this.fs = s; this.render(); } }, s ? SLOT_NAME[s] : `Everything (${all.length})`))), this.list);
  }

  _sell() {
    const L = this.m.yours || [], scrap = (r) => (r.scrap || []).map(([k, n]) => `${n}× ${((this.game.reg.items || {})[k] || {}).name || titleCase(k)}`).join(', ');
    this.list = h('div', { class: 'wk-rows scroll' }, L.length ? L.map((r) => { const some = r.slot === 'unit'; return h('div', { class: 'li wk-row' + (some ? ' some' : '') }, part(r.look, 's', some && !r.alive),
      h('div', { class: 'grow' }, h('b', {}, r.name), h('div', { class: 'muted' }, some ? (r.alive ? 'with you, and listening' : 'with you, dark') : r.where)), pips(r.q), h('button', { class: 'btn small', onclick: () => this._sellIt(r, some) }, icon('coin'), 'Sell · ' + fmtMoney(r.sell)),
      h('button', { class: 'btn small danger', title: scrap(r), onclick: () => this._pressIt(r, some) }, icon('trash'), 'Press'), h('span', { class: 'muted wk-scrap' }, scrap(r))); }) : h('div', { class: 'muted wk-none' }, 'You have no parts with you, and nobody made of them.'));
    this.box.append(this.list);
  }
  async _sellIt(r, some) { if (some && !(await uiConfirm(`Sell ${r.name}? The body goes in the bins and the head on a rack, with a day tied through the jaw.` + (r.alive ? ` ${r.name} can hear you.` : ''), { title: 'By weight', ok: 'Sell ' + r.name, danger: true, icon: 'scales' }))) return; this.send('andw_sell', { ref: r.ref }); }
  async _pressIt(r, some) { if (some && !(await uiConfirm(`Put ${r.name} in the press? There is nobody left afterwards. Not a head on a shelf: nobody.`, { title: 'The press', ok: 'Do it', danger: true, icon: 'trash' }))) return; this.send('andw_press', { ref: r.ref, sure: some && !r.alive ? true : undefined }); }
  // it is awake, and has asked you not to
  async sure(m) { if (await uiConfirm(`${m.name} is awake, and has asked you not to.`, { title: 'The press', ok: 'Put them in', cancel: 'Let them be', danger: true, icon: 'warn' })) this.send('andw_press', { ref: m.ref, sure: true }); }
}
