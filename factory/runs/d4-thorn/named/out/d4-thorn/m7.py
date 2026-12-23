import re
p='sentient/hollow/dev_thorn.py'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
r('''        """Units at work for the ledger: the press's serum (x her titre), the warmth of a burning visit; no dust an hour (the
        refill draws it by the measure)."""
        v = self.look(dev)
        if res == "heat":
            return 1.0 if v["nid"] and v["mode"] == "dose" and ECO.running(dev) else 0.0
''','''        """Units at work for the ledger: the warmth of a burning visit (none while a stop holds: the roots let go of her); the
        press's serum and the dust come by the event (the row says 0)."""
        v = self.look(dev)
        if res == "heat":
            med = next((o.get("med") for o in occ_list or () if o.get("nid") == v["nid"]), None) or {}
            held = f_(med.get("plasma")) >= PLASMA_STOP or bool((med.get("dose") or {}).get("bar"))
            return 1.0 if v["nid"] and v["mode"] == "dose" and ECO.running(dev) and not held else 0.0
''')
r('''    def collect(self, H, hive, dev, by=None):
        if not hive_hand(H, hive, by):
            return False
        goods = LG.collect(hive, dev)
        if goods:
            LG.gullet_put(hive, int(f_(dev.get("deck"), 2)), goods)
            self.paint(dev, H.now())
            self._glint(H, dev)
        return bool(goods)
''','''    def collect(self, H, hive, dev, by=None):
        """The rack emptied into the caller's hands (whoever carries it puts it down: a goods bundle, or False)."""
        if not hive_hand(H, hive, by):
            return False
        goods = LG.collect(hive, dev)
        if goods:
            self.paint(dev, H.now())
            self._glint(H, dev)
        return goods or False
''')
r('''            if getattr(self, j)(H, hive, dev, "hive"):
                ut.pop(j, None)
''','''            done = getattr(self, j)(H, hive, dev, "hive")
            if isinstance(done, dict):
                LG.gullet_put(hive, int(f_(dev.get("deck"), 2)), done)
            if done:
                ut.pop(j, None)
''')
r('''        self.paint(dev, H.now())
        self.alone(H, hive, dev, dtc, now)
''','''        self.paint(dev, H.now())
        if not isinstance(dev["st"].get("clue"), dict):
            P.ensure_clues(H, hive, dev)                                # (the glyph's three rings show before any panel is open)
        self.alone(H, hive, dev, dtc, now)
''')
r('''        w = n.d.get("hollow_where")
''','''        w = None
''')
open(p,'w').write(s)
p='sentient/hollow/kspec/thorn.py'; s=open(p).read()
r('''    # ---- the economy: 3 x titre doses of serum a three-hour press; the warmth of a fever in the roots; a pinch of town
    # dust a dose (a refill of one makes four charges: the refill chore draws it, never the settle)
''','''    # ---- the economy, by the event (0 an hour): 3 x titre doses of serum a three-hour press (Thorn.step, the elute chore), one
    # town dust for four charges (the refill chore draws it, never the settle).  By the hour: a fever's warmth in the roots
''')
r('makes={"serum": 1.0, "heat": 0.05, "_how": "press_rate"}, eats={"towndust": 0.25}','makes={"serum": 0.0, "heat": 0.05, "_how": "press_rate"}, eats={"towndust": 0.0}')
open(p,'w').write(s)
p='tests/kinds/thorn.py'; s=open(p).read()
r('''def _reach_reaction(''','''def _reach_back(bed, her, t):
    """The press's last minute: the stroke drawn, the bole full of what is hers, the roots about to give it back."""
    if t < 1:
        _primed(bed, her)
        v = bed.k.visit(bed.dev, her.nid, her.med, bed.now)
        v.update(ln=1, q=TH.LINE_H, pml=20.0, rt=0)
    elif t >= 6:
        v = bed.dev["proc"]["s"][0]
        if v["mode"] == "press" and not v["rt"]:
            v.update(q=TH.LINE_H + TH.STROKE_H)


def _reach_line(bed, her, t):
    if t < 1:
        _primed(bed, her)
        bed.k.visit(bed.dev, her.nid, her.med, bed.now).update(ln=1, q=TH.LINE_H, pml=20.0)


def _reach_reaction(''')
r('"return": _reach_press','"return": _reach_back')
r('"verb:ret": _reach_press, "verb:withdraw": _reach_press','"verb:ret": _reach_line, "verb:withdraw": _reach_line')
open(p,'w').write(s)
