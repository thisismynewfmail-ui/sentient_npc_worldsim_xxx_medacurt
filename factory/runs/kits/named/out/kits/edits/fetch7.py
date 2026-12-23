import sys
W = sys.argv[1].rstrip("/") + "/"
p = W + "tests/test_hollow_ground.py"
s = open(p, encoding="utf-8").read()
a = '''        kept[name] = (e, eta, D.session_s(H, hive, one(H, hive, "loom" if name == "kept" else "frame"), 0, None))
'''
b = '''        kept[name] = (e, eta, D.session_s(H, hive, one(H, hive, "loom" if name == "kept" else "frame"), 0,
                                          H.s.npcs.index["w0"].get("med")))
'''
assert s.count(a) == 1
s = s.replace(a, b)
compile(s, p, "exec")
open(p, "w", encoding="utf-8").write(s)
print("ok")
