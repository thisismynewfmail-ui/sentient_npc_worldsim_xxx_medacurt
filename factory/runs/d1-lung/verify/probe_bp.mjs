const GEO = JSON.parse(fs.readFileSync(new URL(ROOTURL + '/geom.json'), 'utf8')), KJ = kindDef('lung');
out.bp = G(() => {
  const g = makeGame(), D = new DeviceVisuals(g, null), cam = g.camera, p = place(g, 8, 8), r = {};
  for (const c of g.world.chunks.values()) D.onChunk(c);
  const d = D.devAt(...p); look(cam, d.mid, [2.5, 0.8, 3]); steps(D, cam, 60);
  const st = KJ.demo.st;
  const see = (S, pw = 1) => { d.st = S; d.pw = pw; steps(D, cam, 600); let lo = 9, hi = -9, n = 0, prev = 0, up = false; steps(D, cam, 3600, () => { const b = d.hx[1].bp; lo = Math.min(lo, b); hi = Math.max(hi, b); if (b > 0.5 && prev <= 0.5) n++; prev = b; }); return { bp: [+lo.toFixed(3), +hi.toFixed(3)], breathsPerMin: n }; };
  r.per10 = see({ ...st }); r.eased = see({ ...st, ease: 1 }); r.still = see({ ...st, still: 1 }); r.off = see({ ...st, on: false }); r.unmasked = see({ ...st, mask: 0 }); r.pw0 = see(st, 0); r.rh = see({ ...st, rh: .3 });
  return r; });
console.log(JSON.stringify(out.bp));
