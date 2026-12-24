// How a kit part moves, in the vertex shader (docs/kit.md; the codes: model.js ANIM).  A part is moved about its pivot by its
// kind of motion alone, so a whole town of turning gears, breathing walls and swinging lamps costs its triangles and nothing
// else.  Shared by the world's shader (world.js), the shadow pass (shadows.js) and the pieces drawn on their own (held, dropped).
export const ANIM_GLSL = /* glsl */`
uniform float uHour;                 // (the hour of the day, for the hands of clocks)
vec3 kRot(vec3 v, int ax, float a) {
  float c = cos(a), s = sin(a);
  if (ax == 0) return vec3(v.x, v.y * c - v.z * s, v.y * s + v.z * c);
  if (ax == 1) return vec3(v.x * c + v.z * s, v.y, -v.x * s + v.z * c);
  return vec3(v.x * c - v.y * s, v.x * s + v.y * c, v.z);
}
// p, n: a corner and its normal in the piece's own space (blocks); a: kind, and the pivot in 1/128 block; ph: a phase of its own;
// eye: where whoever is looking stands, in the same space (some of the machines know)
void kitMove(inout vec3 p, inout vec3 n, vec4 a, float t, float ph, float wind, vec3 eye) {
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
  else if (k >= 33 && k <= 48) {
    int q = k - 33, dr = q / 4, e = q - dr * 4;
    float f = fract(t * 0.5), g = e == 1 ? smoothstep(0.0, 0.28, f) : e == 2 ? 1.0 - smoothstep(0.72, 1.0, f) : 1.0;
    float m = (e == 3 ? fract(t * 2.0) * 0.25 : f - 0.5) * (dr < 2 ? 1.0 : -1.0);
    d *= max(g, 0.001);
    if (dr == 0 || dr == 2) d.x += m; else d.z += m;
  }
  else if (k >= 49 && k <= 52) {
    vec3 v = eye - piv; float far = length(v), near = 1.0 - smoothstep(9.0, 14.0, far);
    float base = k == 49 ? 0.0 : k == 50 ? -1.5708 : k == 51 ? 3.14159 : 1.5708;
    float yaw = atan(-v.x, -v.z) - base; yaw = mod(yaw + 3.14159, 6.28318) - 3.14159;
    yaw = clamp(yaw, -1.15, 1.15) * near + sin(t * 0.7 + ph) * 0.35 * (1.0 - near) + step(0.985, sin(t * 1.9 + ph * 3.0)) * 0.12;
    float pit = clamp(atan(v.y, max(0.2, length(v.xz))), -0.7, 0.7) * near;
    vec3 ax = k == 49 ? vec3(1.0, 0.0, 0.0) : k == 50 ? vec3(0.0, 0.0, 1.0) : k == 51 ? vec3(-1.0, 0.0, 0.0) : vec3(0.0, 0.0, -1.0);
    // up or down first, about its own axis, then round
    float c = cos(pit), s = sin(pit);
    d = d * c + cross(ax, d) * s + ax * dot(ax, d) * (1.0 - c); n = n * c + cross(ax, n) * s + ax * dot(ax, n) * (1.0 - c);
    d = kRot(d, 1, yaw); n = kRot(n, 1, yaw);
  }
  else if (k == 53 || k == 54) {
    vec3 v = eye - piv; float far = length(v), near = 1.0 - smoothstep(1.6, 4.2, far);
    float sw = 0.04 * sin(t * 1.3 + ph + piv.x * 5.0 + piv.z * 5.0) + near * 0.10 * sin(t * 6.0 + ph + piv.x * 23.0);
    vec2 h = v.xz / max(0.05, length(v.xz)); float w = 0.62 * near + sw;
    vec3 ax = k == 53 ? vec3(-h.y, 0.0, h.x) : vec3(h.y, 0.0, -h.x);
    float c = cos(w), s = sin(w);
    d = d * c + cross(ax, d) * s + ax * dot(ax, d) * (1.0 - c); n = n * c + cross(ax, n) * s + ax * dot(ax, n) * (1.0 - c);
  }
  else if (k == 55) { float b = sin(t * 0.83 + ph + piv.x * 9.0 + piv.y * 5.0); d.y *= b > 0.985 ? 1.0 : 0.12; }
  else if (k == 56) { float b = pow(max(0.0, sin(p.y * 5.0 - t * 3.4 + ph)), 6.0); d.xz *= 1.0 + 0.55 * b; }
  else if (k == 57) { float w = 0.30 * max(0.0, sin(t * 2.6 + ph + piv.x * 11.0)) * step(0.0, sin(t * 0.37 + ph + piv.y * 7.0)); d.y -= w * 0.32; }
  else if (k == 58 || k == 59) { float w = t * 0.42 + 0.5 * wind * sin(t * 0.23 + ph) + ph; d = kRot(d, k == 58 ? 0 : 2, w); n = kRot(n, k == 58 ? 0 : 2, w); }
  else if (k == 60 || k == 63) { float w = t * 0.55; d = kRot(d, 1, w); n = kRot(n, 1, w); }
  else if (k == 61 || k == 62) { float w = (0.10 + 0.26 * smoothstep(-0.2, 1.0, sin(t * 0.11 + ph))) * sin(t * 1.9 + ph); d = kRot(d, k == 61 ? 0 : 2, w); n = kRot(n, k == 61 ? 0 : 2, w); }
  else if (k >= 64 && k <= 75) {
    int q = k - 64, wh = q / 4, f = q - wh * 4;
    float w = fract(wh == 0 ? uHour / 12.0 : wh == 1 ? uHour : floor(t) / 60.0) * 6.283185 * (f == 0 || f == 3 ? 1.0 : -1.0);
    int ax = f == 1 || f == 3 ? 0 : 2;
    d = kRot(d, ax, w); n = kRot(n, ax, w);
  }
  else if (k >= 76 && k <= 79) {
    float c = floor(t * 0.4 + piv.x * 0.7 + piv.z * 0.7), f = fract(t * 0.4 + piv.x * 0.7 + piv.z * 0.7) * 5.0;
    if (f < 1.0 && fract(sin(c * 12.9898 + piv.x * 78.233 + piv.y * 37.719 + piv.z * 45.164) * 43758.5453) < 0.3) d.y *= 0.05 + 0.95 * abs(cos(f * 9.42478));
  }
  p = piv + d;
}`;
