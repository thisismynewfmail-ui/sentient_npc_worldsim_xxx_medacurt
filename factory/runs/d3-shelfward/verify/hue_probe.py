import sys,shutil,tempfile
L="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look"; sys.path.insert(0,L)
import _mods
repo=sys.argv[1]; d=tempfile.mkdtemp(prefix="sw_"); t=tempfile.mkdtemp(prefix="sw_")
shutil.copy(L+"/_device.mjs",d); shutil.copy("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-shelfward/verify/hue_probe.mjs",d)
_mods.__file__=d+"/_mods.py"
three,key=_mods.draft(repo,t,"shelfward")
print(_mods.run(t,three,"hue_probe.mjs",{"key":"shelfward","clothes":_mods.clothes(repo),"slot":0}))
shutil.rmtree(d);shutil.rmtree(t)
