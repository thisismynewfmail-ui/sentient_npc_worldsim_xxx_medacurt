"""Copy a worktree's web/js into a scratch dir (three rewritten to web/lib/three.module.min.js) and run a probe .mjs there.
usage: python3 -B runprobe.py <worktree> <probe.mjs> [args...]"""
import os, shutil, subprocess, sys, tempfile
root, probe = sys.argv[1], sys.argv[2]
tmp = tempfile.mkdtemp(prefix="wp19v_", dir=os.environ.get("TMPDIR"))
three = "file://" + os.path.join(root, "web", "lib", "three.module.min.js")
for sub in ("", "hollow"):
    os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
    src = os.path.join(root, "web", "js", sub)
    for name in os.listdir(src):
        if not name.endswith(".js"):
            continue
        txt = open(os.path.join(src, name), encoding="utf-8").read()
        open(os.path.join(tmp, "js", sub, name), "w", encoding="utf-8").write(txt.replace("from 'three'", "from '%s'" % three))
open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
shutil.copy(probe, os.path.join(tmp, "probe.mjs"))
node = shutil.which("node") or "/opt/node22/bin/node"
r = subprocess.run([node, "--expose-gc", os.path.join(tmp, "probe.mjs"), "file://" + tmp] + sys.argv[3:], capture_output=True, text=True, cwd=tmp, timeout=600)
sys.stdout.write(r.stdout)
sys.stderr.write(r.stderr[-4000:])
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(r.returncode)
