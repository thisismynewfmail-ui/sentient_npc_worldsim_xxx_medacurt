import json, sys
J = json.load(open(sys.argv[1] + "/data.json")); 
def find(o, path=""):
    if isinstance(o, dict):
        if "runs" in o and isinstance(o["runs"], list): yield path, o
        for k, v in o.items(): yield from find(v, path + "/" + k)
    elif isinstance(o, list):
        for i, v in enumerate(o[:50]): yield from find(v, path + "/" + str(i))
for path, P in find(J):
    print(path, list(P.keys()))
    ox, oy, oz = 1000 - 30, 64, 1000 - 30
    for r in P["runs"]:
        pts = r.get("pts") or r.get("p") or []
        near = [p for p in pts if abs(p[0] - ox - 30) < 7 and abs(p[2] - oz - 30) < 7]
        if near: print({k: v for k, v in r.items() if k != "pts"}, [[round(p[0] - ox, 2), round(p[1] - oy, 2), round(p[2] - oz, 2)] for p in near][:9])
    break
