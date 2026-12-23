"""Probe P5: a crowned worker's shift (v2 loom, 8 gh) runs out with nobody to move her: the bound sets her down at the
stand - with the crown still on.  What the crown wants of her next (holds._assign) and what its arrival does (the put a
crowned walk ends in): a fresh session, i.e. the F3 bound holds nothing for a crowned worker."""
import os, sys, json
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import devices as DV, cantor as CANTOR, holds as HOLDS

for kind in ("loom", "dynamo"):
    H = HS.stand_h()
    if not hasattr(H.s.npcs, "entity_pos"):
        H.s.npcs.entity_pos = lambda nid: None
    hive = HS.v2_hive(H, kinds=())
    dev = HS.device(H, hive, kind, deck=3 if kind == "dynamo" else 1, i=901)
    w = HS.woman(H, "cb_%s" % kind, seed=5, age=30.0)
    w.next_perceive = 1e18
    a = dev["a"]
    w.pos = [a[0] + 0.5, a[1], a[2] - 0.5]
    H.s.npcs.active[w.id] = w
    w.d["crown"] = {"hive": hive["id"], "by": "a1", "t": H.now(), "grip": 0.85, "will": 0.0, "task": {"k": "device", "dev": dev["id"]}}
    H.devices.put(w, dev["id"], 0, by="a1", how="crown")
    t0 = H.now()
    e0 = w.d["ahold"]["end_t"]
    real = CANTOR.ask
    CANTOR.ask = lambda *a_, **k_: False                 # (no free place for her: nobody moves her)
    try:
        while w.d.get("ahold") is not None and H.now() - t0 < e0 - t0 + DV.HELD_BOUND + 30:
            H.s.tick_n += 1
            H.s.clock.t += 1.0
            H.devices.update_held(w, 1.0, 0.02, H.now())
    finally:
        CANTOR.ask = real
    bound_at = round(H.now() - t0, 1)
    w.body.energy = max(w.body.energy, 0.5)
    task = HOLDS._assign(H, w, w.d["crown"], dict(w.d["crown"].get("task") or {}))
    # the crowned walk ends at the device in a put (holds.Crowned: H.devices.put(npc, task["dev"], how="crown"))
    why = H.devices.put(w, task["dev"], by=w.d["crown"].get("by"), how="crown") if task.get("k") == "device" else "no device task"
    ah2 = w.d.get("ahold") or {}
    print(json.dumps({"kind": kind, "session_end_s": round(e0 - t0, 1), "bound_at_s": bound_at,
                      "crown_on_after_bound": bool(w.d.get("crown")), "crown_task_next": task,
                      "put_again": why, "same_device": ah2.get("dev") == dev["id"],
                      "new_end_s": round(ah2["end_t"] - H.now(), 1) if ah2.get("end_t") else None}))
