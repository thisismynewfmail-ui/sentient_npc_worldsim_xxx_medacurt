# from_t.py <T's data folder> <out>: T's dump as the place my look tool reads (world.bin, data.json)
import json, struct, sys, os
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
meta = json.load(open(src + "/meta.json")); reg = json.load(open(src + "/registry.json")); buf = open(src + "/chunks.bin", "rb").read(); VOL = 16 * 16 * 128
with open(out + "/world.bin", "wb") as f:
    for cx, cz, off, *_ in meta["chunks"]:
        tl = struct.unpack_from("<I", buf, off + 16)[0]; p = buf[off:off + 20 + VOL * 3 + tl]; f.write(struct.pack("<I", len(p)) + p)
D = {"registry": reg, "plan": meta["plan"]}
for k, v in meta.items():
    if k not in ("chunks", "plan", "registry"): D.setdefault(k, v)
json.dump(D, open(out + "/data.json", "w"))
print({k: (type(v).__name__, len(v) if hasattr(v, "__len__") else v) for k, v in D.items()})
# (what my look tool's client asks besides)
b = D["hive"]["bounds"]; D["hives"] = [{"id": D["plan"]["hive"], "name": "Test", "x": D["hive"]["x"], "z": D["hive"]["z"], "y": D["hive"]["y"], "r": 60, "visited": True, "alive": True, "near": None, "size": D["size"], "doctrine": D["doctrine"]}]; D["states"] = []
json.dump(D, open(out + "/data.json", "w"))
