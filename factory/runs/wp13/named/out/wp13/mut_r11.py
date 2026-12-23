"""Mutations against R-11 (in-process, nothing written): each must turn the world check red."""
import copy, importlib.util, os, sys, random
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("treg", os.path.join(ROOT, "tests", "test_hollow_registry.py"))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
from sentient.hollow import kindspec as K, cantor as C
def run(name, apply, undo):
    T.FAILS.clear()
    apply()
    try:
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            T.r11_world(20261214)
    finally:
        undo()
    print(("CAUGHT " if T.FAILS else "MISSED ") + name, T.FAILS[:1])
fr = copy.deepcopy(K.SPECS["frame"]["exit"])
def a1(): K.SPECS["frame"]["exit"] = [([["med.plasma", ">=", 0.5]], ("cradle", "berth"), "drained")]
def u1(): K.SPECS["frame"]["exit"] = fr
run("frame drained at 0.5", a1, u1)
orig = C.exit_of
def a2():
    def bad(H, kind, nid, sm, n, med, ah, doctrine, rng, now=None):
        r = orig(H, kind, nid, sm, n, med, ah, doctrine, rng, now)
        return (None, None) if r[1] == "failing" else r
    C.exit_of = bad
def u2(): C.exit_of = orig
run("failing check dropped", a2, u2)
ow = K.V1["wants"]["harvest"]
def a3(): K.V1["wants"]["harvest"] = ("cocoon", "frame", "organ")
def u3(): K.V1["wants"]["harvest"] = ow
run("harvest wants reordered", a3, u3)
os_ = K.V1["staff"]
def a4(): K.V1["staff"] = (("dynamo", [["hive.power", "<", 0.9]]),) + os_[1:]
def u4(): K.V1["staff"] = os_
run("staff power mark 0.9", a4, u4)
osrc = K.staff_sources
def a5(): K.staff_sources = lambda gen=1: ("cradle", "berth")
def u5(): K.staff_sources = osrc
run("rested sources reversed", a5, u5)
