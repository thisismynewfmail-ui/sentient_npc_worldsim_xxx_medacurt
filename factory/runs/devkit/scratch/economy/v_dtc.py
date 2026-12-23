"""How many clock seconds does work() get, near, far, remote?  And bg for a woman out of the world?"""
import sys, collections
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
import run_demo as R
from run_demo import *
import dev_demo
TE.register_standins(); R.install()
got = collections.defaultdict(list)
w0, b0 = dev_demo.Demo.work, D.KINDS["demo"].__class__.bg
def work(self, H, hive, dev, dtc, now): got["work"].append(round(dtc, 2)); return w0(self, H, hive, dev, dtc, now)
dev_demo.Demo.work = work
bg0 = dev_demo.Demo.bg
def bg(self, H, hive, dev, slot, nid, sm, dtc, now): got["bg"].append(round(dtc, 2)); return bg0(self, H, hive, dev, slot, nid, sm, dtc, now)
dev_demo.Demo.bg = bg
for tier, dt in (("near", 1.0), ("far", 20.0), ("remote", 120.0)):
    for n in (1, 3):
        got.clear()
        try: H, hive, devs = R.hive_of(n=n) if "n" in R.hive_of.__code__.co_varnames else R.hive_of()
        except Exception as e: print("hive_of", e); break
        R.go(H, hive, 24.0 * 0.2, dt=dt)
        for what in ("work", "bg"):
            c = collections.Counter(got[what]); print(tier, "benches", n, "devices", len(hive["devices"]), what, "turns", len(got[what]), "dtc", dict(c.most_common(5)))
