import { pathToFileURL } from 'node:url';
const B = await import(pathToFileURL(`${process.argv[2]}/js/hollow/biomech.js`).href);
try { B.conduit([[0, 0, 0], [0, 0, 0]], 0.08); console.log('ok'); } catch (e) { console.log(e.stack.split('\n').slice(0, 8).join('\n')); }
try { B.webbing([[0, 0, 0]], [[0, 1, 0]]); console.log('ok'); } catch (e) { console.log(e.stack.split('\n').slice(0, 5).join('\n')); }
