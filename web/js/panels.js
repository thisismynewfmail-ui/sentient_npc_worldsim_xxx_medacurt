// Game windows: inventory & crafting, containers, stations, shops, market, realty, party,
// journal, NPC conversation, F2 inspection, thoughts, reading and writing, pause and death.
import { h, clear, panel, clamp, fmtMoney, titleCase, timeAgo } from './util.js';
import { itemIcon } from './sprites.js';
import { icon, skillIcon, emotionIcon, needIcon, slotIcon, kindIcon } from './icons.js';
import { itemName, slotContent, keyHint, kitLabel, kitLooks, deck } from './ui.js';
import { Portrait } from './portrait.js';
import { apiGet, apiPost } from './net.js';
import { renderLoreBook, townLegend } from './lorebook.js';

// key / value pairs on a two-column grid: every key and value must be its own element (bare text nodes would merge into one cell)
const kv = (...xs) => h('div', { class: 'kv' }, xs.flat().map((x) => (x instanceof Node ? x : h('span', {}, String(x ?? '')))));

const SLOT_ORDER = ['hat', 'face', 'jacket', 'inner_top', 'outer_top', 'inner_bottom', 'outer_bottom', 'feet_inner', 'feet_outer'];
const SLOT_HINT = { hat: 'Hat', face: 'Face', jacket: 'Jacket', inner_top: 'Inner top', outer_top: 'Outer top', inner_bottom: 'Inner bottom',
  outer_bottom: 'Outer bottom', feet_inner: 'Socks', feet_outer: 'Shoes' };
// a strip across a window that says something: plain, or good, bad, warn
const strip = (cls, ic, ...kids) => h('div', { class: 'strip' + (cls ? ' ' + cls : '') }, icon(ic), h('span', {}, ...kids));
// a bar with an icon, a name and a figure; v 0..1 (signed: -1..1, from the middle)
function meter(ic, label, v, col, opts = {}) {
  const pct = clamp(Math.abs(v)) * (opts.signed ? 50 : 100);
  const fill = h('div', { style: { left: opts.signed ? (v >= 0 ? '50%' : (50 - pct) + '%') : '0', width: opts.grow ? '0%' : pct + '%', backgroundColor: col } });
  if (opts.grow) requestAnimationFrame(() => { fill.style.width = pct + '%'; });
  return h('div', { class: 'meter' }, ic ? icon(ic) : null, h('span', { class: 'ml', title: label }, label), h('div', { class: 'mb' + (opts.signed ? ' center' : '') }, fill), h('span', { class: 'mv' }, opts.txt ?? Math.round(v * 100)), opts.note !== undefined ? h('span', { class: 'muted mn' }, opts.note) : null);
}
// red below a third, amber below two thirds, mint above: how well a thing stands
const levelCol = (v) => (v < 0.3 ? '#ee1048' : v < 0.55 ? '#ffb43c' : '#04d4a0');
const MINT = '#04d4a0', RED = '#ee1048', AMBER = '#ffb43c', ICE = '#4fc6e0', VIOLET = '#a970ff', PINK = '#f06ba0';

function counts(slots) {
  const c = {};
  for (const s of slots || []) if (s) c[s.k] = (c[s.k] || 0) + s.n;
  return c;
}

function recipeOut(game, r) {
  if (r.out.startsWith('cloth:')) { const t = game.reg.clothes[r.out.split(':')[1]]; return { k: r.out, n: 1, col: '#8a7a6a', slot: t && t.slot, name: t && t.name }; }
  return { k: r.out, n: r.n };
}

function recipeName(game, r) {
  if (r.out.startsWith('cloth:')) { const t = game.reg.clothes[r.out.split(':')[1]]; return t ? t.name : r.out; }
  const d = game.reg.items[r.out];
  return (d ? d.name : r.out) + (r.n > 1 ? ' ×' + r.n : '');
}

function iconBox(game, it, size = 30) {
  return h('div', { class: 'ic', style: { width: size + 'px', height: size + 'px' } }, h('div', { class: 'icon', style: { inset: '0', backgroundImage: `url(${itemIcon(it)})` } }));
}

// the creative palette's groups: [name, [item keys]] - every placeable block and useful item, each in one group
let CREATIVE = null;
// each group of creative mode's things, its icon
const GROUP_ICON = { 'Building': 'bricks', 'Glass & light': 'lantern', 'Doors & furniture': 'door', 'Workstations': 'station', 'Nature': 'sprout',
  'Tools & gear': 'craft', 'Food & goods': 'food', 'Furnishings': 'sitting', 'Table & decor': 'bowl', 'Street & shop': 'shop', 'Carved work': 'ruin', 'Machines': 'chip', 'Strange': 'eye' };
function creativeGroups(g) {
  if (CREATIVE) return CREATIVE;
  const R = g.reg, B = R.blocks;
  const groups = [['Building', []], ['Glass & light', []], ['Doors & furniture', []], ['Workstations', []], ['Nature', []],
    ['Tools & gear', []], ['Food & goods', []], ['Furnishings', []], ['Table & decor', []], ['Street & shop', []], ['Carved work', []], ['Machines', []], ['Strange', []]];
  const put = (i, k) => groups[i][1].push(k);
  const skip = new Set(['air', 'bedrock', 'water', 'lava']);
  for (const [k, d] of Object.entries(R.items)) {
    if (k.startsWith('cloth:')) continue;
    const b = d.block ? B[d.block] : null;
    if (b) {
      if (skip.has(b.name) || b.hardness < 0) continue;
      const sh = b.shape, mat = b.mat;
      if (sh === 'kit') {                               // the furnishings: by what they are for (the put-out half of a lamp is the same lamp)
        const t = new Set(b.tags || []), n = b.kit || ''; if (n.endsWith('_off') || n === 'curtain_shut') continue;
        put(t.has('horror') ? 12 : t.has('build') || t.has('trim') ? 10 : t.has('wild') || t.has('plant') || mat === 'plant' && !t.has('decor') ? 4 : t.has('industrial') || t.has('mechanical') && !t.has('street') || t.has('medical') ? 11
          : t.has('street') || t.has('shop') || t.has('civic') || t.has('farm') || t.has('awning') || t.has('modern') || t.has('road') ? 9 : t.has('furniture') || b.furniture && b.furniture !== 'art' && b.furniture !== 'decor' ? 7 : 8, k); continue;
      }
      if (sh === 'station') put(3, k);
      else if (mat === 'glass' || (b.light || 0) > 0 || ['torch', 'lantern', 'candle', 'lamp_post', 'brazier'].includes(sh)) put(1, k);
      else if (['door', 'fence', 'gate', 'pane', 'ladder', 'chain', 'sign', 'bed', 'chair', 'table', 'stool', 'bench', 'pew', 'sofa', 'chest',
        'toilet', 'bathtub', 'painting', 'banner', 'carpet', 'gravestone', 'floodgate', 'pipe'].includes(sh) || b.furniture || b.container) put(2, k);
      else if (['plant', 'leaves'].includes(mat) || ['cross', 'cactus', 'lily', 'vine', 'potted'].includes(sh)) put(4, k);
      else put(0, k);
    } else if (['tool', 'weapon', 'ammo', 'medical', 'key', 'instrument'].includes(d.cat)) put(5, k);
    else put(6, k);
  }
  CREATIVE = groups.filter(([, items]) => items.length);
  return CREATIVE;
}

// =========================================================================== inventory
export class InventoryWindow {
  constructor(game) {
    this.game = game;
    this.kind = 'inventory';
    this.tab = 'recipes';
    this.filter = '';
    this.el = panel('Inventory', { cls: 'invwin', icon: 'inventory' });
    this.doll = h('canvas', { width: 204, height: 238 });
    this.portrait = new Portrait(this.doll, { fov: 26 });
    this.portrait.setState({ anim: 'idle', expr: ['content', 0.3] });
    this.render();
  }
  dispose() { this.portrait.dispose(); this.game.link.send({ t: 'inv', op: 'grid_return' }); }
  render() {
    const g = this.game, inv = g.inv, ui = g.ui;
    const st = this.cgrid ? this.cgrid.scrollTop : 0;   // the palette's scroll, kept across a re-render (an item taken)
    const b = clear(this.el.body);
    // ---- left: your likeness, and what you wear (each empty slot shows the shape of what goes there)
    const outfit = h('div', { class: 'outfit' }, SLOT_ORDER.map((s) => ui.slot('o:' + s, inv.outfit[s], { hint: SLOT_HINT[s], sil: slotIcon(s) })));
    const app = Object.assign({}, g.playerApp(), { outfit: inv.outfit });
    const key = JSON.stringify(inv.outfit);
    if (key !== this._outfitKey) { this._outfitKey = key; this.portrait.setApp(app); }
    const left = h('div', { class: 'paper-doll' }, deck('Equip', {}, this.doll, outfit), h('div', { class: 'note-s' }, 'Drag garments onto a slot, or double-click to wear them.'));
    // ---- middle: the crafting grid, the pack, the hotbar
    const grid = h('div', { class: 'slots', style: { gridTemplateColumns: 'repeat(2, 48px)' } }, [0, 1, 2, 3].map((i) => ui.slot('g:' + i, inv.grid[i])));
    const match = this.gridMatch();
    const result = h('div', { class: 'slot out' + (match ? ' ready' : ''), title: match ? 'Click to craft (shift: all)' : '' });
    if (match) {
      for (const c of slotContent(g, recipeOut(g, match))) result.appendChild(c);
      result.addEventListener('mousedown', (e) => { g.link.send({ t: 'craft', rid: match.id, src: 'grid', n: e.shiftKey ? 64 : 1 }); });
      result.addEventListener('mouseenter', () => { ui.showTip(recipeOut(g, match), undefined, result); ui.sayIn(result, 'Craft: ' + recipeName(g, match)); });
      result.addEventListener('mouseleave', () => { ui.hideTip(); ui.sayIn(result, null); });
    }
    const craft = h('div', { class: 'craftrow' }, deck('Craft', {}, h('div', { class: 'craft2' }, grid, h('span', { class: 'arrow' }, icon('chev_right')), h('div', { class: 'slots' }, result))),
      h('div', { class: 'note-s' }, h('div', {}, h('b', {}, 'Shift-click'), ' moves a stack at once'), h('div', {}, h('b', {}, 'Right-drag'), ' takes half of it'), h('div', {}, h('b', {}, 'Double-click'), ' wears, reads or uses'), h('div', {}, h('b', {}, 'Drop outside'), ' throws it away')));
    const main = h('div', { class: 'slots', style: { gridTemplateColumns: 'repeat(9, 48px)' } });
    for (let i = 9; i < 36; i++) main.appendChild(ui.slot('i:' + i, inv.slots[i], { ondbl: (it) => this.dbl(it, i) }));
    const hot = h('div', { class: 'slots hotrow', style: { gridTemplateColumns: 'repeat(9, 48px)' } });
    for (let i = 0; i < 9; i++) { const sl = ui.slot('i:' + i, inv.slots[i], { cls: 'hot', ondbl: (it) => this.dbl(it, i) }); sl.appendChild(h('span', { class: 'key' }, i + 1)); hot.appendChild(sl); }
    const mid = h('div', { class: 'col', style: { gap: '9px' } }, craft,
      deck('Pack', { msg: 'What you carry', extra: [h('span', { class: 'price' }, fmtMoney(inv.wallet || 0)), h('button', { class: 'btn tiny', onclick: () => g.link.send({ t: 'inv', op: 'sort' }) }, icon('sort'), 'Sort')] }, main, hot));
    // ---- right: tabs - or, in creative mode (F4), the palette of things to take
    let right;
    if (g.creative) {
      const tb = h('div', {});
      this.creativeTab(tb, st);
      right = h('div', { class: 'invside' }, h('div', { class: 'tabs' }, h('div', { class: 'tab active' }, icon('creative'), 'Creative')), tb);
    } else {
      const tabs = h('div', { class: 'tabs' }, [['recipes', 'Recipes', 'recipes'], ['skills', 'Skills', 'medal'], ['body', 'Body', 'figure']].map(([k, l, ic]) =>
        h('div', { class: 'tab' + (this.tab === k ? ' active' : ''), onclick: () => { this.tab = k; this.render(); } }, icon(ic), l)));
      const tb = h('div', { class: 'scroll invtab' });
      if (this.tab === 'recipes') this.recipesTab(tb);
      else if (this.tab === 'skills') this.skillsTab(tb);
      else this.bodyTab(tb);
      right = h('div', { class: 'invside' }, tabs, tb);
    }
    b.appendChild(h('div', { class: 'invwrap' }, left, mid, right));
    if (this.cgrid) this.cgrid.scrollTop = st;   // (the grid was detached while it was rebuilt: the scroll lands now)
  }
  // creative mode: everything you might want to build with or use, by group, searchable; click takes a stack, right-click
  // takes one (into the hotbar first, then the pack)
  creativeTab(el, keep) {
    const g = this.game;
    const groups = creativeGroups(g);
    this.cgroup = this.cgroup || groups[0][0];
    this.cfilter = this.cfilter || '';
    const search = h('input', { type: 'text', placeholder: 'Search everything...', value: this.cfilter, style: { width: '100%', marginBottom: '6px' } });
    search.addEventListener('keydown', (e) => e.stopPropagation());
    const chips = h('div', { class: 'cgroups' });
    // the grid element is kept across re-renders (this.cgrid) so a re-render from an inventory change keeps its scroll
    if (!this.cgrid) this.cgrid = h('div', { class: 'scroll creative-grid', style: { height: '296px', display: 'grid', gridTemplateColumns: 'repeat(6, minmax(0, 1fr))', gap: '2px', alignContent: 'start' } });
    const grid = this.cgrid;
    // whose furniture: a people and a class of house (each piece is made in every people's and every class's own way)
    const K = g.reg.kit || { style_labels: [], classes: [] };
    if (this.kpeople === undefined) { this.kpeople = 0; this.kclass = 2; this.klook = {}; }
    const sel = (opts, val, on) => { const s = h('select', { style: { flex: '1', minWidth: '0' } }, opts.map(([v, l]) => h('option', { value: v }, l))); s.value = String(val); s.addEventListener('change', () => { on(+s.value); fill(); }); s.addEventListener('keydown', (e) => e.stopPropagation()); return s; };
    const pick = h('div', { style: { display: 'none', gap: '4px', marginBottom: '6px' } }, sel([[-1, 'Plain'], ...K.style_labels.map((l, i) => [i, l])], this.kpeople, (v) => { this.kpeople = v; }), sel(K.classes.map((l, i) => [i, l]), this.kclass, (v) => { this.kclass = v; }));
    const fill = () => {
      const st = grid.scrollTop || keep || 0;
      clear(grid);
      const f = this.cfilter.trim().toLowerCase();
      const list = f ? groups.flatMap(([, items]) => items).filter((k) => itemName(g, { k }).toLowerCase().includes(f))
        : (groups.find(([n]) => n === this.cgroup) || groups[0])[1];
      const kitted = (k) => { const d = g.reg.items[k], b = d && d.block ? g.reg.blocks[d.block] : null; return b && b.shape === 'kit' ? b : null; };
      pick.style.display = list.some((k) => { const b = kitted(k); return b && b.vt === 'style'; }) ? 'flex' : 'none';
      for (const k of list.slice(0, 400)) {
        const d = g.reg.items[k], bl = kitted(k);
        if (bl) {                                       // a furnishing: in the look chosen above, or one of its own looks turned through with the arrows
          const looks = kitLooks(g.reg, bl), cur = () => (bl.vt === 'style' ? (this.kpeople < 0 ? 0 : 1 + this.kpeople * g.reg.kit.classes.length + this.kclass) : (this.klook[k] || 0)), it = () => { const v = cur(); return { k, n: 1, v, name: v ? kitLabel(g.reg, bl, v) : bl.vt === 'style' ? undefined : kitLabel(g.reg, bl, 0) }; };
          const pic = h('div', { class: 'cpic' }), draw = () => { clear(pic); pic.appendChild(iconBox(g, it(), 44)); };
          const tile = h('div', { class: 'slot' }, pic); draw();
          const tip = () => g.ui.showTip(it(), h('div', { class: 'tt-line muted' }, 'Click: a stack • Right-click: one' + (bl.vt !== 'style' && looks > 1 ? ` • Arrows: ${looks} looks` : '')), tile);
          if (bl.vt !== 'style' && looks > 1) for (const [ic, s, dir] of [['chev_left', 'left', -1], ['chev_right', 'right', 1]]) {
            const a = h('div', { class: 'clook ' + s }, icon(ic));
            a.addEventListener('mousedown', (e) => { e.preventDefault(); e.stopPropagation(); this.klook[k] = ((this.klook[k] || 0) + dir * (e.shiftKey ? 8 : 1) + looks * 8) % looks; draw(); tip(); }); tile.appendChild(a);
          }
          tile.addEventListener('mousedown', (e) => { e.preventDefault(); g.link.send({ t: 'creative_give', k, n: e.button === 2 ? 1 : (d && d.stack) || 1, v: cur() }); g.audio && g.audio.pickup && g.audio.pickup(); });
          tile.addEventListener('mouseenter', tip); tile.addEventListener('mouseleave', () => g.ui.hideTip()); grid.appendChild(tile); continue;
        }
        const tile = h('div', { class: 'slot' }, h('div', { class: 'cpic' }, iconBox(g, { k, n: 1 }, 44)));
        tile.addEventListener('mousedown', (e) => {
          e.preventDefault();
          const n = e.button === 2 ? 1 : (d && d.stack) || 1;
          g.link.send({ t: 'creative_give', k, n });
          g.audio && g.audio.pickup && g.audio.pickup();
        });
        tile.addEventListener('mouseenter', () => g.ui.showTip({ k, n: 1 }, h('div', { class: 'tt-line muted' }, 'Click: a stack • Right-click: one'), tile));
        tile.addEventListener('mouseleave', () => g.ui.hideTip());
        grid.appendChild(tile);
      }
      if (!list.length) grid.appendChild(h('div', { class: 'muted', style: { gridColumn: '1 / -1' } }, 'Nothing by that name.'));
      for (const c of chips.children) c.classList.toggle('on', !f && c.dataset.g === this.cgroup);
      grid.scrollTop = st;
    };
    for (const [name] of groups) {
      const b = h('button', { class: 'btn tiny', onclick: () => { this.cgroup = name; this.cfilter = ''; search.value = ''; fill(); } }, icon(GROUP_ICON[name] || 'crate'), name);
      b.dataset.g = name;
      chips.appendChild(b);
    }
    search.addEventListener('input', () => { this.cfilter = search.value; fill(); });
    el.appendChild(search);
    el.appendChild(chips);
    el.appendChild(pick);
    el.appendChild(grid);
    el.appendChild(h('div', { class: 'note-s', style: { marginTop: '5px' } }, 'Creative mode: take anything. Click for a stack, right-click for one.'));
    fill();
  }
  dbl(it, i) {
    const g = this.game;
    if (it.k.startsWith('cloth:')) g.link.send({ t: 'inv', op: 'xfer', a: 'i:' + i, b: 'o:' + it.slot });
    else if (it.text || ['book', 'note', 'letter', 'newspaper', 'map_scroll'].includes(it.k)) {
      if (it.k === 'map_scroll') g.openMap(); else g.panels.read(itemName(g, it), it.text || '(blank pages)', i, it);
    } else if (['book_blank', 'paper', 'parchment'].includes(it.k)) g.panels.write(i, it);
  }
  gridMatch() {
    const g = this.game, grid = g.inv.grid || [];
    const c = counts(grid);
    const kinds = Object.keys(c);
    if (!kinds.length) return null;
    for (const r of g.reg.recipes) {
      if (r.station) continue;
      const need = Object.keys(r.in);
      if (need.length !== kinds.filter((k) => !r.tools.includes(k)).length) continue;
      if (!need.every((k) => (c[k] || 0) >= r.in[k])) continue;
      if (!kinds.every((k) => k in r.in || r.tools.includes(k))) continue;
      return r;
    }
    return null;
  }
  recipesTab(el) {
    const g = this.game;
    const c = counts([...(g.inv.slots || []), ...(g.inv.grid || [])]);
    const search = h('input', { type: 'text', placeholder: 'Search hand recipes...', value: this.filter, style: { width: '100%', marginBottom: '6px' } });
    search.addEventListener('input', () => { this.filter = search.value; const list = el.querySelector('.reclist'); list.replaceWith(this.recipeList(c)); });
    el.appendChild(search);
    el.appendChild(this.recipeList(c));
  }
  recipeList(c) {
    const g = this.game;
    const list = h('div', { class: 'reclist' });
    const recs = g.reg.recipes.filter((r) => !r.station && recipeName(g, r).toLowerCase().includes(this.filter.toLowerCase()));
    recs.sort((a, b) => (canMake(b, c) - canMake(a, c)) || recipeName(g, a).localeCompare(recipeName(g, b)));
    for (const r of recs.slice(0, 80)) {
      const ok = canMake(r, c);
      list.appendChild(h('div', { class: 'rec' + (ok ? '' : ' no'), title: ok ? 'Click to craft from your pack (shift: as many as possible)' : '',
        onmousedown: (e) => { if (ok) g.link.send({ t: 'craft', rid: r.id, src: 'inv', n: e.shiftKey ? 64 : 1 }); } },
        iconBox(g, recipeOut(g, r)), h('div', { class: 'nm' }, recipeName(g, r),
          h('div', { class: 'ins' }, ingredientList(g, r, c)))));
    }
    return list;
  }
  skillsTab(el) {
    const sk = this.game.skills || {};
    for (const k of this.game.reg.skills) {
      const v = sk[k] || 0;
      el.appendChild(meter(skillIcon(k), titleCase(k), v, MINT));
    }
  }
  bodyTab(el) {
    const v = this.game.vitals;
    const hud = this.game.hud || {};
    el.appendChild(kv(
      'Heart rate', (hud.hr || '?') + ' bpm', 'SpO₂', (hud.spo2 || '?') + '%', 'Temperature', (hud.temp || 37).toFixed(1) + ' °C',
      'Blood', Math.round((hud.blood ?? 1) * 100) + '%', 'Bleeding', (hud.bleed || 0).toFixed(2), 'Shock', String(hud.shock ?? 0),
      'Alcohol', (hud.bac || 0).toFixed(3), 'Nausea', Math.round((hud.nausea || 0) * 100) + '%', 'Consciousness', Math.round((hud.conscious ?? 1) * 100) + '%'));
    el.appendChild(h('h3', {}, 'Wounds'));
    const wounds = v && v.wounds ? Object.entries(v.wounds) : [];
    if (!wounds.length) el.appendChild(strip('good', 'heal', 'No injuries.'));
    for (const [part, w] of wounds) el.appendChild(h('div', { class: 'li' }, icon(w.bleed > 0 ? 'bleeding' : w.frac ? 'pain' : 'heal'), h('span', { class: 'grow' }, titleCase(part)), h('span', { class: 'muted' },
      `${Math.round(w.hp)}/${w.max}` + (w.bleed > 0 ? ' bleeding' : '') + (w.frac ? ' fracture' : '') + (w.dressed ? ' (dressed)' : '') + (w.infect > 0.1 ? ' infected' : ''))));
    el.appendChild(h('div', { class: 'note-s', style: { marginTop: '8px' } }, 'Use bandages, tourniquets and splints from the hotbar to treat wounds.'));
  }
  refresh() { this.render(); }
}

function canMake(r, c) {
  for (const k in r.in) if ((c[k] || 0) < r.in[k]) return 0;
  for (const k of r.tools || []) if (!c[k]) return 0;
  return 1;
}

function ingredientList(game, r, c) {
  const out = [];
  for (const k in r.in) {
    const have = c[k] || 0;
    const nm = k.startsWith('cloth:') ? k : (game.reg.items[k]?.name || k);
    out.push(h('span', { class: have >= r.in[k] ? '' : 'miss' }, `${r.in[k]} ${nm}`), ', ');
  }
  for (const k of r.tools || []) out.push(h('span', { class: c[k] ? '' : 'miss' }, `[${game.reg.items[k]?.name || k}]`), ', ');
  if (out.length) out.pop();
  return out;
}

// =========================================================================== containers
export class ContainerWindow {
  constructor(game, msg) { this.game = game; this.kind = 'container'; this.msg = msg; this.el = panel(msg.title || 'Container', { icon: 'container' }); this.render(); }
  refresh(msg) { if (msg) this.msg = msg; this.render(); }
  dispose() { this.game.link.send({ t: 'close' }); }
  render() {
    const g = this.game, ui = g.ui, m = this.msg;
    const b = clear(this.el.body);
    if (m.owner && !m.own) b.appendChild(m.allowed ? strip('good', 'check', `Belongs to ${m.owner}. They would not mind.`) : strip('bad', 'warn', `Belongs to ${m.owner}. Taking things is theft if anyone sees you.`));
    const cs = h('div', { class: 'slots', style: { gridTemplateColumns: 'repeat(9, 48px)' } });
    m.inv.forEach((it, i) => cs.appendChild(ui.slot('c:' + i, it)));
    b.appendChild(deck(m.title || 'Container', { msg: 'Shift-click moves a stack across' }, cs));
    const main = h('div', { class: 'slots', style: { gridTemplateColumns: 'repeat(9, 48px)' } }), hot = h('div', { class: 'slots hotrow', style: { gridTemplateColumns: 'repeat(9, 48px)' } });
    for (let i = 9; i < 36; i++) main.appendChild(ui.slot('i:' + i, g.inv.slots[i]));
    for (let i = 0; i < 9; i++) { const sl = ui.slot('i:' + i, g.inv.slots[i], { cls: 'hot' }); sl.appendChild(h('span', { class: 'key' }, i + 1)); hot.appendChild(sl); }
    b.appendChild(deck('Pack', { cls: 'under', extra: h('span', { class: 'price right' }, fmtMoney(g.inv.wallet || 0)) }, main, hot));
  }
}

// =========================================================================== stations
export class StationWindow {
  constructor(game, msg) {
    this.game = game; this.kind = 'station'; this.msg = msg; this.qty = 1; this.busy = null; this.filter = '';
    this.el = panel(msg.label, { style: { width: '800px' }, icon: 'station' });
    this.render();
  }
  refresh(msg) { if (msg) this.msg = msg; this.render(); }
  dispose() { if (this.busy) clearInterval(this.busy.iv); this.game.link.send({ t: 'close' }); }
  render() {
    const g = this.game, m = this.msg;
    const b = clear(this.el.body);
    const c = counts(g.inv.slots);
    const head = h('div', { class: 'headline' }, h('b', {}, 'TIER ' + m.tier),
      h('span', { class: 'grow' }, m.owner ? 'Owner: ' + m.owner : 'Public station'),
      m.fee > 0 ? h('span', { class: 'price' }, 'Fee per craft: ' + fmtMoney(m.fee)) : null);
    b.appendChild(head);
    // special services offered at some desks
    const extra = h('div', { class: 'row', style: { flexWrap: 'wrap', marginBottom: '8px' } });
    if (m.store) extra.appendChild(h('button', { class: 'btn primary', onclick: () => g.link.send({ t: 'shop_open', key: m.store }) }, icon('shop'), 'Shop here'));
    if (m.station === 'realtor_desk') extra.appendChild(h('button', { class: 'btn primary', onclick: () => g.link.send({ t: 'realty' }) }, icon('realty'), 'Buy a home'));
    if (['exchange_terminal', 'teller_counter', 'ceo_desk'].includes(m.station)) extra.appendChild(h('button', { class: 'btn primary', onclick: () => g.link.send({ t: 'market_open' }) }, icon('market'), 'Stock exchange & investing'));
    if (m.station === 'guard_post') extra.appendChild(h('button', { class: 'btn', onclick: () => g.link.send({ t: 'pay_fine' }) }, icon('scales'), 'Pay fines'));
    if (m.station === 'noble_desk') extra.appendChild(h('button', { class: 'btn', onclick: () => g.openJournal('news') }, icon('crest'), 'Barony affairs'));
    if (extra.children.length) b.appendChild(extra);
    const search = h('input', { type: 'text', placeholder: 'Search recipes...', value: this.filter, style: { flex: '1' } });
    search.addEventListener('input', () => { this.filter = search.value; this.render(); const s = this.el.querySelector('input'); s.focus(); s.setSelectionRange(s.value.length, s.value.length); });
    const qty = h('input', { type: 'number', min: 1, max: 64, value: this.qty, style: { width: '64px' } });
    qty.addEventListener('change', () => { this.qty = Math.max(1, Math.min(64, +qty.value || 1)); });
    b.appendChild(h('div', { class: 'row', style: { marginBottom: '6px' } }, search, h('label', {}, 'Quantity'), qty));
    const list = h('div', { class: 'reclist scroll', style: { maxHeight: '44vh' } });
    const recs = g.reg.recipes.filter((r) => r.station === m.station && recipeName(g, r).toLowerCase().includes(this.filter.toLowerCase()));
    recs.sort((a, bb) => a.tier - bb.tier || canMake(bb, c) - canMake(a, c));
    for (const r of recs) {
      const locked = r.tier > m.tier;
      const ok = !locked && canMake(r, c);
      const btn = h('button', { class: 'btn small' + (ok ? ' primary' : ''), disabled: !ok || !!this.busy }, icon(locked ? 'lock' : 'craft'), locked ? 'Tier ' + r.tier : 'Craft');
      btn.addEventListener('click', () => this.craft(r));
      list.appendChild(h('div', { class: 'rec' + (ok ? '' : ' no') }, iconBox(g, recipeOut(g, r)),
        h('div', { class: 'nm' }, recipeName(g, r), h('div', { class: 'ins' }, ingredientList(g, r, c), h('span', { class: 'by' }, icon('clock'), r.time + ' s', icon(skillIcon(r.skill)), titleCase(r.skill)))), btn));
    }
    if (!recs.length) list.appendChild(h('div', { class: 'empty' }, this.filter ? 'No recipe by that name.' : 'This station has no recipes.'));
    b.appendChild(list);
    this.prog = h('div', { class: 'progress', style: { marginTop: '8px' } }, h('div'));
    b.appendChild(this.prog);
    if (m.upgrade && m.upgrade.need) {
      const need = m.upgrade.need;
      const have = Object.entries(need).every(([k, n]) => (c[k] || 0) >= n);
      b.appendChild(h('div', { class: 'headline', style: { marginTop: '8px', marginBottom: '0' } }, h('b', {}, 'UPGRADE TO TIER ' + m.upgrade.tier),
        h('span', { class: 'grow' }, Object.entries(need).map(([k, n]) => `${n} ${g.reg.items[k]?.name || k} (${c[k] || 0})`).join(', ')),
        h('button', { class: 'btn right' + (have ? ' primary' : ''), disabled: !have || !m.own, onclick: () => g.link.send({ t: 'station_upgrade', pos: m.pos }) }, icon('spark'), 'Upgrade')));
    }
  }
  craft(r) {
    if (this.busy) return;
    const total = r.time * this.qty * 0.5;
    const t0 = performance.now();
    const bar = this.prog.firstChild;
    this.busy = { iv: setInterval(() => {
      const f = (performance.now() - t0) / 1000 / Math.max(0.3, total);
      bar.style.width = Math.min(100, f * 100) + '%';
      if (f >= 1) {
        clearInterval(this.busy.iv);
        this.busy = null;
        bar.style.width = '0%';
        this.game.link.send({ t: 'craft', rid: r.id, pos: this.msg.pos, n: this.qty });
        this.game.audio && this.game.audio.craft();
      }
    }, 50) };
    this.render();
  }
}

// =========================================================================== shop
export class ShopWindow {
  constructor(game, view) { this.game = game; this.kind = 'shop'; this.view = view; this.el = panel(view ? view.name : 'Shop', { style: { width: '1020px' }, icon: 'shop' }); this.render(); }
  refresh(m) { if (m && m.view) this.view = m.view; if (m && m.msg) this.flash = m.msg; this.render(); }
  render() {
    const g = this.game, v = this.view;
    const b = clear(this.el.body);
    if (!v) { b.appendChild(h('div', { class: 'empty' }, 'This shop is closed.')); return; }
    this.el.setTitle(v.name);
    b.appendChild(h('div', { class: 'headline' }, h('b', {}, titleCase(v.type)), h('span', {}, 'Standing: ' + v.standing),
      h('span', { class: 'grow' }, 'Town closeness: ' + v.intimacy), h('span', {}, 'Till ' + fmtMoney(v.cash)), h('span', { class: 'price' }, icon('purse'), 'Your purse ' + fmtMoney(g.inv.wallet || 0))));
    if (this.flash) b.appendChild(strip('warn', 'chat', this.flash));
    if (v.closed) b.appendChild(strip('warn', 'clock', `Closed. They open ${v.closed}. (${v.hours})`));
    else if (v.refuse) b.appendChild(strip('bad', 'brand', 'The shopkeeper refuses to deal with you.'));
    const buy = h('div', { class: 'list scroll', style: { maxHeight: '50vh' } });
    for (const row of v.items) {
      const it = row.item;
      buy.appendChild(h('div', { class: 'li', onmouseenter: (ev) => g.ui.showTip(it, undefined, ev.currentTarget), onmouseleave: () => g.ui.hideTip() }, iconBox(g, it),
        h('span', { class: 'grow' }, itemName(g, it) + (it.n > 1 ? ' ×' + it.n : '') + (it.q > 1 ? ' (Q' + it.q + ')' : '')), h('span', { class: 'price' }, fmtMoney(row.price)),
        h('button', { class: 'btn small primary', disabled: v.refuse, onclick: () => g.link.send({ t: 'shop_buy', key: v.key, i: row.i, n: 1 }) }, icon('coin'), 'Buy'),
        it.n > 1 ? h('button', { class: 'btn small', disabled: v.refuse, onclick: () => g.link.send({ t: 'shop_buy', key: v.key, i: row.i, n: it.n }) }, icon('crate'), 'All') : null));
    }
    if (!v.items.length) buy.appendChild(h('div', { class: 'empty' }, 'Sold out — come back after the next delivery.'));
    const sell = h('div', { class: 'list scroll', style: { maxHeight: '50vh' } });
    const acc = v.accepts || [];
    (g.inv.slots || []).forEach((it, i) => {
      if (!it) return;
      const d = g.reg.items[it.k];
      const cat = it.k.startsWith('cloth:') ? 'cloth' : d ? d.cat : '';
      const ok = acc.includes('*') || acc.includes(cat);
      const o = v.offers && v.offers[i];
      const val = o && o[0] === it.k ? o[1] : it.k.startsWith('cloth:') ? 0 : (d ? d.value : 0) * v.sell_rate;
      sell.appendChild(h('div', { class: 'li' + (ok ? '' : ' no'), onmouseenter: (ev) => g.ui.showTip(it, undefined, ev.currentTarget), onmouseleave: () => g.ui.hideTip() }, iconBox(g, it),
        h('span', { class: 'grow' }, itemName(g, it) + (it.n > 1 ? ' ×' + it.n : '')), val ? h('span', { class: 'price' }, (o ? '' : '~') + fmtMoney(val)) : null,
        h('button', { class: 'btn small', disabled: !ok || v.refuse, onclick: () => g.link.send({ t: 'shop_sell', key: v.key, slot: i, n: 1 }) }, icon('wallet'), 'Sell'),
        it.n > 1 ? h('button', { class: 'btn small', disabled: !ok || v.refuse, onclick: () => g.link.send({ t: 'shop_sell', key: v.key, slot: i, n: it.n }) }, icon('crate'), 'All') : null));
    });
    b.appendChild(h('div', { class: 'two' }, h('div', {}, h('h3', {}, 'For sale'), buy), h('div', {}, h('h3', {}, 'What you can sell'), sell, h('div', { class: 'note-s', style: { marginTop: '5px' } }, 'Garments you sell lose a level of quality.'))));
  }
}

// =========================================================================== stock market
export class MarketWindow {
  constructor(game, view) { this.game = game; this.kind = 'market'; this.view = view; this.sel = null; this.el = panel('Exchange', { style: { width: '1060px' }, icon: 'market' }); this.render(); }
  refresh(m) { if (m && m.view) this.view = m.view; if (m && m.msg) this.flash = m.msg; this.render(); }
  render() {
    const g = this.game, v = this.view || {};
    const b = clear(this.el.body);
    const comps = (v.companies || []).map((c) => {
      const hist = c.hist || [];
      const ref = hist.length > 8 ? hist[Math.max(0, hist.length - 9)] : hist[0];
      return Object.assign({}, c, { change: ref ? (c.price - ref) / ref : 0 });
    });
    const pf = {};
    for (const p of v.portfolio || []) pf[p.t] = p.shares;
    b.appendChild(h('div', { class: 'headline' }, h('span', { class: 'price' }, icon('purse'), 'Cash ' + fmtMoney(v.wallet ?? g.inv.wallet ?? 0)),
      h('span', { class: 'grow' }, 'Portfolio value ' + fmtMoney(v.value || 0)),
      h('span', { class: v.sentiment >= 0 ? 'up' : 'down' }, icon(v.sentiment >= 0 ? 'chev_up' : 'chev_down'), 'Sentiment ' + ((v.sentiment || 0) * 100).toFixed(0))));
    if (this.flash) b.appendChild(strip('warn', 'info', this.flash));
    const tbl = h('table', { class: 'grid' }, h('tr', {}, ['Ticker', 'Company', 'Sector', 'Town', 'Price', 'Change', 'Owned', 'Trend', ''].map((x) => h('th', {}, x))));
    for (const c of comps) {
      const ch = c.change;
      const spark = h('canvas', { width: 180, height: 44, style: { width: '90px', height: '22px', display: 'block' } });
      drawSpark(spark, c.hist || []);
      tbl.appendChild(h('tr', { class: this.sel === c.t ? 'sel' : null, style: { cursor: 'pointer' }, onclick: () => { this.sel = c.t; this.render(); } },
        h('td', { class: 'price' }, c.t), h('td', {}, c.name), h('td', { class: 'muted' }, c.sector), h('td', { class: 'muted' }, c.town || ''),
        h('td', {}, fmtMoney(c.price)), h('td', { class: ch >= 0 ? 'up' : 'down' }, (ch >= 0 ? '+' : '') + (ch * 100).toFixed(1) + '%'),
        h('td', {}, pf[c.t] || ''), h('td', {}, spark),
        h('td', {}, h('button', { class: 'btn small primary', onclick: (e) => { e.stopPropagation(); g.link.send({ t: 'stock_buy', tick: c.t, n: 1 }); } }, icon('coin'), 'Buy'),
          h('button', { class: 'btn small', disabled: !pf[c.t], onclick: (e) => { e.stopPropagation(); g.link.send({ t: 'stock_sell', tick: c.t, n: 1 }); } }, icon('wallet'), 'Sell'))));
    }
    b.appendChild(h('div', { class: 'scroll', style: { maxHeight: '44vh' } }, tbl));
    const c = comps.find((x) => x.t === this.sel);
    if (c) {
      const big = h('canvas', { class: 'chart', width: 1920, height: 300 });
      drawSpark(big, c.hist || [], true);
      const qty = h('input', { type: 'number', value: 10, min: 1, style: { width: '80px' } });
      qty.addEventListener('keydown', (e) => e.stopPropagation());
      b.appendChild(h('div', { style: { marginTop: '10px' } }, h('h3', {}, `${c.name} (${c.t}) — ${c.sector}`),
        h('div', { class: 'note-s' }, `Earnings ${fmtMoney(c.earn || 0)} • dividend ${((c.div || 0) * 100).toFixed(1)}%` + (c.town ? ' • based in ' + c.town : '')),
        big, h('div', { class: 'row' }, h('label', {}, 'Shares'), qty,
          h('button', { class: 'btn primary', onclick: () => g.link.send({ t: 'stock_buy', tick: c.t, n: +qty.value || 1 }) }, icon('stock'), 'Invest'),
          h('button', { class: 'btn', onclick: () => g.link.send({ t: 'stock_sell', tick: c.t, n: +qty.value || 1 }) }, icon('wallet'), 'Sell'))));
    }
    if (v.events && v.events.length) b.appendChild(h('div', { style: { marginTop: '8px' } }, h('h3', {}, 'Market wire'), v.events.slice(-6).reverse().map((n) => h('div', { class: 'li' }, icon('news'), h('span', { class: 'grow' }, n.text || String(n))))));
    if (v.predictor) b.appendChild(h('div', { class: 'note-s', style: { marginTop: '6px' } }, 'Analyst network: ' + JSON.stringify(v.predictor).slice(0, 160)));
  }
}

// a price's history: a lit line on black, the ground under it shaded; axes: ruled, its highest and lowest written in
function drawSpark(c, hist, axes) {
  const g = c.getContext('2d');
  const W = c.width, H = c.height;
  g.clearRect(0, 0, W, H);
  if (!hist || hist.length < 2) return;
  const mn = Math.min(...hist), mx = Math.max(...hist);
  const up = hist[hist.length - 1] >= hist[0], col = up ? '#01febd' : '#ff3a5a', pad = axes ? 26 : 5;
  const X = (i) => i / (hist.length - 1) * (W - 6) + 3, Y = (v) => H - pad - (v - mn) / Math.max(1e-6, mx - mn) * (H - 2 * pad);
  if (axes) {
    g.strokeStyle = '#0a3d30'; g.lineWidth = 1;
    g.beginPath();
    for (let y = 30; y < H; y += 48) { g.moveTo(0, y + 0.5); g.lineTo(W, y + 0.5); }
    for (let x = 96; x < W; x += 96) { g.moveTo(x + 0.5, 0); g.lineTo(x + 0.5, H); }
    g.stroke();
  }
  const line = () => { g.beginPath(); hist.forEach((v, i) => (i ? g.lineTo(X(i), Y(v)) : g.moveTo(X(i), Y(v)))); };
  line(); g.lineTo(X(hist.length - 1), H); g.lineTo(X(0), H); g.closePath();
  const sh = g.createLinearGradient(0, 0, 0, H);
  sh.addColorStop(0, up ? 'rgba(1,254,189,.34)' : 'rgba(255,58,90,.34)'); sh.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = sh; g.fill();
  line(); g.strokeStyle = col; g.lineWidth = axes ? 4 : 3; g.lineJoin = 'round'; g.shadowColor = col; g.shadowBlur = axes ? 14 : 6; g.stroke(); g.shadowBlur = 0;
  if (axes) { g.fillStyle = '#7dfbd8'; g.font = '22px Electrolize, sans-serif'; g.fillText(mx.toFixed(2), 10, 24); g.fillText(mn.toFixed(2), 10, H - 8); }
}

// =========================================================================== realty
export class RealtyWindow {
  constructor(game, msg) { this.game = game; this.kind = 'realty'; this.msg = msg; this.el = panel('Realtor — ' + msg.town, { style: { width: '1040px' }, icon: 'realty' }); this.render(); }
  refresh(m) { if (m) this.msg = m; this.render(); }
  render() {
    const g = this.game, m = this.msg;
    const b = clear(this.el.body);
    b.appendChild(h('div', { class: 'headline' }, h('span', { class: 'price' }, icon('purse'), 'Purse ' + fmtMoney(m.wallet)), h('span', { class: 'grow' }, m.home ? 'You own a home.' : 'You have no home yet.')));
    if (m.building && m.building.length) {
      b.appendChild(h('h3', {}, 'Under construction for you'));
      for (const p of m.building) b.appendChild(h('div', { class: 'li' }, icon('bricks'), h('span', { class: 'grow' }, titleCase(p.kind) + ' on ' + p.key),
        h('div', { class: 'progress', style: { width: '240px' } }, h('div', { style: { width: Math.round(p.progress / p.total * 100) + '%' } })), h('span', { class: 'muted' }, `${p.progress}/${p.total} blocks`)));
    }
    b.appendChild(h('h3', {}, 'Houses for sale'));
    if (!m.houses.length) b.appendChild(h('div', { class: 'empty' }, 'No vacant houses right now.'));
    for (const hs of m.houses) b.appendChild(h('div', { class: 'li' }, icon('house'), h('span', { class: 'grow' }, h('b', {}, hs.name), h('div', { class: 'muted' }, `${titleCase(hs.kind)}, ${hs.beds} bed${hs.beds === 1 ? '' : 's'}, ${hs.rooms} rooms` + (hs.district ? ', ' + hs.district : '') + ` • beauty ${Math.round(hs.beauty * 100)}`)),
      h('span', { class: 'price' }, fmtMoney(hs.price)),
      hs.mine ? h('span', { class: 'tag good' }, 'Yours') : h('button', { class: 'btn small primary', disabled: m.wallet < hs.price, onclick: () => g.link.send({ t: 'realty_buy', key: hs.key }) }, icon('key'), 'Buy'),
      h('button', { class: 'btn small', onclick: () => g.mapMark(hs.x, hs.z, hs.name) }, icon('map'), 'Map')));
    b.appendChild(h('h3', {}, 'Building land'));
    b.appendChild(h('div', { class: 'note-s', style: { margin: '-2px 0 6px' } }, 'The town’s builders raise a house on it, designed for you.'));
    if (!m.lots || !m.lots.length) b.appendChild(h('div', { class: 'empty' }, 'No land available.'));
    for (const l of m.lots || []) {
      b.appendChild(h('div', { class: 'li wrap' }, icon(l.ruin ? 'ruin' : 'bricks'), h('span', { class: 'grow' }, h('b', {}, `${l.ruin ? 'Ruin to rebuild' : 'Lot'} ${l.w}×${l.d}`), h('div', { class: 'muted' }, (l.district ? 'in the ' + l.district + ' district • ' : '') + 'land ' + fmtMoney(l.price))),
        ['Cottage', 'House', 'Fine house'].map((nm, k) => h('button', { class: 'btn small' + (k === 1 ? ' primary' : ''), disabled: m.wallet < l.price + l.build[k],
          title: 'Total ' + fmtMoney(l.price + l.build[k]), onclick: () => g.link.send({ t: 'commission', key: l.key, tier: k + 1 }) }, icon('house'), `${nm} ${fmtMoney(l.build[k])}`)),
        h('button', { class: 'btn small', onclick: () => g.mapMark(l.x, l.z, 'Lot') }, icon('map'), 'Map')));
    }
  }
}

// =========================================================================== party & reputation
export class PartyWindow {
  constructor(game, msg) { this.game = game; this.kind = 'party'; this.msg = msg; this.el = panel('Party & Reputation', { style: { width: '900px' }, icon: 'party' }); this.render(); }
  refresh(m) { if (m) this.msg = m; this.render(); }
  render() {
    const g = this.game, m = this.msg;
    const b = clear(this.el.body);
    b.appendChild(h('h3', {}, 'Companions'));
    if (!m.members.length) b.appendChild(h('div', { class: 'empty' }, 'Nobody travels with you. Ask someone to follow you.'));
    for (const p of m.members) b.appendChild(h('div', { class: 'li' }, icon('live'),
      h('span', { class: 'grow' }, h('b', {}, p.name), h('div', { class: 'muted' }, [titleCase(p.prof || ''), p.age ? Math.floor(p.age) + (Math.floor(p.age) === 1 ? ' year old' : ' years old') : '', p.act || ''].filter(Boolean).join(' • '))),
      p.rel ? h('span', { class: 'rels' }, h('span', { title: 'Liking' }, icon('hearts'), Math.round(p.rel.like * 100)), h('span', { title: 'Trust' }, icon('wellbeing'), Math.round(p.rel.trust * 100))) : null,
      p.hp !== null ? h('div', { class: 'progress hp', title: 'Health ' + Math.round(p.hp * 100) + '%', style: { width: '110px' } }, h('div', { style: { width: Math.round(p.hp * 100) + '%' } })) : null,
      h('button', { class: 'btn small', onclick: () => g.link.send({ t: 'party_cmd', id: p.id, cmd: p.wait ? 'follow' : 'wait' }) }, icon(p.wait ? 'follow' : 'pause'), p.wait ? 'Follow me' : 'Wait here'),
      h('button', { class: 'btn small danger', onclick: () => g.link.send({ t: 'party_cmd', id: p.id, cmd: 'dismiss' }) }, icon('leave'), 'Dismiss')));
    b.appendChild(h('h3', {}, 'Animals'));
    if (!m.pets.length) b.appendChild(h('div', { class: 'empty' }, 'No animals. Feed one with animal feed to tame it.'));
    for (const p of m.pets) b.appendChild(h('div', { class: 'li' }, icon('paw'), h('span', { class: 'grow' }, h('b', {}, p.name), h('div', { class: 'muted' }, titleCase(p.species))), h('span', { class: 'muted' }, p.dist + ' m'),
      h('button', { class: 'btn small', onclick: () => g.link.send({ t: 'party_cmd', id: p.id, cmd: p.stay ? 'follow' : 'wait' }) }, icon(p.stay ? 'follow' : 'pause'), p.stay ? 'Follow' : 'Stay'),
      h('button', { class: 'btn small danger', onclick: () => g.link.send({ t: 'party_cmd', id: p.id, cmd: 'release' }) }, icon('leave'), 'Release')));
    b.appendChild(h('h3', {}, 'What people call you'));
    const tags = Object.entries(m.tags || {}).sort((a, c) => c[1] - a[1]), BAD = ['thief', 'murderer', 'thug', 'enemy', 'traitor'];
    b.appendChild(tags.length ? h('div', {}, tags.map(([k, v]) => h('span', { class: 'tag' + (BAD.includes(k) ? ' bad' : '') }, icon(BAD.includes(k) ? 'brand' : 'laurel'), `${titleCase(k)} ${Math.round(v * 100)}`))) : h('div', { class: 'empty' }, 'Nobody has a word for you yet.'));
    b.appendChild(h('h3', {}, 'Standing with towns and realms'));
    const tbl = h('table', { class: 'grid' }, h('tr', {}, ['Place', 'Score', 'Standing', 'Known as'].map((x) => h('th', {}, x))));
    for (const r of m.rep || []) tbl.appendChild(h('tr', {}, h('td', {}, r.name), h('td', { class: r.score >= 0 ? 'up' : 'down' }, r.score), h('td', {}, titleCase(r.standing)),
      h('td', { class: 'muted' }, Object.keys(r.tags).map(titleCase).join(', '))));
    b.appendChild(tbl);
  }
}

// =========================================================================== journal
export class JournalWindow {
  constructor(game, tab) { this.game = game; this.kind = 'journal'; this.tab = tab || 'news'; this.el = panel('Journal', { cls: 'journalwin', icon: 'journal' }); this.render(); }
  refresh() { this.render(); }
  async render() {
    const g = this.game;
    const b = clear(this.el.body);
    b.appendChild(h('div', { class: 'tabs' }, [['news', 'News & events', 'news'], ['town', 'This town', 'town'], ['lore', 'Chronicle', 'scroll'], ['legends', 'Lore', 'book'], ['log', 'Your log', 'quill'], ['help', 'How to play', 'help']].map(([k, l, ic]) =>
      h('div', { class: 'tab' + (this.tab === k ? ' active' : ''), onclick: () => { this.tab = k; this.render(); } }, icon(ic), l))));
    const body = h('div', { class: 'scroll jbody' });
    b.appendChild(body);
    if (this.tab === 'news') {
      try {
        const r = await apiGet('news');
        for (const ev of r.active || []) body.appendChild(h('div', { class: 'file now' }, h('div', { class: 'fi' }, icon(newsIcon(ev.kind))), h('div', { class: 'ft' }, h('b', {}, 'Ongoing'), ev.label || ev.kind), h('div', { class: 'fx' }, 'Now')));
        for (const n of (r.news || []).slice().reverse()) body.appendChild(h('div', { class: 'file' }, h('div', { class: 'fi' }, icon(newsIcon(n.kind))), h('div', { class: 'ft' }, h('b', {}, titleCase(n.kind)), n.text), h('div', { class: 'fx' }, 'Day', h('big', {}, n.day))));
        if (!(r.news || []).length) body.appendChild(h('div', { class: 'empty' }, 'Nothing noteworthy yet.'));
      } catch (e) { body.appendChild(h('div', { class: 'empty' }, 'No news.')); }
    } else if (this.tab === 'town') {
      const t = g.currentTown;
      if (!t) { body.appendChild(h('div', { class: 'empty' }, 'You are not in a town.')); return; }
      try {
        const r = await apiGet('town?id=' + encodeURIComponent(t.id));
        const tw = r.town || {}, st = r.state || {};
        body.appendChild(h('h3', {}, tw.name || t.name));
        body.appendChild(kv( 'Type', titleCase(tw.type), 'Culture', titleCase(tw.culture), 'Founded', tw.founded ?? '', 'Realm', tw.civ ?? '',
          'Development', (st.dev || 0).toFixed(1), 'Level', st.level ?? '', 'Treasury', fmtMoney(st.treasury || 0), 'Happiness', Math.round((st.happiness || 0) * 100) + '%',
          'Homeless', st.homeless ?? 0, 'Your standing', g.standing || 'stranger'));
        if (st.stock) { body.appendChild(h('h3', {}, 'Stockpile')); body.appendChild(h('div', {}, Object.entries(st.stock).map(([k, v]) => h('span', { class: 'tag' }, icon(STOCK_ICON[k] || 'crate'), `${titleCase(k)} ${Math.round(v)}`)))); }
        if (st.projects && st.projects.length) { body.appendChild(h('h3', {}, 'Construction')); for (const p of st.projects) body.appendChild(h('div', { class: 'li' }, icon('bricks'), titleCase(p.kind) + (p.store ? ' (' + titleCase(p.store) + ')' : '') + (p.owner ? ' for ' + (p.owner === 'player' ? 'you' : p.owner) : ''), h('span', { class: 'right muted' }, `${p.progress} blocks laid`))); }
        body.appendChild(h('div', { class: 'row', style: { marginTop: '8px' } }, h('span', { class: 'muted' }, 'Donate the held stack to speed up development:'),
          h('button', { class: 'btn small primary', onclick: () => g.link.send({ t: 'donate', town: t.id, slot: g.inv.hotbar }) }, icon('gift'), 'Donate held item')));
        if (st.history && st.history.length) { body.appendChild(h('h3', {}, 'Recent')); for (const ev of st.history.slice(-12).reverse()) body.appendChild(h('div', { class: 'li' }, icon('clock'), h('span', { class: 'grow' }, ev.text || ''))); }
        if (r.lore && r.lore.length) { body.appendChild(h('h3', {}, 'Chronicle')); body.appendChild(h('div', { class: 'fieldbox' }, r.lore.slice().reverse().map((ev) => h('div', { class: 'chr-line' }, h('span', { class: 'chr-year' }, ev.y || ''), h('span', {}, ev.text || ''))))); }
        const leg = await townLegend(t.id);                    // its founding and its legend (the world's lore: lorebook.js)
        if (leg && body.isConnected) { body.appendChild(h('h3', {}, 'Legends')); body.appendChild(leg); }
      } catch (e) { body.appendChild(h('div', { class: 'muted' }, String(e.message))); }
    } else if (this.tab === 'lore') {
      try { renderLore(body, await apiGet('lore')); } catch (e) { body.appendChild(h('div', { class: 'muted' }, String(e.message))); }
    } else if (this.tab === 'legends') {
      await renderLoreBook(body, this);       // the myths and legends of the peoples, their dealings, towns and the lost age
    } else if (this.tab === 'log') {
      const log = (g.journal || []).slice(-120).reverse();
      for (const n of log) body.appendChild(h('div', { class: 'file' }, h('div', { class: 'fi' }, icon(kindIcon(n.kind))), h('div', { class: 'ft' }, n.text), h('div', { class: 'fx' }, titleCase(n.kind || 'note'), n.t ? h('span', { class: 'when' }, new Date(n.t).toTimeString().slice(0, 5)) : null)));
      if (!log.length) body.appendChild(h('div', { class: 'empty' }, 'Nothing has happened to you yet.'));
    } else {
      const rows = [['Move', 'forward', 'follow'], ['Jump / swim', 'jump', 'chev_up'], ['Sprint', 'sprint', 'fast'], ['Crouch / sneak (stealth)', 'crouch', 'stealth'], ['Interact / talk / open', 'interact', 'chat'],
        ['Use / place', 'use', 'hand'], ['Attack / break', 'attack', 'fist'], ['Inventory & crafting', 'inventory', 'inventory'], ['Inspect NPC', 'inspect_npc', 'inspect'], ['Read thoughts / reload', 'thoughts', 'thoughts'],
        ['Map', 'map', 'map'], ['Party', 'party', 'party'], ['Journal', 'journal', 'journal'], ['Stock market', 'market', 'market'], ['Draw weapon', 'holster', 'weapon'], ['Overseer view', 'admin', 'overseer'], ['Debug overlay', 'debug', 'chip']];
      body.appendChild(h('div', { class: 'helprows' }, rows.map(([l, a, ic]) => h('div', { class: 'helprow' }, icon(ic), h('span', { class: 'hk-k' }, keyHint(g, a) || '-'), h('span', { class: 'grow' }, l)))));
      body.appendChild(h('div', { class: 'fieldbox', style: { marginTop: '6px' } }, 'Everyone in this world lives a full life whether you are near or not. Treat them well and towns open up to you; '
        + 'steal, fight or shame them and word spreads. Sell or donate resources to grow closer to a town. Buy land at a realtor and the town builds you a home.'));
      body.appendChild(h('div', { class: 'fieldbox', style: { marginTop: '4px' } }, 'The monitor at the lower left shows your health, blood and stamina. Its test tube folds the vitals panel away or brings it back, ? opens this page, Map the world map; '
        + 'beside your purse are the three modes: live, the overseer’s view, creative. Every key of it can be pressed while the mouse is free. '
        + 'What happens in the world comes up at the top left (your log in this journal keeps it); what is said near you runs up over the monitor.'));
    }
  }
}
// an icon for each kind of news (sim/director.py post), for what a town keeps in store (sim/background.py), for a job (econ/hire.py)
const NEWS_ICON = { news: 'news', market: 'market', trade: 'trade', ceo: 'coin', settlers: 'settlements', construction: 'bricks', festival: 'music', raid: 'weapon', plague: 'nausea', weather: 'storm', plot: 'stealth',
  discovery: 'compass', diplomacy: 'contract', crime: 'law', hollow: 'hive' };
const newsIcon = (k) => NEWS_ICON[k] || 'news';
const STOCK_ICON = { food: 'bowl', wood: 'axe', stone: 'bricks', ore: 'pick', cloth: 'garment', goods: 'crate', luxury: 'gem', fuel: 'campfire' };
const JOB_ICON = { guard: 'wellbeing', company: 'follow', watch: 'overseer', fetch: 'crate', gather: 'axe', word: 'chat' };

// the world's story as its people tell it: peoples and their stances, trade, the lost age, tales, sites found, great events
const STANCE_COL = { allied: '#01febd', friendly: '#6bf0f9', neutral: '#8c90a1', wary: '#ffb84a', hostile: '#ff7a3c', war: '#ff3a5a' };
function renderLore(body, r) {
  const sec = (title, sub) => { body.appendChild(h('h3', { class: 'lore-h' }, title, sub ? h('span', { class: 'muted lore-sub' }, sub) : null)); };
  body.appendChild(h('div', { class: 'fieldbox lore-intro' }, `As it is told in the year ${r.year}. Of peoples and places no one has found, nothing is written here.`));
  sec('The peoples of the world', `${(r.peoples || []).length} known`);
  for (const c of r.peoples || []) {
    const head = h('div', { class: 'lore-civ-head' }, h('span', { class: 'lore-swatch', style: { background: c.color } }), h('b', {}, c.name),
      h('span', { class: 'muted' }, ` — ${titleCase(c.culture)}${c.government ? ', ' + c.government : ''}${c.founded ? ', since ' + c.founded : ''}`),
      c.fallen ? h('span', { class: 'tag bad' }, icon('skull'), 'fallen') : null);
    const facts = [];
    if (c.capital) facts.push('Seat: ' + c.capital);
    if (c.ruler) facts.push('Ruled by ' + c.ruler + (c.dynasty ? ' of the house of ' + c.dynasty : ''));
    if (c.towns) facts.push(c.towns + ' town' + (c.towns > 1 ? 's' : '') + ' known');
    if (c.values && c.values.length) facts.push('They prize ' + c.values.join(' and '));
    if (c.heirs_of) facts.push('Heirs of ' + c.heirs_of);
    const st = h('div', { class: 'lore-stances' }, (c.stances || []).map(([id, v]) => h('span', { class: 'lore-stance', style: { borderColor: STANCE_COL[v] || '#4a4c55', color: STANCE_COL[v] || '#a9adbc' } },
      `${v} · ${(r.names || {})[id] || id}`)));
    body.appendChild(h('div', { class: 'lore-civ' }, head, h('div', { class: 'muted' }, facts.join(' · ')), (c.stances || []).length ? st : null));
  }
  if ((r.routes || []).length) {
    sec('Roads of trade', `${r.routes.length}`);
    for (const t of r.routes) body.appendChild(h('div', { class: 'li' }, h('span', { class: 'tag' }, t.kind === 'foreign' ? 'between realms' : 'home'),
      h('span', { class: 'grow route-pair' }, t.a, icon('road'), t.b), h('span', { class: 'muted' }, `${(t.ab || []).join(', ')} / ${(t.ba || []).join(', ')}`)));
  }
  if ((r.legends || []).length) {
    sec('Before memory', 'the peoples of the lost age');
    for (const l of r.legends) body.appendChild(h('div', { class: 'lore-legend' }, h('div', {}, h('b', {}, l.name), h('span', { class: 'muted' }, `  ${l.start}–${l.end}`)),
      h('div', { class: 'muted' }, `Remembered for ${l.known_for}. They ended in ${l.fate}${l.how ? ', ' + l.how : ''}.`)));
  }
  if ((r.tales || []).length) {
    sec('Tales told nearby');
    for (const t of r.tales) body.appendChild(h('div', { class: 'li' }, h('span', { class: 'tag' }, icon('town'), t.town), h('span', { class: 'grow' }, t.text)));
  }
  if ((r.sites || []).length) {
    sec('Sites of the lost age found', `${r.sites.length}`);
    for (const s of r.sites) body.appendChild(h('div', { class: 'lore-legend' }, h('b', {}, s.name || titleCase(s.kind)), h('span', { class: 'muted' }, s.by ? '  found by ' + s.by : ''),
      h('div', { class: 'muted' }, s.legend || '')));
  }
  sec('The great events', `${(r.events || []).length}`);
  body.appendChild(h('div', { class: 'fieldbox' }, (r.events || []).slice().reverse().map((e) => h('div', { class: 'chr-line' }, h('span', { class: 'chr-year' }, e.y), h('span', {}, e.text)))));
}

// =========================================================================== NPC conversation
export class NPCMenu {
  constructor(game, msg) {
    this.game = game; this.kind = 'npc'; this.msg = msg; this.id = msg.id;
    this.log = [];
    // everything said before (kept by the server with the person) comes back when the window opens again
    for (const [role, text] of msg.log || []) this.log.push([role === 'you' ? 'p' : role === 'npc' ? 'n' : 's', role === 'you' ? 'You: ' + text : role === 'npc' ? msg.name + ': ' + text : text]);
    if ((msg.log || []).length) this.log.push(['s', '— earlier —']);
    this.el = panel(msg.name, { icon: msg.call ? 'phone' : 'chat', cls: 'talkwin' });
    // they stand there, over the window, and the player's eyes are on their face (player.js _camera) - unless they are at the other end of a telephone
    const there = game.entities.map.get(msg.id); this.seen = !msg.call && !!(there && there.model && there.model.sight); if (this.seen) game.player.focus = msg.id;
    // their picture at the head of the log, live. While they stand before you it is their face - what they do with the rest of
    // them (wave, hug, cry, dance) is there to be seen over the window; at the other end of a line, or out of sight, all of them
    this.pl = msg.parley || game.parley || null;
    this.canvas = h('canvas', { width: 160, height: 230, class: 'npc-live' });
    this.portrait = new Portrait(this.canvas, this.seen ? { mode: 'bust', fov: 24, track: true, screen: true, fps: 20 } : { mode: 'full', fov: 28, screen: true });
    this.app = game.entities.apps.get(msg.id) || null;
    if (this.app) this.portrait.setApp(this.app);
    this.render();
    if (msg.line) this.addLog('n', msg.name + ': ' + msg.line);
    if (msg.thought && game.settings.gameplay.show_thoughts !== false) this.addLog('s', `(${msg.name} is thinking: "${msg.thought}")`);
    this.live = setInterval(() => this._mirror(), 100);
  }
  dispose() { clearInterval(this.live); this.portrait.dispose(); if (this.game.player.focus === this.id) this.game.player.focus = null; }
  // the world holds its breath while this window is open (sentient/ai/parley.py): who has what against you, and how set they are on it
  parley(m) { this.pl = m; this.renderParley(); for (const t of m.news || []) this.addLog('s', '(' + t + ')'); }
  renderParley() {
    const box = this.plBox; if (!box) return; clear(box); const m = this.pl; if (!m || !m.on) return;
    const HOW = { fight: 'coming for you', law: 'here to take you in', fear: 'afraid of you', cross: 'has taken offence' }, bar = (r, wide) => h('div', { class: 'pl-bar' + (wide ? ' wide' : '') }, h('i', { style: { width: Math.round(clamp(r.heat) * 100) + '%', background: r.down ? MINT : r.heat < 0.55 ? AMBER : RED } }));
    box.appendChild(h('div', { class: 'pl-still' }, icon('clock'), 'Everything stands still while you talk.', m.ears ? h('span', { class: 'muted' }, `${m.ears} in earshot`) : null));
    const turn = (id) => () => { this.game.link.send({ t: 'npc_interact', id }); };
    if (m.scene && m.scene.who.length) box.appendChild(h('div', { class: 'pl-scene' }, h('span', { class: 'muted' }, `${this.msg.name.split(' ')[0]} is in the middle of ${m.scene.what}, and not alone:`), m.scene.who.map((q) => h('button', { class: 'btn tiny pl-mate ' + q.how, title: q.hears > 0.1 ? 'Turn to them (the world still waits)' : 'Too far off to hear you', disabled: q.hears > 0.1 ? null : true, onclick: turn(q.id) }, q.name, h('i', {}, { with: 'with them', against: 'against them', beside: 'beside them' }[q.how])))));
    if (m.me) box.appendChild(h('div', { class: 'pl-row me' }, h('b', {}, this.msg.name), h('span', { class: 'muted' }, m.me.down ? 'has made up their mind to let it be' : HOW[m.me.how]), bar(m.me, true)));
    if (m.others && m.others.length) box.appendChild(h('div', { class: 'pl-others' }, m.others.map((r) => h('div', { class: 'pl-row' + (r.hears > 0.08 ? ' turn' : ' deaf'), title: r.hears > 0.08 ? 'Turn to them (the world still waits)' : 'too far off to hear you', onclick: r.hears > 0.08 ? turn(r.id) : null }, h('span', {}, r.name), h('span', { class: 'muted' }, r.down ? 'lets it be' : HOW[r.how]), bar(r)))));
  }
  _mirror() {
    const e = this.game.entities.map.get(this.id);
    const s = e && e.last;
    if (!s) return;
    const g = this.game, M = e.model, eye = g.camera ? g.camera.position : null;
    this.portrait.setState({ anim: s.anim === 'walk' || s.anim === 'run' ? s.anim : s.anim, pose: s.pose, expr: s.expr, em: s.em, cold: s.cold,
      pain: s.pain, held: s.held, sit: s.sit, sleep: s.sleep, dead: s.dead, uncon: s.uncon, crouch: s.crouch, speech: s.speech, speed: e.speed || 0,
      disp: s.disp,
      // what blows have done to them, and what they have in their hands (docs/arsenal.md)
      mk: M && M.marks, mkv: M && M.marks ? M.marksV : undefined, bd: s.bd, fi: s.fi, wp: s.wp, hw: s.hw, hol: s.hol, wst: s.wst, wc: s.wc, wa: s.wa,
      // the Hollow (docs/hollow.md): held in a device, a crown, a tether, the hive's mark; an alien's true form, caste, cloak
      hold: s.hold, crown: s.crown, lead: s.lead, mark: s.mark, al: s.al, cst: s.cst, cloak: s.cloak });
  }
  // what somebody is asked to do, for how long and for how much; or what is offered to them, and for what (sentient/econ/hire.py)
  workForm(a) {
    const g = this.game, m = this.msg, purse = Math.max(1, Math.floor((g.hud && g.hud.wallet) || 1)), box = this.formBox; if (!box) return; const was = box.dataset.a; clear(box); box.dataset.a = ''; if (was === a) return; box.dataset.a = a;
    const row = (...q) => { const r = h('div', { class: 'row pl-pay' }, ...q); box.appendChild(r); return r; }, num = (min, max, v, w = '74px') => h('input', { type: 'number', min, max, value: v, style: { width: w } }), txt = (ph, w = '180px') => h('input', { type: 'text', placeholder: ph, style: { width: w }, onkeydown: (e) => e.stopPropagation() });
    if (a === 'sell') {
      const L = m.wares || []; if (!L.length) { this.addLog('s', '(you have nothing in your hand to sell)'); return; }
      const pick = h('select', {}, L.map((q, i) => h('option', { value: i }, `${q.name} (worth about ${q.worth})`))), pay = num(1, 1e6, L[0].worth, '90px'); pick.addEventListener('change', () => { pay.value = L[+pick.value].worth; });
      row('Offer', pick, 'for', pay, h('button', { class: 'btn small primary', onclick: () => { const q = L[+pick.value]; g.link.send({ t: 'npc_action', id: m.id, a: 'sell', android: q.android, price: +pay.value }); this.addLog('p', `You: ${q.name}, for ${pay.value}?`); clear(box); box.dataset.a = ''; } }, icon('tag'), 'Offer it')); return;
    }
    const K = [['company', 'Come along with me'], ['guard', 'Keep me safe'], ['watch', 'Stand watch here'], ['fetch', 'Fetch me something'], ['gather', 'Cut wood or dig stone'], ['word', 'Take somebody a message']], kind = h('select', {}, K.map(([k, l]) => h('option', { value: k }, l))), more = h('span', { class: 'row', style: { gap: '8px' } }), pay = num(0, purse, Math.min(purse, 12)); let get = () => ({});
    const show = () => {
      clear(more); const k = kind.value;
      if (['company', 'guard', 'watch'].includes(k)) { const hr = num(1, 24, k === 'company' ? 3 : 4, '60px'); more.append('for', hr, 'hours'); get = () => ({ hours: +hr.value }); } else if (k === 'fetch') { const n = num(1, 20, 1, '56px'), w = txt('bread, rope, bandage…', '150px'); more.append(n, w); get = () => ({ n: +n.value, what: w.value }); } else if (k === 'gather') { const n = num(1, 40, 6, '56px'), w = h('select', {}, h('option', { value: 'wood' }, 'wood'), h('option', { value: 'stone' }, 'stone')); more.append(n, w); get = () => ({ n: +n.value, what: w.value }); } else { const to = txt('to whom', '110px'), w = txt('what to tell them', '200px'); more.append(to, w); get = () => ({ target: to.value, text: w.value }); }
    };
    kind.addEventListener('change', show); show(); row(kind, more, 'pay', pay, h('button', { class: 'btn small primary', onclick: () => { const q = get(); g.link.send(Object.assign({ t: 'npc_action', id: m.id, a: 'hire', kind: kind.value, pay: +pay.value }, q)); this.addLog('p', `You: ${K.find((x) => x[0] === kind.value)[1]}${q.what ? ': ' + (q.n > 1 ? q.n + ' ' : '') + q.what : q.hours ? ', ' + q.hours + ' hours' : ''}. I'd pay ${pay.value}.`); } }, icon('contract'), 'Ask them'));
  }
  // they name a price, or offer something of theirs: yes or no, here and now
  answerRow(m) {
    const g = this.game, box = this.formBox; if (!box) return; const yes = (label, msg) => { clear(box); box.dataset.a = ''; box.appendChild(h('div', { class: 'row pl-pay' }, h('button', { class: 'btn small primary', onclick: () => { g.link.send(msg); clear(box); } }, icon('check'), label), h('button', { class: 'btn small', onclick: () => { if (m.deal) g.link.send({ t: 'deal', id: m.deal.id, yes: false }); clear(box); } }, icon('x'), 'No'))); };
    if (m.answer === 'ask') yes(`Agree to ${m.ask}`, { t: 'npc_action', id: this.msg.id, a: 'hire_yes', job: m.job }); else if (m.deal) yes(`${m.deal.buy ? 'Buy' : 'Sell'} ${m.deal.name} for ${m.deal.price}`, { t: 'deal', id: m.deal.id, yes: true }); else if (m.answer) { clear(box); box.dataset.a = ''; }
  }
  offers() {
    const box = this.offerBox; if (!box) return; clear(box); const g = this.game;
    for (const q of this.msg.offers || []) { const end = (yes) => () => { g.link.send({ t: q.kind === 'job' ? 'job_answer' : 'deal', id: q.id, yes }); this.msg.offers = this.msg.offers.filter((x) => x.id !== q.id); this.offers(); }; box.appendChild(h('div', { class: 'row pl-pay pl-offer' }, h('span', { class: 'grow' }, q.text), h('button', { class: 'btn small primary', onclick: end(true) }, icon('check'), q.kind === 'job' ? 'Agree' : `Agree (${q.price})`), h('button', { class: 'btn small', onclick: end(false) }, icon('x'), 'No'))); }
  }
  offer(m) { this.msg.offers = (this.msg.offers || []).filter((q) => q.id !== m.id).concat([m]); this.offers(); }
  offerOver(id) { this.msg.offers = (this.msg.offers || []).filter((q) => q.id !== id); this.offers(); }
  addLog(cls, text) { this.log.push([cls, text]); if (this.log.length > 60) this.log.shift(); this.renderLog(); }
  refresh(m) {
    if (!m) return this.render();
    if (m.t === 'npc_rel') { this.msg.rel = m.rel; this.msg.emotions = m.emotions; this.renderMeters(); }
    if (m.t === 'npc_reply') {
      this.thinking = false;
      if (m.text) this.addLog('n', `${this.msg.name}: ${m.text}`);
      const did = { follow: 'falls in beside you', stop_following: 'stops following you', wait_here: 'waits here', leave: 'walks away', go_home: 'heads home',
        give_gift: 'hands you something', stand_down: 'lets it be', hug: 'hugs you', shake_hands: 'shakes your hand', wave: 'waves', nod: 'nods', laugh: 'laughs', cry: 'starts to cry',
        dance: 'starts dancing', sit_down: 'sits down', attack: 'attacks you!', flee: 'runs from you', trade: 'shows you their wares' }[m.action];
      if (m.action && m.action !== 'none') this.addLog('s', `(${this.msg.name} ${did || String(m.action).replace(/_/g, ' ')})`);
      if (m.rel) { this.msg.rel = m.rel; this.renderMeters(); }
      if (m.answer || m.deal) this.answerRow(m);
      if (m.emotion) this.portrait.setState({ expr: [m.emotion, 0.7] });
    }
    if (m.t === 'npc_thoughts') { for (const th of m.thoughts.slice(-5)) this.addLog('s', `thinks: "${th[1]}"`); for (const [k, v, why] of m.emotions || []) this.addLog('s', `feels ${k} (${Math.round(v * 100)}%)${why ? ' — ' + why : ''}`); }
  }
  render() {
    const g = this.game, m = this.msg;
    const b = clear(this.el.body);
    this.meterBox = h('div', { class: 'meters' });
    const L = h('div', { class: 'talk-l' }), D = h('div', { class: 'talk-r scroll' });
    b.appendChild(h('div', { class: 'talk-cols' }, h('div', { class: 'talk-p' }, h('div', { class: 'scan' }, this.canvas), m.activity ? h('div', { class: 'npc-doing' }, m.activity.charAt(0).toUpperCase() + m.activity.slice(1)) : null), L, D));
    D.appendChild(this.meterBox);
    this.renderMeters();
    this.plBox = h('div', { class: 'parley' }); D.appendChild(this.plBox); this.renderParley();
    const acts = h('div', { class: 'npc-actions' });
    const label = { talk: 'Talk', trade: 'Trade', give: 'Give held item', compliment: 'Compliment', insult: 'Insult', flirt: 'Flirt', ask_follow: 'Ask to join', dismiss: 'Dismiss',
      hug: 'Hug', touch_arm: 'Touch arm', push: 'Push', attack: 'Attack', thoughts: 'Read thoughts', inventory: 'Inspect', favorite: 'Favourite',
      release: 'Release from the field', field: 'Field settings',
      hire: 'Hire…', job_done: 'Job done', tell_word: 'Pass on a message', buy_android: 'Buy their android', sell: 'Sell…', come: 'Ask them to come',
      pl_calm: 'Talk them down', pl_sorry: 'Say you are sorry', pl_explain: 'Explain yourself', pl_yield: 'Give yourself up', pl_pay: 'Offer money', pl_threat: 'Threaten', pl_away: 'Put your weapon away' };
    const ic = { trade: 'trade', give: 'gift', compliment: 'praise', insult: 'insult', flirt: 'flirt', ask_follow: 'follow', dismiss: 'leave', hug: 'hug',
      touch_arm: 'hand', push: 'push', attack: 'weapon', thoughts: 'thoughts', inventory: 'inspect', favorite: 'star', release: 'stand', field: 'settings',
      free: 'unlock', device: 'hive', their_rig: 'collar', hire: 'contract', job_done: 'check', tell_word: 'chat', buy_android: 'chip', sell: 'tag', come: 'follow', pl_calm: 'calm', pl_sorry: 'sorry', pl_explain: 'explain', pl_yield: 'yield', pl_pay: 'coin', pl_threat: 'threat', pl_away: 'weapon' };
    // the server may name an entry itself (m.labels): someone held by the Hollow - "Open the pod", "Unclamp her", "Device"
    const own = m.labels && typeof m.labels === 'object' ? m.labels : {};
    for (const a of m.menu) {
      if (a === 'talk') continue;
      const named = typeof own[a] === 'string' && own[a], text = named ? own[a] : label[a] || titleCase(a);
      acts.appendChild(h('button', { class: 'btn small' + (a === 'attack' || a === 'push' || a === 'insult' || a === 'pl_threat' ? ' danger' : a.startsWith('pl_') ? ' primary' : (named && a !== 'their_rig') || a === 'free' || a === 'device' ? ' hollow' : ''), onclick: () => this.act(a) },
        ic[a] ? icon(ic[a]) : null, text));
    }
    D.appendChild(acts);
    this.formBox = h('div', { class: 'workform' }); D.appendChild(this.formBox);
    this.offerBox = h('div', {}); D.insertBefore(this.offerBox, acts); this.offers();
    this.logEl = h('div', { class: 'talklog scroll' });
    L.appendChild(this.logEl);
    this.renderLog();
    // one of the Hollow while you are in creative mode (F4): it does not perceive you - nothing to say to it
    if (m.unaware) { L.appendChild(h('div', { class: 'empty', style: { marginTop: '6px' } }, m.name + " doesn't notice you.")); return; }
    const inp = h('input', { type: 'text', placeholder: 'Say something to ' + m.name + '...', style: { flex: 1 }, autofocus: true });
    const send = () => { const v = inp.value.trim(); if (!v) return; inp.value = ''; this.addLog('p', 'You: ' + v); this.thinking = true; this.renderLog(); g.link.send({ t: 'npc_talk', id: m.id, text: v }); };
    inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') send(); e.stopPropagation(); });
    L.appendChild(h('div', { class: 'row', style: { marginTop: '6px' } }, inp, h('button', { class: 'btn primary', onclick: send }, icon('chat'), 'Say')));
    setTimeout(() => { if (inp.isConnected) inp.focus(); }, 30);
  }
  renderMeters() {
    const m = this.msg, box = this.meterBox;
    if (!box) return;
    clear(box);
    const rel = m.rel || {};
    const bar = (ic, label, v, col, signed) => meter(ic, label, v, col, { signed, grow: true });
    box.appendChild(bar((rel.like || 0) >= 0 ? 'hearts' : 'damage', 'Liking', rel.like || 0, (rel.like || 0) >= 0 ? MINT : RED, true));
    box.appendChild(bar('wellbeing', 'Trust', rel.trust || 0, ICE, true));
    box.appendChild(bar('party', 'Familiar', rel.familiarity || 0, AMBER));
    if ((rel.romance || 0) > 0.01 || (rel.attraction || 0) > 0.01) box.appendChild(bar('flirt', 'Romance', rel.romance || 0, PINK));
    if ((rel.fear || 0) > 0.01) box.appendChild(bar('em_fear', 'Fear', rel.fear || 0, VIOLET));
    const em = (m.emotions || []).map(([k, v]) => h('span', { class: 'tag' }, icon(emotionIcon(k)), `${titleCase(k)} ${Math.round(v * 100)}`));
    box.appendChild(h('div', { class: 'feel' }, em.length ? em : h('span', { class: 'tag' }, icon('em_calm'), 'Calm'), (rel.tags || []).map((t) => h('span', { class: 'tag good' }, icon('laurel'), titleCase(t)))));
    const ex = (m.emotions && m.emotions[0]) ? m.emotions[0] : null;
    if (ex) this.portrait.setState({ expr: [({ joy: 'happy', anger: 'angry', fear: 'scared', sadness: 'sad', surprise: 'surprised', disgust: 'disgusted', shame: 'ashamed', embarrassment: 'blushing', attraction: 'smitten', affection: 'smitten', curiosity: 'curious' })[ex[0]] || 'content', ex[1]] });
  }
  renderLog() {
    if (!this.logEl) return;
    clear(this.logEl);
    for (const [c, t] of this.log) this.logEl.appendChild(h('div', { class: c }, t));
    if (this.thinking) this.logEl.appendChild(h('div', { class: 's thinking' }, this.msg.name + ' is thinking'));
    this.logEl.scrollTop = 1e9;
  }
  act(a) {
    const g = this.game, m = this.msg;
    if (a === 'trade') { if (m.store) g.link.send({ t: 'shop_open', key: m.store }); return; }
    if (a === 'inventory') { g.link.send({ t: 'npc_inspect', id: m.id }); return; }
    if (a === 'pl_pay' && !this.paying) {
      // how much: a purse on the table
      const max = Math.max(1, Math.floor((g.hud && g.hud.wallet) || 1)), n = h('input', { type: 'range', min: 1, max, value: Math.max(1, Math.round(max * 0.2)), style: { flex: 1 } }), t = h('b', {}, '¤' + n.value), row = h('div', { class: 'row pl-pay' }, n, t, h('button', { class: 'btn small primary', onclick: () => { row.remove(); this.paying = false; this.thinking = true; g.link.send({ t: 'npc_action', id: m.id, a, n: +n.value }); this.addLog('s', `(you put ¤${n.value} on the table)`); } }, 'Offer it'));
      n.addEventListener('input', () => { t.textContent = '¤' + n.value; }); this.paying = true; this.plBox.appendChild(row); return;
    }
    if (a === 'hire' || a === 'sell') { this.workForm(a); return; }
    if (a.startsWith('pl_')) { this.thinking = a !== 'pl_away'; g.link.send({ t: 'npc_action', id: m.id, a }); const said = { pl_calm: 'Easy. Nobody has to get hurt here.', pl_sorry: "I'm sorry. That was wrong of me.", pl_explain: 'This is a misunderstanding. Let me explain.', pl_yield: 'I yield. You win.', pl_threat: "Walk away. You won't like how this ends." }[a]; this.addLog(said ? 'p' : 's', said ? 'You: ' + said : '(you put your weapon away)'); return; }
    if (a === 'their_rig') { g.link.send({ t: 'npc_action', id: m.id, a }); const w = g.ui.windows.find((q) => q.obj === this); if (w) g.ui.close(w); return; }      // (its own window opens: android/panel.js)
    if (['compliment', 'insult', 'flirt', 'ask_follow', 'dismiss'].includes(a)) this.thinking = true;
    g.link.send({ t: 'npc_action', id: m.id, a, slot: g.inv.hotbar });
    // (an entry the server named: "you open the pod", "you unclamp her"; the device's panel opens from the server's answer)
    const own = m.labels && typeof m.labels[a] === 'string' && m.labels[a] ? m.labels[a] : null;
    const said = a === 'device' ? 'look over the device that holds her' : own ? own.charAt(0).toLowerCase() + own.slice(1) : null;
    this.addLog('s', `(you ${said || ({ give: 'offer your ' + itemName(g, g.inv.slots[g.inv.hotbar]), touch_arm: 'touch their arm', ask_follow: 'ask them to join you', favorite: 'mark them as your favourite',
      release: 'let them down from the field', field: 'open the field\'s settings' })[a] || a.replace(/_/g, ' ')})`);
  }
}

// =========================================================================== the notice board: what people want done, and pay for (sentient/econ/hire.py)
export class BoardWindow {
  constructor(game, m) { this.game = game; this.kind = 'board'; this.el = panel('Notices of ' + m.town, { style: { width: '800px' }, icon: 'pin' }); this.refresh(m); }
  refresh(m) {
    if (!m || m.t !== 'board') return; this.m = m; const g = this.game, b = clear(this.el.body), line = (j, btn) => h('div', { class: 'row board-job' }, icon(JOB_ICON[j.kind] || 'contract'), h('div', { class: 'grow' }, h('b', {}, j.mine ? 'You' : j.by), ' — somebody to ', j.text, j.to ? h('span', { class: 'muted' }, ` (${j.to})`) : null), btn);
    if (m.news) b.appendChild(h('div', { class: 'fieldbox board-news' }, m.news));
    if ((m.sales || []).length) { b.appendChild(h('h3', {}, 'For sale')); for (const d of m.sales) b.appendChild(h('div', { class: 'row board-job' }, icon('tag'), h('div', { class: 'grow' }, h('b', {}, d.mine ? 'You' : d.by), ': ', d.name), h('span', { class: 'price' }, '¤' + d.price), d.mine ? null : h('button', { class: 'btn small primary', disabled: d.price > m.wallet ? true : null, onclick: () => g.link.send({ t: 'board_buy', id: d.id }) }, icon('coin'), 'Buy'))); }
    b.appendChild(h('h3', {}, 'Wanted')); if (!m.jobs.length) b.appendChild(h('div', { class: 'empty' }, 'Nothing just now.'));
    for (const j of m.jobs) b.appendChild(line(j, h('button', { class: 'btn small' + (j.mine ? '' : ' primary'), onclick: () => g.link.send({ t: 'board_take', id: j.id }) }, icon(j.mine ? 'trash' : 'check'), j.mine ? 'Take it down' : "I'll do it")));
    if (m.mine.length) { b.appendChild(h('h3', {}, 'Agreed')); for (const j of m.mine) b.appendChild(line(j, null)); }
    b.appendChild(h('h3', {}, 'Pin one up')); const kind = h('select', {}, m.kinds.map(([k, l]) => h('option', { value: k }, l))), f = (o, w) => h('input', Object.assign({ style: { width: w }, onkeydown: (e) => e.stopPropagation() }, o)), what = f({ type: 'text', placeholder: 'what (bread, wood…)' }, '130px'), n = f({ type: 'number', min: 1, max: 40, value: 1 }, '56px'), hr = f({ type: 'number', min: 1, max: 24, value: 4 }, '56px'), to = f({ type: 'text', placeholder: 'to whom' }, '110px'), text = f({ type: 'text', placeholder: 'message' }, '190px'), pay = f({ type: 'number', min: 0, max: Math.floor(m.wallet), value: Math.min(15, Math.floor(m.wallet)) }, '70px'), box = h('span', { class: 'row', style: { gap: '8px' } });
    const show = () => { clear(box); const k = kind.value; if (k === 'fetch' || k === 'gather') box.append(n, what); else if (k === 'word') box.append(to, text); else box.append(hr, 'hours'); }; kind.addEventListener('change', show); show();
    b.appendChild(h('div', { class: 'row pl-pay' }, kind, box, 'pay', pay, h('button', { class: 'btn small primary', onclick: () => g.link.send({ t: 'board_post', kind: kind.value, pay: +pay.value, hours: +hr.value, what: what.value, n: +n.value, target: to.value, text: text.value }) }, icon('pin'), 'Pin it up')));
  }
  dispose() {}
}
// ... and the telephone: whom to ring
export class PhoneWindow {
  constructor(game, m) { this.game = game; this.kind = 'phone'; this.el = panel('Telephone', { style: { width: '500px' }, tab: true, icon: 'phone' }); const b = clear(this.el.body); for (const q of m.people) b.appendChild(h('div', { class: 'row board-job' }, icon('live'), h('div', { class: 'grow' }, h('b', {}, q.name), h('span', { class: 'muted' }, ` ${q.prof}${q.what ? ' — ' + q.what : ''}`)), h('button', { class: 'btn small primary', onclick: () => game.link.send({ t: 'phone_call', id: q.id }) }, icon('phone'), 'Ring'))); }
  refresh() {}
  dispose() {}
}

// =========================================================================== F2 inspect
export class InspectWindow {
  constructor(game, data) { this.game = game; this.kind = 'inspect'; this.data = data; this.tab = 'overview'; this.el = panel(data.name || 'Inspect', { cls: 'inspectwin', icon: 'inspect' }); this.off = {}; this.render(); }
  dispose() { if (this.fig) this.fig.dispose(); this.fig = null; }
  refresh(m) { if (m && m.data && m.data.id === this.data.id) { this.data = m.data; this.render(); } }
  // how they look, and what they look like without: a hat off and the hair is there, a coat off and the shirt is (only here: nobody is undressed by it)
  figure(app) {
    const o = app.outfit || {}, kid = !((app.age ?? 30) >= 18), sk = !!app.skinfile, L = (sk ? [['hat', 'Hat / hair layer'], ['hair', 'Hair'], ['jacket', 'Jacket layer'], ['sleeves', 'Sleeves'], ['legs', 'Trouser layer'], ['top', 'Top'], ['bottom', 'Bottom'], ['shoes', 'Shoes']] : [['hat', 'Hat', o.hat], ['hair', 'Hair', true], ['face', 'Face', o.face], ['jacket', 'Jacket', o.jacket], ['top', 'Top', o.outer_top], ['bottom', 'Bottom', o.outer_bottom], ['socks', 'Socks', o.feet_inner], ['shoes', 'Shoes', o.feet_outer]].filter((q) => q[2])).filter(([k]) => !kid || ['hat', 'hair', 'jacket', 'face'].includes(k));
    if (!this.fig) { this.figEl = h('canvas', { width: 220, height: 330, class: 'npc-live' }); this.fig = new Portrait(this.figEl, { mode: 'full', fov: 28 }); this.figKey = ''; }
    const show = () => { const key = JSON.stringify([app.outfit, app.skinfile, this.off]); if (key !== this.figKey) { this.figKey = key; this.fig.setApp(Object.assign({}, app, { layers: Object.assign({}, this.off) })); } }; show();
    return h('div', { class: 'fig-row' }, this.figEl, h('div', { class: 'fig-layers' }, h('h3', {}, 'Shown'), L.map(([k, l]) => { const c = h('input', { type: 'checkbox', checked: this.off[k] !== false }); c.addEventListener('change', () => { if (c.checked) delete this.off[k]; else this.off[k] = false; show(); }); return h('label', {}, c, ' ' + l); })));
  }
  render() {
    const g = this.game, d = this.data;
    const b = clear(this.el.body);
    if (d.error) { b.appendChild(h('div', {}, d.error)); return; }
    b.appendChild(h('div', { class: 'tabs' }, [['overview', 'Overview', 'eye'], ['inventory', 'Inventory & outfit', 'inventory'], ['mind', 'Mind', 'brain'], ['body', 'Body', 'figure'], ['people', 'Relationships', 'hearts'], ['brain', 'Brain', 'gears']].map(([k, l, ic]) =>
      h('div', { class: 'tab' + (this.tab === k ? ' active' : ''), onclick: () => { this.tab = k; this.render(); } }, icon(ic), l))));
    const body = h('div', { class: 'scroll jbody' });
    b.appendChild(body);
    const app = d.appearance || {}, tags = (o, n, ic) => h('div', {}, Object.entries(o || {}).sort((a, c) => c[1] - a[1]).slice(0, n).map(([k, v]) => h('span', { class: 'tag' }, ic ? icon(typeof ic === 'function' ? ic(k) : ic) : null, `${titleCase(k)} ${Math.round(v * 100)}`)));
    if (this.tab === 'overview') {
      body.appendChild(kv( 'Name', d.name, 'Age', Math.floor(d.age), 'Sex', d.sex === 'f' ? 'female' : d.sex === 'none' ? 'none (made)' : 'male', 'Profession', titleCase(d.profession || 'none'),
        'Town', d.town || '', 'Doing', d.activity || '', 'Role', d.role || '', 'Height', (app.h || 0).toFixed(2) + ' m', 'Weight', Math.round(app.w || 0) + ' kg',
        'Body fat', Math.round((app.fat || 0) * 100) + '%', 'Body form', titleCase((d.phen && d.phen.form) || ''), 'Eyes', (d.phen && d.phen.eye_name) || app.eye, 'Hair', ((d.phen && d.phen.hair_name) || '') + ' ' + (app.hairtex || ''),
        'Traits', (app.traits || []).join(', ') || '-', 'Wallet', fmtMoney(d.wallet || 0), 'Home', d.home ? d.home.key || '' : 'none'));
      if (d.android && g.androids) { body.appendChild(h('h3', {}, 'Body')); body.appendChild(g.androids.board(d.android)); }
      body.appendChild(h('h3', {}, 'Story'));
      body.appendChild(h('div', { class: 'fieldbox' }, d.backstory || 'Nothing is known of it.'));
      body.appendChild(h('h3', {}, 'Personality'));
      body.appendChild(tags(d.tags, 16, 'live'));
      body.appendChild(h('h3', {}, 'Values'));
      body.appendChild(tags(d.values, 40, 'scales'));
      body.appendChild(h('h3', {}, 'Skills'));
      body.appendChild(tags(d.skills, 12, skillIcon));
    } else if (this.tab === 'inventory') {
      const side = h('div', { class: 'fig-side' }), row = h('div', { class: 'fig-both' }, !d.android && !app.al && app.sex ? this.figure(app) : null, side); body.appendChild(row);      // (how they look, and beside it what they have)
      side.appendChild(h('h3', {}, 'Wearing'));
      const of = h('div', { class: 'slots', style: { gridTemplateColumns: 'repeat(9, 46px)' } });
      for (const s of SLOT_ORDER) { const it = (d.outfit || {})[s]; const el = h('div', { class: 'slot' + (it ? '' : ' empty-slot'), title: it ? null : SLOT_HINT[s] }, it ? null : icon(slotIcon(s), 'sil')); if (it) { for (const c of slotContent(g, it)) el.appendChild(c); el.onmouseenter = () => g.ui.showTip(it, undefined, el); el.onmouseleave = () => g.ui.hideTip(); } of.appendChild(el); }
      side.appendChild(of);
      side.appendChild(h('h3', {}, 'Carrying'));
      const inv = h('div', { class: 'slots', style: { gridTemplateColumns: 'repeat(9, 46px)' } });
      for (const it of (d.inv && d.inv.slots) || []) { const el = h('div', { class: 'slot' + (it ? '' : ' empty-slot') }); if (it) { for (const c of slotContent(g, it)) el.appendChild(c); el.onmouseenter = () => g.ui.showTip(it, undefined, el); el.onmouseleave = () => g.ui.hideTip(); } inv.appendChild(el); }
      while (inv.children.length % 9) inv.appendChild(h('div', { class: 'slot locked empty-slot' }));          // (what they could not carry)
      side.appendChild(inv);
      if (d.wardrobe) { side.appendChild(h('h3', {}, 'Wardrobe')); side.appendChild(h('div', {}, Object.keys(d.wardrobe).map((k) => h('span', { class: 'tag' }, icon('garment'), titleCase(k))))); }
    } else if (this.tab === 'mind') {
      body.appendChild(h('h3', {}, 'Emotions (and why)'));
      for (const [k, v] of Object.entries(d.emotions || {}).sort((a, c) => c[1] - a[1])) {
        if (v < 0.02) continue;
        const src = (d.emotion_sources || {})[k];
        body.appendChild(meter(emotionIcon(k), titleCase(k), v, ICE, { note: src ? (Array.isArray(src) ? src.map((s) => s.why || s[1] || '').filter(Boolean).slice(-2).join('; ') : (src.why || '')) : '' }));
      }
      body.appendChild(h('h3', {}, 'Needs'));
      body.appendChild(h('div', { class: 'meters3' }, Object.entries(d.needs || {}).map(([k, v]) => meter(needIcon(k), titleCase(k), v, levelCol(v)))));
      const ag = d.agent;       // (True LLM Mode: what they have made up their own mind about, and kept - sentient/ai/agent.py)
      if (ag) {
        body.appendChild(h('h3', {}, 'Their own mind' + (ag.busy ? ' (thinking…)' : ag.thinks ? ' (thinks with the model)' : ag.on ? '' : ' (True LLM Mode is off)')));
        if (ag.goal) { body.appendChild(h('div', {}, h('b', {}, ag.goal), ag.why ? h('span', { class: 'muted' }, ' — ' + ag.why) : null)); (ag.steps || []).forEach((t, i) => body.appendChild(h('div', { class: 'muted', style: { paddingLeft: '14px' } }, (i < ag.at ? '☑ ' : '☐ ') + t))); }
        for (const [w, t] of ag.views || []) body.appendChild(h('div', { class: 'muted' }, h('b', {}, w + ': '), t));
        for (const e of (ag.journal || []).slice().reverse()) body.appendChild(h('div', { class: 'muted' }, '• ' + e[1] + (e[2] ? ` (${e[2]})` : '')));
        if (ag.kept > 14) body.appendChild(h('div', { class: 'muted' }, `…and ${ag.kept - 14} older entries`));
      }
      body.appendChild(h('h3', {}, 'Thoughts'));
      if ((d.thoughts || []).length) body.appendChild(h('div', { class: 'fieldbox lines' }, d.thoughts.slice().reverse().map((t) => h('div', {}, '“' + t[1] + '”'))));
      body.appendChild(h('h3', {}, 'Memories'));
      if ((d.memories || []).length) body.appendChild(h('div', { class: 'fieldbox lines' }, d.memories.slice().reverse().map((mm) => h('div', {}, (mm.text || mm[2] || JSON.stringify(mm)).toString().slice(0, 160)))));
    } else if (this.tab === 'body') {
      const v = d.vitals || {};
      body.appendChild(kv( 'Heart rate', v.hr + ' bpm', 'Blood pressure', v.bp, 'SpO₂', v.spo2 + '%', 'Temperature', v.temp + ' °C', 'Blood', `${v.blood}/${v.blood_max} ml`,
        'Shock class', v.shock, 'Pain', v.pain, 'Alcohol', v.bac, 'Toxins', v.toxin, 'Conscious', v.conscious, 'Hunger', v.hunger, 'Thirst', v.thirst, 'Energy', v.energy,
        'Bladder', v.bladder, 'Hygiene', v.hygiene, 'Pregnant', v.pregnant ? 'yes' : 'no'));
      body.appendChild(h('h3', {}, 'Injuries'));
      const w = Object.entries(v.wounds || {});
      if (!w.length) body.appendChild(strip('good', 'heal', 'None.'));
      for (const [p, x] of w) body.appendChild(h('div', { class: 'li' }, icon(x.bleed > 0 ? 'bleeding' : 'pain'), titleCase(p), h('span', { class: 'right muted' }, `${x.hp}/${x.max}` + (x.bleed > 0 ? ' bleeding' : '') + (x.frac ? ' fracture' : ''))));
      body.appendChild(h('h3', {}, 'Physique (from genes)'));
      body.appendChild(h('div', {}, Object.entries(d.phen || {}).filter(([k, x]) => typeof x !== 'object').map(([k, x]) => h('span', { class: 'tag' }, `${k}: ${x}`))));
      if (d.face) body.appendChild(h('div', {}, Object.entries(d.face).map(([k, x]) => h('span', { class: 'tag' }, `${k} ${x}`))));
    } else if (this.tab === 'people') {
      if (d.rel_player) body.appendChild(h('div', { class: 'li' }, icon('live'), h('b', {}, 'You'), h('span', { class: 'muted right' }, Object.entries(d.rel_player).filter(([k]) => k !== 'tags').map(([k, x]) => `${k} ${Math.round(x * 100)}`).join('  '))));
      for (const [id, r] of Object.entries(d.relationships || {})) body.appendChild(h('div', { class: 'li' }, icon((r.romance || 0) > 0.2 ? 'hearts' : (r.like || 0) < -0.1 ? 'damage' : 'live'), h('span', { class: 'grow' }, h('b', {}, r.name || id), ' ', (r.tags || []).map((t) => h('span', { class: 'tag' }, titleCase(t)))),
        h('span', { class: 'muted' }, `like ${Math.round((r.like || 0) * 100)} trust ${Math.round((r.trust || 0) * 100)}` + (r.romance ? ` romance ${Math.round(r.romance * 100)}` : ''))));
      if (d.family) body.appendChild(h('div', { class: 'muted', style: { marginTop: '8px' } }, 'Family: ' + JSON.stringify(d.family).slice(0, 400)));
    } else if (this.tab === 'brain') {
      body.appendChild(h('h3', {}, 'Current options (utility scores)'));
      for (const s of d.scores || []) body.appendChild(meter(null, String(s[1]).replace(/_/g, ' '), s[0] / 1.6, AMBER, { txt: s[0].toFixed(2), note: s[2] }));
      if (d.habits) { body.appendChild(h('h3', {}, 'Habit network')); body.appendChild(h('pre', { class: 'tpl' }, JSON.stringify(d.habits, null, 1).slice(0, 1600))); }
      body.appendChild(h('h3', {}, 'Senses'));
      body.appendChild(h('div', { class: 'muted' }, 'Sees: ' + (d.percepts || []).map((p) => p.kind + (p.name ? ' ' + p.name : '')).join(', ')));
      body.appendChild(h('div', { class: 'muted' }, 'Hears: ' + (d.heard || []).map((x) => `${x[0]} (${x[1]})`).join(', ')));
      body.appendChild(h('div', { class: 'muted' }, 'Awareness of you: ' + Math.round(((d.aware || {}).player || 0) * 100) + '%'));
      body.appendChild(h('pre', { class: 'tpl' }, JSON.stringify(d.debug || {}, null, 1)));
    }
  }
}

// =========================================================================== read / write / thoughts / creature / pause / death
export function readWindow(game, title, text) {
  const p = panel(title || 'Text', { style: { width: '700px' }, tab: true, icon: 'book' });
  p.body.appendChild(h('div', { class: 'reader' }, text || ''));
  return { kind: 'read', el: p };
}

export function writeWindow(game, slot, it) {
  const p = panel(it.k === 'book_blank' ? 'Write a book' : 'Write a note', { style: { width: '700px' }, tab: true, icon: 'quill' });
  const title = h('input', { type: 'text', placeholder: 'Title', style: { width: '100%', marginBottom: '6px' } });
  const ta = h('textarea', { rows: 14, placeholder: 'Write here...' });
  for (const el of [title, ta]) el.addEventListener('keydown', (e) => e.stopPropagation());
  p.body.appendChild(title);
  p.body.appendChild(ta);
  const win = { kind: 'write', el: p };
  p.body.appendChild(h('div', { class: 'row', style: { marginTop: '8px' } },
    h('button', { class: 'btn primary', onclick: () => { game.link.send({ t: 'write', slot, title: title.value, text: ta.value }); game.ui.closeAll(); } }, icon('quill'), 'Sign and keep')));
  return win;
}

export function creatureWindow(game, e) {
  const s = e.last;
  const p = panel(s.name || titleCase(s.sp), { style: { width: '430px' }, tab: true, icon: 'paw' });
  p.body.appendChild(kv( 'Species', titleCase(s.sp), 'Health', Math.round((s.hp || 0) * 100) + '%', 'Temper', s.hostile ? 'hostile' : 'calm', 'Owner', s.owner ? (s.owner === 'player' ? 'you' : s.owner) : 'wild'));
  const row = h('div', { class: 'row', style: { marginTop: '10px', flexWrap: 'wrap' } });
  if (s.owner === 'player') {
    row.appendChild(h('button', { class: 'btn', onclick: () => { game.link.send({ t: 'party_cmd', id: s.id, cmd: 'follow' }); game.ui.closeAll(); } }, icon('follow'), 'Follow'));
    row.appendChild(h('button', { class: 'btn', onclick: () => { game.link.send({ t: 'party_cmd', id: s.id, cmd: 'wait' }); game.ui.closeAll(); } }, icon('pause'), 'Stay'));
  } else row.appendChild(h('div', { class: 'note-s' }, 'Hold animal feed and use it on the animal to tame it. Feed two of a kind to breed them.'));
  p.body.appendChild(row);
  return { kind: 'creature', el: p };
}

export function pauseWindow(game) {
  const p = panel('Paused', { cls: 'pausewin', icon: 'pause' });
  const b = (label, ic, fn, cls = '') => h('button', { class: 'btn big ' + cls, onclick: fn }, icon(ic), label);
  p.body.appendChild(h('div', { class: 'pausehead' }, icon('emblem'), h('div', {}, h('div', { class: 'pt' }, 'RUST & BLOOM'), h('div', { class: 'ps' }, game.worldName ? 'The world of ' + game.worldName + ' waits' : 'The world waits'))));
  p.body.appendChild(h('div', { class: 'col', style: { gap: '5px' } },
    b('Resume', 'play', () => game.ui.closeAll(), 'primary'),
    b('Settings', 'settings', () => game.openSettings()),
    b('Journal & help', 'journal', () => game.openJournal('help')),
    b('Save world', 'save', () => {          // (as Resume does: back to the game at once; it is saved while that goes on, and a notice says when it is)
      game.ui.closeAll();
      apiPost('save', { soft: true }).catch((e) => { console.error(e); game.ui.notify('warn', 'The world could not be saved: ' + e.message); });
    }),
    b('Save & quit to menu', 'door', () => game.quitToMenu(), 'danger')));
  return { kind: 'pause', el: p };
}

export function deathWindow(game, cause) {
  const el = h('div', { id: 'deathscreen' }, icon('skull'), h('h1', {}, 'You died'), cause ? h('div', { class: 'cause' }, cause) : null,
    h('div', { class: 'row' },
      h('button', { class: 'btn primary', onclick: () => { game.link.send({ t: 'respawn' }); game.ui.closeAll(); } }, icon('sprout'), 'Wake up again'),
      h('button', { class: 'btn', onclick: () => game.quitToMenu() }, icon('door'), 'Quit to menu')));
  return { kind: 'death', el };
}
