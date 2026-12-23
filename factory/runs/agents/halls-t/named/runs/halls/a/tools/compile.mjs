// compile.mjs: every program the change touches, compiled on Mesa (a few seconds, no world): node --import ./gl/three_hook.mjs compile.mjs   (WEB = the web folder)
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { makeCanvas } from './gl/webgl2.mjs';
import { polyfill } from './client.mjs';
polyfill(64, 64);
globalThis.self = { postMessage() {} };
const web = process.env.WEB, mod = (p) => import(pathToFileURL(path.join(web, 'js', p)).href);
const THREE = await import('three');
const { canvas, gl } = await makeCanvas(64, 64, {});
const r = new THREE.WebGLRenderer({ canvas, context: gl, antialias: false });
r.debug.onShaderError = (g, prog, vs, fs) => { for (const [n, s] of [['VERTEX', vs], ['FRAGMENT', fs]]) { const log = g.getShaderInfoLog(s); if (log && log.trim()) { console.log(n, log.slice(0, 1500)); const src = g.getShaderSource(s) || ''; const m = [...log.matchAll(/0:(\d+)/g)].slice(0, 5).map((x) => +x[1]); src.split('\n').forEach((l, i) => { if (m.some((k) => Math.abs(k - i - 1) < 2)) console.log(i + 1, l); }); } } console.log('link', g.getProgramInfoLog(prog)); };
const W = await mod('world.js'), B = await mod('hollow/bmat.js');
const arr = new THREE.DataArrayTexture(new Uint8Array(4 * 4 * 4 * 2), 4, 4, 2); arr.needsUpdate = true;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(60, 1, 0.1, 10);
const mats = W.makeChunkMaterials(arr), g = new THREE.BufferGeometry();
const at = (n, k, T = Float32Array, norm = false) => g.setAttribute(n, new THREE.BufferAttribute(new T(3 * k), k, norm));
at('position', 3); at('aNor', 4, Int8Array); at('aUv', 2); at('aLayer', 1); at('aTint', 4); at('aLight', 4); at('normal', 3); at('uv', 2); at('aT', 1); at('aR', 1); at('color', 3);
for (const k of ['opaque', 'cutout', 'blend']) { const m = new THREE.Mesh(g, mats[k]); m.frustumCulled = false; scene.add(m); }
const U = B.makeUniforms(), M = B.makeMaterials(U, {});
for (const k in M) if (M[k] && M[k].isMaterial) { const m = new THREE.Mesh(g, M[k]); m.frustumCulled = false; scene.add(m); }
r.compile(scene, cam);
let bad = 0;
for (const p of r.info.programs) { const ok = gl.getProgramParameter(p.program, gl.LINK_STATUS); if (!ok) { bad++; console.log('NOT LINKED', p.name, gl.getProgramInfoLog(p.program)); } }
r.render(scene, cam);
console.log('programs', r.info.programs.length, 'not linked', bad, 'gl error', gl.getError());
process.exit(0);
