const R = process.argv[2];
const fs = await import('node:fs');
const S = await import(R + '/js/hollow/standins.js');
const rows = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const spec = S.standinSpec('dynamo', null);
let worst = 0, bad = 0;
const ex = [];
for (const r of rows) {
  const out = [0, 0, 0, 0];
  spec.seat(r.a, r.f, r.slot, 1.67, out);
  const d = Math.hypot(out[0] - r.body[0], out[1] - r.body[1], out[2] - r.body[2]);
  if (d > worst) worst = d;
  if (d > 0.02) { bad++; if (ex.length < 6) ex.push({ rot: r.rot, f: r.f, slot: r.slot, browser: out.map((v) => +v.toFixed(3)), server: r.body }); }
}
console.log(JSON.stringify({ n: rows.length, bad, worst: +worst.toFixed(3), ex }, null, 1));
