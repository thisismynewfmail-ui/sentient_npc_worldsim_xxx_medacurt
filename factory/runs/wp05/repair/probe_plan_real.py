"""Repair probe (finding 7): the tool's plan_for on factory-gen's real build_hive2 (imported read-only from its
worktree, never written): the tuple-keyed plan must convert, and the small labour plan match the fixture's devices."""
import importlib.util
import json
import os
import sys
import time
FG = sys.argv[1]
WT = os.getcwd()
sys.dont_write_bytecode = True
sys.path.insert(0, FG)
from sentient.hollow import hive_gen2 as G                      # noqa: E402  (factory-gen's, read-only)
spec = importlib.util.spec_from_file_location("he", os.path.join(WT, "tools", "hollow_economy.py"))
he = importlib.util.module_from_spec(spec)
spec.loader.exec_module(he)
fix = json.load(open(os.path.join(WT, "tests", "data", "plan_meta_small.json")))
for size, doc in (("small", "labor"), ("medium", "harvest"), ("large", "choir")):
    t0 = time.time()
    try:
        plan, src = he.plan_for(size, doc, 7, G=G)
        txt = json.dumps(plan)
        print("%-6s %-8s ok: %s, %d keys, %d devices, %d bytes, %.1f s" % (size, doc, src, len(plan),
              len(plan.get("devices") or ()), len(txt), time.time() - t0))
        if (size, doc) == ("small", "labor"):
            print("   the fixture's keys kept:", sorted(set(fix) - {"_source"}) == sorted(plan),
                  "| devices (kind, deck) as the fixture's:",
                  sorted((d["kind"], d.get("deck")) for d in plan["devices"]) ==
                  sorted((d["kind"], d.get("deck")) for d in fix["devices"]))
    except Exception as e:
        print("%-6s %-8s FAILS: %s %s" % (size, doc, type(e).__name__, e))
