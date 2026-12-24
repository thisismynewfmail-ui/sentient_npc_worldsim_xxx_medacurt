p="web/js/hollow/pose_galvanic.js"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("  HAND[1] = PLATE.y + 0.09 * lift","  // (a small woman's forearms climb to the plate, a tall one's lie level: the hand's own height makes the same flat palm of both)\n  const tall = 0.16 * (C.S / 0.055 - 1);\n  HAND[1] = PLATE.y + (tall > 0.03 ? 0.03 : tall < -0.03 ? -0.03 : tall) * (1 - e) + 0.09 * lift")
open(p,"w").write(s)
p="web/js/hollow/kind_galvanic.js"; s=open(p).read()
r(".scale(1, 1, 0.8).translate(px, py, pz - 0.03));",".scale(1, 1, 0.8).rotateX(0.1).translate(px, py, pz - 0.03));")
open(p,"w").write(s)
