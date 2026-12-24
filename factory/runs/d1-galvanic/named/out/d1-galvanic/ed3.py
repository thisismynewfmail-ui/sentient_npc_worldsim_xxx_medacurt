p="web/js/hollow/kind_galvanic.js"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("radial: 6, nseg: 14, cap: true, profile: FLESHLESS","nseg: 11, cap: true, profile: FLESHLESS")
r("{ q: 1, radial: 5, nseg: 7 }));\n      for","{ q: 1, radial: 4, nseg: 6 }));\n      for")
r("radial: 7, nseg: 9, cap: true, profile: PADDED","radial: 6, nseg: 8, cap: true, profile: PADDED")
r("radial: far ? 3 : 6, nseg: far ? 5 : 9","radial: far ? 3 : 5, nseg: far ? 5 : 9")
r("radial: 9, nseg: 90, twist: 6","radial: 9, nseg: 84, twist: 6")
r("(1 - 0.5 * u), { q: 1, radial: 4, nseg: 9 }","(1 - 0.5 * u), { q: 1, radial: 4, nseg: 8 }")
open(p,"w").write(s)
