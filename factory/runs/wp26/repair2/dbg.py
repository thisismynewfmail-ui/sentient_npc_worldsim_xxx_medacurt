"""dbg.py <worktree> <code.js>: the suite's own prelude (helpers, kits) and then the given code, in Node"""
import sys, os, json, tempfile, subprocess, shutil
W, code = sys.argv[1:3]
sys.path.insert(0, os.path.join(W, 'tests')); sys.path.insert(0, W)
import test_hollow_chores as t
i = t.RUN_JS.index("G('unit'")
K = t.RUN_JS.index("const PTS = {")
pre = t.RUN_JS[:i] + t.RUN_JS[K:t.RUN_JS.index("G('styles'")] + "\nconst DV = await import('./js/hollow/devices.js'); const HUB = await import('./js/hollow/index.js');\n"
t.RUN_JS = pre + open(code).read()
tmp = tempfile.mkdtemp(prefix='dbg_')
t.write_modules(tmp)
json.dump({'clothes': t.clothes(), 'jobs': t.JOBS, 'castes': t.CASTES, 'only': None}, open(tmp + '/in.json', 'w'))
r = subprocess.run(['node', tmp + '/run.mjs', tmp + '/in.json'], text=True, cwd=tmp)
shutil.rmtree(tmp)
