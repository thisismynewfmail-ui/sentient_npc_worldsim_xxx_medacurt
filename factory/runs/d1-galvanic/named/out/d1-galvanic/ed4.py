p="web/js/hollow/pose_galvanic.js"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("//   the kind's side: hx() fills {drn} her drain 0..1 and {off} how far her palms are up",
"""//   the kind's side: hx() fills {drn} her drain 0..1, {off} how far she has drawn her hands back (0 on the plates, 1 in her lap)
//   and {nb} the side of the neighbour whose weight she takes (1 her right, -1 her left)
// Two of her states are the String's own (h.m): `open`, her hands lie in her own lap and she looks up and ahead, and the string
// stays dark; `share`, she turns and leans to the woman beside her while her palms stay where they are.""")
r("""function reach(p, o, C, side) {""","""// how far a hand lies from the point asked of it, drawn back by `off` (0..1) into her lap: over the plate's rim, never through it
function hand(p, o, C, side, off, lift) {
  const e = off * off * (3 - 2 * off), lap = (o.hipsY + C.B.legD * 0.5) * C.S + 0.085;
  HAND[0] = side * (PLATE.x + (0.1 - PLATE.x) * e);
  HAND[1] = PLATE.y + 0.09 * lift + (lap - PLATE.y) * e + 0.16 * Math.sin(Math.PI * off);
  HAND[2] = PLATE.z + 0.06 * lift + (-0.24 - PLATE.z) * e;
  reach(p, o, C, side);
}
function reach(p, o, C, side) {""")
i=s.index("    let off = up + (wL"); j=s.index("    // the crack of an arc",i)
s=s[:i]+"""    HAND[3] = 0.1;
    // `share`: she turns to the one she helps and leans that way; reach() finds the plates again for her palms
    const nb = h.m === 'share' ? (h.nb > 1 ? 1 : h.nb < -1 ? -1 : +h.nb || 0) : 0;
    p.chestY -= 0.14 * nb; p.spineX -= 0.04 * Math.abs(nb);
    hand(p, o, C, -1, up, wL > 0 ? C.sg * wL * (1 - up) : 0);
    hand(p, o, C, 1, up, wR > 0 ? C.sg * wR * (1 - up) : 0);
    p.headY = (p.headY || 0) - 0.42 * nb; p.headZ = (p.headZ || 0) - 0.08 * nb;
    p.headX = (p.headX || 0) - (h.m === 'open' ? 0.14 : 0.05) * up;
"""+s[j:]
r("up = c01(h.off);","up = h.m === 'open' ? 1 : c01(h.off);") if False else None
r("""    { seat: 'stool', hold: { m: 'talk', drn: 0.3 }, label: 'a word to her neighbour' },""","""    { seat: 'stool', hold: { m: 'open', off: 1, drn: 0.4 }, label: 'she holds it open, hands in her lap' },
    { seat: 'stool', hold: { m: 'share', nb: 1, drn: 0.3 }, label: 'taking some of her neighbour\\'s weight' },
    { seat: 'stool', hold: { m: 'talk', drn: 0.3 }, label: 'a word to her neighbour' },""")
open(p,"w").write(s)
