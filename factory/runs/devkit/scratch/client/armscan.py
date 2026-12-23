"""where round a kind's `out` / `in` is the space free for the rail's arm: python3 -B armscan.py <key> <out|in> (the newest draft in newest/full)"""
import json, os, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode = True
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit"; sys.path.insert(0, D + "/demo/client"); import run as R
k, side, T = sys.argv[1], sys.argv[2], D + "/scratch/client/newest/full"
tmp = tempfile.mkdtemp(prefix="arm_")
try:
    p = R.start(T, tmp, k); p.kill(); p.wait()
    s = open(tmp + "/check.mjs").read()
    for part in ("size", "run", "on", "flow", "steady"):
        a = "out.%s = G(() => {" % part; assert a in s, part; s = s.replace(a, a + " return {};", 1)
    a = "  for (const k of ['out', 'in']) {\n    const q = K[k]; if (q === undefined) continue;"; assert s.count(a) == 1
    s = s.replace(a, "  const O = K['%s'], CAND = []; for (const dy of [0, 0.1, 0.2, 0.3, 0.4]) for (const dx of [0, -0.15, 0.15]) for (const dz of [0, -0.2, 0.2]) CAND.push([dx, dy, dz]);\n  for (const cd of CAND) {\n    const k = cd.join(' '), q = O.map((x, i) => x + cd[i]);" % side)
    open(tmp + "/check.mjs", "w").write(s)
    q = subprocess.run([R.NODE, tmp + "/check.mjs", "file://" + tmp, k], capture_output=True, text=True, timeout=200)
    try:
        a = json.loads(q.stdout.strip().splitlines()[-1])["arm"]
        print(k, side, "as it is:", a["0 0 0"]); print("  free at (offsets x y z):", "; ".join(c for c, v in a.items() if not v["hit"])[:600])
    except (ValueError, IndexError, KeyError) as e: print(repr(e), (q.stderr or q.stdout)[-900:])
finally: shutil.rmtree(tmp, ignore_errors=True)
