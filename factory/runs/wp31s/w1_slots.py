"""Which growth slot the world part of tests/test_hollow_growth.py would take for W1 (pick[0]) and W2 (pick[1]) in each size of hive:
by its own rule today (any registered kind) and by the rule that asks kindspec.live.  Run from a tree's root."""
import os, sys
sys.path.insert(0, os.getcwd())
from sentient.hollow import hive_gen2 as G2
from sentient.hollow import kindspec as K
from sentient.hollow.devices import KINDS
for size in ("small", "medium", "large"):
    plan = G2.build_hive2(1234, "harvest", size, blocks=False)
    for name, ok in (("registered", lambda k: k in KINDS), ("live", K.live)):
        seen, pick = set(), []
        for al in (a for a in plan["alcoves"] if ok((a.get("spec") or {}).get("kind"))):
            c = (al["a"][0] >> 4, al["a"][2] >> 4)
            if c not in seen:
                seen.add(c)
                pick.append("%s (%s)" % (al["id"], "live" if K.live(al["spec"]["kind"]) else "a stub"))
        print("%-7s %-11s %s" % (size, name, ", ".join(pick[:4])))
