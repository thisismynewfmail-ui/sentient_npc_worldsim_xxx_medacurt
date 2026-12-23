"""Probe P8: the fuzz's I-TRAP failure on FUZZ_SEED=12345 (tk_lab 'bleed' offered with someone on it).  Hypothesis: the
walk's 'fill' lever (hollowstand.hold_in) puts a woman in without a push, so the offers this browser holds are the
ones made while the device was empty (stale); the real Devices.put pushes (touch now) and the engine re-offers.  Run the
same walks (a) as the fuzz does, (b) with a push after each fill, and (c) checking that a stale trap offer is refused at
receipt (the precondition) and changes nothing."""
import os, sys, json
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
os.environ["FUZZ_SEED"] = "12345"
import test_hollow_controls_fuzz as F
from sentient.hollow import devices as DV, panel as P
import collections

F.stand_ins()
seed = F.run_seed("tk_lab")
def walks(n=60):
    bad = []
    st = collections.Counter()
    for i in range(n):
        bad.extend(F.walk("tk_lab", seed + i, F.STEPS, st))
    return bad

a = walks()
print("as the fuzz does:", len(a), a[:2])
real = F.hold_with_clock
def pushed(H, hive, dev, n, slot, in_world=True):
    r = real(H, hive, dev, n, slot, in_world)
    H.devices.touch(dev, now=True)          # (what Devices.put does after a put)
    return r
F.hold_with_clock = pushed
b = walks()
print("with the push a real put makes:", len(b), b[:2])
