# tests_all.py <root> <step...>: the two suites' additions, one step a commit (each asserts what it replaces)
import sys
root, steps = sys.argv[1].rstrip('/'), sys.argv[2:]
F = {'lib': root + '/tests/test_hollow_biomech.py', 'sh': root + '/tests/test_hollow_shaders.py'}
S = {k: open(p, encoding='utf-8').read() for k, p in F.items()}
def rep(k, a, b, n=1):
    assert S[k].count(a) == n, (k, S[k].count(a), a[:110]); S[k] = S[k].replace(a, b)
def before(k, a, new): rep(k, a, new + a)

ENV0 = '    env = bio.get("env") or [1, 0]\n'
if 'f82' in steps:                                                                       # 8 (2): cartilage ribbed and matte
    before('lib', "  const ev = layer(L1.index.get('bio_env'));\n", """  // how the relief runs (WP-10b): [its mean step round the part (u), along it (v), how far the rows' means are apart]
  const grain = {}, height = (n) => { const d = layer(L1.index.get(n)); return (x, y) => d[((y & 31) * 32 + (x & 31)) * 4 + 3]; };
  for (const n of ['bio_flesh', 'bio_cart']) {
    const h = height(n), rows = []; let u = 0, v = 0;
    for (let y = 0; y < 32; y++) { let s = 0; for (let x = 0; x < 32; x++) { s += h(x, y); u += Math.abs(h(x + 1, y) - h(x, y)) / N; v += Math.abs(h(x, y + 1) - h(x, y)) / N; } rows.push(s / 32); }
    grain[n] = [+u.toFixed(1), +v.toFixed(1), Math.round(Math.max(...rows) - Math.min(...rows))];
  }
""")
    rep('lib', "relief, env: [+eMean.toFixed(3), +eMax.toFixed(3)] };", "relief, grain, env: [+eMean.toFixed(3), +eMax.toFixed(3)] };")
    before('lib', ENV0, """    gr = bio.get("grain") or {}
    cg = gr.get("bio_cart") or [1, 0, 0]
    check(cg[1] >= 1.8 * cg[0], "cartilage is painted ribbed: its relief is rings round the part, not streaks along it (mean step round and along: %s)" % cg[:2])
""")
    rep('lib', "matte: Object.fromEntries(['bone', 'flesh'].map(", "matte: Object.fromEntries(['bone', 'flesh', 'cart'].map(")
    rep('lib', "    check(len(mt) == 2 and all(", "    check(len(mt) == 3 and all(")
    rep('lib', """          "what must read as dry stays dry: bone is matte ivory and flesh is dull, fibrous tissue - they mirror next to nothing, their roughness is over "
          "a half and their gloss low, so no crisp white highlight (as wet things have) stands on them (F0, roughness, gloss: %s)" % mt)
""", """          "what must read as dry stays dry: bone is matte ivory, flesh dull, fibrous tissue, cartilage dull and ribbed, never a glossy membrane - they "
          "mirror next to nothing, their roughness is over a half and their gloss low, so no crisp white highlight (as wet things have) stands on them "
          "(F0, roughness, gloss: %s)" % mt)
""")

SH0 = "  } catch (e) { out.behaviourFatal"
SHP = """        fr = res.get("front") or {}
"""
if 'f81' in steps:                                                                       # 8 (1): flesh does not repeat
    before('lib', ENV0, """    fg = gr.get("bio_flesh") or [1, 1, 255]
    check(fg[1] <= 0.4 * fg[0] and fg[2] <= 40,
          "flesh is painted as strands that run on along it, tile after tile: nothing in it ends, so no row of equal scales stands on a wall (mean step "
          "round and along, its rows' means apart: %s)" % fg)
""")
    before('sh', SH0, """    // the paintings on a wall (WP-10b): 240 x 240 pixels of its brightness, seen square on, so many tiles across (v up it)
    const WP = 240, wpx = new Uint8Array(WP * WP * 4), wcam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 10);
    const wall = (k, tiles) => {
      const w = tiles / M.LIT[k][5], g = new THREE.PlaneGeometry(w, w), uv = g.attributes.uv, sc = new THREE.Scene(), L = new Float32Array(WP * WP);
      for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w, uv.getY(i) * w);
      sc.add(one(g, k, lit())); wcam.left = wcam.bottom = -w / 2; wcam.right = wcam.top = w / 2; wcam.position.set(0, 0, 2); wcam.updateProjectionMatrix(); wcam.updateMatrixWorld();
      renderer.setScissorTest(true); renderer.setViewport(0, 0, WP, WP); renderer.setScissor(0, 0, WP, WP); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(sc, wcam);
      gl.readPixels(0, 0, WP, WP, gl.RGBA, gl.UNSIGNED_BYTE, wpx); renderer.setScissorTest(false); g.dispose();
      for (let i = 0; i < L.length; i++) L[i] = wpx[i * 4] * 0.299 + wpx[i * 4 + 1] * 0.587 + wpx[i * 4 + 2] * 0.114;
      return L;
    };
    // how much a wall repeats: its slopes against its slopes one tile (120 of its pixels) on, across it and up it (1: the same
    // picture again)
    const again = (L, dx, dy) => { let ab = 0, aa = 0, bb = 0; for (let y = 3; y < WP - 3 - dy; y++) for (let x = 3; x < WP - 3 - dx; x++) for (const d of [3, 3 * WP]) { const i = y * WP + x, j = i + dy * WP + dx, a = L[i + d] - L[i - d], b = L[j + d] - L[j - d]; ab += a * b; aa += a * a; bb += b * b; } return +(ab / Math.sqrt(aa * bb || 1)).toFixed(3); };
    const repeats = (k) => { const L = wall(k, 2); return [again(L, 120, 0), again(L, 0, 120)]; };
    out.again = { flesh: repeats('flesh') };
""")
    before('sh', SHP, """        ag = res.get("again") or {}
        check(max(ag.get("flesh") or [1]) <= 0.78,
              "a wall of flesh does not stand in rows: one tile of its painting on, across it or up it, it is not the same picture again (likeness %s; "
              "1 is a stamp, a second, larger, shifted reading of the painting keeps it under 0.78)" % ag.get("flesh"))
""")
if 'f84' in steps:                                                                       # 8 (4): the chitin's lines run on, and lean
    before('lib', "  const ev = layer(L1.index.get('bio_env'));\n", """  // chitin's growth lines, each followed round a whole tile: the highest its floor comes, between two columns too
  const lines = [], ch = height('bio_chitin');
  for (let y0 = 0; y0 < 32; y0++) {
    if (ch(0, y0) >= 90 || ch(0, y0) > ch(0, y0 - 1) || ch(0, y0) >= ch(0, y0 + 1)) continue;
    let y = y0, top = ch(0, y0);
    for (let x = 1; x <= 32; x++) {
      let b = y; for (const k of [y - 1, y + 1]) if (ch(x, k) < ch(x, b)) b = k;
      top = Math.max(top, ch(x, b), (ch(x - 1, y) + ch(x, y) + ch(x - 1, b) + ch(x, b)) / 4); y = b;
    }
    lines.push([y0, Math.round(top), ((y - y0) & 31) === 0]);
  }
""")
    rep('lib', "relief, grain, env: [", "relief, grain, lines, env: [")
    before('lib', ENV0, """    ln = bio.get("lines") or []
    check(len(ln) >= 2 and all(top <= 95 and closed for _, top, closed in ln),
          "chitin's growth lines run on round the part: none closes anywhere in its tile (a dash comes back on a floor in rows, as floorboards; the "
          "highest each comes, of 255, and its return: %s)" % ln)
""")
    rep('sh', "    out.again = { flesh: repeats('flesh') };\n", "    out.again = { flesh: repeats('flesh'), chitin: repeats('chitin') };\n")
    before('sh', SHP, """        check((ag.get("chitin") or [1, 1])[1] <= 0.45,
              "a floor of chitin does not stand in columns: one tile of its painting on along the part, the tile's waves are not over the last one's "
              "(likeness round and along %s, along at most 0.45)" % ag.get("chitin"))
""")

GROWN = """// ---------------------------------------------------------------------------------------------- 1d. grown, not moulded
// What told the art pass's forms from plastic (WP-10b's re-verification, finding 8), measured near and far
out.grown = G(() => {
  const r = {}, rad = Math.hypot;
  // the highest a part's surface comes over a point of the ground plan
  const over = (g, x, z) => {
    const p = g.attributes.position, ix = g.index.array; let top = -Infinity;
    for (let t = 0; t < ix.length; t += 3) {
      const [a, b, c] = [ix[t], ix[t + 1], ix[t + 2]], ax = p.getX(a) - x, az = p.getZ(a) - z, bx = p.getX(b) - x, bz = p.getZ(b) - z, cx = p.getX(c) - x, cz = p.getZ(c) - z;
      const u = bx * cz - bz * cx, v = cx * az - cz * ax, w = ax * bz - az * bx, d = u + v + w;
      if (Math.abs(d) > 1e-14 && u / d >= 0 && v / d >= 0 && w / d >= 0) top = Math.max(top, (u * p.getY(a) + v * p.getY(b) + w * p.getY(c)) / d);
    }
    return top;
  };
"""
MARK = "// ---------------------------------------------------------------------------------------------- 2. frames, mergeX\n"
if 'f83' in steps:                                                                       # 8 (3): the bellows, hide between ribs of horn
    before('lib', MARK, GROWN + """  // the bellows: rings of its hide from the bottom up [height, reach]; crests and valleys; each crest's ribs of horn (aK the
  // fold), left and right: how far from the crest in folds, and how wide its tip is of its middle; how hollow the hide
  // hangs between a crest and a valley (0.5: a straight cone; a moulded pleat bulges over it)
  r.bellows = {};
  for (const q of [1, 0.45]) {
    const b = B.ribBellows({ q }), p = b.pleats.attributes.position, t = b.pleats.attributes.aT, rows = new Map();
    for (let i = 0; i < p.count; i++) { const k = t.getX(i).toFixed(5), row = rows.get(k) || [p.getY(i), 0]; row[1] = Math.max(row[1], rad(p.getX(i), p.getZ(i))); rows.set(k, row); }
    const R = [...rows.values()].sort((x, y) => x[0] - y[0]), crest = [], valley = [R[0]];
    for (let i = 1; i < R.length - 1; i++) { if (R[i][1] > R[i - 1][1] && R[i][1] > R[i + 1][1]) crest.push(R[i]); else if (R[i][1] < R[i - 1][1] && R[i][1] < R[i + 1][1]) valley.push(R[i]); }
    valley.push(R[R.length - 1]);
    const at = (y) => { let i = 0; while (i < R.length - 2 && R[i + 1][0] < y) i++; return R[i][1] + (R[i + 1][1] - R[i][1]) * (y - R[i][0]) / (R[i + 1][0] - R[i][0]); };
    const hs = crest.map((c, k) => valley[k + 1][0] - valley[k][0]), g = b.ribs.attributes, wide = Math.max(...R.map((x) => x[1]));
    let off = 0, tip = 0, sag = 0, ribs = 0;
    crest.forEach((c, k) => {
      for (const v of [valley[k], valley[k + 1]]) sag = Math.max(sag, (at((c[0] + v[0]) / 2) - v[1]) / (c[1] - v[1]));
      for (const sd of [-1, 1]) {
        const ys = [], ends = [[Infinity, -Infinity], [Infinity, -Infinity]];
        for (let i = 0; i < g.position.count; i++) {
          if (Math.round(g.aK.getX(i)) !== k || g.position.getX(i) * sd <= 0 || rad(g.position.getX(i), g.position.getZ(i)) > wide * 1.2) continue;
          const f = g.aT.getX(i), y = g.position.getY(i);
          if (f > 0.35 && f < 0.65) { ys.push(y); ends[0][0] = Math.min(ends[0][0], y); ends[0][1] = Math.max(ends[0][1], y); }
          if (f > 0.985) { ends[1][0] = Math.min(ends[1][0], y); ends[1][1] = Math.max(ends[1][1], y); }
        }
        if (!ys.length) continue;
        ribs++; off = Math.max(off, Math.abs(ys.reduce((a, v) => a + v, 0) / ys.length - c[0]) / hs[k]); tip = Math.max(tip, (ends[1][1] - ends[1][0]) / (ends[0][1] - ends[0][0]));
      }
    });
    r.bellows[q] = { folds: crest.length, ribs, off: +off.toFixed(2), tip: +tip.toFixed(2), sag: +sag.toFixed(2), uneven: +(Math.max(...hs) / Math.min(...hs)).toFixed(2) };
  }
  return r;
});

""")
    before('lib', "    # 2. frames and mergeX\n", """    # 1d. grown, not moulded (finding 8)
    gw = res.get("grown") or {}
    bl = gw.get("bellows") or {}
    check(not gw.get("err") and len(bl) == 2 and all(b["folds"] == 7 and b["ribs"] == 14 and b["off"] <= 0.25 and b["tip"] <= 0.35 and b["sag"] <= 0.42 and b["uneven"] >= 1.15 for b in bl.values()),
          "the bellows are hide on ribs, not moulded saucers: a rib of horn along every fold's crest on both sides, running out in a point, the hide hollow "
          "between crest and valley, no two folds alike (%s)" % (gw.get("err") or bl))
""")
    rep('lib', '"ribBellowsPleats": 2337, "ribBellowsRibs": 3072, "ribBellowsCaps": 1572, "ribBellowsStraps": 1095,', '"ribBellowsPleats": 2337, "ribBellowsRibs": 2726, "ribBellowsCaps": 1524, "ribBellowsStraps": 1095,')
    rep('lib', "sinew straps, knuckled plates); the repair", "sinew straps, knuckled plates - and again when its folds became hide between ribs of horn); the repair")
if 'f85' in steps:                                                                       # 8 (5): the flask's ring
    rep('lib', "  return r;\n});\n\n" + MARK, """  // the flask: its top is an open ring - how far any part of it stands over the rim, and how deep under the rim the middle
  // lies (of the rim's radius; five points of the middle third)
  r.flask = {};
  for (const q of [1, 0.45]) for (const seed of [41, 7, 99]) {
    const f = B.flask({ q, seed, tubes: 2 }), [tx, ty, tz] = f.dims.top, all = [f.glass, f.cap, f.claws, f.tubes], c = f.claws.attributes.position;
    let rim = 0, n = 0, high = -Infinity, mid = -Infinity;
    for (let i = 0; i < c.count; i++) if (Math.abs(c.getY(i) - ty) < 1e-4) { rim += rad(c.getX(i) - tx, c.getZ(i) - tz); n++; }
    rim /= Math.max(1, n);
    for (const g of all) { g.computeBoundingBox(); high = Math.max(high, g.boundingBox.max.y - ty); }
    for (const [x, z] of [[0, 0], [0.3, 0], [-0.3, 0], [0, 0.3], [0, -0.3]]) for (const g of all) mid = Math.max(mid, over(g, tx + x * rim + 1e-6, tz + z * rim + 2e-6) - ty);
    r.flask[q + ' ' + seed] = { rim: n, high: +high.toFixed(4), mid: +(mid / rim).toFixed(2) };
  }
  return r;
});

""" + MARK)
    before('lib', "    # 2. frames and mergeX\n", """    fl = gw.get("flask") or {}
    check(not gw.get("err") and len(fl) == 6 and all(f["rim"] >= 5 and f["high"] <= 2e-3 and f["mid"] <= -0.4 for f in fl.values()),
          "the flask ends in a ring of bone, not in a lid with a straw: the ring's rim is its highest line, its middle lies open and deep under it, no "
          "tube stands out of it (%s)" % (gw.get("err") or fl))
""")
    rep('lib', '"flaskCap": 668, "flaskClaws": 1796,\n    "flaskTubes": 222,', '"flaskCap": 630, "flaskClaws": 1801,\n    "flaskTubes": 186,')
    rep('lib', "the flask's top (a ferrule, a short banded sleeve with a ring of scales, one feed tube down its side) and the\n# parts that carry knuckles.",
        "the flask's top (a ferrule, a short banded sleeve with a ring of scales, one feed tube down its side - and again\n# when a ring of bone took the place of its lid) and the parts that carry knuckles.")
if 'f4' in steps:                                                                        # 4: no texel's edge in a highlight
    rep('sh', "    out.again = { flesh: repeats('flesh'), chitin: repeats('chitin') };\n", """    out.again = { flesh: repeats('flesh'), chitin: repeats('chitin') };
    // how much more a wall's brightness steps where one texel of its painting gives way to the next than between, up it or
    // across it: 8 texels of 30 pixels, their middles at 15, 45, ... (1: no texel to be seen)
    const steps = (L, up) => {
      const on = [0, 0], off = [0, 0], a = up ? WP : 1, b = up ? 1 : WP;
      for (let i = 2; i < WP - 2; i++) { const e = (i + 15) % 30, to = e <= 1 || e >= 28 ? on : e >= 7 && e <= 22 ? off : null; if (!to) continue; for (let k = 0; k < WP; k++) { to[0] += Math.abs(L[(i + 2) * a + k * b] - L[(i - 2) * a + k * b]); to[1]++; } }
      return +((on[0] / on[1]) / Math.max(1e-3, off[0] / off[1])).toFixed(2);
    };
    out.texels = { chitin: steps(wall('chitin', 0.25), true), bone: steps(wall('bone', 0.25)), flesh: steps(wall('flesh', 0.25)) };
""")
    before('sh', SHP, """        tx = res.get("texels") or {}
        check(len(tx) == 3 and max(tx.values()) <= 2.5,
              "no texel of a painting shows in a highlight: close to a wall its light changes no faster where one texel gives way to the next than "
              "inside it (times as fast, at most 2.5: %s)" % tx)
""")
if 'f5' in steps:                                                                        # 5: guards that hold
    i = S['sh'].index("    // the shared sheen and grade (WP-10b repair, finding 4): one frame of stepSheen"); j = S['sh'].index("    // the paintings on a wall (WP-10b)", i)
    S['sh'] = S['sh'][:i] + """    // the shared sheen and grade (WP-10b): one frame of stepSheen / stepTone (0.05) changes a lit part a little, the step
    // down to 0 as little as any other (nothing switches at the cheap level), the whole way a lot - on a sac of bone, of
    // chitin and of flesh, each with terms of its own that must fade
    const Us = m.bone.uniforms;
    if (Us.uSheen && Us.uTone) {
      const shot = (k, sh, tn) => { Us.uSheen.value = sh; Us.uTone.value = tn; return cover(one(B.sac({ r: [0.3, 0.4, 0.3], lobes: [[1.2, 0.5, 0.2, 0.4]] }), k, lit())).copy; };
      const dd = (a, b) => { let mx = 0, sum = 0, n = 0; for (let i = 0; i < a.length; i += 4) { const v = Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i + 1] - b[i + 1]), Math.abs(a[i + 2] - b[i + 2])); mx = Math.max(mx, v); sum += v; if (a[i] + a[i + 1] + a[i + 2] > 12) n++; } return [mx, +(sum / Math.max(1, n)).toFixed(2)]; };
      out.sheen = {};
      for (const k of ['bone', 'chitin', 'flesh']) {
        const s1 = shot(k, 1, 0.4), s0 = shot(k, 0, 0.4);
        out.sheen[k] = { step1: dd(s1, shot(k, 0.95, 0.4)), step0: dd(shot(k, 0.05, 0.4), s0), full: dd(s1, s0), tone: dd(s1, shot(k, 1, 0.35)) };
      }
      Us.uSheen.value = 1; Us.uTone.value = 0.4;
    }
""" + S['sh'][j:]
    i = S['sh'].index('        check(sh and sh["full"][1] > 4'); j = S['sh'].index('        ag = res.get("again") or {}', i)
    S['sh'] = S['sh'][:i] + """        check(len(sh) == 3 and all(max(v["step1"][0], v["step0"][0], v["tone"][0]) <= 6 and v["full"][1] > 4 * max(v["step1"][1], v["step0"][1], 0.05) for v in sh.values()),
              "the shared sheen and grade never switch a lit surface: one stepper frame (0.05) changes no pixel of a sac of bone, of chitin or of flesh by "
              "more than 6 of 255 - the step down to the cheap level neither - while the whole way changes it far more (max, mean: %s)" % sh)
""" + S['sh'][j:]
    # the library suite: every fade by name, the knuckles' sizes
    rep('lib', """    scaled: /curv \\*= ks/.test(M.LIT_FRAG) && /near \\* ks;/.test(M.LIT_FRAG) && /mix\\(0\\.3, smoothstep/.test(M.LIT_FRAG),
""", """    fades,
""")
    rep('lib', """  return { step: M.SURF_STEP, jump: +jump.toFixed(4), sheenFrames,""", """  // every term that must fade, by name, in the shader's own source (one sac in a picture cannot show them all): with uSheen
  // the hive's veins, the grime, the pores, the bone's age, the curvature, the mirrored hall and the mirrored sky; with how
  // much a pixel spans the curvature, the relief, a highlight's edge and its glassy core (the lamps' and the sky's), the strands
  const src = M.LIT_FRAG.replace(/\\/\\/[^\\n]*/g, ''), fades = {};
  for (const [k, re] of Object.entries({
    veins: /vnet = [^;]*\\* ks;/, grime: /trail = [^;]*\\* ks;/, pores: /pore = [^;]*\\* ks;/, age: /age = mix\\(0\\.3, [^;]*, ks\\);/, curvature: /curv \\*= ks \\* /,
    mirror: /textureLod\\(uBio, [^;]*\\.rgb \\* \\(2\\.0 \\* min\\(uSheen, 1\\.0\\)\\);/, sky: /\\* min\\(max\\(uSheen, 0\\.0\\), 1\\.0\\), clamp\\(sky/,
    curvatureFar: /curv \\*= [^;]*\\(1\\.0 - smoothstep\\([\\d., ]+, length\\(fwidth\\(Ng\\)\\)\\)\\);/, relief: /\\(1\\.0 - smoothstep\\([\\d., ]+, tpp\\)\\)/,
    edge: /float aw = fwidth\\(nh\\) \\* 1\\.5,/, lampCore: /float core = \\(1\\.0 - smoothstep\\([\\d., ]+, aw\\)\\) \\* crisp;/, skyCore: /\\* crisp \\* \\(1\\.0 - smoothstep\\([\\d., ]+, aw\\)\\)/,
    strands: /mix\\(0\\.6, [^;]*, 1\\.0 - smoothstep\\([\\d., ]+, fwidth\\(sa\\)\\)\\);/,
  })) fades[k] = re.test(src);
  return { step: M.SURF_STEP, jump: +jump.toFixed(4), sheenFrames,""")
    rep('lib', """    check(not su.get("err") and su.get("fracLod") and su.get("scaled"),
          "the mirrored hall is read at one level a material (from its base roughness, never the pixel's: no level boundary, no blotches) and the "
          "lit shader scales its curvature, veins and bone age by uSheen (no switch as it reaches 0) (%s)" % {k: su.get(k) for k in ("fracLod", "scaled")})
""", """    fd = su.get("fades") or {}
    check(not su.get("err") and su.get("fracLod") and len(fd) == 13 and all(fd.values()),
          "the mirrored hall is read at one level a material (from its base roughness, never the pixel's: no level boundary, no blotches), and every term "
          "that uSheen moves fades with it (no switch as it reaches 0), every fine one with what a pixel spans (no sparkle): %s"
          % ([k for k, v in fd.items() if not v] or "%d fades" % len(fd)))
""")
    rep('lib', "  return r;\n});\n\n" + MARK, """  // a strip of knuckles: how many neighbours are of one size (within 5 %), the largest over the smallest, the widest gap over
  // the narrowest
  r.knobs = {};
  for (const q of [1, 0.45]) for (const seed of [61, 5]) {
    const g = B.knuckles([[0, 0, 0], [1, 0, 0], [2, 0, 0]], { q, seed }).attributes, ex = [];
    for (let i = 0; i < g.position.count; i++) { const k = Math.round(g.aK.getX(i)), e = ex[k] || (ex[k] = [9, -9, 9, -9]), x = g.position.getX(i), z = g.position.getZ(i); e[0] = Math.min(e[0], z); e[1] = Math.max(e[1], z); e[2] = Math.min(e[2], x); e[3] = Math.max(e[3], x); }
    const w = ex.map((e) => e[1] - e[0]), at = ex.map((e) => (e[2] + e[3]) / 2), gap = at.slice(1).map((x, i) => x - at[i]);
    r.knobs[q + ' ' + seed] = { n: w.length, alike: +(w.slice(1).filter((v, i) => Math.abs(v - w[i]) < 0.05 * Math.max(v, w[i])).length / (w.length - 1)).toFixed(2), sizes: +(Math.max(...w) / Math.min(...w)).toFixed(2), gaps: +(Math.max(...gap) / Math.min(...gap)).toFixed(2) };
  }
  return r;
});

""" + MARK)
    before('lib', "    # 2. frames and mergeX\n", """    kn = gw.get("knobs") or {}
    check(not gw.get("err") and len(kn) == 4 and all(k["n"] >= 15 and k["alike"] <= 0.25 and k["sizes"] >= 1.5 and k["gaps"] >= 1.5 for k in kn.values()),
          "knuckles are grown, not a row of equal pegs: neighbours differ in size, their gaps wander (the share of like neighbours, the largest over the "
          "smallest, the widest gap over the narrowest: %s)" % (gw.get("err") or kn))
""")
if 'f7' in steps:                                                                        # 7: junk in any option
    rep('lib', """  r.forms = { n: Object.keys(odd).length, bad: oddBad };
""", """  r.forms = { n: Object.keys(odd).length, bad: oddBad };
  // junk in any one option, or argument, counts as not given (WP-10b's re-verification, finding 7): every option each
  // generator's own source reads, fed what a hole in a tile may hold - no number, a word, nothing at the far quality;
  // no end or next to nothing at the near one - makes a part of finite points that a machine can hold
  const S4 = [[0, 0.5, 0], [0.5, 1.1, 0.2], [1.0, 0.8, -0.4]], CALLS = {
    vertebra: [], vertebralArch: [S3], ribCage: [], ribArch: [2, 2, 1], iris: [], lamp: [], armChain: [2, 1], seatGeo: ['stool'], seatRow: ['stool', 2, 0.8], spar: [[0, 0, 0], [0, 1, 0]],
    tubeGrid: [S3, 0.05], longBone: [[0, 0, 0], [0, 1, 0]], conduit: [S3, 0.08], collarAt: [S3, 0.5, 0.08], rootFlare: [[0, 0, 0], [0, 1, 0], 0.1], tendonWrap: [S3, 0.2, 0.6, 0.06],
    boneClamp: [S3, 0.5, 0.06], boneKnot: [[0, 0, 0], 0.05], spineColumn: [S3], ribBand: [S3, 0.04], flask: [], spinePiston: [], ribBellows: [], knuckles: [S3], plateX: [0.6, 0.4],
    cableBundle: [S3], webbing: [S3, S4], carapace: [S3, 0.3] };
  const tried = {}, worse = {}, feed = (name, what, args) => {
    tried[name] = (tried[name] || 0) + 1;
    try {
      const v = B[name](...args), gs = v.isBufferGeometry ? [v] : Object.values(v).filter((x) => x && x.isBufferGeometry), n = gs.reduce((s, g) => s + g.attributes.position.count, 0);
      if (!gs.length || !gs.every(fin) || n > 250000) worse[name + ' ' + what] = n > 250000 ? n + ' vertices' : 'not finite';
    } catch (e) { worse[name + ' ' + what] = 'throws: ' + String(e.message || e).slice(0, 80); }
  };
  for (const [name, args] of Object.entries(CALLS)) {
    const reads = new Set(['q', ...[...B[name].toString().matchAll(/\\bo\\.([A-Za-z]\\w*)/g)].map((m) => m[1])]);
    for (const [q, junk] of [[0.45, { 'no number': NaN, 'a word': 'x', nothing: null }], [1, { 'no end': Infinity, 'next to nothing': 1e-9 }]]) for (const [jn, j] of Object.entries(junk)) {
      for (const k of reads) feed(name, `${k} ${jn}`, [...args, { q, [k]: j }]);
      args.forEach((a, i) => feed(name, `argument ${i} ${jn}`, [...args.slice(0, i), j, ...args.slice(i + 1), { q }]));
    }
  }
  r.junk = { n: Object.values(tried).reduce((a, b) => a + b, 0), of: Object.keys(tried).length, bad: worse };
""")
    rep('lib', """          "negative or a string, every one of %s cases makes finite geometry and none throws (%s)" % (fo.get("n"), fo.get("bad") or "all finite"))
""", """          "negative or a string, every one of %s cases makes finite geometry and none throws (%s)" % (fo.get("n"), fo.get("bad") or "all finite"))
    ju = ed.get("junk") or {}
    check(not ed.get("err") and ju.get("of") == 28 and ju.get("n", 0) >= 1000 and not ju.get("bad"),
          "and junk in any one of their options or arguments counts as not given: %s cases over %s generators, every option each one reads, none throws, "
          "hangs, makes a point at no place or asks for more than a machine can hold (%s)"
          % (ju.get("n"), ju.get("of"), dict(list((ju.get("bad") or {}).items())[:12]) or "all sound"))
""")
for k, p in F.items(): open(p, 'w', encoding='utf-8').write(S[k])
print('tests', steps, 'in', root)
