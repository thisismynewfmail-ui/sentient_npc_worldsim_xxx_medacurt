"""Show envelope2 categories: per category maps (z cm), and the derived requirements for the back-shell."""
import json
import sys

d = json.load(open(sys.argv[1]))
cats = sys.argv[2].split(",") if len(sys.argv) > 2 else list(d["EC"].keys())
g = d["grid"]
NX, NY, X0, G = g["NX"], g["NY"], g["X0"], g["G"]


def comb(names):
    out = [-9.0] * (NX * NY)
    lab = [""] * (NX * NY)
    for n in names:
        for i, v in enumerate(d["EC"][n]):
            if v > out[i]:
                out[i] = v
                lab[i] = d["LC"][n][i]
    return out, lab


env, lab = comb(cats)
xs = list(range(5, NX - 5, 2))
print("categories", cats)
print("      x: " + " ".join("%4d" % round(100 * (X0 + G * i)) for i in xs))
for gy in range(NY - 1, -1, -3):
    row = []
    for i in xs:
        v = max(env[gy * NX + i + o] for o in (0, 1) if i + o < NX)
        row.append("   ." if v < -5 else "%4d" % round(100 * v))
    print("y %4.2f: " % (gy * G) + " ".join(row))
# per y band: the max z within |x| < 0.15, and the widest |x| with z above 0.28 / 0.32
print("\n  y    zmax|x|<.15   who                                              wide(z>.28)  wide(z>.32)")
for gy in range(0, NY, 3):
    zc, who = -9, ""
    w28 = w32 = 0
    for k in range(3):
        yy = gy + k
        if yy >= NY:
            continue
        for i in range(NX):
            x = X0 + G * i
            v = env[yy * NX + i]
            if abs(x) <= 0.15 and v > zc:
                zc, who = v, lab[yy * NX + i]
            if v > 0.28:
                w28 = max(w28, abs(x))
            if v > 0.32:
                w32 = max(w32, abs(x))
    if zc > -5 or w28:
        print("%5.2f  %6.3f   %-55s %5.2f  %5.2f" % (gy * G, zc, who[:55], w28, w32))
