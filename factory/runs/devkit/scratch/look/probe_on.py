import sys, tempfile, shutil
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look")
import _mods
tmp = tempfile.mkdtemp()
three, key = _mods.draft(_mods.REPO, tmp, "kind_look.js", "pose_demo.js")
r = _mods.run(tmp, three, "_probe.mjs", {"key": key, "all": True, "clothes": _mods.clothes(_mods.REPO)})
shutil.rmtree(tmp)
print("errors:", r["errors"])
for k, v in r["res"].items(): print("%-11s plates travel %.4f m in 10 s, run %.3f" % (k, *v))
