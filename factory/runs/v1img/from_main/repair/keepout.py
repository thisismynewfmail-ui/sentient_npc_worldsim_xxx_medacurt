"""Repair tool (WP-V1IMG): one keep-out map out of every measured map (her gaze x hair, every garment, builds, heights): for each
2 cm cell (|x|, y) of the device's frame the deepest z anything of hers reaches, and what does. Usage:
python3 -B keepout.py <out.json> <maps...> [--print step] [--not label-prefix,...]"""
import json, sys
args = sys.argv[1:]
step = 0; skip = ()
if "--print" in args: i = args.index("--print"); step = int(args[i + 1]); del args[i:i + 2]
if "--not" in args: i = args.index("--not"); skip = tuple(args[i + 1].split(",")); del args[i:i + 2]
E, L = {}, {}
def put(gx, gy, z, lab):
    q = (abs(gx), gy)
    if z > E.get(q, -9999): E[q] = z; L[q] = lab
for p in args[1:]:
    d = json.load(open(p)); g = d["grid"]; NX = g["NX"]
    if "figs" in d:
        for f in d["figs"]:
            if any(f["label"].split(":")[-1].startswith(s) for s in skip): continue
            for k, v in zip(f["r"][0::2], f["r"][1::2]): y, x = divmod(k, NX); put(x - NX // 2, y, v, f["label"])
    else:
        for part, m in (d.get("EC") or {}).items():
            for k, v in enumerate(m):
                if v > -0.3: y, x = divmod(k, NX); put(x - NX // 2, y, round(v * 1000), "gaze " + part)
json.dump({"E": [[k[0], k[1], v, L[k]] for k, v in E.items()]}, open(args[0], "w"))
print(len(E), "cells")
if step:
    print("  y   " + " ".join("%3d" % (k * 2) for k in range(0, 36)))
    for gy in range(112, 0, -step):
        row = [max([E.get((k, gy - s), -9999) for s in range(step)]) for k in range(0, 36)]
        print("%5.2f " % (gy * .02) + " ".join("  ." if v < -300 else "%3d" % round(v / 10) for v in row))
