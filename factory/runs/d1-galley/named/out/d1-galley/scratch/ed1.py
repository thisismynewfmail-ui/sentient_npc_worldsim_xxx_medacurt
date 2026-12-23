import re
p='sentient/hollow/dev_galley.py'; t=open(p).read()
def R(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
R('''  itself needs a hold...''','',0)
R('''* **The crank.**  Uncoupled''','''* **Spared.**  While her body is failing (the framework's ease) or once her session is over, nothing is asked of her
  (`spared`): her oar is in, and the ledger, the panel, the tile and her own mind all read the same.
* **The crank.**  Uncoupled''')
R('''RESIST_K = 0.6 ''','''LIVE_H = 0.045 * (1.0 + 0.8 * ROW["body"]["exertion"])  # energy a game hour sitting here costs by itself (life/body.py's rule)
FAINT_H = 0.5                                  # game hours a faint lasts out of the world, where nobody can see her wake
FRESH_E = 0.85                                 # the energy of a woman put in out of the world (the row's entry: over 0.7)
RESIST_K = 0.6 ''')
R('''         "ev": []}
SHIPPED''','''         "ev": [], "rest": None, "e": None, "de": 0.0, "lt": 0.0}
#        rest: why nothing is asked of her, out of the world; e: her energy when the world last had her, de: what the time
#        since then did to it; lt: game hours of a faint out there
SPARED = {"ease": "drawn in: the hull is sparing her", "over": "drawn in: her shift is over"}
SHIPPED''')
R('''    s = dev.setdefault("proc", {}).setdefault("s", [])
    while len(s) <= slot:
        s.append(dict(FRESH, ev=[]))
    return s[slot]
''','''    pr = dev.get("proc")
    if not isinstance(pr, dict):
        pr = dev["proc"] = {}
    s = pr.get("s")
    if not isinstance(s, list):
        s = pr["s"] = []
    while len(s) <= slot:
        s.append(dict(FRESH, ev=[]))
    p = s[slot]
    if not isinstance(p, dict):                       # (junk in a save heals here, at the first hand laid on the place)
        p = s[slot] = dict(FRESH, ev=[])
    if not isinstance(p.get("ev"), list):
        p["ev"] = []
    if p.get("ship") is not None and p["ship"] not in SHIPPED:
        p["ship"] = None
    return p
''')
R('''def coupled(dev):''','''def spared(dev, slot, ah):
    """Why nothing is asked of the woman on this bench now: "ease" (her body is failing: the framework's ease), "over" (her
    session has ended and nobody has come yet), or None.  In the world her hold says it, out of it her place (work)."""
    if isinstance(ah, dict):
        return "ease" if ah.get("ease") else "over" if ah.get("sdone") is not None else None
    v = P._place(dev, slot).get("rest")
    return v if isinstance(v, str) and v in SPARED else None


def away_rest(sm, now):
    """The same for a woman out of the world, from her row of the index."""
    if sm.get("failing"):
        return "ease"
    tk = sm.get("taken")
    end = tk.get("end_t") if isinstance(tk, dict) else None
    return "over" if end is not None and f_(end, now) <= now else None


def coupled(dev):''')
R('''    """Her stroke against the hive's own, 0..1: 0 with her oar shipped or her body gone limp, else the drum's dial x
    (1 - 0.6 resist).''','''    """Her stroke against the hive's own, 0..1: 0 with her oar shipped, her body gone limp or the hull sparing her, else the
    drum's dial x (1 - 0.6 resist).''')
R('''    p = look(dev, slot)
    if p["ship"] or p["limp"] or not coupled(dev):
        return 0.0''','''    p = P._place(dev, slot)
    if p.get("ship") or p.get("limp") or spared(dev, slot, ah) or not coupled(dev):
        return 0.0''')
R('''    """How much of what she has left a full stroke takes, 0..1 ("Load on her"): half of it with fresh arms, all of it at
    the end of her shift."""
    return 0.5 + 0.5 * clamp''','''    """What a full stroke weighs on her, against what it weighs on fresh arms ("Load on her"): 1 for those, 2 at the end
    of her shift."""
    return 1.0 + clamp''')
# tick
R('''        s["limp"] = bool(b.unconscious or b.collapsed)
''','''        s["limp"] = bool(b.unconscious or b.collapsed)
        s["rest"] = None
''')
R('''        elif s["ship"]:
            doze(b, h)
        sore''','''        elif s["ship"]:
            doze(b, h)
        s["e"], s["de"], s["lt"] = round(b.energy, 4), 0.0, 0.0
        if ah.get("resist") and (s["ship"] or s["limp"]):
            ah["resist"] = 0.0                            # (no oar in her hands: there is nothing to hold back)
        sore''')
R('''        doze(n.body, max(0.0, float(dtc)) / GH)
        s = place(dev, slot)
        evs, s["ev"] = list(s.get("ev") or ()), []
        return evs''','''        doze(n.body, max(0.0, float(dtc)) / GH)
        s = place(dev, slot)
        evs, s["ev"] = list(s["ev"]), []
        s["limp"] = bool(n.body.unconscious or n.body.collapsed)
        s["e"], s["de"], s["lt"] = round(n.body.energy, 4), 0.0, 0.0
        ah["resist"] = 0.0
        if not (int(f_((dev.get("st") or {}).get("ship"))) >> slot) & 1:
            self.tile(H, dev, hive)                       # (the oar comes in as the ease begins, not at the next beat)
        return evs''')
a=t.index('        """Back in the world: her arms as the benches left them'); b=t.index('    def eco_units(')
t=t[:a]+'''        """Back in the world: her arms as the benches left them, and her strength as rowing, resting and sitting there
        left it (bg kept the sum)."""
        sm = H.s.npcs.index.get(n.id) or {}
        if isinstance(sm.get("med"), dict):
            med_of(n).update(sm["med"])
        s, b = place(dev, slot), n.body
        de, s["de"] = f_(s.get("de")), 0.0
        b.energy = clamp(b.energy + de, min(b.energy, ENERGY_FLOOR), 1.0)
        s["e"] = round(b.energy, 4)

    # ------------------------------------------------------------------------------------------------ out of the world
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        """The same hours unwatched, in closed form from one turn to the next: a faint passes, she rows until she has
        nothing left, the oar slides home, she rests until it comes back to her hands."""
        s = place(dev, slot)
        s["sing"] = False                                 # (nobody is there to hear or to sing)
        s["rest"] = away_rest(sm, now - 1e-6)
        h = max(0.0, f_(dtc)) / GH
        e0 = f_(s.get("e"), FRESH_E) if s.get("e") is not None else FRESH_E
        e = clamp(e0 + f_(s.get("de")))
        if s.get("limp"):
            t = min(h, max(0.0, FAINT_H - f_(s.get("lt"))))
            s["lt"] = f_(s.get("lt")) + t
            e, h = max(0.0, e - LIVE_H * t), h - t
            if s["lt"] >= FAINT_H - 1e-9:
                s["limp"], s["lt"] = False, 0.0
        for _ in range(64):
            if h <= 1e-9:
                break
            if not s["ship"] and e < UNSHIP and coupled(dev):
                s["ship"] = "spent"
            k = load(hive, dev, slot, None)
            if k > 0.0:                                   # (rowing, until her arms or the strength in them end it)
                down = ENERGY_H * k + LIVE_H
                t = min(h, max(0.0, e - UNSHIP) / down + 1e-6)
                on_her(sm_med(sm), k * t)
                e -= down * t
            elif s["ship"] or s["rest"]:                  # (resting: doze's rule, less what sitting there costs)
                t = h
                if e < RISE + 0.05:
                    up = REST_H - LIVE_H
                    back = s["ship"] == "spent" and not s["bare"] and not s["rest"]
                    t = min(h, ((RISE if back else RISE + 0.05) - e) / up + 1e-6) if not back or e < RISE else 0.0
                    e += up * t
                    if back and e >= RISE:
                        s["ship"] = None
                else:
                    t = min(h, (e - RISE - 0.05) / LIVE_H + 1e-6)
                    e -= LIVE_H * t
                    if s["ship"] == "spent" and not s["bare"] and not s["rest"]:
                        s["ship"] = None
                    elif t <= 1e-6:
                        break                             # (settled: she wakes as fast as she tires)
            else:                                         # (the oar loose in her hands: the crank stands)
                t = h
                e -= LIVE_H * t
            h -= t
        s["de"] = round(clamp(e) - e0, 5)

'''+t[b:]
R('''    def work(self, H, hive, dev, dtc, now):
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
''','''    def work(self, H, hive, dev, dtc, now):
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid and nid not in H.s.npcs.active:
                place(dev, i)["rest"] = away_rest(H.s.npcs.index.get(nid) or {}, now)
''')
R('''        occ = dev.get("occ") or ()
        st["ship"] = sum(1 << i for i, nid in enumerate(occ) if nid and look(dev, i)["ship"])
''','')
R('''        crew = Crew(H, dev)
        on = crew.rowing()
        if not on:
            st["sr"] = 0''','''        crew = Crew(H, dev)
        on = crew.rowing()
        st["ship"] = sum(1 << i for i, nid in enumerate(crew.nid) if nid and crew.inboard[i])
        if not on:
            st["sr"] = 0''')
R('''        self.strain = [0.0] * len(self.nid)
''','''        self.strain = [0.0] * len(self.nid)
        self.inboard = [False] * len(self.nid)                      # (shipped, or drawn in because the hull spares her)
''')
R('''            self.pull[i] = pull(dev, i, ah)
''','''            self.pull[i] = pull(dev, i, ah)
            self.inboard[i] = bool(P._place(dev, i).get("ship") or spared(dev, i, ah))
''')
# rumour with an unwatched crew
R('''        for nid in dev.get("occ") or ():
            n = H.s.npcs.active.get(nid) if nid else None
            if n is None or n.body.unconscious or n.body.collapsed:
                continue
''','''        for i, nid in enumerate(dev.get("occ") or ()):
            n = H.s.npcs.active.get(nid) if nid else None
            if not nid or (n.body.unconscious or n.body.collapsed if n is not None else look(dev, i)["limp"]):
                continue
''')
# scores
a=t.index('    def scores(self'); b=t.index('    def feel(self')
t=t[:a]+'''    def scores(self, c, d, cm, now):
        near = [f for f in c["fel"] if f[1] < 2.6]
        worn = c["strain"]
        st = c["st"] if isinstance(c["st"], dict) else {}
        still, hers = not st.get("cpl", 1), cm.get("oar") != "in"       # (hers: an oar in her hands; feel() keeps the word)
        rows = hers and not still
        return {"row": 0.35 + 0.3 * c["disciplined"] + 0.25 * c["grip"] + 0.1 * c["calm"] - 0.2 * c["Ag"] if rows else -1.0,
                "resist": d["resist"] * (1.0 - 0.35 * c["grip"]) + 0.15 * c["stub"] if rows else -1.0,
                "rest": -1.0 if rows else 0.5 + 0.25 * c["calm"] + 0.15 * c["tired"] - 0.25 * c["F"] - 0.2 * c["Ag"],
                "slump": d["weak"] + 0.7 * worn + 0.5 * c["tired"] - 0.6 + (0.0 if rows else 0.25),
                "whisper": (0.22 + 0.35 * c["outgoing"] + 0.2 * c["kind"] + 0.3 * f_(c["ties"][1]) + (0.0 if rows else 0.25)
                            + (0.2 if c["door"] else 0.0)) if near else -1.0,
                "sing": 0.2 + 0.35 * c["cheerful"] + 0.3 * c["will"] + 0.2 * c["kind"] + 0.1 * min(2, len(near)) + 0.25 * c["hope"]
                        - 0.5 * c["F"] - 0.4 * worn - 0.3 * c["Ag"]}

'''+t[b:]
R('''        slot = int(ah.get("slot", 0))
        if c["strain"]''','''        slot = int(ah.get("slot", 0))
        oar = "in" if look(dev, slot)["ship"] or spared(dev, slot, ah) else "out"
        if cm.get("oar") != oar:                          # (taken out of her hands, or put back: whatever she was at, she
            if cm.get("oar") is not None:                 #  looks up and thinks again)
                rt["re"], rt["sharp"] = 0.0, True
            cm["oar"] = oar
        if c["strain"]''')
R('is singing the stroke, very low','is singing, very low')
R('''        if ah.get("eased"):
            return "The loops hang loose on your wrists."''','''        if ah.get("ease") or ah.get("sdone") is not None:
            return "The oar has gone home and the loops hang loose on your wrists. Nothing pulls."''')
# panel
R('''    _turn = (None, None)''','''    _turn = (None, None)''')
R('''            key = (id(dev),''','''            why = spared(dev, slot, ah)
            key = (id(dev),''')
R('''            if now is not None:
                if not ship and not limp:
                    v["pull"] = round(now[0] * (1.0 - RESIST_K * fight(ah)), 2)
                med = (n.d if n is not None else sm or {}).get("med") or {}
                v["rate"] = round(now[1] * bite(f_(med.get("strain")), f_(n.body.energy, 1.0) if n is not None else 1.0), 3)''','''            if now is not None and why is None:
                if not ship and not limp:
                    v["pull"] = round(now[0] * (1.0 - RESIST_K * fight(ah)), 2)
                med = (n.d if n is not None else sm or {}).get("med") or {}
                v["rate"] = round(now[1] * bite(f_(med.get("strain")), f_(n.body.energy, 1.0) if n is not None else 1.0)
                                  * (GREASE_K if v["grease"] else 1.0), 3)''')
R('''        p = look(dev, slot) if slot is not None else dict(FRESH)
''','''        p = look(dev, slot) if slot is not None else dict(FRESH)
        why = spared(dev, slot, ah) if seated else None
''')
R('''            "oar": SHIPPED.get(p["ship"], "limp in her hands" if p["limp"] else "run out") if seated else "at rest",''','''            "oar": (SHIPPED.get(p["ship"]) or SPARED.get(why) or ("limp in her hands" if p["limp"] else "run out")) if seated
                   else "at rest",''')
R('''self._word(p, seated, mine, c, dev),''','''self._word(p, seated, mine, c, dev, why),''')
R('''"eyes": 0.3 if p["limp"] or p["ship"] else 0.6,''','''"eyes": 0.3 if p["limp"] or p["ship"] or why else 0.6,''')
R('''    def _word(self, p, seated, mine, c, dev):
        if not seated:
            return "The bench is empty. The oar lies along the keel."
''','''    def _word(self, p, seated, mine, c, dev, why=None):
        if not seated:
            return "The bench is empty. The oar lies along the keel."
        if why == "ease":
            return "Her body is failing. The hull is sparing her: the oar is in, and nothing is asked."
        if why == "over":
            return "Her shift is over. The oar is in, and nobody has come for her yet."
''')
R('''            return "She had nothing left, and the oar slid home by itself. It will come back to her hands when she stirs."
''','''            return "She had nothing left, and the oar slid home by itself. It will come back to her hands when she stirs."
''')
R('''        if mine < 0.75 *''','''        if p["limp"]:
            return "She has fainted over the oar. It moves without her."
        if mine < 0.75 *''')
R('''        s["ship"] = "hand"
        dev["p_low"]''','''        s["ship"] = "hand"
        n = H.s.npcs.active.get((dev.get("occ") or ())[slot])
        if n is not None and n.d.get("ahold"):
            n.d["ahold"]["resist"] = 0.0                 # (nothing left in her hands to hold back)
        dev["p_low"]''')
R('''label="Grease her gasket", when=lambda c: "It runs easily." if c.v["grease"] else None),''','''label="Grease the oarlock", when=lambda c: "It runs easily." if c.v["grease"] else None,
                 tip="The same stroke for a tenth less of her."),''')
R('''"fields": [("strain", "Strain", "", "med.strain"), ("pull", "Pull", "", "fn:pull"),
                                                 ("energy", "Strength", "", "vit.energy")]},''','''"fields": [("strain", "Strain", "worn", "med.strain"), ("pull", "Pull", "pull", "fn:pull")]},''')
R('''x a greased gasket.''','''x a greased oarlock.''')
R('''# a greased gasket: the''','''# a greased oarlock: the''')
R('''         "pull": 0.0, "rate''','''         "pull": 0.0, "rate''',0)
open(p,'w').write(t)
