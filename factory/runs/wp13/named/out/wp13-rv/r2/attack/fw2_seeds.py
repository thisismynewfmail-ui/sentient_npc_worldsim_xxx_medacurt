"""My own: test_hollow_framework2 whole on many seeds and hash seeds' worth of set orders (one process a seed): is any new check a matter of luck?"""
import os, subprocess, sys, re
ROOT = os.getcwd()
seeds = [int(x) for x in sys.argv[1:]] or [1, 2, 3, 5, 8, 13, 21, 99, 777, 4242, 31337, 20261223]
bad = 0
for i, s in enumerate(seeds):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED=str(i * 7 + 1))
    r = subprocess.run([sys.executable, "-B", "tests/test_hollow_framework2.py", str(s)], cwd=ROOT, env=env, capture_output=True, text=True, timeout=600)
    f = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
    t = [l for l in f if re.search(r"under \d|ran in|< \d+ ms", l)]
    print("seed %-9d hash %-3d rc %d ok %d fail %d %s" % (s, i * 7 + 1, r.returncode, sum(1 for l in r.stdout.splitlines() if l.startswith("ok")), len(f), [x[:160] for x in f]), flush=True)
    bad += len(f) - len(t)
print("RESULT", "OK" if not bad else "BAD")
