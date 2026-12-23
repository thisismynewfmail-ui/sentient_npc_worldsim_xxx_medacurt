import json
d=json.load(open("/tmp/claude-0/s/700943689241/scratchpad/factory/tmp/clip/cr.json"))
for r in d["r"]: print(r)
for c in ("body","hair","cloth"):
    e=d["env"][c]; print(c,"lowest y (cm below -3.0) rows x, cols z -1.1..0.7")
    print("       "+" ".join("%4.1f"%(z/10) for z in range(-11,8)))
    for x in range(-16,9): print("%5.1f  "%(x/10)+" ".join(("%4d"%round((-3.0-e["%d,%d"%(x,z)][0])*100)) if "%d,%d"%(x,z) in e else "   ." for z in range(-11,8)))
