p="web/js/hollow/pose_galvanic.js"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("* C.S + 0.085;","* C.S + 0.15;")
r("    return out;\n","""    r = T.pose({ k: 'galvanic', m: 'open', off: 1, drn: 0.3 });
    out.push([HAND[0] < 0.12 && HAND[1] < 0.42 && HAND[4] < 0.03, 'galvanic: holding it open, her hands lie in her own lap (x ' + HAND[0].toFixed(2) + ', y ' + HAND[1].toFixed(2) + ', off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    r = T.pose({ k: 'galvanic', m: 'share', nb: 1, drn: 0.3 });
    out.push([HAND[4] < 0.01, 'galvanic: turned to her neighbour, her palm still lies on its plate (off by ' + (HAND[4] * 1000).toFixed(1) + ' mm)']);
    return out;
""")
open(p,"w").write(s)
