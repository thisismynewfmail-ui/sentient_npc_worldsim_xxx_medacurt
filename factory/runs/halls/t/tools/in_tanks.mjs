// how many of a drawn tank's own floor cells the server's walkers reach (its 2 x 2 cells; the flask stands round their common corner)
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const W0 = '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls', J = await import(pathToFileURL(path.join(W0, 'tests/hollow_halls_judge.mjs')).href);
for (const d of process.argv.slice(2)) {
  const D = J.load(d), w = D.keep.walk, out = [];
  for (const t of D.meta.plan.tanks || []) {
    const b = t.box; let n = 0;
    for (let i = 0; i < w.length; i += 4) if (w[i] >= b[0] && w[i] <= b[3] && w[i + 2] >= b[2] && w[i + 2] <= b[5] && w[i + 1] >= b[1] - 1 && w[i + 1] <= b[4]) n++;
    out.push(`${t.id} ${n} of ${(b[3] - b[0] + 1) * (b[5] - b[2] + 1)}`);
  }
  console.log(d.split('/').pop() + ': walked floor cells of the tanks: ' + out.join(', '));
}
