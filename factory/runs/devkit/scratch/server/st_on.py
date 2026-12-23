"""`st.on` as the browser gets it, for a kind whose row (like all 33 stubs) does not declare it."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/server")
import mount as M
from mount import D, ECO, HS, KS, P, errors
from sentient.hollow import kspec
new = [k for k in kspec.KINDS if not KS.live(k)]
print(len(kspec.KINDS), "keys in kspec.KINDS;", len(new), "not live; of these with `on` in st:", [k for k in new if "on" in (KS.spec(k).get("st") or {})],
      "| live ones with it:", [k for k in kspec.KINDS if KS.live(k) and "on" in (KS.spec(k).get("st") or {})])
M.mount(); H, hive, dev = M.stand(); show = lambda w: print("  %-22s tile.st %s  pw %s" % (w, H.devices.tile(hive, dev)["st"], H.devices.tile(hive, dev)["pw"]))
show("new"); n = M.person(H, "w", seed=3); H.devices.put(n, dev["id"]); M.ticks(H, 1.2); show("running, a woman in it")
print("  sabotage stop ->", ECO.sabotage(H, hive, dev, "stop", "p") if True else None); M.ticks(H, 1.2); show("stopped")
hand = next((a for a in ("cantor", "hive", hive["id"]) if D.hive_hand(H, hive, a)), None)
print("  a hand of the hive that hive_hand accepts:", hand, "-> restart", D.KINDS["demo"].restart(H, hive, dev, by=hand)); M.ticks(H, 1.2); show("restarted")
print(errors.counts(), dict(D.GUARDED))
