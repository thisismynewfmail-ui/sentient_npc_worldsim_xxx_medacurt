W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kits/"
p = W + "tests/test_hollow_ground.py"
s = open(p, encoding="utf-8").read()


def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


sub('''def keeper(H, hive, uid="k0", at=None):
    """A living Keeper of the hive, out of the world where his record left him (the hive's centre, or `at`)."""
    pos = list(at) if at is not None else [hive["x"] + 0.5, hive["y"] + 1.0, hive["z"] + 0.5]
    H.s.npcs.index[uid] = {"id": uid, "name": "Keeper %s" % uid, "first": uid, "sex": "m", "age": 900.0, "alive": True,
                           "species": "hollow", "hcaste": "keeper", "ax": "hollow", "pos": pos}
    hive["units"].append(uid)
    return uid
''', '''def keeper(H, hive, uid="k0", at=None):
    """A living Keeper of the hive, out of the world where his record left him (the hive's centre, or `at`); the hive's
    Cantor with him (without one the eldest Keeper takes up the chord)."""
    pos = list(at) if at is not None else [hive["x"] + 0.5, hive["y"] + 1.0, hive["z"] + 0.5]
    for u, caste in (("c0", "cantor"), (uid, "keeper")):
        if u not in hive["units"]:
            H.s.npcs.index[u] = {"id": u, "name": u, "first": u, "sex": "m", "age": 900.0, "alive": True, "ax": "hollow",
                                 "species": "hollow", "hcaste": caste, "pos": list(pos)}
            hive["units"].append(u)
    hive["cantor"] = "c0"
    return uid
''')
sub('''        if what != "no Keeper":
            keeper(H, hive, at=(4000.5, 61.0, 4000.5) if "her Keeper" in what else None)
''', '''        keeper(H, hive, at=(4000.5, 61.0, 4000.5) if "her Keeper" in what else None)
        if what == "no Keeper":
            hive["units"].remove("k0")
''')
compile(s, p, "exec")
open(p, "w", encoding="utf-8").write(s)
print("ok")
