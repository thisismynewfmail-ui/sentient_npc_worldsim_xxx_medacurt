// The android window (sentient/androids/menu.py sends what is in it): who it is, live; the sockets of its body, each with the very part
// that is in it; what it says; what it carries and wears; what can be done.  It opens on any of them in any state - a head in a gutter,
// one switched off, one that was running a moment ago - because what is true of one that cannot answer is still true.
//
//   LimbBoard       the body as sockets: head, torso, two arms, two legs.  A part is dragged out of a socket (or clicked and taken off)
//                   and into one; the overseer's view (F6: admin.js) and the inspector (F2) have the same board
//   AndroidWindow   all of it.  The server sends its state again whenever something in it changes: only what changed is drawn anew,
//                   so a word half typed stays, and a part half dragged
import { h, clear, clamp, panel, titleCase, fmtMoney } from '../util.js';
import { icon, slotIcon } from '../icons.js';
import { itemIcon } from '../sprites.js';
import { Portrait } from '../portrait.js';

export const Q_NAME = ['Broken', 'Wrecked', 'Failing', 'Worn', 'Good', 'Pristine'];
export const Q_COL = ['#7d8092', '#ff4a62', '#ff9a3c', '#ffd257', '#7fe86a', '#01febd'];
export const SLOT_NAME = { head: 'head', torso: 'torso', l_arm: 'left arm', r_arm: 'right arm', l_leg: 'left leg', r_leg: 'right leg' };
const LIMBS = ['l_arm', 'r_arm', 'l_leg', 'r_leg'];
const WEAR = ['hat', 'face', 'jacket', 'inner_top', 'outer_top', 'inner_bottom', 'outer_bottom', 'feet_inner', 'feet_outer'];
const WEAR_HINT = { hat: 'Hat', face: 'Face', jacket: 'Jacket', inner_top: 'Inner top', outer_top: 'Outer top', inner_bottom: 'Inner btm', outer_bottom: 'Outer btm', feet_inner: 'Socks', feet_outer: 'Shoes' };
const pct = (v) => Math.round(clamp(v || 0) * 100);
// what it makes of a thing (station.py): from mortified to proud, as a colour
export // she, or it: every nandroid and every fembot is a she (st.she: sentient/androids/pronoun.py, where the words in brackets are explained)
const HERS = { it: 'she', im: 'her', its: 'her', self: 'herself', "it's": "she's", "it'll": "she'll", they: 'she', them: 'her', their: 'her', "they're": "she's", have: 'has', are: 'is' }, ITS = { im: 'it', self: 'itself' };
export const she = (st, t) => t.replace(/\[([A-Za-z]+(?:'[a-z]+)?)\]/g, (m, w) => { const k = w.toLowerCase(); if (!(k in HERS)) return m; const r = st && st.she ? HERS[k] : ITS[k] || k; return w[0] === w[0].toUpperCase() ? r[0].toUpperCase() + r.slice(1) : r; });
const FEEL_COL = (v) => (v < -0.45 ? '#ff4a62' : v < -0.2 ? '#ff9a3c' : v < -0.06 ? '#ffd257' : v < 0.1 ? '#7d9a92' : v < 0.35 ? '#7fe86a' : '#01febd');
const feelDot = (v, word, why) => h('i', { class: 'fdot', title: titleCase(word || '') + (why ? ': ' + why : ''), style: { background: FEEL_COL(v), boxShadow: '0 0 6px ' + FEEL_COL(v) + '99' } });

export const pips = (q) => h('span', { class: 'aq', title: Q_NAME[q] + ' (' + q + ' of 5)' }, [1, 2, 3, 4, 5].map((i) => h('i', { style: i <= q ? { background: Q_COL[q], boxShadow: '0 0 5px ' + Q_COL[q] + '88' } : null })));

// ======================================================================================= the sockets
export class LimbBoard {
  // o: f6 (from the overseer's view: anywhere, and nobody is asked), small, onSelect
  constructor(game, o = {}) {
    this.game = game; this.o = o; this.sel = null; this.key = ''; this.st = null;
    this.grid = h('div', { class: 'lb-grid' }); this.info = h('div', { class: 'lb-info' }); this.spare = h('div', { class: 'lb-spare' });
    this.el = h('div', { class: 'lb' + (o.small ? ' small' : '') }, this.grid, this.info, this.spare);
  }

  addr(slot) { return 'a:' + this.st.id + ':' + slot + (this.o.f6 ? ':f6' : ''); }

  update(st) {
    this.st = st;
    const inv = (this.game.inv && this.game.inv.slots) || [], mine = inv.map((it, i) => [it, i]).filter(([it]) => it && it.k === 'android_part');
    const key = JSON.stringify([st.id, st.parts, st.begged, st.carried, st.thing, mine.map(([it, i]) => [i, it.look, it.ap && it.ap.q]), this.sel]);
    if (key === this.key) return; this.key = key;
    this._sockets(st); this._about(st, mine); this._spares(st, mine);
  }

  _item(st, slot, p) { return p ? { k: slot === 'head' ? 'android_head' : 'android_part', n: 1, look: p.look, name: p.name, ap: { s: slot, q: p.q }, card: p, dark: slot === 'head' && st.dark ? 1 : 0 } : null; }

  _sockets(st) {
    const g = this.game, ui = g.ui, box = clear(this.grid), P = st.parts || {};
    // the harness behind the sockets: a line to each, lit where something is on the end of it
    const on = (s) => P[s] ? '' : ' off', line = (d, s) => `<path class="ln${on(s)}" d="${d}"/>`;
    box.appendChild(h('div', { class: 'lb-lines', html: `<svg viewBox="0 0 300 300" preserveAspectRatio="none">${line('M150 60V110', 'head')}${line('M118 122H64', 'r_arm')}${line('M182 122H236', 'l_arm')}${line('M136 164V222L112 236', 'r_leg')}${line('M164 164V222L188 236', 'l_leg')}</svg>` }));
    for (const s of ['head', 'r_arm', 'torso', 'l_arm', 'r_leg', 'l_leg']) {
      const p = P[s], none = p === false;
      const item = this._item(st, s, p);
      const el = ui.slot(this.addr(s), item, { cls: 'sock-slot', hint: none ? '' : 'no ' + SLOT_NAME[s], ondbl: () => this.off(s) });
      const w = h('div', { class: 'sock ' + s + (none ? ' none' : '') + (p ? ' q' + p.q + (p.own ? ' own' : ' alien') : ' empty') + (this.sel === s ? ' sel' : ''), onclick: () => { this.sel = this.sel === s ? null : s; this.key = ''; this.update(this.st); } }, el,
        p ? pips(p.q) : none ? h('span', { class: 'aq' }) : h('span', { class: 'aq void' }, 'empty'),
        h('span', { class: 'cap' }, s === 'head' ? st.first : SLOT_NAME[s]));
      if (p && !p.own && s !== 'head') w.appendChild(h('span', { class: 'mk', title: she(this.st, 'Not the one [it] was made with') }, icon('gear')));
      if (p && p.hp < 0.999) w.appendChild(h('span', { class: 'hp' }, h('i', { style: { width: pct(p.hp) + '%', background: Q_COL[p.q] } })));
      box.appendChild(w);
    }
  }

  // the one that is picked out: what it is, what whoever is wearing it thinks of it, and off it comes
  _about(st, mine) {
    const b = clear(this.info), s = this.sel, P = st.parts || {};
    if (!s) { b.appendChild(h('div', { class: 'muted lb-hint' }, 'Click a socket to look at what is in it. Drag parts off and on - or double-click to take one off.')); return; }
    const p = P[s], nm = SLOT_NAME[s];
    if (p === false) { b.appendChild(h('div', { class: 'muted' }, 'There are no hips on that to hang a leg from.')); return; }
    if (!p) {
      const fits = mine.filter(([it]) => it.ap && it.ap.s === s && it.ap.q > 0);
      b.appendChild(h('div', { class: 'lb-t' }, h('b', {}, titleCase(nm) + ': nothing there')));
      b.appendChild(h('div', { class: 'muted' }, fits.length ? 'You have something that would go in:' : 'Nothing in your pack would go in.'));
      for (const [it, i] of fits) b.appendChild(h('button', { class: 'btn small primary', onclick: () => this.on(i, s) }, icon('plus'), 'Fit the ' + it.name));
      return;
    }
    const costs = s === 'head' ? null : p.q > 1 ? `Taken off, it drops to ${Q_NAME[p.q - 1]}.` : p.q === 1 ? 'Taken off, it breaks: only a factory could make it hold again.' : 'It is broken.';
    b.appendChild(h('div', { class: 'lb-t' }, h('b', {}, p.name), h('span', { class: 'muted' }, ` ${p.cls} · ${p.maker}${p.y ? ' · ' + p.y : ''}`)));
    b.appendChild(h('div', { class: 'lb-q' }, pips(p.q), h('b', { style: { color: Q_COL[p.q] } }, Q_NAME[p.q]), h('span', { class: 'muted' }, `${pct(p.hp)}% · worth ${fmtMoney(p.value || 0)}`),
      p.of ? h('span', { class: 'tag' }, 'painted for ' + p.of) : null, h('span', { class: 'tag' + (p.own ? ' good' : '') }, p.own ? she(this.st, '[its] own') : 'somebody else\'s')));
    if (p.why) b.appendChild(h('div', { class: 'lb-why ' + (p.v > 0.1 ? 'good' : p.v < -0.15 ? 'bad' : '') }, '“' + p.why.charAt(0).toUpperCase() + p.why.slice(1) + '.”'));
    const sure = !this.o.f6 && (st.begged || []).includes(s === 'head' ? 'torso' : s);
    if (s === 'head') {
      if (P.torso) b.appendChild(h('div', { class: 'row' }, h('button', { class: 'btn small danger' + (sure ? ' armed' : ''), onclick: () => this.off('head') }, icon('hand'), sure ? 'Take the head off anyway' : 'Take the head off'),
        h('span', { class: 'muted' }, 'The body stays behind.')));
    } else {
      b.appendChild(h('div', { class: 'row' }, h('button', { class: 'btn small danger' + (sure ? ' armed' : ''), onclick: () => this.off(s) }, icon('hand'), sure ? 'Take it off anyway' : 'Take it off'), costs ? h('span', { class: 'muted' }, costs) : null));
    }
  }

  // what is in the pack that would go on: one click
  _spares(st, mine) {
    const b = clear(this.spare); if (!mine.length) return;
    b.appendChild(h('div', { class: 'lb-sp-t' }, 'Parts in your pack'));
    const P = st.parts || {};
    b.appendChild(h('div', { class: 'lb-sp' }, mine.map(([it, i]) => {
      const s = it.ap && it.ap.s, ok = s && it.ap.q > 0 && P[s] !== false, full = !!P[s];
      return h('div', { class: 'lb-part' + (ok ? '' : ' no'), title: ok ? (full ? 'Swap it for the one that is on' : 'Fit it') : it.ap && it.ap.q <= 0 ? 'Broken: a factory has to mend it first' : 'It won\'t go on this body', onclick: () => { if (ok) this.on(i, s); } },
        h('div', { class: 'ic', style: { backgroundImage: `url(${itemIcon(it)})` } }), h('div', { class: 'nm' }, it.name, h('div', {}, pips(it.ap ? it.ap.q : 0), h('span', { class: 'muted' }, ok ? (full ? 'swap' : 'fit') : 'won\'t fit'))));
    })));
  }

  off(slot) { this.game.link.send({ t: 'inv', op: 'quick', a: this.addr(slot) }); if (this.game.audio && this.game.audio.click) this.game.audio.click(); }
  on(i, slot) { this.game.link.send({ t: 'inv', op: 'xfer', a: 'i:' + i, b: this.addr(slot) }); }
}

// a part's card (ui.js tooltipContent): what it is, how it is
export function partCard(it, box) {
  const p = it.card, a = it.ap || {}, q = a.q ?? (p && p.q) ?? 0;
  box.appendChild(h('div', { class: 'tt-cat' }, it.k === 'android_head' ? 'Somebody' : 'Android part — ' + (SLOT_NAME[a.s] || '')));
  box.appendChild(h('div', { class: 'tt-line' }, pips(q), ' ', h('b', { style: { color: Q_COL[q] } }, Q_NAME[q]), a.hp !== undefined ? ` ${pct(a.hp)}%` : p ? ` ${pct(p.hp)}%` : ''));
  if (a.of || (p && p.of)) box.appendChild(h('div', { class: 'tt-line' }, 'In the colours of ' + (a.of || p.of)));
  if (p && p.why) box.appendChild(h('div', { class: 'tt-line', style: { fontStyle: 'italic' } }, '“' + p.why.charAt(0).toUpperCase() + p.why.slice(1) + '.”'));
  if (it.k === 'android_head' && !p) box.appendChild(h('div', { class: 'tt-line' }, it.dark ? 'The eyes are dark.' : (/^[nf]\./.test(it.look || '') ? 'She' : 'It') + ' is looking at you.'));
  if (a.s && a.s !== 'head') box.appendChild(h('div', { class: 'tt-line muted' }, q <= 0 ? 'Broken: an Android Factory has to mend it before it holds.' : 'Loses a quality every time it comes off somebody.'));
  if (it.value !== undefined) box.appendChild(h('div', { class: 'tt-line tt-val' }, 'Value ' + fmtMoney(it.value)));
}

// ======================================================================================= the window
const ICON = { pickup: 'hand', putdown: 'hand', follow: 'party', dismiss: 'pause', post: 'home', power: 'power', claim: 'hearts', free: 'unlock', take: 'hand' };
const ic = (k) => icon(k);

export class AndroidWindow {
  constructor(game, st) {
    this.game = game; this.kind = 'android'; this.id = st.id; this.st = st; this.sig = {}; this.pending = []; this.tab = (st.jobs || []).length ? 'work' : 'things'; this.asking = null;
    this.el = panel(st.name, { cls: 'and-win', style: { width: '1160px' }, icon: 'android' });
    // ---- who it is, live
    this.canvas = h('canvas', { width: 214, height: 300, class: 'npc-live and-live' });
    this.portrait = new Portrait(this.canvas, { mode: 'full', fov: 26 });
    this.bars = h('div', { class: 'and-bars' }); this.chip = h('div', { class: 'and-chip' }); this.who = h('div', { class: 'and-who' }); this.keeps = h('div', { class: 'and-keeps' });
    // ---- the body
    this.board = new LimbBoard(game);
    // ---- the talk
    this.log = h('div', { class: 'talklog scroll and-log' }); this.mood = h('div', { class: 'and-mood' }); this.quick = h('div', { class: 'and-quick' });
    this.input = h('input', { type: 'text', placeholder: 'Say something...', maxlength: 300, style: { flex: 1 } });
    this.input.addEventListener('keydown', (e) => { if (e.key === 'Enter') this.say(this.input.value); e.stopPropagation(); });
    const talk = h('div', { class: 'and-talk' }, this.mood, this.log, this.quick, h('div', { class: 'row' }, this.input, h('button', { class: 'btn primary', onclick: () => this.say(this.input.value) }, icon('chat'), 'Say')));
    // ---- what can be done; and what it has
    this.acts = h('div', { class: 'and-acts' }); this.ask = h('div', { class: 'and-ask' });
    this.tabs = h('div', { class: 'tabs' }); this.low = h('div', { class: 'and-low' });
    this.el.body.appendChild(h('div', { class: 'and-top' }, h('div', { class: 'and-l' }, this.canvas, this.chip, this.bars, this.keeps), h('div', { class: 'and-m' }, this.who, this.board.el), talk));
    this.dev = h('div', { class: 'and-dev' }); this.el.body.appendChild(this.acts); this.el.body.appendChild(this.dev); this.el.body.appendChild(this.ask); this.el.body.appendChild(this.tabs); this.el.body.appendChild(this.low);
    this.refresh(st);
    this.live = setInterval(() => this._mirror(), 100);
    setTimeout(() => { if (this.input.isConnected && !st.dark) this.input.focus({ preventScroll: true }); }, 40);
  }

  dispose() { clearInterval(this.live); this.portrait.dispose(); if (!this.gone) this.game.link.send({ t: 'android_close' }); }

  // it does here what it is doing there
  _mirror() {
    const e = this.game.entities.map.get(this.id), s = e && e.last, st = this.st, q = { yaw: undefined };
    if (s) Object.assign(q, { anim: s.uncon && !st.thing ? 'charge' : s.anim, pose: s.pose, expr: s.expr, em: s.em, held: s.held, sit: s.sit, uncon: s.uncon && st.thing, slump: s.uncon && !st.thing ? 1 : 0, speech: s.speech, speed: e.speed || 0, ad: s.ad ? Object.assign({}, s.ad, { r: null, v: null }) : undefined, hw: s.hw, wp: s.wp });
    else q.ad = { f: st.form, c: st.charge, g: st.glitch, l: st.gait };
    this.portrait.setState(q);
  }

  say(text) {
    const v = String(text || '').trim(); if (!v) return;
    this.input.value = ''; this.pending.push(['you', v]); this.thinking = true; this.sig.log = ''; this._log();
    this.game.link.send({ t: 'npc_talk', id: this.id, text: v });
  }
  op(op, extra) { this.game.link.send(Object.assign({ t: 'android_op', id: this.id, op }, extra || {})); }

  // an answer (npc_reply): it is in the next state too - this is only sooner
  reply(m) {
    this.thinking = false; this.pending.push([m.dark ? 'sys' : 'npc', m.text]); this.sig.log = ''; this._log();
    const did = { follow: 'falls in beside you', stop_following: she(this.st, 'stays where [it] is'), wait_here: 'waits here', go_home: 'heads back', wave: 'waves', nod: 'nods', laugh: 'laughs', cry: 'makes the sound crying makes', dance: 'dances', hug: she(this.st, 'puts [its] arms round you'), attack: 'goes for you', flee: 'pulls away' }[m.action];
    if (did) { this.pending.push(['sys', `(${this.st.first} ${did})`]); this._log(); }
    if (m.emotion) this.portrait.setState({ expr: [m.emotion, 0.7] });
  }

  _once(k, v, fn) { const s = JSON.stringify(v); if (this.sig[k] === s) return; this.sig[k] = s; fn(); }

  refresh(st) {
    if (!st) { this.board.key = ''; this.sig.low = ''; st = this.st; }
    const inv = this.game.inv || {};
    if (st !== this.st && st.log && this.st.log && JSON.stringify(st.log.slice(-1)) !== JSON.stringify(this.st.log.slice(-1))) { this.pending = []; const l = st.log[st.log.length - 1]; if (!l || l[0] !== 'you') this.thinking = false; }      // (your own words are in its log at once; the answer is what one waits for)
    this.st = st;
    this.el.setTitle(st.name);
    this._once('app', st.app || this.sig.app, () => { if (st.app) this.portrait.setApp(st.app); });
    this._once('who', [st.label, st.model, st.maker, st.made, st.serial, st.livery, st.owner, st.mine, st.stolen], () => {
      clear(this.who).append(h('div', { class: 'and-model' }, h('b', {}, st.model), h('span', { class: 'muted' }, ' ' + st.label)), h('div', { class: 'muted and-sub' }, `${st.maker}, ${st.made} · No. ${st.serial}` + (st.livery ? ` · in the colours of ${st.livery}${st.num ? ', no. ' + st.num : ''}` : '')),
        h('div', { class: 'and-sub' }, h('span', { class: 'tag' + (st.mine ? ' good' : st.stolen ? ' bad' : '') }, st.owner === 'nobody' ? 'Nobody\'s' : st.mine ? 'Yours' : 'Belongs to ' + st.owner), st.stolen ? h('span', { class: 'tag bad' }, 'stolen') : null));
    });
    this._once('chip', [st.why, st.at, st.rig, st.carried, st.form, st.gait, st.scared > 0.5, st.activity, st.with, st.wired], () => this._chip(st));
    this._once('bars', [st.charge, st.coolant, st.leak, st.heat, st.glitch, st.health, st.gov, st.left], () => this._bars(st));
    this._once('keeps', [st.keeps, st.pulls], () => this._keeps(st));
    this._once('mood', [st.emotions, st.thought, st.rel, st.feel], () => this._mood(st));
    this._log();
    this._once('quick', [st.keeps, st.rig && st.rig.k, st.dark, st.thing, Object.values(st.parts || {}).map((p) => p && !p.own), st.activity], () => this._quick(st));
    this._once('acts', [st.acts, st.gp, (st.begged || []).includes('take')], () => this._acts(st));
    this._once('dev', [st.why, st.at && st.at.dials, st.at && st.at.keys, st.at && st.at.k, st.trade, st.bond], () => this._dev(st));
    this.board.update(st);
    if (this.tab === 'work' && !(st.jobs || []).length) { this.tab = 'things'; this.sig.low = ''; }
    this._once('tabs', [this.tab, (st.jobs || []).length], () => {
      clear(this.tabs).append(...[...((st.jobs || []).length ? [['work', she(st, '[Its] work'), 'home']] : []), ['things', 'Things', 'chest'], ['about', 'About ' + st.first, 'scroll']].map(([k, l, i]) => h('div', { class: 'tab' + (this.tab === k ? ' active' : ''), onclick: () => { this.tab = k; this.sig.low = ''; this.sig.tabs = ''; this.refresh(this.st); } }, ic(i), l)));
    });
    this._once('low', this.tab === 'work' ? [this.tab, st.jobs, st.tasks, st.bond, st.doing, st.keeps && st.keeps.name] : [this.tab, st.inv, st.outfit, st.room, inv.slots, st.story, st.hist, st.traits, st.pulls, st.kin], () => (this.tab === 'work' ? this._work(st) : this.tab === 'things' ? this._things(st, inv) : this._story(st)));
  }

  _chip(st) {
    const G = { hop: 'Getting about on one leg', crawl: she(st, 'No legs: [it] drags [self]'), track: st.trade ? 'Goes about ' + st.trade.on : 'On tracks', walk: '' };
    const [cls, i, t] = st.why ? ['dark', 'power', { off: 'Switched off', flat: 'The cell is flat', broken: 'The head is broken', starting: 'Starting up again' }[st.why]] :
      st.at ? ['on', 'lantern', `Fastened into ${st.at.a || 'a ' + String(st.at.label).toLowerCase()}, ` + (st.at.days < 1 ? 'since today' : `${st.at.days} day${st.at.days === 1 ? '' : 's'} now`)] : st.rig ? ['on', 'lantern', `${titleCase(st.rig.a)}, ` + (st.rig.days < 1 ? 'since today' : `for ${st.rig.days} day${st.rig.days === 1 ? '' : 's'} now`) + (st.carried ? ' \u2013 on you' : '')] : st.carried ? ['on', 'hand', 'In your hands'] : st.with ? ['on', 'hand', 'Carried by ' + st.with] :
        st.form === 'head' ? ['low', 'warn', 'Only a head'] : st.form === 'bust' ? ['low', 'warn', 'Cannot move'] : st.scared > 0.5 ? ['low', 'warn', 'Frightened'] : ['on', 'figure', titleCase(st.activity || 'standing by')];
    clear(this.chip).append(h('div', { class: 'chip ' + cls }, ic(i), h('span', {}, t)));
    const use = !st.why && (st.at ? st.at.use : st.rig && st.rig.feel); if (use) this.chip.appendChild(h('div', { class: 'and-use' }, feelDot(use[0], use[1], use[2]), h('span', {}, titleCase(use[1]) + (Math.abs(use[0]) > 0.06 ? ': \u201c' + use[2] + '.\u201d' : ''))));
    const note = (st.at || st.rig || {}).note; if (note) this.chip.appendChild(h('div', { class: 'and-note' }, note));          // (how its machine stands: the gauge, the plate, the count)
    if (G[st.gait]) this.chip.appendChild(h('div', { class: 'chip ' + (st.trade ? 'on' : 'low') }, ic(st.trade ? 'gear' : 'warn'), h('span', {}, G[st.gait])));
    if (st.why && st.dark_say) this.chip.appendChild(h('div', { class: 'muted and-dark' }, st.dark_say));
  }

  _bars(st) {
    const b = clear(this.bars), bar = (l, v, c, t) => b.appendChild(h('div', { class: 'meter', title: t || '' }, h('span', { class: 'ml' }, l), h('div', { class: 'mb' }, h('div', { style: { left: 0, width: pct(v) + '%', background: c } })), h('span', { class: 'mv' }, pct(v))));
    bar('Charge', st.charge, st.charge < 0.2 ? '#ff4a62' : '#ffb84a', st.wired ? 'On a line' : she(st, 'What is left in [its] cell')); bar('Coolant', st.coolant, '#2fc4ff', st.leak ? she(st, '[It] is leaking') : ''); bar('Shell', st.health, '#04d4a0', she(st, 'The state of all of [im]'));
    if (st.heat > 0.15) bar('Heat', st.heat, '#ff6a2a', 'Too much and the lattice shuts itself down'); if (st.glitch > 0.04) bar('Misfire', st.glitch, '#d58bff', 'Current in the lattice: joints that jump, words that repeat');
    bar('Governor', st.gov, '#7d92b8', she(st, 'How hard it is for [im] to refuse whoever owns [im]'));
    if (st.left) { bar(she(st, '[Self]'), st.left[0], '#a98cff', titleCase(st.left[1]) + she(st, '. How much of [im] there still is. Some machines run on that. Out of them, in company, with [its] own memories poured back, it returns - slower than it went.')); b.appendChild(h('div', { class: 'and-left' }, titleCase(st.left[1]))); }
  }

  // what a machine is worked by besides buttons: six screws, each with a left and a right; eight keys
  _dev(st) {
    if (st.trade && !st.why) return this._trade(st);
    const b = clear(this.dev), at = st.at; b.style.display = at && !st.why && (at.dials || at.keys) ? '' : 'none'; if (!at || st.why) return;
    if (at.dials) b.appendChild(h('div', { class: 'and-dials' }, at.dials.map(([k, l, v, d]) => h('div', { class: 'and-dial', title: d ? `Somebody has turned this ${d > 0 ? 'up' : 'down'}` : 'As it was made' },
      h('b', {}, l), h('div', { class: 'face' }, h('i', { style: { transform: `rotate(${Math.round(-130 + 260 * v)}deg)` } })), h('div', { class: 'row' }, h('button', { class: 'btn small', title: 'To the left', onclick: () => this.op('use:dial:' + k + ':-') }, '↺'), h('span', { class: d ? 'turned' : '' }, Math.round(v * 100)), h('button', { class: 'btn small', title: 'To the right', onclick: () => this.op('use:dial:' + k + ':+') }, '↻'))))));
    if (at.keys) { const press = (i, e) => { this.op('use:note:' + i); e.classList.add('down'); setTimeout(() => e.classList.remove('down'), 160); }; b.appendChild(h('div', { class: 'and-keys', title: 'Each is tied to something that hurts. Five or more, and everything hears it' }, Array.from({ length: at.keys }, (_, i) => { const e = h('button', { class: 'and-pk', onpointerdown: () => press(i, e) }, 'CDEFGABC'[i]); return e; }))); }
  }

  // a yard machine: what the frame is for, what it can be asked for, what whoever is on top makes of it - and the yard's own page on whose it is made of
  _trade(st) {
    const b = clear(this.dev), T = st.trade, [v, word, why] = T.feel || [0, '', ''], B = st.bond; b.style.display = '';
    const btn = ([k, w, kind]) => h('button', { class: 'btn small ' + (T.ask && k.startsWith('ask:' + T.ask) ? 'primary' : kind === 'now' ? '' : 'on'), onclick: () => this.act(k) }, w);
    b.appendChild(h('div', { class: 'and-trade' }, h('div', { class: 'tr-h' }, h('b', {}, T.name), h('span', { class: 'muted' }, 'goes about ' + T.on + '; ' + T.does), T.note ? h('span', { class: 'tr-n' }, T.note) : null,
      h('span', { class: 'tr-f', title: '\u201c' + why + '.\u201d' }, feelDot(v, word, why), h('i', { style: { color: FEEL_COL(v) } }, titleCase(word) + (Math.abs(v) > 0.12 ? ': \u201c' + why + '\u201d' : '')))),
      (T.asks || []).length ? h('div', { class: 'tr-a' }, T.asks.map(btn)) : null,
      (T.don || []).length ? h('div', { class: 'tr-d' }, h('div', { class: 'tr-dt' }, 'Made out of'), T.don.map(([w, nm, how]) => h('div', { class: 'tr-dl', title: nm + ': ' + how }, h('span', {}, w), h('b', {}, nm), h('i', {}, how)))) : null,
      B ? h('div', { class: 'muted tr-b' }, ({ stolen: 'Taken from ' + B.from, found: 'Found in ' + B.from, bought: 'Bought', made: 'Made to order', won: 'Talked into leaving ' + B.from }[B.how] || 'Yours') + ', ' + (B.days < 1 ? 'today' : B.days + (B.days === 1 ? ' day ago' : ' days ago')) + ' \u2013 ' + B.word + '.') : null));
  }

  _keeps(st) {
    const b = clear(this.keeps); if (!st.keeps && !(st.pulls || []).length) return;
    if (st.keeps) b.appendChild(h('div', { class: 'and-k' }, h('span', { class: 'muted' }, 'Keeps '), h('b', {}, st.keeps.name), h('span', { class: 'muted' }, st.keeps.state > 0.85 ? ' (spotless)' : st.keeps.state > 0.6 ? ' (in fair order)' : st.keeps.state > 0.35 ? ' (wants seeing to)' : ' (a disgrace)')));
    if ((st.pulls || []).length) { b.appendChild(h('div', { class: 'and-pt' }, she(st, 'What pulls at [im]'))); for (const [l, v, why] of st.pulls.slice(0, 4)) b.appendChild(h('div', { class: 'pull', title: 'Because: ' + (why || []).join(', ') }, h('span', {}, l), h('i', {}, h('i', { style: { width: Math.round(v * 100) + '%' } })))); }
  }

  _mood(st) {
    const r = st.rel || {}, tag = (l, v, c) => h('span', { class: 'tag ' + c }, l + ' ' + Math.round(v * 100));
    clear(this.mood).append(...(st.emotions || []).filter((e) => e[1] > 0.06).slice(0, 4).map(([k, v]) => tag(k, v, ['fear', 'anger', 'sadness', 'shame', 'anxiety', 'disgust', 'grief'].includes(k) ? 'bad' : ['joy', 'contentment', 'affection', 'gratitude', 'pride', 'hope'].includes(k) ? 'good' : '')),
      h('span', { class: 'and-rel' }, 'likes you ', h('b', { style: { color: (r.like || 0) >= 0 ? '#6dffb0' : '#ff8090' } }, Math.round((r.like || 0) * 100)), ' · trusts you ', h('b', {}, Math.round((r.trust || 0) * 100)), (r.fear || 0) > 0.05 ? [' · fears you ', h('b', { style: { color: '#ff8090' } }, Math.round(r.fear * 100))] : null));
    if (st.thought && !st.dark && this.game.settings.gameplay.show_thoughts !== false) this.mood.appendChild(h('div', { class: 'and-th' }, '“' + st.thought + '”'));
  }

  _log() {
    const L = (this.st.log || []).concat(this.pending);
    this._once('log', [L, !!this.thinking], () => {
      const b = clear(this.log), nm = this.st.first;
      if (!L.length) b.appendChild(h('div', { class: 's' }, this.st.dark ? this.st.dark_say || she(this.st, '[It] does not answer.') : she(this.st, 'Say something. [It] hears you.')));
      for (const [who, t] of L) b.appendChild(h('div', { class: who === 'you' ? 'p' : who === 'npc' ? 'n' : 's' }, who === 'you' ? 'You: ' + t : who === 'npc' ? nm + ': ' + t : t));
      if (this.thinking && !this.st.dark) b.appendChild(h('div', { class: 's thinking' }, nm + ' is thinking'));
      b.scrollTop = 1e9;
    });
  }

  // things one might say: about it, to it, for it to do
  _quick(st) {
    const q = [], other = Object.entries(st.parts || {}).find(([s, p]) => p && !p.own && s !== 'head');
    if (st.dark) q.push('Can you hear me?', 'I\'ll get you out of here.');
    else {
      q.push('How are you?'); if (other) q.push(`What about your ${SLOT_NAME[other[0]]}?`); q.push('What happened to you?');
      if (st.rig) q.push(`What is it like, being ${st.rig.a}?`, 'What can you see?', 'Do you want to come out of it?');
      if (st.trade) q.push(...(st.trade.asks || []).slice(0, 3).map(([, w]) => (w.endsWith('?') ? w : 'Would you ' + w.charAt(0).toLowerCase() + w.slice(1).replace(/ \(.*\)$/, '') + '?')), 'What is it like, going about ' + st.trade.on + '?');
      else if (!st.thing) q.push(...(st.keeps ? { library: ['Could you find me a book?', 'Would you dust the shelves?'], tavern: ['Could you wipe the tables?', 'Would you serve the tables?'], maid: ['Could you make the beds?', 'Would you sweep the floor?'], guard: ['Would you check the doors?'], shop: ['Could you stock the shelves?'], clinic: ['Would you make the beds?'] }[st.keeps.role] || ['Could you tidy up?', 'Would you sweep the floor?'] : ['Could you tidy up?']), 'Well done.', 'Take a break.');
    }
    clear(this.quick).append(...q.slice(0, 6).map((t) => h('button', { class: 'chipb', onclick: () => this.say(t) }, t)));
  }

  _acts(st) {
    const b = clear(this.acts), by = { main: [], use: [], tend: [], plain: [], take: [] }, sure = (st.begged || []).includes('take');
    for (const [k, words, kind, ask, v] of st.acts || []) (by[kind] || by.plain).push([k, words, ask, v]);
    // (what it could be made part of says beforehand what it would make of that: rigs.js)
    const btn = ([k, w, ask, v], cls, i) => h('button', { class: 'btn ' + cls, onclick: () => this.act(k, w, ask) }, ic(i || ICON[k] || (k.startsWith('rig:') ? 'lantern' : 'gear')), w, typeof v === 'number' ? feelDot(v, she(st, v > 0.12 ? '[It] might like that' : v > -0.12 ? '[It] would not mind much' : v > -0.45 ? '[It] would be ashamed' : '[It] would never get over it')) : null);
    for (const a of by.main) b.appendChild(btn(a, a[0] === 'pickup' || a[0] === 'putdown' ? 'primary' : ''));
    for (const [k, w] of by.take) b.appendChild(btn([k, sure ? she(st, 'Take [im] anyway') : w], 'danger' + (sure ? ' armed' : '')));
    for (const a of by.use) b.appendChild(btn(a, 'on small', 'gear'));
    for (const a of by.tend) b.appendChild(btn(a, 'small', { 'tend:power_cell': 'cell', 'tend:coolant': 'water', 'tend:shell_polish': 'star', 'tend:governor_shunt': 'unlock' }[a[0]] || 'heal'));
    for (const a of by.plain) b.appendChild(btn(a, 'small' + (a[0] === 'power' ? ' danger' : '')));
    for (const [k, w] of st.gp || []) b.appendChild(h('button', { class: 'btn small danger', onclick: () => this.game.link.send({ t: 'npc_action', id: this.id, a: k }) }, ic('weapon'), w));
    if (!st.thing && !st.carried) b.appendChild(h('button', { class: 'btn small', onclick: () => this.game.link.send({ t: 'npc_inspect', id: this.id }) }, ic('inspect'), 'Inspect'));
  }

  act(k, words, ask) {
    if (ask) { this._askFor(words, ask, (t) => this.op(k, { text: t })); return; }          // (it wants telling something first: whose name, what to print)
    this.op(k); if (this.game.audio && this.game.audio.click) this.game.audio.click();
  }
  _askFor(label, hint, fn) {
    const i = h('input', { type: 'text', placeholder: hint, style: { flex: 1 } }), go = () => { const v = i.value.trim(); clear(this.ask); if (v) fn(v); };
    i.addEventListener('keydown', (e) => { if (e.key === 'Enter') go(); e.stopPropagation(); });
    clear(this.ask).appendChild(h('div', { class: 'row' }, h('span', {}, label), i, h('button', { class: 'btn small primary', onclick: go }, 'Go on'))); setTimeout(() => i.focus(), 20);
  }

  // what it is here, what it is to do now - and what it makes of each of those; whose it is, and how it stands with that
  _work(st) {
    const b = clear(this.low), B = st.bond, now = st.doing || [];
    b.append(h('div', { class: 'and-jobs' }, h('h3', {}, she(st, st.keeps ? 'What [it] is, at ' + st.keeps.name : 'What [it] is to be, here where [it] stands')),
      h('div', { class: 'jobs' }, (st.jobs || []).map(([k, w, v, word, why, on]) => h('button', { class: 'jobb' + (on ? ' on' : ''), title: titleCase(word) + ': \u201c' + why + '.\u201d', onclick: () => this.act('job:' + k) }, feelDot(v, word, why), h('span', {}, w, h('small', { style: { color: FEEL_COL(v) } }, word)))))),
    h('div', { class: 'and-tasks' }, h('h3', {}, 'Do this now'), h('div', { class: 'tasks' }, (st.tasks || []).map(([k, w, v, word, why, can]) => h('button', { class: 'chipb task' + (now.includes(k) ? ' on' : '') + (can ? '' : ' cant'), title: can ? titleCase(word) + ': \u201c' + why + '.\u201d' : 'Not in the shape it is in', onclick: () => { if (can) this.act('do:' + k); } }, feelDot(v, word, why), w))),
      h('div', { class: 'muted and-hint' }, she(st, '[It] does what you give [im]. The dot is what [it] makes of that. (Or tell [im], in words.)'))));
    if (B) {
      const how = { stolen: 'Taken from ' + B.from, found: 'Found in ' + B.from, bought: 'Bought', made: 'Made to order', won: 'Talked into leaving ' + B.from }[B.how] || 'Yours';
      b.appendChild(h('div', { class: 'and-bond' }, h('h3', {}, 'Yours'), h('div', {}, how + ', ' + (B.days < 1 ? 'today' : B.days + ' day' + (B.days === 1 ? '' : 's') + ' ago') + '.'),
        h('div', { class: 'meter', title: she(st, 'How raw being taken still is. A charge, a polish, a repair, a word of thanks and work [it] can be proud of all help. Time does, a little.') }, h('span', { class: 'ml' }, titleCase(B.word)), h('div', { class: 'mb' }, h('div', { style: { left: 0, width: pct(B.sore) + '%', background: '#e0234c' } })), h('span', { class: 'mv' }, pct(B.sore))),
        h('div', { class: 'muted' }, she(st, '[It] will not run from you, whether [it] likes it or not.'))));
    }
  }

  // what is in it, what is on it, what you have
  _things(st, inv) {
    const g = this.game, ui = g.ui, b = clear(this.low);
    const L = (st.inv && st.inv.slots) || [], room = Math.min(st.room || 0, L.length || 24), across = clamp(room, 1, 6), its = h('div', { class: 'slots', style: { gridTemplateColumns: `repeat(${across}, 46px)` } });
    for (let i = 0; i < room; i++) its.appendChild(ui.slot('n:' + st.id + ':' + i, L[i] || null));
    while (its.children.length % across || !its.children.length) its.appendChild(h('div', { class: 'slot locked empty-slot' }));
    const wear = WEAR.filter((s) => st.wears || s === 'hat' || s === 'face').map((s) => ui.slot('p:' + st.id + ':' + s, (st.outfit || {})[s] || null, { hint: WEAR_HINT[s], sil: slotIcon(s) }));
    const mine = h('div', { class: 'slots', style: { gridTemplateColumns: 'repeat(9, 46px)' } });
    for (let i = 9; i < 36; i++) mine.appendChild(ui.slot('i:' + i, (inv.slots || [])[i] || null));
    const hot = h('div', { class: 'slots', style: { gridTemplateColumns: 'repeat(9, 46px)', marginTop: '6px' } });
    for (let i = 0; i < 9; i++) hot.appendChild(ui.slot('i:' + i, (inv.slots || [])[i] || null, { cls: 'hot' }));
    b.append(h('div', {}, h('h3', {}, st.room > 2 ? she(st, 'What [it] carries') : 'Behind the jaw'), its), h('div', {}, h('h3', {}, she(st, st.wears ? 'What [it] wears' : 'On [its] head')), h('div', { class: 'slots', style: { gridTemplateColumns: 'repeat(3, 46px)' } }, wear)),
      h('div', {}, h('h3', {}, 'Your pack'), mine, hot, h('div', { class: 'note-s', style: { marginTop: '5px' } }, she(st, 'Shift-click dresses [im], fits a part, or gives [im] something to carry.'))));
  }

  _story(st) {
    const b = clear(this.low);
    b.append(...[h('div', { class: 'and-story' }, h('h3', {}, 'What is known'), h('p', {}, st.story || st.blurb), h('p', { class: 'muted' }, 'The brochure: “' + st.blurb + '”'),
      (st.traits || []).length ? h('div', {}, h('span', { class: 'muted' }, she(st, '[It] came out of the mould unlike the others: ')), st.traits.map((t) => h('span', { class: 'tag' }, t))) : null,
      h('div', { class: 'muted' }, 'Worth ' + fmtMoney(st.value || 0) + she(st, ' as [it] stands.'))),
    // (the others: whom it knows, how that is, and how they were when it saw them last - kin.py)
    (st.kin || []).length ? h('div', { class: 'and-kin' }, h('h3', {}, she(st, 'Others [it] knows')), st.kin.map(([nm, id, how, what, days, due]) => h('div', { class: 'li2' }, h('b', {}, nm), h('span', { class: 'tag' + (/friend|dear/.test(how) ? ' good' : /abide|wary/.test(how) ? ' bad' : '') }, how), h('span', { class: 'muted' }, `${what}, ${days < 1 ? 'today' : days === 1 ? 'yesterday' : days + ' days ago'}${due ? ' – ' + due : ''}`)))) : null,
    h('div', { class: 'and-hist' }, h('h3', {}, she(st, 'What has been done to [im]')), (st.hist || []).length ? st.hist.slice().reverse().map((t) => h('div', { class: 'li2' }, t.charAt(0).toUpperCase() + t.slice(1) + '.')) : h('div', { class: 'muted' }, 'Nothing yet.'))].filter(Boolean));
  }
}
