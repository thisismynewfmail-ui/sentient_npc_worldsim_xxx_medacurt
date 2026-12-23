import sys
W = sys.argv[1].rstrip("/") + "/"
p = W + "tests/test_hollow_ground.py"
s = open(p, encoding="utf-8").read()
for a, b in (('''    from sentient.hollow import logistics as LG
    chore = {"job": "collect", "caste": ("drone",), "w": 0.9, "fn": "collect", "unseen_h": 2.0}
    base = dict(MODEL_ROW("organ"), key="tk_bowl", live=True)
''', '''    from sentient.hollow import logistics as LG
    from sentient.hollow.kspec import organ
    chore = {"job": "collect", "caste": ("drone",), "w": 0.9, "fn": "collect", "unseen_h": 2.0}
    base = dict(organ.ROW, key="tk_bowl")                       # (a live row: checked strictly)
'''), ('''            K.KindSpec(**dict(base, chores=[dict(chore, when=when)], **kw))
''', '''            K._K(**dict(base, chores=[dict(chore, when=when)], **kw))
''')):
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)
compile(s, p, "exec")
open(p, "w", encoding="utf-8").write(s)
print("ok")
