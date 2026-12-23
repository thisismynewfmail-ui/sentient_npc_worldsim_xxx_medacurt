import { THREE, D, dev } from './_device.mjs';
const g = { sc: [[10.5, .03, .5, -3.1416], [8.5, .03, 3.964, 2.0944], [4.5, .03, 3.964, 1.0472], [2.5, .03, .5, 0], [4.5, .03, -2.964, -1.0472], [8.5, .03, -2.964, -2.0944]], ax: [7, 7, 0] };
const base = [dev.pos[0] + .5, dev.pos[1], dev.pos[2] + .5];
console.log('K.origin', JSON.stringify(dev.K.origin), 'K.at', JSON.stringify(dev.K.at));
for (const f of [0, 1, 2, 3]) { dev.f = f; dev.fSet = true; dev.g = g; D._place(dev); console.log('f', f, 'model centre from anchor', (dev.ox - base[0]).toFixed(2), (dev.oy - base[1]).toFixed(2), (dev.oz - base[2]).toFixed(2), ' body centre (server) 6.5 0 0.5'); }
