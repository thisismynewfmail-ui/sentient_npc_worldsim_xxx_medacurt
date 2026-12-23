p='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn/sentient/hollow/dev_thorn.py'; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert a in s,a; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
rep('''            v["gd"] = 1
''','''            v["gd"], v["ge"] = 1, h                                     # (ge: game hours of this step left when it opened)
''')
rep('"gd": 0, "re"','"gd": 0, "ge": 0.0, "re"')
rep('''                pr["g"] = max(0.0, f_(pr.get("g"), 1.0) - 0.5)
            elif w == "return"''','''                self.spend(pr, now - v["ge"] * GH)
            elif w == "return"''')
rep('''            med["titre"] = titre_of(med["dose"], now)
        self.paint(dev)
''','''            med["titre"] = titre_of(med["dose"], H.now())               # (a slice ends with her visit; her titre goes on)
        if "dose" in words:
            self.keep(H, hive, dev, H.now())
        self.paint(dev, H.now())
''')
rep('''    def paint(self, dev):
''','''    @staticmethod
    def galls(pr, now):
        """How full the galls of ease are, 0..1: what the last one left ("g" at "gz"), and a quarter back a game hour."""
        return clamp(f_(pr.get("g"), 1.0) + 0.25 * max(0.0, now - f_(pr.get("gz"), now)) / GH)

    def spend(self, pr, t):
        pr["g"], pr["gz"] = round(max(0.0, self.galls(pr, t) - 0.5), 4), round(t, 1)

    def paint(self, dev, now):
''')
rep('st["gall"] = round(clamp(f_(pr.get("g"), 1.0)), 2)','st["gall"] = round(self.galls(pr, now), 2)')
rep('''        dev["proc"]["g"] = max(0.0, f_(dev["proc"].get("g"), 1.0) - 0.5)
''','''        self.spend(dev["proc"], H.now())
''')
rep('''        pr["g"] = min(1.0, f_(pr.get("g"), 1.0) + 0.25 * dtc / GH)
''','')
rep('"galls": round(f_(pr.get("g"), 1.0), 2)','"galls": round(self.galls(pr, now), 2)')
rep('best.append([nid, int(d["n"]), round(t, 2)','best.append([nid, int(d["n"]), round(t, 3)')
s=s.replace("self.paint(dev)","self.paint(dev, H.now())")
rep('''"load" serum on the fronds, "g" the galls 0..1,
''','''"load" serum on the fronds, "g"/"gz" the galls 0..1,
''')
open(p,'w').write(s)
