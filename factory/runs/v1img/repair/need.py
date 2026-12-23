"""What the shell must clear: from the measured maps (envelope_look, wardrobe), at each height the deepest z she reaches by |x|
(both sides together), in cm. Usage: need.py <env.json> ... [--who x y]"""
import json, sys
paths = [a for a in sys.argv[1:] if a.endswith(".json")]
who = None
if "--who" in sys.argv:
    i = sys.argv.index("--who"); who = (float(sys.argv[i + 1]), float(sys.argv[i + 2]))
E, L = {}, {}
for p in paths:
    d = json.load(open(p)); g = d["grid"]; NX, NY, X0, G = g["NX"], g["NY"], g["X0"], g["G"]
    maps = [({k: v * 1000 for k, v in enumerate(a) if v > -5}, (lambda k, c=c, d=d: d["LC"][c][k])) for c, a in d["EC"].items()] if "EC" in d else [(dict(zip(f["r"][0::2], f["r"][1::2])), (lambda k, f=f: f["label"])) for f in d["figs"]]
    for m, lab in maps:
        for k, v in m.items():
            y, x = divmod(k, NX); q = (abs(x - NX // 2), y)
            if v > E.get(q, -9999): E[q] = v; L[q] = lab(k)
print("  y   " + " ".join("%4d" % (k * 2) for k in range(0, 40)))
for gy in range(110, 0, -2):
    row = []
    for k in range(0, 40):
        v = max(E.get((k, gy), -9999), E.get((k, gy - 1), -9999))
        row.append("   ." if v < -5000 else "%4d" % round(v / 10))
    print("%5.2f " % (gy * 0.02) + " ".join(row))
if who:
    q0 = (round(abs(who[0]) / 0.02), round(who[1] / 0.02))
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            q = (q0[0] + dx, q0[1] + dy)
            if q in E: print("x %.2f y %.2f z %.3f %s" % (q[0] * .02, q[1] * .02, E[q] / 1000, L[q]))
