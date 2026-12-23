"""Run an integrated probe (.mjs that imports ./env.mjs) on a worktree's client, models.js replaced by the standins suite's stub.
usage: python3 -B runint.py <worktree> <probe.mjs> <data.json> [args...]"""
import os, re, shutil, subprocess, sys, tempfile
root, probe, data = sys.argv[1], sys.argv[2], sys.argv[3]
src = open(os.path.join(root, "tests", "test_hollow_standins.py"), encoding="utf-8").read()
stub = re.search(r'MODELS_STUB = r"""(.*?)"""', src, re.S).group(1)
real = os.environ.get("REAL_MODELS") == "1"
tmp = tempfile.mkdtemp(prefix="wp19int_", dir=os.environ.get("TMPDIR"))
three = "file://" + os.path.join(root, "web", "lib", "three.module.min.js")
for sub in ("", "hollow"):
    os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
    d = os.path.join(root, "web", "js", sub)
    for name in os.listdir(d):
        if not name.endswith(".js"):
            continue
        txt = stub if (sub == "" and name == "models.js" and not real) else open(os.path.join(d, name), encoding="utf-8").read()
        open(os.path.join(tmp, "js", sub, name), "w", encoding="utf-8").write(txt.replace("from 'three'", "from '%s'" % three))
if os.environ.get("TRY"):
    sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/probes"); import try_fix; try_fix.apply(tmp)
open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(probe)), "env.mjs"), os.path.join(tmp, "env.mjs"))
shutil.copy(probe, os.path.join(tmp, "probe.mjs"))
node = shutil.which("node") or "/opt/node22/bin/node"
r = subprocess.run([node, "--expose-gc", os.path.join(tmp, "probe.mjs"), "file://" + tmp, three, data] + sys.argv[4:], capture_output=True, text=True, cwd=tmp, timeout=900)
sys.stdout.write(r.stdout); sys.stderr.write(r.stderr[-6000:])
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(r.returncode)
