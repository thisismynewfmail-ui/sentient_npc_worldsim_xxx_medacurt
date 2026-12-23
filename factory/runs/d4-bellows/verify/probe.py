import sys, os, tempfile, shutil, subprocess, json
F = "/tmp/claude-0/s/700943689241/scratchpad/factory"; sys.path.insert(0, F + "/runs/devkit/demo/look")
import _mods
W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-bellows-client"
tmp = tempfile.mkdtemp(prefix="bvp_", dir=os.environ.get("TMPDIR"))
three, key = _mods.draft(W, tmp, W + "/web/js/hollow/kind_bellows.js", W + "/web/js/hollow/pose_bellows.js")
src = open(F + "/runs/devkit/demo/look/_device.mjs").read().replace("/*CFG*/{}", json.dumps({"key": key, "clothes": _mods.clothes(W)})).replace("import('three')", "import('file://%s')" % three)
open(tmp + "/_device.mjs", "w").write(src)
open(tmp + "/probe.mjs", "w").write(open(sys.argv[1]).read())
r = subprocess.run(["node", tmp + "/probe.mjs"], capture_output=True, text=True, timeout=500, cwd=tmp); print(r.stderr[-9000:], r.stdout[-500:])
shutil.rmtree(tmp)
