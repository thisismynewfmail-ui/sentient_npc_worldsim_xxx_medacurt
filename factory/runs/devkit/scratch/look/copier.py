import sys, os, importlib.util, tempfile, subprocess, shutil
W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
sys.path.insert(0, W); sys.path.insert(0, W + "/tests")
spec = importlib.util.spec_from_file_location("thp", W + "/tests/test_hollow_people.py")
m = importlib.util.module_from_spec(spec)
sys.argv = ["x", "--no-browser"]
spec.loader.exec_module(m)
tmp = tempfile.mkdtemp()
m.copy_modules(tmp)
open(tmp + "/t.mjs", "w").write("try { await import('./hollow/poses_all.mjs'); console.log('ok'); } catch (e) { console.log(e.code, String(e.message).slice(0, 160)); }")
print(subprocess.run(["node", tmp + "/t.mjs"], capture_output=True, text=True).stdout)
shutil.rmtree(tmp)
