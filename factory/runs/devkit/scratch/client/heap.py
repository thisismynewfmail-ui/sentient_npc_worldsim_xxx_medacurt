"""heap.py <kind_demo.js variant | none> ...: the suite's own heap run (all kinds in one scene) with that variant of the demo in it."""
import importlib, json, os, shutil, subprocess, sys, tempfile
P = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
sys.dont_write_bytecode = True
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/client"
sys.path[:0] = [D, os.path.join(P, "tests"), P]
import run as R
import test_hollow_factory_client as T
import re
WARMX = os.environ.get('WARM')
if WARMX: T.RUN_JS = re.sub(r'WARM = \d+', 'WARM = ' + WARMX, T.RUN_JS)
T.RUN_JS = T.RUN_JS.replace('gc: !!globalThis.gc, builtAll', 'wins: wins.map((x) => x === null ? null : Math.round(x)), gc: !!globalThis.gc, builtAll')
if os.environ.get('PROF'):
    T.RUN_JS = T.RUN_JS.replace('while (fr < 600) measure(true, wins);', '''{ const insp = await import('node:inspector'); const ses = new insp.Session(); ses.connect(); const post = (m, p) => new Promise((r, j) => ses.post(m, p, (e, x) => (e ? j(e) : r(x))));
''' ) if False else T.RUN_JS
real = subprocess.Popen
def popen(cmd, **kw):
    if cmd[-1] in ("all", "people"):
        return real(["echo", "{}"], **{k: v for k, v in kw.items() if k != "cwd"})
    return real(cmd, **kw)
T.subprocess.Popen = popen
T.NEW_KINDS.append(("demo", "stool", "fold", "standard", 1))
for var in sys.argv[1:]:
    tmp = tempfile.mkdtemp(prefix="heap_")
    os.makedirs(os.path.join(tmp, "web"))
    shutil.copytree(os.path.join(P, "web", "js"), os.path.join(tmp, "web", "js"))
    os.symlink(os.path.join(P, "web", "lib"), os.path.join(tmp, "web", "lib"))
    if var != "none":
        shutil.copy(var, os.path.join(tmp, "web", "js", "hollow", "kind_demo.js"))
        path = os.path.join(tmp, "web", "js", "hollow", "kinds_fold.js"); src = open(path).read()
        i = src.rindex("collect({"); open(path, "w").write("import * as __demo from './kind_demo.js';\n" + src[:i] + "collect({ demo: __demo, " + src[i + 9:])
    T.ROOT = tmp
    def judge(res, var=var):
        h = (res.get("heap") or {})
        print(os.path.basename(var), json.dumps(h.get("alloc")), "demo ms", (h.get("frameMs") or {}).get("demo"), h.get("err", "")[:600])
    T.judge = judge
    T.main()
    shutil.rmtree(tmp, ignore_errors=True)
