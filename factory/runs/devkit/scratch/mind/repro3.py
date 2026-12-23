"""Are the thoughts written for an event word ever thought?  And what does an event-only mode think?"""
src = open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/scratch/mind/repro.py", encoding="utf-8").read()
exec(src[:src.index('head("1. an own mode')])
import re
rx = {k: [re.compile(re.sub(r"\\\{[a-z]+\\\}", ".+", re.escape(t))) for t in v] for k, v in CL.THOUGHTS.items() if k.startswith("demo.") or k in ("sight.loom", "despair", "hope")}
hits, all_ = collections.Counter(), collections.Counter()
orig = None
for seed in range(6):
    H, hive, dev, (n,) = stall(1, seed + 3)
    th = n.mind.think
    def spy(now, txt, *a, **k):
        all_["thoughts"] += 1
        for key, lst in rx.items():
            if any(r.fullmatch(txt) for r in lst): hits[key] += 1
        return th(now, txt, *a, **k)
    n.mind.think = spy
    for i in range(240):
        if i % 6 == 0:
            n.ahold_rt.setdefault("ev", []).append(("chime", "cramp", "catch", "step", "lull")[(i // 6) % 5])
        sec(H, [n], 1)
print("   40 events of each word ...: %d thoughts in all; by the key they were written under: %s" % (all_["thoughts"], dict(hits)))
print("   written for events and never thought: %s" % sorted(k for k in rx if k.split(".")[-1] in ("chime", "cramp", "catch", "step", "phrase") and not hits[k]))
