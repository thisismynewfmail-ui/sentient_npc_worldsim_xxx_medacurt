const TX = await import('./js/textures.js');
const PM = await import('./js/hollow/panel_math.js');
const B = await import('./js/hollow/biomech.js');
let t0 = performance.now(); TX.bioLayers({ glyphs: PM.GLYPHS }); const first = performance.now() - t0;
t0 = performance.now(); for (let i = 0; i < 5; i++) TX.bioLayers({ glyphs: PM.GLYPHS }); const avg = (performance.now() - t0) / 5;
// generator build costs (a kind builds several at hub start / when it comes near)
const time = (name, fn, n = 5) => { const t = performance.now(); for (let i = 0; i < n; i++) fn(); return [name, +((performance.now() - t) / n).toFixed(2)]; };
const S = [[0, 0, 0], [0.5, 0.6, 0.2], [1.0, 0.3, -0.4], [1.6, 1.0, 0.1], [2.2, 0.5, 0.6]];
const rows = [time('ribCage', () => B.ribCage({})), time('ribArch', () => B.ribArch(2.2, 2.6, 1.2)), time('vertebralArch', () => B.vertebralArch([[0, 0, 0], [0, 1.2, 0.1], [0, 2.4, 0]])),
  time('cable', () => B.cable(S)), time('coral', () => B.coral({})), time('seatGeo throne', () => B.seatGeo('throne')), time('capsule', () => B.capsule({})), time('plates36', () => B.plates(B.pathArc([0, 0.5, 0], 0.62, 0, 6.283, 36), { closed: true, n: 36 }))];
console.log(JSON.stringify({ bioFirstMs: +first.toFixed(1), bioAvgMs: +avg.toFixed(1), genMs: rows }));
