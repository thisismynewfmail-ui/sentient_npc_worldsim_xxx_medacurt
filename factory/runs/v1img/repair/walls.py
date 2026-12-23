"""How much slack have the notch's walls?  For shifts of the walls toward the middle: the cells the shell would newly cover, its inner
face there (coZin, as devices.js has it), against every measured map of where she can be (widened by 2 cm).  Usage: walls.py <maps...>"""
import json, math, sys
def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
CO_ZE = 0.2
halfW = lambda y: 0.63 - 0.13 * ss(0.36, 0.78, y) + 0.13 * ss(0.74, 1.14, y) - 0.02 * ss(1.3, 1.62, y)
lip = lambda y: CO_ZE + 0.2 * ss(1.37, 1.62, y)
clearW = lambda y: 0.56 - 0.15 * ss(0.34, 0.76, y) + 0.175 * ss(0.75, 1.1, y)
def back(y):
    a = 0.466 - 0.196 * y; d = a - 0.39
    return 0.5 * (a + 0.39 + math.sqrt(d * d + 0.0009)) + 0.11 * ss(1.3, 1.62, y)
dish = lambda x, y: 0.09 * ss(0.45, 0.85, y) * (1 - ss(0.29, 0.51, abs(x)))
def zin(x, y):
    b = back(y) + dish(x, y); return b - (b - lip(y)) * ss(clearW(y), halfW(y), abs(x))
P = [[0, 0.86], [0.045, 0.85], [0.08, 0.79], [0.12, 0.735], [0.16, 0.72], [0.2, 0.72], [0.23, 0.79], [0.255, 0.88], [0.29, 0.99], [0.325, 1.12],
     [0.355, 1.25], [0.395, 1.34], [0.435, 1.42], [0.485, 1.5], [0.535, 1.56], [0.57, 1.605], [0.59, 1.62], [0.61, 1.6], [0.64, 1.5], [0.66, 1.4]]
def top(W, x):
    a = abs(x)
    for i in range(1, len(W)):
        if a <= W[i][0]:
            p, q = W[i - 1], W[i]
            return p[1] + (q[1] - p[1]) * (a - p[0]) / (q[0] - p[0]) if q[0] > p[0] else max(p[1], q[1])
    return W[-1][1]
maps = []
for f in sys.argv[1:]:
    d = json.load(open(f)); g = d["grid"]; NX, NY, X0, G = g["NX"], g["NY"], g["X0"], g["G"]
    if "EC" in d:
        for cat, arr in d["EC"].items(): maps.append(("gaze " + cat, {k: round(v * 1000) for k, v in enumerate(arr) if v > -5}))
    else:
        for q in d["figs"]: maps.append((q["label"], dict(zip(q["r"][0::2], q["r"][1::2]))))
# the deepest anyone reaches in each cell, and who
deep, who = {}, {}
for lab, e in maps:
    for k, v in e.items():
        if v > deep.get(k, -9999): deep[k] = v; who[k] = lab
wide = {}
for k, v in deep.items():
    y, x = divmod(k, NX)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if 0 <= x + dx < NX and 0 <= y + dy < NY:
                q = (y + dy) * NX + x + dx
                if v > wide.get(q, (-9999,))[0]: wide[q] = (v, who[k])
print(len(maps), "maps")
for sh in (0.0, 0.03, 0.04, 0.05, 0.06, 0.08, 0.1, 0.12):
    W = [[x - sh * (0.2 < x < 0.58) * min(1.0, (0.62 - x) / 0.2), y] for x, y in P]
    rows = []
    for k, (v, lab) in wide.items():
        iy, ix = divmod(k, NX); x, y = X0 + ix * G, iy * G
        if y <= top(W, x) and (sh == 0 or y > top(P, x)) and abs(x) <= halfW(y): rows.append((round(1000 * zin(x, y)) - v, round(x, 2), round(y, 2), lab))
    rows.sort()
    print("walls %2.0f cm nearer: %4d cells newly covered, nearest %s" % (100 * sh, len(rows), rows[:3]))
