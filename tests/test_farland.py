"""The horizon: the land and the towns beyond the loaded chunks (sentient/world/farview.py, sentient/sim/farland.py, web/js/far/).

    python tests/test_farland.py          (about half a minute; its geometry part needs Node.js, its shaders the Chromium of Playwright)

* a tile of far land is the land: at its corners the heights of the world itself, its trees where the chunks have them, the same
  tile every time; a town's outline has its buildings where they stand and as high as they are, as it is NOW - a house pulled down
  is gone from it, a new one is there;
* the server hands both out only when they are made, tells of no hidden town, and of every change;
* the browser makes them into geometry without a hole or a number that is none, the largest boxes first; its shaders compile.
"""
import json
import os
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)


def unpack_boxes(d, o, n):
    return [tuple(v / 2.0 for v in q[:6]) + (q[6], q[7]) for q in (struct.unpack_from("<hHhBBBBH", d, o + i * 12) for i in range(n))]


def pure(wm, hist, towns, out):
    from sentient.world import blocks as B, farview as F, gen
    ctx = gen.make_context(31337, wm, towns)
    rng = random.Random(4)
    t0 = time.time()
    off = trees = hit = seen = 0
    for lv in (0, 1):
        for _ in range(3):
            n = wm.size // F.SIZE[lv]
            tx, tz = rng.randrange(1, n - 1), rng.randrange(1, n - 1)
            d = F.land(ctx, lv, tx, tz)
            if lv == 0:
                check(d == F.land(gen.make_context(31337, wm, towns), lv, tx, tz), "tile %d,%d is the same in another process's hands" % (tx, tz)) if seen == 0 else None
            m, l_, step, k, _z, x0, z0, nb = struct.unpack_from("<4sBBBBiiI", d)
            ok = m == b"FAR1" and l_ == lv and step == F.STEP[lv] and k == F.N and (x0, z0) == (tx * F.SIZE[lv], tz * F.SIZE[lv]) and len(d) == 20 + k * k * 7 + nb * 12
            seen += 1
            if not ok:
                off += 1
                continue
            hs = d[20:20 + k * k]
            for _q in range(60):
                i, j = rng.randrange(k), rng.randrange(k)
                c = wm.column(x0 + i * step, z0 + j * step)
                if (c[2] or {}).get("site") is None and hs[i * k + j] != max(1, min(255, c[0])) and not (c[2] or {}).get("lava"):
                    # (in a town the lots and streets have levels of their own)
                    if not any((t["x"] - x0 - i * step) ** 2 + (t["z"] - z0 - j * step) ** 2 < (t["r"] * 1.3 + 50) ** 2 for t in towns):
                        off += 1
            if lv == 0 and nb:
                # its trees are the chunks' trees: a log at the foot of the trunk
                bx = [q for q in unpack_boxes(d, 20 + k * k * 7, nb) if q[7] in F.LOGS and q[3] <= 2 and q[5] <= 2]
                rng.shuffle(bx)
                for q in bx[:5]:
                    x, y, z = int(q[0]) + x0, int(q[1]), int(q[2]) + z0
                    ch = gen.generate(ctx, x >> 4, z >> 4)
                    trees += 1
                    hit += any(ch.get(x & 15, y + dy, z & 15) in F.LOGS for dy in (0, 1, 2))
            out.append(d)
    check(off == 0, "the tiles are whole and their heights are the world's (%d not)" % off)
    # (one in ten is not there: a lone hut or a camp in the country has cleared the ground it would stand on, and the horizon is not told)
    check(trees >= 5 and hit >= trees * 0.75, "%d of %d trees asked for stand in the chunk where the horizon shows them" % (hit, trees))
    # ---- a town
    t = next(t for t in towns if t["type"] in ("town", "city") and not t["destroyed"])
    d = F.town(ctx, t["id"])
    m, nh, x, z, nb = struct.unpack_from("<4sHiiI", d)
    plan = ctx.plan(t["id"])
    P = [p for p in plan["plots"] if p.get("spec") and p["spec"]["kind"] not in ("field", "graveyard", "garden", "camp")]
    bx = unpack_boxes(d, 18, nb)
    check(m == b"FAR2" and nh == len(P) and (x, z) == (t["x"], t["z"]) and len(d) == 18 + nb * 12, "%s: %d buildings in %d boxes, %d bytes" % (t["name"], nh, nb, len(d)))
    low = 0
    for p in P:
        bp = ctx.blueprint(p["key"], p)
        top = max(k_[1] for k_, v in bp.blocks.items() if v[0] and F.MASS[v[0]]) + p["y"] + 1
        mine = [q for q in bx if q[0] + q[3] > p["x0"] - x and q[0] < p["x1"] + 1 - x and q[2] + q[5] > p["z0"] - z and q[2] < p["z1"] + 1 - z]
        if not mine or max(q[1] + q[4] for q in mine) < top - 4.5:
            low += 1
    check(low <= len(P) * 0.05, "each stands as high as it is (%d of %d do not)" % (low, len(P)))
    check(any(q[6] & 15 for q in bx) and any(q[6] & 16 for q in bx), "with glass in its walls and lamps in its streets")
    gone = max(P, key=lambda p: (p["x1"] - p["x0"]) * (p["z1"] - p["z0"]))
    e = F.town(ctx, t["id"], {t["id"]: {gone["key"]: {"demolished": True}}})
    check(struct.unpack_from("<4sHiiI", e)[1] == nh - 1 and F.town(ctx, t["id"]) == d, "a building pulled down is gone from the outline")
    out.append(d)
    # every people's great tower far off is a few boxes, not a thousand
    check(nb / max(1, nh) < 90, "about %d boxes to a building, its street and its lamps with it" % (nb / max(1, nh)))
    print("     (%.0f s)" % (time.time() - t0))


def served(data):
    """The server's side, over a session of its own."""
    import test_androids as T
    app, s = T.make_world(data)
    F = s.farland
    code, b, kind = s.http_get("far/base", {})
    check(code == 200 and b["size"] == s.wm.size and b["G"] and b["towns"], "the world as a whole: %d blocks, %d towns told of" % (b["size"], len(b["towns"])))
    hid = [t["id"] for t in s.towns if t.get("hidden") and not s.town_known(t)]
    check(not set(hid) & {q[0] for q in b["towns"]}, "none of the %d hidden towns" % len(hid))
    if hid:
        check(s.http_get("far/town", {"id": hid[0]})[0] == 404, "... nor its outline when asked for it")
    code, g, _k = s.http_get("far/grid", {})
    check(code == 200 and len(g) == b["G"] ** 2 * 2, "the grid of the whole")
    t = next(t for t in s.towns if t["id"] == b["towns"][0][0])

    def wait(path, q):
        for _ in range(600):
            c, d, _k2 = s.http_get(path, q)
            if c != 202:
                return c, d
            time.sleep(0.05)
        return c, None
    c, d = wait("far/tile", {"lv": 0, "x": t["x"] // 128, "z": t["z"] // 128})
    check(c == 200 and d[:4] == b"FAR1", "a tile, once it is made")
    c, d = wait("far/town", {"id": t["id"]})
    check(c == 200 and d[:4] == b"FAR2", "and a town")
    check(s.http_get("far/tile", {"lv": 0, "x": 9999, "z": 0})[0] == 404 and s.http_get("far/tile", {"lv": "q"})[0] == 400, "nothing beyond the world, nothing for nonsense")
    key = next(e["key"] for e in s.townreg.buildings[t["id"]] if e["status"] == "built")
    s.world.town_overrides.setdefault(t["id"], {})[key] = {"demolished": True}
    v = {q[0]: q[4] for q in s.http_get("far/base", {})[1]["towns"]}[t["id"]]
    check(v != b["towns"][0][4], "a change in the town is a new version of it")
    n = len(F.done)
    c, d2 = wait("far/town", {"id": t["id"]})
    check(c == 200 and d2 != d and len(F.done) == n + 1, "... and a new outline")
    # ---- what has been made is there at once after the next start
    from sentient.persist import writer
    from sentient.sim.farland import FarLand
    writer.flush()
    at = {"lv": 0, "x": 0 if t["x"] > s.wm.size // 2 else s.wm.size // 128 - 1, "z": t["z"] // 128}       # (away from the town that has changed)
    tile = wait("far/tile", at)[1]
    writer.flush()
    F2 = FarLand(s)
    s.subsystems[s.subsystems.index(F)] = s.farland = F2
    a, b2 = s.http_get("far/tile", at), s.http_get("far/town", {"id": t["id"]})
    check(a[0] == 200 and a[1] == tile and b2[0] == 200 and b2[1] == d2 and not F2.making and not F2.wanted, "put by: the same bytes, at the first asking, and nothing made for it")
    s.world.town_overrides[t["id"]][key] = {"demolished": False}
    check(s.http_get("far/town", {"id": t["id"]})[0] == 202 and wait("far/town", {"id": t["id"]})[1] == d, "... but not where the town is another since: made anew, as it is now")
    writer.flush()
    p = F2.kept._path("town-%s" % t["id"])
    raw = open(p, "rb").read()
    args = ("town", t["id"], {t["id"]: s.world.town_overrides[t["id"]]})
    good = F2.kept.get("town-%s" % t["id"], args)
    open(p, "wb").write(raw[:len(raw) // 2])
    cut = F2.kept.get("town-%s" % t["id"], args)
    open(p, "wb").write(raw)
    from sentient.persist.larder import Larder
    other = Larder(F2.kept.folder, [s.seed + 1])
    check(good == d and cut is None and other.get("town-%s" % t["id"], args) is None and F2.kept.get("town-%s" % t["id"], args) == d, "half a file is none, and what belongs to another world is not taken for this one's")
    return s


NODE = r"""
import fs from 'node:fs';
const [ROOT, REG, ...FILES] = process.argv.slice(2);
const D = await import('file://' + ROOT + '/web/js/far/data.js');
const reg = JSON.parse(fs.readFileSync(REG, 'utf8'));
// a stand-in for the painted textures: one colour each
const names = [...new Set(reg.flatMap((b) => Object.values(b.tex && typeof b.tex === 'object' ? b.tex : { a: b.tex })).filter((n) => typeof n === 'string'))];
const S = 4, data = new Uint8Array(names.length * S * S * 4); names.forEach((_n, i) => { for (let k = 0; k < S * S; k++) data.set([(i * 37) & 255, (i * 91) & 255, (i * 13) & 255, 255], (i * S * S + k) * 4); });
const pal = new D.Palette(reg, { size: S, data, index: new Map(names.map((n, i) => [n, i])) });
const out = { bad: 0, tris: 0, boxes: 0, order: true, water: 0 };
const buf = (f) => { const b = fs.readFileSync(f); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); };
const fin = (a) => { for (const v of a) if (!Number.isFinite(v)) return false; return true; };
for (const f of FILES) {
  const b = buf(f), kind = String.fromCharCode(...new Uint8Array(b, 0, 4));
  let bx;
  if (kind === 'FAR1') {
    const t = D.parseTile(b), g = D.landMesh(t, pal, 47);
    if (!fin(g.pos) || !fin(g.grad)) out.bad++;
    for (const i of g.idx) if (i * 3 >= g.pos.length) out.bad++;
    // every face looks up (or, of the skirt, outward)
    for (let i = 0; i < (t.n - 1) * (t.n - 1) * 6; i += 3) { const [a, c, d] = [g.idx[i], g.idx[i + 1], g.idx[i + 2]].map((k) => [g.pos[k * 3], g.pos[k * 3 + 1], g.pos[k * 3 + 2]]); const ny = (c[2] - a[2]) * (d[0] - a[0]) - (c[0] - a[0]) * (d[2] - a[2]); if (ny <= 0) out.bad++; }
    out.tris += g.idx.length / 3; if (g.water) { out.water += g.water.idx.length / 3; if (!fin(g.water.pos)) out.bad++; }
    bx = D.boxes(t.boxes, pal, () => 4);
  } else bx = D.boxes(D.parseTown(b).boxes, pal, () => 4);
  if (!fin(bx.pos) || !fin(bx.dim)) out.bad++;
  for (let i = 1; i < bx.n; i++) if (bx.size[i] > bx.size[i - 1]) out.order = false;
  const half = D.countOf(bx.size, 4); if (bx.n && (half > bx.n || half && bx.size[half - 1] < 4 || half < bx.n && bx.size[half] >= 4)) out.order = false;
  out.boxes += bx.n;
}
const G = 40, h = new Uint8Array(G * G).map((_v, i) => 50 + (i * 7) % 60), bb = new Uint8Array(G * G).map((_v, i) => i % 28);
const g = D.gridMesh({ G, cell: 16, h, b: bb, ground: { 4: [reg.find((b) => b.name === 'grass').id, reg.find((b) => b.name === 'dirt').id] }, river: 3 }, 0, 0, 32, pal);
if (!fin(g.pos) || !fin(g.grad)) out.bad++;
console.log(JSON.stringify(out));
"""

PAGE = r"""<!doctype html><script type="importmap">{"imports":{"three":"/web/lib/three.module.min.js"}}</script><script type="module">
import * as THREE from 'three';
import { LAND_VERT, LAND_FRAG, WATER_VERT, WATER_FRAG, BOX_VERT, BOX_FRAG } from '/web/js/far/shaders.js';
import { makeChunkMaterials } from '/web/js/world.js';
const c = document.createElement('canvas'), gl = c.getContext('webgl2'), errs = [];
const HEAD = '#version 300 es\nprecision highp float;\nprecision highp int;\n';
const V = HEAD + 'uniform mat4 modelMatrix, viewMatrix, projectionMatrix, modelViewMatrix;\nuniform vec3 cameraPosition;\nin vec3 position;\nin vec3 normal;\nin vec2 uv;\n', F = HEAD + 'uniform vec3 cameraPosition;\nuniform mat4 viewMatrix;\n';
const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) errs.push(gl.getShaderInfoLog(o)); return o; };
const link = (n, v, f, d = '') => { const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, V.replace('300 es\n', '300 es\n' + d) + v)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, F.replace('300 es\n', '300 es\n' + d) + f)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) errs.push(n + ': ' + gl.getProgramInfoLog(p)); };
link('land', LAND_VERT, LAND_FRAG); link('water', WATER_VERT, WATER_FRAG); link('box', BOX_VERT, BOX_FRAG);
const m = makeChunkMaterials(new THREE.Texture()); link('world', m.opaque.vertexShader, m.opaque.fragmentShader); link('kit', m.kit.vertexShader, m.kit.fragmentShader, '#define KIT 1\n');
window.result = { errs, far: 'uFarOn' in m.opaque.uniforms };
</script>"""


def browser(files, tmp):
    from sentient.world import blocks as B
    node = shutil.which("node")
    if not node:
        print("     skipped: Node.js is not installed")
        return
    reg = os.path.join(tmp, "reg.json")
    with open(reg, "w") as f:
        json.dump([{"id": b["id"], "name": b["name"], "shape": b["shape"], "tex": b["tex"], "color": b["color"], "tint": b["tint"], "light": b["light"]} for b in B.BLOCKS], f)
    names = []
    for i, d in enumerate(files):
        names.append(os.path.join(tmp, "f%d.bin" % i))
        with open(names[-1], "wb") as f:
            f.write(d)
    js = os.path.join(tmp, "t.mjs")
    with open(js, "w") as f:
        f.write(NODE)
    p = subprocess.run([node, js, ROOT, reg] + names, capture_output=True, text=True)
    if p.returncode:
        check(False, "the geometry is made: " + p.stderr[-600:])
        return
    r = json.loads(p.stdout.strip().split("\n")[-1])
    check(r["bad"] == 0 and r["tris"] > 4000, "made into %d triangles of ground, %d of water, %d boxes: no face looks down, no number is none (%d)" % (r["tris"], r["water"], r["boxes"], r["bad"]))
    check(r["order"], "the largest boxes come first")
    # ---- the shaders
    drive = os.path.join(tmp, "s.cjs")
    with open(os.path.join(tmp, "p.html"), "w") as f:
        f.write(PAGE)
    with open(drive, "w") as f:
        f.write("""const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
(async () => { const T = { '.js': 'text/javascript', '.html': 'text/html' };
  const srv = http.createServer((q, r) => { const u = q.url.split('?')[0], f = u === '/' ? %r : path.join(%r, u); try { r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream' }); r.end(fs.readFileSync(f)); } catch (e) { r.writeHead(404); r.end(); } }).listen(0, async () => {
    const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage(), e = []; p.on('pageerror', (x) => e.push(String(x)));
    await p.goto('http://127.0.0.1:' + srv.address().port + '/'); await p.waitForFunction(() => window.result, null, { timeout: 60000 }).catch(() => {});
    console.log(JSON.stringify({ r: await p.evaluate(() => window.result || null), e })); await b.close(); srv.close(); process.exit(0); }); })().catch((x) => { console.log('NOBROWSER ' + x.message.split('\\n')[0]); process.exit(0); });""" % (os.path.join(tmp, "p.html"), ROOT))
    p = subprocess.run([node, drive], capture_output=True, text=True, timeout=180)
    if "NOBROWSER" in p.stdout or p.returncode:
        print("     skipped: no browser for the shaders (%s)" % (p.stdout + p.stderr)[-160:].strip())
        return
    r = json.loads(p.stdout.strip().split("\n")[-1])
    check(r["r"] and not r["r"]["errs"] and r["r"]["far"], "the horizon's shaders and the world's compile and link %s" % (r["r"]["errs"][:2] if r["r"] else r["e"][:2]))


def main():
    t0 = time.time()
    from sentient.world.genesis import create_world
    wm, hist, _c = create_world(31337, 2048, version=4)
    towns = list(hist.towns.values()) if isinstance(hist.towns, dict) else list(hist.towns)
    files = []
    tmp = tempfile.mkdtemp(prefix="farland_")
    try:
        pure(wm, hist, towns, files)
        browser(files, tmp)
        s = served(os.path.join(tmp, "data"))
    finally:
        pass
    print("---- %s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0), flush=True)
    s.world.pool and s.world.pool.shutdown(wait=False, cancel_futures=True)
    shutil.rmtree(tmp, ignore_errors=True)
    os._exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
