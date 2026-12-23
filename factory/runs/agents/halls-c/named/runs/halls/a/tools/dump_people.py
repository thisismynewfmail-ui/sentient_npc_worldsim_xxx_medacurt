"""People for the offline renderer: four women, the Hollow's units in their true forms, every kind's row, and per kind the server's own
hold snapshots.    dump_people.py <worktree> <out.json>     (the same data tools/hollow_devices_gallery.mjs asks for)"""
import json, os, random, sys, traceback
sys.dont_write_bytecode = True
W, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, W); sys.path.insert(0, os.path.join(W, "tests"))
from sentient.world import blocks as B
from sentient.items import clothing as C, items as I
from sentient.life.npc import make_npc, NPC
from sentient.hollow import devices as D, kindspec as KS
out = {"registry": B.client_registry(), "clothes": C.client_templates(), "items": I.client_registry(), "notes": []}
out = {**out, "women": [], "units": {}, "kinds": {}, "snaps": {}}
if isinstance(out["registry"], list): out["registry"] = {"blocks": out["registry"]}
rng = random.Random(7)
for i, (cult, age) in enumerate([("neo", 24), ("elder", 31), ("hearth", 37), ("neo", 42)]):
    d = make_npc(rng, "g%d" % i, None, None, culture=cult, sex="f", age=age, wealth_tier=2)
    app = NPC(d).appearance(); out["women"].append({"app": app, "look": D.look_of_app(app), "name": d["name"]})
try:
    from sentient.hollow.units import make_alien
    for caste in ("wright", "drone", "keeper", "cantor"):
        out["units"][caste] = NPC(make_alien(random.Random(11 + len(caste)), "u_" + caste, {"id": "g1", "alien_name": "the choir"}, caste, "neo", None, 4242)).appearance()
except Exception as e: out["notes"].append("units: %r" % (e,))
for k, r in KS.SPECS.items():
    out["kinds"][k] = {"deck": [int(x) for x in (r.get("deck") or ())], "slots": int(r.get("slots") or 0), "pose": r.get("pose"), "crowned": bool(r.get("crowned"))}
try:
    import hollowstand as HS
    H = HS.stand_h(); hive = HS.v1_hive(H)
    for i, k in enumerate(sorted(out["kinds"])):
        if k not in D.KINDS: out["notes"].append(k + ": no server part"); continue
        try:
            dev = HS.device(H, hive, k); held = []
            for s in range(int(dev.get("slots") or 0)):
                w = HS.woman(H, "w_%s_%d" % (k, s), seed=100 + 7 * i + s, age=24.0 + (i + s) % 18); HS.hold_in(H, hive, dev, w, s); held.append(w)
            out["snaps"][k] = [{a: b for a, b in H.devices.snap(w).items() if a != "at"} for w in held]
        except Exception: out["notes"].append(k + ": " + traceback.format_exc(limit=2).strip().splitlines()[-1])
except Exception: out["notes"].append("stand-in hive: " + traceback.format_exc(limit=2).strip().splitlines()[-1])
json.dump(out, open(OUT, "w")); print("women", len(out["women"]), "units", len(out["units"]), "kinds", len(out["kinds"]), "snaps", len(out["snaps"]), out["notes"])
