"""Show an envelope JSON (envelope.py): rows of y, columns of x, the largest z of her surface (cm), and the cases."""
import json
import sys

d = json.load(open(sys.argv[1]))
key = sys.argv[2] if len(sys.argv) > 2 else "env"
g = d["grid"]
NX, NY, X0, G = g["NX"], g["NY"], g["X0"], g["G"]
env, lab = d[key], d["lab" if key == "env" else "labB"]
xs = list(range(5, NX - 5, 2))
print("      x: " + " ".join("%4d" % round(100 * (X0 + G * i)) for i in xs))
for gy in range(NY - 1, -1, -3):
    row = []
    for i in xs:
        v = max(env[gy * NX + i + o] for o in (0, 1) if i + o < NX)
        row.append("   ." if v < -5 else "%4d" % round(100 * v))
    print("y %4.2f: " % (gy * G) + " ".join(row))
# the worst labels per band of y
print()
for y0, y1 in ((0, 0.3), (0.3, 0.6), (0.6, 0.9), (0.9, 1.2), (1.2, 1.5), (1.5, 1.8), (1.8, 2.3)):
    best = None
    for gy in range(NY):
        if not (y0 <= gy * G < y1):
            continue
        for i in range(NX):
            v = env[gy * NX + i]
            if best is None or v > best[0]:
                best = (v, X0 + G * i, gy * G, lab[gy * NX + i])
    print("y %.1f-%.1f: max z %.3f at x %.2f y %.2f  %s" % (y0, y1, best[0], best[1], best[2], best[3]))
cs = sorted(d["cases"], key=lambda c: -c["maxz"])
print()
for c in cs[:12]:
    print("%-40s maxz %.3f at %s  s %.4f H %.3f" % (c["label"], c["maxz"], c["maxAt"], c["s"], c["H"]))
