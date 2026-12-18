"""Build a probe dir (outside the repo): web/js copied, the test's tiny DOM harness (up to its helpers), the fixtures,
then a probe body appended. Usage: python3 -B mkprobe.py <worktree> <probe_body.mjs> <outdir>"""
import json, os, re, shutil, subprocess, sys
wt, body, out = sys.argv[1], sys.argv[2], sys.argv[3]
src = open(os.path.join(wt, "tests", "test_hollow_panel_client.py"), encoding="utf-8").read()
fx = re.search(r"FIXTURES_JSON = r'''(.*?)'''", src, re.S).group(1)
run = re.search(r"RUN_JS = r'''(.*?)'''", src, re.S).group(1)
cut = run.index("// ---------------------------------------------------------------------------------------------- 1. built once")
harness = run[:cut]
if os.path.exists(out):
    shutil.rmtree(out)
for sub in ("", "hollow"):
    os.makedirs(os.path.join(out, "js", sub), exist_ok=True)
    s = os.path.join(wt, "web", "js", sub)
    for name in os.listdir(s):
        if name.endswith(".js"):
            shutil.copyfile(os.path.join(s, name), os.path.join(out, "js", sub, name))
open(os.path.join(out, "package.json"), "w").write('{"type": "module"}')
json.dump(json.loads(fx.replace("\n", "")), open(os.path.join(out, "fixtures.json"), "w"))
open(os.path.join(out, "run.mjs"), "w", encoding="utf-8").write(harness + "\n" + open(body, encoding="utf-8").read())
node = shutil.which("node") or "/opt/node22/bin/node"
r = subprocess.run([node, os.path.join(out, "run.mjs"), "file://" + out], capture_output=True, text=True, timeout=300, cwd=out)
sys.stdout.write(r.stdout[-20000:])
sys.stderr.write(r.stderr[-6000:])
sys.exit(r.returncode)
