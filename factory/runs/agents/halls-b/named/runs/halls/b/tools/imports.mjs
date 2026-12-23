// do the modules of a web folder fit together: node imports.mjs <web>
import { registerHooks } from 'node:module';
import { pathToFileURL } from 'node:url';
const web = process.argv[2], base = pathToFileURL(web).href, D = () => new Proxy(function () {}, { get: (t, k) => (k === Symbol.toPrimitive ? () => 0 : k === 'then' ? undefined : D()), apply: () => D(), construct: () => D(), set: () => true });
globalThis.window = globalThis; globalThis.document = { createElement: () => D(), body: D(), head: D(), addEventListener() {}, documentElement: D() }; globalThis.addEventListener = () => {}; globalThis.localStorage = { getItem: () => null, setItem() {} }; globalThis.location = { search: '', host: 'x' };
registerHooks({ resolve(s, c, n) { if (s === 'three') return { url: base + '/lib/three.module.min.js', shortCircuit: true, format: 'module' }; return n(s, c); }, load(u, c, n) { return u.startsWith(base + '/') ? n(u, { ...c, format: 'module' }) : n(u, c); } });
for (const f of ['textures.js', 'world.js', 'hollow/index.js', 'hollow/halls.js', 'hollow/halls_great.js']) { try { await import(base + '/js/' + f); } catch (e) { console.log('NOT FITTING ' + f + ': ' + String(e && e.message).split('\n')[0]); process.exit(1); } }
console.log('modules fit'); process.exit(0);
