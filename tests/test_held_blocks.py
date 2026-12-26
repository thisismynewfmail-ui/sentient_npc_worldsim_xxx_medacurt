"""Blocks by themselves: what the hand holds, what lies on the ground, what is in somebody else's hand (web/js/blockmodel.js, in Node on
the browser's own modules; needs Node.js).

    python tests/test_held_blocks.py

  * every block one can carry is a model of itself - or one of the flat things (a plant, a ladder, a torch...) that keep their flat
    picture; none is a box with a picture of a box on each side, which is what they were: tilted cubes with black corners;
  * each side of it shows the texture the world gives that side (world.js, mesher_worker.js), the front to the north;
  * every side is the right way up: the texture's top at the top, its left to the left of whoever looks at it, nothing turned or mirrored -
    and to one measure, so that half a block shows half its texture;
  * its faces look outward, none is without an area, and it stays inside its cell (what is taller shows its texture again from there);
  * the mesh made of it (kit/picture.js) has the textures as they are, whole: no hole and no black where the block has none, a part that
    glows glowing, glass and leaves with theirs; a slab half as high as a cube; and it gives back what it took;
  * its picture in the pack: a whole cube the drawn cube, anything less photographed as it is - stairs are stairs.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


JS = r"""
import { register } from 'node:module';
import fs from 'node:fs';
const R = process.argv[2], D = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) { if (s === 'three') return { url: '${R}lib/three.module.min.js', shortCircuit: true }; return n(s, c); }`));
const S = await import(R + 'js/shapes.js'), T = await import(R + 'js/textures.js'), Reg = await import(R + 'js/reg.js'), B = await import(R + 'js/blockmodel.js'), P = await import(R + 'js/kit/picture.js'), K = await import(R + 'js/kit/index.js');
S.setup(D.blocks); Reg.setReg({ blocks: D.blocks, items: D.items }); if (D.kit) K.setTables(D.kit);
const tex = T.buildBlockTextures(D.blocks, D.stations); P.setPictureTextures(tex);
const out = { carried: 0, model: 0, own: 0, flat: {}, none: [], side: [], turned: [], measure: [], inward: [], outside: [], holes: [], colour: [], glow: [], big: {}, throws: [], pics: {}, freed: [] };
const FACE = { '0,-1,0': 0, '0,1,0': 1, '0,0,-1': 2, '0,0,1': 3, '-1,0,0': 4, '1,0,0': 5 }, N = tex.size, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
for (const id of D.carried) {
  const b = D.blocks[id], n = b.name; out.carried++;
  try {
    if (b.shape === 'kit' || K.modelled(id)) { out.own++; continue; }                       // (its own model: test_kit.py; an androids' machine: android/pieces.js)
    if (!B.hasBlockModel(id)) { if (b.furniture === 'amount') { out.own++; continue; } (out.flat[b.shape] = out.flat[b.shape] || []).push(n); if (P.hasModel(id) || P.hasPicture(id)) out.none.push(n); continue; }
    out.model++;
    const m = B.blockModel(id), t = b.tex, all = t.all || t.side || t.top, want = [t.bottom || t.all || t.top, t.top || all, t.side || t.all || t.top];
    const cube = b.shape === 'cube' || b.shape === 'station';
    for (let i = 0; i < m.n; i++) {
      const nor = [...m.nor.slice(i * 3, i * 3 + 3)], f = FACE[nor.join()], c = [0, 1, 2, 3].map((j) => [...m.pos.slice(i * 12 + j * 3, i * 12 + j * 3 + 3)]), uv = [0, 1, 2, 3].map((j) => [...m.uv.slice(i * 8 + j * 2, i * 8 + j * 2 + 2)]);
      if (f === undefined) { out.inward.push(n + ' normal ' + nor); continue; }
      if (cube && m.tex[i] !== (f === 2 && t.front ? t.front : f < 2 ? want[f] : want[2])) out.side.push(`${n} side ${f}: ${m.tex[i]}`);
      if (!tex.index.has(m.tex[i])) out.side.push(`${n}: no texture ${m.tex[i]}`);
      const e1 = c[1].map((v, k) => v - c[0][k]), e2 = c[3].map((v, k) => v - c[0][k]), area = X(e1, e2); if (dot(area, nor) < 1e-3) out.inward.push(`${n} side ${f}`);
      // the way the texture runs: right for whoever looks at it, and down (on the top and the bottom: along the block's east and south)
      const down = f < 2 ? [0, 0, f ? 1 : -1] : [0, -1, 0], right = f < 2 ? [1, 0, 0] : X(nor.map((v) => -v), [0, 1, 0]);
      for (let j = 1; j < 4; j++) {
        const d = c[j].map((v, k) => v - c[0][k]), du = uv[j][0] - uv[0][0], dv = uv[j][1] - uv[0][1];
        if (Math.abs(du - dot(d, right)) > 0.01 || Math.abs(dv - dot(d, down)) > 0.01) { out.turned.push(`${n} side ${f}`); break; }
      }
      if (uv.flat().some((v) => v < -0.01 || v > 16.01)) out.measure.push(`${n} side ${f}`);
      if (c.flat().some((v, k) => v < -0.01 || v > (k % 3 === 1 ? 24.01 : 16.01))) out.outside.push(`${n} side ${f}`);
    }
    // the mesh, and the sheet of textures it is painted with
    const g = P.kitMesh(id, 0, 1), parts = []; g.traverse((o) => { if (o.isMesh) parts.push(o); });
    if (!g.userData.block || !g.userData.free || !parts.length) out.holes.push(n + ': no mesh');
    const img = parts[0].material.map.image, d = img.data, solid = b.pass !== 'cutout' && b.pass !== 'blend';
    let clear = 0; for (let q = 3; q < d.length; q += 4) if (d[q] < 255) clear++;
    const cells = new Set(m.tex).size; if (solid && clear) { const used = cells * N * N, total = d.length / 4; if (clear > total - used) out.holes.push(`${n}: ${clear - (total - used)} clear texels`); }
    // (each cell of it is a texture as it is)
    const cols = img.width / N, seen = new Set();
    for (const p of parts) { const u = p.geometry.attributes.uv, po = p.geometry.attributes.position; if (!po.count) out.holes.push(n); for (let q = 0; q < u.count; q += 4) { const cx = Math.floor(Math.min(u.getX(q), u.getX(q + 1), u.getX(q + 2)) * cols), cy = Math.floor(Math.min(u.getY(q), u.getY(q + 1), u.getY(q + 2)) * img.height / N); seen.add(cy * cols + cx); } }
    const sum = (a, o, w) => { let r = 0, k = 0; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const q = o(x, y); if (a[q + 3] >= 128 || solid) { r += a[q] + a[q + 1] + a[q + 2]; k++; } } return k ? r / k : 0; };
    const have = [...seen].map((c) => sum(d, (x, y) => ((Math.floor(c / cols) * N + y) * img.width + (c % cols) * N + x) * 4)).sort((a, b2) => a - b2);
    const real = [...new Set(m.tex)].map((k) => sum(tex.data, (x, y) => (tex.index.get(k) * N * N + y * N + x) * 4)).sort((a, b2) => a - b2);
    if (b.pass !== 'blend' && (have.length !== real.length || have.some((v, k) => Math.abs(v - real[k]) > 6))) out.colour.push(`${n}: ${have.map(Math.round)} for ${real.map(Math.round)}`);
    if ((b.light || 0) >= 10 && !parts.some((p) => p.material.type === 'MeshBasicMaterial')) out.glow.push(n);
    g.updateMatrixWorld(true); let lo = 1e9, hi = -1e9; for (const p of parts) { const po = p.geometry.attributes.position, e = p.matrixWorld.elements; for (let q = 0; q < po.count; q++) { const y = e[1] * po.getX(q) + e[5] * po.getY(q) + e[9] * po.getZ(q) + e[13]; lo = Math.min(lo, y); hi = Math.max(hi, y); } }
    out.big[n] = +(hi - lo).toFixed(3);
    let gone = 0; for (const p of parts) p.material.addEventListener('dispose', () => gone++); g.userData.free(); if (gone !== parts.length) out.freed.push(n);
    out.pics[b.shape] = P.hasPicture(id);
    if (P.hasPicture(id)) { const px = P.kitPixels(id, 0, 32); let on = 0; for (let q = 3; q < px.length; q += 4) if (px[q] > 200) on++; if (on < 24) out.holes.push(n + ': an empty picture'); }
  } catch (e) { out.throws.push(n + ': ' + (e.stack || e).toString().slice(0, 300)); }
}
process.stdout.write(JSON.stringify(out));
"""


def main():
    t0 = time.time()
    node = shutil.which("node")
    if not node:
        print("skipped: this needs Node.js")
        return 0
    from sentient.items import items as I
    from sentient.world import blocks as B
    from sentient.world import kit as K
    items = I.client_registry()
    carried = sorted({d["sprite"]["b"] for d in items.values() if (d.get("sprite") or {}).get("t") == "block"})
    tmp = tempfile.mkdtemp(prefix="held_")
    try:
        with open(os.path.join(tmp, "d.json"), "w", encoding="utf-8") as f:
            json.dump({"blocks": B.client_registry(), "items": {}, "carried": carried, "stations": [], "kit": K.client_tables()}, f)
        with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
            f.write(JS)
        web = "file://" + os.path.join(ROOT, "web").replace("\\", "/") + "/"
        r = subprocess.run([node, os.path.join(tmp, "run.mjs"), web, os.path.join(tmp, "d.json")], capture_output=True, text=True, encoding="utf-8", timeout=240)
        if not check(r.returncode == 0 and r.stdout.strip().startswith("{"), "the browser's modules run (%s)" % (r.stderr.strip()[-400:] or "ok")):
            return 1
        o = json.loads(r.stdout)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    few = lambda l: "; ".join(l[:5]) + (" ... %d in all" % len(l) if len(l) > 5 else "")
    check(o["carried"] == len(carried) > 800 and not o["throws"], "all %d blocks one can carry looked at (%s)" % (len(carried), few(o["throws"]) or "nothing thrown"))
    flat = {"cross", "crop", "torch", "lantern", "candle", "ladder", "potted", "chain", "painting", "banner", "vine", "lily", "pane", "door", "brazier", "hanging", "cup", "campfire", "scaffold", "none"}
    check(o["model"] > 350 and set(o["flat"]) <= flat and not o["none"], "%d of them are models of themselves, %d have one of their own (the kit's, the androids' machines), the rest is flat by nature (%s)"
          % (o["model"], o["own"], ", ".join("%s %d" % (k, len(v)) for k, v in sorted(o["flat"].items()))))
    check(not o["side"], "each side shows the texture the world gives it, the front to the north (%s)" % (few(o["side"]) or "every one"))
    check(not o["turned"] and not o["measure"], "every side the right way up, nothing turned, mirrored or stretched (%s)" % (few(o["turned"] + o["measure"]) or "every one"))
    check(not o["inward"] and not o["outside"], "the faces look outward and stay in their cell (%s)" % (few(o["inward"] + o["outside"]) or "every one"))
    check(not o["holes"] and not o["colour"], "the mesh is painted with the textures as they are, whole: no hole, no black where there is none (%s)" % (few(o["holes"] + o["colour"]) or "every one"))
    check(not o["glow"], "what gives light glows in the hand (%s)" % (few(o["glow"]) or "every one"))
    b = o["big"]
    check(abs(b["cobblestone"] - 0.6) < 0.01 and abs(b["slab_stone"] - 0.3) < 0.01 and b["carpet_red"] < 0.06 and abs(b["stairs_oak"] - 0.6) < 0.01,
          "all to one measure: a slab half as high as a cube, a carpet flat (%s)" % {k: b[k] for k in ("cobblestone", "slab_stone", "carpet_red", "stairs_oak")})
    check(not o["freed"], "and each gives back what it took (%s)" % (few(o["freed"]) or "every one"))
    check(o["pics"].get("cube") is False and all(o["pics"].get(k) for k in ("stairs", "slab", "fence", "table", "chair", "chest", "sign", "lamp_post")),
          "in the pack a whole cube is the drawn cube, anything less a picture of itself")
    print("\n%d failure(s)  (%.0f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
