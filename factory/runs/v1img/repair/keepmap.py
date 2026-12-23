"""The union of measured maps (where she can be) against the shell's front (static_front.py), printed: per cell of 4 cm the least
room (front - her deepest z, mm, her map widened by a cell), only where the shell stands.  Usage: keepmap.py <front.json> <maps...>"""
import json, sys
fr = json.load(open(sys.argv[1])); g = fr["grid"]; NX, NY, X0, G = g["NX"], g["NY"], g["X0"], g["G"]
F, W = fr["F"], fr["W"]
U = {}
for p in sys.argv[2:]:
    d = json.load(open(p))
    if "EC" in d:
        for arr in d["EC"].values():
            for k, v in enumerate(arr):
                v = round(v * 1000)
                if v > -5000 and v > U.get(k, -9999): U[k] = v
    else:
        for f in d["figs"]:
            for k, v in zip(f["r"][0::2], f["r"][1::2]):
                if v > U.get(k, -9999): U[k] = v
D = {}
for k, v in U.items():
    y, x = divmod(k, NX)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if 0 <= x + dx < NX and 0 <= y + dy < NY:
                q = (y + dy) * NX + x + dx
                if v > D.get(q, -9999): D[q] = v
def table(fn, title):
    print(title); print("  y\\x " + "".join("%5.0f" % (100 * (X0 + c * G)) for c in range(4, NX - 4, 2)))
    for r in range(104, 0, -2):
        row = []
        for c in range(4, NX - 4, 2):
            vals = [fn(q) for q in ((r + a) * NX + c + b for a in (0, 1) for b in (0, 1))]
            vals = [v for v in vals if v is not None]
            row.append("%5s" % (min(vals) if vals else "."))
        print("%5.2f " % (r * G) + "".join(row))
table(lambda q: F[q] - D[q] if F[q] < 9000 and q in D else None, "room (mm)")
table(lambda q: -D[q] if q in D and D[q] > 0 else None, "her deepest (-mm)")
table(lambda q: F[q] if F[q] < 9000 else None, "the shell's front (mm)")
