// ---------------------------------------------------------------- verifier probes (WP-12)
const R = {};
const rec = (k, v) => { R[k] = v; };
function guard(name, fn) { try { fn(); } catch (e) { rec(name + '_ERR', String(e && e.stack || e).slice(0, 800)); } }

// (a) a dial released after an echo queued during the drag: does the knob snap back to the old value before the server answers?
guard('a', () => {
  const g = makeGame();
  const P = openP(g, F.orrery);
  const dials = Object.keys(P.widgets).filter((id) => P.widgets[id].spec && P.widgets[id].spec.type === 'dial');
  const id = dials[0];
  const d = P.widgets[id];
  const spec = d.spec;
  const v0 = d.shown();
  const tab = P.wtab[id];
  P.setTab(tab, true); advance(0.2);
  const target = spec.dir < 0 ? (v0 + spec.lim) / 2 : (v0 + spec.lim) / 2;
  d.dragTo(target);
  const during = d.shown();
  // an echo with the old value arrives during the drag (queued)
  const cur = P.vals[id];
  live(P, { [id]: JSON.parse(JSON.stringify(cur)) });
  const afterEcho = d.shown();
  d.release();
  const sent = acts(g).filter((m) => m.a === 'dial');
  frames(P, 2);
  const afterRelease = d.shown();
  rec('a', { id, v0, target, during, afterEcho, sentArg: sent.map((m) => m.arg), afterReleaseFrames: afterRelease, snappedBack: Math.abs(afterRelease - v0) < 1e-9 && Math.abs(during - v0) > 1e-9 });
  closeAll();
});

// (b) an armed key that the server disables and enables again within 3 s: does one click act?
guard('b', () => {
  const g = makeGame();
  const P = openP(g, F.lab);
  let id = null;
  for (const k in P.widgets) { const s = P.widgets[k].spec; if (s && s.type === 'button' && s.confirm === 'arm') { id = k; break; } }
  if (!id) { rec('b', 'no arm button in lab fixture'); return; }
  const w = P.widgets[id];
  P.setTab(P.wtab[id], true); advance(0.2);
  const btn = w.el.querySelector('button');
  const enable = (en) => live(P, { [id]: { en, why: en ? null : 'Not now.', cd: 0 } }, P.focus);
  enable(true);
  g.sent.length = 0;
  btn.click();                   // arms
  const armed1 = btn.classList.contains('armed');
  enable(false);                 // the server takes it away
  frames(P, 30);                 // 0.5 s
  const armedWhileDisabled = btn.classList.contains('armed');
  enable(true);                  // and offers it again
  frames(P, 30);
  btn.click();                   // one click
  const sentActs = acts(g).filter((m) => m.a === w.spec.a);
  rec('b', { id, a: w.spec.a, armed1, armedWhileDisabled, oneClickActed: sentActs.length > 0 });
  closeAll();
});

// (c) widget ids that name Object.prototype members, and a __proto__ key in vals
guard('c', () => {
  const g = makeGame();
  const m = clone(F.census);
  m.tabs[0].kids.push({ w: 'constructor', type: 'note', label: 'C' }, { w: 'tostring', type: 'note', label: 'T' }, { w: 'valueOf', type: 'note' }, { w: 'hasownproperty', type: 'note', label: 'H' });
  const P = openP(g, m);
  const vals = JSON.parse('{"constructor": "hello", "__proto__": {"toll": {"v": 1}}, "hasOwnProperty": 3, "isPrototypeOf": "x"}');
  let threw = null;
  try { live(P, vals); frames(P, 3); } catch (e) { threw = String(e); }
  const cons = P.el.querySelector('[data-w="constructor"]');
  rec('c', { threw, consDrawn: !!cons, consText: cons ? cons.textContent : null, consRegistered: Object.prototype.hasOwnProperty.call(P.widgets, 'constructor'),
    valsProtoPolluted: Object.getPrototypeOf(P.vals) !== Object.prototype, warned: warned.slice(-5) });
  closeAll();
});

// (d) a hold in progress, then the tab switched with ]
guard('d', () => {
  const g = makeGame();
  const P = openP(g, F.orrery);
  let id = null;
  for (const k in P.widgets) { const s = P.widgets[k].spec; if (s && s.type === 'button' && s.confirm === 'hold') { id = k; break; } }
  if (!id) { rec('d', 'no hold button'); return; }
  P.setTab(P.wtab[id], true); advance(0.2);
  const w = P.widgets[id];
  live(P, { [id]: { en: true, why: null, cd: 0 } }, P.focus);
  const btn = w.el.querySelector('button');
  g.sent.length = 0;
  btn.dispatch('pointerdown', { button: 0 });
  frames(P, 20);
  const tabBefore = P.tab;
  key(P.el, ']');
  frames(P, 20);
  const holdAfterTab = !!P.hold;
  const sentDuring = acts(g).map((x) => x.ph);
  btn.dispatch('pointerup');
  frames(P, 2);
  rec('d', { id, tabBefore, tabAfter: P.tab, holdAfterTab, sentDuring, sentAll: acts(g).map((x) => x.ph), focusSent: acts(g, 'hdev_focus').map((x) => x.tab) });
  closeAll();
});

// (e) messages for another device are ignored; (f) dispose removes the window listener
guard('e', () => {
  const g = makeGame();
  const P = openP(g, F.orrery);
  const nCap0 = (WIN.on['keydown:capture'] || []).length;
  const before = JSON.stringify(P.vals);
  P.onLive({ t: 'hdev_live', pos: [P.pos[0] + 1, P.pos[1], P.pos[2]], sig: P.sig, vals: { draw: 999 } });
  P.onResult({ t: 'hdev_result', pos: [P.pos[0] + 1, P.pos[1], P.pos[2]], rid: 1, code: 'ok', text: 'OTHER' });
  const res = P.resultEl.textContent;
  P.dispose();
  const nCap1 = (WIN.on['keydown:capture'] || []).length;
  rec('e', { ignoredLive: JSON.stringify(P.vals) === before, resultShown: res, capBefore: nCap0, capAfter: nCap1, closeSent: acts(g, 'hdev_close').length });
  OPEN.splice(0);
});

// (g) find: typing fast and pressing Enter quickly - never more than 4 a second
guard('g', () => {
  const g = makeGame();
  const P = openP(g, F.census);
  P.setTab('find', true); advance(0.2);
  const f = P.widgets.find;
  const input = f.el.querySelector('input');
  input.focus();
  for (let i = 0; i < 12; i++) { input.value = 'ma' + 'r'.repeat(i); input.dispatch('input'); key(input, 'Enter'); advance(0.05); }
  const t0 = acts(g, 'hdev_find').length;
  advance(2);
  const finds = acts(g, 'hdev_find');
  // count the max in any 1-second window: we only have ordering, so measure by NOW stamps recorded? approximate: total in first 0.6 s
  rec('g', { inFirst600ms: t0, total: finds.length, last: finds.slice(-1) });
  closeAll();
});

// (h) junk value fuzz with fresh seeds on every widget of every fixture, plus random hdev_result/found/presets junk
guard('h', () => {
  let seed = 0x5eed1234;
  const rnd = () => { seed ^= seed << 13; seed >>>= 0; seed ^= seed >>> 17; seed ^= seed << 5; seed >>>= 0; return seed / 4294967296; };
  const junkV = () => {
    const pool = [null, undefined, NaN, Infinity, -Infinity, -0, 0, 1e308, -1e308, '', 'x'.repeat(5000), '<b>x</b>', [], [NaN], [[[]]], {}, { v: NaN, h: 'yes' },
      { v: { v: { v: 1 } }, t: 7 }, { all: 'x' }, { add: [NaN, {}, 'x'] }, { all: new Array(5000).fill(0.5) }, { st: 'out', until: -5, tries: 1e9, clue: [99, -1, 'a'] },
      { cur: 'a', range: ['x', null], en: 'yes' }, { cur: 0.5, range: [0.9, 0.1], en: true }, { pts: [[NaN, 1], ['a']], now: 'x' }, { e: { x: Infinity }, n: { y: 99 }, tok: [{ id: 1 }, { id: 'a', e: 'zz' }] },
      { hr: 'fast', bp: ['a', 'b'], failing: { x: 1 } }, true, false, 7, -3.5, Symbol ? 'sym' : 's', { name: 42, for: [], doing: {} }, [null, { name: 'A', tone: 99, f: 'x' }],
      { cells: 'x', V: 'v' }, { angle: NaN, cells: [1, null, 'a'] }];
    return pool[Math.floor(rnd() * pool.length)];
  };
  const errs = [];
  for (const key_ of Object.keys(F)) {
    const g = makeGame();
    const P = openP(g, F[key_]);
    const ids = Object.keys(P.widgets);
    for (let round = 0; round < 60; round++) {
      for (const t of P.tabIds) P.setTab(t, false);
      const vals = {};
      for (const id of ids) if (rnd() < 0.5) vals[id] = junkV();
      try { live(P, vals, rnd() < 0.5 ? P.focus : 99); frames(P, 2); } catch (e) { errs.push(key_ + ' live: ' + e); }
      try { P.onResult({ pos: P.pos.slice(), rid: Math.floor(rnd() * 5), code: junkV(), text: junkV(), need: junkV(), a: junkV() }); } catch (e) { errs.push(key_ + ' result: ' + e); }
      try { P.onFound({ pos: P.pos.slice(), rid: junkV(), rows: [junkV(), { band: 'b1', name: junkV(), pos: junkV(), acts: junkV() }], page: junkV(), pages: junkV(), total: junkV() }); } catch (e) { errs.push(key_ + ' found: ' + e); }
      try { P.onPresets({ kind: P.dkind, list: [junkV(), { name: 'n', builtin: junkV(), cfg: junkV() }] }); } catch (e) { errs.push(key_ + ' presets: ' + e); }
      try { P.onState({ pos: P.pos.slice(), tile: { cfg: junkV() } }); } catch (e) { errs.push(key_ + ' state: ' + e); }
      try { const m = clone(F[key_]); m.refresh = true; m.vals = {}; for (const id of ids) if (rnd() < 0.3) m.vals[id] = junkV(); m.focus = junkV(); m.tab = junkV(); m.cfg = junkV(); m.presets = junkV(); P.refresh(m); } catch (e) { errs.push(key_ + ' refresh: ' + e); }
    }
    closeAll();
  }
  rec('h', { errs: errs.slice(0, 10), n: errs.length });
});

console.log(JSON.stringify(R));
