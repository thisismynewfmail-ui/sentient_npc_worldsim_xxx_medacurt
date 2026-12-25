import { registerHooks } from 'node:module';
import fs from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
export const ROOT = process.env.WT || '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways4', JS = pathToFileURL(ROOT + '/web/js/hollow/').href;
const three = pathToFileURL(ROOT + '/web/lib/three.module.min.js').href;
registerHooks({ resolve(s, c, n) { return s === 'three' ? { url: three, shortCircuit: true, format: 'module' } : n(s, c); },
  load(u, c, n) { return u.startsWith('file:') && u.endsWith('.js') ? { format: 'module', shortCircuit: true, source: fs.readFileSync(fileURLToPath(u), 'utf8') } : n(u, c); } });
