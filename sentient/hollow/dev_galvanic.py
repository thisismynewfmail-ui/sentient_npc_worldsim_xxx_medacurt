"""The Galvanic String (kspec/galvanic.py; economy_minds.md 2.5.1, controls.md 4.3.1): eight women in series, forearms on
sealed brine cushions, and the deck's power runs as strongly as the most tired of them.

One rule each, and everything else (the ledger, the panel, the tile, her mind) reads them:

    state(dev, slot, entry)   what a seat is to the string: "cell", "bridged" (empty, or by the player), "shunt", "eased"
    quality(entry)            a cell's quality: her stamina, less what strain takes over 0.5 (panel_math.galvanic_q)
    opener(ah)                does her will hold the string open?  (it drops for all eight)
    sharer(ah)                how much of her weakest neighbour's weight she takes on
    load(share, near, helped) how hard the string draws on her: a sharer's extra, a sharer's relief
    tire(strain, k, h)        strain after h game hours at that load, in closed form (tick, bg and exposure all use it)
    Line(H, hive, dev)        the eight of them as they are now: one reading, shared by whatever asks

Nothing here ever harms her: the string tires her (strain, energy), tapers over strain 0.5 and lets go of her by itself
at 0.7.  The current is never felt - the brine is sealed, her sleeves are dry.  The deck's bands, the battery and the
black start are the economy's (economy.py): this kind only closes, opens, shunts and tires."""
import math

from ..core import errors
from . import cantor as CANTOR
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from .dev_basic import DIRS, from_spec
from .dev_cradle import f_, fx, has_caste, med_of, sm_med, tell, unseen
from .devices import Kind, hive_hand, register, yaw_of
from .kspec.galvanic import ROW
from .panel import Alarm, Cos, Dial, Seq, Step, Verb
from .panel import Wd as W

GH = KS.GAME_HOUR
SEAT_H, SEAT_FWD = 0.64, 0.16                    # her seat: over the floor, and before the middle of its cell (m)
SEATS = 8
CELL = ROW["makes"]["power"]
STRAIN_H = ROW["med"]["strain"]["in"]           # strain a game hour, under the taper
ENERGY_H = -ROW["med"]["body.energy"]["in"]     # her body's energy a game hour
ENERGY_FLOOR = 0.1                              # the string leaves her this much (her exit is at 0.12)
TAPER, SHUNT = 0.5, ROW["med"]["strain"]["cap"]
TAPER_K = 0.75                                  # at the shunt it draws a quarter of what it drew at the taper
REST_H = 0.02                                   # strain she loses a game hour off the string
STAY = 0.02                                     # how much worse off the other neighbour must be before a sharer turns to her
SHARE_K = 0.2                                   # 2.5.1: a sharer takes a fifth of her neighbour's rate
OPEN_AT = 0.5
WARM_K = 0.2                                    # fully warmed cushions ease the drain by a fifth ...
WARM_HEAT = 0.5                                 # ... and keep half of the string's waste heat
SHARE_BG, OPEN_BG = ROW["mind"]["bg"]["share"], ROW["mind"]["bg"]["open"]
NOMINAL = CELL * SEATS                          # a perfect string's power: st.cur's 1.0
PILE_IN, PILE_OUT = 0.5, 4.0                    # the pile's charge a game hour: filling, and draining when it drops
PILE_FULL_AT = 0.6                              # the share of a perfect string's current that fills it
TAP_AT, TAP_TAKES = 0.25, 0.25
SPARK, SELF_H = 0.2, 6.0                        # charge a restart; without it the pile seeds itself after so long
BRINE_UP = 0.3
DRY_AT, WET_AT = 0.05, 0.3                      # the share of its water under which the gutters fall dry, and over which they wet again
REST_E = ENERGY_H * SEATS / 24.0                # energy a woman gets back a game hour once she is out: eight hours' work is a day's debt
QUIET_H = 1.0                                   # the string stays dark this long after a refuser is bridged or let go
OWED_MAX = 32                                   # women let out unseen whose tiredness is still to be told to their bodies
UNSEEN_H = {c["job"]: c["unseen_h"] for c in ROW["chores"]}
FRESH = {"cover": 0, "plate": 0, "bridged": False, "lifted": False, "shunt": False, "away_h": 0.0}


# ====================================================================== the rules
def place(dev, slot):
    """A seat's own record for reading: a copy, with defaults."""
    return dict(FRESH, **P._place(dev, slot))


def seat(dev, slot):
    """A seat's own record for writing."""
    s = dev.setdefault("proc", {}).setdefault("s", [])
    while len(s) <= slot:
        s.append(dict(FRESH))
    return s[slot]


def side(dev, slot):
    """Which neighbour she was helping at the last beat: 1 one seat up the row, -1 one down, 0 neither (dev.proc.to, a sign a seat)."""
    to = (dev.get("proc") or {}).get("to")
    return {">": 1, "<": -1}.get(to[slot], 0) if isinstance(to, str) and 0 <= slot < len(to) else 0


def state(dev, slot, e):
    if e is None:
        return "bridged"
    p = P._place(dev, slot)
    if p.get("bridged"):
        return "bridged"
    if p.get("shunt") or f_((e["med"] or {}).get("strain")) >= SHUNT - 1e-9:
        return "shunt"
    return "eased" if e.get("failing") else "cell"


def quality(med, strain=None):
    g = med.get("grade")
    return PM.galvanic_q(f_(g.get("stamina"), 0.5) if isinstance(g, dict) else 0.5,
                         f_(med.get("strain")) if strain is None else strain)


def opener(ah):
    """Does she hold the string open (kindspec.will, flag open)?  Out of the world nobody's will is read: OPEN_BG is what
    it costs the string on the whole (Line.factor)."""
    return KS.will(ah, "open", OPEN_BG) > OPEN_AT


def sharer(ah):
    """How much of a neighbour's weight she takes on (kindspec.will, flag share); out of the world SHARE_BG on the whole."""
    return KS.will(ah, "share", SHARE_BG)


def load(share, near, helped):
    """How hard the string draws on her, 1.0 a cell alone.  share: her will to share, near: has she a neighbour on the
    string, helped: the sum of the neighbours' shares that fall to her as their weakest."""
    return max(0.0, 1.0 + (SHARE_K * share if near else 0.0) - SHARE_K * helped)


def warm_f(dev):
    """How warm the cushions are over the hive's setting, 0..1."""
    return max(0.0, min(1.0, (f_(P.dial(dev, "warm"), 34.0) - 34.0) / 4.0))


class Line:
    """The string as it is now, read once: seats (the ledger's entries by seat), med, kinds (state), live (the cells),
    q (their qualities), opens (every seat whose will holds it open; who: the first of them), up (it runs), share, help (seat -> whom she
    helps), ease (what the warm cushions leave of the draw), wet, dry (the gutters: what the cisterns leave them, and
    whether that is too little for the string to run at all)."""
    __slots__ = ("hive", "dev", "seats", "med", "kinds", "live", "q", "on", "opens", "who", "up", "share", "help", "ease",
                 "loads", "fac", "wet", "dry", "got")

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
        self.opens = [i for i in live if seats[i]["world"] and opener(seats[i]["ah"])]
        self.who = self.opens[0] if self.opens else None
        self.wet = water_f(dev)
        self.dry = self.wet < (WET_AT if (dev.get("proc") or {}).get("dry") is True else DRY_AT)
        self.up = self.closed() and not self.dry
        self.share, self.help, self.got = [0.0] * SEATS, {}, [0.0] * SEATS       # (got: what her neighbours take off each)
        for i in live:
            near = [j for j in (i - 1, i + 1) if 0 <= j < SEATS and self.kinds[j] == "cell"]
            if near:
                e = seats[i]
                self.share[i] = sharer(e["ah"] if e["world"] else None)
                if e["world"]:
                    near = [self.weaker(near, i + side(dev, i))]
                self.help[i] = near       # (out of the world: both by halves, so a day in one step is a day in seconds)
                for j in near:
                    self.got[j] += self.share[i] / len(near)
        self.ease = 1.0 - WARM_K * warm_f(dev)
        self.loads = self.fac = None                    # (made once, when first asked for)

    def weaker(self, near, was):
        """Whom of the seats `near` a sharer helps: the lower quality, of equals the more tired - and she stays with the one she
        helped before (was) until another is plainly worse off than her."""
        tired = lambda j: f_(self.med[j].get("strain"))
        j = min(near, key=lambda j: (self.q[j], -tired(j), j))
        return was if was in near and self.q[was] - self.q[j] <= STAY and tired(j) - tired(was) <= STAY else j

    def closed(self):
        """Would it run, had it water?  (The dry string still asks for its water: that is how it gets any again.)"""
        return self.on and self.who is None and bool(self.live) and not self.quiet()

    def quiet(self):
        """Is it still dark after a refusal?  Whoever bridges or frees the woman who holds it open does not close it on the
        other seven by that (no hand of the player's ever puts anyone back in circuit): it finds itself QUIET_H later."""
        return f_((self.dev.get("proc") or {}).get("quiet")) > 0.0

    def helpers(self, i):
        return [j for j, near in self.help.items() if i in near]

    def load(self, i, most=False):
        """The draw on seat i now, 0 off the string.  most: without what a neighbour may take off her, and as if nobody held
        it open - a promise the panel can keep whatever the others do."""
        if not (self.on if most else self.up) or self.kinds[i] != "cell":
            return 0.0
        return load(self.share[i], i in self.help, 0.0 if most else self.got[i]) * self.ease

    def drain(self, i):
        return self.load(i) * pace(f_(self.med[i].get("strain")))

    def factor(self):
        """What the current is multiplied by: the relays, the salt, the gutters' water, the hive's rhythm - and, with none of them in the
        world, what their wills cost it on the whole."""
        if self.fac is not None:
            return self.fac
        nerve = max(0.0, min(1.0, f_(ECO.level(self.hive, "nerve", self.dev), 1.0)))
        f = (0.85 + 0.15 * nerve) * salt_f(self.dev) * self.wet * f_(self.dev.get("mx"), 1.0)
        if self.live and not any(self.seats[i]["world"] for i in self.live):
            f *= 1.0 - OPEN_BG
        self.fac = f
        return f

    def output(self, h=0.0):
        """The string's power now, or h game hours on if nobody is moved (whoever is spent by then is off it), pu."""
        if not self.up:
            return 0.0
        q = [self.q[i] for i in self.live]
        if h > 0.0:
            if self.loads is None:
                self.loads = [self.load(i) for i in self.live]
            s = [(self.med[i], tire(f_(self.med[i].get("strain")), k, h)[0]) for i, k in zip(self.live, self.loads)]
            q = [quality(m, x) for m, x in s if x < SHUNT - 1e-6]
        return PM.galvanic_power(q) * self.factor()


def pace(strain):
    """The taper: 1 under strain 0.5, down to a quarter at the shunt."""
    return 1.0 - TAPER_K * max(0.0, min(1.0, (strain - TAPER) / (SHUNT - TAPER)))


def tire(strain, k, h):
    """(strain, worked hours) after h game hours at load k: linear to 0.5, then the taper's exponential, then the shunt
    at 0.7.  Worked hours: the integral of k x pace - what her energy pays for.  Closed form: a day in one step is a day
    in seconds."""
    if k <= 0.0 or h <= 0.0 or strain >= SHUNT:
        return strain, 0.0
    s0, r = strain, STRAIN_H * k
    if strain < TAPER:
        t = min(h, (TAPER - strain) / r)
        strain += r * t
        h -= t
    if h > 0.0:
        w = (SHUNT - TAPER) / TAPER_K
        y = 1.0 - (strain - TAPER) / w
        strain = min(SHUNT, TAPER + w * (1.0 - y * math.exp(-r * h / w)))
    return strain, (strain - s0) / STRAIN_H


def lasts(strain, k):
    """Game hours until her cell lets go of her at load k (tire's time to the shunt)."""
    r = STRAIN_H * k
    w = (SHUNT - TAPER) / TAPER_K
    left = 1.0 - max(0.0, strain - TAPER) / w           # (the taper's pace where she is on it; 1 - TAPER_K at the shunt)
    return max(0.0, TAPER - strain) / r + w / r * math.log(left / (1.0 - TAPER_K))


def water_f(dev):
    """The share of its water the cisterns leave the string (they serve it only over their reserve)."""
    return max(0.0, min(1.0, f_((dev.get("sat") or {}).get("water"), 1.0)))


def catches(hive, dev):
    """Would the string catch if a Wright threw the switch now?  It takes a spark of the hive's charge, or the six dark
    hours in which the pile seeds itself (work: proc.seeded).  The row's chore asks the same."""
    return not ECO.is_v2(hive) or f_(ECO.level(hive, "charge")) >= SPARK or (dev.get("proc") or {}).get("seeded") is True


def salt_f(dev):
    return 0.7 + 0.3 * max(0.0, min(1.0, f_((dev.get("sat") or {}).get("salt"), 1.0)))


# ====================================================================== the instruments
WORD = {"cell": "drawn on", "bridged": "bridged", "shunt": "shunted", "eased": "eased"}


def first(H, nid):
    try:
        return str(H.name_of(nid) or "someone").split()[0]
    except Exception:
        return "someone"


def names(l):
    l = l[:2] + ["%d others" % (len(l) - 2)] if len(l) > 3 else l
    return l[0] if len(l) == 1 else "%s and %s" % (", ".join(l[:-1]), l[-1])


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
            if len(ln.opens) > 1:
                return "%s hold their cells open: the light stops at seat %d." % (names([self.name(i) for i in ln.opens]), ln.who + 1)
            return "%s holds her cell open: the light stops at seat %d." % (self.name(ln.who), ln.who + 1)
        if ln.dry:
            return "The gutters are dry. The cisterns keep what they have left for drinking, and the string stands."
        if ln.quiet():
            return "It lies dark after a refusal. It will find itself again within the hour."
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
        return {"e": {"s": round(self.ln.wet, 2) if self.ln.closed() else 0.0, "a": cur, "b": cur,
                      "c": round(min(1.0, pile), 2), "d": cur},
                "n": {"shells": 0 if self.ln.up else 2, "switch": 0 if self.ln.on else 2, "pile": 0 if pile >= TAP_AT else 1}}

    def ahead(self):
        """The string's power over the next twelve hours if nobody is moved: the taper is the curve's fall."""
        return {"pts": [[h, round(self.ln.output(float(h)), 3)] for h in range(0, 13, 3)], "now": 0}

    def sat(self):
        ln = self.ln
        return [{"i": str(j + 1), "who": self.name(j), "q": "%.2f" % ln.q[j], "d": "%.2f" % ln.drain(j),
                 "s": "holds it open" if j in ln.opens else WORD[ln.kinds[j]]} for j in range(SEATS) if ln.seats[j]]

    def salt(self):
        return round(salt_f(self.dev), 2)

    def water(self):
        return round(self.ln.wet, 2)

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
        if i in ln.opens and len(ln.opens) > 1:
            return "She holds her cell open, and so does %s. The whole string stands dark because of them." % names(
                [self.name(j) for j in ln.opens if j != i])
        if i in ln.opens:
            return "She holds her cell open, and the whole string stands dark because of it."
        if not ln.up:
            return "The string is open. Nothing is drawn from her."
        if ln.share[i] > 0.3:
            return "She leans toward %s and takes part of her weight." % self.name(ln.help[i][0])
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


def weighs(c):
    """The load on her: what is drawn from her now, weighed by how tired she already is.  Rested and drawn on in full it
    is 0.3 (light), at the taper 0.8 (heavy); eased, shunted or on a dead string it is nearly nothing."""
    d = of_seat("dl")(c)
    d = 1.0 if d is None else d                         # (just put in: before the string's first beat)
    med = (c.sm or {}).get("med") if isinstance(c.sm, dict) else None
    return d * (0.3 + 0.7 * min(1.0, f_((med or {}).get("strain")) / SHUNT))


# ====================================================================== the kind
@register
@from_spec
class Galvanic(Kind):
    kind = "galvanic"

    def st0(self, dev):
        return {"on": True, "cur": 0.0, "cells": 0, "br": (1 << SEATS) - 1, "open": 0, "pile": 0.0, "q": [0.0] * SEATS}

    def body_at(self, dev, slot, n=None):
        """On her seat's surface: over its block's 0.625 m, a little before the cell's middle so that her shins hang clear
        of it (pose_galvanic.js SEAT is the same)."""
        sc = dev.get("sc")
        if isinstance(sc, list) and 0 <= slot < len(sc):
            c = sc[slot]
            f = int(c[3] if len(c) > 3 else dev.get("f", 0)) & 3
        else:                                            # (no plan of its places: the row about its block)
            f = int(dev.get("f", 0)) & 3
            a, side, off = dev["a"], DIRS[(f + 1) & 3], 2 * slot - (SEATS - 1)
            c = [a[0] + side[0] * off, a[1], a[2] + side[1] * off]
        return [c[0] + 0.5 + DIRS[f][0] * SEAT_FWD, c[1] + SEAT_H, c[2] + 0.5 + DIRS[f][1] * SEAT_FWD], yaw_of(f)

    def line(self, H, hive, dev):
        return Line(hive, dev, (ECO.occ_of(H, dev) or {}).get(dev.get("id")))

    # ------------------------------------------------------------------ the ledger's hooks
    def eco_power(self, hive, dev, occ_list):
        return Line(hive, dev, occ_list).output()

    def eco_units(self, hive, dev, res, occ_list):
        """Salt, water and heat are the string's, not a woman's; what it charges and what a restart costs are events."""
        if res == "power":
            return None
        ln = Line(hive, dev, occ_list)
        if res == "water":
            return 1.0 if ln.closed() else 0.0
        if res in ("lumen", "charge") or not ln.up:
            return 0.0
        return len(ln.live) / float(SEATS) * (1.0 - WARM_HEAT * warm_f(dev)) if res == "heat" else 1.0

    # ------------------------------------------------------------------ her body
    def _draw(self, k, med, h):
        """One woman, h game hours at load k: strain up while she is a cell, down while she is not - and for what is left
        of the step once her cell has let go of her.  Returns (her worked hours, did it let go)."""
        s0 = f_(med.get("strain"))
        if k > 0.0 and s0 < SHUNT:
            med["strain"], worked = tire(s0, k, h)
            spent = med["strain"] >= SHUNT - 1e-6
            if spent:
                med["strain"] = SHUNT - REST_H * max(0.0, h - lasts(s0, k))
            return worked, spent
        if s0 > 0.0:
            med["strain"] = max(0.0, s0 - REST_H * h)
        return 0.0, s0 >= SHUNT - 1e-6

    def _shunt(self, H, dev, slot, nid, spent):
        """Her cell lets go of her at 0.7 and stays so until she is out of the seat.  True the once."""
        if not spent or place(dev, slot)["shunt"]:
            return False
        seat(dev, slot)["shunt"] = True
        H.devices.log(dev, "shunt", 1, name=first(H, nid))
        return True

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        ev = []
        ln, med, b = self.line(H, hive, dev), med_of(n), n.body
        worked, spent = self._draw(ln.load(slot), med, dtc / GH)
        if worked > 0.0 and b.energy > ENERGY_FLOOR:
            b.energy = max(ENERGY_FLOOR, b.energy - ENERGY_H * worked)
        if self._shunt(H, dev, slot, n.id, spent):
            ev.append("shunt")
        up, was = ln.on and ln.who is None and not ln.quiet() and not ln.dry, ah.get("up")
        if was is not None and bool(was) != up and not (ln.kinds[slot] == "cell" and opener(ah)):
            # (never a word to a woman who holds it open: the quiet is her own doing, and "drop" would have her look up at
            #  the dark cord - out of the very mode she refuses in, so that her refusal ended itself a second after it began)
            ev.append("run" if up else "drop")
        ah["up"] = up
        # someone took part of her weight: told once a spell, not every second
        if ln.up and now - f_(ah.get("carry_t"), -1e9) > 2.0 * GH \
                and any(ln.seats[j]["world"] and ln.share[j] > 0.3 for j in ln.helpers(slot)):
            ah["carry_t"] = round(now, 1)
            ev.append("carry")
            H.devices.log(dev, "share")
        if "shunt" in ev or "drop" in ev:
            self._show(H, hive, dev, 0.0)
            tell(H, dev, ROW["st"])
        return ev

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        ah["up"] = None                                  # (no cell while she is eased: neither a drop nor a run to her)
        med = med_of(n)
        med["strain"] = max(0.0, f_(med.get("strain")) - REST_H * dtc / GH)
        return []

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med, pr = sm_med(sm), dev.get("proc") or {}
        # the loads of this step, as the string stood when it began: whoever is reckoned first is not off it for the rest
        ld = pr.get("ld") if f_(pr.get("ldt"), -1.0) >= now - 0.01 else None
        worked, spent = self._draw(ld[slot] if ld else self.line(H, hive, dev).load(slot), med, dtc / GH)
        if worked > 0.0:
            p = seat(dev, slot)
            p["away_h"] = f_(p.get("away_h")) + worked
        self._shunt(H, dev, slot, nid, spent)
        self._show(H, hive, dev, 0.0)

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        """Back in the world: her strain from the mirror, and the energy those hours cost her body."""
        super().catch_up(H, hive, dev, slot, n, ah, dtc, now)
        worked = place(dev, slot)["away_h"]
        if worked > 0.0:
            seat(dev, slot)["away_h"] = 0.0
            n.body.energy = max(min(n.body.energy, ENERGY_FLOOR), n.body.energy - ENERGY_H * worked)
        ah["up"] = None

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        seat(dev, slot).update(FRESH)
        ah.update(up=None, carry_t=now - GH)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        pr = dev.setdefault("proc", {})
        if pr.get("opener") == nid:
            pr["quiet"] = QUIET_H
        worked = f_(place(dev, slot)["away_h"])
        if worked > 0.0 and nid and how != "death":
            self._owe(pr, nid, ENERGY_H * worked, H.now())
        seat(dev, slot).update(FRESH)
        self._show(H, hive, dev, 0.0, gone=slot)

    # A woman let out while nobody saw her: her record holds her body as it was when she was last in the world, and no hook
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
    def _show(self, H, hive, dev, h, gone=None):
        """What the tile shows, from what is true now (gone: the seat being left); the pile over h game hours."""
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        ln = Line(hive, dev, [e for e in (ECO.occ_of(H, dev) or {}).get(dev.get("id")) or () if e["slot"] != gone])
        gen = ln.output()
        st["cur"] = round(min(1.0, gen / NOMINAL), 4)
        st["cells"] = sum(1 << i for i in ln.live if i not in ln.opens)
        st["br"] = sum(1 << i for i in range(SEATS) if ln.kinds[i] != "cell")
        st["open"] = 1 if ln.who is not None or not ln.on or ln.quiet() or ln.dry else 0
        st["q"] = [round(v, 1) for v in ln.q]
        pr["dl"] = [round(ln.drain(i), 2) for i in range(SEATS)]
        pr["kl"] = ln.kinds
        pr["to"] = "".join("." if len(ln.help.get(i) or ()) != 1 else ">" if ln.help[i][0] > i else "<" for i in range(SEATS))
        # a deck short of its bank eats the current before the pile sees it (the battery's cells are the economy's)
        top = min(1.0, f_(ECO.power_at(hive, dev), 1.0) / 0.6) / (NOMINAL * PILE_FULL_AT)
        v, k = f_(st.get("pile")), 1 if h <= 0.1 else min(96, int(h * 4.0) + 1)
        for j in range(k):
            if k > 1:                       # (a long step, out of the world: along the way her strain will go)
                gen = ln.output((j + 1) * h / k)
            full = min(1.0, gen * top)
            v = min(full, v + PILE_IN * h / k) if v < full else max(full, v - PILE_OUT * h / k)
        st["pile"] = v
        return ln

    def work(self, H, hive, dev, dtc, now):
        pr = dev.setdefault("proc", {})
        if f_(pr.get("quiet")) > 0.0:
            pr["quiet"] = max(0.0, f_(pr["quiet"]) - dtc / GH)
        self._settle(H, pr, now)
        ln = self._show(H, hive, dev, dtc / GH)
        pr["dry"] = ln.dry
        who, pr["ld"], pr["ldt"] = ln.who, [round(ln.load(i), 6) for i in range(SEATS)], round(now, 3)
        nid = (dev.get("occ") or [None] * SEATS)[who] if who is not None else None
        if nid != pr.get("opener"):
            pr["opener"] = nid
            if nid:
                H.devices.log(dev, "open", 1, n=who + 1)
                CANTOR.note(hive, nid, "open", now=now)
                fx(H, {"t": "fx", "kind": "hollow_arc", "pos": P._dev_pos(dev), "id": dev["id"]}, dev["a"])
        if ECO.running(dev) or dev.get("broken"):
            pr.pop("halt_t", None)
            pr.pop("seeded", None)
        else:
            t0 = pr.setdefault("halt_t", round(now - dtc, 1))
            pr["seeded"] = now - f_(t0) >= SELF_H * GH
            if now - t0 >= UNSEEN_H["restart"] * GH and unseen(H, dev) and has_caste(H, hive, "wright"):
                self.restart(H, hive, dev, "hive", push=False)
        return self._moved(dev)

    @staticmethod
    def _moved(dev):
        from .devices import stepped
        return stepped(dev, ROW["st"])

    # ------------------------------------------------------------------ the hive's hands
    def restart(self, H, hive, dev, by=None, push=True):
        """The knife-switch thrown home: a spark of the hive's charge, or - with none to be had - what the pile gathers by
        itself in six hours, so a hive without an Ignition Wheel is slow to restart and never stuck."""
        try:
            if not hive_hand(H, hive, by) or dev.get("broken") or ECO.running(dev):
                return False
            pr = dev.setdefault("proc", {})
            if not catches(hive, dev):
                return False
            if ECO.is_v2(hive) and f_(ECO.level(hive, "charge")) >= SPARK:
                ECO.draw_line(hive, "charge", SPARK)
            ECO.resume(dev, by, hive=hive)
            pr.pop("halt_t", None)
            pr.pop("seeded", None)
            H.devices.log(dev, "restart")
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: restarting the string", who=(dev or {}).get("id"))
            return False

    def brine(self, H, hive, dev, by=None):
        """Fresh brine for the gutters and the hive's line (its salt and water are the chore's needs)."""
        if not hive_hand(H, hive, by) or not ECO.is_v2(hive) or f_(ECO.level(hive, "brine")) >= 0.5:
            return False
        ECO.put(hive, "brine", BRINE_UP)
        H.devices.log(dev, "brine")
        return True

    def retune(self, H, hive, dev, by):
        """A service puts the cushions back to the hive's setting and finds the player's metal in the bypasses."""
        if not hive_hand(H, hive, by):
            return False
        moved = super().retune(H, hive, dev, by)
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid and any(place(dev, i)[k] for k in ("cover", "plate", "bridged")):
                seat(dev, i).update(cover=0, plate=0, bridged=False, lifted=False)
                moved = True
        return moved

    # ------------------------------------------------------------------ what the panel and the snapshot read
    def snap(self, H, dev, slot, n, ah):
        """drn: how far down she has slumped (her strain); up: the light runs past her; op: she has her hands off the plates
        (her own will, or the player lifted them); to: the neighbour whose weight she takes, one seat up (1) or down (-1)."""
        s = f_((n.d.get("med") or {}).get("strain")) if n is not None else 0.0
        return {"drn": round(min(1.0, s / SHUNT), 2), "up": 1 if (dev.get("st") or {}).get("cur") else 0,
                "op": 1 if opener(ah) or place(dev, slot)["lifted"] else 0,
                "to": side(dev, slot)}

    def exposure(self, H, hive, dev, slot, n, sm):
        """What the string will still take of her in the next game hour, or up to her exit if that is sooner - at most: no
        neighbour's help and no neighbour's refusal is counted on (both pass), so nothing done for one woman makes another's
        promise worse."""
        ln = self.line(H, hive, dev)
        s0 = f_(ln.med[slot].get("strain"))
        h = min(1.0, P.horizon_s(H, hive, dev, slot, self, n, sm) / GH)
        s1, worked = tire(s0, ln.load(slot, most=True), h)
        return {"strain": s1 - s0, "energy": ENERGY_H * worked}

    def emergency(self, H, hive, dev, slot):
        seat(dev, slot).update(cover=0, plate=1, bridged=True, lifted=True)

    def lamp(self, H, hive, dev):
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

    # ------------------------------------------------------------------ the player's hand
    def do_cover(self, H, hive, dev, slot, arg, by, conn):
        seat(dev, slot)["cover"] = 1

    def do_lay(self, H, hive, dev, slot, arg, by, conn):
        seat(dev, slot)["plate"] = 1

    def do_closec(self, H, hive, dev, slot, arg, by, conn):
        if (dev.get("proc") or {}).get("opener") == dev["occ"][slot]:
            dev["proc"]["quiet"] = QUIET_H
        seat(dev, slot).update(cover=0, bridged=True)
        H.devices.log(dev, "bridged", n=slot + 1)
        self._show(H, hive, dev, 0.0)

    def do_lift(self, H, hive, dev, slot, arg, by, conn):
        seat(dev, slot)["lifted"] = True

    def do_open(self, H, hive, dev, slot, arg, by, conn):
        dev["st"].update(pile=0.0, cur=0.0, open=1)       # (the pile spends itself down its own rod, into the floor)
        H.devices.log(dev, "thrown", 2)
        fx(H, {"t": "fx", "kind": "hollow_arc", "pos": P._dev_pos(dev), "id": dev["id"]}, dev["a"])

    def do_tap(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["pile"] = max(0.0, f_(dev["st"].get("pile")) - TAP_TAKES)

    # ------------------------------------------------------------------ her mind
    def scores(self, c, d, cm, now):
        """Who holds up her neighbour, who breaks the line, who goes under."""
        near = [f for f in c["fel"] if f[1] <= 2.6]             # (the shells hide the seats: she may only guess who sits there)
        kin = max([1.0 if f[2] else 0.0 for f in near] or [0.0])
        tie = max(c["ties"][1], 0.7 * kin)
        worn = c["strain"]
        return {"share": (0.15 if near else 0.0) + 0.5 * c["kind"] + 0.4 * tie - 0.3 * c["quell"] - 0.6 * max(0.0, worn - 0.4),
                "slump": 1.3 * max(0.0, worn - 0.3) + 0.5 * (1.0 - c["energy"]) + 0.3 * d["numb"],
                "open": 0.8 * d["resist"] + 0.2 * c["courage"] - 0.3 * tie,
                "watch": d["watch"] + 0.1 + 0.15 * c["intellectual"]}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        w = n.d.get("hollow_where")
        s = c["strain"]
        if s > 0.25:
            n.mind.approach("discomfort", 0.15 + 0.5 * s, 0.03, None, "I am so tired and I have not moved", w, now)
        if c["held_d"] > 500.0:
            n.mind.approach("boredom", 0.3, 0.01, None, "the light goes by and goes by", w, now)
        if ah.get("up") is False:
            n.mind.approach("contentment", 0.25, 0.02, None, "the cord is dark and nothing is asked of us", w, now)

    def body_text(self, n, now):
        s = f_((n.d.get("med") or {}).get("strain"))
        if s >= SHUNT - 1e-6:
            return "You are emptied out; the seat has let go of you by itself and the light passes behind your back."
        if s > 0.5:
            return "Your head keeps sinking. You have sat still for hours and you are as tired as after a harvest."
        if s > 0.25:
            return "A heaviness has come up from your forearms into your shoulders, though nothing hurts and nothing moves."
        return "Your sleeves are dry and your forearms rest on two cool firm cushions; you feel nothing pass at all."

    # ------------------------------------------------------------------ the table (controls.md 4.3.1)
    controls = P.Controls(
        head=[W.gauge("power", "Power", src=board("power"), lo=0, hi=0.6, dec=3, unit="pu",
                      bands=[(0.0, 0.1, 2), (0.1, 0.25, 1)],
                      tip="0.075 a closed cell at the weakest cell's quality, times salt, water, relays and the hive's rhythm.")],
        tabs={
            "held": [
                W.section("cell", "Her cell", [
                    W.meter("drain", "Her strain", src=board("strain"), lo=0, hi=1, scope="slot",
                            marks=[(TAPER, "tapers", 1), (SHUNT, "shunts itself", 2)]),
                    W.bars("cellb", "What it asks, what she is", scope="slot", hi=1.2, items=[
                        ("d", "Drain", board("drain")), ("q", "Quality", board("quality")), ("h", "Bears", board("carries"))]),
                    W.wave("pull", "The draw on her", src=board("wave"), shape="breath", scope="slot"),
                    W.note("word", "Seen from here", src=board("word"), scope="slot"),
                    W.lamp("contact", "Contact", {"cell": ("On the string", 1), "bridged": ("Bridged", 0),
                                                  "shunt": ("Shunted", 2), "eased": ("Eased", 0)},
                           src=board("cell"), scope="slot"),
                    W.readout("gives", "Through her", scope="slot", rows=[
                        ("g", "Hundredths of a pu", board("gives"))])]),
                W.seq("bridge"), W.seq("out")],
            "machine": [
                W.section("line", "The line", [
                    W.series("series", "Series", n=SEATS, src=board("series"),
                             tip="Eight cells in one circuit. The lowest sets the current for all of them."),
                    W.strip("light", "The light on the cord", n=SEATS, src=board("light")),
                    W.strip("plates", "Bypass plates", n=SEATS, src=board("plates")),
                    W.note("why", "What limits it", src=board("why")),
                    W.readout("vi", "Volts and current", rows=[
                        ("v", "Volts, the cells added up", board("volts")), ("a", "Current, the weakest cell's", board("amps")),
                        ("w", "Set by", board("weak")), ("l", "Quality the others cannot use", board("lost"))])]),
                W.flow("way", "From the shells to the trunk", src=board("flow"),
                       nodes=[{"id": "gutter", "label": "Brine gutter", "x": 0, "y": 0.85, "kind": "gland"},
                              {"id": "shells", "label": "Eight shells", "x": 0.2, "y": 0.3, "kind": "bone"},
                              {"id": "switch", "label": "Knife-switch", "x": 0.5, "y": 0.3, "kind": "bone"},
                              {"id": "pile", "label": "Pile", "x": 0.75, "y": 0.3, "kind": "gland"},
                              {"id": "cells", "label": "Lumen cells", "x": 1.0, "y": 0.1, "kind": "gland"},
                              {"id": "trunk", "label": "Trunk", "x": 1.0, "y": 0.7, "kind": "bone"}],
                       edges=[{"id": "s", "a": "gutter", "b": "shells", "res": "water"},
                              {"id": "a", "a": "shells", "b": "switch", "res": "power"},
                              {"id": "b", "a": "switch", "b": "pile", "res": "power"},
                              {"id": "c", "a": "pile", "b": "cells", "res": "power"},
                              {"id": "d", "a": "pile", "b": "trunk", "res": "power"}]),
                W.meter("pile", "The pile", src="st.pile", lo=0, hi=1, marks=[(TAP_AT, "enough for a cell", 0)]),
                W.gauge("trough", "Cushions", src="p.warm", lo=30, hi=40, dec=1, unit="C", marks=[(38, "cap", 1)]),
                W.dial("warm"),
                W.spark("trace", "Current, the last minutes", src="st.cur", n=60, every=1.0),
                W.curve("ahead", "If nobody is moved", src=board("ahead"), xhi=12, yhi=0.6, xunit="h", yunit="pu"),
                W.list("sat", "Down the line", cols=[("i", "Seat"), ("who", "Name"), ("q", "Quality"), ("d", "Drain"),
                                                     ("s", "Cell")], src=board("sat"))],
            "hive": [
                W.bars("factors", "What the current is multiplied by", hi=1.4, items=[
                    ("salt", "Salt", board("salt")), ("water", "Water", board("water")), ("relay", "Nerve relays", board("relay")), ("beat", "The hive's rhythm", board("beat"))]),
                W.meter("bank", "This deck's bank", src="hive.power", lo=0, hi=1,
                        marks=[(0.05, "dark", 2), (0.15, "lets go", 2), (0.3, "sheds", 1), (0.6, "full", 0)]),
                W.meter("lumen", "Lumen cells banked", src="stock.lumen", lo=0, hi=60, dec=1),
                W.meter("brine", "Brine line", src="line.brine", lo=0, hi=1, marks=[(0.5, "a Wright mixes more", 1)]),
                W.meter("spark", "Charge for a restart", src="line.charge", lo=0, hi=1, marks=[(SPARK, "one restart", 0)])]},
        dials=[Dial("warm", "Warm the cushions", unit="C", hive=34.0, lim=38.0, step=0.5, dir=1,
                    tip="Warm cushions ease the draw by up to a fifth, and keep half the heat the string gives the deck.")],
        verbs=[
            Verb("cover", "care", on="slot", label="Open the bypass cover", hold=1.0,
                 when=lambda c: "Her cell is bridged." if c.v["bridged"] else "It stands open." if c.v["cover"] else None),
            Verb("lay", "care", on="slot", label="Lay metal across the bypass", needs="metal_or_plate",
                 when=lambda c: "Her cell is bridged." if c.v["bridged"] else "The metal lies across it." if c.v["plate"]
                 else None if c.v["cover"] else "Open the cover first."),
            Verb("closec", "care", on="slot", label="Close the cover",
                 when=lambda c: "Her cell is bridged." if c.v["bridged"] else None if c.v["plate"] else "Lay metal across first."),
            Verb("lift", "release", on="slot", label="Lift her hands",
                 when=lambda c: "Bridge her cell first." if not c.v["bridged"] else "Her hands are free." if c.v["lifted"] else None),
            Verb("free", "release", on="slot", label="Unstrap her", fx="free",
                 when=lambda c: None if c.v["lifted"] else "Lift her hands first."),
            Verb("open", "sabotage", label="Open the string", effect="stop",
                 alarm=Alarm(now=0.05, why="noise", noise=("clack", 0.6)),
                 when=lambda c: "The string is open." if c.v["halted"] else None),
            Verb("tap", "loot", label="Tap the pile", gives=("lumen_cell", 1),
                 when=lambda c: None if f_((c.dev.get("st") or {}).get("pile")) >= TAP_AT else "The pile is low.")],
        seqs=[Seq("bridge", "care", on="slot", label="Bridge her cell", steps=[
                  Step("cover", done=lambda v: bool(v["cover"]) or bool(v["plate"]) or v["bridged"]),
                  Step("lay", done=lambda v: bool(v["plate"]) or v["bridged"], ready=lambda v: bool(v["cover"]),
                       why="Open the cover first."),
                  Step("closec", done=lambda v: v["bridged"], ready=lambda v: bool(v["plate"]), why="Lay metal across first.")]),
              Seq("out", "release", on="slot", label="Free her", steps=[
                  Step("cover", done=lambda v: bool(v["cover"]) or bool(v["plate"]) or v["bridged"]),
                  Step("lay", done=lambda v: bool(v["plate"]) or v["bridged"], ready=lambda v: bool(v["cover"]),
                       why="Open the cover first."),
                  Step("closec", done=lambda v: v["bridged"], ready=lambda v: bool(v["plate"]), why="Lay metal across first."),
                  Step("lift", done=lambda v: v["lifted"], ready=lambda v: v["bridged"], why="Bridge her cell first."),
                  Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["lifted"], why="Lift her hands first.")])],
        override="Throw her bypass", overload=True, hive_verbs=("restart", "brine", "retune"),
        toll={"drain": weighs, "bridged": lambda c: bool(P._place(c.dev, c.slot).get("bridged"))},
        slotmap={"layout": "series8", "names": ["Seat %d" % (i + 1) for i in range(SEATS)],
                 "fields": [("q", "Quality", "", lambda c: ((c.dev.get("st") or {}).get("q") or [0.0] * SEATS)[c.slot] if of_seat("dl")(c) is not None else None),
                            ("d", "Drain", "", of_seat("dl")), ("b", "Cushion", "", "p.warm"),
                            ("c", "Cell", "", lambda c: WORD.get(of_seat("kl")(c), "drawn on"))]},
        states={"open": ("Open", 1), "tired": ("A cell shunted", 1)},
        cos=[Cos("cable", "color", "Cable glow", "#80ffb0"), Cos("arc", "color", "Arc colour", "#a0ffd0")],
        presets={"Hive": {"cable": "#80ffb0", "arc": "#a0ffd0"}, "Violet": {"cable": "#b090ff", "arc": "#d0b0ff"}},
        looks={"lk_hue": "#80ffb0"},
        logs={"open": "Cell {n} opened: the string dropped", "shunt": "{name}'s cell shunted itself",
              "share": "They share the load", "bridged": "Cell {n} reads as metal", "thrown": "The knife-switch was thrown",
              "restart": "The string is closed again", "brine": "Fresh brine in the gutters"},
        exposure=("strain", "energy"), procedure=("st.on",))
