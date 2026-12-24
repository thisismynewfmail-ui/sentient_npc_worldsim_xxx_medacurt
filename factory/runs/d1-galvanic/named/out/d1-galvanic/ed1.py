p="web/js/hollow/kind_galvanic.js"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("import { c01, rawCol, mergeX, sweep, latheX, rootFlare, boneKnot, tendonWrap, webbing, ribBand, vertebralArch, seatGeo }","import { c01, rawCol, setHex, mergeX, sweep, latheX, rootFlare, boneKnot, tendonWrap, webbing, ribBand, seatGeo }")
# --- states
r("""      if (u < stop) {""","""      if (u < stop && s.alive) {""")
r("""    let stop = N + 3;
    if (!on) stop = 0;
    else for""","""    // (nobody in circuit, or the switch up: no light anywhere)
    let stop = N + 3;
    if (!on || !cells) stop = -9;
    else for""")
r("const whole = on === 1 && stop > N && !st.open, run = whole ? 0.32 + 0.68 * Math.sqrt(cur) : 0.0;",
  "const whole = stop > N && !st.open, run = whole ? (0.32 + 0.68 * Math.sqrt(cur)) * c01(cur * 25) : 0.0;")
r("u < stop && s.alive","u < stop")
r("// the switch closed?","""// the Looks' two colours (cos: cable, arc), carried over a moment, never at once; a cable nobody coloured takes the device's own glow
const HEX = /^#[0-9a-fA-F]{6}$/, CABLE = '#80ffb0', ARC = '#a0ffd0';
function toneStep(col, to, dt) {
  const k = Math.min(0.12, dt * 1.6);
  col.r += (to.r - col.r) * k; col.g += (to.g - col.g) * k; col.b += (to.b - col.b) * k;
}
function looksStep(dev, v, dt) {
  const c = dev.cfg, a = c.cable, b = c.arc;
  if (a !== v.cabWas) { v.cabWas = a; v.cabOwn = typeof a === 'string' && HEX.test(a) && a.toLowerCase() !== CABLE; if (v.cabOwn) setHex(v.cabTo, a); }
  if (b !== v.arcWas) { v.arcWas = b; setHex(v.arcTo, typeof b === 'string' && HEX.test(b) ? b : ARC); }
  toneStep(v.cab, v.cabOwn ? v.cabTo : dev.u.uGlowC, dt); toneStep(v.arcC, v.arcTo, dt);
  v.vein.copy(v.cab).multiplyScalar(0.75);
}

// the switch closed?""")
r("{ uColor: dev.u.uGlowC, uI: 1 }, n, v.grp, true);","{ uColor: v.cab, uI: 1 }, n, v.grp, true);")
r("    v.side = side;\n","""    v.side = side;
    v.cab = dev.u.uGlowC.clone(); v.cabTo = v.cab.clone(); v.arcC = setHex(v.cab.clone(), ARC); v.arcTo = v.arcC.clone(); v.vein = v.cab.clone(); v.cabWas = v.arcWas = null; v.cabOwn = false;
    looksStep(dev, v, 0);
    v.cab.copy(v.cabOwn ? v.cabTo : dev.u.uGlowC); v.arcC.copy(v.arcTo); v.vein.copy(v.cab).multiplyScalar(0.75);      // (it is built in its colours)
""")
r("uVeinC: rawCol(0.3, 0.75, 0.5), uVein: 0.65, uInnerC: dev.u.uGlowC","uVeinC: v.vein, uVein: 0.65, uInnerC: v.cab")
r("v.arcDv = { uColor: rawCol(0.3, 1, 0.58), uI: 0 };","v.arcDv = { uColor: v.arcC, uI: 0 };")
r("    pulseStep(dev, 0.16, f);\n","    pulseStep(dev, 0.16, f);\n    looksStep(dev, v, dt);\n")
# --- layout
i=s.index("  beacons: [["); j=s.index("  // where the units' hands go")
s=s[:i]+"""  beacons: PLACES[1].beacons, pick: PLACES[1].pick,
  // the pile stands at the row's far end, whichever way the hive ran the row: its light and its outline at that end alone
  layoutOf: (dev) => PLACES[runsTo(dev)],
"""+s[j:]
r("""  variant(dev) {
    const c = dev.g && dev.g.sc, a = c && c[0], b = c && c[N - 1];
    return a && b && (b[0] - a[0]) * dev.cos - (b[2] - a[2]) * dev.sin < 0 ? 'm' : '';
  },""","  variant: (dev) => (runsTo(dev) < 0 ? 'm' : ''),")
r("const KIND = {\n","""// which way the row runs in the model's frame: 1 toward +x, -1 toward -x
function runsTo(dev) {
  const c = dev.g && dev.g.sc, a = c && c[0], b = c && c[N - 1];
  return a && b && (b[0] - a[0]) * dev.cos - (b[2] - a[2]) * dev.sin < 0 ? -1 : 1;
}
const place = (S) => ({
  beacons: [[S * PILE_X, 1.5, 0, 1.1, 'glow', (d) => c01(d.st.pile) * d.glowK], [0, 2.6, 0, 0.7, 'glow', (d) => (runs(d.st) && !d.st.open ? 0.7 * c01(d.st.cur) * d.glowK : 0)]],
  pick: [[-8.2, 0, -0.5, 8.2, 3, 0.9], S > 0 ? [9.4, 0, -0.7, 10.6, 2.7, 0.7] : [-10.6, 0, -0.7, -9.4, 2.7, 0.7]],
});
const PLACES = { 1: place(1), [-1]: place(-1) };

const KIND = {
""")
# --- hx
r("""  hx(D, dev, v, s, out) {
    const st = dev.st, q = Array.isArray(st.q) ? st.q[s] : 0, cells = st.cells | 0, br = st.br | 0;
    out.drn = c01(1.05 - 1.2 * c01(q));
    out.off = runs(st) && st.open && !((cells >> s) & 1) && !((br >> s) & 1) ? 1 : 0;
""","""  // (nb: toward the neighbour whose weight she takes, the weaker of the two beside her: 1 at her right, -1 at her left)
  hx(D, dev, v, s, out, f) {
    const st = dev.st, Q = Array.isArray(st.q) ? st.q : ZERO8, cells = st.cells | 0, br = st.br | 0, dt = f ? f.dt : 1;
    out.drn = c01(1.05 - 1.2 * c01(Q[s]));
    const off = runs(st) && st.open && !((cells >> s) & 1) && !((br >> s) & 1) ? 1 : 0, was = Number.isFinite(out.off) ? out.off : off;
    out.off = Math.abs(off - was) < 0.004 ? off : was + (off - was) * (1 - Math.exp(-dt * 3.2));
    const lo = s > 0 && (cells >> (s - 1)) & 1 ? c01(Q[s - 1]) : 2, hi = s < N - 1 && (cells >> (s + 1)) & 1 ? c01(Q[s + 1]) : 2;
    const nb = lo > 1 && hi > 1 ? 0 : (lo <= hi ? -1 : 1) * (v ? v.side : 1), had = Number.isFinite(out.nb) ? out.nb : nb;
    out.nb = Math.abs(nb - had) < 0.004 ? nb : had + (nb - had) * (1 - Math.exp(-dt * 2.5));
""")
# --- geometry: paths
r("p = [[S * -8.45, 1.75, 0.5], [S * -7.85, 2.3, 0.1]];","p = [[S * -8.33, 1.9, 0.76], [S * -8.24, 1.95, 0.56], [S * -7.85, 2.3, 0.1]];")
r("p.push([S * 9.2, 2.72, -0.06], [S * PILE_X, PILE_Y[1] + 0.2, 0]);","p.push([S * 9.2, 2.72, -0.06], [S * (PILE_X - 0.12), PILE_Y[1] + 0.16, 0], [S * (PILE_X + 0.02), PILE_Y[1] + 0.1, 0.03]);")
i=s.index("const spinePath"); j=s.index("\n\n",i)
s=s[:i]+"""const spinePath = (S) => [[S * -8.5, -0.02, 0.66], [S * -8.53, 0.45, 0.69], [S * -8.58, 1, 0.77], [S * -8.2, 2.1, 0.8], [S * -6.4, 2.96, 0.7], [S * -2.2, 3.06, 0.72], [S * 2, 3.2, 0.7], [S * 5.8, 3.36, 0.72],
  [S * 8.3, 3.92, 0.5], [S * 9.9, 4.05, 0.2], [S * 10.6, 3.62, 0.04], [S * 10.42, 3.05, 0], [S * 10.12, 2.72, 0], [S * 10.0, 2.37, 0]];
const STING = [10.45, 3.12, 0];                     // the last knot of the tail: the three claws grow out of it, the sting goes on into the dish
// the tail's thickness along it (t 0..1): one swelling a vertebra, sharp at its upper lip, and at the end the sting
const VERT = 46;
const tail = (t) => (t > 0.955 ? 0.012 + 0.1 * Math.pow((1 - t) / 0.045, 0.8) : (0.168 - 0.045 * t) * (0.72 + 0.34 * Math.pow(t * VERT - Math.floor(t * VERT), 1.6)));
const TAIL = [[0, 1.32], [0.42, 0.95], [0.98, 0.5], [0.8, -0.45], [0.3, -0.85], [-0.3, -0.85], [-0.8, -0.45], [-0.98, 0.5], [-0.42, 0.95]];   // its section: a blade along the back"""+s[j:]
open(p,"w").write(s)
