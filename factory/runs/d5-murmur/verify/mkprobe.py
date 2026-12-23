"""Copies the devices gallery and swaps G.sheet for a sheet of the murmur's states, women and Looks."""
import sys
src, dst = sys.argv[1:3]
s = open(src).read()
a = s.index("  G.sheet = async (kind) => {")
b = s.index("  // ---------------------------------------------------------------------------------------------- rows of a batched kind")
new = r'''
  G.sheet = async (kind) => {
    const M = meta[kind], so = sites[kind].occ, ao = [so.x, so.y, so.z];
    const [up, dist, el, az, az2] = M.view, dt = M.detail;
    const info = { kind, tier: M.tier, v1: M.v1, stub: M.stub, batch: M.batch, budget: M.budget, lod: M.lod, cells: [], notes: [] };
    const cells = [], add = (c, label) => { cells.push({ c, label }); info.cells.push({ label, bad: false }); };
    const mid = midOf(so, up), P0 = people.find((e) => e.raw && e.raw.at[0] === so.x && e.raw.at[2] === so.z);
    const base = data.women[0].app;
    const L0 = __LOOKS__;
    const wear = (h, lk) => { // another woman in the seat
      const app = Object.assign({}, base, L0[lk] || {}, { h });
      P0.obj.remove(P0.model.group); P0.model = new PM.HumanModel(app); P0.obj.add(P0.model.group); P0.model.group.visible = true;
    };
    const hold = (m, o = {}) => { P0.raw = Object.assign({}, P0.raw, { m, sg: 0, sa: 0.1, cw: 0, rs: 0 }, o); P0.last.hold = P0.raw; };
    const st = (o) => setTile(ao, { st: Object.assign({ ph: 3, hope: 0.1, cut: 0, say: 4 }, o) });
    let ph = 3; const phrase = (o = {}) => { ph++; st(Object.assign({ ph }, o)); };
    const cell = (label, n, view, nite, o) => { setLight(nite); add(shot(view[0], view[1], view[2], view[3], n), label); };
    const V1 = [mid, dist * 0.8, az, el], VD = [[so.x + 0.5 + dt[0], so.y + dt[1], so.z + 0.5 + dt[2]], dt[3] * 1.25, dt[4], dt[5]];
    const FR = [[so.x + 0.42, so.y + 1.25, so.z + 0.2], 2.6, 0.0, 0.08], SIDE = [[so.x + 0.42, so.y + 0.95, so.z + 0.2], 2.7, 1.45, 0.12], LOW = [[so.x + 0.42, so.y + 0.6, so.z + 0.0], 2.0, 0.55, 0.25];
    const SHEET = '__SHEET__';
    if (SHEET === 'states') {
      hold('speak'); st({}); cell('speak, between phrases, night', 60, V1, true);
      phrase(); cell('a phrase, 0.4 s after', 12, V1, true); cell('a phrase, 1.2 s after', 24, V1, true);
      hold('silence'); st({ hope: 0, ph, say: 0 }); cell('SILENT (no phrase), night', 150, V1, true);
      hold('calm', { rs: 1 }); st({ ph, say: 0 }); cell('AT REST (rs 1), night', 150, V1, true); cell('AT REST, day', 10, FR, false);
      hold('speak', { cw: 1 }); st({ ph, say: 0 }); cell('COWL UP (cw 1), night', 150, V1, true); cell('COWL UP, day', 10, FR, false);
      hold('speak'); st({ hope: 1, ph }); phrase({ hope: 1 }); cell('hope 1, a phrase, night', 40, V1, true);
      st({ cut: 7, ph }); cell('all three veins cut, night', 120, V1, true);
      st({ on: false, ph, cut: 0 }); cell('SWITCHED OFF (st.on false), occupied, night', 150, V1, true);
      st({ ph, cut: 0 }); setTile(ao, { pw: 0.05 }); cell('power 0.05, night', 90, V1, true); setTile(ao, { pw: 0.85 });
      setTile(ao, { cfg: { glow: '#5dff8a', lk_hue: '#ff3030' } }); cell('Looks: lk_hue red', 90, V1, true);
      setTile(ao, { cfg: { glow: '#5dff8a', vein: '#ff3030' } }); cell('Looks: vein red', 90, V1, true);
    } else if (SHEET === 'fit') {
      hold('speak'); st({});
      for (const [h, lk] of [[1.5, 'long skirt'], [1.67, 'long skirt'], [1.92, 'broad and long-haired']]) {
        wear(h, lk);
        hold('speak'); cell(h + ' ' + lk + ' speak, front', 60, FR, false);
        cell(h + ' ' + lk + ' speak, her right side', 10, SIDE, false);
        cell(h + ' ' + lk + ' speak, legs', 10, LOW, false);
        hold('struggle', { sg: 1 }); cell(h + ' ' + lk + ' struggle', 50, FR, false);
      }
    } else if (SHEET === 'moods') {
      wear(1.67, 'long skirt');
      const E = [['panic', 0.8, 'scared'], ['despair', 0, 'sad'], ['silence', 0, 'angry'], ['defiant', 0, 'neutral'], ['listen', 0, 'neutral'], ['sag', 0, 'sad'], ['watch', 0, 'surprised'], ['struggle', 1, 'scared']];
      for (const [m, sg, ex] of E) { st({ say: m === 'silence' ? 0 : m === 'panic' ? 4 : 2 }); hold(m, { sg, sa: m === 'sag' || m === 'despair' ? 1 : 0.1 }); P0.last.expr = [ex, 0.8]; cell(m + ' / ' + ex, 60, FR, false); }
      hold('speak'); P0.last.expr = ['neutral', 0]; cell('from behind, day', 40, [mid, 4.2, 2.6, 0.2], false); cell('from her left, day', 10, [mid, 4.2, -1.3, 0.1], false);
      cell('from above, day', 10, [mid, 4.2, 0.4, 1.0], false); cell('straight front, day', 10, [mid, 4.4, 0, 0.05], false);
    }
    if (SHEET === 'far') {
      const se = sites[kind].emp, dev = (q) => D.devAt(q.x, q.y, q.z), at = (q) => [q.x + 0.5, q.y + 1.5, q.z + 0.5], L = dev(so).lodR, far = (L.any + L.imp) / 2;
      const c = (label, q, d) => { shot(at(q), d, 0, 0.02, 90); const b = dev(q); cell(label + ' ' + d.toFixed(0) + ' m, tier ' + b.tierN + ', far lights ' + Array.from(b.bk).map((x) => x.toFixed(2)).join(' '), 30, [at(q), d, 0, 0.02], true); };
      hold('speak'); st({}); c('speaking', so, far); st({ say: 2 }); c('half a voice', so, far); hold('silence'); st({ say: 0, hope: 0 }); c('SILENT', so, far);
      st({ on: false, say: 0 }); c('SWITCHED OFF', so, far); c('EMPTY', se, far); st({}); hold('speak'); c('speaking', so, L.any - 6);
    }
    if (SHEET === 'look') {
      const se = sites[kind].emp, em = [se.x + 0.42, se.y + 1.5, se.z + 0.3], om = [so.x + 0.42, so.y + 1.5, so.z + 0.3];
      cell('EMPTY front, day', 60, [em, 3.6, 0, 0.05], false); cell('EMPTY front, night', 40, [em, 3.6, 0, 0.05], true); cell('EMPTY close seat, day', 20, [[se.x + 0.42, se.y + 0.8, se.z + 0.3], 2, 0.3, 0.5], false);
      hold('speak'); st({ hope: 1 }); cell('hope 1 front, day', 120, [om, 3.6, 0, 0.05], false); cell('hope 1 front, night', 40, [om, 3.6, 0, 0.05], true);
      st({}); cell('player eye height 2.5 m, night', 60, [[so.x + 0.4, so.y + 1.3, so.z + 0.2], 3, 0.15, 0.05], true);
      cell('cuff, day', 40, [[so.x + 0.72, so.y + 1.05, so.z + 0.1], 0.9, 0.5, 0.3], false); cell('horn mouth and script from her eye', 20, [[so.x + 0.25, so.y + 1.35, so.z - 0.3], 1.2, 2.6, 0.35], true);
      cell('plinth and root, day', 10, [[so.x, so.y + 0.35, so.z + 0.3], 1.9, -0.35, 0.3], false);
    }
    return { png: sheet(cells, 3), info, cols: 3, rows: Math.ceil(cells.length / 3), cw: W, ch: Hh, labels: cells.map((c) => c.label) };
  };

'''
looks = open(sys.argv[4]).read()
s = s[:a] + new.replace("__SHEET__", sys.argv[3]).replace("__LOOKS__", looks) + s[b:]
open(dst, "w").write(s)
