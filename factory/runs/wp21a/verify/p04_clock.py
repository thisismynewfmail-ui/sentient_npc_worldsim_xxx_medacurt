"""Probe P4/P5: the session clock on real v1 kinds in a stand-in v2 hive (in the world): put -> end_t; past it the
kind's ease and the 'done' ask (with the v1 Cantor's ask - what it does to her); HELD_BOUND past it with no move the
bound (where she is, her crown, her mind); a save/reload of her record mid-session never raises her end; a recovery
kind and a niche have no clock."""
import os, sys, json
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import devices as DV, cantor as CANTOR
from sentient.life.memory import GAME_HOUR as GH

def run(kind, crowned=False, ask_real=True):
    H = HS.stand_h()
    if not hasattr(H.s.npcs, "entity_pos"):
        H.s.npcs.entity_pos = lambda nid: None
    hive = HS.v2_hive(H, kinds=())
    dev = HS.device(H, hive, kind, deck=1, i=901)
    w = HS.woman(H, "clk_%s" % kind, seed=5, age=30.0)
    w.next_perceive = 1e18
    a = dev["a"]
    w.pos = [a[0] + 0.5, a[1], a[2] - 0.5]
    H.s.npcs.active[w.id] = w
    if crowned:
        w.d["crown"] = {"hive": hive["id"], "by": "a1", "t": H.now(), "grip": 0.85, "will": 0.0}
    t0 = H.now()
    why = H.devices.put(w, dev["id"], 0, by="u1")
    ah = w.d.get("ahold") or {}
    tk = (H.s.npcs.index.get(w.id) or {}).get("taken") or {}
    out = {"kind": kind, "put": why, "end_t": (ah.get("end_t") - t0) if ah.get("end_t") is not None else None,
           "mirror": (tk.get("end_t") - t0) if tk.get("end_t") is not None else None}
    asked = []
    real = CANTOR.ask
    def spy(H_, hive_, dev_, nid, why_="failing"):
        asked.append((round(H.now() - t0, 1), why_))
        return real(H_, hive_, dev_, nid, why_) if ask_real else False
    CANTOR.ask = spy
    trail = []
    try:
        end = ah.get("end_t")
        horizon = (end - t0 + DV.HELD_BOUND + 10.0) if end is not None else 3 * GH
        t = 0.0
        while t < horizon and w.d.get("ahold") is not None:
            for _ in range(2):
                H.s.tick_n += 1
                H.s.clock.t += 0.5
                H.devices.update_held(w, 0.5, 0.01, H.now())
            t += 1.0
    finally:
        CANTOR.ask = real
    out["asked"] = asked[:4]
    out["held_after_s"] = round(H.now() - t0, 1)
    out["still_held"] = w.d.get("ahold") is not None
    out["orders"] = [(o.get("to"), o.get("why")) for o in hive.get("orders") or () if o.get("id") == w.id]
    out["crown_on"] = bool(w.d.get("crown"))
    out["off"] = w.d.get("hollow_off")
    out["log"] = [e.get("text") for e in (getattr(H, "events", None) or [])][-3:]
    return out

for kind, cr in (("echo", False), ("memory", False), ("cocoon", False), ("loom", True), ("dynamo", True),
                 ("cradle", False), ("berth", False), ("rest", False), ("frame", False)):
    try:
        print(json.dumps(run(kind, cr), default=str))
    except Exception as e:
        import traceback; traceback.print_exc()
