// The Journal's Lore tab: the myths and legends the peoples of the world tell - of themselves (their origin, the epic of
// their founding, what they hold dear and what is taboo, their gods and spirits, customs and festivals, how their towns
// look and how they dress, their heroes and notable figures, their sayings), of one another, of their towns and of the
// ruins of the lost age. GET /api/lore/book (sentient/world/lore.py book_view) sends only what the player knows of: a
// hidden people's lore stays unwritten until someone finds them. Tales the language model wrote when the world was made
// (world option "Write the lore with the language model") carry a quill.
import { h, clear } from './util.js';
import { apiGet } from './net.js';
import { icon } from './icons.js';

const SECTIONS = [['peoples', 'Peoples', 'realm'], ['relations', 'Between peoples', 'relationships'], ['towns', 'Towns', 'settlements'],
  ['lost', 'The lost age', 'ruin']];
const STANCE_COL = { allied: '#79ffa0', friendly: '#56d6e8', neutral: '#8b8577', wary: '#ffb347', hostile: '#ff8a4a', war: '#ff4a3d' };
const STANCE_WORD = { allied: 'allies', friendly: 'friendly', neutral: 'at peace', wary: 'wary', hostile: 'hostile', war: 'at war' };
const KIND_WORD = { war: 'war', enemies: 'old enemies', rivals: 'rivals', reconciled: 'reconciled', kin: 'kin', partners: 'partners',
  neighbours: 'neighbours' };
const LLM_STOP = { unreachable: 'it did not answer', budget: 'it ran out of time', 'no tool use': 'it did not write in the way asked',
  'no language model': 'there was none' };

const STYLE = `
.lb-head { display: flex; align-items: flex-start; gap: 10px; margin-bottom: 4px; }
.lb-intro { flex: 1; font: italic 13px/1.5 var(--head); color: var(--muted); }
.lb-badge { display: inline-flex; align-items: center; gap: 5px; font-size: 11px; line-height: 1.35; padding: 3px 10px; border-radius: 12px;
  border: 1px solid var(--line); color: var(--brass2); background: rgba(0, 0, 0, .25); max-width: 300px; }
.lb-badge .ri { width: 15px; height: 15px; flex: none; }
.lb-nav { display: flex; flex-wrap: wrap; gap: 6px; margin: 6px 0 10px; }
.lb-pill { display: inline-flex; align-items: center; gap: 6px; padding: 4px 11px; border-radius: 999px; cursor: pointer; color: var(--muted);
  border: 1px solid var(--line2); font-size: 12px; transition: color .15s, background .15s; }
.lb-pill .ri { width: 15px; height: 15px; filter: saturate(.6); }
.lb-pill:hover { color: var(--text); }
.lb-pill.on { color: #fff3d6; border-color: var(--brass2); background: rgba(255, 220, 150, .08); }
.lb-pill.on .ri { filter: none; }
.lb-n { font: 10px var(--mono); opacity: .7; }
.lb-empty { color: var(--muted); font-style: italic; padding: 8px 2px; }
details.lb-civ { border-bottom: 1px dashed #3a3226; padding: 7px 2px; }
details.lb-civ > summary { cursor: pointer; display: flex; align-items: center; gap: 8px; list-style: none; }
details.lb-civ > summary::-webkit-details-marker { display: none; }
details.lb-civ > summary .lb-chev { margin-left: auto; width: 14px; height: 14px; transition: transform .2s; }
details.lb-civ[open] > summary .lb-chev { transform: rotate(180deg); }
.lb-civ-name { font: 600 15px var(--head); color: var(--brass2); }
.lb-sub { color: var(--muted); font-size: 12px; }
.lb-lead { font: italic 13px/1.5 var(--head); color: #d8cfbb; margin: 4px 0 2px; }
.lb-k { display: flex; align-items: center; gap: 5px; font: 700 10px var(--font); text-transform: uppercase; letter-spacing: 1px;
  color: var(--verd2); margin: 9px 0 2px; }
.lb-k .ri { width: 14px; height: 14px; }
.lb-p { line-height: 1.5; color: #e4dccb; font-family: var(--head); }
.lb-chips { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 4px; }
.lb-chip { font-size: 11px; padding: 0 8px; border-radius: 999px; border: 1px solid #6a4a3a; color: #ffb0a0; background: rgba(0, 0, 0, .25); }
.lb-line { line-height: 1.45; margin: 2px 0; font-family: var(--head); color: #e4dccb; }
.lb-line b { color: #f0d9a8; font-weight: 600; }
.lb-role { font: 700 9px var(--font); text-transform: uppercase; letter-spacing: .8px; color: var(--muted); margin-left: 5px; }
.lb-say { font: italic 13px/1.5 var(--head); color: #f0e6cc; margin: 2px 0; }
.lb-say small { color: var(--muted); font-style: normal; font-size: 11px; }
.lb-card { border-bottom: 1px dashed #3a3226; padding: 8px 2px 9px; }
.lb-pair { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }
.lb-pair b { font: 600 13px var(--head); color: #f0d9a8; }
.lb-stance { font-size: 11px; border: 1px solid; padding: 0 7px; border-radius: 999px; background: rgba(0, 0, 0, .25); }
.lb-title { font: italic 600 14px var(--head); color: #f0d9a8; margin: 4px 0 2px; }
.lb-swatch { width: 12px; height: 12px; border-radius: 50%; border: 1.5px solid #000; box-shadow: 0 0 0 1px var(--line); display: inline-block; flex: none; }
.lb-quill { width: 14px; height: 14px; flex: none; opacity: .9; }
.lb-tag { font: 700 9px var(--font); text-transform: uppercase; letter-spacing: .8px; padding: 1px 6px; border-radius: 6px;
  border: 1px solid var(--line); color: var(--amber); }
.lb-search { display: flex; gap: 6px; align-items: center; margin: 0 0 6px; }
.lb-search input { flex: 1; }
.lb-note { color: var(--muted); font-size: 11px; margin: 2px 0 6px; }
`;

function ensureStyle() {
  if (document.getElementById('lorebook-style')) return;
  const st = document.createElement('style');
  st.id = 'lorebook-style';
  st.textContent = STYLE;
  document.head.appendChild(st);
}

const cap = (s) => (s ? String(s).charAt(0).toUpperCase() + String(s).slice(1) : '');
const llmMark = (e, field) => ((e.llm || []).length && (!field || (e.llm || []).includes(field))
  ? h('i', { class: 'ri ri-quill lb-quill', title: 'Written by the storyteller (the language model)' }) : null);
const key = (label, ic, mark) => h('div', { class: 'lb-k' }, icon(ic), label, mark || null);
const para = (text) => h('div', { class: 'lb-p' }, text || '');

// the Lore tab, drawn into the Journal's scrolling body; win keeps which part is open (and which peoples are unfolded)
export async function renderLoreBook(body, win) {
  ensureStyle();
  const st = win.loreState || (win.loreState = { sec: 'peoples', open: {}, q: '' });
  let data;
  try { data = await apiGet('lore/book'); } catch (e) { body.appendChild(h('div', { class: 'muted' }, String(e.message))); return; }
  if (!data || data.source === 'none') { body.appendChild(h('div', { class: 'lb-empty' }, 'No lore has been written for this world.')); return; }
  const lm = data.llm;
  let badge = null;
  if (lm && lm.fields > 0) badge = h('span', { class: 'lb-badge' }, icon('quill'), `Tales marked with a quill were written by the storyteller${lm.model ? ' (' + lm.model + ')' : ''} when the world was made.`);
  else if (data.llm_asked) badge = h('span', { class: 'lb-badge' }, icon('quill'), `The storyteller was asked to write these tales, but ${LLM_STOP[(lm || {}).stopped] || 'wrote nothing'}: they are the chronicle's own.`);
  body.appendChild(h('div', { class: 'lb-head' },
    h('div', { class: 'lb-intro' }, `The lore of ${data.world || 'this world'}, as it is told in the year ${data.year}. Of peoples and places no one has found, nothing is written here.`),
    badge));
  const counts = { peoples: (data.peoples || []).length, relations: (data.relations || []).length, towns: data.towns_known || 0,
    lost: (data.lost_age || []).length + (data.sites || []).length };
  const pills = {};
  const nav = h('div', { class: 'lb-nav' }, SECTIONS.map(([k, label, ic]) => (pills[k] = h('span', { class: 'lb-pill', onclick: () => { st.sec = k; draw(); } },
    icon(ic), label, h('span', { class: 'lb-n' }, String(counts[k]))))));
  const box = h('div', { class: 'lb-box' });
  body.appendChild(nav);
  body.appendChild(box);
  const draw = () => {
    for (const k in pills) pills[k].classList.toggle('on', st.sec === k);
    clear(box);
    if (st.sec === 'peoples') peoples(box, data, st);
    else if (st.sec === 'relations') relations(box, data);
    else if (st.sec === 'towns') towns(box, data, st);
    else lostAge(box, data);
  };
  draw();
}

function peoples(box, data, st) {
  const list = data.peoples || [];
  if (!list.length) { box.appendChild(h('div', { class: 'lb-empty' }, 'You know of no peoples yet.')); return; }
  for (const e of list) {
    const d = h('details', { class: 'lb-civ', open: !!st.open[e.id], ontoggle: () => { st.open[e.id] = d.open; } });
    d.appendChild(h('summary', {}, h('span', { class: 'lb-swatch', style: { background: e.color || '#888' } }), h('span', { class: 'lb-civ-name' }, e.name),
      h('span', { class: 'lb-sub' }, `${e.folk || ''}${e.deity ? ' · ' + e.deity : ''}`), e.fallen ? h('span', { class: 'lb-tag' }, 'fallen') : null,
      e.hidden ? h('span', { class: 'lb-tag' }, 'hidden') : null, llmMark(e), icon('chev_down', 'lb-chev')));
    d.appendChild(h('div', { class: 'lb-lead' }, e.origin || ''));
    d.appendChild(key('The founding', 'crest', llmMark(e, 'epic')));
    d.appendChild(para(e.epic));
    d.appendChild(key('What they hold dear', 'laurel', llmMark(e, 'values')));
    d.appendChild(para(e.values));
    if ((e.taboos || []).length) d.appendChild(h('div', { class: 'lb-chips' }, e.taboos.map((t) => h('span', { class: 'lb-chip', title: 'Taboo' }, 'Taboo: ' + t))));
    d.appendChild(key('Gods and spirits', 'god', llmMark(e, 'gods')));
    if (e.faith && !(e.llm || []).includes('gods')) d.appendChild(para(e.faith));
    else for (const g of e.gods || []) d.appendChild(h('div', { class: 'lb-line' }, h('b', {}, cap(g.name)), ' — ', g.role || ''));
    d.appendChild(key('Customs and festivals', 'lantern', llmMark(e, 'customs') || llmMark(e, 'festivals')));
    d.appendChild(para(e.customs));
    for (const f of e.festivals || []) d.appendChild(h('div', { class: 'lb-line' }, h('b', {}, cap(f.name)), ': ', f.text || ''));
    d.appendChild(key('Their towns and their dress', 'town', llmMark(e, 'architecture') || llmMark(e, 'dress')));
    d.appendChild(para(`${e.architecture || ''} ${e.dress || ''}`.trim()));
    if ((e.heroes || []).length) {
      d.appendChild(key('Heroes and notable figures', 'star', llmMark(e, 'heroes')));
      for (const p of e.heroes) d.appendChild(h('div', { class: 'lb-line' }, p.text || p.name, h('span', { class: 'lb-role' }, p.role || '')));
    }
    if ((e.sayings || []).length) {
      d.appendChild(key('Sayings', 'chat', llmMark(e, 'sayings')));
      for (const s of e.sayings) d.appendChild(h('div', { class: 'lb-say' }, '“' + s.text + '”', s.note ? h('small', {}, ' — ' + s.note) : null));
    }
    box.appendChild(d);
  }
}

function relations(box, data) {
  const list = data.relations || [];
  if (!list.length) { box.appendChild(h('div', { class: 'lb-empty' }, 'No tales of the peoples meeting one another are known to you.')); return; }
  for (const r of list) {
    const col = STANCE_COL[r.stance] || '#aaa';
    box.appendChild(h('div', { class: 'lb-card' },
      h('div', { class: 'lb-pair' }, h('span', { class: 'lb-swatch', style: { background: r.a_color || '#888' } }), h('b', {}, r.a_name),
        icon('scales', 'lb-quill'), h('span', { class: 'lb-swatch', style: { background: r.b_color || '#888' } }), h('b', {}, r.b_name),
        h('span', { class: 'lb-stance', style: { borderColor: col, color: col } }, STANCE_WORD[r.stance] || r.stance || ''),
        r.kind && r.kind !== r.stance ? h('span', { class: 'lb-tag' }, KIND_WORD[r.kind] || r.kind) : null, llmMark(r)),
      h('div', { class: 'lb-title' }, cap(r.title || '')),
      para(r.story)));
  }
}

function townCard(t) {
  const bits = [cap(t.kind || t.type || 'town')];
  if (t.civ) bits.push(t.civ);
  if (t.dist != null && !t.here) bits.push(t.dist < 1000 ? `${t.dist} m away` : `${(t.dist / 1000).toFixed(1)} km away`);
  return h('div', { class: 'lb-card' },
    h('div', { class: 'lb-pair' }, t.color ? h('span', { class: 'lb-swatch', style: { background: t.color } }) : null, h('b', {}, t.name),
      h('span', { class: 'lb-sub' }, bits.join(' · ')), t.here ? h('span', { class: 'lb-tag' }, 'you are here') : null,
      !t.here && t.visited ? h('span', { class: 'lb-tag' }, 'visited') : null, t.destroyed ? h('span', { class: 'lb-tag' }, 'ruins') : null, llmMark(t)),
    key('Its founding', 'sprout', llmMark(t, 'founding')), para(t.founding),
    key('What is told of it', 'scroll', llmMark(t, 'legend')), para(t.legend),
    t.landmark ? h('div', { class: 'lb-line' }, icon('pin', 'lb-quill'), ' ', h('b', {}, cap(t.landmark))) : null);
}

function towns(box, data, st) {
  const inp = h('input', { type: 'text', placeholder: 'Find a town by name...', value: st.q || '' });
  inp.addEventListener('keydown', (e) => e.stopPropagation());
  const note = h('div', { class: 'lb-note' });
  const list = h('div');
  box.appendChild(h('div', { class: 'lb-search' }, icon('locate'), inp));
  box.appendChild(note);
  box.appendChild(list);
  const show = (arr, q) => {
    clear(list);
    note.textContent = q ? `${arr.length} town${arr.length === 1 ? '' : 's'} named like "${q}"` : `The ${arr.length} nearest of the ${data.towns_known || 0} towns you know of`;
    if (!arr.length) list.appendChild(h('div', { class: 'lb-empty' }, 'No town you know of by that name.'));
    for (const t of arr) list.appendChild(townCard(t));
  };
  let n = 0;
  const search = async () => {
    const q = (st.q = inp.value.trim());
    const my = ++n;
    if (!q) { show(data.towns || [], ''); return; }
    try {
      const r = await apiGet('lore/book?part=towns&q=' + encodeURIComponent(q));
      if (my === n && list.isConnected) show(r.towns || [], q);
    } catch (e) { note.textContent = String(e.message); }
  };
  let tm = 0;
  inp.addEventListener('input', () => { clearTimeout(tm); tm = setTimeout(search, 250); });
  if (st.q) search(); else show(data.towns || [], '');
}

function lostAge(box, data) {
  const lost = data.lost_age || [], sites = data.sites || [];
  if (!lost.length && !sites.length) { box.appendChild(h('div', { class: 'lb-empty' }, 'No one remembers an age before the chronicle.')); return; }
  if (lost.length) box.appendChild(key('The peoples before memory', 'chronicle'));
  for (const p of lost) box.appendChild(h('div', { class: 'lb-card' },
    h('div', { class: 'lb-pair' }, h('b', {}, p.name), h('span', { class: 'lb-sub' }, `${p.start}–${p.end}`), p.fate ? h('span', { class: 'lb-tag' }, p.fate) : null),
    para(p.legend), p.heirs_note ? h('div', { class: 'lb-lead' }, p.heirs_note) : null));
  box.appendChild(key('Sites of the lost age found', 'ruin'));
  if (!sites.length) box.appendChild(h('div', { class: 'lb-empty' }, 'You have found none of their sites yet.'));
  for (const s of sites) box.appendChild(h('div', { class: 'lb-card' },
    h('div', { class: 'lb-pair' }, h('b', {}, cap(s.name)), s.builder ? h('span', { class: 'lb-sub' }, 'built by ' + s.builder) : null,
      s.by ? h('span', { class: 'lb-tag' }, 'found by ' + s.by) : null, llmMark(s)),
    para(s.legend)));
  if (data.sites_unfound) box.appendChild(h('div', { class: 'lb-note' }, `${data.sites_unfound} more site${data.sites_unfound === 1 ? '' : 's'} of the lost age wait${data.sites_unfound === 1 ? 's' : ''} to be found.`));
}

// a town's founding and its legend for the Journal's "This town" tab (null when the world has no lore of it)
export async function townLegend(id) {
  try {
    const r = await apiGet('lore/book?part=towns&town=' + encodeURIComponent(id));
    const t = (r.towns || [])[0];
    if (!t) return null;
    ensureStyle();
    return h('div', {}, key('Its founding', 'sprout', llmMark(t, 'founding')), para(t.founding), key('What is told of it', 'scroll', llmMark(t, 'legend')),
      para(t.legend), t.landmark ? h('div', { class: 'lb-line' }, icon('pin', 'lb-quill'), ' ', h('b', {}, cap(t.landmark))) : null);
  } catch (e) { return null; }
}
