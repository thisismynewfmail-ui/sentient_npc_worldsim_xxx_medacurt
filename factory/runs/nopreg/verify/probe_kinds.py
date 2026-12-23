"""Every holding kind: put refuses her in and out of the world; a load lets her go, clock right."""
import sys, os, io, contextlib
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
import test_hollow_nopreg as T
D, HS, GD = T.D, T.HS, T.GD
from sentient.core import errors
bad = []; n = 0; stubs = []
for kind in sorted(D.KINDS):
    k = D.KINDS[kind]
    if not k.holds: continue
    try:
        res = {}
        for preg, world in ((None, False), ("entry", False), ("record", False), (None, True), ("world", True)):
            H, hive = T.stand(); HS.device(H, hive, kind)
            dev = T.dev_of(H, hive, kind)
            w = T.adult(H, preg, world=world)
            was = T.herself(H, "w1")
            r = H.devices.put(w, dev["id"], None, "a1") if world else H.devices.put_record("w1", dev["id"], None, by="a1")
            res[(preg, world)] = r
            if preg and (r is None or T.of_hive(H, hive, "w1") or T.herself(H, "w1") != was): bad.append((kind, preg, world, r))
        if res[(None, False)] is not None:
            stubs.append((kind, res[(None, False)])); continue
        for where in ("record", "entry"):
            H, hive = T.stand(); HS.device(H, hive, kind); dev = T.dev_of(H, hive, kind)
            T.adult(H, None); H.devices.put_record("w1", dev["id"], None, by="a1")
            t = H.now(); mgr = H.s.npcs
            bp = {"father": "m1", "t0": round(t-60*GD,1), "due": round(t+20*GD,1)}
            rec = mgr.load_record("w1")
            if where == "record": rec["body"]["pregnant"] = dict(bp, paused=round(t,1))
            else: mgr.index["w1"]["preg"] = dict(bp)
            mgr._write(rec); hive["alarm"] = 0.3
            H.s.clock.t += 3.5*GD
            seen = len(errors._seen)
            H._heal_let_go()
            rec = mgr.records["w1"]; now = rec["body"].get("pregnant") or {}
            ok = not T.of_hive(H, hive, "w1") and not T.lists_of(H, hive, "w1") and abs(now.get("due",0)-bp["due"]-3.5*GD) < 0.3 and "paused" not in now and hive["alarm"] == 0.3 and len(errors._seen) == seen and not rec.get("ahold")
            if not ok: bad.append((kind, "load", where, now.get("due",0)-bp["due"], T.lists_of(H, hive, "w1"), len(errors._seen)-seen))
        n += 1
    except Exception as e:
        bad.append((kind, "EXC", repr(e)))
print("kinds driven whole", n, "not driven", stubs); print("BAD", len(bad)); [print(b) for b in bad]
