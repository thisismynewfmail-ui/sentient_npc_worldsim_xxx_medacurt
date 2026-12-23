"""The cocoon's comments after the redraw (slim towers, the spine arched further back)."""
p = '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-v1img/web/js/hollow/devices.js'
s = open(p, encoding='utf-8').read()
def one(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:110]); s = s.replace(a, b)
one("""// An upright back-shell of ribbed amber resin and chitin behind her, a deep U open at its front and rooted to the floor by
// its tendrils: low behind her legs (a long skirt's or a dress's flare stands clear in front of it), rising at its sides
// into two shoulder towers beyond her arms, its lips turned forward outside her and drawn out thin as blades; the towers
// narrow and lean back as they rise and end, no higher than her shoulders, in two horns that sweep out and back. Its spine
// climbs out of the low middle (the resin creeping up round it) and arches back behind her head, its ribs reaching out and
// down over the towers' backs, and it ends in a crown of chitin spurs above and behind her head; ribs of chitin drape from
// it round the shell and clasp its lips, their claws lying on the resin's inner face, the resin's own ribs running with
// them. She stands in the open in front of it, her front and her face free and clothed, held by flat resin bands that grow
""", """// An upright back-shell of ribbed amber resin and chitin behind her, shaped as a lyre, open at its front and rooted to the
// floor by its tendrils: low behind her legs (a long skirt's or a dress's flare stands clear in front of it), its sides
// sweeping up and out beyond her arms into two slim towers, its lips turned forward outside her and drawn out thin as
// blades; the towers lean out and back as they rise and end, no higher than her shoulders, in two horns that sweep out and
// back. Its spine climbs out of the low middle (the resin creeping up round it) and arches far back behind her head, a
// scorpion's tail, its ribs bowing out round the open space behind her and down onto the towers' backs, and it ends in a
// crown of chitin spurs above and behind her head; ribs of chitin drape from it round the shell and clasp its lips, their
// claws lying on the resin's inner face, the resin's own ribs running with them. She stands in the open in front of it,
// her front and her face free and clothed, held by flat resin bands that grow
""")
one("""const CO_TIP = [0.663, 1.64];    // a tower's tip [x, y]: under the lowest a wide hat's brim sweeps round the tallest woman's head
""", """const CO_TIP = [0.663, 1.64];    // a tower's tip [x, y]: outside the sweep of a wide hat's brim round the tallest woman's head
""")
one("""// woman, 0.53 m out and 0.40 m behind her), with room for the lips to turn forward round it; narrowing to the hips;
// widening above into the towers beyond the broadest arms
""", """// woman, 0.53 m out and 0.40 m behind her), with room for the lips to turn forward round it; narrowing to the hips;
// widening above into the towers beyond the broadest arms, and leaning out further where a brim's corners pass
""")
one("""// (behind a hem's flare below; above, behind her shoulders and arms, leaning back as the towers narrow); and toward the
""", """// (behind a hem's flare below; above, behind her shoulders and arms, leaning back with the towers); and toward the
""")
a = s.index("// the notch between the towers: the shell's top at |x|."); b = s.index("const CO_WALL = [")
s = s[:a] + """// the notch between the towers: the shell's top at |x|. In the middle the resin climbs a hand's breadth up the spine; its
// edges sweep up and out from there in one curve, the lyre's, and end in the towers' tips - clear of a head turning or
// tipped back, of a tail or a braid swinging behind her, and of a hat's brim at every height: looking up from under the
// widest, sunk back in grief, cold and pain, she drops it as low as her shoulder blades between the towers
""" + s[b:]
a = s.index("// the spine's path: up the low middle's back"); b = s.index("const CO_SPINE = [")
s = s[:a] + """// the spine's path: up the low middle's back, out of it at the notch and arching far back behind her head, to the crest
// (looking up, sunk back in grief, cold and pain, a 1.92 m woman's bare head reaches 0.76 m behind her and the widest
// hat's brim 0.94 m; a bowed one swings a braid or a tail 0.57 m back)
""" + s[b:]
one("""// the spine's ribs [y on the spine, x and y where each meets a tower's back] (behind her head and hair: bowed backward,
// never nearer her than the spine)
""", """// the spine's ribs [y on the spine, x and y where each meets a tower's back] (bowed out behind her head, her hair and her
// hat's brim, the last of them forward onto the towers)
""")
open(p, 'w', encoding='utf-8').write(s)
