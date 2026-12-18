const R = {};
function guard(name, fn) { try { fn(); } catch (e) { R[name + '_ERR'] = String(e && e.stack || e).slice(0, 600); } }
// a pending control is still pressable: two clicks before the answer send two acts
guard('pending', () => {
  const g = makeGame();
  const P = openP(g, F.lab);
  P.setTab('machine', true); advance(0.2);
  live(P, { 'tray.take': [{ i: 0, k: 'chitin_plate', label: 'Chitin Plate', n: 3, en: true }] });
  const tw = P.widgets['tray.take'];
  const b = tw.el.querySelector('button');
  g.sent.length = 0;
  b.click(); b.click(); b.click();
  R.pending = { acts: acts(g).map((m) => [m.a, m.arg, m.rid]), pendingClass: tw.el.classList.contains('hv-pending'), disabled: b.disabled };
  closeAll();
});
// a plain button too
guard('button', () => {
  const g = makeGame();
  const P = openP(g, F.orrery);
  let id = null; for (const k in P.widgets) { const s = P.widgets[k].spec; if (s && s.type === 'button' && s.confirm === 'none' && s.cls === 'loot') { id = k; break; } }
  if (!id) for (const k in P.widgets) { const s = P.widgets[k].spec; if (s && s.type === 'button' && s.confirm !== 'arm' && s.confirm !== 'hold') { id = k; break; } }
  P.setTab(P.wtab[id], true); advance(0.2);
  live(P, { [id]: { en: true, why: null, cd: 0 } });
  const b = P.widgets[id].el.querySelector('button');
  g.sent.length = 0;
  b.click(); advance(0.15); P.tick(0.15); b.click();
  R.button = { id, acts: acts(g).map((m) => [m.a, m.rid]) };
  closeAll();
});
// meters carry no role (CONTROLS 5.5: gauges and meters role="meter")
guard('roles', () => {
  const g = makeGame();
  const P = openP(g, F.orrery);
  const meters = P.el.querySelectorAll('.hv-meter');
  R.roles = { meters: meters.length, meterRoles: meters.map((m) => m.getAttribute('role')), gaugeRoles: P.el.querySelectorAll('.hv-gauge').map((m) => m.getAttribute('role')) };
  closeAll();
});
console.log(JSON.stringify(R));
