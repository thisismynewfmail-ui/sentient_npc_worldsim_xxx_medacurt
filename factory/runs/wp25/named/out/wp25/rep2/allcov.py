"""the suite's own swallow judge on many real plans: allplans.py <worktree> <plans dir> [filter]"""
import sys, os, json, glob, re
root, pd = sys.argv[1:3]; os.chdir(root); sys.path.insert(0, root + '/tests'); sys.path.insert(0, root)
import test_hollow_decks as T
J = T.RUN_JS
a = J.index("// ---------------------------------------------------------------- 1. deck culling")
b = J.index("// ---------------------------------------------------------------- 2b. the swallow")
c = J.index("// ---------------------------------------------------------------- 3. tanks, buds")
S = J[b:c]
i = S.index("  // the server's goods trip up the whole Spine"); j = S.index("  r.errs = C2.errors;")
NEW = r"""
  const nm = STN.map((s) => s.name), ix = (n) => nm.indexOf(n);
  r.goods = {}; r.pairs = { n: 0, held: 0, shows: 0, out: 0, ends: 0, most: 0, bad: [] };
  const P0 = performance.now.bind(performance);
  const sum = (o, tag) => { const q = r.pairs; q.n += o.n; q.held += o.held; q.shows += o.shows; q.out += o.out; q.ends += o.ends; q.most = Math.max(q.most, o.most); if (o.shows || o.out) q.bad.push([tag, o.shows, o.at, o.out, o.most]); };
  for (const n of ['spine_d2', 'spine_d3']) if (ix(n) >= 0) { const o = ride(st.indexOf(STN[ix(n)].dev), st.indexOf(STN[ix('fold')].dev), 0.3, true); r.goods[n] = o; }
  for (let x = 0; x < st.length; x++) for (let y = 0; y < st.length; y++) if (x !== y && (x + y) % 2 === (x < y ? 0 : 1)) sum(ride(x, y, 1.1, false), STN.find((s) => s.dev === st[x]).name + '>' + STN.find((s) => s.dev === st[y]).name);
  // what a trip's start costs, and a frame under way
  { let mk = 0, f1 = 0, fr = 0; for (let k = 0; k < 6; k++) { C2.caps.length = 0; let t = P0(); h2.onFx({ kind: 'hollow_capsule', id: 'c', from: STN[ix('spine_d3') >= 0 ? ix('spine_d3') : 0].dev, to: STN[ix('fold')].dev, dur: 12, cargo: 'goods' }); const a = P0() - t; t = P0(); tick(1 / 60); const b = P0() - t; t = P0(); for (let q = 0; q < 300; q++) tick(1 / 60); const c = (P0() - t) / 300; if (!k) { mk = a; f1 = b; fr = c; } else { mk = Math.min(mk, a); f1 = Math.min(f1, b); fr = Math.min(fr, c); } }
    r.cost = [mk, f1, fr].map((v) => +v.toFixed(3)); }
"""
S = S[:i] + NEW + S[j:]
S = S.replace("from === 3", "gr").replace("const ride = (from, to, step) =>", "const ride = (from, to, step, gr) =>")
S = S.replace("h2.onMsg(Object.assign({ t: 'hollow' }, REAL));", "h2.onMsg(PLAN);").replace("nets.get('rt')", "nets.get(PLAN.hive)")
S = S.replace("c2.position.set(2000, 80, 3000);", "c2.position.set(2000, 80, 3000); g2.camera.updateMatrixWorld();")
exec(open("/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp25/rep2/d3.py").read()); S=patch(S); S=S.replace("const nm = STN","const nm2=0, nm = STN").replace("(x + y) % 2 === (x < y ? 0 : 1)","false")
assert "gr) {" in S and S.count("PLAN") >= 2
tot = {}
def judge(res):
    r = res["swallow"]
    if "err" in r: print("  ERR", r["err"][:600]); return
    print("  goods", {k: {q: v[q] for q in ("len", "n", "held", "shows", "out", "most", "at")} for k, v in r["goods"].items()})
    
    from collections import Counter
    c=r.get("cov") or {}; k=Counter(); 
    for q,v in c.items(): k[v["own"]]+=v["n"]
    print("  own", k.most_common(12)); print([ (q,v) for q,v in c.items() if v["own"]][:8]); print("  pairs", r["pairs"]); print("  cost ms [set-off, first frame, frame]", r["cost"], "errs", r["errs"], "freed", r["freed"])
T.judge = judge
for f in sorted(glob.glob(pd + "/*.json")):
    if len(sys.argv) > 3 and sys.argv[3] not in f: continue
    d = json.load(open(f))
    print(os.path.basename(f), flush=True)
    T.RUN_JS = J[:a] + "const PLAN = %s, STN = %s;\n" % (json.dumps(d["plan"]), json.dumps([{"dev": s["dev"], "name": s["name"]} for s in d["stations"]])) + S + "\nconsole.log(JSON.stringify(out));\n"
    T.main()
    if T.FAILS: print(T.FAILS[-1][:800]); T.FAILS.clear()
