// A WebGL2 context for Node over the system's OpenGL ES 3 (bridge.node), enough for three.js r170 and the game's materials.
// The canvas is a framebuffer of our own (colour + depth, optionally multisampled): bindFramebuffer(null) binds it.
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import CONST from './consts.mjs';
const require = createRequire(import.meta.url);
const B = require('./bridge.node');

async function display() {
  const p = spawn('Xvfb', ['-displayfd', '3', '-screen', '0', '64x64x24', '-nolisten', 'tcp', '+extension', 'GLX'], { stdio: ['ignore', 'ignore', 'ignore', 'pipe'] });
  process.on('exit', () => { try { p.kill('SIGTERM'); } catch (e) { /* gone */ } });
  const n = await new Promise((ok, no) => {
    let s = '';
    p.stdio[3].on('data', (d) => { s += d; if (s.includes('\n')) ok(s.trim()); });
    p.on('exit', () => no(new Error('Xvfb ended')));
  });
  p.unref(); p.stdio[3].unref && p.stdio[3].unref();
  return ':' + n;
}

const FN = new Map();
function pid(name) { let i = FN.get(name); if (i === undefined) { i = B.proc('gl' + name[0].toUpperCase() + name.slice(1)); if (i < 0) throw new Error('no gl function ' + name); FN.set(name, i); } return i; }
const id = (o) => (o ? o.id : 0);

export class GL2 {
  constructor(canvas, opts = {}) {
    this.canvas = canvas; this.drawingBufferWidth = canvas.width; this.drawingBufferHeight = canvas.height;
    this.drawingBufferColorSpace = 'srgb'; this.unpackColorSpace = 'srgb';
    this.samples = opts.samples || 0;
    this._i = new Int32Array(8); this._f = new Float32Array(8); this._b = new Uint8Array(65536);
    this._flipY = false; this._premul = false; this._vao = null; this._stats = { draws: 0, tris: 0, programs: 0 };
    this._screen(canvas.width, canvas.height);
  }
  _screen(w, h) {
    const c = (n, ...a) => B.call(pid(n), 0, ...a);
    if (this._fb) { this._i[0] = this._fb; c('deleteFramebuffers', 1, this._i); this._i[0] = this._cr; this._i[1] = this._dr; c('deleteRenderbuffers', 2, this._i); if (this._rf) { this._i[0] = this._rf; c('deleteFramebuffers', 1, this._i); this._i[0] = this._rr; c('deleteRenderbuffers', 1, this._i); } }
    this.w = w; this.h = h; this.drawingBufferWidth = w; this.drawingBufferHeight = h;
    const mk = (n) => { c(n, 1, this._i); return this._i[0]; };
    this._fb = mk('genFramebuffers'); this._cr = mk('genRenderbuffers'); this._dr = mk('genRenderbuffers');
    const st = (f) => (this.samples ? c('renderbufferStorageMultisample', 0x8D41, this.samples, f, w, h) : c('renderbufferStorage', 0x8D41, f, w, h));
    c('bindRenderbuffer', 0x8D41, this._cr); st(0x8058);
    c('bindRenderbuffer', 0x8D41, this._dr); st(0x81A6);
    c('bindFramebuffer', 0x8D40, this._fb);
    c('framebufferRenderbuffer', 0x8D40, 0x8CE0, 0x8D41, this._cr); c('framebufferRenderbuffer', 0x8D40, 0x8D00, 0x8D41, this._dr);
    if (this.samples) {
      this._rf = mk('genFramebuffers'); this._rr = mk('genRenderbuffers');
      c('bindRenderbuffer', 0x8D41, this._rr); c('renderbufferStorage', 0x8D41, 0x8058, w, h);
      c('bindFramebuffer', 0x8D40, this._rf); c('framebufferRenderbuffer', 0x8D40, 0x8CE0, 0x8D41, this._rr); c('bindFramebuffer', 0x8D40, this._fb);
    }
    const s = c('checkFramebufferStatus', 0x8D40); if (s !== 0x8CD5) throw new Error('screen framebuffer ' + s.toString(16));
    c('viewport', 0, 0, w, h);
  }
  resize(w, h) { this._screen(w, h); }
  // the picture, top row first
  grab() {
    const c = (n, ...a) => B.call(pid(n), 0, ...a), w = this.w, h = this.h, out = new Uint8Array(w * h * 4), tmp = new Uint8Array(w * h * 4);
    let fb = this._fb;
    if (this.samples) {
      c('bindFramebuffer', 0x8CA8, this._fb); c('bindFramebuffer', 0x8CA9, this._rf); c('disable', 0x0C11);
      c('blitFramebuffer', 0, 0, w, h, 0, 0, w, h, 0x4000, 0x2600); fb = this._rf;
    }
    c('bindFramebuffer', 0x8D40, fb); c('pixelStorei', 0x0D05, 1); c('readPixels', 0, 0, w, h, 0x1908, 0x1401, tmp); c('bindFramebuffer', 0x8D40, this._fb);
    for (let y = 0; y < h; y++) out.set(tmp.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4);
    return out;
  }
  // ---- objects
  isContextLost() { return false; }
  getContextAttributes() { return { alpha: true, antialias: false, depth: true, stencil: false, premultipliedAlpha: true, powerPreference: 'default', failIfMajorPerformanceCaveat: false, preserveDrawingBuffer: false }; }
  getSupportedExtensions() { return ['EXT_texture_filter_anisotropic', 'OES_texture_float_linear', 'EXT_color_buffer_float']; }
  getExtension(n) {
    if (n === 'EXT_texture_filter_anisotropic') return { TEXTURE_MAX_ANISOTROPY_EXT: 0x84FE, MAX_TEXTURE_MAX_ANISOTROPY_EXT: 0x84FF };
    if (n === 'OES_texture_float_linear' || n === 'EXT_color_buffer_float' || n === 'OES_texture_half_float_linear') return {};
    return null;
  }
  getParameter(p) {
    if (p === 0x1F02) return 'WebGL 2.0 (OpenGL ES 3.0 llvmpipe)'; if (p === 0x8B8C) return 'WebGL GLSL ES 3.00';
    if (p === 0x1F00 || p === 0x1F01 || p === 0x9245 || p === 0x9246) return 'llvmpipe';
    if (p === 0x84FF) { B.call(pid('getFloatv'), 0, p, this._f); return this._f[0]; }
    if (p === 0x0C10 || p === 0x0BA2) { B.call(pid('getIntegerv'), 0, p, this._i); return new Int32Array(this._i.subarray(0, 4)); }
    B.call(pid('getIntegerv'), 0, p, this._i); return this._i[0];
  }
  getShaderPrecisionFormat() { return { precision: 23, rangeMin: 127, rangeMax: 127 }; }
  createShader(t) { return { id: B.call(pid('createShader'), 0, t), type: t }; }
  shaderSource(s, src) { s.src = src; B.source(pid('shaderSource'), s.id, src); }
  getShaderSource(s) { return s.src; }
  getShaderParameter(s, p) { B.call(pid('getShaderiv'), 0, s.id, p, this._i); return p === 0x8B81 ? !!this._i[0] : this._i[0]; }
  _log(fn, o) { const L = new Int32Array(1); B.call(pid(fn), 0, o.id, 65535, L, this._b); return Buffer.from(this._b.buffer, 0, L[0]).toString('utf8'); }
  getShaderInfoLog(s) { return this._log('getShaderInfoLog', s); }
  getProgramInfoLog(s) { return this._log('getProgramInfoLog', s); }
  createProgram() { this._stats.programs++; return { id: B.call(pid('createProgram'), 0) }; }
  getProgramParameter(p, q) { B.call(pid('getProgramiv'), 0, p.id, q, this._i); return q === 0x8B82 || q === 0x8B83 ? !!this._i[0] : this._i[0]; }
  _active(fn, p, i) { const L = new Int32Array(1), S = new Int32Array(1), Y = new Int32Array(1); B.call(pid(fn), 0, p.id, i, 512, L, S, Y, this._b); return { name: Buffer.from(this._b.buffer, 0, L[0]).toString('utf8'), size: S[0], type: Y[0] >>> 0 }; }
  getActiveUniform(p, i) { return this._active('getActiveUniform', p, i); }
  getActiveAttrib(p, i) { return this._active('getActiveAttrib', p, i); }
  _cs(n) { return Buffer.from(n + '\0', 'utf8'); }
  getUniformLocation(p, n) { const l = B.call(pid('getUniformLocation'), 0, p.id, this._cs(n)); return l < 0 ? null : { id: l }; }
  getAttribLocation(p, n) { return B.call(pid('getAttribLocation'), 0, p.id, this._cs(n)); }
  bindAttribLocation(p, i, n) { B.call(pid('bindAttribLocation'), 0, p.id, i, this._cs(n)); }
  getError() { return B.call(pid('getError'), 0); }
  bindFramebuffer(t, f) { B.call(pid('bindFramebuffer'), 0, t, f ? f.id : this._fb); }
  drawBuffers(a) { const m = Uint32Array.from(a.map((x) => (x === 0x0405 ? 0x8CE0 : x))); B.call(pid('drawBuffers'), 0, m.length, m); }
  readBuffer(b) { B.call(pid('readBuffer'), 0, b === 0x0405 ? 0x8CE0 : b); }
  bufferData(t, d, u, off, len) {
    if (typeof d === 'number') return void B.call(pid('bufferData'), 0, t, d, null, u);
    const v = ArrayBuffer.isView(d) ? d : new Uint8Array(d), s = off ? v.subarray(off, len ? off + len : undefined) : v;
    B.call(pid('bufferData'), 0, t, s.byteLength, s, u);
  }
  bufferSubData(t, dst, d, off, len) {
    const v = ArrayBuffer.isView(d) ? d : new Uint8Array(d), s = off !== undefined ? v.subarray(off, len ? off + len : undefined) : v;
    B.call(pid('bufferSubData'), 0, t, dst, s.byteLength, s);
  }
  pixelStorei(p, v) {
    if (p === 0x9240) { this._flipY = !!v; return; } if (p === 0x9241) { this._premul = !!v; return; } if (p === 0x9243) return;
    B.call(pid('pixelStorei'), 0, p, v);
  }
  _px(d) { if (d && d.data && d.width) return new Uint8Array(d.data.buffer || d.data); if (d && d._pixels) return d._pixels(); return ArrayBuffer.isView(d) ? d : null; }
  texImage2D(t, l, f, a, b, c, d, e, g) {
    if (arguments.length <= 6) { const src = c, p = this._px(src), w = src.width, h = src.height; B.call(pid('pixelStorei'), 0, 0x0CF5, 1); return void B.call(pid('texImage2D'), 0, t, l, f, w, h, 0, a, b, this._flip(p, w, h)); }
    B.call(pid('texImage2D'), 0, t, l, f, a, b, c, d, e, this._px(g));
  }
  _flip(p, w, h) { if (!this._flipY || !p) return p; const o = new Uint8Array(p.length), s = p.length / h; for (let y = 0; y < h; y++) o.set(p.subarray(y * s, (y + 1) * s), (h - 1 - y) * s); return o; }
  texSubImage2D(t, l, x, y, a, b, c, d, e) {
    if (arguments.length <= 7) { const src = c, p = this._px(src), w = src.width, h = src.height; B.call(pid('pixelStorei'), 0, 0x0CF5, 1); return void B.call(pid('texSubImage2D'), 0, t, l, x, y, w, h, a, b, this._flip(p, w, h)); }
    B.call(pid('texSubImage2D'), 0, t, l, x, y, a, b, c, d, this._px(e));
  }
  texImage3D(t, l, f, w, h, d, bo, fm, ty, p) { B.call(pid('texImage3D'), 0, t, l, f, w, h, d, bo, fm, ty, this._px(p)); }
  texSubImage3D(t, l, x, y, z, w, h, d, fm, ty, p) { B.call(pid('texSubImage3D'), 0, t, l, x, y, z, w, h, d, fm, ty, this._px(p)); }
  readPixels(x, y, w, h, f, t, d) { B.call(pid('readPixels'), 0, x, y, w, h, f, t, d); }
  vertexAttribPointer(i, s, t, n, st, off) { B.call(pid('vertexAttribPointer'), 0, i, s, t, n ? 1 : 0, st, off); }
  vertexAttribIPointer(i, s, t, st, off) { B.call(pid('vertexAttribIPointer'), 0, i, s, t, st, off); }
  drawElements(m, n, t, o) { this._stats.draws++; this._stats.tris += n / 3; B.call(pid('drawElements'), 0, m, n, t, o); }
  drawElementsInstanced(m, n, t, o, k) { this._stats.draws++; this._stats.tris += n / 3 * k; B.call(pid('drawElementsInstanced'), 0, m, n, t, o, k); }
  drawArrays(m, f, n) { this._stats.draws++; this._stats.tris += n / 3; B.call(pid('drawArrays'), 0, m, f, n); }
  drawArraysInstanced(m, f, n, k) { this._stats.draws++; this._stats.tris += n / 3 * k; B.call(pid('drawArraysInstanced'), 0, m, f, n, k); }
  invalidateFramebuffer() { /* nothing */ }
  clearBufferfv(b, i, v) { B.call(pid('clearBufferfv'), 0, b, i, Float32Array.from(v)); }
  clearBufferiv(b, i, v) { B.call(pid('clearBufferiv'), 0, b, i, Int32Array.from(v)); }
  clearBufferuiv(b, i, v) { B.call(pid('clearBufferuiv'), 0, b, i, Uint32Array.from(v)); }
  finish() { B.call(pid('finish'), 0); }
}
Object.assign(GL2.prototype, CONST, { TEXTURE_MAX_ANISOTROPY_EXT: 0x84FE, MAX_TEXTURE_MAX_ANISOTROPY_EXT: 0x84FF });
const P = GL2.prototype;
// objects
for (const [n, g, k] of [['Buffer', 'genBuffers', 'deleteBuffers'], ['Texture', 'genTextures', 'deleteTextures'], ['Framebuffer', 'genFramebuffers', 'deleteFramebuffers'],
  ['Renderbuffer', 'genRenderbuffers', 'deleteRenderbuffers'], ['VertexArray', 'genVertexArrays', 'deleteVertexArrays'], ['Sampler', 'genSamplers', 'deleteSamplers'], ['Query', 'genQueries', 'deleteQueries']]) {
  P['create' + n] = function () { B.call(pid(g), 0, 1, this._i); return { id: this._i[0], kind: n }; };
  P['delete' + n] = function (o) { if (!o) return; this._i[0] = o.id; B.call(pid(k), 0, 1, this._i); };
}
for (const n of ['deleteShader', 'deleteProgram', 'compileShader', 'linkProgram', 'useProgram', 'validateProgram', 'bindVertexArray']) P[n] = function (o) { B.call(pid(n), 0, id(o)); };
for (const n of ['attachShader', 'detachShader']) P[n] = function (p, s) { B.call(pid(n), 0, id(p), id(s)); };
for (const n of ['bindBuffer', 'bindTexture', 'bindRenderbuffer']) P[n] = function (t, o) { B.call(pid(n), 0, t, id(o)); };
P.bindBufferBase = function (t, i, o) { B.call(pid('bindBufferBase'), 0, t, i, id(o)); };
P.framebufferTexture2D = function (t, a, x, o, l) { B.call(pid('framebufferTexture2D'), 0, t, a, x, id(o), l); };
P.framebufferTextureLayer = function (t, a, o, l, z) { B.call(pid('framebufferTextureLayer'), 0, t, a, id(o), l, z); };
P.framebufferRenderbuffer = function (t, a, x, o) { B.call(pid('framebufferRenderbuffer'), 0, t, a, x, id(o)); };
// plain integer functions
for (const n of ['activeTexture', 'blendEquation', 'blendEquationSeparate', 'blendFunc', 'blendFuncSeparate', 'blitFramebuffer', 'checkFramebufferStatus', 'clear', 'clearStencil', 'colorMask', 'cullFace', 'depthFunc',
  'depthMask', 'disable', 'disableVertexAttribArray', 'enable', 'enableVertexAttribArray', 'frontFace', 'generateMipmap', 'hint', 'renderbufferStorage', 'renderbufferStorageMultisample', 'scissor', 'stencilFunc',
  'stencilMask', 'stencilOp', 'texParameteri', 'texStorage2D', 'texStorage3D', 'copyTexSubImage2D', 'copyTexSubImage3D', 'vertexAttribDivisor', 'viewport', 'flush']) P[n] = function (...a) { return B.call(pid(n), 0, ...a.map((x) => (x === true ? 1 : x === false ? 0 : x))); };
P.clearColor = function (r, g, b, a) { B.call(pid('clearColor'), 15, r, g, b, a); };
P.blendColor = function (r, g, b, a) { B.call(pid('blendColor'), 15, r, g, b, a); };
P.clearDepth = function (d) { B.call(pid('clearDepthf'), 1, d); };
P.lineWidth = function (d) { B.call(pid('lineWidth'), 1, d); };
P.polygonOffset = function (a, b) { B.call(pid('polygonOffset'), 3, a, b); };
P.texParameterf = function (t, p, v) { B.call(pid('texParameterf'), 4, t, p, v); };
// uniforms
for (let k = 1; k <= 4; k++) {
  const fm = ((1 << k) - 1) << 1;
  P[`uniform${k}f`] = function (l, ...a) { if (l) B.call(pid(`uniform${k}f`), fm, l.id, ...a); };
  P[`uniform${k}i`] = function (l, ...a) { if (l) B.call(pid(`uniform${k}i`), 0, l.id, ...a.map(Number)); };
  P[`uniform${k}ui`] = function (l, ...a) { if (l) B.call(pid(`uniform${k}ui`), 0, l.id, ...a); };
  P[`uniform${k}fv`] = function (l, v) { if (!l) return; const a = v instanceof Float32Array ? v : Float32Array.from(v); B.call(pid(`uniform${k}fv`), 0, l.id, a.length / k, a); };
  // (a geometry without an attribute its shader reads: three.js gives it one value for all its vertices)
  P[`vertexAttrib${k}fv`] = function (i, v) { B.call(pid(`vertexAttrib${k}fv`), 0, i, Float32Array.from(v)); };
  P[`vertexAttrib${k}f`] = function (i, ...a) { B.call(pid(`vertexAttrib${k}f`), fm, i, ...a); };
  P[`uniform${k}iv`] = function (l, v) { if (!l) return; const a = v instanceof Int32Array ? v : Int32Array.from(v); B.call(pid(`uniform${k}iv`), 0, l.id, a.length / k, a); };
  P[`uniform${k}uiv`] = function (l, v) { if (!l) return; const a = v instanceof Uint32Array ? v : Uint32Array.from(v); B.call(pid(`uniform${k}uiv`), 0, l.id, a.length / k, a); };
}
for (const k of [2, 3, 4]) P[`uniformMatrix${k}fv`] = function (l, tr, v) { if (!l) return; const a = v instanceof Float32Array ? v : Float32Array.from(v); B.call(pid(`uniformMatrix${k}fv`), 0, l.id, a.length / (k * k), tr ? 1 : 0, a); };

let started = null;
export async function makeCanvas(w, h, opts = {}) {
  if (!started) { process.env.LIBGL_ALWAYS_SOFTWARE = '1'; process.env.GALLIUM_DRIVER = 'llvmpipe'; process.env.LP_NUM_THREADS = process.env.LP_NUM_THREADS || '2'; delete process.env.LD_LIBRARY_PATH; started = display().then((d) => B.init(d)); }
  await started;
  const canvas = { width: w, height: h, style: {}, clientWidth: w, clientHeight: h, addEventListener() {}, removeEventListener() {}, setAttribute() {}, getBoundingClientRect: () => ({ left: 0, top: 0, width: w, height: h }) };
  const gl = new GL2(canvas, opts);
  canvas.getContext = () => gl;
  return { canvas, gl };
}
