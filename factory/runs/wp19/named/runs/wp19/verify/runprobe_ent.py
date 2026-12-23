"""As runprobe.py, but models.js replaced by the standins suite's stub (entities.js runs without canvas textures)."""
import os, re, shutil, subprocess, sys, tempfile
root, probe = sys.argv[1], sys.argv[2]
src = open(os.path.join(root, "tests", "test_hollow_standins.py"), encoding="utf-8").read()
stub = re.search(r'MODELS_STUB = r"""(.*?)"""', src, re.S).group(1)
tmp = tempfile.mkdtemp(prefix="wp19v_", dir=os.environ.get("TMPDIR"))
three = "file://" + os.path.join(root, "web", "lib", "three.module.min.js")
for sub in ("", "hollow"):
    os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
    d = os.path.join(root, "web", "js", sub)
    for name in os.listdir(d):
        if not name.endswith(".js"):
            continue
        txt = stub if (sub == "" and name == "models.js") else open(os.path.join(d, name), encoding="utf-8").read()
        open(os.path.join(tmp, "js", sub, name), "w", encoding="utf-8").write(txt.replace("from 'three'", "from '%s'" % three))
open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
shutil.copy(probe, os.path.join(tmp, "probe.mjs"))
node = shutil.which("node") or "/opt/node22/bin/node"
r = subprocess.run([node, os.path.join(tmp, "probe.mjs"), "file://" + tmp, three] + sys.argv[3:], capture_output=True, text=True, cwd=tmp, timeout=600)
sys.stdout.write(r.stdout); sys.stderr.write(r.stderr[-4000:])
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(r.returncode)
