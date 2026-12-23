// cost.mjs: what a shader change costs: each program's fragment shader of a web folder compiled to SPIR-V (glslang) and its arithmetic, texture reads and branches counted
//   WEB=<web folder> node --import ./gl/three_hook.mjs cost.mjs   (static counts of the whole shader: a branch not taken costs nothing)
import path from 'node:path';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import { polyfill } from './client.mjs';
polyfill(64, 64); globalThis.self = { postMessage() {} };
const req = createRequire('/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-a/npm/x.js');
const glslang = req('@webgpu/glslang')();        // (never awaited: its module is a thenable of itself)
const mod = (p) => import(pathToFileURL(path.join(process.env.WEB, 'js', p)).href), THREE = await import('three');
const W = await mod('world.js'), B = await mod('hollow/bmat.js');
const ARITH = new Set([109, 110, 111, 112, 124, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 178, 179, 180, 181, 182, 183, 184, 186, 188, 190, 194, 195, 196, 197, 198, 199, 200, 12, 207, 208, 209, 215]);
const TEX = new Set([87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98]);
export function count(src, defs = {}) {
  const pre = '#version 310 es\nprecision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DArray;precision highp sampler3D;\nuniform mat4 viewMatrix;\nuniform vec3 cameraPosition;\n' + Object.entries(defs).map(([k, v]) => `#define ${k} ${v}`).join('\n') + '\n';
  let s = pre + src.replace(/#version.*\n/, '').replace(/precision highp \w+;/g, '');
  let loc = 0, bind = 0;
  s = s.replace(/^(\s*)(flat\s+)?in\s+((?:highp\s+)?\w+)\s+([^;]+);/gm, (m, a, f, t, names) => names.split(',').map((n) => `${a}layout(location=${loc++}) ${f || ''}in ${t} ${n.trim()};`).join('\n')).replace(/^\s*out\s+vec4\s+(\w+);/gm, 'layout(location=0) out vec4 $1;');
  // plain uniforms go into one block, samplers get bindings
  const ub = [];
  s = s.replace(/^\s*uniform\s+((?:highp|mediump|lowp)\s+)?(\w+)\s+([^;]+);/gm, (m, p, t, n) => (/sampler/.test(t) ? n.split(',').map((q) => `layout(binding=${++bind}) uniform highp ${t} ${q.trim()};`).join('\n') : (ub.push(`${t} ${n};`), '')));
  const at = s.indexOf('\n', s.indexOf('#version')) + 1, cut = s.indexOf('precision highp sampler3D;\n') + 'precision highp sampler3D;\n'.length;
  s = s.slice(0, cut) + (cut ? `layout(std140, binding=0) uniform UB { ${ub.join(' ')} };\n` : '') + s.slice(cut);
  const spv = glslang.compileGLSL(s, 'fragment', false), w = spv, r = { arith: 0, tex: 0, branch: 0 };
  for (let i = 5; i < w.length;) { const op = w[i] & 0xffff, n = w[i] >>> 16; if (ARITH.has(op)) r.arith++; if (TEX.has(op)) r.tex++; if (op === 250) r.branch++; i += n || 1; }
  return r;
}
const arr = new THREE.DataArrayTexture(new Uint8Array(16), 2, 2, 1), wm = W.makeChunkMaterials(arr).opaque;
console.log('blocks', JSON.stringify(count(wm.fragmentShader)));
const M = B.makeMaterials(B.makeUniforms(), {});
for (const k of ['chitin', 'glassF', 'membF', 'resinF', 'cryst', 'tread', 'fluid', 'crowd', 'glow']) { const m = M[k]; if (!m) continue; try { console.log(k, JSON.stringify(count(m.fragmentShader, m.defines))); } catch (e) { console.log(k, String(e.message || e).slice(0, 200)); } }
process.exit(0);
