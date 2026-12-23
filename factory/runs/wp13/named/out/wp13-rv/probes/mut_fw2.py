"""Mutations against tests/test_hollow_framework2.py (in-process, nothing written): each framework rule removed must
turn its section red."""
import contextlib, importlib.util, io, os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("tfw2", os.path.join(ROOT, "tests", "test_hollow_framework2.py"))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
from sentient.hollow import devices as D
from sentient.hollow import hooks as HK
ORIG_LS = D.Devices.__dict__["_look_slot"].__func__

def run(name, section, apply, undo):
    T.FAILS.clear()
    apply()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            section()
    finally:
        undo()
    print(("CAUGHT " if T.FAILS else "MISSED ") + name, T.FAILS[:1])

o = {}
def patch(mod, attr, val):
    o[(mod, attr)] = getattr(mod, attr)
    setattr(mod, attr, val)
def unpatch(mod, attr):
    setattr(mod, attr, o.pop((mod, attr)))

run("F-9 temp band ignored", T.temp_band, lambda: patch(D, "temp_band", lambda kind, gen=1: D.HALL_BAND), lambda: unpatch(D, "temp_band"))
run("G-1 looks never written", lambda: T.looks_written(5), lambda: patch(D.Devices, "_look_slot", staticmethod(lambda dev, slot, look: None)), lambda: unpatch(D.Devices, "_look_slot"))
run("G-1 looks never cleared", lambda: T.looks_written(5),
    lambda: patch(D.Devices, "_look_slot", staticmethod(lambda dev, slot, look: ORIG_LS(dev, slot, look) if look else None)),
    lambda: unpatch(D.Devices, "_look_slot"))
run("F-7 pw = hive power", T.power_and_state, lambda: patch(D, "_eco", lambda: type("E", (), {"power_at": staticmethod(lambda h, d: h.get("power", 1.0))})), lambda: unpatch(D, "_eco"))
run("N-7/F-14 st unfiltered", T.power_and_state, lambda: patch(D, "published", lambda dev: dict(dev.get("st") or {})), lambda: unpatch(D, "published"))
run("P-5 hold.k = k.pose", T.hold_k, lambda: patch(D, "pose_of", lambda k, slot=0: getattr(k, "pose", None)), lambda: unpatch(D, "pose_of"))
run("N-4 consoles ignored", T.consoles, lambda: patch(D.Devices, "_consoles", lambda self, hive: {}), lambda: unpatch(D.Devices, "_consoles"))
run("3.2 end_t = 0", T.session_end, lambda: patch(D, "session_end", lambda Dv, hive, dev, slot, ah, now, nid=None: ah.__setitem__("end_t", 0) or 0), lambda: unpatch(D, "session_end"))
run("3.8 sc from the anchor", T.geometry, lambda: patch(D.Devices, "geometry", (lambda g: (lambda self, hive, dev: dict(g(self, hive, dev), sc=[[0.0, 0.0, 0.0, 0.0] for _ in dev.get("body") or ()])))(D.Devices.geometry)), lambda: unpatch(D.Devices, "geometry"))
run("8.1 spec not moved", T.geometry, lambda: patch(D.Devices, "_spec_v2", staticmethod(lambda dev, spec, to_world, rot: None)), lambda: unpatch(D.Devices, "_spec_v2"))
run("cage_blame fixed 60 m", T.cage_blame, lambda: patch(HK, "cage_blame", lambda mgr, n: (lambda H: (lambda hv: None if hv is None else ((n.d.get("taken") or {}).get("by") or hv.get("cantor") or "hive:" + hv["id"]))(H.hive_at(n.pos, r=60.0)))(HK.H_of(mgr))), lambda: unpatch(HK, "cage_blame"))
