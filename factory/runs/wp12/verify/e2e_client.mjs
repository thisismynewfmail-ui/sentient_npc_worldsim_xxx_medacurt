// ---------------------------------------------------------------- the verifier's end-to-end client (WP-12 x WP-11)
function readLine() {
  const bytes = []; const b = Buffer.alloc(1);
  for (;;) {
    let n = 0;
    try { n = fs.readSync(0, b, 0, 1, null); } catch (e) { if (e.code === 'EAGAIN') continue; throw e; }
    if (n === 0) break;
    if (b[0] === 10) break;
    bytes.push(b[0]);
  }
  return Buffer.from(bytes).toString('utf8');
}
function bridge(op, data) { process.stdout.write(JSON.stringify(Object.assign({ op }, data || {})) + '\n'); const r = JSON.parse(readLine()); if (r.error) LOGS.push('PYERR ' + op + ': ' + r.error); return r; }
const LOGS = [];
const TRACE = [];           // [client msg, [server replies]]
const g = makeGame();
g.notifies = [];
function panel() { return g.ui.win && g.ui.win.obj && g.ui.win.obj.kind === 'hdev' ? g.ui.win.obj : null; }
function route(m) {
  const P = panel();
  switch (m.t) {
    case 'hdev_open': if (P && P.samePos(m.pos)) P.refresh(m); else g.openWin(devicePanel(g, m)); break;
    case 'hdev_live': if (P) P.onLive(m); break;
    case 'hdev_result': if (P) P.onResult(m); break;
    case 'hdev_found': if (P) P.onFound(m); break;
    case 'hdev_presets': if (P) P.onPresets(m); break;
    case 'hdev_state': if (P) P.onState(m); break;
    case 'hdev_close': if (P && (!m.pos || P.samePos(m.pos))) g.ui.close(g.ui.win); break;
    case 'notify': g.notifies.push(m.text); break;
    default: LOGS.push('unrouted ' + m.t);
  }
}
function pump() {
  for (let k = 0; k < 8; k++) {
    const out = g.sent.splice(0);
    if (!out.length) return;
    const r = bridge('send', { msgs: out });
    for (const x of r.res || []) { TRACE.push([x.sent, x.got.map((y) => y.t + (y.code ? ':' + y.code : '') + (y.text && y.t === 'hdev_result' ? ' "' + y.text + '"' : ''))]); for (const y of x.got) route(y); }
  }
}
function wait(secs, step = 1 / 30) {
  let acc = 0, pumpAcc = 0;
  while (acc < secs - 1e-9) {
    advance(step); acc += step; pumpAcc += step;
    const P = panel(); if (P) P.tick(step);
    if (pumpAcc >= 0.1) { pumpAcc = 0; pump(); const r = bridge('advance', { secs: 0.1 }); for (const y of r.got || []) route(y); }
  }
  pump();
}
function openDev(kind, extra) {
  const r = bridge('near', { kind });
  g.player.pos = r.player.slice();
  g.link.send(Object.assign({ t: 'hdev_open', pos: r.pos }, extra || {}));
  pump();
  return panel();
}
const lastResult = () => { for (let i = TRACE.length - 1; i >= 0; i--) for (const s of TRACE[i][1]) if (s.startsWith('hdev_result')) return s; return null; };
const resultsOf = (pred) => TRACE.filter(([m]) => pred(m)).map(([m, got]) => [m.t + (m.a ? ':' + m.a : '') + (m.ph ? '/' + m.ph : ''), got.filter((s) => s.startsWith('hdev_result') || s.startsWith('hdev_found') || s.startsWith('hdev_presets'))]);
const OUTR = {};
function sec(name, fn) { const t0 = TRACE.length; try { OUTR[name] = fn() || {}; } catch (e) { OUTR[name] = { ERR: String(e && e.stack || e).slice(0, 900) }; } OUTR[name].trace = TRACE.slice(t0).map(([m, got]) => [JSON.stringify(m).slice(0, 200), got]); }

// ---- A. the Orrery: dial by keys, a sequence through, a hold
sec('orrery', () => {
  const P = openDev('orrery');
  const o = { sig: P.sig, tabs: P.tabIds, tab: P.tab, focus: P.focus };
  const d = P.widgets['d.gov'];
  const tr = d.el.querySelector('[role="slider"]');
  P.setTab(P.wtab['d.gov'], true); wait(0.2);
  tr.focus(); key(tr, 'ArrowDown'); key(tr, 'ArrowDown'); key(tr, 'Enter');
  pump(); wait(0.6);
  o.dialShown = d.shown();
  o.dialServer = bridge('state', { kind: 'orrery' }).p;
  // the sequence: clamp, ret, withdraw (hold 1 s), free
  const step = (i) => P.el.querySelector('[data-step="out.' + i + '"]');
  const keyBtn = (i) => { const s = step(i); return s ? s.querySelector('button') : null; };
  o.states0 = [0, 1, 2, 3].map((i) => step(i) && step(i).getAttribute('data-state'));
  keyBtn(0).click(); pump(); wait(0.6);
  o.states1 = [0, 1, 2, 3].map((i) => step(i) && step(i).getAttribute('data-state'));
  if (keyBtn(1)) { keyBtn(1).click(); pump(); wait(0.6); }
  o.states2 = [0, 1, 2, 3].map((i) => step(i) && step(i).getAttribute('data-state'));
  const wb = keyBtn(2);
  if (wb) {
    // an early release first
    wb.dispatch('pointerdown', { button: 0 }); pump(); wait(0.4); wb.dispatch('pointerup'); pump(); wait(0.3);
    o.early = P.resultEl.textContent;
    wb.dispatch('pointerdown', { button: 0 }); pump(); wait(1.3); wb.dispatch('pointerup'); pump(); wait(0.6);
    o.full = P.resultEl.textContent;
  }
  o.states3 = [0, 1, 2, 3].map((i) => step(i) && step(i).getAttribute('data-state'));
  o.proc = bridge('state', { kind: 'orrery' }).proc;
  // the loot key: take a flask
  const flask = P.el.querySelector('[data-a="flask"]');
  if (flask) { P.setTab(P.wtab['a.flask'] || 'tamper', true); wait(0.2); flask.click(); pump(); wait(0.3); o.flask = P.resultEl.textContent; }
  return o;
});

// ---- B. the laboratory: the five locks with the server's answers, tray, latch, phrases, a slot dial, a place
sec('lab', () => {
  const P = openDev('tk_lab', { tab: 'tamper' });
  const o = { tab: P.tab, focus: P.focus };
  wait(0.3);
  // match: set the rings to the answer by clicking the turn buttons
  const ans = bridge('answer', { kind: 'tk_lab', lock: 'grille' }).answer;
  o.matchAnswer = ans;
  const lk = P.widgets['lk.grille'];
  const cells = lk.el.querySelectorAll('.hv-lpcell');
  ans.forEach((a, j) => { const on = cells[j].querySelectorAll('button')[1]; for (let k = 0; k < a; k++) on.click(); });
  o.matchMine = lk.answer();
  lk.el.querySelector('button.hv-lsubmit').click(); pump(); wait(0.6);
  o.matchResult = P.resultEl.textContent; o.matchState = lk.el.getAttribute('data-state');
  // order
  const oans = bridge('answer', { kind: 'tk_lab', lock: 'seal' }).answer;
  o.orderAnswer = oans;
  const ol = P.widgets['lk.seal'];
  const togs = ol.el.querySelectorAll('button.hv-ltog');
  for (const i of oans) togs[i].click();
  ol.el.querySelector('button.hv-lsubmit').click(); pump(); wait(0.6);
  o.orderResult = P.resultEl.textContent; o.orderState = ol.el.getAttribute('data-state');
  // pins: change two pins in every row, keep two on, rows distinct
  const dl = P.widgets['lk.drum'];
  const pins = dl.el.querySelectorAll('button.hv-lpin');
  const rows = [[0, 1], [2, 3], [4, 5]];
  rows.forEach(([a, b], r) => { pins[r * 6 + a].click(); pins[r * 6 + b].click(); });
  o.pinsAnswer = dl.answer();
  dl.el.querySelector('button.hv-lsubmit').click(); pump(); wait(0.6);
  o.pinsResult = P.resultEl.textContent; o.pinsState = dl.el.getAttribute('data-state');
  // timing: press at the faintest moment by the client's own clock
  const tl = P.widgets['lk.loop'];
  let best = null;
  for (let i = 0; i < 160; i++) { wait(1 / 30); const op = Number(tl.el.querySelector('circle.hv-ltring').style.opacity); if (best === null || op < best.op - 1e-6) best = { op, i }; if (best && op > best.op + 0.05 && i > best.i + 2) break; }
  tl.el.querySelector('button.hv-lsubmit').click(); pump(); wait(0.5);
  o.timingResult = P.resultEl.textContent; o.timingState = tl.el.getAttribute('data-state');
  // a wrong match three times on a re-keyed lock is not possible here (the grille is open); try the seal again (open -> nothing)
  // the tamper sequence: crack the housing, then wait
  const s0 = P.el.querySelector('[data-step="tamp.0"] button');
  if (s0) { s0.click(); pump(); wait(0.6); o.tamp = [0, 1, 2].map((i) => P.el.querySelector('[data-step="tamp.' + i + '"]').getAttribute('data-state')); }
  // the machine tab: tray take, latch
  P.setTab('machine', true); wait(0.3);
  const take = P.el.querySelector('.hv-tray button[data-a="take"]');
  if (take) { take.click(); pump(); wait(0.4); o.take = P.resultEl.textContent; }
  const latch = P.el.querySelector('button.hv-latch');
  if (latch) { latch.click(); pump(); wait(0.6); o.latch = P.resultEl.textContent; o.latchOn = latch.classList.contains('on'); o.latchDisabled = latch.disabled; latch.click(); pump(); o.latchSecond = acts(g).length; }
  // the held tab: a phrase, the slot dial (grip), another place
  P.setTab('held', true); wait(0.3);
  const ph = P.el.querySelector('button.hv-phrase[data-a="speak"]');
  if (ph) { ph.click(); pump(); wait(0.3); o.phrase = P.resultEl.textContent; }
  const gr = P.widgets['d.grip'];
  if (gr) { const t = gr.el.querySelector('[role="slider"]'); t.focus(); key(t, 'Home'); key(t, 'Enter'); pump(); wait(0.6); o.gripShown = gr.shown(); o.gripResult = P.resultEl.textContent; o.gripServer = bridge('state', { kind: 'tk_lab' }).p; }
  const place = P.el.querySelector('.hv-place[data-slot="2"]');
  if (place) { place.click(); wait(0.4); o.focusAfter = P.focus; o.who = P.widgets['h.who'].el.textContent; }
  // the align lock is on the place (slot scope): submit as is
  const al = P.widgets['lk.set'];
  if (al) { P.setTab(P.wtab['lk.set'], true); wait(0.3); al.el.querySelector('button.hv-lsubmit').click(); pump(); wait(0.4); o.alignResult = P.resultEl.textContent; }
  // looks: a range dragged, presets saved, loaded, deleted, reset
  P.setTab('looks', true); wait(0.3);
  const r = P.el.querySelector('input[type="range"][data-k="beat"]');
  if (r) { r.dispatch('pointerdown'); r.value = '0.2'; r.dispatch('input'); wait(0.2); r.value = '0.8'; r.dispatch('input'); r.dispatch('change'); pump(); wait(0.4); o.cfgServer = bridge('state', { kind: 'tk_lab' }).cfg; }
  P.nameIn.value = 'Mine'; P.saveBtn.click(); pump(); wait(0.3);
  o.presetsAfterSave = P.presets.map((p) => p.name);
  P.presetSel.value = 'Mine'; P._presetButtons(); P.loadBtn.click(); pump(); wait(0.3);
  P.presetSel.value = 'Mine'; P._presetButtons(); P.delBtn.click(); pump(); wait(0.3);
  o.presetsAfterDelete = P.presets.map((p) => p.name);
  P.resetBtn.click(); pump(); wait(0.3);
  o.cfgAfterReset = bridge('state', { kind: 'tk_lab' }).cfg;
  o.notifies = g.notifies.slice();
  return o;
});

// ---- C. the census: find, a row verb, Mark
sec('census', () => {
  const P = openDev('tk_census', { tab: 'find' });
  const o = { tab: P.tab };
  const f = P.widgets.find;
  const input = f.el.querySelector('input');
  input.focus(); input.value = 'a'; input.dispatch('input'); key(input, 'Enter'); pump(); wait(0.4);
  o.oneLetter = f.el.querySelector('.hv-fstatus').textContent;
  const mb = f.el.querySelectorAll('button.hv-fmode')[2]; if (mb) { mb.click(); }
  wait(0.4); pump(); wait(0.3);
  o.kinStatus = f.el.querySelector('.hv-fstatus').textContent;
  const nb = f.el.querySelectorAll('button.hv-fmode')[0]; if (nb) nb.click();
  input.value = 'w_'; input.dispatch('input'); wait(0.5); pump(); wait(0.3);
  o.rows = f.el.querySelectorAll('[data-row]').map((r) => r.getAttribute('data-row'));
  o.status = f.el.querySelector('.hv-fstatus').textContent;
  const rowBtn = f.el.querySelector('[data-row] button[data-a]');
  if (rowBtn) { rowBtn.click(); pump(); wait(0.4); o.rowVerb = rowBtn.getAttribute('data-a'); o.rowResult = P.resultEl.textContent; }
  const mk = f.el.querySelector('[data-row] button[data-mark]');
  if (mk) { mk.click(); pump(); o.mark = TRACE.filter(([m]) => m.t === 'map_marker').map(([m]) => m).slice(-1); }
  return o;
});

// ---- D. the ward: a place by digit key, by click
sec('ward', () => {
  const P = openDev('tk_ward');
  const o = { slots: P.slots, focus0: P.focus, who0: P.widgets['h.who'] && P.widgets['h.who'].el.textContent };
  key(P.el, '4'); wait(0.4);
  o.focus1 = P.focus; o.who1 = P.widgets['h.who'] && P.widgets['h.who'].el.textContent;
  o.stale = Object.keys(P.widgets).filter((id) => P.widgets[id].el.classList.contains('hv-stale'));
  return o;
});

// every act the client sent and what the server answered
OUTR.allActs = TRACE.filter(([m]) => m.t === 'hdev_act' || m.t === 'hdev_find' || m.t === 'hdev_preset').map(([m, got]) => [m.t + ':' + (m.a || m.op || m.q) + (m.ph && m.ph !== 'tap' ? '/' + m.ph : '') + ' slot=' + m.slot + ' arg=' + JSON.stringify(m.arg), got.filter((s) => /^hdev_(result|found|presets)/.test(s)).join(' | ')]);
OUTR.badCodes = OUTR.allActs.filter(([, r]) => /:(bad|refused|stale)\b/.test(r));
OUTR.logs = LOGS.slice(0, 20);
OUTR.warned = warned.slice(0, 20);
bridge('done', { result: OUTR });
