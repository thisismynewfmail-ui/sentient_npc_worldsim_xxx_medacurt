p="web/js/hollow/kind_galvanic.js"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("+ 0.13 * Math.sin(t * VERT * TAU)));","+ 0.13 * Math.sin(t * VERT * TAU)) + 0.1 * Math.exp(-t * 60));")
r("tendonWrap(spine, 0.082, 0.1, 0.165, { q: 0.6, turns: 3, w: 0.028 })","tendonWrap(spine, 0.081, 0.0955, 0.138, { q: 0.6, turns: 3, w: 0.03 })")
r("(u) => 0.046 - 0.02 * u + 0.012 * Math.exp(-Math.pow((u - 0.42) / 0.1, 2))","(u) => 0.047 - 0.043 * u * u + 0.01 * Math.exp(-Math.pow((u - 0.4) / 0.1, 2))")
r("[0.355, 0.284, -0.15], [0.335, 0.302, -0.2]","[0.355, 0.288, -0.15], [0.335, 0.308, -0.2]")
r("(u) => 0.028 - 0.017 * u, { q: 1, radial: 3, nseg: 4 }","(u) => 0.029 - 0.025 * u, { q: 1, radial: 3, nseg: 4 }")
open(p,"w").write(s)
