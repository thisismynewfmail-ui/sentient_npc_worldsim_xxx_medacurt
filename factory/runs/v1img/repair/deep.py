"""Where she reaches deepest: for maps (wardrobe.py), for each figure the deepest z overall, and over |x| < 0.1 (the spine's), by height.
Usage: deep.py <maps...>"""
import json, sys
for p in sys.argv[1:]:
    d = json.load(open(p)); g = d["grid"]; NX, X0, G = g["NX"], g["X0"], g["G"]
    for f in d["figs"]:
        e = dict(zip(f["r"][0::2], f["r"][1::2]))
        cells = [(v, round(X0 + (k % NX) * G, 2), round((k // NX) * G, 2)) for k, v in e.items()]
        m = max(cells); mid = max([c for c in cells if abs(c[1]) <= 0.1])
        side = max([c for c in cells if abs(c[1]) >= 0.3 and c[2] > 1.0], default=(0, 0, 0)); wide = max([(abs(c[1]), c[0], c[2]) for c in cells if c[2] > 1.1])
        print("%-34s deepest %4d mm at x %5.2f y %.2f | |x|<0.1: %4d at y %.2f | |x|>=0.3: %4d at x %5.2f y %.2f | widest %.2f (z %d, y %.2f)" % (f["label"], *m, mid[0], mid[2], *side, *wide))
