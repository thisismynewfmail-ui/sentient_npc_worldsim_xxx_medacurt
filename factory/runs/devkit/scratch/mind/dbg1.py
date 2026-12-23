import sys, os, runpy
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind")
src = open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind/run_demo.py", encoding="utf-8").read()
i = src.index("# ---------------------------------------------------------------- the tables the imports built")
exec(compile(src[:i].replace("HERE = os.path.dirname(os.path.abspath(__file__))", "HERE = '/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind'"), "rd", "exec"))
s = Stall(700)
n = s.w[0]
print(n.d.get("ahold"), n.body.unconscious, n.ahold_rt)
for t in range(3):
    s.second()
    print(t, n.d.get("ahold"), n.ahold_rt, s.dev["st"])
