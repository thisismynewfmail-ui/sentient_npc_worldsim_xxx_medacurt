import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read()
def one(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100])
    s = s.replace(a, b)
# ---- the harness: what her snapshot says of her body can change while she is held
one("""  // A: every height and look, four facings; B: every height in every mode; E: the body language in its modes; H: more
  // hairstyles bowed in despair; G: her gaze turned to the side, long hair and wide hats; an empty cocoon; S: stand-ins
  const A = [], B = [], E = [], HS = [], G = [];
""", """  // A: every height and look, four facings; B: every height in every mode; E: the body language in its modes; H: more
  // hairstyles bowed in despair; G: her gaze turned to the side, long hair and wide hats; C: her state changing after the
  // bands are fitted; an empty cocoon; S: stand-ins
  const A = [], B = [], E = [], HS = [], G = [], C = [];
""")
one("""    G.push({ e, x, z, f, h: q.h, md: q.md, look: q.what, em: q.emo, inside: 0, deep: -1e9 });
  });
""", """    G.push({ e, x, z, f, h: q.h, md: q.md, look: q.what, em: q.emo, inside: 0, deep: -1e9 });
  });
  // C: what she feels changing after the bands are fitted. Grief, shivering with cold and in pain, all at once, sink her
  // furthest back (her shoulders 10-12 cm); pride throws her chest out furthest forward: from the one to the other in a
  // quarter of a second, each way, the slightest and the broadest, 1.50 and 1.92 m, in a dress, a cloak and with bare arms
  const SUNK = { em: ['grief', 1.0], cold: 1.0, pain: 1.0 }, PROUD = { em: ['pride', 1.0], cold: 0, pain: 0 };
  n = 0;
  for (const h of [1.5, 1.92]) for (const [what, look, hair, wear] of [['slim', 'slim', 'braid', null], ['broadest', '', 'long_straight', null], ['long dress', 'dress', 'twin_tails', null],
    ['hooded cloak', 'broad', 'twin_braids', { jacket: { k: 'clothes:elder_hooded_cloak', col: '#5a4a3a' } }]]) for (const down of [true, false]) {
    const x = 4 + 4 * (n % 14), z = 73 + 5 * Math.floor(n / 14), f = n % 4, app = dress(look ? woman : Object.assign({}, woman, BROADEST), h, look, hair), [sg, sa] = SGSA.endure || [0, 0];
    if (wear) app.outfit = wear;
    const e = place(x, z, f, app, 'endure', sg, sa, 'cc' + n);
    Object.assign(e, down ? PROUD : SUNK);
    C.push({ e, x, z, f, h, md: 'endure', look: what + ' ' + hair, em: down ? 'proud, then grief, cold and pain' : 'grief, cold and pain, then proud', then: down ? SUNK : PROUD, inside: 0, deep: -1e9 });
    n++;
  }
""")
one("em: e.em || undefined, yaw: e.obj.rotation.y,", "em: e.em || undefined, cold: e.cold || undefined, pain: e.pain || undefined, yaw: e.obj.rotation.y,")
one("  const ROUNDS = B.concat(E, HS, G);\n", "  const ROUNDS = B.concat(E, HS, G, C);\n")
one("""  const summ = (c) => ({ h: c.h, md: c.md, look: c.look || 'slim braid', em: c.em || null, inside: c.inside, deep: +c.deep.toFixed(3), n: c.n, body: c.body });
""", """  // C: her state changes: the bands against her whole surface in every frame of the half second it takes her to sink or to
  // straighten, then through two seconds of the new one (her body against the cocoon too), and how many fits those took
  const fitsOf = (c) => cocoonBands(D.devAt(c.x, Y, c.z)).fits;
  const seen = (c, i) => { const q = bandsAgainst(c); (q.bands || []).forEach((x, b) => { c.band.inside += x.inside; c.band.deep = Math.max(c.band.deep, x.deep); if (x.inside && c.band.ex.length < 4) c.band.ex.push([i, b, x.inside, x.deep]); });
    c.band.n++; c.band.across += q.across || 0; c.band.last = q; };
  const shoulderZ = (c) => local(D.devAt(c.x, Y, c.z), c.e.model.j.shoulderL).z;
  for (const c of C) { c.band = { inside: 0, deep: -1e9, ex: [], n: 0, across: 0 }; seen(c, 0); c.z0 = shoulderZ(c); c.fits = [fitsOf(c)]; Object.assign(c.e, c.then); }
  for (let i = 1; i <= 15; i++) { step(1); for (const c of C) seen(c, i); }
  step(30);
  for (const c of C) c.fits.push(fitsOf(c));
  for (let r = 0; r < 6; r++) { step(10); for (const c of C) { seen(c, 45 + 10 * (r + 1)); if (r % 2) bodyAgainst(c, c.body); } }
  for (const c of C) { c.fits.push(fitsOf(c)); c.dz = shoulderZ(c) - c.z0; }
  // (and what the bands of everyone else cost while nothing of her changed: her fits in the rounds and since)
  out.fits = [...new Set(A.concat(B, E, HS))].map((c) => [c.h, c.md || 'endure', c.look || 'slim braid', c.em || null, fitsOf(c) - c.fits0]);
  const summ = (c) => ({ h: c.h, md: c.md, look: c.look || 'slim braid', em: c.em || null, inside: c.inside, deep: +c.deep.toFixed(3), n: c.n, body: c.body });
""")
one("""  out.B = B.map(summ); out.E = E.map(summ); out.HS = HS.map(summ);
""", """  out.B = B.map(summ); out.E = E.map(summ); out.HS = HS.map(summ);
  out.C = C.map((c) => Object.assign(summ(c), { band: c.band, fits: c.fits, dz: +c.dz.toFixed(3) }));
""")
one("""  for (const c of ROUNDS) c.body = acc0();
""", """  for (const c of ROUNDS) c.body = acc0();
  for (const c of A.concat(B, E, HS)) c.fits0 = cocoonBands(D.devAt(c.x, Y, c.z)).fits;
""")
one("  cam.position.set(30, Y + 6, 38); cam.lookAt(30, Y + 1, 28); cam.updateMatrixWorld();      // (every cocoon within 42 m: built near)", "  cam.position.set(30, Y + 6, 43); cam.lookAt(30, Y + 1, 33); cam.updateMatrixWorld();      // (every cocoon within 45 m: built near)")
open(p, "w", encoding="utf-8").write(s)
print("ok")
