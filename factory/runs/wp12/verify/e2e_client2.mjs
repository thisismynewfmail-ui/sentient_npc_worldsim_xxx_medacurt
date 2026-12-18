// ---------------------------------------------------------------- end-to-end, part 2: wrong locks, find rows, tray, sequences
function readLine() {
  const bytes = []; const b = Buffer.alloc(1);
  for (;;) { let n = 0; try { n = fs.readSync(0, b, 0, 1, null); } catch (e) { if (e.code === 'EAGAIN') continue; throw e; } if (n === 0 || b[0] === 10) break; bytes.push(b[0]); }
  return Buffer.from(bytes).toString('utf8');
}
const LOGS = [], TRACE = [];
function bridge(op, data) { process.stdout.write(JSON.stringify(Object.assign({ op }, data || {})) + '\n'); const r = JSON.parse(readLine()); if (r.error) LOGS.push('PYERR ' + op + ': ' + r.error); return r; }
const g = makeGame(); g.notifies = [];
function panel() { return g.ui.win && g.ui.win.obj && g.ui.win.obj.kind === 'hdev' ? g.ui.win.obj : null; }
function route(m) {
  const P = panel();
  switch (m.t) {
    case 'hdev_open': if (P && P.samePos(m.pos)) P.refresh(m); else g.openWin(devicePanel(g, m)); break;
    case 'hdev_live': if (P) P.onLive(m); break; case 'hdev_result': if (P) P.onResult(m); break;
    case 'hdev_found': if (P) P.onFound(m); break; case 'hdev_presets': if (P) P.onPresets(m); break;
    case 'hdev_state': if (P) P.onState(m); break; case 'hdev_close': if (P) g.ui.close(g.ui.win); break;
    case 'notify': g.notifies.push(m.text); break; default: LOGS.push('unrouted ' + m.t);
  }
}
function pump() { for (let k = 0; k < 8; k++) { const out = g.sent.splice(0); if (!out.length) return; const r = bridge('send', { msgs: out }); for (const x of r.res || []) { TRACE.push([x.sent, x.got.map((y) => y.t + (y.code ? ':' + y.code : '') + (y.text && y.t === 'hdev_result' ? ' "' + y.text + '"' : ''))]); for (const y of x.got) route(y); } } }
function wait(secs, step = 1 / 30) { let acc = 0, pa = 0; while (acc < secs - 1e-9) { advance(step); acc += step; pa += step; const P = panel(); if (P) P.tick(step); if (pa >= 0.1) { pa = 0; pump(); const r = bridge('advance', { secs: 0.1 }); for (const y of r.got || []) route(y); } } pump(); }
function openDev(kind, extra) { const r = bridge('near', { kind }); g.player.pos = r.player.slice(); g.link.send(Object.assign({ t: 'hdev_open', pos: r.pos }, extra || {})); pump(); return panel(); }
const sub = (el, sel) => { const out = []; for (const x of el.all()) if (x.matches(sel)) out.push(x); return out; };
const OUTR = {};
function sec(name, fn) { const t0 = TRACE.length; try { OUTR[name] = fn() || {}; } catch (e) { OUTR[name] = { ERR: String(e && e.stack || e).slice(0, 900) }; } }

sec('locks_wrong', () => {
  const P = openDev('tk_lab', { tab: 'tamper' });
  wait(0.3);
  const ans = bridge('answer', { kind: 'tk_lab', lock: 'grille' }).answer;
  const lk = P.widgets['lk.grille'];
  const wrong = ans.map((a) => (a + 1) % 6);
  const cells = lk.el.querySelectorAll('.hv-lpcell');
  wrong.forEach((a, j) => { const on = cells[j].querySelectorAll('button')[1]; for (let k = 0; k < a; k++) on.click(); });
  const o = { wrong, mine: lk.answer(), states: [], results: [] };
  for (let i = 0; i < 4; i++) { const b = lk.el.querySelector('button.hv-lsubmit'); o.disabledBefore = b.disabled; b.click(); pump(); wait(0.4); o.results.push(P.resultEl.textContent); o.states.push(lk.el.getAttribute('data-state') + ' / ' + lk.el.querySelector('.hv-lstatus').textContent); }
  wait(31);
  o.after30 = lk.el.getAttribute('data-state') + ' / ' + lk.el.querySelector('.hv-lstatus').textContent;
  return o;
});

sec('tamper', () => {
  const P = panel();
  P.setTab('tamper', true); wait(0.3);
  const o = {};
  const stepKey = (i) => { const s = P.el.querySelector('[data-step="tamp.' + i + '"]'); return s ? sub(s, 'button')[0] : null; };
  const states = () => [0, 1, 2].map((i) => P.el.querySelector('[data-step="tamp.' + i + '"]').getAttribute('data-state'));
  o.s0 = states();
  stepKey(0).click(); pump(); wait(0.6);
  o.s1 = states();
  // the auto step runs until the vent: the hive's work (none here) - the hold step stays locked
  const k2 = stepKey(2);
  o.k2disabled = k2 ? k2.disabled : null;
  // the sigil key (needs a hive sigil; hold 1 s)
  const sig = P.el.querySelector('[data-a="sigil"]');
  if (sig) { sig.dispatch('pointerdown', { button: 0 }); pump(); wait(1.2); sig.dispatch('pointerup'); pump(); wait(0.3); o.sigil = P.resultEl.textContent; }
  const prise = P.el.querySelector('[data-a="prise"]');
  if (prise) { prise.dispatch('pointerdown', { button: 0 }); pump(); wait(1.2); prise.dispatch('pointerup'); pump(); wait(0.3); o.prise = P.resultEl.textContent; o.priseDisabled = prise.disabled; }
  const bleed = P.el.querySelector('[data-a="bleed"]');
  if (bleed) { o.bleedDisabled = bleed.disabled; o.bleedWhy = bleed.parentNode && bleed.parentNode.parentNode ? bleed.parentNode.parentNode.textContent : ''; }
  return o;
});

sec('machine', () => {
  const P = panel();
  P.setTab('machine', true); wait(0.4);
  const o = {};
  const tray = P.widgets['tray.take'] || P.widgets['a.take'];
  o.trayId = Object.keys(P.widgets).filter((k) => P.widgets[k].spec && P.widgets[k].spec.type === 'tray');
  const tw = P.widgets[o.trayId[0]];
  const take = tw ? sub(tw.el, 'button')[0] : null;
  if (take) { o.takeDisabled = take.disabled; take.click(); pump(); wait(0.4); o.take = P.resultEl.textContent; o.rowsAfter = sub(tw.el, '[data-row]').length; o.inv = bridge('state', { kind: 'tk_lab' }).inv; }
  const cell = P.el.querySelector('[data-a="cell"]');
  o.cellTab = P.wtab['a.cell'];
  return o;
});

sec('census', () => {
  const names = bridge('names').names;
  const P = openDev('tk_census', { tab: 'find' });
  const f = P.widgets.find;
  const input = f.el.querySelector('input');
  const o = { names };
  input.focus(); input.value = names[0].slice(0, 3); input.dispatch('input'); key(input, 'Enter'); pump(); wait(0.4);
  const rows = sub(f.el, '[data-row]');
  o.rows = rows.map((r) => r.getAttribute('data-row') + ': ' + r.textContent.slice(0, 80));
  o.status = f.el.querySelector('.hv-fstatus').textContent;
  for (const r of rows) {
    const vb = sub(r, 'button[data-a]')[0];
    if (vb) { o.rowVerb = vb.getAttribute('data-a') + ' ' + vb.textContent; vb.click(); pump(); wait(0.4); o.rowResult = P.resultEl.textContent; break; }
  }
  const mk = rows.length ? sub(rows[0], 'button[data-mark]')[0] : null;
  if (mk) { mk.click(); o.mark = g.sent.filter((m) => m.t === 'map_marker').slice(-1); pump(); }
  // the row keys by keyboard: ArrowDown into the rows, M marks
  key(input, 'ArrowDown'); const r0 = rows[0]; if (r0) { key(r0, 'm'); }
  o.markByKey = TRACE.filter(([m]) => m.t === 'map_marker').length;
  // town and kin
  sub(f.el, 'button[data-mode="town"]')[0].click(); input.value = 't'; key(input, 'Enter'); pump(); wait(0.4);
  o.town1 = f.el.querySelector('.hv-fstatus').textContent;
  sub(f.el, 'button[data-mode="kin"]')[0].click(); input.value = names[0].split(' ')[0]; key(input, 'Enter'); pump(); wait(0.4);
  o.kin = f.el.querySelector('.hv-fstatus').textContent + ' rows=' + sub(f.el, '[data-row]').length;
  return o;
});

OUTR.allActs = TRACE.filter(([m]) => /hdev_(act|find|preset)|map_marker/.test(m.t)).map(([m, got]) => [m.t + ':' + (m.a || m.op || m.q || '') + (m.ph && m.ph !== 'tap' ? '/' + m.ph : '') + ' slot=' + m.slot + ' arg=' + JSON.stringify(m.arg), got.filter((s) => /^hdev_(result|found|presets)/.test(s)).join(' | ')]);
OUTR.badCodes = OUTR.allActs.filter(([, r]) => /:(bad|refused|stale)\b/.test(r));
OUTR.logs = LOGS.slice(0, 20); OUTR.warned = warned.slice(0, 20); OUTR.notifies = g.notifies;
bridge('done', { result: OUTR });
