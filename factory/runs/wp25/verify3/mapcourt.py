"""labels on every plan x deck x scale, and what the courtyard draws: mapcourt.py <worktree> <plans dir>"""
import sys, os, json, glob
root, pd = sys.argv[1:3]; os.chdir(root); sys.path.insert(0, root + '/tests'); sys.path.insert(0, root)
import test_hollow_decks as T
J = T.RUN_JS
a = J.index("// ---------------------------------------------------------------- 1. deck culling")
P = [json.load(open(f))["plan"] for f in sorted(glob.glob(pd + "/*.json"))]
T.RUN_JS = J[:a] + "const PL = %s;\n" % json.dumps(P) + r"""
const R = out.r = { drawings: 0, on: 0, unnamed: {}, runs: 0, court: [], errs: [] };
const lab = []; const gx = new Proxy({}, { get(t, k) { if (k in t) return t[k]; if (k === 'measureText') return (s) => ({ width: String(s).length * 6 }); if (k === 'fillText') return (s, x, y) => lab.push([String(s), x, y]); if (k === 'createRadialGradient') return () => ({ addColorStop() {} }); return () => {}; }, set(t, k, v) { t[k] = v; return true; } });
for (const m of PL) { const p = DK.cleanPlan(m);
  for (const deck of [1, 2, 3]) for (const sc of [0.6, 0.9, 1, 1.1, 1.3, 1.6, 2, 2.5, 3, 4, 6]) {
    const W = Object.assign(Object.create(MapWindow.prototype), { _deckHive: () => p, _deckOf: () => deck, scale: sc, deckEl: null, deckBtns: null }), mx = (p.ext[0] + p.ext[2]) / 2, mz = (p.ext[1] + p.ext[3]) / 2;
    lab.length = 0; W._drawDecks(gx, (x) => (x - mx) * sc + 400, (z) => (z - mz) * sc + 300, 800, 600); R.drawings++;
    const B = lab.map(([s, x, y]) => [s, x - s.length * 3, y - 8, x + s.length * 3, y + 2]);
    for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) if (B[i][1] < B[j][3] && B[i][3] > B[j][1] && B[i][2] < B[j][4] && B[i][4] > B[j][2]) R.on++;
    if (sc >= 0.9) { const T0 = new Set(); for (const s of DK.deckLayer(p, deck).stairs) T0.add(s.r.join() + '>' + s.to); const n = B.filter((b) => / to /.test(b[0])).length; R.runs += T0.size; R.unnamed[sc] = (R.unnamed[sc] || 0) + T0.size - n; }
  }
  // the courtyard, every 4 m over the hive's extent: how many cells draw something below, and those over the column alone
  const D = new DK.Decks({ camera: null, admin: null }); D.set ? D.set(m) : D.onPlan(m);
  const c = { position: { x: 0, y: 0, z: 0 } }; let on = 0, col = 0, n = 0, light = 0; const PR = [...D.plans.values()][0], cw = PR.wells.find((w) => w.id === 'column').box, lw = PR.wells.find((w) => w.id === 'light');
  for (let x = PR.ext[0]; x <= PR.ext[2]; x += 2) for (let z = PR.ext[1]; z <= PR.ext[3]; z += 2) { c.position.x = x + 0.5; c.position.y = PR.surf + 1.62; c.position.z = z + 0.5; D.update(c); n++; const s = PR.wells.filter((w) => w.seen).map((w) => w.id); if (s.length) on++; if (s.includes('column')) col++; if (s.includes('light')) light++; }
  R.court.push([n, on, col, light]);
}
console.log(JSON.stringify(out));
"""
T.judge = lambda r: print(json.dumps(r))
T.main()
print(T.FAILS)
