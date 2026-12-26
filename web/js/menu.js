// Main menu: Continue, New World, Load World, Settings, Quit - lines on a terminal hung at a slant among the cables, a great
// steel disc with a bloom for an eye watching from the left (menuart.js) - and your favourite NPC standing on the right,
// alive, watching the mouse and talking with you.
// A line opens its page alone in the middle of the screen (go()): Create a new world, Saved worlds, Settings - and a
// world being made or loaded. The lines go out one after another (the one pressed burns a moment longer), its light runs
// across the room, the disc rolls out of its corner to stand behind the page, and the page comes up like a screen
// switched on. Back - beside the page's own buttons - or Esc sends the page away and the lines are written again.
import { h, clear, panel, titleCase, timeAgo } from './util.js';
import { apiGet, apiPost, Link } from './net.js';
import { Portrait } from './portrait.js';
import { SettingsWindow } from './settings.js';
import { matureAck, showMatureNotice } from './mature.js';
import { icon } from './icons.js';
import { cablesSvg, discSvg } from './menuart.js';
import { uiConfirm, uiAlert, dialogOpen } from './dialog.js';

const ANIM_EXPR = { wave: ['happy', 0.7], laugh: ['happy', 1], shrug: ['curious', 0.4], nod: ['content', 0.5], think: ['curious', 0.6], blush: ['blushing', 0.8], hug: ['smitten', 0.8] };
const EMO_EXPR = { joy: 'happy', sadness: 'sad', anger: 'angry', surprise: 'surprised', affection: 'smitten', embarrassment: 'blushing', curiosity: 'curious' };
const PAGES = ['new', 'load', 'settings', 'progress'];
// (the person asked their system for less motion: pages simply fade, nothing flies)
const calm = () => { try { return matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; } };

export class Menu {
  constructor(boot) {
    this.boot = boot;
    this.el = null;
    this.mode = 'home';
    this.saves = [];
    this.sel = null;
    this.portrait = null;
    this.windows = [];
    this.page = null;          // the open page (its wrapper in the stage), or null at home
    this._goTok = 0;           // bumped by every go(), show() and hide(): late timers of an older transition do nothing
    this._onKey = null;
  }

  async show() {
    const root = document.getElementById('ui');
    if (this.el) this.el.remove();
    if (this.portrait) { this.portrait.dispose(); this.portrait = null; }
    this._goTok++;
    this.mode = 'home';
    this.page = null;
    this._homeDirty = false;
    // (arriving: the buttons come in one by one, as they do coming back from a page)
    const el = this.el = h('div', { id: 'menu', class: 'screen' + (calm() ? '' : ' arrive') },
      h('div', { class: 'menu-cables', html: cablesSvg() }), h('div', { class: 'menu-watermark', html: discSvg() }));
    root.appendChild(el);
    this.boot.input.uiMode = true;
    this.boot.input.unlock();
    this.left = h('div', { class: 'left' });
    this.mid = h('div', { class: 'menu-mid' });
    this.fav = h('div', { class: 'fav' });
    this.stage = h('div', { class: 'menu-stage' });      // the pages, alone in the middle
    el.appendChild(this.left);
    el.appendChild(this.mid);
    el.appendChild(this.fav);
    el.appendChild(h('div', { class: 'version' }, `${this.boot.title} v${this.boot.version}`));
    if (this.boot.lan && this.boot.lan.length && !this.boot.guest) el.appendChild(h('div', { class: 'lan', title: 'Open this address in a browser on any device on the same network' }, 'On your network: ', h('b', {}, this.boot.lan.join('   '))));
    el.appendChild(this.stage);
    this._keys(true);
    // (the New World screen's options, fetched now so the page opens at once)
    if (!this._schema) apiGet('world_options').then((sc) => { if (!this._schema) this._schema = sc; }).catch(() => {});
    await this.refreshSaves();
    if (this.el !== el) return;          // (hidden meanwhile: a game started)
    this.renderLeft();
    this.renderMid();
    this.renderFav();
    setTimeout(() => el.classList.remove('arrive'), 1600);
    // the 18+ notice, the first time in this browser (not waited for: show() resolves as before)
    if (!matureAck()) showMatureNotice(el, null);
  }

  hide() {
    this._goTok++;
    this._keys(false);
    if (this.portrait) { this.portrait.dispose(); this.portrait = null; }
    if (this.el) { this.el.remove(); this.el = null; }
    this.page = null;
    this.mode = 'home';
  }

  // ------------------------------------------------------------------ pages
  // Open a page - 'new', 'load', 'settings', 'progress' (opts.label: its title) - alone in the middle of the screen, or
  // go back 'home' to the buttons. opts.from: the button pressed (the burst of light starts there and it follows the page).
  go(mode, opts = {}) {
    const el = this.el;
    if (!el || (mode !== 'home' && !PAGES.includes(mode))) return;
    if (mode === this.mode && mode !== 'progress') return;            // (a second click while it opens)
    const tok = ++this._goTok;
    const from = this.mode;
    this.mode = mode;
    if (this.page) this._leave(this.page);
    this.page = null;
    el.classList.remove('arrive', 'returning');
    if (mode === 'home') {
      // (the home screen drawn again if a world was deleted while a page was open - drawn now, while it is still away)
      if (this._homeDirty) { this._homeDirty = false; this.renderLeft(); this.renderMid(); }
      el.classList.remove('paged');
      el.dataset.page = '';
      for (const b of this.left.querySelectorAll('.chosen')) b.classList.remove('chosen');
      this.left.inert = this.mid.inert = this.fav.inert = false;
      if (!calm()) {
        void el.offsetWidth;                           // (so the buttons' homecoming plays from where they were swept to)
        el.classList.add('returning');
        setTimeout(() => { if (this._goTok === tok && this.el === el) el.classList.remove('returning'); }, 1300);
      }
      return;
    }
    if (from === 'home') {
      el.classList.add('paged');
      this.left.inert = this.mid.inert = this.fav.inert = true;      // (nothing swept away can be clicked or tabbed to)
      if (opts.from && opts.from.classList && this.left.contains(opts.from)) opts.from.classList.add('chosen');
      this._burst(opts.from);
    }
    el.dataset.page = mode;
    // a page coming after another waits a moment longer, while the other goes
    const page = h('div', { class: 'menu-page entering page-' + mode, style: `--delay:${from === 'home' ? 230 : 200}ms` });
    this.page = page;
    this.stage.appendChild(page);
    setTimeout(() => page.classList.remove('entering'), calm() ? 400 : 1700);
    if (mode === 'new') this.newForm(page);
    else if (mode === 'load') this.loadList(page);
    else if (mode === 'settings') this.settingsPage(page);
    else this.progressPage(page, opts.label || '');
  }

  back() { if (this._canBack()) this.go('home'); }

  // Back is there on every page but a world being made or loaded (until it fails)
  _canBack() {
    return !!this.el && (this.mode === 'new' || this.mode === 'load' || this.mode === 'settings' || (this.mode === 'progress' && !!this._progFailed));
  }

  _backBtn() {
    return h('button', { class: 'btn menu-back', title: 'Back to the main menu (Esc)', onclick: () => this.back() }, icon('back'), 'Back');
  }

  // the page that was open goes: whatever was being typed is kept (a field's change is saved as it loses focus), then
  // it sinks away and is removed
  _leave(page) {
    const a = document.activeElement;
    if (a && page.contains(a) && a.blur) a.blur();
    page.inert = true;
    page.classList.remove('entering');
    page.classList.add('leaving');
    setTimeout(() => page.remove(), calm() ? 200 : 340);
  }

  // Esc on a page: back to the buttons - unless something on top has it (a question, the 18+ notice, a key being bound
  // in Settings), or a world is being made
  _keys(on) {
    if (this._onKey) { window.removeEventListener('keydown', this._onKey, true); this._onKey = null; }
    if (!on) return;
    this._onKey = (e) => {
      if (e.key !== 'Escape' || e.repeat || !this._canBack()) return;
      if (dialogOpen() || (this.boot.input && this.boot.input.listening) || this.el.querySelector('#mature-notice')) return;
      e.preventDefault();
      this.go('home');
    };
    window.addEventListener('keydown', this._onKey, true);      // (capture: before a text field on the page keeps it)
  }

  // the flourish of a page opening: the light of the line pressed runs out across the room, and sparks of it
  _burst(from) {
    if (!this.el || calm()) return;
    const r = this.el.getBoundingClientRect();
    let x = r.width / 2, y = r.height / 2;
    if (from && from.getBoundingClientRect) {
      const b = from.getBoundingClientRect();
      x = b.left + Math.min(46, b.width / 2) - r.left;
      y = b.top + b.height / 2 - r.top;
    }
    const burst = h('div', { class: 'menu-burst', style: `left:${Math.round(x)}px;top:${Math.round(y)}px` });
    for (let i = 0; i < 16; i++) {
      const a = (i / 16) * Math.PI * 2 + (i % 3) * 0.17;
      const d = 70 + ((i * 47) % 110);
      burst.appendChild(h('i', { class: 'mote' + (i % 3 === 0 ? ' pk' : i % 3 === 1 ? ' bl' : ''),
        style: `--dx:${Math.round(Math.cos(a) * d)}px;--dy:${Math.round(Math.sin(a) * d)}px;--t:${(0.6 + (i % 5) * 0.09).toFixed(2)}s` }));
    }
    this.el.appendChild(burst);
    setTimeout(() => burst.remove(), 1300);
  }

  async refreshSaves() {
    try { this.saves = (await apiGet('saves')).saves || []; } catch (e) { this.saves = []; }
    try { this.profile = await apiGet('profile'); } catch (e) { this.profile = {}; }
  }

  renderLeft() {
    const b = clear(this.left);
    b.appendChild(h('div', { class: 'logo term' }, h('div', { class: 'logo-txt' }, '> RUST & BLOOM'), h('small', {}, 'Sentient World v' + this.boot.version)));
    const last = this.profile && this.profile.last_world && this.saves.find((s) => s.dir === this.profile.last_world);
    let n = 0;      // (each line's place: they go out and are written again one after another)
    const btn = (label, to, ic, fn, cls = '') => h('button', { class: 'btn ' + cls, style: `--i:${n++}`, title: `${label}: ${to}`, onclick: fn },
      icon(ic), h('span', {}, `[${label}]`), h('span', { class: 'dots', 'aria-hidden': 'true' }), h('span', { class: 'to' }, `<${to}>`));
    const N = this.saves.length;
    b.appendChild(h('div', { class: 'menu-term term' }, h('h2', {}, '>MAIN MENU'), h('div', { class: 'menu-btns' },
      last ? btn('Continue', last.name, 'play', (e) => this.load(last.dir, e.currentTarget), 'primary') : null,
      btn('New world', 'Write its history', 'newworld', (e) => this.go('new', { from: e.currentTarget }), last ? '' : 'primary'),
      btn('Load world', N === 1 ? '1 saved' : N + ' saved', 'folder', (e) => this.go('load', { from: e.currentTarget })),
      btn('Settings', 'Configure', 'settings', (e) => this.go('settings', { from: e.currentTarget })),
      btn('Quit', this.boot.guest ? 'Leave' : 'Save & shut down', 'power', () => this.quit(), 'danger'))));
  }

  // under the lines: a little welcome (the pages open over it, in the stage)
  renderMid() {
    const b = clear(this.mid);
    b.appendChild(h('div', { class: 'welcome term' }, h('h2', {}, '>WELCOME'),
      h('p', {}, 'A living world that keeps turning while you are away: centuries of history, hundreds of towns, thousands of people - and every one of them has a body, a mind, a family and a past.'),
      h('p', { class: 'muted' }, 'Pick a favourite person in your world (talk to them and choose ', h('span', { class: 'inline-btn' }, icon('star'), 'Favourite'), ') and they will wait for you here. Click the game window to capture the mouse; Esc releases it.')));
  }

  // ------------------------------------------------------------------ the New World screen
  // Built from the server's description of the world options (GET /api/world_options, sentient/world/options.py):
  // sections, a short description under every option, an Advanced fold, and on the right a quick preview of the world
  // the seed and options make (GET /api/preview.png) with what creating it will take.
  async newForm(b) {
    if (!this._schema) {
      // (not fetched yet: the page shows itself at once, and its options when they come)
      if (!b.firstChild) {
        const wait = panel('Create a new world', { cls: 'newworld', noclose: true, icon: 'newworld' });
        wait.body.appendChild(h('div', { class: 'muted nw-wait' }, icon('hourglass'), ' Unrolling the maps...'));
        b.appendChild(wait);
      }
      try { this._schema = await apiGet('world_options'); } catch (e) { this._schema = null; }
    }
    if (this.mode !== 'new' || this.page !== b) return;
    const sc = this._schema;
    if (!sc) return this.newFormBasic(b);
    clear(b);
    const st = this._nw || (this._nw = { world: {}, adv: false, seed: String(Math.floor(Math.random() * 2147483646) + 1), size: 4096,
      name: 'New World', pname: 'Wanderer', start: 'town', party: true });
    const opts = [];
    for (const sec of sc.sections) for (const o of sec.options) opts.push(o);
    const defaults = () => { for (const o of opts) st.world[o.key] = Array.isArray(o.default) ? o.default.slice() : o.default; };
    if (!Object.keys(st.world).length) defaults();
    const stop = (el) => { el.addEventListener('keydown', (e) => e.stopPropagation()); return el; };
    const p = panel('Create a new world', { cls: 'newworld', noclose: true, icon: 'newworld' });
    const form = h('div', { class: 'nw-form scroll' });
    const side = h('div', { class: 'nw-side' });
    p.body.appendChild(h('div', { class: 'nw' }, form, side));
    const advEls = [];
    const row = (label, el, desc, adv) => {
      const d = desc instanceof Node ? desc : (desc ? h('div', { class: 'desc' }, desc) : null);
      const r = h('div', { class: 'nw-row' + (adv ? ' adv' : '') }, h('div', { class: 'nw-label' }, label, d), h('div', { class: 'nw-ctl' }, el));
      if (adv) advEls.push(r);
      return r;
    };
    const section = (title, ...rows) => h('div', { class: 'nw-sec' }, h('h3', {}, title), ...rows);
    // -- the world
    const name = stop(h('input', { type: 'text', value: st.name, maxlength: 40, oninput: () => { st.name = name.value; } }));
    const seed = stop(h('input', { type: 'text', value: st.seed, style: { width: '150px' }, oninput: () => { st.seed = seed.value; this._nwPreview(); } }));
    const dice = h('button', { class: 'btn small', title: 'Another seed', onclick: () => {
      st.seed = seed.value = String(Math.floor(Math.random() * 2147483646) + 1); this._nwPreview(); } }, icon('dice'), 'Roll');
    const size = h('select', { onchange: () => { st.size = +size.value; this._nwSummary(); this._nwPreview(); } },
      sc.sizes.map((z) => h('option', { value: z.size, selected: z.size === st.size }, `${z.label} (${z.size} × ${z.size})`)));
    form.appendChild(section('World',
      row('World name', name),
      row('Seed', h('div', { class: 'row' }, seed, dice), 'Same seed and options, same world'),
      row('Size', size, 'Centuries of history are written for every world: peoples, wars, trade, a lost age')));
    // -- the options of each section, drawn from the schema
    const wordOf = (o, v) => {
      if (o.words.length === 5) {
        // [at the minimum, below the default, the default, above it, at the maximum]
        if (Math.abs(v - o.default) < 1e-6) return o.words[2];
        if (v <= o.min + 1e-6) return o.words[0];
        if (v >= o.max - 1e-6) return o.words[4];
        return v < o.default ? o.words[1] : o.words[3];
      }
      if (Math.abs(v - o.default) < 1e-6) return o.words[1];
      const span = v < o.default ? (o.default - o.min) : (o.max - o.default);
      const pct = Math.round(Math.abs(v - o.default) / (span || 1) * 100);
      const w = v < o.default ? o.words[0] : o.words[2];
      return pct >= 100 ? w : `${w} · ${pct}%`;
    };
    const ctl = (o) => {
      const v = st.world[o.key];
      if (o.type === 'choice') {
        const desc = h('div', { class: 'desc' });
        const setDesc = () => { const c = o.choices.find((c) => c.value === st.world[o.key]); desc.textContent = c ? c.desc : ''; };
        const sel = h('select', { onchange: () => { st.world[o.key] = sel.value; setDesc(); this._nwSummary(); this._nwPreview(); } },
          o.choices.map((c) => h('option', { value: c.value, selected: c.value === v }, c.label)));
        setDesc();
        desc.classList.add('nw-cdesc');
        return row(o.label, h('div', {}, sel, desc), o.desc, o.advanced);
      }
      if (o.type === 'slider') {
        const lab = h('span', { class: 'nw-word' }, wordOf(o, v));
        const rng = h('input', { type: 'range', min: o.min, max: o.max, step: o.step, value: v, oninput: () => {
          st.world[o.key] = +rng.value; lab.textContent = wordOf(o, +rng.value); this._nwSummary(); this._nwPreview(); } });
        return row(o.label, h('div', { class: 'nw-slider' }, rng, lab), o.desc, o.advanced);
      }
      if (o.type === 'bool') {
        // (an option that needs the language model - "Write the lore with the language model" - says, while it is ticked,
        // whether the LLM endpoint of Settings answers: GET /api/llm/probe)
        const probe = o.probe === 'llm' ? h('div', { class: 'desc nw-probe' }) : null;
        const cb = h('input', { type: 'checkbox', checked: !!v, onchange: () => { st.world[o.key] = cb.checked; this._nwSummary(); if (probe) this._nwProbe(probe, cb.checked); } });
        if (probe && v) this._nwProbe(probe, true);
        return row(o.label, cb, probe ? h('div', {}, h('div', { class: 'desc' }, o.desc), probe) : o.desc, o.advanced);
      }
      if (o.type === 'multi') {
        const box = h('div', { class: 'nw-multi' });
        for (const c of o.choices) {
          const cb = h('input', { type: 'checkbox', checked: v.includes(c.value), onchange: () => {
            const cur = new Set(st.world[o.key]);
            if (cb.checked) cur.add(c.value); else cur.delete(c.value);
            st.world[o.key] = o.choices.map((x) => x.value).filter((x) => cur.has(x));
            this._nwSummary(); this._nwPreview();
          } });
          box.appendChild(h('label', { class: 'nw-chk' }, cb, ' ', c.label));
        }
        return row(o.label, box, o.desc, o.advanced);
      }
      return null;
    };
    for (const sec of sc.sections) form.appendChild(section(sec.title, ...sec.options.map(ctl)));
    // -- you
    const pname = stop(h('input', { type: 'text', value: st.pname, maxlength: 24, oninput: () => { st.pname = pname.value; } }));
    const start = h('select', { onchange: () => { st.start = start.value; } },
      (sc.starts || []).map((s_) => h('option', { value: s_.value, selected: s_.value === st.start }, s_.label)));
    const party = h('input', { type: 'checkbox', checked: st.party, onchange: () => { st.party = party.checked; } });
    form.appendChild(section('You',
      row('Your name', pname),
      row('Start in', start, 'Where you wake: a place of that kind, if the world has one'),
      row('Adventuring party', party, 'Begin with companions and their animals')));
    const advToggle = h('input', { type: 'checkbox', checked: st.adv, onchange: () => { st.adv = advToggle.checked; showAdv(); } });
    const showAdv = () => { for (const r of advEls) r.classList.toggle('hidden', !st.adv); };
    showAdv();
    // -- the preview, the summary and the buttons
    this._nwImg = h('img', { class: 'nw-map', alt: '' });
    this._nwMsg = h('div', { class: 'nw-prev-msg' }, 'Drawing the land...');
    this._nwSum = h('div', { class: 'nw-sum' });
    const create = h('button', { class: 'btn primary nw-go' }, icon('sprout'), 'Create world');
    create.addEventListener('click', async () => {
      if (!matureAck()) { showMatureNotice(this.el, () => create.click()); return; }      // (the 18+ notice first)
      create.disabled = true;
      try {
        const r = await apiPost('new', { name: st.name, seed: st.seed || null, size: st.size, player_name: st.pname, start: st.start,
          party: st.party, world: st.world });
        if (!r.ok) throw new Error('Another world is being created or loaded.');
        this.progress('Creating ' + st.name);
      } catch (e) { create.disabled = false; uiAlert(e.message, { title: 'Not now', icon: 'hourglass' }); }
    });
    const reset = h('button', { class: 'btn', title: 'Every option back to its default', onclick: () => { defaults(); this.newForm(b); } }, icon('reset'), 'Defaults');
    side.appendChild(h('div', { class: 'nw-prev' }, this._nwImg, this._nwMsg));
    side.appendChild(h('div', { class: 'nw-cap muted' }, 'A quick sketch of the land from the seed and options: the real map, its rivers, towns and roads, is drawn when the world is made.'));
    side.appendChild(this._nwSum);
    side.appendChild(h('label', { class: 'nw-chk nw-advt' }, advToggle, ' Show advanced options'));
    // the page's buttons: Back to the main menu and Defaults side by side, Create world under them
    side.appendChild(h('div', { class: 'nw-actions' }, h('div', { class: 'nw-act-row' }, this._backBtn(), reset), create));
    b.appendChild(p);
    this._nwSummary();
    this._nwPreview(true);
    setTimeout(() => { if (name.isConnected && !this.el.querySelector('#mature-notice')) name.focus({ preventScroll: true }); }, 60);
  }

  _nwSummary() {
    const st = this._nw, sc = this._schema, el = this._nwSum;
    if (!st || !sc || !el) return;
    const z = sc.sizes.find((x) => x.size === st.size) || sc.sizes[1];
    const land = sc.sections[0].options[0].choices.find((c) => c.value === st.world.terrain);
    const era = sc.sections[1].options[0].choices.find((c) => c.value === st.world.era);
    const t = (s) => s >= 120 ? `about ${Math.round(s / 60)} minutes` : `about ${Math.round(s / 5) * 5} seconds`;
    clear(el).appendChild(h('div', { class: 'nw-sum-head' }, `${land ? land.label : ''}${era && era.value !== 'mixed' ? ' · ' + era.label : ''}`));
    el.appendChild(h('div', { class: 'kv' },
      h('span', {}, 'Size'), h('span', {}, `${z.size} × ${z.size} blocks`),
      h('span', {}, 'Towns'), h('span', {}, z.towns),
      h('span', {}, 'Creating it'), h('span', {}, t(z.secs)),
      h('span', {}, 'Memory'), h('span', {}, `about ${z.mem} MB`),
      h('span', {}, 'On disk'), h('span', {}, `about ${z.disk} MB at first`)));
    if (z.lazy) el.appendChild(h('div', { class: 'desc', style: { marginTop: '6px' } },
      'A world this large wakes as you travel: the towns near where you start are peopled at once, the others the first time someone comes near.'));
  }

  // whether the language model answers (the endpoint set in Settings): the lore option's line on the New World screen
  async _nwProbe(el, on) {
    const n = (this._nwProbeN = (this._nwProbeN || 0) + 1);
    clear(el);
    if (!on) return;
    el.appendChild(h('span', { class: 'muted' }, icon('hourglass'), ' Asking the language model...'));
    let r;
    try { r = await apiGet('llm/probe?force=1'); } catch (e) { r = { ok: false, error: e.message }; }
    if (n !== this._nwProbeN || !el.isConnected) return;
    clear(el);
    if (r && r.ok) {
      const model = (r.models || []).filter(Boolean)[0];
      el.appendChild(h('span', { class: 'up' }, icon('check'), ` The language model answered${model ? ' (' + model + ')' : ''}: it will write the lore.`));
    } else {
      const why = r && r.error ? String(r.error).replace(/^models:\s*/, '').slice(0, 90) : '';
      el.appendChild(h('span', { style: { color: 'var(--amber)' } }, icon('warn'),
        ` No answer from ${(r && r.endpoint) || 'the LLM endpoint'}${why ? ' (' + why + ')' : ''}: the built-in lore will be used. The endpoint is set in Settings.`));
    }
  }

  _nwPreview(now) {
    clearTimeout(this._nwT);
    this._nwT = setTimeout(() => {
      const st = this._nw;
      if (!st || !this._nwImg) return;
      const q = `seed=${encodeURIComponent(st.seed || '')}&size=${st.size}&opts=${encodeURIComponent(JSON.stringify(st.world))}`;
      const n = (this._nwN = (this._nwN || 0) + 1);
      this._nwMsg.textContent = 'Drawing the land...';
      this._nwMsg.classList.remove('hidden');
      const img = new Image();
      img.onload = () => { if (n === this._nwN && this._nwImg) { this._nwImg.src = img.src; this._nwMsg.classList.add('hidden'); } };
      img.onerror = () => { if (n === this._nwN && this._nwMsg) this._nwMsg.textContent = 'No preview (the server is busy)'; };
      img.src = '/api/preview.png?' + q;
    }, now ? 0 : 450);
  }

  newFormBasic(b) {
    // (the form as it was, if the server cannot describe the world options)
    const p = panel('Create a new world', { cls: 'newworld-basic', noclose: true, icon: 'newworld' });
    const field = (label, el, desc) => h('div', { class: 'set-row' }, h('div', {}, label, desc ? h('div', { class: 'desc' }, desc) : null), el);
    const stop = (el) => { el.addEventListener('keydown', (e) => e.stopPropagation()); return el; };
    const name = stop(h('input', { type: 'text', value: 'New World', maxlength: 40 }));
    const seed = stop(h('input', { type: 'text', placeholder: 'random' }));
    const pname = stop(h('input', { type: 'text', value: 'Wanderer', maxlength: 24 }));
    const size = h('select', {}, h('option', { value: 2048 }, 'Region (2048 × 2048) — quicker'), h('option', { value: 4096, selected: true }, 'Continent (4096 × 4096)'),
      h('option', { value: 8192 }, 'Vast lands (8192 × 8192) — slow'));
    const start = h('select', {}, h('option', { value: 'town' }, 'A town or village'), h('option', { value: 'city' }, 'A city'));
    const party = h('input', { type: 'checkbox', checked: true });
    p.body.appendChild(field('World name', name));
    p.body.appendChild(field('Seed', seed, 'Same seed, same world'));
    p.body.appendChild(field('Size', size, 'Centuries of history are written for every world: peoples, wars, trade, a lost age'));
    p.body.appendChild(field('Your name', pname));
    p.body.appendChild(field('Start in', start));
    p.body.appendChild(field('Adventuring party', party, 'Begin with companions and their animals'));
    const create = h('button', { class: 'btn primary' }, icon('sprout'), 'Create world');
    create.addEventListener('click', async () => {
      if (!matureAck()) { showMatureNotice(this.el, () => create.click()); return; }      // (the 18+ notice first)
      create.disabled = true;
      try {
        const r = await apiPost('new', { name: name.value, seed: seed.value || null, size: +size.value, player_name: pname.value, start: start.value, party: party.checked });
        if (!r.ok) throw new Error('Another world is being created or loaded.');
        this.progress('Creating ' + name.value);
      } catch (e) { create.disabled = false; uiAlert(e.message, { title: 'Not now', icon: 'hourglass' }); }
    });
    p.body.appendChild(h('div', { class: 'row page-foot' }, this._backBtn(), h('div', { class: 'grow' }), create));
    clear(b).appendChild(p);
    setTimeout(() => { if (name.isConnected && !this.el.querySelector('#mature-notice')) name.focus({ preventScroll: true }); }, 60);
  }

  loadList(b) {
    const p = panel('Saved worlds', { cls: 'loadworld', noclose: true, icon: 'folder' });
    const list = h('div', { class: 'saves scroll' });
    if (!this.saves.length) {
      list.appendChild(h('div', { class: 'saves-empty' }, h('div', { class: 'muted' }, 'No saved worlds yet.'),
        h('button', { class: 'btn primary', onclick: () => this.go('new') }, icon('newworld'), 'New world')));
    }
    for (const s of this.saves) {
      const row = h('div', { class: 'save' + (this.sel === s.dir ? ' sel' : '') }, icon('globe'),
        h('div', { class: 'grow' }, h('div', { class: 'nm' }, s.name),
          h('div', { class: 'meta' }, `${s.type || 'Continents'} • ${s.size || '?'} × ${s.size || '?'} • ${s.label || 'day ' + s.day} • ${s.towns || '?'} towns • ${s.npcs || '?'} people • seed ${s.seed}`),
          h('div', { class: 'meta' }, 'Last played ' + timeAgo(s.last_played) + (s.player_town ? ' • started in ' + s.player_town : ''))),
        h('button', { class: 'btn primary', onclick: (e) => { e.stopPropagation(); this.load(s.dir); } }, icon('play'), 'Play'),
        h('button', { class: 'btn danger', onclick: async (e) => {
          e.stopPropagation();
          if (!(await uiConfirm(`Delete "${s.name}" forever? Its people, towns and history go with it.`, { title: 'Delete a world', ok: 'Delete', okIcon: 'trash', danger: true, icon: 'trash' }))) return;
          await apiPost('delete', { dir: s.dir });
          await this.refreshSaves();
          if (!this.el) return;
          // (the buttons and the welcome count the worlds: drawn again when the page closes - not now, behind it)
          if (this.mode === 'home') { this.renderLeft(); this.renderMid(); } else this._homeDirty = true;
          // (the list drawn again where it was, scrolled where it was)
          if (this.mode === 'load' && this.page === b) {
            const top = list.scrollTop;
            this.loadList(b);
            const nl = b.querySelector('.saves');
            if (nl) nl.scrollTop = top;
          }
        } }, icon('trash'), 'Delete'));
      // (choosing a world marks it - the list is not drawn again, so it keeps its place)
      row.addEventListener('click', () => { this.sel = s.dir; for (const r of list.children) r.classList.toggle('sel', r === row); });
      row.addEventListener('dblclick', () => this.load(s.dir));
      list.appendChild(row);
    }
    p.body.appendChild(list);
    const n = this.saves.length;
    p.body.appendChild(h('div', { class: 'row page-foot' }, this._backBtn(), h('div', { class: 'grow' }),
      n ? h('span', { class: 'muted' }, `${n} saved world${n > 1 ? 's' : ''} · double-click one to play`) : null));
    clear(b).appendChild(p);
  }

  // the start menu's Settings: the same window as in the game, as a page, with Back (its close button goes back too)
  settingsPage(b) {
    const w = new SettingsWindow(this.boot, null, { back: () => this.back() });
    w.el.closeBtn.title = 'Back to the main menu (Esc)';
    w.el.closeBtn.addEventListener('click', () => this.back());
    clear(b).appendChild(w.el);
  }

  async load(dir, from) {
    if (!matureAck()) return showMatureNotice(this.el, () => this.load(dir, from));       // Continue, Play: the 18+ notice first
    // (one at a time: the second click of a double click on Continue asked again, was told "busy" and left that
    // message standing over the game the first had started)
    if (this._loading) return;
    this._loading = true;
    try {
      const st = await apiGet('state');
      if (st.session && st.world && this.saves.find((s) => s.dir === dir && s.name === st.world)) { this.boot.startGame(); return; }
      const r = await apiPost('load', { dir });
      if (!r.ok) throw new Error('Busy, try again in a moment.');
      this.progress('Loading', from);
    } catch (e) { uiAlert(e.message, { title: 'Not now', icon: 'hourglass' }); } finally { this._loading = false; }
  }

  // a world being made or loaded: its page, until the game starts (or it fails: then Back)
  progress(label, from) { this.go('progress', { label, from }); }

  progressPage(b, label) {
    this._progFailed = false;
    const page = b;
    const alive = () => this.page === page && this.mode === 'progress' && !!this.el;
    const bar = h('div');
    const msg = h('div', { class: 'muted', style: { marginTop: '8px' } }, 'Starting...');
    // the chronicle, told as it is written: the lost age, the first peoples, then the centuries year by year
    const chron = h('div', { class: 'chronicle hidden' });
    const box = panel(label, { cls: 'progress-page', noclose: true, icon: 'hourglass' });
    const foot = h('div', { class: 'row page-foot hidden' }, this._backBtn());
    // Back is offered once the job has failed - or is gone (the server restarted: no job, no world) - or while the
    // server has not answered for a while (the page keeps waiting: if the world comes, the game still starts)
    let lost = 0, down = 0;
    const fail = (text) => {
      msg.textContent = text; msg.style.color = 'var(--red)';
      this._progFailed = true; foot.classList.remove('hidden'); box.classList.add('failed');
    };
    box.body.appendChild(h('div', { class: 'bar', style: { width: '100%' } }, bar));
    box.body.appendChild(msg);
    box.body.appendChild(chron);
    box.body.appendChild(foot);
    clear(b).appendChild(box);
    let told = 0;
    const tell = (line) => {
      let el;
      const m = /^Year (\d+): (.*)$/.exec(line);
      if (m) el = h('div', { class: 'chr-line' }, h('span', { class: 'chr-year' }, m[1]), h('span', {}, m[2]));
      else if (line.startsWith('Before memory:')) el = h('div', { class: 'chr-line chr-lost' }, h('span', { class: 'chr-year' }, 'before'), h('span', {}, line.slice(15)));
      else el = h('div', { class: 'chr-line chr-head' }, line);
      chron.appendChild(el);
      while (chron.childNodes.length > 40) chron.removeChild(chron.firstChild);
      chron.scrollTop = chron.scrollHeight;
    };
    // history is written in seconds; it is told at a reading pace while the towns and their people are made
    const queue = [];
    const pump = () => {
      if (!alive()) return;
      if (queue.length) { tell(queue.shift()); chron.classList.remove('hidden'); }
      setTimeout(pump, queue.length > 40 ? 140 : queue.length > 15 ? 280 : 560);
    };
    pump();
    const poll = async () => {
      if (!alive()) return;
      try {
        const st = await apiGet('state');
        if (!alive()) return;
        if (down >= 25 && !st.job) { fail('The server came back without this world being made. Go back and try again.'); return; }
        if (down) { down = 0; if (this._progFailed && st.job && !st.job.error) { this._progFailed = false; foot.classList.add('hidden'); box.classList.remove('failed'); msg.style.color = ''; } }
        const j = st.job || {};
        bar.style.width = Math.round((j.progress || 0) * 100) + '%';
        msg.textContent = (j.label || '').startsWith('Year ') ? 'Writing history' : (j.label || '');
        const lines = j.chronicle || [];
        const total = j.chronicle_n || lines.length;
        if (total > told) {
          for (const line of lines.slice(Math.max(0, lines.length - (total - told)))) queue.push(line);
          told = total;
        }
        if (j.error) { fail('Failed: ' + j.error); return; }
        if (j.done && st.session) { this.boot.startGame(); return; }
        // (no job, or one done without a world, poll after poll: nothing is coming)
        lost = (!st.job || (j.done && !st.session)) ? lost + 1 : 0;
        if (lost >= 10) { fail('The world was not made or loaded (the server may have restarted). Go back and try again.'); return; }
      } catch (e) {
        down += 1;
        if (down >= 25 && !this._progFailed) fail('The server does not answer. Still waiting - or go back.');
        else if (!this._progFailed) msg.textContent = 'Waiting for the server...';
      }
      setTimeout(poll, 400);
    };
    poll();
  }

  openSettings() { this.go('settings'); }

  async quit() {
    const away = this.boot.guest;             // (the game runs on another machine: it goes on there)
    if (!(await uiConfirm(away ? 'Leave the game? The world is saved, and stays open on the machine that runs it.' : 'Save the world and quit the game?',
      { title: 'Quit', ok: away ? 'Leave' : 'Save & quit', okIcon: 'power', danger: true, icon: 'power' }))) return;
    try { await apiPost('shutdown', {}); } catch (e) { /* the server is going away */ }
    document.body.innerHTML = '<div class="screen center quit-screen"><i class="ri ri-emblem"></i><div class="boot-title">RUST<span class="amp">&amp;</span>BLOOM</div>'
      + '<div class="boot-sub">The world is saved. You can close this window.</div></div>';
    setTimeout(() => window.close(), 300);
  }

  // ------------------------------------------------------------------ favourite NPC
  async renderFav() {
    const b = clear(this.fav);
    const fav = this.profile && this.profile.favorite;
    if (!fav || !fav.app) {
      b.appendChild(h('div', { class: 'fav-none term' }, 'Your favourite person will wait for you here.'));
      return;
    }
    const canvas = h('canvas');
    b.appendChild(canvas);
    this.portrait = new Portrait(canvas, { fov: 26 });
    const app = Object.assign({}, fav.app);
    this.portrait.setApp(app);
    this.portrait.setState({ anim: 'idle', expr: ['content', 0.4] });
    const line = h('div', { class: 'fav-line' }, '');
    const inp = h('input', { type: 'text', placeholder: 'Say something to ' + (fav.name || '').split(' ')[0] + '...', style: { width: '100%', marginTop: '6px' } });
    const card = panel(fav.name || 'Your favourite', { tab: true, noclose: true, icon: 'star', cls: 'fav-card' });
    for (const el of [h('div', { class: 'muted' }, [fav.profession ? titleCase(fav.profession) : null, `${Math.floor(fav.age || 0)} ${Math.floor(fav.age || 0) === 1 ? 'year' : 'years'} old`, `from "${fav.world}"`].filter(Boolean).join(' • ')), line, inp]) card.body.appendChild(el);
    b.appendChild(card);
    const say = (r) => {
      if (!r || !r.say) return;
      line.textContent = '“' + r.say + '”';
      const ex = r.anim && ANIM_EXPR[r.anim] ? ANIM_EXPR[r.anim] : r.emotion && EMO_EXPR[r.emotion] ? [EMO_EXPR[r.emotion], 0.7] : ['content', 0.5];
      this.portrait.setState({ expr: ex, anim: r.anim === 'wave' ? 'talk' : r.anim === 'think' ? 'look_down' : 'talk', speech: 1 });
      this.boot.audio.voice(fav.id || 'fav', r.say, 2);
      clearTimeout(this._talkT);
      this._talkT = setTimeout(() => this.portrait && this.portrait.setState({ anim: 'idle', speech: 0, expr: ['content', 0.4] }), 1800 + r.say.length * 45);
    };
    inp.addEventListener('keydown', async (e) => {
      e.stopPropagation();
      if (e.key !== 'Enter' || !inp.value.trim()) return;
      const text = inp.value.trim();
      inp.value = '';
      line.textContent = '...';
      this.portrait.setState({ expr: ['curious', 0.6] });
      try { say(await apiPost('menu_npc/talk', { text })); } catch (err) { line.textContent = ''; }
    });
    canvas.addEventListener('click', () => {
      // a tap on the shoulder: they notice and react in persona
      this.portrait.setState({ expr: ['surprised', 0.6] });
      setTimeout(() => this.portrait && this.portrait.setState({ expr: ['happy', 0.6] }), 600);
    });
    try { say(await apiPost('menu_npc/greet', {})); } catch (e) { /* offline */ }
  }
}
