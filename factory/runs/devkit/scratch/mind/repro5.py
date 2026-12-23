"""Neighbours: who is paired by which `adjacent` and `channel`, over two devices of the kind in one hall and one in another."""
src = open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/scratch/mind/repro.py", encoding="utf-8").read()
exec(src[:src.index('head("1. an own mode')])
import copy
def pairs(adj, ch, rng=1.6, near=2.0):
    KS.SPECS["demo"]["social"] = {"adjacent": adj, "range": rng, "channel": ch}
    H = HS.stand_h(); hive = HS.v2_hive(H, kinds=("demo",)); d = HS.device(H, hive, "demo")
    for key, dx, hall in (("demo:b", near, d.get("hall")), ("demo:c", 60.0, "another_hall")):
        e = copy.deepcopy(d); e["id"] = key; e["a"] = [d["a"][0] + dx, d["a"][1], d["a"][2]]; e["hall"] = e["room"] = hall; hive["devices"][key] = e
    SOC._GROUPS.clear()
    out = collections.Counter()
    for a, b, r in SOC._groups(hive):
        out["same device" if a[0] == b[0] else "the next device of the hall" if "demo:c" not in (a[0], b[0]) else "a device in another hall", round(r, 2)] += 1
    return dict(out)
for adj, ch, near in (("string", None, 2.0), ("string", "knock", 2.0), ("string", "trunk", 2.0), ("tier", None, 2.0), ("row", None, 2.0), ("row", None, 4.0), (None, "trunk", 2.0), ("ring", "facing", 2.0)):
    print("   adjacent %-8s channel %-7s next device %.0f m on: %s" % (adj, ch, near, pairs(adj, ch, near=near)))
