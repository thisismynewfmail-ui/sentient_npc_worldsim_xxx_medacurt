// The half of gate.py that runs in Node, after the client suite's tiny page: every open message of F opened, every widget looked
// for, every enabled control pressed once as a person would; what the panel sent is printed as one JSON line.
const res = { drawn: 0, missing: [], acts: [], warned: [] };
for (const m of F) {
  const g = makeGame();
  const Pn = openP(g, m);
  frames(Pn, 5);
  const ids = [];
  const walk = (ws) => { for (const w of ws || []) { if (!w) continue; ids.push(w.w); if (w.kids) walk(w.kids); } };
  walk(m.head);
  for (const t of m.tabs) if (t.id === m.tab) walk(t.kids);
  for (const id of ids) { if (Pn.widgets[id] && Pn.widgets[id].el) res.drawn++; else res.missing.push(m.tab + '/' + id); }
  const seen = [];
  const settle = () => { answerAll(Pn, g, 'nothing', false); advance(0.3); frames(Pn, 2); };
  for (const id of ids) {
    const w = Pn.widgets[id];
    if (!w || !w.el) continue;
    const n0 = acts(g).length;
    const lock = w.el.classList.contains('hv-lock-order') || w.submit;
    if (lock && w.submit) {
      for (const b of w.el.querySelectorAll('button.hv-ltog')) b.click();           // (an order lock: every toggle pressed once)
      w.submit();
    } else if (w.dragTo) {
      const v = m.vals[id];
      if (v && v.en) { w.dragTo(v.range[0] === v.cur ? v.range[1] : v.range[0]); w.release(); }
    } else {
      for (const b of w.el.querySelectorAll('button[data-a]')) {
        if (b.disabled) continue;
        const k = acts(g).length;
        if (b.querySelector('.hv-hold')) { b.dispatch('pointerdown', { button: 0 }); if (acts(g).length > k) { key(Pn.el, 'Escape'); } }
        if (acts(g).length === k) b.click();
        if (acts(g).length === k) b.click();                                         // (an arm key: the second press)
        settle();
      }
    }
    settle();
    for (const a of acts(g).slice(n0)) if (a.ph !== 'cancel' && a.ph !== 'up') seen.push({ a: a.a, slot: a.slot, arg: a.arg, ph: a.ph, w: id });
  }
  res.acts.push(seen);
  closeAll();
}
res.warned = warned.slice(0, 8);
console.log(JSON.stringify(res));
