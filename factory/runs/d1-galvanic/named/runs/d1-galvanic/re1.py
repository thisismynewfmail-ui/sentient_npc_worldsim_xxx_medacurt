import os,re
R=os.environ["R"]; p=R+"/draft/sentient/hollow/dev_galvanic.py"; s=open(p).read()
# ---- header
s=s[:s.index("One rule each")]+'''One rule each, and everything else (the ledger, the panel, the tile, her mind) reads them:

    state(dev, slot, entry)   what a seat is to the string: "cell", "bridged" (empty, or by the player), "shunt", "eased"
    quality(entry)            a cell's quality: her stamina, less what strain takes over 0.5 (panel_math.galvanic_q)
    opener(ah)                does her will hold the string open?  (it drops for all eight)
    load(share, near, helped) how hard the string draws on her: a sharer's extra, a sharer's relief
    tire(strain, k, h)        strain after h game hours at that load, in closed form (tick, bg and exposure all use it)
    Line(H, hive, dev)        the eight of them as they are now: one reading, shared by whatever asks

Nothing here ever harms her'''+s[s.index("Nothing here ever harms her")+len("Nothing here ever harms her"):]
a=s.index("def by_seat(lst):"); b=s.index("def pace(strain):")
s=s[:a]+'''def quality(med, strain=None):
    g = med.get("grade")
    return PM.galvanic_q(f_(g.get("stamina"), 0.5) if isinstance(g, dict) else 0.5,
                         f_(med.get("strain")) if strain is None else strain)


def opener(ah):
    """Does she hold the string open (kindspec.will, flag open)?  Out of the world nobody's will is read: OPEN_BG is what
    it costs the string on the whole (Line.factor)."""
    return KS.will(ah, "open", OPEN_BG) > OPEN_AT


def load(share, near, helped):
    """How hard the string draws on her, 1.0 a cell alone.  share: her will to share, near: has she a neighbour on the
    string, helped: the sum of the neighbours' shares that fall to her as their weakest."""
    return max(0.0, 1.0 + (SHARE_K * share if near else 0.0) - SHARE_K * helped)


def warm_f(dev):
    """How warm the cushions are over the hive's setting, 0..1."""
    return max(0.0, min(1.0, (f_(P.dial(dev, "warm"), 34.0) - 34.0) / 4.0))


class Line:
    """The string as it is now, read once: seats (the ledger's entries by seat), med, kinds (state), live (the cells),
    q (their qualities), who (the seat whose will holds it open), up (it runs), share, help (seat -> the neighbour she
    helps), ease (what the warm cushions leave of the draw)."""
    __slots__ = ("hive", "dev", "seats", "med", "kinds", "live", "q", "on", "who", "up", "share", "help", "ease")

    def __init__(self, hive, dev, lst):
        self.hive, self.dev = hive, dev
        self.seats = seats = [None] * SEATS
        for e in lst or ():
            if 0 <= e["slot"] < SEATS:
                seats[e["slot"]] = e
        self.med = [(e["med"] or {}) if e else {} for e in seats]
        self.kinds = [state(dev, i, e) for i, e in enumerate(seats)]
        self.live = live = [i for i in range(SEATS) if self.kinds[i] == "cell"]
        self.q = [quality(self.med[i]) if self.kinds[i] == "cell" else 0.0 for i in range(SEATS)]
        self.on = ECO.running(dev)
        self.who = next((i for i in live if seats[i]["world"] and opener(seats[i]["ah"])), None)
        self.up = self.on and self.who is None and bool(live)
        self.share, self.help = [0.0] * SEATS, {}
        for i in live:
            near = [j for j in (i - 1, i + 1) if 0 <= j < SEATS and self.kinds[j] == "cell"]
            if near:
                e = seats[i]
                self.share[i] = KS.will(e["ah"] if e["world"] else None, "share", SHARE_BG)
                # the weaker neighbour: the lower quality, the more tired of equals
                self.help[i] = min(near, key=lambda j: (self.q[j], -f_(self.med[j].get("strain")), j))
        self.ease = 1.0 - WARM_K * warm_f(dev)

    def helpers(self, i):
        return [j for j, k in self.help.items() if k == i]

    def load(self, i, most=False):
        """The draw on seat i now, 0 off the string.  most: without what a neighbour may take off her - a promise the
        panel can keep whatever the others do."""
        if not self.up or self.kinds[i] != "cell":
            return 0.0
        return load(self.share[i], i in self.help, 0.0 if most else sum(self.share[j] for j in self.helpers(i))) * self.ease

    def drain(self, i):
        return self.load(i) * pace(f_(self.med[i].get("strain")))

    def factor(self):
        """What the current is multiplied by: the relays, the salt, the hive's rhythm - and, with none of them in the
        world, what their wills cost it on the whole."""
        nerve = max(0.0, min(1.0, f_(ECO.level(self.hive, "nerve", self.dev), 1.0)))
        f = (0.85 + 0.15 * nerve) * salt_f(self.dev) * f_(self.dev.get("mx"), 1.0)
        if self.live and not any(self.seats[i]["world"] for i in self.live):
            f *= 1.0 - OPEN_BG
        return f

    def output(self):
        """The string's power now, pu."""
        return PM.galvanic_power([self.q[i] for i in self.live]) * self.factor() if self.up else 0.0


'''+s[b:]
a=s.index("def yield_f("); b=s.index("# ====================================================================== the kind\n@register")
s=s[:a].rstrip()+"\n\n\n"+s[b:]
s=s.replace('''def running(dev):
    return ECO.running(dev)


''','')
a=s.index("    # ------------------------------------------------------------------ the ledger's hooks"); b=s.index("    def ease(self, H")
s=s[:a]+'''    def line(self, H, hive, dev):
        return Line(hive, dev, (ECO.occ_of(H, dev) or {}).get(dev.get("id")))

    # ------------------------------------------------------------------ the ledger's hooks
    def eco_power(self, hive, dev, occ_list):
        return Line(hive, dev, occ_list).output()

    def eco_units(self, hive, dev, res, occ_list):
        """Salt, water and heat are the string's, not a woman's; what it charges and what a restart costs are events."""
        if res == "power":
            return None
        ln = Line(hive, dev, occ_list)
        if res in ("lumen", "charge") or not ln.up:
            return 0.0
        return len(ln.live) / float(SEATS) * (1.0 - WARM_HEAT * warm_f(dev)) if res == "heat" else 1.0

    # ------------------------------------------------------------------ her body
    def _draw(self, ln, slot, med, h):
        """One woman, h game hours: strain up while she is a cell, down while she is not.  Returns her worked hours."""
        s0, k = f_(med.get("strain")), ln.load(slot)
        if k > 0.0:
            med["strain"], worked = tire(s0, k, h)
            return worked
        if s0 > 0.0:
            med["strain"] = max(0.0, s0 - REST_H * h)
        return 0.0

    def _shunt(self, H, dev, slot, nid, med):
        """Her cell lets go of her at 0.7 and stays so until she is out of the seat.  True the once."""
        if f_(med.get("strain")) < SHUNT - 1e-6 or place(dev, slot)["shunt"]:
            return False
        seat(dev, slot)["shunt"] = True
        med["strain"] = SHUNT
        H.devices.log(dev, "shunt", 1, name=first(H, nid))
        return True

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        ev = []
        ln, med, b = self.line(H, hive, dev), med_of(n), n.body
        worked = self._draw(ln, slot, med, dtc / GH)
        if worked > 0.0 and b.energy > ENERGY_FLOOR:
            b.energy = max(ENERGY_FLOOR, b.energy - ENERGY_H * worked)
        if self._shunt(H, dev, slot, n.id, med):
            ev.append("shunt")
        up, was = ln.on and ln.who is None, ah.get("up")
        if was is not None and bool(was) != up:
            ev.append("run" if up else "drop")
        ah["up"] = up
        # someone took part of her weight: told once a spell, not every second
        if ln.up and now - f_(ah.get("carry_t"), -1e9) > 2.0 * GH \\
                and any(ln.seats[j]["world"] and ln.share[j] > 0.3 for j in ln.helpers(slot)):
            ah["carry_t"] = round(now, 1)
            ev.append("carry")
            H.devices.log(dev, "share")
        if "shunt" in ev or "drop" in ev:
            self._show(H, hive, dev, 0.0)
            tell(H, dev, ROW["st"])
        return ev

'''+s[b:]
s=s.replace('''worked = self._draw(dev, self.seats(H, dev), slot, med, dtc / GH)''','''worked = self._draw(self.line(H, hive, dev), slot, med, dtc / GH)''')
a=s.index("        st, seats = dev.setdefault(\"st\", {}), self.seats(H, dev)"); b=s.index("    def work(self, H")
s=s[:a]+'''        st, pr, ln = dev.setdefault("st", {}), dev.setdefault("proc", {}), self.line(H, hive, dev)
        gen = ln.output()
        st["cur"] = round(min(1.0, gen / NOMINAL), 4)
        st["cells"] = sum(1 << i for i in ln.live if i != ln.who)
        st["br"] = sum(1 << i for i in range(SEATS) if ln.kinds[i] != "cell")
        st["open"] = 1 if ln.who is not None or not ln.on else 0
        st["q"] = [round(v, 1) for v in ln.q]
        pr["dl"] = [round(ln.drain(i), 2) for i in range(SEATS)]
        pr["kl"] = ln.kinds
        # a deck short of its bank eats the current before the pile sees it (the battery's cells are the economy's)
        full = min(1.0, gen / (NOMINAL * PILE_FULL_AT)) * min(1.0, f_(ECO.power_at(hive, dev), 1.0) / 0.6)
        v = f_(st.get("pile"))
        st["pile"] = min(full, v + PILE_IN * h) if v < full else max(full, v - PILE_OUT * h)
        return ln.who

'''+s[b:]
s=s.replace("if running(dev) or dev.get","if ECO.running(dev) or dev.get").replace('dev.get("broken") or running(dev)','dev.get("broken") or ECO.running(dev)')
a=s.index('        """What the string will still take of her up to her exit'); b=s.index("    def emergency(")
s=s[:a]+'''        """What the string will still take of her in the next game hour, or up to her exit if that is sooner - at most: no
        neighbour's help is counted on, so bridging one woman never makes another's promise worse."""
        ln = self.line(H, hive, dev)
        s0 = f_(ln.med[slot].get("strain"))
        h = min(1.0, P.horizon_s(H, hive, dev, slot, self, n, sm) / GH)
        s1, worked = tire(s0, ln.load(slot, most=True), h)
        return {"strain": s1 - s0, "energy": ENERGY_H * worked}

'''+s[b:]
a=s.index("    def lamp(self, H"); b=s.index("    # ------------------------------------------------------------------ the player's hand")
s=s[:a]+'''    def lamp(self, H, hive, dev):
        if not ECO.running(dev) or not any(dev.get("occ") or ()):
            return None
        if (dev.get("st") or {}).get("open"):
            return "open"
        return "tired" if "shunt" in ((dev.get("proc") or {}).get("kl") or ()) else None

    def vals(self, H, hive, dev, slot, n, sm):
        """What the predicates read.  The instruments read the board (board(c)): a tab's own, never all of them."""
        p = place(dev, slot) if slot is not None else FRESH
        return {"halted": not ECO.running(dev), "bridged": p["bridged"], "cover": p["cover"], "plate": p["plate"],
                "lifted": p["lifted"]}

'''+s[b:]
# ---- the board
a=s.index('WORD = {"cell"')
tail=s[a:]; s=s[:a].rstrip()+"\n"
board='''
# ====================================================================== the instruments
WORD = {"cell": "drawn on", "bridged": "bridged", "shunt": "shunted", "eased": "eased"}


def first(H, nid):
    try:
        return str(H.name_of(nid) or "someone").split()[0]
    except Exception:
        return "someone"


class Board:
    """The panel's readings of one Line, each made when a widget asks for it."""

    def __init__(self, c):
        self.H, self.dev, self.st = c.H, c.dev, c.dev.get("st") or {}
        self.ln = Line(c.hive, c.dev, (ECO.occ_of(c.H, c.dev) or {}).get(c.dev.get("id")))
        self.i = c.slot if isinstance(c.slot, int) and 0 <= c.slot < SEATS and self.ln.seats[c.slot] else None
        self.low = min(self.ln.live, key=lambda i: self.ln.q[i]) if self.ln.live else None

    def name(self, i):
        return first(self.H, self.ln.seats[i]["nid"])

    # ---- the string
    def power(self):
        return round(self.ln.output(), 4)

    def volts(self):
        return "%.1f" % (1.4 * len(self.ln.live)) if self.ln.up else "0"

    def amps(self):
        return "%.2f" % self.ln.q[self.low] if self.ln.up else "0"

    def weak(self):
        return self.name(self.low) if self.low is not None else "nobody"

    def lost(self):
        ln = self.ln
        return "%.2f" % (sum(ln.q[j] - ln.q[self.low] for j in ln.live) if ln.live else 0.0)

    def why(self):
        ln = self.ln
        if not ln.on:
            return "The knife-switch stands open."
        if ln.who is not None:
            return "%s holds her cell open: the light stops at seat %d." % (self.name(ln.who), ln.who + 1)
        if not ln.live:
            return "Nobody on it to draw from."
        if len(ln.live) == 1:
            return "One cell, and the current is hers alone."
        return "All %d wait for %s. The current is hers." % (len(ln.live), self.name(self.low))

    def series(self):
        return {"cells": [round(q, 2) for q in self.ln.q]}

    def light(self):
        ln, cur = self.ln, f_(self.st.get("cur"))
        stop = ln.who if ln.who is not None else SEATS if ln.on else 0
        return [round(cur if ln.up else 0.15, 2) if j < stop and ln.live else 0.0 for j in range(SEATS)]

    def plates(self):
        return [0.0 if k == "cell" else 1.0 for k in self.ln.kinds]

    def flow(self):
        cur, pile = round(f_(self.st.get("cur")), 2), f_(self.st.get("pile"))
        return {"e": {"s": round(salt_f(self.dev), 2) if self.ln.up else 0.0, "a": cur, "b": cur,
                      "c": round(min(1.0, pile), 2), "d": cur},
                "n": {"shells": 0 if self.ln.up else 2, "switch": 0 if self.ln.on else 2, "pile": 0 if pile >= TAP_AT else 1}}

    def ahead(self):
        """The string's power over the next twelve hours if nobody is moved: the taper is the curve's fall."""
        ln, f, out = self.ln, self.ln.factor(), []
        rows = [(ln.med[i], f_(ln.med[i].get("strain")), ln.load(i)) for i in ln.live] if ln.up else []
        for h in range(0, 13, 2):
            out.append([h, round(PM.galvanic_power([quality(m, tire(s, k, float(h))[0]) for m, s, k in rows]) * f, 3)])
        return {"pts": out, "now": 0}

    def sat(self):
        ln = self.ln
        return [{"i": str(j + 1), "who": self.name(j), "q": "%.2f" % ln.q[j], "d": "%.2f" % ln.drain(j),
                 "s": "holds it open" if j == ln.who else WORD[ln.kinds[j]]} for j in range(SEATS) if ln.seats[j]]

    def salt(self):
        return round(salt_f(self.dev), 2)

    def relay(self):
        return round(0.85 + 0.15 * f_(ECO.level(self.ln.hive, "nerve", self.dev), 1.0), 2)

    def beat(self):
        return round(f_(self.dev.get("mx"), 1.0), 2)

    # ---- her
    def strain(self):
        return round(f_(self.ln.med[self.i].get("strain")), 3) if self.i is not None else 0.0

    def drain(self):
        return round(self.ln.drain(self.i), 3) if self.i is not None else 0.0

    def quality(self):
        return round(self.ln.q[self.i], 3) if self.i is not None else 0.0

    def carries(self):
        return round(self.ln.share[self.i], 2) if self.i is not None else 0.0

    def cell(self):
        return self.ln.kinds[self.i] if self.i is not None else "bridged"

    def gives(self):
        ln = self.ln
        return "%.1f" % (100.0 * CELL * ln.q[self.low]) if self.i in ln.live and ln.up else "0"

    def wave(self):
        d = self.drain()
        return {"hz": round(0.25 + 0.5 * d, 2), "amp": round(min(1.0, d) * 0.8, 2), "ph0": 0.0}

    def word(self):
        i, ln = self.i, self.ln
        if i is None:
            return "Nobody sits here: a bypass plate closes the string across the seat."
        k = ln.kinds[i]
        if k == "bridged":
            return "The string runs past her. It takes nothing from her now."
        if k == "shunt":
            return "She had no more to give, and her cell let go of her."
        if k == "eased":
            return "Her body is failing: the string leaves her alone."
        if ln.who == i:
            return "She holds her cell open, and the whole string stands dark because of it."
        if not ln.up:
            return "The string is open. Nothing is drawn from her."
        if ln.share[i] > 0.3:
            return "She leans toward %s and takes part of her weight." % self.name(ln.help[i])
        kind = [j for j in ln.helpers(i) if ln.share[j] > 0.3]
        if kind:
            return "%s is taking part of her weight." % self.name(kind[0])
        s = f_(ln.med[i].get("strain"))
        if s >= TAPER:
            return "She is nearly spent: the draw tapers, and lets go of her at 0.7."
        return "At this draw she tires in %s." % T.held_words((TAPER - s) / (STRAIN_H * max(1e-6, ln.drain(i))) * GH)


def board(name):
    """A widget's source: one Board a pass of values, kept on the pass's own context."""
    def src(c):
        b = c.__dict__.get("_board")
        if b is None or b.i != c.slot and c.slot is not None and b.ln.seats[c.slot]:
            b = c._board = Board(c)
        return getattr(b, name)()
    return src


def of_seat(key):
    """A slotmap field: what the last beat left of the seat (proc)."""
    def src(c):
        v = (c.dev.get("proc") or {}).get(key)
        return v[c.slot] if isinstance(v, list) and isinstance(c.slot, int) and c.slot < len(v) else None
    return src
'''
# the board must stand before the class (its table reads it)
k=s.index("# ====================================================================== the kind\n@register")
s=s[:k]+board.lstrip("\n")+"\n\n"+s[k:]
names=dict(power="power",strain="strain",drain="drain",q="quality",helps="carries",wave="wave",word="word",mine="cell",gives="gives",series="series",light="light",plates="plates",why="why",volts="volts",amps="amps",weak="weak",lost="lost",flow="flow",ahead="ahead",sat="sat",salt="salt",relay="relay",beat="beat")
def f(m):
    n=m.group(1)
    return 'board("%s")'%names[n] if n in names else m.group(0)
s=re.sub(r'"fn:([a-z]+)"',f,s)
a=s.index('                 "fields": [("q",'); b=s.index('        states={"open"')
s=s[:a]+'''                 "fields": [("q", "Quality", "", lambda c: ((c.dev.get("st") or {}).get("q") or [0.0] * SEATS)[c.slot]),
                            ("d", "Drain", "", of_seat("dl")), ("b", "Cushion", "", "p.warm"),
                            ("c", "Cell", "", lambda c: WORD.get(of_seat("kl")(c), "drawn on"))]},
'''+s[b:]
open(p,"w").write(s.rstrip()+"\n")
