import sys; sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/server")
import mount as M
from mount import CM, D, ECO, HS, KS, P, errors
M.mount(); H, hive, dev = M.stand(); n = M.person(H, "w", seed=3); H.devices.put(n, dev["id"]); M.ticks(H, 1.4, 1.0)
C = P.compiled("demo"); print({v: (x.cls, x.on, x.hold, x.arg and x.arg.kind if hasattr(x.arg, "kind") else x.arg, x.effect) for v, x in C.verbs.items()})
print("dial", M.press(H, dev, "dial", "machine", None, ["pace", 0.6]), P.dial(dev, "pace"), dev["p"])
print("dial up", M.press(H, dev, "dial", "machine", None, ["pace", 0.9]), P.dial(dev, "pace"))
print("halt", M.press(H, dev, "halt", "tamper"), dev["st"], dev["proc"], dev.get("sab"), hive.get("alarm"))
print("halt again", M.press(H, dev, "halt", "tamper"))
print("restart as a verb", M.press(H, dev, "restart", "machine"))
print("free", M.press(H, dev, "free", "held", 0), dev["occ"])
print("free held", M.press(H, dev, "free", "held", 0), dev["occ"])
print([m for c, m in H.s.sent if isinstance(m, dict) and m.get("t") == "hdev_result"][-4:])
print(dict(D.REFUSED), dict(D.MONOTONE), errors.counts())
