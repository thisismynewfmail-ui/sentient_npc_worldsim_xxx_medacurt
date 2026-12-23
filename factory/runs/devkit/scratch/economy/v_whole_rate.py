"""U-E reads a rate as the whole machine's where eco_units says 1 (test_hollow_kind.py ue(), since c6ac9db) - but rates() still looks for
row x places, never finds it and goes on to the 38 h window, handovers and all.  The same beam with rates() told the right number."""
import sys, os
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
sys.argv = ["v_places.py"]
import runpy, io, contextlib
out = io.StringIO()
with contextlib.redirect_stdout(out):
    g = runpy.run_path("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/scratch/economy/v_places.py")
T = g["T"]
line = lambda: [l for l in out.getvalue().splitlines() if "U-E  water" in l]
print("as it is :", line()[0][:190])
orig = T.rates
def rates(r, want, setup=None):
    probe = T.full_of_fit(r, "probe")
    mk = r.f("makes") or {}
    return orig(r, {x: (float(mk[x]) if v and T.near(T.own_units(probe, x), 1.0, 0.02) else v) for x, v in want.items()}, setup)
T.rates = rates
out.truncate(0); out.seek(0)
with contextlib.redirect_stdout(out): T.run_kind("beam_a", only=("U-E",))
print("repaired :", line()[0][:190])
