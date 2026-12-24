p="web/js/hollow/kind_galvanic.js"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("[x, 0.3, 0], [x, SEAT.h - 0.012, 0]], (u) => 0.33 - 0.012 * u,","[x, 0.3, 0], [x, SEAT.h - 0.012, 0]], (u) => 0.3155 + 0.02 * Math.max(0, 1 - 2 * u),")
r("[x + d * 0.325, 0.24, e * 0.322], [x + d * 0.305, 0.45, e * 0.305], [x + d * 0.29, SEAT.h - 0.03, e * 0.29]]","[x + d * 0.325, 0.22, e * 0.322], [x + d * 0.303, 0.36, e * 0.303], [x + d * 0.285, 0.43, e * 0.285]]")
r("{ seg: 8, q: 1 }).translate(px, py, pz - 0.02));","{ seg: 8, q: 1 }).scale(1, 1, 0.8).translate(px, py, pz - 0.03));")
open(p,"w").write(s)
