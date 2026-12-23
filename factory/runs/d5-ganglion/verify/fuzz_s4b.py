"""test_hollow_controls_fuzz.py's S4 with two Ganglions in its stand-in hive (the saved plan was made before this kind: S4 finds 0 verbs)."""
import sys, os, copy
sys.dont_write_bytecode = True
r = os.getcwd(); sys.path[:0] = [r + "/tests", r]
import hollowstand as HS
load = HS.load_plan
def plan(*a, **k):
    p = copy.deepcopy(load(*a, **k)); ds = p["devices"]
    for want in (1, 2):
        i = next(i for i, d in enumerate(ds) if d["kind"] == "frame" and int(d.get("deck", 1)) == want) if any(d["kind"] == "frame" and int(d.get("deck", 1)) == want for d in ds) else next(i for i, d in enumerate(ds) if int(d.get("deck", 1)) == want and d["kind"] not in ("pen", "stand") and i > 20)
        x = copy.deepcopy(ds[i]); x["kind"] = "ganglion"; x["id"] = "g%d" % want
        if "at" in x: x["at"] = [x["at"][0] + 3, x["at"][1], x["at"][2] + 3]
        ds.append(x)
    return p
HS.load_plan = plan
import test_hollow_controls_fuzz as Z
tw = Z.twin_world
def twin_world(seed):
    H, hive = tw(seed)
    for i, d in enumerate(sorted((d for d in hive["devices"].values() if d["kind"] == "ganglion"), key=lambda d: d["id"])):
        w = HS.woman(H, "in_g%d" % i, seed=seed + i, age=28.0)
        Z.hold_with_clock(H, hive, d, w, 0, in_world=True)
    Z.ECO.settle(H, hive, 1.0, H.now())
    return H, hive
Z.twin_world = twin_world
if __name__ == "__main__":
    print([k for k in ("ganglion",)], flush=True)
    H, hive = Z.twin_world(1)
    print([(d["id"], d["deck"], d["occ"]) for d in hive["devices"].values() if d["kind"] == "ganglion"])
    Z.sec_care(["ganglion"])
