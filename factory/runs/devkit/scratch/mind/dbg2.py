import sys
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind"
sys.path.insert(0, D)
src = open(D + "/run_demo.py", encoding="utf-8").read()
i = src.index("# ---------------------------------------------------------------- the tables the imports built")
exec(compile(src[:i].replace("HERE = os.path.dirname(os.path.abspath(__file__))", "HERE = %r" % D), "rd", "exec"))
from sentient.hollow import background as BG
s = Stall(SEED + 9, women=3)
a, b, far = s.w
for n in s.w:
    for o in s.w:
        if o is not n:
            SOC.bond(s.H, n.id, o.id, 0.9, s.H.now())
print("social mode", BG.social_mode(s.H, s.hive), "range", SOC.range_of("demo"))
CM._force(CM._rt(s.H, a, s.H.now()), "demo", "falter", 30.0, s.H.now())
s.second(); s.second()
print(a.ahold_rt["cm"], SOC.soc_of(s.H, a.id))
print(SOC.context(s.H, b, s.hive, s.dev, "demo", {"fel": [(a.id, 1.2, False, False)]}, s.H.now()))
