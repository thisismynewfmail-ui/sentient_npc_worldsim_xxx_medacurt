import sys; sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/server")
import mount as M
from mount import CM, D, ECO, HS, KS, P, errors
mod = M.mount(); k = D.KINDS["demo"]
H, hive, dev = M.stand(); n = M.person(H, "w1", seed=3)
print(H.devices.put(n, dev["id"])); print(n.d["ahold"], dev["g"], dev["looks"], dev["body"])
H, hive, dev = M.stand(); n = M.person(H, "w", seed=3); H.devices.put(n, dev["id"]); n.d["med"]["strain"] = 0.4; n.d["ahold"]["end_t"] += 5000
on = CM.tick; log = []
def tk(H_, n_, h_, d_, k_, ah_, rt_, dtc_, now_, evs_):
    log.append((round(H.s.tick_n*.05, 2), round(now_), round(dtc_, 2), list(evs_), round(n_.body.energy, 2), n_.body.unconscious, ah_.get("ease"), round(ah_.get("fidget", 0), 2)))
    return on(H_, n_, h_, d_, k_, ah_, rt_, dtc_, now_, evs_)
CM.tick = tk
M.ticks(H, 60.0, 60.0)
for x in log[:70]: print(x)
print(n.d.get("ahold"), errors.counts())
