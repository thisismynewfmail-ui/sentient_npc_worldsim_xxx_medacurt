"""Regenerate the plan meta at a factory-gen commit (scratch worktree, read-only use) and compare with the fixture."""
import os, sys, json
FG = sys.argv[1]; FIX = sys.argv[2]
sys.path.insert(0, FG); sys.dont_write_bytecode = True
from sentient.hollow import hive_gen2 as G
plan = G.build_hive2(7, "labor", "small", blocks=False)
plan.pop("grid", None)
def tuple_keys(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            if not isinstance(k, (str, int, float, bool)) and k is not None:
                print("  tuple key at", p or "/", repr(k)[:40]); break
            tuple_keys(v, p + "/" + str(k))
    elif isinstance(x, (list, tuple)):
        for i, v in enumerate(x[:3]):
            tuple_keys(v, p + "/%d" % i)
tuple_keys(plan)
# the tool's own conversion (tools/hollow_economy.py plan_for)
try:
    json.loads(json.dumps(plan, default=lambda o: sorted(o) if isinstance(o, set) else str(o)))
    print("the tool's conversion: ok")
except Exception as e:
    print("the tool's conversion FAILS:", type(e).__name__, e)
def norm(x):
    if isinstance(x, dict):
        return {str(k): norm(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [norm(v) for v in x]
    if isinstance(x, set):
        return sorted(norm(v) for v in x)
    return x
plan = json.loads(json.dumps(norm(plan), default=str))
fix = json.load(open(FIX))
keys = sorted(set(plan) | set(fix))
print("keys only in the generator's plan:", [k for k in keys if k not in fix])
print("keys only in the fixture:", [k for k in keys if k not in plan])
for k in sorted(set(plan) & set(fix)):
    if plan[k] != fix[k]:
        print("differs:", k, (str(plan[k])[:100], str(fix[k])[:100]))
print("devices equal:", plan.get("devices") == fix.get("devices"), len(plan.get("devices") or ()), len(fix.get("devices") or ()))
