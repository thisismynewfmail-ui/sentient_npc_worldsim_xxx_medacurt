p='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp18-r2/web/js/hollow/devices.js'
s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90])
    s=s.replace(a,b)
rep("""    // the stalk: up behind the chair and behind her head, then arching high over it to the knuckle (clear of the tallest)
    bone.push(tube([[0, 0.12, 0.56], [0, 0.9, 0.72], [0, 1.6, 0.88], [0, 2.05, 0.94], [0, 2.42, 0.86], [0, 2.58, 0.6], [MEM_KN[0], MEM_KN[1], MEM_KN[2]]],
      0.065, 0.04, { knot: 0.2, radial: 8 }));
""","""    // the stalk: away behind the chair, up behind her head and the halo round it, then arching high over them to the knuckle
    bone.push(tube([[0, 0.12, 0.56], [0, 0.5, 0.65], [0, 0.95, 0.85], [0, 1.32, 0.99], [0, 1.6, 0.98], [0, 2.05, 0.95], [0, 2.42, 0.86], [0, 2.58, 0.6],
      [MEM_KN[0], MEM_KN[1], MEM_KN[2]]], 0.065, 0.04, { knot: 0.2, radial: 8 }));
""")
rep("pick: [[-0.52, 0, -0.55, 0.52, 2.62, 0.99]],","pick: [[-0.52, 0, -0.55, 0.52, 2.62, 1.05]],")
rep("""its arm, which reach down before her face, unfold only then. The stalk climbs behind her head and arches high over it to the
// knuckle the halo's arms hang from, clear of the tallest (seated, any mode, in the device's frame: a 1.92 m woman's head and
// hair reach y 1.89 m, z -0.12..0.66 m; a 1.50 m woman's y 1.59 m) and of the halo itself, at rest and all the way down.
""","""its arm, which reach down before her face, unfold only then. The stalk climbs behind her head and arches high over it to the
// knuckle the halo's arms hang from, clear of the tallest (seated, any mode, in the device's frame: a 1.92 m woman's head and
// hair reach y 1.89 m, z -0.12..0.66 m; a 1.50 m woman's y 1.59 m) and of the halo round her head, at rest and on its way down.
""")
open(p,'w',encoding='utf-8').write(s)
