"""Is it safe to write 0.0 in `makes` / `eats` for what comes at an event?  Every such number of the 33 rows set to 0.0 in memory: does the
registry still take the rows, does E10 still find a maker and a user for everything, does the Cantor still want the kinds?"""
import sys, copy, io, contextlib
W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
sys.path[:0] = [W, W + "/tests"]
from sentient.hollow import kindspec as KS, alloc as A, economy as ECO
import test_hollow_economy as T
ZERO = {"mindseye": ({"designs": 0.0}, {"tools": 0.0}), "bloom": ({"bloom": 0.0}, {"ichor": 0.0}), "carousel": ({"towndust": 0.0, "reflex": 0.0, "anatomy": 0.0}, {}),
        "orrery": ({"haem": 0.0}, {}), "throatway": ({}, {"plates": 0.0}), "thorn": ({"serum": 0.0}, {"towndust": 0.0}), "censer": ({}, {"resin": 0.0}),
        "orchard": ({}, {"haem": 0.0}), "arbour": ({}, {"geodes": 0.0, "clotsilk": 0.0, "ichor": 0.0, "medicine": 0.0})}
def e10():
    T.FAILS[:] = []
    out = io.StringIO()
    with contextlib.redirect_stdout(out): T.sec_e10()
    return len(T.FAILS), [x[:160] for x in T.FAILS]
def plan():
    A._PLANS.clear()
    p = A._Plan(tuple(sorted(KS.SPECS)))  if False else None
    return p
print("E10 with the rows as they are:", e10())
for key, (mk, et) in ZERO.items():
    row = KS.SPECS[key]
    for f, over in (("makes", mk), ("eats", et)):
        old = dict(row.get(f) or {})
        miss = [r for r in over if r not in old]
        if miss: print("  not in the row of", key, f, miss)
        row[f] = dict(old, **{r: 0.0 for r in over if r in old})
ECO._ROWS.clear(); A._PLANS.clear()
print("E10 with 0.0 at the events of", ", ".join(ZERO), ":", e10())
for key in ZERO:
    row = {k: v for k, v in KS.SPECS[key].items()}
    try:
        KS._check(key, row) if hasattr(KS, "_check") else None
        KS._K(**row); ok = "taken"
    except Exception as e: ok = "%s: %s" % (type(e).__name__, str(e)[:140])
    print("  the validator on", key, "->", ok, "| ECO.row makes", ECO.row(key)["makes"], "eats", ECO.row(key)["eats"])
