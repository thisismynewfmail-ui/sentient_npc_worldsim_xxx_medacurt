// resolves the bare 'three' import to a worktree's own copy (WEB = <worktree>/web)
import { registerHooks } from 'node:module';
import { pathToFileURL } from 'node:url';
const WEB = process.env.WEB;
registerHooks({ resolve(s, c, next) { return s === 'three' ? { url: pathToFileURL(WEB + '/lib/three.module.min.js').href, shortCircuit: true, format: 'module' } : next(s, c); },
  load(u, c, next) { return u.startsWith(pathToFileURL(WEB).href) ? next(u, { ...c, format: 'module' }) : next(u, c); } });
