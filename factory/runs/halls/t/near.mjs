import fs from 'node:fs';
const J = await import(process.argv[2]);
const web = process.argv[3], dir = process.argv[4], rep = JSON.parse(fs.readFileSync(process.argv[5], 'utf8'));
const S = J.stage(web);
try {
  const M = { DEV: await import(S.url + '/js/hollow/devices.js') };
  const meta = JSON.parse(fs.readFileSync(dir + '/meta.json')), keep = fs.existsSync(dir + '/keep.json') ? JSON.parse(fs.readFileSync(dir + '/keep.json')) : { devices: [] };
  for (const s of rep.shots) {
    const p = s.pos, L = [];
    for (const d of meta.devices) { const m = M.DEV.kindMeta(d.kind); if (!m) continue; const a = -(d.f & 3) * Math.PI / 2, c = Math.round(Math.cos(a)), q = Math.round(Math.sin(a));
      let best = 1e9; for (const b of m.pick) { const xs = [b[0] * c + b[2] * q, b[3] * c + b[5] * q], zs = [-b[0] * q + b[2] * c, -b[3] * q + b[5] * c], X = d.a[0] + 0.5, Y = d.a[1], Z = d.a[2] + 0.5; const B = [X + Math.min(...xs), Y + b[1], Z + Math.min(...zs), X + Math.max(...xs), Y + b[4], Z + Math.max(...zs)];
        best = Math.min(best, Math.hypot(Math.max(B[0] - p[0], 0, p[0] - B[3]), Math.max(B[1] - p[1], 0, p[1] - B[4]), Math.max(B[2] - p[2], 0, p[2] - B[5]))); }
      const k = keep.devices.find((x) => x.a.join() === d.a.join()), f = k && k.fp, fd = f ? Math.hypot(Math.max(f[0] - p[0], 0, p[0] - f[3] - 1), Math.max(f[1] - p[1], 0, p[1] - f[4] - 1), Math.max(f[2] - p[2], 0, p[2] - f[5] - 1)) : null;
      if (best < 0.8 || (fd !== null && fd < 0.3)) L.push(`${d.kind} pick ${best.toFixed(2)} fp ${fd === null ? '-' : fd.toFixed(2)}`); }
    if (L.length) console.log(s.name, L.join('; '));
  }
} finally { S.done(); }
