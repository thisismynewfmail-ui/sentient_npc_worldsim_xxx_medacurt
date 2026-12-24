p="web/js/hollow/kind_galvanic.js"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("(0.72 + 0.34 * Math.pow(t * VERT - Math.floor(t * VERT), 1.6)));","(0.86 - 0.3 * Math.cos(t * VERT * TAU) + 0.13 * Math.sin(t * VERT * TAU)));")
r("one swelling a vertebra, sharp at its upper lip,","one swelling a vertebra, a waist between them,")
r("[[1.32, 0], [0.95, 0.42]","[[1.55, 0], [0.92, 0.34]"); r("[0.95, -0.42]]","[0.92, -0.34]]")
r("(u) => 0.034 - 0.03 * u, { q: 1, radial: 3, nseg: 3 }","(u) => 0.042 - 0.037 * u, { q: 1, radial: 3, nseg: 3 }")
i=s.index("const HULL ="); j=s.index("\n",i)
s=s[:i]+"const HULL = [[1.02, 0], [1, 0.72], [0.955, 0.955], [0.72, 1], [0, 1.02], [-0.72, 1], [-0.955, 0.955], [-1, 0.72], [-1.02, 0], [-1, -0.72], [-0.955, -0.955], [-0.72, -1], [0, -1.02], [0.72, -1], [0.955, -0.955], [1, -0.72]];"+s[j:]
r("profile: HULL, nseg: far ? 1 : 2","profile: HULL, nseg: 1")
open(p,"w").write(s)
