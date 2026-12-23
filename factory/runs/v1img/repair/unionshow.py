"""The keep-out map (union.json), |x| folded, widened by one cell (2 cm): her deepest z in cm.  Usage: unionshow.py <x0> <x1> <y0> <y1>"""
import json, sys
O = '/tmp/claude-0/s/700943689241/scratchpad/factory/out/v1img/repair/'
d = json.load(open(O + 'union.json')); g = d['grid']; NX, NY, X0, G = g['NX'], g['NY'], g['X0'], g['G']
U = {int(k): v for k, v in d['U'].items()}
def deep(ix, iy, r=1):
    m = None
    for s in (-1, 1):
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                x = 40 + s * ix + a; y = iy + b
                if 0 <= x < NX and 0 <= y < NY:
                    v = U.get(y * NX + x)
                    if v is not None and (m is None or v > m): m = v
    return m
if __name__ == '__main__':
    x0, x1, y0, y1 = map(float, sys.argv[1:5])
    xs = range(round(x0 / G), round(x1 / G) + 1)
    print('  y\\x ' + ''.join('%4d' % (100 * i * G) for i in xs))
    for iy in range(round(y1 / G), round(y0 / G) - 1, -1):
        print('%5.2f ' % (iy * G) + ''.join('%4s' % ('.' if deep(i, iy) is None else round(deep(i, iy) / 10)) for i in xs))
