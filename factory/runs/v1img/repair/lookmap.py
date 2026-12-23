"""Show envelope_look.py's map against the shell: for |x| (both sides together) and height, the largest z (cm, toward the shell)
her head, hair, arms or torso reach with the gaze turned; and where that is less than MARGIN from the inner face of the shell as
drawn (the constants copied from devices.js), the notch's wall and the spine's path. Usage: lookmap.py <env.json> [margin_m]"""
import json, math, sys
d = json.load(open(sys.argv[1])); M = float(sys.argv[2]) if len(sys.argv) > 2 else 0.015
g = d["grid"]; NX, NY, X0, G = g["NX"], g["NY"], g["X0"], g["G"]
def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
halfW = lambda y: 0.585 - 0.085 * ss(0.05, 0.72, y) + 0.13 * ss(0.72, 1.12, y) - 0.02 * ss(1.5, 1.86, y)
clearW = lambda y: 0.565 - 0.2 * y + (0.02 + 0.2 * y) * ss(0.75, 1.1, y)
def back(y):
    a = 0.455 - 0.196 * y; e = a - 0.39; return 0.5 * (a + 0.39 + math.sqrt(e * e + 0.0009))
zin = lambda x, y: back(y) - (back(y) - 0.2) * ss(clearW(y), halfW(y), abs(x))
WALL = [[0, .72], [0.2, .72], [0.225, 0.8], [0.245, 0.9], [0.27, 1.0], [0.29, 1.12], [0.31, 1.25], [0.33, 1.34], [0.355, 1.42], [0.38, 1.52], [0.405, 1.6], [0.43, 1.68], [0.45, 1.76], [0.47, 1.83], [0.5, 1.87], [0.53, 1.88], [0.57, 1.88], [0.61, 1.84], [0.66, 1.74]]
def top(x):
    a = abs(x)
    for p, q in zip(WALL, WALL[1:]):
        if a <= q[0]: return p[1] + (q[1] - p[1]) * (a - p[0]) / (q[0] - p[0])
    return WALL[-1][1]
def wallX(y):
    a, b = 0.2, 0.53
    for _ in range(26):
        m = 0.5 * (a + b)
        if top(m) < y: a = m
        else: b = m
    return b
cats = list(d["EC"])
half = NX // 2
def cell(gy, k):           # |x| = k * G: the larger of the two sides, over the categories
    best, lab = -9, ""
    for i in {half - k, half + k}:
        for c in cats:
            v = d["EC"][c][gy * NX + i]
            if v > best: best, lab = v, d["LC"][c][gy * NX + i]
    return best, lab
print("max z (cm) by |x| (cm); * : less than %.1f cm from the inner face where the shell stands; the wall's |x| at the right" % (100 * M))
print("  y   " + " ".join("%4d" % round(100 * k * G) for k in range(0, 36)))
bad = {}
for gy in range(NY - 1, 30, -2):
    y = gy * G; row = []
    for k in range(0, 36):
        v, l = max(cell(gy, k), cell(gy - 1, k))
        x = k * G
        inside = x >= wallX(y) - M if y > 0.72 else True
        hit = v > -5 and y < 1.88 and x <= halfW(y) + 0.01 and inside and v > zin(x, y) - M
        if hit: bad.setdefault(l.split("|")[0] + "|" + l.split("|")[2], []).append((round(v - zin(x, y), 3), round(x, 2), round(y, 2), l.split("|")[1]))
        row.append("   ." if v < -5 else "%3d%s" % (round(100 * v), "*" if hit else " "))
    print("%5.2f " % y + " ".join(row) + "  w%.2f" % (wallX(y) if y > 0.72 else 0))
print("conflicts (how far past the inner face, |x|, y, gaze):")
for k, v in sorted(bad.items(), key=lambda t: -max(t[1])[0]):
    print("  %-46s %3d cells, worst %s" % (k, len(v), max(v)))
# the largest z near the middle, by height (the spine and its vertebrae: r 0.086 about the path)
print("near the spine (|x| <= 0.14): " + " ".join("%.2f:%.2f" % (gy * G, max(cell(gy, k)[0] for k in range(0, 8))) for gy in range(94, 34, -4)))
