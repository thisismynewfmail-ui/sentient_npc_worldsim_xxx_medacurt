import { strHash, rng } from './util.mjs';
const keys = ['123|h1:orrery:2|grille|0', 'stutter', 'Morauveth-Ulm', '4294967295|h12:shelfward:7|grille|3', ''];
const out = {};
for (const k of keys) { const r = rng(strHash(k)); out[k] = [strHash(k), r(), r(), r(), r()]; }
console.log(JSON.stringify(out));
