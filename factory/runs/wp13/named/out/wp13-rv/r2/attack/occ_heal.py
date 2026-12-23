"""OH: an occ entry that is a list or a dict, through the manager's own _heal (run at the end of every load).  Trunk or base (cwd)."""
import os, sys, traceback
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow.manager import HollowManager as M
for junk in (["x"], {"a": 1}, 5, 2.5, True, "ghost", ""):
    H = HS.stand_h(); hive = HS.v1_hive(H, hid="q", doctrine="harvest")
    dev = HS.device(H, hive, "cocoon", i=2, a=[6, 46, 0]); dev["occ"] = [junk]
    out = []
    for what, f in (("index_hive", lambda: H.devices.index_hive(hive)), ("_heal", lambda: M._heal(H)), ("tile", lambda: H.devices.tile(hive, dev))):
        try:
            f(); out.append("%s ok" % what)
        except Exception as e:
            tb = traceback.extract_tb(e.__traceback__)[-1]
            out.append("%s RAISES %s at %s:%d %s" % (what, type(e).__name__, os.path.basename(tb.filename), tb.lineno, tb.name))
    print("occ [%r] -> %s | occ after %r" % (junk, "; ".join(out), dev["occ"]))
