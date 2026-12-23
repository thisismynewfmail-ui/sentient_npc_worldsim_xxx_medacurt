"""Is a dropped v2 hive's kept device table let go with it (docs/hollow.md, the ledger's last paragraph)?"""
import gc, os, sys, weakref
ROOT = os.getcwd(); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import economy as ECO, beat2, background as BG

def go(beaten):
    ECO.forget(); BG._IOQ.clear(); BG._BUD.clear(); BG._ORD.clear()
    H = HS.stand_h()
    h1 = HS.v2_hive(H, hid="h1", at=(0, 60, 0))
    if beaten:
        for k in range(3):
            HS.run(H, h1, 20.0, dt=20.0)
    else:
        with ECO.scope(h1): ECO.needs(H, h1)
    n0 = len(ECO._TABS)
    # the hive dropped: the manager lets it go, and so do we
    H.hives.pop("h1", None)
    try: H.devices.drop_hive(h1)
    except Exception:
        for nm in ("by_dev", "by_cell", "by_console", "index"):
            d = getattr(H.devices, nm, None)
            if isinstance(d, dict): d.clear()
    del h1; gc.collect()
    H2 = HS.stand_h(); h2 = HS.v2_hive(H2, hid="h2", at=(500, 60, 0))
    with ECO.scope(h2): ECO.needs(H2, h2)              # a table built: _prune runs
    left = [ent[0].get("id") for ent in (ECO._TABS.values() if isinstance(ECO._TABS, dict) else ECO._TABS)]
    held = {"_IOQ": list(BG._IOQ), "_BUD": list(BG._BUD), "_ORD": list(BG._ORD)}
    print("beaten by beat2" if beaten else "never beaten ", "| tables before", n0, "| after the drop and a new table:", left, "| background still holds", held)
    ECO.forget(); print("   after economy.forget(): tables", len(ECO._TABS), "| background still holds", {"_IOQ": list(BG._IOQ), "_BUD": list(BG._BUD)})
go(False); go(True)
