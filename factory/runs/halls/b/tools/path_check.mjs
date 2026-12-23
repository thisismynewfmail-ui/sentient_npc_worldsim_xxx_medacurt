// my wayPath against the ways' own rule (their fixture's lengths)
import fs from 'node:fs';
const { mod } = await import('./lab.mjs'), { wayPath } = await mod('hollow/halls_core.js');
for (const z of ['small', 'medium', 'large']) for (const w of JSON.parse(fs.readFileSync(`/tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/fixture_${z}.json`, 'utf8')).local_ways) { const D = wayPath(w.pts, w.loop, 0.1); const h = (w.hatch || [])[0]; let e = ''; if (h) { let i = D.S.findIndex((s) => s >= h.s * D.len / w.len); e = 'hatch off by ' + Math.hypot(D.P[i][0] - h.p[0], D.P[i][1] - h.p[1], D.P[i][2] - h.p[2]).toFixed(2); } console.log(z, w.id, w.len.toFixed(2), D.len.toFixed(2), e); }
