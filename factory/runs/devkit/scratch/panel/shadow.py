"""Whose table do the suites judge under the key `orrery`?  Run from a worktree that holds the stubs."""
import os, sys
sys.argv = sys.argv[:1]; sys.dont_write_bytecode = True
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests")]
from sentient.hollow import devices as DV, kindspec as KS, panel as P
print("before the suite is imported:", type(DV.KINDS["orrery"]).__module__, "row module", (KS.SPECS.get("orrery") or {}).get("module"), "live", (KS.SPECS.get("orrery") or {}).get("live"), "slots", DV.KINDS["orrery"].slots)
import test_hollow_panel as TP
print("after:                       ", type(DV.KINDS["orrery"]).__module__, "row module", (KS.SPECS.get("orrery") or {}).get("module"), "live", (KS.SPECS.get("orrery") or {}).get("live"), "slots", DV.KINDS["orrery"].slots, "legacy", P.compiled("orrery").legacy)
