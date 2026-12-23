W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kits/"
p = W + "tests/test_hollow_ground.py"
s = open(p, encoding="utf-8").read()


def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


sub('''    hive["cantor"] = "c0"
    return uid
''', '''    hive["cantor"] = "c0"
    if not hasattr(H, "inside"):                                # (the manager's own, for the castes' background)
        H.inside = types.MethodType(HollowManager.inside, H)
    return uid
''')
sub('''    HS.run(H, hive, GH * 1.5, dt=20.0)
    check(stage(H, "w0") in ("held", "pen"), "loose: a game hour and a half later she is in a place of the hive's again "
          "(%s, %s)" % (stage(H, "w0"), (H.s.npcs.index["w0"]["taken"] or {}).get("dev")))
''', '''    HS.run(H, hive, m["eta"] - t0 - 20.0, dt=20.0)
    before = stage(H, "w0")
    HS.run(H, hive, 40.0, dt=20.0)
    check(before == "loose" and stage(H, "w0") == "held", "loose: she lies there until he has walked to her and brought "
          "her (%s), then she is in a place of the hive's again (%s, %s)" % (before, stage(H, "w0"),
                                                                           H.s.npcs.index["w0"]["taken"].get("dev")))
''')
sub('''        hive["eco"]["cantor_t"] = t0 + 1e6                      # (no second decision within the look)
        HS.run(H, hive, 240.0, dt=dt)
''', '''        hive["eco"]["cantor_t"] = t0 + 1e6                      # (no second decision within the look)
        HS.run(H, hive, 120.0 * (1 + int((m["eta"] - t0) // 120.0)), dt=dt)
''')
compile(s, p, "exec")
open(p, "w", encoding="utf-8").write(s)
print("ok")
