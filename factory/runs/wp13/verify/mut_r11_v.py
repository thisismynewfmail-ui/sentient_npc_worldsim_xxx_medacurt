"""Verifier's own mutations against R-11 (in-process, nothing written)."""
import copy, importlib.util, os, sys, io, contextlib
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("treg", os.path.join(ROOT, "tests", "test_hollow_registry.py"))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
from sentient.hollow import kindspec as K, cantor as C
def run(name, apply, undo, seeds=(20261214, 5, 99)):
    caught = False
    for sd in seeds:
        T.FAILS.clear()
        apply()
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                T.r11_world(sd)
        finally:
            undo()
        if T.FAILS:
            caught = True
            break
    print(("CAUGHT " if caught else "MISSED ") + name)
# 1. the store's roll mark 0.15 -> 0.25 (both berth rules)
br = copy.deepcopy(K.SPECS["berth"]["exit"])
def a1():
    K.SPECS["berth"]["exit"] = [([c if c[0] != "roll" else ["roll", "<", 0.25] for c in r], to, why) for r, to, why in br]
def u1(): K.SPECS["berth"]["exit"] = br
run("berth roll 0.15 -> 0.25", a1, u1)
# 2. the store's unread clause dropped (a read woman also sent to the memory loom)
def a2():
    K.SPECS["berth"]["exit"] = [([["roll", "<", 0.15]], ("memory",), "needed")] + br[1:]
def u2(): K.SPECS["berth"]["exit"] = br
run("berth unread clause dropped", a2, u2)
# 3. the live record's read not seen (taken None)
orig = C.exit_of
def a3():
    def bad(H, kind, nid, sm, n, med, ah, doctrine, rng, now=None):
        return orig(H, kind, nid, sm, None, med, ah, doctrine, rng, now)
    C.exit_of = bad
def u3(): C.exit_of = orig
run("memory: the live record's read ignored", a3, u3)
# 4. the pens' failing destination: every recovery kind (adds the berth)
om = K.mend_kinds
def a4(): K.mend_kinds = lambda gen=1: ("cradle", "berth")
def u4(): K.mend_kinds = om
run("pens: failing to cradle or berth", a4, u4)
# 5. ask's recovery order reversed
orf = K.recovery_for
def a5(): K.recovery_for = lambda need=None, gen=1: tuple(reversed(orf(need, gen)))
def u5(): K.recovery_for = orf
run("recovery_for reversed (exit_of, ask)", a5, u5)
# 6. the staff gate's strain mark 0.3 -> 0.35
ost = list(K.REST_MARKS["staff"])
def a6(): K.REST_MARKS["staff"] = [c if c[0] != "med.strain" else ["med.strain", "<=", 0.35] for c in ost]
def u6(): K.REST_MARKS["staff"] = ost
run("staff gate strain 0.3 -> 0.35", a6, u6)
# 7. the cradle's rested exit hush mark 0.35 -> 0.3
cr = copy.deepcopy(K.SPECS["cradle"]["exit"])
def a7(): K.SPECS["cradle"]["exit"] = [([c if c[0] != "med.hush" else ["med.hush", ">=", 0.3] for c in r], to, why) for r, to, why in cr]
def u7(): K.SPECS["cradle"]["exit"] = cr
run("cradle rested hush 0.35 -> 0.3", a7, u7)
# 8. the crowned walk set without the vine (cantor._order)
okw = K.kinds_with_hook
def a8(): K.kinds_with_hook = lambda hook, gen=1: () if hook == "serve" else okw(hook, gen)
def u8(): K.kinds_with_hook = okw
run("_order: no feeder in the crowned walks", a8, u8)
