import importlib.util, os, sys, subprocess, tempfile, shutil
L = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/devkit-look"
sys.argv = ["x"]
spec = importlib.util.spec_from_file_location("people", L + "/tests/test_hollow_people.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
tmp = tempfile.mkdtemp()
m.copy_modules(tmp)
js = "const PO = await import('./hollow/poses_all.mjs'); console.log(JSON.stringify(PO.registeredPoses()));"
r = subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, cwd=tmp)
print("poses_all.js ends:", open(L + "/web/js/hollow/poses_all.js").read().splitlines()[-1])
print("out:", r.stdout.strip(), "| err:", r.stderr.strip()[:300])
shutil.rmtree(tmp)
