"""plan_ab.py <tree>: sha256 of every blueprint (v2: two seeds x three sizes x five doctrines, cells, tiles and plan; v1: one seed) that a
tree builds.  Run in two trees and compare: a branch that must change nothing in a built hive prints the same lines."""
import hashlib, json, os, sys
root = os.path.abspath(sys.argv[1])
sys.path.insert(0, root)
sys.dont_write_bytecode = True
from sentient.hollow import hive_gen as HG
from sentient.hollow import hive2 as H2
from sentient.world import blocks as B
G2 = H2 if hasattr(H2, "build_hive2") else __import__("sentient.hollow.hive2.gen", fromlist=["x"])


def raw(v):
    return v.tobytes() if hasattr(v, "tobytes") else bytes(v) if isinstance(v, (bytes, bytearray)) else repr(v).encode()


def digest(p):
    h = hashlib.sha256()
    g = p.get("grid")
    if g is not None:
        h.update(raw(g.ids))
        h.update(repr(sorted(g.meta.items()) if isinstance(g.meta, dict) else raw(g.meta)).encode())
    for k in ("tiles", "blocks"):
        t = p.get(k)
        if t is not None:
            h.update(repr(sorted(t.items(), key=repr) if isinstance(t, dict) else t).encode())
    h.update(json.dumps({k: v for k, v in p.items() if k not in ("grid", "tiles", "blocks", "columns", "stats")}, sort_keys=True, default=repr).encode())
    return h.hexdigest()[:32]


n = 0
for size in HG.SIZES:
    for doc in ("harvest", "labor", "archive", "transport", "choir"):
        for seed in (4242, 90210):
            p = G2.build_hive2(seed, doc, size)
            print("v2", size, doc, seed, len(p["devices"]), digest(p), flush=True); n += 1
        p = HG.build_hive(4242, doc, size)
        print("v1", size, doc, 4242, len(p.get("devices") or ()), digest(p), flush=True); n += 1
print("# plans", n, "blocks known", len(B.BLOCKS), file=sys.stderr)
