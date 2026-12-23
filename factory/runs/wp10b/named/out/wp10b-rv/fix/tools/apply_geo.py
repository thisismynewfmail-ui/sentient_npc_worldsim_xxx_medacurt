# apply_geo.py <web root> <f83|f85...>: the post-merge fix's geometry steps
import sys
root, steps = sys.argv[1].rstrip('/'), sys.argv[2:]
p = root + '/js/hollow/biomech.js'; s = open(p, encoding='utf-8').read()
def between(a, b, new):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:110]); s = s.replace(old, new)

if 'f83' in steps:
    between("// Bellows bound by ribs and strapped: soft pleats", "// A strip of knuckles along a path", '''// Bellows of hide on ribs: `folds` ribs of horn grow from a spine up its back (+z) and curl round it to the front, one out
// at each fold's crest, and a hide hangs between them, drawn to an edge over each rib and sagging in between (aT the height
// fraction, aW 1 on the hide and less under the straps - BREATHE ripples it, scaling the group squashes it), no two folds
// alike; two plates of chitin close it, knuckled round their rims, and flat straps of sinew lash it from plate to plate,
// each drawing the ribs in, so the hide bellies out between the straps: {pleats (flesh: the hide), ribs (bone: the ribs and
// the spine), caps (chitin), straps (sinew, or null with o.straps 0)}. o: r0 (0.3: the hide between two ribs), r1 (0.42:
// the crests), h (0.6), folds (7), straps (5, spaced round it clear of the spine: one runs down the front), pinch (0.4: how
// far a strap draws a crest toward its valley), seed (23)
export function ribBellows(o = {}) {
  const q = o.q === undefined ? 1 : o.q, hero = isHero(q), r0 = pos(o.r0, 0.3), r1 = Math.max(r0 + 0.01, pos(o.r1, 0.42)), h = pos(o.h, 0.6), folds = cnt(o.folds || 7, 7, 1, 40), per = Math.max(2, qn(4, q, 2));
  const ns = cnt(o.straps, 5, 0, 16), pinch = clamp(num(o.pinch, 0.4)), sa = [], sw = 0.3, rnd = seeded(o.seed || 23);
  for (let k = 0; k < ns; k++) sa.push((k + 0.5) / ns * TAU);                    // (the angle from the back (+z) toward +x)
  const pin = (a) => { let m = 0; for (const c of sa) m = Math.max(m, bumpA(a, c, sw)); return m; };
  // each fold its own height (the valleys' places, vy), its own reach out (cr) and its crest a little off its middle (cu)
  const vy = [0], cr = [], cu = [];
  for (let k = 0; k < folds; k++) { vy.push(vy[k] + 1 + (rnd() - 0.5) * 0.4); cr.push(1 - 0.16 * rnd()); cu.push(0.5 + (rnd() - 0.5) * 0.16); }
  const tall = vy[folds]; for (let k = 0; k <= folds; k++) vy[k] /= tall;
  const fold = (t) => { let k = 0; while (k < folds - 1 && t >= vy[k + 1]) k++; return k; }, TS = (k, u) => vy[k] + (vy[k + 1] - vy[k]) * u;
  // the hide's cut: an edge at the rib, hollow on both sides of it
  const sag = (t) => { const k = fold(t), u = (t - vy[k]) / (vy[k + 1] - vy[k]), d = u < cu[k] ? 1 - u / cu[k] : (u - cu[k]) / (1 - cu[k]); return cr[k] * (1 - Math.min(1, d)) ** 1.8; };
  const rad = (t, a) => r0 + (r1 - r0) * sag(t) * (1 - pinch * pin(a));
  const ts = [];                                                                  // (its rings closer together toward the crest)
  for (let k = 0; k < folds; k++) for (let i = 0; i < 2 * per; i++) { const w = i / per; ts.push(TS(k, w < 1 ? cu[k] * (1 - (1 - w) ** 1.35) : cu[k] + (1 - cu[k]) * (w - 1) ** 1.35)); }
  ts.push(1);
  const pleats = tubeGrid([[0, 0, 0], [0, h / 2, 0], [0, h, 0]], rad, { ts, radial: qn(40, q, 14), minRadial: 12, q: 1, up: [0, 0, 1],
    aW: (t, a) => sstep(0.03, 0.1, t) * (1 - sstep(0.9, 0.97, t)) * (1 - 0.8 * pin(a)) });
  // (its painting runs over the folds, not up through them: v along the hide's own cut, so its fibres run from rib to rib -
  // and finer than on a wall, 2.4 of its tiles where a wall has one: a thin hide's fibres)
  const uv = pleats.attributes.uv, nc = uv.count / ts.length;
  for (let i = 0, v = 0; i < ts.length; i++) { if (i) v += Math.hypot((sag(ts[i]) - sag(ts[i - 1])) * (r1 - r0) * 0.8, (ts[i] - ts[i - 1]) * h); for (let j = 0; j < nc; j++) uv.setXY(i * nc + j, uv.getX(i * nc + j) * 2.4, v * 1.6); }
  const rb = [], th = Math.max(0.008, (r1 - r0) * 0.3), sz = r1 + th * 2.2;
  rb.push(vertebralArch([[0, 0.02, sz], [0, h / 2, sz + 0.01], [0, h - 0.02, sz]], { pitch: h / folds / 0.55, scale: () => 0.55, back: [0, 0, 1], q: q * 0.5 }));
  // (a rib on every crest is a pair more than there are valleys between the folds: together they cost what those would)
  const most = [qn(7, q, hero ? 6 : 4), Math.max(2, Math.round((r0 + th) * 47 * q * (hero ? 1 : 0.8)) * (folds - 1) / folds - 1)];
  for (let k = 0; k < folds; k++) {
    const t = TS(k, cu[k]), y = t * h, w = Math.min(th * 0.62, (vy[k + 1] - vy[k]) * h * 0.2);
    for (const sx of [-1, 1]) {
      const pts = [], end = Math.PI - 0.3 - 0.3 * rnd();
      for (let i = 0; i <= 16; i++) { const f = i / 16, a = 0.08 + f * (end - 0.08), rr = rad(t, a) + w * (0.35 - 0.4 * f ** 6), out = f < 0.12 ? sz + (rr - sz) * f / 0.12 : rr; pts.push([sx * Math.sin(a) * out, y + 0.012 * Math.sin(Math.PI * f), Math.cos(a) * out]); }
      rb.push(ribBand(pts, w, { k: 0.72, up: [0, 1, 0], head: 1.5, tip: 0.06, keel: 0.3, keelSide: sx, segs: 17, maxSegs: hero ? 14 : 12, most, radial: 6, twist: 0, q, aK: k }));
    }
  }
  const ribs = mergeX(rb.map((g) => withAttr(nAttr(g), 'aR', 0)));
  // (the plates: near in steps, scale over scale from the rim to the middle)
  const lid = hero ? [[r1 * 1.12, 0], [r1 * 1.16, 0.025], [r1 * 0.98, 0.043], [r1 * 0.95, 0.036], [r1 * 0.66, 0.056], [r1 * 0.63, 0.048], [0, 0.065]] : [[r1 * 1.12, 0], [r1 * 1.16, 0.025], [r1 * 0.98, 0.045], [r0 * 0.6, 0.06], [0, 0.065]], cs = { seg: hero ? 20 : 24, q };
  const cp = [latheX([[0, h], ...lid.map(([x, y]) => [x, h + y])], cs), latheX([...lid.map(([x, y]) => [x, -y]).reverse(), [0, 0]], cs)];
  if (hero) for (const [y, up] of [[h + 0.03, 1], [-0.03, -1]]) cp.push(knuckles(pathArc([0, y, 0], r1 * 1.06, 0, TAU, 48), { closed: true, r: (r1 - r0) * 0.16, pitch: r1 * 1.06 * TAU / 10, out: [0, up, 0], q, seg: 6 }));
  const caps = mergeX(cp.map(nAttr));
  let straps = null;
  if (ns > 0) {
    // (a strap is drawn tight over the ribs, from crest to crest, and gives a little way to the hide between two of them)
    const st = Math.max(0.004, (r1 - r0) * 0.06), w = r1 * 0.085, n = folds * 4, list = [], ct = cu.map((u, k) => TS(k, u));
    sa.forEach((a, k) => {
      const ca = Math.sin(a), cz = Math.cos(a), pts = [], over = ct.map((t) => rad(t, a) + st + th * 0.35);    // (round y from +z toward +x: x = sin, z = cos)
      for (let j = 0; j <= n; j++) {
        const i = Math.min(folds - 1, j >> 2), t = j === n ? 1 : TS(i, [0, 0.5 * cu[i], cu[i], 0.5 + 0.5 * cu[i]][j & 3]), lo = i - (t < ct[i] ? 1 : 0), hi = lo + 1, two = lo >= 0 && hi < folds;
        const line = two ? over[lo] + (over[hi] - over[lo]) * (t - ct[lo]) / (ct[hi] - ct[lo]) : over[lo < 0 ? hi : lo], off = h * Math.min(lo < 0 ? 9 : t - ct[lo], hi < folds ? ct[hi] - t : 9);
        const rr = line - Math.min((line - rad(t, a) - st) * (two ? 0.35 : 1), off);        // (never steeper than it is long: a strap, no zigzag)
        pts.push([ca * rr, -0.02 + (h + 0.04) * t, cz * rr]);
      }
      list.push(sweep(pts, w, { profile: FLAT(st / w), radial: 6, nseg: qn(n, q, folds * 2), cap: true, q: 1, up: [cz, 0, -ca], aK: k }));
    });
    straps = mergeX(list.map(nAttr));
  }
  return { pleats, ribs, caps, straps };
}
''')

if 'f85' in steps:
    between("// A vessel that is not a bottle: a lobed, leaning glass body", "// o: h (0.5: the glass's height), r (0.13)", '''// A vessel that is not a bottle: a lobed, leaning glass body blown long into a tapering neck, standing in a socket of
// bone, gripped by knuckled claws that climb its belly and close on a bone ferrule round the neck, the neck rising through
// a ring of scales into a banded chitin sleeve. A second ferrule, a ring of bone hollowed like a vertebra's end round the
// sleeve's dark bore, sits on it and grips down over its bands with short talons (a valve housing: no lid, no dome, no
// cross-bar, nothing standing out of its middle), and a ribbed feed tube grows out of the sleeve's side, over and down
// along the body into the socket's roots (an alembic grown into its stand, never a bottle, a lantern or a grenade): {glass
// (one sheet, open at its neck: draw both passes), fluid (inset by the wall and closed; aT its height fraction - the fluid
// shader's level), cap (chitin: the sleeve, its bore and its scales), claws (bone: the socket, the claws and the two
// ferrules), tubes (cartilage: the feed tubes, or null), dims {h (the upper ferrule's rim), r, top [x, y, z] (its middle,
// where a hanging flask hangs from), feeds [[x, y, z]...] (where each tube ends)}}.
''')
    rep('pitch: rF * 0.9, out: [0, 1, 0], q, seed: (o.seed || 41) + 9 }));', 'pitch: rF * 1.3, out: [0, 1, 0], q, seg: 6, seed: (o.seed || 41) + 9 }));')
    rep('''  const claws = mergeX(parts.map((g) => withAttr(nAttr(g), 'aR', 0)));
  // the sleeve: chitin bands over the neck's top, tapering up, a flat lip with the bore (a valve housing, cut flat)
  const T1 = axis(1), sl0 = 0.9, sTop = T1[1] + H * 0.045;
  const sleeve = carapace([axis(sl0), axis(0.96), [T1[0], sTop, T1[2]]], (t) => nr * (1.45 - 0.25 * t), { n: 2, flare: 0.24, keel: 0.08, radial: 12, q, up: [1, 0, 0] });
  const lip = latheX([[nr * 0.55, sTop + 0.004], [nr * 1.22, sTop + 0.002], [nr * 1.28, sTop - 0.012], [nr * 1.16, sTop - 0.02]], { seg: qn(16, q, 8), q: 1 }).translate(T1[0], 0, T1[2]);
''','''  // the sleeve: chitin bands over the neck's top, down to the scales, tapering up; its bore, closed deep inside
  const T1 = axis(1), sTop = T1[1] + H * 0.045, top = sTop + 0.004, turned = (pr, seg) => latheX(pr.map(([x, d]) => [nr * x, top - nr * d]), { seg: qn(seg, q, 5), q: 1 }).translate(T1[0], 0, T1[2]);
  const sleeve = carapace([axis(0.84), axis(0.94), [T1[0], top - nr * 0.45, T1[2]]], (t) => nr * (1.5 - 0.3 * t), { n: 2, flare: 0.24, keel: 0.08, radial: 12, q, up: [1, 0, 0] });
  const bore = turned([[0.8, 0.42], [0, 0.72]], hero ? 14 : 13);
  // the upper ferrule, its rim its highest line, and the talons grown out of it (each its own length)
  parts.push(turned(hero ? [[1.12, 1.05], [1.4, 0.82], [1.52, 0.46], [1.2, 0], [1.2, 0], [0.62, 0.5]] : [[1.12, 1], [1.5, 0.5], [1.15, 0], [0.62, 0.5]], hero ? 14 : 13));
  const nTal = hero ? 5 : 3, rt = seeded((o.seed || 41) + 17);
  for (let k = 0; k < nTal; k++) {
    const at = a0 + 0.3 + (k + (rt() - 0.5) * 0.3) / nTal * TAU, c = Math.cos(at), sn = Math.sin(at), dn = nr * (1.3 + 1.1 * rt()), P = (r, y) => [T1[0] + c * nr * r, y, T1[2] + sn * nr * r];
    parts.push(sweep([P(1.1, top - nr * 0.3), P(1.72, top - nr * 0.75), P(1.9, top - nr - dn * 0.5), P(1.6, top - nr - dn)], (u) => nr * (0.4 - 0.35 * u), { radial: 4, nseg: hero ? 4 : 2, q, profile: FLAT(0.75), up: [c, 0, sn] }));
  }
  const claws = mergeX(parts.map((g) => withAttr(nAttr(g), 'aR', 0)));
''')
    rep("const cap = mergeX([sleeve, lip, scales].map(nAttr));", "const cap = mergeX([sleeve, bore, scales].map(nAttr));")
    rep("{ closed: true, n: hero ? 7 : 5, w: rF * 0.95,", "{ closed: true, n: hero ? 7 : 4, w: rF * 0.95,")
    rep('''      const b = [T1[0] + c * nr * 0.3, sTop, T1[2] + sn * nr * 0.3];
''','''      const S = (r, d) => [T1[0] + c * nr * r, top - nr * d, T1[2] + sn * nr * r], b = S(0.55, 1.75);
''')
    rep('''        // out of the sleeve's top, over in a short arc, down along the body (clear of its widest lobe) into the socket's roots
''','''        // out of the sleeve's side, over in a short arc, down along the body (clear of its widest lobe) into the socket's roots
''')
    rep("P = [b, [b[0] + c * nr * 1.2, sTop + H * 0.07, b[2] + sn * nr * 1.2], off(0.86, tr * 3.2 + nr * 0.6),","P = [b, S(2.0, 1.5), S(3.0, 1.8), off(0.8, tr * 3 + nr * 1.1),")
    rep("const reach = pos(o.reach, 0.45) * (0.8 + 0.4 * rnd()), yEnd = sTop - drop, e = [b[0] + c * reach, yEnd, b[2] + sn * reach];",
        "const reach = pos(o.reach, 0.45) * (0.8 + 0.4 * rnd()), yEnd = sTop - drop, F = (f, g) => [T1[0] + c * (nr * 0.3 + reach * f), sTop - drop * g, T1[2] + sn * (nr * 0.3 + reach * f)], e = [T1[0] + c * (nr * 0.3 + reach), yEnd, T1[2] + sn * (nr * 0.3 + reach)];")
    rep("P = [b, [b[0] + c * 0.06, b[1] + 0.03, b[2] + sn * 0.06], [b[0] + c * reach * 0.45, b[1] - (b[1] - yEnd) * 0.25, b[2] + sn * reach * 0.45], [b[0] + c * reach * 0.85, b[1] - (b[1] - yEnd) * 0.75, b[2] + sn * reach * 0.85], e];",
        "P = [b, S(2.0, 1.5), F(0.45, 0.25), F(0.85, 0.75), e];")
    rep("tl.push(ribTube(P, tr, { ribs: 18, ribAmp: 0.24, radial: 6, q: q * 0.75 }));","tl.push(ribTube(P, (t) => tr * (1.12 - 0.3 * t) * (1 + 1.1 * Math.exp(-((t / 0.06) ** 2))), { ribs: 17, ribAmp: 0.34, ribSharp: 4, radial: 7, q: q * 0.75 }));")

open(p, 'w', encoding='utf-8').write(s); print('applied', steps, 'to', root)
