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
const STANCE_COL = { allied: '#01febd', friendly: '#6bf0f9', neutral: '#a9adbc', wary: '#ffb84a', hostile: '#ff7a3c', war: '#ff3a5a' };
const STANCE_WORD = { allied: 'allies', friendly: 'friendly', neutral: 'at peace', wary: 'wary', hostile: 'hostile', war: 'at war' };
const KIND_WORD = { war: 'war', enemies: 'old enemies', rivals: 'rivals', reconciled: 'reconciled', kin: 'kin', partners: 'partners',
  neighbours: 'neighbours' };
const LLM_STOP = { unreachable: 'it did not answer', budget: 'it ran out of time', 'no tool use': 'it did not write in the way asked',
  'no language model': 'there was none' };

const STYLE = `
.lb-head { display: flex; align-items: stretch; gap: 5px; margin-bottom: 5px; }
.lb-intro { flex: 1; padding: 9px 13px 10px; background: var(--field); font: 500 14.5px/1.45 var(--font); color: #7dfbd8; }
.lb-badge { display: flex; align-items: center; gap: 8px; font: 500 12.5px/1.35 var(--font); padding: 7px 11px; color: #ffd08a; background: #2e1a02; max-width: 300px; }
.lb-badge .ri { width: 19px; height: 19px; flex: none; }
.lb-nav { display: flex; flex-wrap: wrap; gap: 4px; margin: 5px 0 6px; }
.lb-pill { display: inline-flex; align-items: center; gap: 7px; padding: 6px 12px 7px; cursor: pointer; font: 400 12.5px/1.1 var(--head); color: #4fc4a4; background: #001f17; border: 2px solid; border-color: var(--key-md) var(--key-lo); }
.lb-pill .ri { width: 18px; height: 18px; }
.lb-pill:hover { color: #c6fbff; border-color: var(--sel-hi) var(--sel) var(--sel); background: var(--sel-bg); }
.lb-pill.on { color: #dffbff; border-color: var(--sel-hi) var(--sel) var(--sel); background: linear-gradient(135deg, transparent calc(100% - 7px), var(--sel-hi) 0) var(--sel-bg); }
.lb-n { font: 400 11.5px/1 var(--head); padding: 2px 5px; color: var(--mint2); background: #000; }
.lb-empty { padding: 14px 12px; text-align: center; font: 500 13.5px/1.4 var(--font); color: #3f9d83; background: #00130e; }
details.lb-civ { margin-bottom: 3px; background: var(--field-lo); }
details.lb-civ > :not(summary) { margin-left: 14px; margin-right: 14px; }
details.lb-civ[open] { padding-bottom: 11px; }
details.lb-civ > summary { cursor: pointer; display: flex; align-items: center; gap: 10px; list-style: none; padding: 8px 12px 9px; }
details.lb-civ > summary:hover, details.lb-civ[open] > summary { background: var(--field); }
details.lb-civ > summary::-webkit-details-marker { display: none; }
details.lb-civ > summary .lb-chev { margin-left: auto; width: 16px; height: 16px; transition: transform .2s; }
details.lb-civ[open] > summary .lb-chev { transform: rotate(180deg); }
.lb-civ-name { font: 400 16px/1.2 var(--head); color: var(--mint); }
.lb-sub { color: #58bfa2; font: 500 13px/1.3 var(--font); }
.lb-lead { font: 500 14.5px/1.5 var(--font); color: #a6f7e0; margin: 8px 0 2px; }
.lb-k { display: flex; align-items: center; gap: 7px; font: 400 12.5px/1.2 var(--head); text-transform: uppercase; color: var(--mint2); margin: 11px 0 3px; }
.lb-k .ri { width: 17px; height: 17px; }
.lb-p, .lb-line { font: 500 14.5px/1.5 var(--font); color: #8df0d5; }
.lb-line { margin: 2px 0; }
.lb-line b { color: var(--mint); font-weight: 600; }
.lb-chips { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 5px; }
.lb-chip { font: 500 12.5px/1.45 var(--font); padding: 0 8px; color: #ff9fae; background: #2c040d; box-shadow: inset 0 0 0 1px #8a0a28; }
.lb-role { font: 400 11.5px/1 var(--head); color: #4fb397; margin-left: 7px; }
.lb-say { font: 500 14.5px/1.5 var(--font); color: #ffd99a; margin: 2px 0; }
.lb-say small { color: #58bfa2; font-size: 12.5px; }
.lb-card { padding: 9px 14px 11px; margin-bottom: 3px; background: var(--field-lo); }
.lb-pair { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.lb-pair b { font: 400 15px/1.2 var(--head); color: var(--mint); }
.lb-stance { font: 500 12.5px/1.45 var(--font); border: 1px solid; padding: 0 8px; background: #000; }
.lb-title { font: 400 15px/1.3 var(--head); color: #ffd99a; margin: 6px 0 2px; }
.lb-swatch { width: 14px; height: 14px; border: 1.5px solid #000; box-shadow: 0 0 0 1px #4a4c55; display: inline-block; flex: none; }
.lb-quill { width: 16px; height: 16px; flex: none; }
.lb-tag { font: 400 11.5px/1.3 var(--head); padding: 1px 7px 2px; color: var(--amber); background: #2e1a02; }
.lb-search { display: flex; gap: 8px; align-items: center; margin: 0 0 6px; }
.lb-search .ri { width: 22px; height: 22px; }
.lb-search input { flex: 1; }
.lb-note { color: #4fb397; font: 500 13px/1.4 var(--font); margin: 2px 0 6px; }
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
    const col = STANCE_COL[r.stance] || '#a9adbc';
    box.appendChild(h('div', { class: 'lb-card' },
      h('div', { class: 'lb-pair' }, h('span', { class: 'lb-swatch', style: { background: r.a_color || '#888' } }), h('b', {}, r.a_name),
        icon('trade', 'lb-quill'), h('span', { class: 'lb-swatch', style: { background: r.b_color || '#888' } }), h('b', {}, r.b_name),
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
  box.appendChild(h('div', { class: 'lb-search' }, icon('inspect'), inp));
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
