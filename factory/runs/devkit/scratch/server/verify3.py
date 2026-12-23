import sys; sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/server")
import mount as M
from mount import CM, D, ECO, HS, KS, P, errors
import kspec_demo
print("1. a woman whose record says 17.9 while she is held:")
M.mount(); H, hive, dev = M.stand(); n = M.person(H, "w", seed=3); H.devices.put(n, dev["id"]); M.ticks(H, 1.2)
for holder in (n.d, H.s.npcs.index["w"]):
    if "age" in holder: holder["age"] = 17.9
n.age = 17.9 if hasattr(n, "age") and not isinstance(getattr(type(n), "age", None), property) else getattr(n, "age", None)
M.ticks(H, 0.2); print("   held after 0.2 s:", dev["occ"], n.d.get("ahold") and "held")
print("2. a literal % in an event's memory:")
ev = dict(kspec_demo.ROW["mind"]["events"]); ev["stiff"] = ("endure", 8.0, None, (("frustration", 0.05),), ("Half my strength, 50% of it, went into %(noun)s.", -0.3, 0.3))
for tag, text in (("a literal %", ev["stiff"][4][0]), ("doubled %%", "Half my strength, 50%% of it, went into %(noun)s."), ("%(kin)s with no kin held", "I thought of %(kin)s.")):
    kspec_demo.ROW["mind"] = dict(kspec_demo.ROW["mind"], events=dict(ev, stiff=("endure", 8.0, None, (), (text, -0.3, 0.3))))
    errors.reset(); M.mount(); H, hive, dev = M.stand(); n = M.person(H, "w", seed=3); H.devices.put(n, dev["id"]); M.ticks(H, 1.2)
    said, real = [], n.mind.remember
    n.mind.remember = lambda now, kind, text, *a, **kw: (said.append(text), real(now, kind, text, *a, **kw))[1]
    n.d["med"]["strain"] = .4; M.ticks(H, 1.2)
    print("   %-26s errors %s | remembered %r | mode %s" % (tag, errors.counts(), said[-1:] , n.d["ahold"].get("m")))
