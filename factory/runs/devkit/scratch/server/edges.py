"""Small facts, each by a run."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/server")
import mount as M
from mount import CM, D, ECO, HS, KS, P, errors
from sentient.hollow import logistics as LOGI
M.mount(); H, hive, dev = M.stand()
print("1. knowledge through ECO.put, and what study reads after:")
for k in sorted(KS.KNOWLEDGE):
    got = ECO.put(hive, k, 0.1, dev); print("   %-13s put -> %s  study %s  in the hive %r" % (k, got, ECO.study(hive, k), hive["eco"].get(k, hive.get(k, "-")) if k not in hive["eco"]["study"] else "study"))
print("   learn with a sub:", ECO.learn(hive, "hands", 0.1, sub="lute"), ECO.study(hive, "hands", "lute"))
print("2. LOGI.RIDES", LOGI.RIDES)
for r in ("salt", "haem"):
    s0 = ECO.stock_of(hive, r); LOGI.put(hive, r, 3.0, dev); print("   LOGI.put(%s, 3.0): stock +%.2f tray %r" % (r, ECO.stock_of(hive, r) - s0, dev.get("tray")))
for r in ("torque", "flow", "calm", "nonsense"):
    print("   ECO.put(%s) -> %s" % (r, ECO.put(hive, r, 0.5, dev)))
print("   what a put instant line became:", {k: v for k, v in hive["eco"]["stock"].items() if k in ("torque", "flow", "calm")}, "| the line itself:", {k: hive["eco"]["line"][k] for k in ("torque", "flow", "calm")})
hive["eco"]["stock"]["haem"] = 1.0; LOGI.put(hive, "haem", 3.0, dev); print("   haem with room:", hive["eco"]["stock"]["haem"], "cap", ECO.cap_of(hive, "haem"), "| salt spilled so far:", hive["eco"]["stats"].get("spill") if isinstance(hive["eco"].get("stats"), dict) else "?")
print("3. resume on a kind whose st has no 'on':"); dev["st"].pop("on"); ECO.sabotage(H, hive, dev, "stop", "p"); print("   after stop", dev["st"], ECO.running(dev)); ECO.resume(dev, "hive", hive); print("   after resume", dev["st"], ECO.running(dev))
print("4. my own ah['ease'] for my own stop:"); H, hive, dev = M.stand(); n = M.person(H, "w", seed=3); H.devices.put(n, dev["id"]); M.ticks(H, 1.2)
n.d["ahold"]["ease"] = "mine"; M.ticks(H, 0.2); print("   0.2 s later:", n.d["ahold"].get("ease"))
print("5. an event word the row does not know, and a literal % in the memory text:")
rt = n.ahold_rt; r = CM.tick(H, n, hive, dev, D.KINDS["demo"], n.d["ahold"], rt, 1.0, H.now(), ["no_such_word"]); print("   unknown word ->", r, errors.counts())
print("6. a lever refused: restart by the player", D.KINDS["demo"].restart(H, hive, dev, by="p"), "by nobody", D.KINDS["demo"].restart(H, hive, dev))
print("7. session_s:", D.KINDS["demo"].session_s(H, hive, dev, 0, {}), "| end_t - now:", round(n.d["ahold"]["end_t"] - n.d["ahold"]["t"], 1))
print("8. slots of the record:", sorted(dev), "| ah:", sorted(n.d["ahold"]), "| taken:", sorted(H.s.npcs.index["w"]["taken"]), "| proc", dev["proc"])
print("9. body_at", D.KINDS["demo"].body_at(dev, 0), "g", dev["g"], "body", dev["body"], "stand", dev["stand"], "a", dev["a"])
print("10. tile", H.devices.tile(hive, dev)); print("    state", {k: v for k, v in H.devices.state(hive, dev).items() if k in ("lk", "g", "cfg", "pw")})
print("11. field names of the med of a taken woman:", sorted(n.d["med"]))
print("12. hollow fx sent on a put and a release:"); H.s.app.sent.clear(); H.devices.release(n, "freed", by="p"); H.devices.put(n, dev["id"]); print("   ", [m.get("k") or m.get("fx") or m.get("t") for m in [x if isinstance(x, dict) else x[-1] for x in H.s.app.sent]])
