import sys, tempfile, json, shutil
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look")
import _mods, os
repo, key = sys.argv[1], sys.argv[2]
tmp = tempfile.mkdtemp(prefix="v_heap_")
three = _mods.copy(repo, tmp)
here = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-drover/verify"
import subprocess, re
cfg = {"key": key, "slot": 0, "modes": ["walk"], "heights": [1.67], "all": len(sys.argv) > 3, "clothes": _mods.clothes(repo)}
_mods.edit(os.path.join(tmp, "person.mjs"), lambda s: s + "\n")
for name, src in (("heap.mjs", here + "/heap.mjs"), ("_device.mjs", "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look/_device.mjs")):
    t = open(src).read().replace("/*CFG*/{}", json.dumps(cfg)).replace("import('three')", "import('file://%s')" % three)
    open(os.path.join(tmp, name), "w").write(t)
r = subprocess.run(["node", "--expose-gc", "--max-semi-space-size=64", os.path.join(tmp, "heap.mjs")], capture_output=True, text=True, cwd=tmp)
print(r.stdout[-3000:], r.stderr[-1500:]); shutil.rmtree(tmp)
