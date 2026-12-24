p="sentient/hollow/dev_galvanic.py"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
r('''QUIET_H = 1.0 ''','''DRY_AT, WET_AT = 0.05, 0.3                      # the share of its water under which the gutters fall dry, and over which they wet again
REST_E = ENERGY_H * SEATS / 24.0                # energy a woman gets back a game hour once she is out: eight hours' work is a day's debt
QUIET_H = 1.0 ''')
r('''"loads", "fac")

''','''"loads", "fac", "wet", "dry")

''')
r('''    helps), ease (what the warm cushions leave of the draw)."""''','''    helps), ease (what the warm cushions leave of the draw), wet, dry (the gutters: what the cisterns leave them, and
    whether that is too little for the string to run at all)."""''')
r('''        self.up = self.on and self.who is None and bool(live) and not self.quiet()
''','''        self.wet = water_f(dev)
        self.dry = self.wet < (WET_AT if (dev.get("proc") or {}).get("dry") is True else DRY_AT)
        self.up = self.closed() and not self.dry
''')
r('''    def quiet(self):
        """Is it''','''    def closed(self):
        """Would it run, had it water?  (The dry string still asks for its water: that is how it gets any again.)"""
        return self.on and self.who is None and bool(self.live) and not self.quiet()

    def quiet(self):
        """Is it''')
r('''salt_f(self.dev) * f_(self.dev.get("mx"), 1.0)
''','''salt_f(self.dev) * self.wet * f_(self.dev.get("mx"), 1.0)
''')
r('''the current is multiplied by: the relays, the salt, the hive's rhythm''','''the current is multiplied by: the relays, the salt, the gutters' water, the hive's rhythm''')
r('''def salt_f(dev):
''','''def water_f(dev):
    """The share of its water the cisterns leave the string (they serve it only over their reserve)."""
    return max(0.0, min(1.0, f_((dev.get("sat") or {}).get("water"), 1.0)))


def catches(hive, dev):
    """Would the string catch if a Wright threw the switch now?  It takes a spark of the hive's charge, or the six dark
    hours in which the pile seeds itself (work: proc.seeded).  The row's chore asks the same."""
    return not ECO.is_v2(hive) or f_(ECO.level(hive, "charge")) >= SPARK or (dev.get("proc") or {}).get("seeded") is True


def salt_f(dev):
''')
r('''        if ln.quiet():
            return "It lies''','''        if ln.dry:
            return "The gutters are dry. The cisterns keep what they have left for drinking, and the string stands."
        if ln.quiet():
            return "It lies''')
r('''    def relay(self):
''','''    def water(self):
        return round(self.ln.wet, 2)

    def relay(self):
''')
r('''        if res in ("lumen", "charge") or not ln.up:
            return 0.0
''','''        if res == "water":
            return 1.0 if ln.closed() else 0.0
        if res in ("lumen", "charge") or not ln.up:
            return 0.0
''')
r('''        up, was = ln.on and ln.who is None and not ln.quiet(), ah.get("up")
        if was is not None and bool(was) != up:
            ev.append("run" if up else "drop")
''','''        up, was = ln.on and ln.who is None and not ln.quiet() and not ln.dry, ah.get("up")
        if was is not None and bool(was) != up and not opener(ah):
            # (never a word to a woman who holds it open: the quiet is her own doing, and "drop" would have her look up at
            #  the dark cord - out of the very mode she refuses in, so that her refusal ended itself a second after it began)
            ev.append("run" if up else "drop")
''')
r('''    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        if (dev.get("proc") or {}).get("opener") == nid:
            dev["proc"]["quiet"] = QUIET_H
''','''    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        pr = dev.setdefault("proc", {})
        if pr.get("opener") == nid:
            pr["quiet"] = QUIET_H
        worked = f_(place(dev, slot)["away_h"])
        if worked > 0.0 and nid and how != "death":
            self._owe(pr, nid, ENERGY_H * worked, H.now())
''')
r('''    # ------------------------------------------------------------------ the string
    def _show(''','''    # A woman let out while nobody saw her: her record holds her body as it was when she was last in the world, and no hook
    # of a release may write it.  What the hours out there cost her is kept here under her name and paid the moment she is
    # in the world again, wherever that is - less what a rest since has given back.
    @staticmethod
    def _owe(pr, nid, e, now):
        owed = pr.get("owed") if isinstance(pr.get("owed"), dict) else {}
        old = owed.pop(nid, None)
        owed[nid] = [round(e + Galvanic._due(old, now), 4), round(now, 1)]
        while len(owed) > OWED_MAX:
            owed.pop(next(iter(owed)))
        pr["owed"] = owed

    @staticmethod
    def _due(o, now):
        return max(0.0, f_(o[0]) - REST_E * max(0.0, now - f_(o[1])) / GH) if isinstance(o, (list, tuple)) and len(o) == 2 else 0.0

    def _settle(self, H, pr, now):
        owed = pr.get("owed")
        if not owed:
            return
        for nid in list(owed) if isinstance(owed, dict) else ():
            due, n = self._due(owed[nid], now), H.s.npcs.active.get(nid)
            if n is not None:
                n.body.energy = max(min(n.body.energy, ENERGY_FLOOR), n.body.energy - due)
            if n is not None or due <= 0.0:
                del owed[nid]
        if not owed or not isinstance(owed, dict):
            pr.pop("owed", None)

    # ------------------------------------------------------------------ the string
    def _show(''')
r('''UNSEEN_H = {c''','''OWED_MAX = 32                                   # women let out unseen whose tiredness is still to be told to their bodies
UNSEEN_H = {c''')
r('''not ln.on or ln.quiet() else 0
''','''not ln.on or ln.quiet() or ln.dry else 0
''')
r('''        ln = self._show(H, hive, dev, dtc / GH)
        who,''','''        self._settle(H, pr, now)
        ln = self._show(H, hive, dev, dtc / GH)
        pr["dry"] = ln.dry
        who,''')
r('''"hollow_arc", "p": P._dev_pos''','''"hollow_arc", "pos": P._dev_pos''',2)
r('''            pr.pop("halt_t", None)
        else:
            t0 = pr.setdefault("halt_t", round(now - dtc, 1))
''','''            pr.pop("halt_t", None)
            pr.pop("seeded", None)
        else:
            t0 = pr.setdefault("halt_t", round(now - dtc, 1))
            pr["seeded"] = now - f_(t0) >= SELF_H * GH
''')
r('''            if ECO.is_v2(hive):
                if f_(ECO.level(hive, "charge")) >= SPARK:
                    ECO.draw_line(hive, "charge", SPARK)
                elif H.now() - f_(pr.get("halt_t"), H.now()) < SELF_H * GH:
                    return False
            ECO.resume(dev, by, hive=hive)
            pr.pop("halt_t", None)
''','''            if not catches(hive, dev):
                return False
            if ECO.is_v2(hive) and f_(ECO.level(hive, "charge")) >= SPARK:
                ECO.draw_line(hive, "charge", SPARK)
            ECO.resume(dev, by, hive=hive)
            pr.pop("halt_t", None)
            pr.pop("seeded", None)
''')
r('''("salt", "Salt", board("salt")), ("relay",''','''("salt", "Salt", board("salt")), ("water", "Water", board("water")), ("relay",''')
r('''times salt, relays and the hive's rhythm.")''','''times salt, water, relays and the hive's rhythm.")''')
r('''("h", "She carries", board("carries"))''','''("h", "Carries", board("carries"))''')
r('''"s": round(salt_f(self.dev), 2) if self.ln.up else 0.0''','''"s": round(self.ln.wet, 2) if self.ln.closed() else 0.0''')
open(p,"w").write(s)
p="sentient/hollow/kspec/galvanic.py"; s=open(p).read()
r('''["dev.broken", "is", False]],
''','''["dev.broken", "is", False],
                      {"any": [[["hive.line.charge", ">=", 0.2]], [["dev.proc.seeded", "is", True]]]}],
''')
open(p,"w").write(s)
