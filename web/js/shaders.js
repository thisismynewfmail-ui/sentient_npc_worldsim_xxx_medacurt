// Shader programs, once made, stay made - and those a fight will want are made while the world is being opened.
//
// three.js lets go of a program as soon as the last material that used it is disposed of. Every flash at a muzzle, every spark, puff
// and drop of blood brings a material of its own and takes it away again half a second later: with nobody else shooting just then the
// program went with it, and the next shot had to have it compiled anew - the whole picture standing still for it, for a tenth of a
// second and more where the browser has to translate it for the graphics driver first (Windows). There are some seventy programs in the
// whole game: they are kept.
import * as THREE from 'three';

// one more user for every program there is, who never lets go of it: called once a frame.  (Not those a material brings all of its own
// source for: three.js knows such a source by a number it forgets with the last of those materials, and would not find the program again.)
export function keepPrograms(renderer) {
  const L = renderer.info && renderer.info.programs;
  if (L) for (let i = 0; i < L.length; i++) { const p = L[i]; if (!p.isKept) { p.isKept = true; if (p.type !== 'ShaderMaterial' && p.type !== 'RawShaderMaterial') p.usedTimes++; } }
}

// Every kind of material the effects, the weapons and the things in people's hands are made of, on something small: compiled now, for
// the lights and the fog of this scene, and let go of - the programs stay.
export function warmPrograms(renderer, scene, camera, more = []) {
  const tex = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); tex.colorSpace = THREE.SRGBColorSpace; tex.needsUpdate = true;
  const box = new THREE.BoxGeometry(0.01, 0.01, 0.01), col = new THREE.BoxGeometry(0.01, 0.01, 0.01), g = new THREE.Group(), own = [];
  col.setAttribute('color', new THREE.BufferAttribute(new Float32Array(col.attributes.position.count * 3).fill(1), 3));
  const mesh = (m, geo = box) => { own.push(m); g.add(new THREE.Mesh(geo, m)); }, B = THREE.MeshBasicMaterial, L = THREE.MeshLambertMaterial, see = { transparent: true, depthWrite: false }, two = { side: THREE.DoubleSide };
  mesh(new B({ color: 1 })); mesh(new B({ color: 1, ...see })); mesh(new B({ color: 1, ...see, blending: THREE.AdditiveBlending })); mesh(new B({ color: 1, ...see, ...two })); mesh(new B({ map: tex, ...see })); mesh(new B({ map: tex, ...see, ...two }));
  mesh(new B({ map: tex, alphaTest: 0.5 })); mesh(new B({ vertexColors: true }), col); mesh(new L({ color: 1 })); mesh(new L({ map: tex })); mesh(new L({ map: tex, emissiveMap: tex, emissive: new THREE.Color(1, 1, 1) }));
  mesh(new L({ map: tex, alphaTest: 0.5 })); mesh(new L({ map: tex, ...see })); mesh(new L({ map: tex, transparent: true, alphaTest: 0.5, ...two })); mesh(new THREE.MeshPhongMaterial({ color: 1, specular: 1, emissive: 1 }));
  for (const o of [{ map: tex }, { color: 1 }]) { const m = new THREE.SpriteMaterial({ ...o, ...see }); own.push(m); g.add(new THREE.Sprite(m)); }
  for (const o of [{ map: tex }, {}]) { const m = new THREE.PointsMaterial({ color: 1, size: 0.1, ...o, ...see }); own.push(m); g.add(new THREE.Points(box, m)); }
  { const m = new THREE.LineBasicMaterial({ color: 1, transparent: true }); own.push(m); g.add(new THREE.Line(box, m)); }
  { const m = new B({ color: 1, ...see }), q = new THREE.InstancedMesh(box, m, 1); q.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(3), 3); own.push(m); g.add(q); }
  for (const m of more) if (m) g.add(new THREE.Mesh(box, m));
  try { renderer.compile(g, camera, scene); keepPrograms(renderer); } catch (e) { console.warn('shaders', e.message); }
  for (const m of own) m.dispose(); box.dispose(); col.dispose(); tex.dispose();
}
