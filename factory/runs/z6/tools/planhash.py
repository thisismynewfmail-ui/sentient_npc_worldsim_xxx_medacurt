"""planhash.py <root> <out.json> [size,...] [doctrine,...] [seed,...]: hashes of every plan built by the generator in <root>
(grid ids, meta, tiles, columns, and the rest's JSON in its own key order without stats.build_s and 'variant')."""
import hashlib, json, os, sys, time
root, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, root)
sys.dont_write_bytecode = True
from sentient.hollow import hive_gen2 as G
assert os.path.realpath(G.__file__).startswith(os.path.realpath(root)), G.__file__
sizes = sys.argv[3].split(",") if len(sys.argv) > 3 else ["small", "medium", "large"]
docs = sys.argv[4].split(",") if len(sys.argv) > 4 else ["harvest", "labor", "archive", "transport", "choir"]
seeds = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else [1234, 77]
grown = {"small": [], "medium": [{"slot": "grow:alcove:3:1", "kind": "palate"}], "large": [{"slot": "grow:frame:1"}]}
res = {}
t0 = time.time()
kw = {"variant": 0} if "variant" in G.build_hive2.__code__.co_varnames[:G.build_hive2.__code__.co_argcount] else {}
for s in sizes:
    for d in docs:
        for sd in seeds:
            p = G.build_hive2(sd, d, s, grown=grown[s], strict=True, **kw)
            g = p["grid"]
            rest = {k: v for k, v in p.items() if k not in ("grid", "tiles", "columns", "variant")}
            rest["stats"] = {k: v for k, v in p["stats"].items() if k != "build_s"}
            h = lambda b: hashlib.sha256(b).hexdigest()[:16]
            res["%s/%s/%d" % (s, d, sd)] = {
                "ids": h(g.ids.tobytes()), "meta": h(bytes(g.meta)), "tiles": h(repr(list(p["tiles"].items())).encode()),
                "columns": h(repr(list(p["columns"].items())).encode()), "box": repr(g.box),
                "rest": {k: h(json.dumps(v).encode()) for k, v in rest.items()}, "keys": list(rest)}
json.dump(res, open(out, "w"), indent=0)
print("%d plans, %.1f s" % (len(res), time.time() - t0))
