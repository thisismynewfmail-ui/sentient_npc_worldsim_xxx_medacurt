S = "tests/test_hollow_standins.py"
JNEW = """      const ja = resist ? Math.sign(a) * Math.pow(Math.abs(a), 0.3) : a, jb = resist ? Math.sign(b) * Math.pow(Math.abs(b), 0.3) : b;
      p.elL = 0.7 + amp * ja; p.elR = 0.7 + amp * jb;
      p.shLX += amp * 0.25 * jb; p.shRX += amp * 0.25 * ja;"""
JOLD = """      p.elL = 0.7 + amp * jerkOf(a, resist); p.elR = 0.7 + amp * jerkOf(b, resist);
      p.shLX += amp * 0.25 * jerkOf(b, resist); p.shRX += amp * 0.25 * jerkOf(a, resist);"""
FNEW = """    out[0] = 1.1;
    const v = hold.sp;
    if (typeof v === 'number' && v - v === 0) out[0] = v < 0 ? 0 : v > 3 ? 3 : v;
    return true;"""
FOLD = """    const v = hold.sp; out[0] = fin(v) ? (v < 0 ? 0 : v > 3 ? 3 : v) : 1.1; return true;"""
HELP = "// ------------------------------------------------------------------------------------------------- the registry"
MUTS = [
  ("F7 the loom's jerk and the wheel's pace through helpers again (as at e1b3bea)", [
    ("web/js/hollow/poses.js", JNEW, JOLD),
    ("web/js/hollow/poses.js", FNEW, FOLD),
    ("web/js/hollow/poses.js", HELP, "function jerkOf(w, resist) { return resist ? Math.sign(w) * Math.pow(Math.abs(w), 0.3) : w; }\n" + HELP),
  ], S),
  ("F7 the wheel's pace through fin() again", [
    ("web/js/hollow/poses.js", FNEW, FOLD),
  ], S),
]
