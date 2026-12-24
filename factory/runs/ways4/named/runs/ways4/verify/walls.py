import sys, json, math, collections
M, P = sys.argv[1:3]
sys.path.insert(0, M)
from sentient.hollow import hive_gen2 as G2
from sentient.world import blocks as B
for size, doc in (("small", "choir"), ("medium", "harvest"), ("large", "transport")):
    plan = G2.build_hive2(1234, doc, size); g = plan["grid"]
    for a in json.load(open("%s/arms_%s.json" % (P, size))):
        c = collections.Counter()
        for x, y, z in a["rec"]:
            cell = (math.floor(x), math.floor(y), math.floor(z)); b = g.get(*cell)
            if b not in (0, None, B.HOLLOW_VEIN): c[(cell, b)] += 1
        n = sum(c.values())
        if n > 20: print(size, a["way"], a["m"], a["dev"], a["a"], "points in blocks", n, "of", len(a["rec"]), [(k[0], B.BLOCKS[k[1]].name if hasattr(B, "BLOCKS") and hasattr(B.BLOCKS[k[1]], "name") else k[1], v) for k, v in c.most_common(2)])
