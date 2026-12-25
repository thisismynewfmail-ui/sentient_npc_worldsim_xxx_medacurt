// The cloud field shared by the cloud boxes (clouds.js) and the cloud shadows on the ground (world.js): value noise
// over a grid of cells that drifts with the wind.  A cell holds cloud where its density is above zero; how far
// above sets how thick the cloud is.  Both shaders include CLOUD_GLSL and get the same uniforms (cloudUniforms()).
import * as THREE from 'three';

export function cloudUniforms() {
  return {
    uCloudOff: { value: new THREE.Vector2(0, 0) },    // drift of the field (blocks)
    uCloudCell: { value: 10 },                         // cell size (blocks)
    uCloudCover: { value: 0.4 },                       // 0 clear .. 1 a continuous deck
    uCloudScale: { value: 5.0 },                       // size of the cloud masses (cells)
    uCloudEvo: { value: 0 },                           // slow change of shape
    uCloudBase: { value: 150 },                        // cloud base height (blocks)
    uCloudShadow: { value: 0 },                        // how dark their shadows are on the ground (0: none)
    uCloudMap: { value: null },                        // the field, worked out once a picture for all the cells round about (CloudMap)
    uCloudWin: { value: new THREE.Vector4(0, 0, 0, 0) },   // ... the cell in the middle of it, and 1 if there is one
  };
}

export const CLOUD_GLSL = /* glsl */`
uniform vec2 uCloudOff;
uniform float uCloudCell;
uniform float uCloudCover;
uniform float uCloudScale;
uniform float uCloudEvo;
uniform float uCloudBase;
uniform float uCloudShadow;
uniform highp sampler2D uCloudMap;
uniform vec4 uCloudWin;
float cHash(vec2 p) {
  uint h = uint(int(p.x)) * 374761393u + uint(int(p.y)) * 668265263u;
  h = (h ^ (h >> 13u)) * 1274126177u;
  h ^= h >> 16u;
  return float(h & 0xffffffu) / 16777216.0;
}
float cNoise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(mix(cHash(i), cHash(i + vec2(1.0, 0.0)), u.x), mix(cHash(i + vec2(0.0, 1.0)), cHash(i + vec2(1.0, 1.0)), u.x), u.y);
}
// density of the cloud cell at integer cell coordinates c (in the drifting frame); above zero there is cloud
// (cloudCell: the field itself; as a rule it is looked up - the same number, worked out once for everybody)
float cloudCell(vec2 c) {
  vec2 p = c / uCloudScale;
  return cNoise(p + vec2(uCloudEvo, 0.0)) * 0.64 + cNoise(p * 2.3 + vec2(31.7, -uCloudEvo * 1.3)) * 0.27 + cHash(c + 911.0) * 0.09;
}
float cloudDensity(vec2 c) {
  vec2 d = abs(c - uCloudWin.xy);
  float n;
  if (uCloudWin.z > 0.5 && max(d.x, d.y) < 254.5) n = texelFetch(uCloudMap, ivec2(c) & 511, 0).r;
  else n = cloudCell(c);
  return n - (1.0 - uCloudCover);
}
// cloud over a world position, smooth between cells (for shadows)
float cloudAt(vec2 xz) {
  vec2 q = (xz - uCloudOff) / uCloudCell - 0.5;
  vec2 i = floor(q), f = fract(q);
  f = f * f * (3.0 - 2.0 * f);
  vec2 d = abs(i - uCloudWin.xy);
  vec4 n;
  if (uCloudWin.z > 0.5 && max(d.x, d.y) < 254.5) {
    ivec2 k = ivec2(i);
    n = vec4(texelFetch(uCloudMap, k & 511, 0).r, texelFetch(uCloudMap, (k + ivec2(1, 0)) & 511, 0).r, texelFetch(uCloudMap, (k + ivec2(0, 1)) & 511, 0).r, texelFetch(uCloudMap, (k + ivec2(1, 1)) & 511, 0).r);
  } else n = vec4(cloudCell(i), cloudCell(i + vec2(1.0, 0.0)), cloudCell(i + vec2(0.0, 1.0)), cloudCell(i + vec2(1.0, 1.0)));
  n -= 1.0 - uCloudCover;
  return mix(mix(n.x, n.y, f.x), mix(n.z, n.w, f.x), f.y);
}
// how much sun reaches a point under the clouds (1 = all), looking up along the sun to the cloud base
float cloudLit(vec3 wp, vec3 sunDir) {
  if (uCloudShadow <= 0.0 || sunDir.y <= 0.02) return 1.0;
  vec2 p = wp.xz + sunDir.xz / max(sunDir.y, 0.2) * max(0.0, uCloudBase - wp.y);
  return 1.0 - uCloudShadow * smoothstep(-0.02, 0.16, cloudAt(p));
}
`;

// Every corner of every block drawn, and of every box a far-off town is made of, asks how much sun comes through the clouds above it: millions of
// them a picture, and each worked the field out for itself, four cells of it with nine hashes each - on a small graphics card that was more than
// all the rest of the picture.  But they all ask about the same few thousand cells.  So the field is drawn once a picture into a map of
// 512 x 512 of them, by the very same code, a texel a cell (at its number modulo 512, so the map stays where it is as one walks); who asks looks
// it up.  Beyond the map, and where a card cannot draw such a map, it is worked out as before.
const SIZE = 512;
export class CloudMap {
  // u: the field's uniforms, shared with whoever is under the clouds (world.js, far/, clouds.js)
  constructor(renderer, u) {
    this.r = renderer; this.u = u; this.on = !!(renderer && renderer.extensions && renderer.extensions.has('EXT_color_buffer_float') && renderer.capabilities.maxVertexTextures > 0); if (!this.on) return;
    this.target = new THREE.WebGLRenderTarget(SIZE, SIZE, { format: THREE.RedFormat, type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false, stencilBuffer: false, generateMipmaps: false });
    this.mid = { value: new THREE.Vector2() };
    this.mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, blending: THREE.NoBlending, uniforms: { ...cloudUniforms(), uCloudScale: u.uCloudScale, uCloudEvo: u.uCloudEvo, uMid: this.mid },
      vertexShader: 'in vec3 position; void main() { gl_Position = vec4(position.xy, 0.0, 1.0); }',
      fragmentShader: `precision highp float;\nprecision highp int;\n${CLOUD_GLSL}\nuniform vec2 uMid;\nout vec4 cell;\nvoid main() { cell = vec4(cloudCell(uMid + mod(floor(gl_FragCoord.xy) - uMid + 256.0, 512.0) - 256.0), 0.0, 0.0, 1.0); }` });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); const m = new THREE.Mesh(g, this.mat); m.frustumCulled = false; this.scene = new THREE.Scene(); this.scene.add(m); this.cam = new THREE.Camera();
  }
  // once a picture, when the field is what it will be in it.  at: the eye; sun: which way the sun is; wanted: does anybody ask?
  update(at, sun, wanted = true) {
    const u = this.u, w = u.uCloudWin.value; if (!this.on || !wanted) { w.z = 0; return; }
    // (in the middle is what lies over the eye, looked at along the sun: a low one reaches far across)
    const up = Math.max(0, u.uCloudBase.value - at.y) / Math.max(sun.y, 0.2), k = u.uCloudCell.value, o = u.uCloudOff.value, R = this.r, was = R.getRenderTarget();
    this.mid.value.set(Math.floor((at.x + sun.x * up - o.x) / k), Math.floor((at.z + sun.z * up - o.y) / k));
    R.setRenderTarget(this.target); R.render(this.scene, this.cam); R.setRenderTarget(was); u.uCloudMap.value = this.target.texture; w.set(this.mid.value.x, this.mid.value.y, 1, 0);
  }
  dispose() { this.u.uCloudWin.value.z = 0; this.u.uCloudMap.value = null; if (this.on) { this.target.dispose(); this.mat.dispose(); this.on = false; } }
}
