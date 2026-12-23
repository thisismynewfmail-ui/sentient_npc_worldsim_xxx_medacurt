R='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-thorn/draft/'
p=R+'sentient/hollow/dev_thorn.py'; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,(a,s.count(a)); s=s.replace(a,b) if n==0 else s.replace(a,b,n)
rep('''            "drive": {"climb": 1.0 if climb else 0.0, "leaf": round(pf if v["lv"] else 0.0, 2), "sap": round(clamp(v["sap"]), 2),
                      "air": round(clamp(v["air"] / AIR_C), 2)},
''','')
rep('''        gate = self.gate(dev)
        climb = here and''','''        gate = {"run": run, "bough": run and ch >= 1 and not pr.get("lt")}
        units = v["ti"] * flow if press else 0.0
        climb = here and''')
rep('round(self.press_rate(H, hive, dev), 2)','round(SERUM / STROKE_H * ECO.rate(hive, dev) * units, 2) if units else 0.0')
rep('round(0.05 * pf, 3) if self.eco_units(hive, dev, "heat", ()) else 0.0','round(0.05 * pf, 3) if run and here and v["mode"] == "dose" else 0.0')
rep('"fronds": [round(clamp(load6 - i), 2) for i in range(12)]','"fronds": [round(clamp(load6 - i), 2) for i in range(12)] if load else _BARE')
rep('_SEEN = {}  ','_BARE = [0.0] * 12\n_SEEN = {}  ')
open(p,'w').write(s)
