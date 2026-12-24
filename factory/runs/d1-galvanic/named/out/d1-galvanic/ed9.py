p="web/js/hollow/kind_galvanic.js"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("const VERT = 40;","const VERT = 34;")
i=s.index("const TAIL = ["); j=s.index("]];",i)
s=s[:i]+"const TAIL = [[1.55, 0], [0.7, 0.75], [-0.35, 0.9], [-0.9, 0.35], [-0.9, -0.35], [-0.35, -0.9], [0.7, -0.75]];"+s[j+3:]
r("for (let j = 2; j < 36; j++) {","for (let j = 3; j < 29; j++) {")
i=s.index("const FLESHLESS = ["); j=s.index("]];",i)
s=s[:i]+"const FLESHLESS = [[0.5, 0.45], [0.05, 1], [-0.6, 0.3], [-0.6, -0.3], [0.05, -1], [0.5, -0.45]];"+s[j+3:]
r("nseg: 11, cap: true, profile: FLESHLESS","nseg: 10, cap: true, profile: FLESHLESS")
r("      for (const n of [1, 2]) {\n        const c = L(n);","      {\n        const c = L(1);")
r("0.0095, { q: 1, radial: 3, nseg: 5 }","0.012, { q: 1, radial: 3, nseg: 5 }")
r("radial: 6, nseg: 8, cap: true, profile: PADDED","radial: 6, nseg: 6, cap: true, profile: PADDED")
r("{ q: 1, radial: 4, nseg: 6 }));\n      for","{ q: 1, radial: 4, nseg: 4 }));\n      for")
r("(u) => 0.026 - 0.016 * u, { q: 1, radial: 4, nseg: 6 }","(u) => 0.028 - 0.017 * u, { q: 1, radial: 3, nseg: 4 }")
r("(w) => 0.021 - 0.009 * w, { q: 1, radial: 4, nseg: 4 }","(w) => 0.021 - 0.009 * w, { q: 1, radial: 4, nseg: 3 }")
r("seg: far ? 8 : 18","seg: far ? 8 : 16")
open(p,"w").write(s)
