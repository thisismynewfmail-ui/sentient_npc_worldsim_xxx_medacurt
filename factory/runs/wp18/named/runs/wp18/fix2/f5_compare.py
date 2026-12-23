"""frame()'s time a device, measured both ways on the same 9000 frames of a busy machine: the suite's heap run with its timing loop
replaced by one that keeps every frame's time a kind; then, for each start, the best of ten windows of 60 (this branch), the best of
six of 100 (the preview's) and the mean of 600 (as it was): how often a kind goes over 0.05 ms though it is far under it.
f5_compare.py <root>"""
import json, os, sys
root = os.path.abspath(sys.argv[1])
path = os.path.join(root, "tests", "test_hollow_factory_client.py")
src = open(path, encoding="utf-8").read()
def rep(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a)
    src = src.replace(a, b)
rep('for mode in ("all", "heap", "people")}', 'for mode in ("heap",)}')
rep("""  const best = {}, sum = {};
  for (const k of ALL) { best[k] = Infinity; sum[k] = 0; }
""", """  {
    const NF = 9000, T = ALL.map(() => new Float64Array(NF)), C = ALL.map(() => new Int32Array(NF)), c0 = process.cpuUsage(), w0 = realNow();
    for (let i = 0; i < NF; i++) {
      for (const k of ALL) { tm[k].t = 0; tm[k].n = 0; }
      n++; if (i % 60 === 29) flip(false); move(n); advance(1 / 60); D.update(1 / 60, cam);
      ALL.forEach((k, j) => { T[j][i] = tm[k].t; C[j][i] = tm[k].n; });
    }
    const c1 = process.cpuUsage(c0), share = (c1.user + c1.system) / 1000 / (realNow() - w0);
    const est = (len, wins, s) => ALL.map((k, j) => { let b = Infinity; for (let w = 0; w < wins; w++) { let t = 0, m = 0; for (let i = 0; i < len; i++) { t += T[j][s + w * len + i]; m += C[j][s + w * len + i]; } if (m) b = Math.min(b, t / m); } return b; });
    const R = {};
    for (const [name, len, wins] of [['mean of 600', 600, 1], ['best of 6 x 100', 100, 6], ['best of 10 x 60', 60, 10]]) {
      let trials = 0, red = 0, worst = 0, kinds = {};
      for (let s = 0; s + 600 <= NF; s += 100) { trials++; const e = est(len, wins, s); let r = 0; e.forEach((x, j) => { if (Number.isFinite(x)) worst = Math.max(worst, x); if (x > 0.05) { r = 1; kinds[ALL[j]] = (kinds[ALL[j]] || 0) + 1; } }); red += r; }
      R[name] = { trials, red, worst: +worst.toFixed(4), kinds };
    }
    const med = ALL.map((k, j) => { const a = []; for (let i = 0; i < NF; i++) if (C[j][i]) a.push(T[j][i] / C[j][i]); a.sort((x, y) => x - y); return [k, +a[a.length >> 1].toFixed(4)]; }).sort((a, b) => b[1] - a[1]).slice(0, 4);
    console.error('F5 ' + JSON.stringify({ share: +share.toFixed(3), median: med, R }));
    throw new Error('measured');
  }
  const best = {}, sum = {};
  for (const k of ALL) { best[k] = Infinity; sum[k] = 0; }
""")
# (show the run's stderr, where the numbers are)
import subprocess
_P, _r = subprocess.Popen, subprocess.run
class P(_P):
    def communicate(self, *a, **k):
        o, e = super().communicate(*a, **k)
        for l in ((e or "") if isinstance(e, str) else (e or b"").decode("utf-8", "replace")).splitlines():
            if l.startswith("F5 "): print(l, flush=True)
        return o, e
subprocess.Popen = P
def run(*a, **k):
    r = _r(*a, **k); e = r.stderr
    for l in ((e or "") if isinstance(e, str) else (e or b"").decode("utf-8", "replace")).splitlines():
        if l.startswith("F5 "): print(l, flush=True)
    return r
subprocess.run = run
sys.argv = [path]
try:
    exec(compile(src, path, "exec"), {"__name__": "__main__", "__file__": path})
except (SystemExit, Exception) as ex:
    print("ended:", repr(ex)[:200])
