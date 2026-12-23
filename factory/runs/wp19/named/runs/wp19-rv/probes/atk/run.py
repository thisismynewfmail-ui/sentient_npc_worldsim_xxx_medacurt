"""Run a flat attack probe (.mjs <R> <three url> [args]) on a worktree's client as it is (REAL models.js unless STUB=1).
usage: python3 -B run.py <worktree> <probe.mjs> [args...]"""
import os, re, shutil, subprocess, sys, tempfile
root, probe = sys.argv[1], sys.argv[2]
tmp = tempfile.mkdtemp(prefix="wp19atk_", dir=os.environ.get("TMPDIR"))
three = "file://" + os.path.join(root, "web", "lib", "three.module.min.js")
stub = None
if os.environ.get("STUB") == "1":
    src = open(os.path.join(root, "tests", "test_hollow_standins.py"), encoding="utf-8").read()
    stub = re.search(r'MODELS_STUB = r"""(.*?)"""', src, re.S).group(1)
for sub in ("", "hollow"):
    os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
    d = os.path.join(root, "web", "js", sub)
    for name in os.listdir(d):
        if name.endswith(".js"):
            txt = stub if (stub and sub == "" and name == "models.js") else open(os.path.join(d, name), encoding="utf-8").read()
            open(os.path.join(tmp, "js", sub, name), "w", encoding="utf-8").write(txt.replace("from 'three'", "from '%s'" % three))
if os.environ.get("TRY"):
    sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/probes"); import try_fix; try_fix.apply(tmp)
open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
shutil.copy(probe, os.path.join(tmp, "probe.mjs"))
node = shutil.which("node") or "/opt/node22/bin/node"
r = subprocess.run([node, "--expose-gc", os.path.join(tmp, "probe.mjs"), "file://" + tmp, three] + sys.argv[3:], capture_output=True, text=True, cwd=tmp, timeout=900)
sys.stdout.write(r.stdout); sys.stderr.write(r.stderr[-6000:])
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(r.returncode)
