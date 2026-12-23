"""Design aid for the cocoon's shape: the shape functions as devices.js would have them, held against the keep-out map (union.json, widened
by 2 cm). Prints the least room of each piece. The real proof is static_front.py + fit.py on the file itself."""
import json, math, sys
sys.path.insert(0, '/tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1img/repair')
from unionshow import deep, G
def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
ZE = 0.2
NOTCH = 0.72
halfW = lambda y: 0.63 - 0.13 * ss(0.36, 0.78, y) + 0.13 * ss(0.74, 1.14, y) + 0.045 * ss(1.38, 1.6, y)
lip = lambda y: ZE + 0.2 * ss(1.37, 1.62, y)
clearW = lambda y: 0.56 - 0.15 * ss(0.34, 0.76, y) + 0.175 * ss(0.75, 1.1, y) + 0.03 * ss(1.38, 1.55, y)
def back(y):
    a = 0.466 - 0.196 * y; d = a - 0.39
    return 0.5 * (a + 0.39 + math.sqrt(d * d + 0.0009)) + 0.11 * ss(1.3, 1.62, y)
dish = lambda x, y: 0.09 * ss(0.45, 0.85, y) * (1 - ss(0.29, 0.51, abs(x)))
def zin(x, y):
    b = back(y) + dish(x, y); return b - (b - lip(y)) * ss(clearW(y), halfW(y), abs(x))
WALL = [[0, 0.86], [0.045, 0.85], [0.08, 0.79], [0.12, 0.735], [0.16, NOTCH], [0.2, NOTCH], [0.23, 0.77], [0.26, 0.86], [0.3, 0.97], [0.345, 1.06],
        [0.395, 1.13], [0.445, 1.18], [0.49, 1.225], [0.523, 1.28], [0.54, 1.35], [0.556, 1.43], [0.585, 1.49], [0.606, 1.54], [0.628, 1.585], [0.65, 1.61], [0.668, 1.595], [0.69, 1.5], [0.7, 1.4]]
def top(x):
    a = abs(x)
    for i in range(1, len(WALL)):
        if a <= WALL[i][0]:
            p, q = WALL[i - 1], WALL[i]; return p[1] + (q[1] - p[1]) * (a - p[0]) / (q[0] - p[0])
    return WALL[-1][1]
SPINE = [[0, 0.24, 0.6], [0, 0.55, 0.565], [0, 0.8, 0.6], [0, 0.98, 0.69], [0, 1.14, 0.815], [0, 1.32, 0.94], [0, 1.5, 1.035], [0, 1.68, 1.06], [0, 1.86, 1.01], [0, 2.0, 0.925]]
HORN = [[0.645, 1.5, lip(1.5) + 0.024], [0.672, 1.62, 0.46], [0.708, 1.76, 0.55], [0.75, 1.9, 0.64], [0.758, 2.01, 0.74], [0.72, 2.07, 0.845]]
COSTAE = [[1.2, 0.41, 1.02], [1.47, 0.5, 1.17], [1.76, 0.58, 1.4]]
def her(x, y):
    v = deep(round(abs(x) / G), round(y / G)); return -9 if v is None else v / 1000
def room(name, pts, r=0.0):
    rows = sorted((z - r - her(x, y), round(x, 3), round(y, 3), round(z, 3)) for x, y, z in pts)
    print('%-26s %s' % (name, '  '.join('%4.0f mm at (%.2f, %.2f, %.2f)' % (1000 * a, x, y, z) for a, x, y, z in rows[:4])))
def path(P, n=12):
    out = []
    for a, b in zip(P, P[1:]):
        for k in range(n): out.append([a[i] + (b[i] - a[i]) * k / n for i in range(3)])
    return out + [P[-1]]
def cr(P, n=12):            # Catmull-Rom, as a sweep draws a path through its points
    Q = [[2 * P[0][i] - P[1][i] for i in range(3)]] + [list(p) for p in P] + [[2 * P[-1][i] - P[-2][i] for i in range(3)]]; out = []
    for k in range(1, len(Q) - 2):
        a, b, c, d = Q[k - 1:k + 3]
        for j in range(n + 1):
            t = j / n
            out.append([0.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in range(3)])
    return out
def spz(y):
    P = SPINE
    if y <= P[0][1]: return P[0][2]
    for a, b in zip(P, P[1:]):
        if y <= b[1]: return a[2] + (b[2] - a[2]) * (y - a[1]) / (b[1] - a[1])
    return P[-1][2]
if __name__ == '__main__':
    face = []
    for iy in range(0, 166):
        y = iy / 100
        for ix in range(0, 72):
            x = ix / 100
            if y <= top(x) and x <= halfW(y): face.append((x, y, zin(x, y)))
    room('shell face', [p for p in face if p[1] < 0.7]); room('shell face, y >= 0.7', [p for p in face if p[1] >= 0.7]); room('shell face, y >= 1.2', [p for p in face if p[1] >= 1.2])
    room('track', [(halfW(y) + 0.014, y, lip(y) + 0.024) for y in [0.05 + 1.45 * k / 60 for k in range(61)]], 0.03)
    room('track, inner side', [(halfW(y) + 0.014 - 0.029, y, lip(y) + 0.024) for y in [0.05 + 1.45 * k / 60 for k in range(61)]])
    H = cr(HORN); room('horn', H, 0.03); room('horn, inner side', [(p[0] - 0.032, p[1], p[2]) for p in H])
    S = path(SPINE); room('spine front', [(0.0, y, z) for _, y, z in S], 0.082); room('spine front at 0.08', [(0.08, y, z) for _, y, z in S], 0.05)
    print('outline', [(x / 100, round(top(x / 100), 2)) for x in range(20, 70, 4)])
