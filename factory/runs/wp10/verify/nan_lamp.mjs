const M = await import('./js/hollow/bmat.js');
const U = M.makeUniforms(), L = U.uLamps.value;
M.stepLamp(U, 0, 'a', 1, 2, 3, NaN);                      // a junk strength once
const after1 = L[0].w;
for (let f = 0; f < 30; f++) M.stepLamp(U, 0, null, 0, 0, 0, 0);   // the slot emptied for a second
const afterNull = L[0].w;
for (let f = 0; f < 30; f++) M.stepLamp(U, 0, 'b', 4, 5, 6, 1);    // another lamp given to the slot
const afterOther = L[0].w;
M.stepLamp(U, 1, 'c', NaN, 2, 0, 1);                       // a junk position (strength fine)
console.log(JSON.stringify({ afterJunk: String(after1), afterEmptied: String(afterNull), afterNewLamp: String(afterOther), junkPosition: [String(L[1].x), L[1].w] }));
