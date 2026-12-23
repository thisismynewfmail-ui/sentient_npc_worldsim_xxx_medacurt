"""rv3: many cars at once, in real time, uneven frames, random reroutes, a plan sent again mid-trip. multi.py <worktree> <plans dir> [filter]"""
import sys, os, json, glob
root, pd = sys.argv[1:3]; os.chdir(root); sys.path.insert(0, root + '/tests'); sys.path.insert(0, root)
import test_hollow_decks as T
J = T.RUN_JS
a = J.index("// ---------------------------------------------------------------- 1. deck culling")
JS = r"""
out.m = G(() => {
  const r = {}, g2 = makeGame(), h2 = new Hollow(g2), C2 = h2.conduits, c2 = g2.camera; g2.hollow = h2; g2.admin.camOn = true;
  h2.onMsg(PLAN); c2.position.set(2000, 80, 3000); c2.updateMatrixWorld();
  const tick = (dt) => { h2.decks.update(c2); C2.update(dt, c2); };
  C2.buildNow(); tick(1 / 60);
  let net = C2.nets.get(PLAN.hive); const st = net.P.stations.map((s) => s.dev);
  let seed = 12345; const R = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
  const isSwell = (o) => !!o.material && o.material.name === 'hollow-matte-swell';
  const rest = net.grips.map((q) => q.pos.array.slice(q.at * 3, (q.at + q.n) * 3)), restN = net.grips.map((q) => q.nor.array.slice(q.at * 3, (q.at + q.n) * 3));

  // 60 frames a second, the goods trip and its way back, a trip as short as the server lets it (4 s) and a usual one (12 s)
  r.runs = [];
  const m4 = new THREE.Matrix4(), ax = new THREE.Vector3(), a1 = new THREE.Vector3();
  for (const [A, B, dur] of [[IX.a, IX.b, 12], [IX.b, IX.a, 12], [IX.a, IX.b, 4]]) {
    C2.caps.length = 0; tick(0); tick(0);
    h2.onFx({ kind: 'hollow_capsule', id: 'q', from: st[A], to: st[B], dur, cargo: 'goods' });
    const was = net.grips.map((q) => q.pos.array.slice(q.at * 3, (q.at + q.n) * 3)), o = { dur, grip: 0, gripAt: 0, nTurn: 0, turn: 0, maxOpen: 0, v: 0, drawn: 0, flick: 0 }; let had = false, s0 = 0, state = 0;
    const p = new THREE.Vector3(), len = C2.caps[0].path.len;
    for (let f = 0; f < 60 * (dur + 1); f++) {
      tick(1 / 60);
      const c = C2.caps[0], s = c ? CD.capPos(c, C2.time, p) : s0; o.v = Math.max(o.v, Math.abs(s - s0)); 
      net.grips.forEach((q, i) => { const P = q.pos.array, w = was[i]; for (let k = 0; k < q.n * 3; k += 3) { const j = q.at * 3 + k, d = Math.hypot(P[j] - w[k], P[j + 1] - w[k + 1], P[j + 2] - w[k + 2]); if (d > o.grip) { o.grip = d; o.gripAt = +s.toFixed(2); } w[k] = P[j]; w[k + 1] = P[j + 1]; w[k + 2] = P[j + 2]; } });
      s0 = s;
      const n = C2.capMesh.car.count; if (n !== state) { o.flick++; state = n; } o.drawn += n;
      if (n) { C2.capMesh.car.getMatrixAt(0, m4); a1.setFromMatrixColumn(m4, 2); if (had) o.turn = Math.max(o.turn, a1.angleTo(ax) * 57.3); ax.copy(a1); had = true; } else had = false;
    }
    for (const k of ['grip', 'turn', 'v']) o[k] = +o[k].toFixed(3); o.len = +len.toFixed(1); r.runs.push(o);
  }
  r.errN = C2.errors.length;
  return r;
});
console.log(JSON.stringify(out));
"""
T.judge = lambda res: print("  ", json.dumps(res["m"]))
for f in sorted(glob.glob(pd + "/*.json")):
    if len(sys.argv) > 3 and sys.argv[3] not in f: continue
    d = json.load(open(f)); nm = [s["name"] for s in d["stations"]]; ps=[s["dev"] for s in d["plan"]["stations"]]
    ix = {"a": ps.index(d["stations"][nm.index("spine_d3")]["dev"]), "b": ps.index(d["stations"][nm.index("fold")]["dev"])}
    print(os.path.basename(f), flush=True)
    T.RUN_JS = J[:a] + "const PLAN = %s, IX = %s;\n" % (json.dumps(d["plan"]), json.dumps(ix)) + JS
    T.main()
    if T.FAILS: print(T.FAILS[-1][:1500]); T.FAILS.clear()
