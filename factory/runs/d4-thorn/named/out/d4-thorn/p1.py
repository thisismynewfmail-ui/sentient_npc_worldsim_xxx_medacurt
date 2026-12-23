R='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-thorn/draft/'
p=R+'sentient/hollow/dev_thorn.py'; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,(a,s.count(a)); s=s.replace(a,b) if n==0 else s.replace(a,b,n)
rep('''  rest   (1 game hour)   neither is due: she only sits.
''','''  rest   (1 game hour)   neither is due: she only sits.
Whatever the visit, the first thing a root does is taste her: a line in the crook of her left arm, 4 ml in the bole.  It is how the
tree knows her and how it watches a fever; drawn out before a thorn has come, no thorn comes.
''')
rep('''HELD_ML, FILL_H, BACK_ML = 60.0, 0.1, 4.0 ''','''TASTE_S, TASTE_ML = 8.0, 4.0        # so many clock seconds after she sits a root has its line in her, and a sip in the bole
HELD_ML, FILL_H, BACK_ML = 60.0, 0.1, 4.0 ''')
rep('''"pml": 0.0, "ln": 0, "rt": 0,''','''"pml": 0.0, "tl": 0.0, "ln": 0, "rt": 0,''')
rep('''    words, ds, back = [], 0.0, 0.0
    for _ in range(32):''','''    words, ds, back = [], 0.0, 0.0
    if v["mode"] != "press":                                            # (the taste keeps its own time: nothing else waits on it)
        if v["tl"] < TASTE_S and gate["run"] and pf > 0:
            v["tl"] = min(TASTE_S, v["tl"] + h * GH * pf)
            if v["tl"] >= TASTE_S - 1e-9:
                v["tl"], v["ln"], v["pml"] = TASTE_S, 1, TASTE_ML
        elif v["rt"] and v["pml"] > 0:
            back = min(v["pml"], h * GH * BACK_ML)
            v["pml"] = _left(v["pml"], back)
    for _ in range(32):''')
rep('''            if v["pml"] <= 0:
                v["mode"] = "rest"''','''            if v["pml"] <= 0:
                v["mode"], v["tl"] = "rest", TASTE_S''')
# her place
rep('''    def look(self, dev):''','''    def body_at(self, dev, slot, n=None):
        a = dev["a"]
        return [a[0] + 0.5, a[1] + SEAT_Y, a[2] + 0.5], DV.yaw_of(dev.get("f", 0))

    def look(self, dev):''')
rep('''GH = PM.GAME_HOUR  ''','''SEAT_Y = 0.55                       # the seat's top over the floor: the couch's (poses.js SEATS), kind_thorn.js `seats`
GH = PM.GAME_HOUR  ''')
rep('''"bind": 0, "gall": 1.0, "clue": 0}

''','''"bind": 0, "gall": 1.0, "clue": 0, "line": 0}

''')
rep('''        st["fr"] = round(''','''        st["line"] = int(v["ln"] == 1)
        st["fr"] = round(''')
rep('''        if run0 == "press" or ds > 0 or back > 0:
            self._held(v, med)''','''        self._held(v, med)''')
rep("            pf, run0 = self._pf(hive, dev), v[\"mode\"]\n","",1) if "            pf, run0" in s else None
rep('pf, run0 = self._pf(hive, dev), v["mode"]','pf = self._pf(hive, dev)')
rep('''        here = slot is not None and bool(v["nid"])
''','''        here = bool((dev.get("occ") or [None])[0])                      # (one place: every tab's numbers are hers)
''')
rep('''        self.visit(dev, nid, med, H.now())["rt"] = 1
        DV.lower_end(H, nid, H.now() + 0.5 * GH)
''','''        v = self.visit(dev, nid, med, H.now())
        v["rt"] = 1
        if v["mode"] == "press":
            DV.lower_end(H, nid, H.now() + 0.5 * GH)
''')
rep('''        v.update(ln=0, mode="rest")
''','''        v["ln"] = 0                                                     # (a fever already lit is watched to its end all the same)
        if v["mode"] == "press" or v["td"] is None:
            v["mode"], v["tl"] = "rest", TASTE_S
            DV.lower_end(H, nid, H.now() + 0.5 * GH)
''')
rep('''        return "Both your upper arms ache a little where the thorns tapped you." if ah.get("fin") == "primed" else \\
            "The chair is warm under you, warm as something that has been asleep."''','''        if ah.get("fin") == "primed":
            return "Both your upper arms ache a little where the thorns tapped you."
        return "The chair is warm under you, warm as something that has been asleep, and a root thin as a straw has a line in the crook " \\
               "of your left arm." if ah.get("ln") else "The chair is warm under you, warm as something that has been asleep."''')
rep('''        ah["tmp"], ah["fin"] = round(v["f"] / TOP, 3), v["fin"]
''','''        ah["tmp"], ah["fin"], ah["ln"] = round(v["f"] / TOP, 3), v["fin"], v["ln"]
''')
rep('''        if v["f"] > 0.05:
            return "The fever climbs."''','''        if v["f"] > 0.05:
            return "The fever climbs."''')
open(p,'w').write(s)
p=R+'sentient/hollow/kspec/thorn.py'; s=open(p).read()
rep('"gall": 0.25, "clue": 0}','"gall": 0.25, "clue": 0, "line": 0}')
rep('"press": "up", "tmp"','"press": "up", "line": "up", "tmp"')
open(p,'w').write(s)
