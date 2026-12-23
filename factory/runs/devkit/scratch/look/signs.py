import sys, tempfile, shutil
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look")
import _mods, os
_mods.__file__ = os.path.join("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/scratch/look", "x.py")
tmp = tempfile.mkdtemp(prefix="signs_")
three = _mods.copy(_mods.REPO, tmp)
r = _mods.run(tmp, three, "signs.mjs", {})
shutil.rmtree(tmp)
for a in r or []:
    print("%-62s %-10s %s" % tuple(a))
