"""one kind through check.mjs alone, parts by name: python3 -B plain.py <key> [part ...]; with a file of a draft: key=path[,pose path]"""
import json, os, shutil, sys, tempfile
sys.dont_write_bytecode = True
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit"; sys.path.insert(0, os.environ.get("DEMO_DIR") or D + "/demo/client"); import run as R
k, parts = sys.argv[1], sys.argv[2:] or ["on", "flow"]
tmp = tempfile.mkdtemp(prefix="plain_")
try:
    import re, subprocess
    p = R.start(R.PREVIEW, tmp, k); p.kill(); p.wait()
    s = open(tmp + "/check.mjs").read()
    for part in ("size", "run", "on", "flow", "arm", "steady"):
        a = "out.%s = G(() => {" % part; assert a in s, part
        if part not in parts: s = s.replace(a, a + " return {};", 1)
    open(tmp + "/check.mjs", "w").write(s)
    q = subprocess.run([R.NODE, tmp + "/check.mjs", "file://" + tmp, k], capture_output=True, text=True, timeout=200)
    try: a = json.loads(q.stdout.strip().splitlines()[-1]); print(k, json.dumps({x: a[x] for x in parts}))
    except (ValueError, IndexError): print((q.stderr or q.stdout)[-900:])
finally: shutil.rmtree(tmp, ignore_errors=True)
