// How a kit part moves, in the vertex shader (docs/kit.md; the codes: model.js ANIM).  A part is moved about its pivot by its
// kind of motion alone, so a whole town of turning gears, breathing walls and swinging lamps costs its triangles and nothing
// else.  Shared by the world's shader (world.js), the shadow pass (shadows.js) and the pieces drawn on their own (held, dropped).
export const ANIM_GLSL = /* glsl */`
vec3 kRot(vec3 v, int ax, float a) {
  float c = cos(a), s = sin(a);
  if (ax == 0) return vec3(v.x, v.y * c - v.z * s, v.y * s + v.z * c);
  if (ax == 1) return vec3(v.x * c + v.z * s, v.y, -v.x * s + v.z * c);
  return vec3(v.x * c - v.y * s, v.x * s + v.y * c, v.z);
}
// p, n: a corner and its normal in the piece's own space (blocks); a: kind, and the pivot in 1/128 block; ph: a phase of its own
void kitMove(inout vec3 p, inout vec3 n, vec4 a, float t, float ph, float wind) {
  int k = int(a.x + 0.5);
  if (k == 0) return;
  vec3 piv = a.yzw / 128.0, d = p - piv;
  if (k <= 9) {
    int ax = (k - 1) / 3, m = (k - 1) - ax * 3;
    float w = m == 0 ? 1.15 : m == 1 ? -1.85 : 14.0;
    d = kRot(d, ax, t * w + ph); n = kRot(n, ax, t * w + ph);
  } else if (k == 10 || k == 11) { float w = sin(t * 1.8 + ph) * (0.05 + 0.05 * wind); d = kRot(d, k == 10 ? 0 : 2, w); n = kRot(n, k == 10 ? 0 : 2, w); }
  else if (k == 12) d.y += sin(t * 3.1 + ph) * 0.1;
  else if (k == 13) d.y -= sin(t * 3.1 + ph) * 0.1;
  else if (k == 14) d.x += sin(t * 3.1 + ph) * 0.1;
  else if (k == 15) d.z += sin(t * 3.1 + ph) * 0.1;
  else if (k == 16) d *= 1.0 + 0.055 * sin(t * 1.25 + ph) + 0.02 * sin(t * 2.5 + ph);
  else if (k == 17) d.y += sin(t * 0.9 + ph) * 0.03;
  else if (k == 18) d += 0.011 * vec3(sin(t * 31.0 + ph), sin(t * 37.0 + ph * 2.0), sin(t * 29.0 + ph * 3.0));
  else if (k == 19) { float w = sin(t * 0.55 + ph) * 0.75; d = kRot(d, 1, w); n = kRot(n, 1, w); }
  else if (k == 20 || k == 21) { float w = 0.3 * sin(t * 1.1 + ph) + 0.16 * sin(t * 2.7 + ph); d = kRot(d, k == 20 ? 0 : 2, w); n = kRot(n, k == 20 ? 0 : 2, w); }
  else if (k == 22) { float f = fract(t * 0.32 + ph * 0.16), q = f < 0.08 ? f / 0.08 : f < 0.24 ? 1.0 : f < 0.6 ? 1.0 - (f - 0.24) / 0.36 : 0.0; d.y -= q * q * 0.17; }
  else if (k == 23 || k == 24) {
    float l = min(length(d.xy) + length(d.yz) - abs(d.y), 1.7), w = (sin(t * (1.5 + wind) + p.x * 2.1 + p.y * 1.7 + p.z * 2.1 + ph) + 0.4 * sin(t * 3.7 + p.y * 4.0 + ph)) * 0.05 * l * (0.35 + wind * 1.3);
    if (k == 23) d.z += w; else d.x += w;
  }
  else if (k == 25) d *= 1.0 + 0.07 * pow(max(0.0, sin(t * 5.2 + ph)), 6.0) + 0.04 * pow(max(0.0, sin(t * 5.2 + ph - 0.9)), 6.0);
  else if (k == 26) d += vec3(sin(t * 0.5 + piv.x * 9.0 + ph) * 0.14, sin(t * 0.8 + ph) * 0.03, cos(t * 0.37 + piv.y * 7.0 + ph) * 0.09);
  else if (k == 27 || k == 28) { float w = sin(t * 1.5 + ph) * 0.06; d = kRot(d, k == 27 ? 0 : 2, w); n = kRot(n, k == 27 ? 0 : 2, w); }
  else if (k == 29 || k == 32) { float w = -floor(t) * 0.104720; d = kRot(d, k == 29 ? 2 : 0, w); n = kRot(n, k == 29 ? 2 : 0, w); }
  else if (k == 30) { float w = 1.0 + 0.13 * sin(t * 11.0 + ph) + 0.08 * sin(t * 23.0 + ph * 2.0); d.y *= w; d.xz *= 1.0 + 0.06 * sin(t * 17.0 + ph); d.x += d.y * 0.1 * sin(t * 7.0 + ph); }
  else if (k == 31) { float f = fract(t * 0.23 + ph * 0.31 + piv.x * 3.0); d = d * (1.0 - f * f) + vec3(0.0, f * 0.42, 0.0); }
  p = piv + d;
}`;
