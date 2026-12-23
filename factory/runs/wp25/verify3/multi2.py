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
  let pts = null; const m4 = new THREE.Matrix4(), v = new THREE.Vector3();
  Object.assign(r, { frames: 0, cars: 0, shows: 0, bad: [], rows: 0, rowsCap: 0, nan: 0, maxCaps: 0, replans: 0, tightest: 0 });
  const look = (tag) => {
    const S = trisOf(C2.group, isSwell); r.frames++;
    for (const x of S) if (!(x === x)) { r.nan++; break; }
    for (const s of net.swell) if (s) r.rows = Math.max(r.rows, s.n);
    if (!pts && C2.capMesh) { const g = C2.capMesh.car.geometry, q = g.attributes.position, ix = g.index; pts = []; for (let i = 0; i < q.count; i++) pts.push([q.getX(i), q.getY(i), q.getZ(i)]); }
    const n = C2.capMesh ? C2.capMesh.car.count : 0; r.maxCaps = Math.max(r.maxCaps, n);
    for (let k = 0; k < n; k++) { C2.capMesh.car.getMatrixAt(k, m4); for (const e of m4.elements) if (!(e === e)) r.nan++; r.cars++; const s = shows(pts, m4.clone().invert(), S); if (s) { r.shows++; if (r.bad.length < 6) r.bad.push([tag, k, s, C2.caps.length]); } }
  };
  // A: eight cars one behind the other in the same tube, held 0.4 .. 2 m apart
  for (const gap of [0.4]) {
    C2.caps.length = 0;
    for (let k = 0; k < 8; k++) h2.onFx({ kind: 'hollow_capsule', id: 'a' + k, from: st[IX.a], to: st[IX.b], dur: 10, cargo: 'goods' });
    const L = C2.caps[0].path.len, inv = (u) => { let a = 0, b = 1; for (let i = 0; i < 36; i++) { const m = (a + b) / 2; if (CD.ease(m) < u) a = m; else b = m; } return (a + b) / 2; };
    for (let s = 0; s < L - gap * 7; s += 1.7) { C2.caps.forEach((c, k) => { c.t0 = C2.time - inv((s + k * gap) / L) * c.dur; c.amp = 1; }); tick(0); look('train' + gap + '@' + s.toFixed(1)); }
  }
  // B: real time: trips set off at random, rerouted at random, uneven frames, the plan sent again now and then
  C2.caps.length = 0; tick(0); let id = 0;
  for (let f = 0; f < 1300; f++) {
    if (R() < 0.03 && C2.caps.length < 8) { const x = Math.floor(R() * st.length); let y = Math.floor(R() * st.length); if (y === x) y = (y + 1) % st.length; h2.onFx({ kind: 'hollow_capsule', id: 'b' + id++, from: st[x], to: st[y], dur: 4 + R() * 10, cargo: 'goods', nid: 'n' + id }); }
    if (R() < 0.03 && C2.caps.length) { const c = C2.caps[Math.floor(R() * C2.caps.length)]; h2.onFx({ kind: 'hollow_capsule', id: c.id, from: null, to: st[Math.floor(R() * st.length)], dur: 4 + R() * 8, cargo: 'goods', nid: c.nid }); }
    if (f === 700 || f === 1100) { const p2 = JSON.parse(JSON.stringify(PLAN)); if (p2.buds && p2.buds.length) p2.buds.pop(); if (f === 1100) p2.runs = p2.runs.filter((q) => q.type !== 'heat'); h2.onMsg(p2); C2.buildNow(); r.replans++; net = C2.nets.get(PLAN.hive); }
    tick([1 / 144, 1 / 60, 1 / 30, 0.1, 0][Math.floor(R() * 5)]);
    if (f % 5 === 0) look('t' + f);
  }
  net = C2.nets.get(PLAN.hive);
  r.sameNet = net.grips.length === rest.length;
  // C: everything let go
  for (let f = 0; f < 600; f++) tick(0.1);
  r.left = { caps: C2.caps.length, car: C2.capMesh.car.count, riding: C2.inTransit.size, swells: net.swell.filter((s) => s && s.mesh.visible).length };
  let off = 0; net.grips.forEach((q, i) => { if (q.base && (r.offBase = r.offBase || 0, true)) for (let o = 0; o < q.n * 3; o++) if (q.pos.array[q.at * 3 + o] !== q.base[o] || q.nor.array[q.at * 3 + o] !== q.nor0[o]) off++; if (r.sameNet && f0(q, rest[i])) off++; });
  function f0(q, b) { for (let o = 0; o < b.length; o++) if (q.pos.array[q.at * 3 + o] !== b[o]) return true; return false; }
  r.off = off; { r.offWho = []; r.offReal = 0; net.grips.forEach((q, i) => { if (q.base) { let k = 0; for (let o = 0; o < q.n * 3; o++) if (q.pos.array[q.at * 3 + o] !== q.base[o] || q.nor.array[q.at * 3 + o] !== q.nor0[o]) k++; if (k) r.offReal++; } });
    // the same plan, never travelled: its grips point by point
    const g3 = makeGame(), h3 = new Hollow(g3); g3.hollow = h3; g3.admin.camOn = true; const p3 = JSON.parse(JSON.stringify(PLAN)); if (p3.buds && p3.buds.length) p3.buds.pop(); p3.runs = p3.runs.filter((q) => q.type !== 'heat'); h3.onMsg(p3); g3.camera.position.set(2000, 80, 3000); h3.decks.update(g3.camera); h3.conduits.update(1/60, g3.camera); h3.conduits.buildNow(); const n3 = h3.conduits.nets.get(PLAN.hive);
    r.fresh = [n3.grips.length, net.grips.length, 0]; n3.grips.forEach((q, i) => { const w = net.grips[i]; for (let o = 0; o < q.n * 3; o++) if (q.pos.array[q.at * 3 + o] !== w.pos.array[w.at * 3 + o]) { r.fresh[2]++; break; } }); } r.errs = C2.errors.slice(0, 5); r.errN = C2.errors.length;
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
