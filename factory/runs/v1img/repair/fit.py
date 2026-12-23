"""Repair tool (WP-V1IMG): her measured surface (envelope_look.py's map, wardrobe.py's maps, one a garment) against the shell's front
(static_front.py). A conflict: a cell where she reaches deeper than the front less MARGIN, her map widened by a cell each way (2 cm).
Usage: python3 -B fit.py <front.json> <margin_m> <env_look.json | ward.json> ..."""
import json, sys
fr = json.load(open(sys.argv[1])); M = float(sys.argv[2]) * 1000
g = fr["grid"]; NX, NY, X0, G = g["NX"], g["NY"], g["X0"], g["G"]
F, W = fr["F"], fr["W"]
def widen(e, r=1):
    o = {}
    for k, v in e.items():
        y, x = divmod(k, NX)
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if 0 <= x + dx < NX and 0 <= y + dy < NY:
                    q = (y + dy) * NX + x + dx
                    if v > o.get(q, -9999): o[q] = v
    return o
def check(e, label, lab=None):
    bad, near = [], 9999
    for k, v in widen(e).items():
        if F[k] < 9000:
            c = F[k] - v
            near = min(near, c)
            if c < M: bad.append((c, round(X0 + (k % NX) * G, 2), round((k // NX) * G, 2), W[k], v))
    return near, sorted(bad)
tot = []
for p in sys.argv[3:]:
    d = json.load(open(p)); gg = d["grid"]
    assert gg["NX"] == NX and gg["X0"] == X0 and gg["G"] == G
    if "EC" in d:
        for cat, arr in d["EC"].items():
            e = {k: round(v * 1000) for k, v in enumerate(arr) if v > -5}
            n, b = check(e, cat)
            who = {}
            for c, x, y, w, v in b:
                # the widened cell's owner: the label of the neighbour that holds v
                kx, ky = round((x - X0) / G), round(y / G)
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        q = (ky + dy) * NX + kx + dx
                        if e.get(q) == v: who.setdefault(d["LC"][cat][q], []).append((c, x, y, w))
            tot.append((n, "gaze " + cat, b, who))
    else:
        for f in d["figs"]:
            e = dict(zip(f["r"][0::2], f["r"][1::2]))
            n, b = check(e, f["label"])
            tot.append((n, f["label"], b, None))
tot.sort(key=lambda t: t[0])
print("%d maps; %d with a cell under %.0f mm; nearest:" % (len(tot), sum(1 for t in tot if t[2]), M))
for n, l, b, who in tot[:45]:
    if not b and n > M + 25: break
    print("  %5d mm  %-46s %4d cells  %s" % (n, l, len(b), "; ".join("%d mm at x %.2f y %.2f %s (her z %.3f)" % (c, x, y, w, v / 1000) for c, x, y, w, v in b[:3])))
    if who:
        for k, v in sorted(who.items(), key=lambda t: min(t[1]))[:6]: print("            %-60s %s" % (k, min(v)))
