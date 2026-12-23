# matter.py <bmat.js in> <bmat.js out> : the batch form of the lit program reads its matter from the vertices (WP-33): applied to my worktree's file and to A's
import sys
s = open(sys.argv[1]).read()
if 'uMatter' in s: open(sys.argv[2], 'w').write(s); sys.exit()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
rep("""uniform float uFloorY;
#ifdef GROW
uniform float uGrow;
#endif
void main() {
  if (vWorld.y > uCut) discard;
#ifdef GROW""", """uniform float uFloorY;
#ifdef GROW
uniform float uGrow;
#endif
#ifdef BATCH
// a batch may hold parts of several matters in one draw (the halls' architecture, WP-33): its iA is then in bytes - [sky, light, 2 + the matter's row
// in LIT, seam] - and its glow follows uGlowI. Any other batch: iA as ever, and the material's own uniforms
uniform vec4 uMatter[32];
vec4 mA, mB, mC, mD;
void matter(int i) {
  if (i < 0) { mA = vec4(uBase, uPat); mB = vec4(uRib, uGloss, uLayer, uTexS); mC = vec4(uTexK, uBump, uWrap, uIri); mD = uSurf; }
  else { mA = uMatter[i]; mB = uMatter[i + 1]; mC = uMatter[i + 2]; mD = uMatter[i + 3]; }
}
#define uBase mA.rgb
#define uPat mA.w
#define uRib mB.x
#define uGloss mB.y
#define uLayer mB.z
#define uTexS mB.w
#define uTexK mC.x
#define uBump mC.y
#define uWrap mC.z
#define uIri mC.w
#define uSurf mD
#endif
void main() {
  if (vWorld.y > uCut) discard;
#ifdef GROW""")
rep("""  vec3 LL = vA.xyz, GC = vGC;
  float GI = vA.w;
#else
  vec3 LL = uLL, GC = uGlowC;""", """  vec3 LL = vA.xyz, GC = vGC;
  float GI = vA.w;
  matter(int(vA.z + 0.5) * 4 - 8);
  if (vA.z > 1.5) { LL = vec3(vA.xy / 255.0, 1.0); GI /= 255.0; GC *= uGlowI; }
#else
  vec3 LL = uLL, GC = uGlowC;""")
rep("""
// ------------------------------------------------------------------------------------------------- the shared uniforms
export const LAMPS = 6;""", """// the same as the batch form of the lit program reads them (LIT_FRAG): four rows a matter, in LIT's order
export const MATTERS = Object.freeze(Object.keys(LIT));
const MATTER = [];
for (const k of MATTERS) {
  const [pat, base, rib, gloss, layer, texS, texK, bump, wrap, iri] = LIT[k], c = rawCol(...base), v = (...a) => MATTER.push(new THREE.Vector4(...a));
  v(c.r, c.g, c.b, pat); v(rib, gloss, layer, texS); v(texK, bump, wrap, iri); v(...SURF[k]);
}

// ------------------------------------------------------------------------------------------------- the shared uniforms
export const LAMPS = 6;""")
rep("""      uSurf: { value: new THREE.Vector4(...(SURF[name] || [0.04, 0.4, 0.7, 0])) } } });""", """      uSurf: { value: new THREE.Vector4(...(SURF[name] || [0.04, 0.4, 0.7, 0])) }, uMatter: { value: MATTER } } });""")
open(sys.argv[2], 'w').write(s)
