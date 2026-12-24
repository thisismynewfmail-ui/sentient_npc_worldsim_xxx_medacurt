"""ZP: a machine of generator v2 that has no places at all (censer, tally, carillon: slots 0), its saved body list junk - the load order."""
import copy, json, os, sys
ROOT = os.getcwd(); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); sys.dont_write_bytecode = True
src = open("/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2fix/probe/loadpath_fuzz.py").read().split("PLAN = ")[0]
exec(compile(src, "lf", "exec"))
from sentient.hollow import kindspec as K
print("live zero-place kinds:", [k for k, r in K.SPECS.items() if not r["slots"] and r.get("live")], "| stubs:", [k for k, r in K.SPECS.items() if not r["slots"] and not r.get("live")])
for kind in ["censer", "tally", "carillon"]:
    for junk in ([["x", 0, 0, 0]], [[None, 0, 0, 0]], [None], 5, "x"):
        H = HS.stand_h()
        H.s.world = World()
        hive = HS.v2_hive(H, kinds=())
        dev = HS.device(H, hive, kind, i=1, a=[3, 46, 0], slots=0)
        oth = HS.device(H, hive, "frame", i=2, a=[6, 46, 0])
        for d in (dev, oth):
            H.s.world.b[tuple(d["a"])] = B.HOLLOW_DEVICE[d["kind"]]
        H.s.player.pos = [4.5, 47.0, 0.5]
        was = copy.deepcopy(dev)
        dev["body"] = copy.deepcopy(junk)
        dev.pop("g", None)
        r = []
        for name, fn in (("index", lambda: H.devices.index_hive(hive)), ("state", lambda: H.devices.state(hive, dev)), ("join", lambda: H.devices.send_states(None))):
            try:
                v = fn()
                r.append("%s ok%s" % (name, " sent %d" % v if name == "join" else ""))
            except Exception as e:
                r.append("%s RAISES %s" % (name, type(e).__name__))
        print("  %-9s occ %s body was %s, planted %-20r -> %-20r %s" % (kind, dev["occ"], was["body"], junk, dev["body"], "; ".join(r)))
