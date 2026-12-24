"""Real devices for the integrated hand-over probe: v1 blueprints (every size and rotation) and v2 hives, each device
through the server's own Devices.make and geometry, with every slot's body frame as body_at gives it for women of three
heights (where a live occupant's snapshot stands), and the browser's block registry.
usage: python3 -B dump_hives.py out.json [quick]"""
import json, sys
sys.path.insert(0, ".")
from sentient.world import blocks as B
from sentient.hollow import devices as D, hive_gen, hive_gen2, kindspec as KS
from sentient.build.blueprint import rotate_xz
D.load_kinds()

class Fake:
    _spec_v2 = staticmethod(D.Devices._spec_v2)
    _chute = staticmethod(D.Devices._chute)
    geometry = D.Devices.geometry
    make = D.Devices.make
    def _now(self):
        return 0.0

class N:
    def __init__(self, h):
        self.phen = {"height": h}

def hive_of(name, plan, rot, base=(1000, 0, 2000), y0=40):
    w, d = plan["w"], plan["d"]
    F = Fake()
    def to_world(x, y, z, rot=rot):
        rx, rz = rotate_xz(x, z, w, d, rot)
        return base[0] + rx, y0 + y, base[2] + rz
    out = []
    hive = {"id": "h", "size": plan.get("size"), "devices": {}}
    for spec in plan["devices"]:
        k = D.KINDS.get(spec.get("kind"))
        if k is None:
            continue
        dev = F.make(hive, spec, to_world, rot)
        hive["devices"][dev["id"]] = dev
        row = {"kind": dev["kind"], "a": dev["a"], "f": dev["f"], "slots": dev["slots"] if k.holds else 0, "g": dev["g"], "id": dev["id"], "walk": bool(dev.get("walk"))}
        if k.holds:
            row["pose"] = [D.pose_of(k, i) for i in range(dev["slots"])]
            row["live"] = [[[round(float(v), 3) for v in k.body_at(dev, i, N(h))[0]] + [round(float(k.body_at(dev, i, N(h))[1]), 4)] for h in (1.5, 1.7, 1.92)] for i in range(dev["slots"])]
        out.append(row)
    return {"name": name, "rot": rot, "devices": out}

hives = []
quick = len(sys.argv) > 2
for size in (("large",) if quick else ("small", "medium", "large")):
    plan = hive_gen.build_hive(7, "harvest", size)
    for rot in ((0, 1) if quick else range(4)):
        hives.append(hive_of("v1 %s" % size, plan, rot))
for seed, doc, size in (((5, "harvest", "medium"),) if quick else ((5, "harvest", "medium"), (9, "choir", "small"))):
    try:
        plan = hive_gen2.build_hive2(seed, doc, size, blocks=False)
        ys = [sp["a"][1] for sp in plan["devices"]]
        print("v2 plan keys", sorted(plan)[:60], "w", plan.get("w"), "d", plan.get("d"), "y", min(ys), max(ys))
        plan.setdefault("w", 60); plan.setdefault("d", 60)
    except Exception as e:
        print("v2 %s %s: %r" % (doc, size, e)); continue
    hives.append(hive_of("v2 %s %s" % (doc, size), plan, 1, y0=80))
json.dump({"blocks": B.client_registry(), "hives": hives}, open(sys.argv[1], "w"))
for h in hives:
    kinds = {}
    for r in h["devices"]:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    print(h["name"], "rot", h["rot"], len(h["devices"]), "devices", sum(r["slots"] for r in h["devices"]), "places", kinds)
