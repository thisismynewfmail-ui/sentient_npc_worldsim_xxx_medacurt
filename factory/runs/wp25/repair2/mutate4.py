import sys, os, shutil, subprocess
root, dst = sys.argv[1], sys.argv[2]
C, D, M = 'web/js/hollow/conduits.js', 'web/js/hollow/decks.js', 'web/js/map.js'
MU = [
 ('knot glossy', C, "C.matte('knot'), knotDv", "S.chitin, knotDv"),
 ('every device spans', D, "span = !!(K && K.span);", "span = true;"),
 ('span not re-read', D, "(!span || (dev._dkG === dev.g && dev._dkF === dev.f))", "true"),
 ('far deck kept', D, "    if (Math.max(d.y0, d.y1) > m.surf + 16 ||", "    if (false && Math.max(d.y0, d.y1) > m.surf + 16 ||"),
 ('surface kept under ceiling', D, " || (T !== null && y < T.y1 + 1)) d = -1;", ") d = -1;"),
 ('column open to surface', D, "const WELL_OPEN = 1;", "const WELL_OPEN = 4;"),
 ('no well from surface', D, "(d === 0 && b[4] + 1 >= P.surf - WELL_OPEN)", "false"),
 ('title not taken', M, "taken.push([tx - tw / 2 - 3, z0 - 20, tx + tw / 2 + 3, z0 - 4]);", ""),
 ('clash rule out', M, ".filter((q) => !clash(q.box))", ""),
 ('one place only', M, "[[cx, y - 6 - bh], [cx, y + hh2 + 13], [cx + side, my], [cx - side, my]]", "[[cx, y - 6 - bh]]"),
 ('swell too small', C, "SW_R = 0.935", "SW_R = 0.86"),
 ('swell short', C, "SW_FULL = 0.8, SW_END = 1.6", "SW_FULL = 0.4, SW_END = 1.6"),
 ('ends not hidden', C, "SW_HID = 0.82", "SW_HID = 1.08"),
 ('no bend widening', C, "if (W <= SW_MAX) c.give[k] = W;", "c.give[k] = SW_R;"),
 ('no smooth giving', C, "Math.max(0, off - 1) * SW_GRID * SW_GIVE", "(off < 1 ? 0 : 9)"),
 ('corner held', C, "+ a[p + 9] * a[q + 9] < SW_TURN) return;", "+ a[p + 9] * a[q + 9] < -2) return;"),
 ('swell at once', C, "c.amp += Math.max(-dt / SW_T, Math.min(dt / SW_T, want - c.amp));", "c.amp = want;"),
 ('grips stay', C, "if (E !== null) for (let q = 0; q < E.length; q++)", "if (false) for (let q = 0; q < E.length; q++)"),
 ('grips left open', C, "else for (let o = 0; o < n; o++) { p[at + o] = b[o]; m[at + o] = c[o]; }", ""),
 ('branch laid twice', C, "if (r.type === 'trachea') D = ownWay(", "if (false) D = ownWay("),
 ('swell camera lit', C, "this.matte('swell'), net.litDv[d]", "this.matte('swell'), { uLL: this._capLL, uGlowI: 0 }"),
 ('swell glossy', C, "this.mesh(g, this.matte('swell'),", "this.mesh(g, this.m.cart,"),
 ('reroute forgets', C, "c.rows = swallowRows(net, path, was);", "c.rows = swallowRows(net, path, null);"),
 ('swell not freed', C, None, None),
 ('allocates a frame', C, "  _giving(c, k) {\n", "  _giving(c, k) {\n    this._junk = new Float64Array(64);\n"),
]
if not os.path.exists(dst): os.makedirs(dst); [shutil.copytree(os.path.join(root, s), os.path.join(dst, s)) for s in ('web', 'tests', 'sentient')]
from concurrent.futures import ThreadPoolExecutor
only = sys.argv[3:]
def one(x):
    n, (name, f, a, b) = x
    if a is None or (only and not any(o in name for o in only)): return None
    t = open(os.path.join(root, f), encoding='utf-8').read()
    if t.count(a) != 1: return '%-28s PATTERN x%d' % (name, t.count(a))
    d = dst + '_%d' % n
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d); [os.symlink(os.path.join(dst, s), os.path.join(d, s)) for s in ('sentient',)]
    shutil.copytree(root + '/web', d + '/web'); shutil.copytree(root + '/tests', d + '/tests')
    open(os.path.join(d, f), 'w', encoding='utf-8').write(t.replace(a, b))
    r = subprocess.run([sys.executable, '-B', 'tests/test_hollow_decks.py'], cwd=d, capture_output=True, text=True)
    F = [l for l in r.stdout.splitlines() if l.startswith('FAIL')]
    shutil.rmtree(d, ignore_errors=True)
    return '%-28s %s  %s' % (name, 'NOTICED %d' % len(F) if F else 'MISSED rc=%s' % r.returncode, (F or [''])[0][5:150])
with ThreadPoolExecutor(2) as ex:
    for l in ex.map(one, enumerate(MU)):
        if l: print(l, flush=True)
