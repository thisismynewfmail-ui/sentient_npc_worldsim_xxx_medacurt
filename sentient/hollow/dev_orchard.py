"""The Replenishment Orchard (docs/hollow-kinds/orchard.md): a tree of twisted vertebrae with six couches at its roots.  It
swallows the hive's grey broth, hangs it up as fruit, and lets it down drop by drop into six forearms.  The gentlest place
in the factory, and the most honest about why: the hive repairs what it will use again.

Rates are a game hour's (GAME_HOUR = 50 clock seconds), applied in closed form (after()): a watched woman, an unwatched one
and one background step of a game day live the same life.

* The share.  share() is what of the hive's drip reaches her: 0 with her valve shut or her line out, else 1, x (1 - 0.5
  refuse) when she pulls at the line (it seals round itself; the framework's fed clamp still holds: she is never starved for
  it), x 1.25 with her drip opened to full while there is room under the cap, x the deck's care power.
* What it mends (recovery.rates of the row x the share): hb 0.18 a day, plt 0.5, plasma 0.75 - never slower than lying
  still anywhere does (dev_cradle.OUT).  Strain, a hoarse throat and her tone go at a resting body's rate whatever the drip
  does.  Hunger and thirst come down toward 0.2, energy rises 0.06 net, what hunger and thirst did to her heals three times
  as fast.  Her couch warms her to its dial and never past it.
* The cold she came in with.  The framework holds a held woman's core in the row's temp_band from her first second, so what the
  couch has to thaw is her hands and feet: `limb`, from the core she was put in with, WARM_H an hour up to the dial.  Her
  words, her body's voice and the panel read that, never the core.
* Fluids.  At most CAP_ML a stay; past it the drip only keeps the line open and she mends at the hive's setting.
* A transfusion: one unit of haem, over an hour, once a stay, matched, never past her full volume, only while the bank holds
  BANK_MIN.  The tree gives it to who has given most (hb > 0.15, plasma > 0.4); a player's hand may ask it for anyone who has
  lost blood.  The line must have tasted her type first (TASTE_H).
* The fruit (proc.fr, units of gel, 0..FRUIT; the tile shows st.fr).  The trunk lifts what the row eats a couch (st.up: it is
  lifting); the drips let down what is really taken.  So the fruit of a woman who refuses swells, a drip at full draws it down,
  and with gel owed nothing climbs at all: her line is then fed past the tree, from the hive's own store, and the gel is
  booked as owed - care is never short, and the panel says where it comes from.  Under a third a Drone is wanted with a
  canister (the chore `carry` -> pour).
* Whole enough is what the row's exit asks, all of it: the three deficits, and hunger, thirst and strength (hours_of).
* Every event word has a floor in clock seconds and one in real seconds (WORD, word()): at 60x too she speaks like a person.
* A valve shut or a line drawn by a player stays so while he is near.  Left alone for UNSEEN_H, the hive's own hand sets the
  line again: it is care, and it is why she is still there.
"""
import math
import zlib

from ..core.rng import clamp
from ..items import items as I
from ..life.memory import GAME_HOUR
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from .dev_basic import from_spec
from .dev_cradle import (OUT, blood_mark, blood_now, drift, every, f_, fresher, has_caste, med_of, mirror, occupied, settle,
                         shown, sm_med, stamp, unseen)
from .devices import Kind, hive_hand, register, yaw_of
from .panel import ArgSpec, Cos, Dial, Seq, Step, Verb
from .panel import Wd as W


GH = GAME_HOUR
ROW = KS.spec("orchard")
RATES = ROW["recovery"]["rates"]                    # a game hour, at a share of 1
DRIPPED = ("hb", "plt", "plasma")                   # what comes down the line; the rest is only rest
REFUSE_K, REFUSE_BG = 0.5, ROW["mind"]["bg"]["refuse"]
FULL_K = 1.25                                       # a drip opened to full
CAP_ML, ML_H = 1500.0, 75.0                         # a stay's fluids; the hive's drip: exactly a 20 h stay's worth
FEED_H, FED_TO = 0.15, 0.2                          # hunger and thirst come down toward 0.2 ...
LIVES = (0.028, 0.04)                               # ... on top of what living adds (Body.tick)
ENERGY_NET = 0.06
ENERGY_H = ENERGY_NET + 0.045 * (1 + 0.8 * ROW["body"]["exertion"])       # net of the body's own drain at rest
HEAL = (1.0 / 60.0, 1.0 / 12.0)                     # the body heals starvation and drought so; the drip adds twice as much
WARM_H = 0.6                                        # C an hour toward the couch's dial
TX_H, TX_HB, TX_PLASMA, TX_ML = 1.0, 0.07, 0.03, PM.HAEM_UNIT_ML
TX_GATE = {"hb": 0.15, "plasma": 0.4}
BANK_MIN = 5.0                                      # haem units under which nobody is given any
LOSS_MIN = 0.05                                     # the player's hand: blood loss worth returning
TASTE_H = 0.5                                       # the line knows her type after this
FRUIT, FRUIT0 = 6.0, 4.2                            # units of gel the six fruits hold
USE_H = ROW["eats"]["gel"]
SHARES = (("O", 0.45), ("A", 0.40), ("B", 0.11), ("AB", 0.04))
MATCH = {"O": ("O",), "A": ("O", "A"), "B": ("O", "B"), "AB": ("O", "A", "B", "AB")}
MARKS = {c[0]: c[2] for c in ROW["exit"][0][0]}     # the exit's marks: whole enough to be used
WHOLE = {k[4:]: v for k, v in MARKS.items() if k.startswith("med.")}
HUNGRY, THIRSTY, STRONG = MARKS["body.hunger"], MARKS["body.thirst"], MARKS["body.energy"]
NEVER = 999.0                                       # hours: not at this drip
# what rest does anywhere and the drip does not: a titre runs its course; out of the world the bone too (in it Body.tick has it)
REST = {k: OUT[k] for k in ("titre",) if k in OUT}
REST_FAR = dict(REST, bone=OUT["bone"])
WORD = {"sealed": (40.0, 20.0), "drip": (260.0, 40.0), "warm": (40.0, 30.0), "warmer": (40.0, 30.0)}      # an event's floors: clock s, real s
DRIP_FULL = 200.0                                   # (the drops come quicker: so does the word for them)
NO_FOOD = "You carry nothing plain enough to feed them."
COLD = 0.3                                          # C under the couch's dial: her hands and feet are cold, and she will feel it go
LIMB = (25.0, 37.0)                                 # what a hand can be, C (never the fever's: a limb is at most warm)
FEVER = 37.5
GEL_PT = 0.04                                       # gel a point of a food's nutrition (the Palate's rate)
NOT_FOR_THEM = ("poison", "alcohol", "hallucinogen", "nausea", "stimulant")     # what no sick woman is fed
UNSEEN_H = 1.0
EPS = 1e-9
RING, SEAT_Y = 2.1, 0.68                            # the couches' ring and seat height, m (kind_orchard.js draws them there)
STEPS = {k: v for k, v in ROW["st"].items() if k != "dr"}      # (the drips are a list: `moved` weighs them itself)
FRESH = {"ml": 0.0, "full": False, "shut": False, "out": False, "seal_t": None, "r": REFUSE_BG, "tx": 0, "txh": 0.0, "h": 0.0,
         "nid": None, "well": False, "dr": 0.0, "cold": False, "dial": None, "told": False, "limb": None}
NUMS = (("ml", CAP_ML), ("r", 1.0), ("txh", TX_H), ("h", 1e6), ("dr", FULL_K))      # a place's numbers and their tops
FLAGS = ("full", "shut", "out", "well", "cold", "told")


def heal(s):
    """A place's record made sound where a save left junk in it (in place; a sound one is only looked at)."""
    for k, top in NUMS:
        v = s.get(k)
        if type(v) is not float or not 0.0 <= v <= top:
            s[k] = clamp(f_(v, FRESH[k]), 0.0, top)
    for k in FLAGS:
        if type(s.get(k)) is not bool:
            s[k] = s.get(k) == 1
    if type(s.get("tx")) is not int:
        s["tx"] = 1 if s.get("tx") == 1 else 0
    for k in ("seal_t", "dial"):
        if s.get(k) is not None or k not in s:
            s[k] = f_(s.get(k), None)
    v = s.get("limb")
    if type(v) is not float or not LIMB[0] <= v <= LIMB[1]:
        v = f_(v, None)
        s["limb"] = None if v is None else clamp(v, *LIMB)
    if not isinstance(s.get("nid"), str):
        s["nid"] = None
    return s


def foods(p):
    """What the player carries that sick women can be fed: [(price, name, item key, gel it gives)], the plainest first."""
    out = []
    for k in P._food_keys(p):
        d = I.get(k) or {}
        fd = d.get("food") or {}
        gel = GEL_PT * f_(fd.get("nutrition"))
        if gel > 0 and not any(f_(fd.get(x)) > 0 for x in NOT_FOR_THEM):
            out.append((f_(d.get("value")), str(d.get("name") or k), k, gel))
    return sorted(out)


def lack_of(med, b=None, limb=None):
    """(how much she lacks, 0 well .. about 0.6 sorely; what she lacks most): one reading for her words, her moods and her
    body's own voice.  b None: out of the world, her deficits alone.  limb: how warm her hands and feet are (None: not known)."""
    got = [(f_(med.get(k)), k) for k in WHOLE]
    if b is not None:
        got += [(f_(b.hunger) - FED_TO, "hunger"), (f_(b.thirst) - FED_TO, "thirst"), (0.8 * (STRONG - f_(b.energy, 1.0)), "energy"),
                (0.2 * (36.2 - f_(limb, 37.0)), "cold")]
    v, k = max(got)
    return clamp(v), k


def blood_type(nid):
    """Her type, from who she is: it is hers for life and nobody has to write it down."""
    x = (zlib.crc32(("type:%s" % nid).encode()) % 10000) / 10000.0
    for k, share in SHARES:
        x -= share
        if x < 0:
            return k
    return "O"


def matched(hive, nid):
    """How much of the bank is safe for her: the bank is drawn from the same people, type for type."""
    ok = MATCH[blood_type(nid)]
    return ECO.stock_of(hive, "haem") * sum(s for k, s in SHARES if k in ok) if ECO.is_v2(hive) else 0.0


def spare(hive, **need):
    """Has the hive this much of each over what the women here need (the care reserve), and owes none of it?"""
    return ECO.is_v2(hive) and all(not f_(hive["eco"]["debt"].get(k)) > 0 and ECO.stock_of(hive, k) - ECO.reserve_of(hive, k) >= v
                                   for k, v in need.items())


def toward(v, to, by):
    """v brought down toward `to` by at most `by` (never raised)."""
    return max(to, v - by) if v > to else v


OF_BODY = {
    "hunger": "You are hollow with hunger, and the line in your left forearm feeds you without a mouthful; your belly has not caught on yet.",
    "thirst": "Your mouth is dry as chaff; drop by drop the line in your left forearm is putting that right.",
    "energy": "You are worn out. Your arms and legs lie where the couch holds them, and lifting a hand is a day's work.",
    "cold": "The cold has not left your hands and feet; your back lies against the couch, and you can feel exactly how far its warmth has got."}


WHY = {
    "plasma": "What was taken: her plasma. The tree is putting it back.", "hb": "What was taken: her red cells. The tree is putting them back.",
    "plt": "What was taken: her clotting. The tree is putting it back.", "hunger": "Her blood is whole; she is hungry. The tree is feeding her.",
    "thirst": "Her blood is whole; she is dry. The tree is filling her.",
    "energy": "Her blood is whole; she is worn out. Rest and broth are putting her strength back."}
TREE = ("fruits", "red", "drip6", "trunk", "fr", "sap", "gelh", "salth", "waterh", "bank", "ring", "canister")


class Vals(dict):
    """What the panel reads of a place.  The whole tree's figures (TREE: the machine's tab shows them) are worked out when the
    first of them is asked for, never twice, never kept: a look at one woman does not count all six."""

    def __init__(self, own, tree):
        super().__init__(own)
        self._tree = tree

    def whole(self):
        tree, self._tree = self._tree, None
        if tree is not None:
            self.update(tree())
        return self

    def __missing__(self, key):
        if key in TREE and self._tree is not None:
            return self.whole()[key]
        raise KeyError(key)

    def get(self, key, d=None):
        return self[key] if key in self else d

    def __contains__(self, key):
        return dict.__contains__(self, key) or key in TREE

    def __iter__(self):
        return iter(dict.keys(self.whole()))

    def __len__(self):
        return dict.__len__(self.whole())

    def keys(self):
        return dict.keys(self.whole())

    def items(self):
        return dict.items(self.whole())

    def values(self):
        return dict.values(self.whole())


@register
@from_spec
class Orchard(Kind):
    kind = "orchard"

    # ------------------------------------------------------------------------------------------------ where they lie
    def body_at(self, dev, slot, n=None):
        """On a true ring round the trunk (the layout's six cells snap to it), head outward, facing the tree."""
        a, sc = dev["a"], dev.get("sc")
        if not isinstance(sc, list) or len(sc) < 2:
            f = math.radians(210 + 60 * slot)       # (a record without places: the ring round its one cell, as the browser draws it)
            yaw = yaw_of(dev.get("f", 0))
            x, z = RING * math.sin(f), -RING * math.cos(f)
            c, s = math.cos(yaw), math.sin(yaw)
            return [a[0] + 0.5 + x * c + z * s, a[1] + SEAT_Y, a[2] + 0.5 - x * s + z * c], math.pi - f + yaw
        cx = sum(c[0] for c in sc) / len(sc) + 0.5
        cz = sum(c[2] for c in sc) / len(sc) + 0.5
        c = sc[min(slot, len(sc) - 1)]
        b = math.radians(30.0 * round(math.degrees(math.atan2(c[2] + 0.5 - cz, c[0] + 0.5 - cx)) / 30.0))
        dx, dz = math.cos(b), math.sin(b)
        return [cx + RING * dx, c[1] + SEAT_Y, cz + RING * dz], math.atan2(dx, dz)

    def st0(self, dev):
        return {"dr": [0.0] * 6, "fr": round(FRUIT0 / FRUIT, 2), "tx": 0, "warm": 0.25, "ln": 0, "up": 0, "po": 0}

    # -------------------------------------------------------------------------------------------------- its record
    def look(self, dev, slot):
        """The place's record for reading: a sound copy with defaults."""
        pr = dev.get("proc")
        s = pr.get("s") if isinstance(pr, dict) else None
        s = s[slot] if isinstance(s, list) and 0 <= slot < len(s) else None
        return heal(dict(s)) if isinstance(s, dict) else dict(FRESH)

    def place(self, dev, slot):
        """The place's record for writing (what a save left broken is made whole here: every hook comes through it)."""
        pr = self.part(dev, "proc")
        s = pr.get("s")
        if not isinstance(s, list):
            s = pr["s"] = []
        while len(s) <= slot:
            s.append(dict(FRESH))
        if not isinstance(s[slot], dict):
            s[slot] = dict(FRESH)
        return heal(s[slot])

    @staticmethod
    def part(dev, key):
        """A part of the device's record that must be a dict."""
        d = dev.get(key)
        if not isinstance(d, dict):
            d = dev[key] = {}
        return d

    def begin(self, dev, slot, nid):
        """Her place, made fresh the first time this woman is met in it."""
        s = self.place(dev, slot)
        if s.get("nid") != nid:
            s.clear()
            s.update(FRESH, nid=nid)
        return s

    def fruit(self, dev):
        pr = dev.get("proc")
        return clamp(f_(pr.get("fr") if isinstance(pr, dict) else None, FRUIT0), 0.0, FRUIT)

    # --------------------------------------------------------------------------------------------- the one formula
    def share(self, hive, dev, s, full=True):
        """What of the hive's drip reaches her now (see the top of the file)."""
        if s["shut"] or s["out"] or not ECO.running(dev):
            return 0.0
        g = (1.0 - REFUSE_K * s["r"]) * ECO.power_factor(hive, dev)
        return g * FULL_K if full and s["full"] and s["ml"] < CAP_ML else g

    def spans(self, hive, dev, s, h):
        """h hours cut where a full drip meets the cap: [(hours, share)]."""
        g = self.share(hive, dev, s)
        if s["full"] and g > 0 and s["ml"] < CAP_ML:
            left = (CAP_ML - s["ml"]) / (ML_H * g)
            if left < h:
                return [(left, g), (h - left, self.share(hive, dev, s, full=False))]
        return [(h, g)]

    @staticmethod
    def rate_of(k, g):
        """A deficit's fall a game hour at share g: what comes down the line, or what rest alone does if that is more."""
        r = RATES[k] * g if k in DRIPPED else RATES[k]
        return min(r, OUT.get(k, {"hb": -0.06, "plt": -0.25}.get(k, 0.0)) / 24.0) if k in DRIPPED else r

    def after(self, H, hive, dev, slot, nid, med, h, rest):
        """Her place and her med over h hours: tick and bg both come through here (rest: what rest alone moves, a game day).
        Returns (what the drip gave, in hours at a share of 1; what a transfusion gave, in units; whether one began)."""
        s = self.place(dev, slot)
        got, gave, began, left = 0.0, 0.0, False, h
        for _ in range(8):                          # (cut where something ends or begins: her type tasted, the cap, the unit)
            if not s["tx"] and any(f_(med.get(k)) > v for k, v in TX_GATE.items()) and self.no_unit(hive, dev, slot, nid) is None:
                began = self.start_unit(H, hive, dev, slot, nid)
            if left <= 0:
                break
            g, dh = self.share(hive, dev, s), left
            if s["h"] < TASTE_H - EPS:
                dh = min(dh, TASTE_H - s["h"])
            if s["full"] and g > 0 and s["ml"] < CAP_ML:
                dh = min(dh, (CAP_ML - s["ml"]) / (ML_H * g))
            if s["txh"] > 0 and g > 0:
                dh = min(dh, s["txh"])
                gave += dh / TX_H
                s["txh"] = s["txh"] - dh if s["txh"] - dh > EPS else 0.0
                for k, v in (("hb", TX_HB), ("plasma", TX_PLASMA)):
                    if k in med:
                        med[k] = max(0.0, f_(med[k]) - v * dh / TX_H)
            drift(med, dh, dict(rest, **{k: self.rate_of(k, g) * 24.0 for k in RATES if k in med}))
            got += dh * g
            s["h"] = f_(s["h"]) + dh
            s["ml"] = min(CAP_ML, f_(s["ml"]) + ML_H * g * dh)
            if s["ml"] >= CAP_ML - 1e-6:
                s["ml"], s["full"] = CAP_ML, False
            left -= dh
        return got, gave, began

    # ------------------------------------------------------------------------------------------------ transfusions
    def no_unit(self, hive, dev, slot, nid, s=None):
        """Why no unit can be given her now (None: it can).  s: her place's record, when the caller has just read it."""
        s = self.look(dev, slot) if s is None else s
        if s["tx"]:
            return "She has had her one unit."
        if s["shut"] or s["out"]:
            return "Her line is shut."
        if s["h"] < TASTE_H - EPS:
            return "The line has not tasted her type yet."
        if not ECO.is_v2(hive) or ECO.stock_of(hive, "haem") < BANK_MIN or matched(hive, nid) < 1.0:
            return "No matched haem above the reserve."
        return None

    def start_unit(self, H, hive, dev, slot, nid):
        ECO.draw(hive, "haem", 1.0, care=True)
        s = self.place(dev, slot)
        s["tx"], s["txh"] = 1, TX_H
        self.note(H, dev, "transfusion", nid)
        return True

    @staticmethod
    def note(H, dev, key, nid):
        D = getattr(H, "devices", None)
        if D is not None:
            D.log(dev, key, name=str(H.name_of(nid) or "someone").split()[0])

    # ----------------------------------------------------------------------------------------- a woman in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        s = self.begin(dev, slot, n.id)
        s["limb"] = clamp(f_(n.body.temp, 37.0), *LIMB)      # (before the framework's band takes hold of her core)
        mirror(n, med_of(n), now)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        med = med_of(n)
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        s = self.begin(dev, slot, n.id)
        was = f_(s["r"])
        s["r"] = 0.0 if n.body.unconscious else KS.will(ah, "refuse", REFUSE_BG)
        h, b = max(0.0, f_(dtc)) / GH, n.body
        evs = []
        got, gave, began = self.after(H, hive, dev, slot, n.id, med, h, REST)
        if s["limb"] is None:                       # (a record that did not know her: what her core says)
            s["limb"] = clamp(f_(b.temp, 37.0), *LIMB)
        thawed, warmer = self.felt(dev, slot, s, h, b)
        self.fill(b, h, got, gave, self.dial(dev, slot))
        if began or ah.pop("tx_ev", None):
            evs.append("transfusion")
        if was < 0.5 <= s["r"] and self.word(H, n, ah, "sealed", now):
            evs.append("sealed")
        if got > 0 and self.word(H, n, ah, "drip", now, DRIP_FULL if s["full"] else None):
            evs.append("drip")
        if thawed and self.word(H, n, ah, "warm", now):
            evs.append("warm")
        if warmer and self.word(H, n, ah, "warmer", now):
            evs.append("warmer")
        well = self.left_h(hive, dev, slot, med, b) <= 0.0 and s["h"] > 1.0
        if well and not s["told"] and not b.unconscious:      # (once a stay, and never said to a woman who cannot hear it)
            s["told"] = True
            evs.append("mended")
        s["well"] = well
        ah["limb"] = round(s["limb"], 2)            # (her body's voice and her moods see her, not the machine)
        mirror(n, med, now)
        return evs

    @staticmethod
    def word(H, n, ah, key, now, clock=None):
        """An event's word, at most once in its clock seconds AND in its real ones (at 60x a clock minute is one second)."""
        gap, real = WORD[key]
        rt, t = getattr(n, "ahold_rt", None), H.s.tick_n * 0.05
        if isinstance(rt, dict) and t - rt.get("ev_" + key, -1e9) < real or not every(ah, key, now, clock or gap):
            return False
        if isinstance(rt, dict):
            rt["ev_" + key] = t
        return True

    @staticmethod
    def dial(dev, slot):
        """What her couch warms her toward now, C (0: it stands cold - stopped, broken, a dark deck)."""
        return min(f_(P.dial(dev, "warm", slot), 36.6), 36.9) if ECO.running(dev) else 0.0

    def thaw(self, dev, slot, s, h):
        """Her hands and feet over h hours on the couch: up toward its dial, never past it, never down."""
        warm, v = self.dial(dev, slot), s["limb"]
        if v is not None and v < warm:
            s["cold"] = s["cold"] or v < warm - COLD - 1e-6
            s["limb"] = min(warm, v + WARM_H * h)

    def felt(self, dev, slot, s, h, b):
        """h hours of the couch's warmth, and what she feels of it: (the cold has just left her hands and feet; the dial over
        her was just turned up - not that, with a fever)."""
        self.thaw(dev, slot, s, h)
        warm = self.dial(dev, slot)
        if warm <= 0.0:
            return False, False
        up, s["dial"] = s["dial"] is not None and warm > s["dial"] + 1e-6, warm
        thawed = s["cold"] and s["limb"] is not None and s["limb"] >= warm - 1e-3
        if thawed:
            s["cold"] = False
        return thawed, up and b.temp < FEVER

    def fill(self, b, h, got, gave, warm, away=False):
        """Her body over h hours of which the drip was worth `got` (away: out of the world it stood still, so what living
        costs is not taken off)."""
        live = (0.0, 0.0) if away else LIVES
        b.hunger = toward(b.hunger, FED_TO, (FEED_H + live[0]) * got)
        b.thirst = toward(b.thirst, FED_TO, (FEED_H + live[1]) * got)
        b.starve = max(0.0, b.starve - (3.0 if away else 2.0) * HEAL[0] * got)
        b.dehyd = max(0.0, b.dehyd - (3.0 if away else 2.0) * HEAL[1] * got)
        b.energy = min(1.0, b.energy + (ENERGY_NET if away else ENERGY_H) * h)
        if gave > 0:
            b.blood = max(b.blood, min(b.blood_max, b.blood + TX_ML * gave))
        if b.temp < warm:
            b.temp = min(warm, b.temp + WARM_H * h)

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Past the end of her stay (she is never eased for failing: this is the care): rest alone."""
        med = med_of(n)
        drift(med, max(0.0, f_(dtc)) / GH, dict(REST, **{k: self.rate_of(k, 0.0) * 24.0 for k in RATES if k in med}))
        self.thaw(dev, slot, self.place(dev, slot), max(0.0, f_(dtc)) / GH)
        mirror(n, med, now)
        return []

    # ------------------------------------------------------------------------------------------- out of the world
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med, h = sm_med(sm), max(0.0, f_(dtc)) / GH
        s = self.begin(dev, slot, nid)
        s["r"] = KS.will(None, "refuse", REFUSE_BG)
        got, gave, _ = self.after(H, hive, dev, slot, nid, med, h, REST_FAR)
        s["got"] = f_(s.get("got")) + got           # (what her body is owed when she is back: catch_up)
        self.thaw(dev, slot, s, h)
        if gave > 0:
            loss = blood_now(med, now)
            if loss is not None:
                blood_mark(med, loss - TX_ML * gave / f_(med.get("bmax"), 4000.0), now)
        stamp(med, now)

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        settle(H, n, now, dtc)
        s = self.begin(dev, slot, n.id)
        h = max(0.0, f_(dtc)) / GH
        if s["limb"] is None:                       # (put in out of the world: nobody had felt her hands till now)
            s["limb"] = clamp(f_(n.body.temp, 37.0), *LIMB)
            self.thaw(dev, slot, s, h)              # (thawed while nobody saw: she feels it at her next second)
        self.fill(n.body, h, clamp(f_(s.pop("got", 0.0)), 0.0, h * FULL_K), 0.0, self.dial(dev, slot), away=True)
        mirror(n, med_of(n), now)

    # ---------------------------------------------------------------------------------------------------- the tree
    def work(self, H, hive, dev, dtc, now):
        pr, st = self.part(dev, "proc"), self.part(dev, "st")
        h, occ = max(0.0, f_(dtc)) / GH, occupied(dev)
        used = 0.0
        for i, nid in occ:
            s = self.begin(dev, i, nid)
            used += USE_H * sum(dh * g for dh, g in self.spans(hive, dev, s, h))
            self.reset(H, hive, dev, i, s, now)
        owed = ECO.is_v2(hive) and f_(hive["eco"]["debt"].get("gel")) > 0
        up = 0.0 if owed or not ECO.running(dev) else USE_H * len(occ) * ECO.power_factor(hive, dev) * h
        fr = pr["fr"] = clamp(self.fruit(dev) + up - used, 0.0, FRUIT)
        pend = self.part(dev, "pend")
        if fr >= FRUIT and h > 0:
            pend["gel"] = min(USE_H * len(occ), used / h)     # (a full tree swallows only what it lets down)
        else:
            pend.pop("gel", None)
        st["up"] = 1 if up > 0 else 0
        self.show(hive, dev, occ, st)
        return self.moved(dev, st)

    def show(self, hive, dev, occ, st):
        dr, tx, ln, warm = [0.0] * 6, 0, 0, 0.0
        for i, _ in occ:
            s = self.look(dev, i)
            g = self.share(hive, dev, s)
            dr[i] = round(clamp(0.7 * g), 2)
            self.place(dev, i)["dr"] = round(g, 2)   # (the slotmap's source)
            tx |= (1 << i) if s["txh"] > 0 and dr[i] > 0 else 0
            ln |= (1 << i) if s["out"] else 0
            warm = max(warm, f_(P.dial(dev, "warm", i), 36.6) - 36.6)
        st["dr"], st["tx"], st["ln"] = dr, tx, ln
        st["fr"] = round(self.fruit(dev) / FRUIT, 3)
        st["warm"] = round(clamp((0.35 if occ else 0.15) + warm / 0.3 * 0.65), 2)

    @staticmethod
    def moved(dev, st):
        """Worth telling the browsers: any drip a step over, or the rest by the row's own steps."""
        last = Orchard.part(dev, "shown")
        was = [f_(x, -9.0) for x in last["dr"]] if isinstance(last.get("dr"), list) else []      # (junk reads as changed)
        step = ROW["st"]["dr"]
        turn = len(was) != 6 or any(abs(a - b) >= step or (a > 0) != (b > 0) for a, b in zip(st["dr"], was))
        if turn:
            last["dr"] = list(st["dr"])
        return shown(dev, STEPS) or turn

    def reset(self, H, hive, dev, slot, s, now):
        """A valve somebody shut, a line somebody drew: with nobody by for UNSEEN_H the hive sets it again."""
        if not (s["shut"] or s["out"]):
            s["seal_t"] = None
            return
        if s["seal_t"] is None or not unseen(H, dev):
            s["seal_t"] = round(now, 1)
        elif now - s["seal_t"] >= UNSEEN_H * GH and has_caste(H, hive, "drone"):
            s.update(shut=False, out=False, seal_t=None)

    def pour(self, H, hive, dev, by=None):
        """The chore `carry`: a canister of gel and salt into the cup at the root; the trunk swallows it at once."""
        if not hive_hand(H, hive, by) or dev.get("broken"):
            return False
        self.top_up(dev, 1.0)
        return True

    def top_up(self, dev, units):
        """Broth into the root, by whosever hand: the trunk swallows it (st.po counts the mouthfuls: the browser sees each climb)."""
        fr = self.part(dev, "proc")["fr"] = min(FRUIT, self.fruit(dev) + units)
        st = self.part(dev, "st")
        st["fr"], st["po"] = round(fr / FRUIT, 3), int(f_(st.get("po")) + 1) % 100

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        s = self.place(dev, slot)
        if s.get("nid") == nid and s.get("well"):
            self.note(H, dev, "refilled", nid)
        s.clear()
        s.update(FRESH)

    def emergency(self, H, hive, dev, slot):
        self.place(dev, slot).update(shut=True, out=True, txh=0.0)

    # --------------------------------------------------------------------------------------- what the panel reads
    def hours_of(self, med, b, g):
        """Game hours until each thing the row's exit asks of her is there, at share g (NEVER: not at this drip; b None: out of
        the world nobody sees her body, and her deficits alone are counted)."""
        out = {k: max(0.0, (f_(med.get(k)) - v) / -self.rate_of(k, g)) for k, v in WHOLE.items()}
        if b is not None:
            for k, mark, v, live in (("hunger", HUNGRY, b.hunger, LIVES[0]), ("thirst", THIRSTY, b.thirst, LIVES[1])):
                rate, more = (FEED_H + live) * g - live, f_(v) - mark
                out[k] = 0.0 if more < 0 else (more + 1e-4) / rate if rate > 1e-6 else NEVER
            more = STRONG - f_(b.energy, 1.0)
            out["energy"] = 0.0 if more < 0 else (more + 1e-4) / ENERGY_NET
        return out

    def left_h(self, hive, dev, slot, med, b):
        """Game hours until she is whole enough to be used again, at her drip as it runs."""
        return max(self.hours_of(med, b, self.share(hive, dev, self.look(dev, slot))).values())

    def snap(self, H, dev, slot, n, ah):
        d = (dev.get("st") or {}).get("dr") or []
        return {"drip": f_(d[slot]) if slot < len(d) else 0.0}

    def vitals(self, H, dev, slot, n, sm):
        return {"drip_ml": int(self.look(dev, slot)["ml"])}

    def exposure(self, H, hive, dev, slot, n, sm):
        return {}

    def lamp(self, H, hive, dev):
        return "slack" if self.fruit(dev) < FRUIT / 3 and any(dev.get("occ") or ()) else None

    def vals(self, H, hive, dev, slot, n, sm):
        occ = dev.get("occ") or []
        nid = occ[slot] if slot is not None and slot < len(occ) else None
        s = self.look(dev, slot) if slot is not None else dict(FRESH)
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        b = n.body if n is not None else None
        g = self.share(hive, dev, s) if nid else 0.0
        owed = ECO.is_v2(hive) and f_(hive["eco"]["debt"].get("gel")) > 0
        bank = ECO.stock_of(hive, "haem") if ECO.is_v2(hive) else 0.0
        hours = self.hours_of(med, b, g) if nid else {}
        left = max(hours.values(), default=0.0)
        last = max(hours, key=hours.get, default="plasma")      # (what keeps her longest)
        lacks = {k: clamp(f_(med.get(k))) for k in WHOLE}
        typed = bool(nid) and s["h"] >= TASTE_H - EPS
        worst = max(lacks, key=lambda k: lacks[k] - WHOLE[k])
        falls = self.rate_of(worst, g)
        bend = min(19.9, max(0.1, lacks[worst] / -falls))        # (a straight way down, and nothing under none)
        loss = f_(b.blood_loss) if b is not None else (blood_now(med, H.now()) or 0.0)

        def hrs(*keys):
            d = [hours[k] for k in keys if k in hours]
            return "-" if not d else "now" if max(d) <= 0 else "not at this drip" if max(d) >= NEVER else "in %.1f h" % max(d)
        return Vals({
            "valve": not s["shut"], "line": not s["out"], "full": bool(s["full"]), "under": s["ml"] < CAP_ML,
            "spare": spare(hive, gel=EPS),
            "nounit": self.no_unit(hive, dev, slot, nid, s) if nid else None, "loss": loss,
            "ml": round(s["ml"] / 1000.0, 3), "rate": round(ML_H * g), "share": round(g, 2),
            "hunger": round(f_(b.hunger), 2) if b is not None else 0.2,
            "thirst": round(f_(b.thirst), 2) if b is not None else 0.2,
            "plasma": round(lacks["plasma"], 2), "hb": round(lacks["hb"], 2), "plt": round(lacks["plt"], 2),
            "pull": round(f_(s["r"]), 2),
            "drops": {"hz": round(min(1.8, 0.35 + 1.2 * g), 2) if g > 0 else 0.0, "amp": round(0.15 + 0.55 * min(1.0, g), 2) if g > 0 else 0.0,
                      "ph0": 0.0},
            "lineis": "-" if not nid else "out, closed behind itself" if s["out"] else "in, the valve shut" if s["shut"] else
                      "in, sealed round itself" if s["r"] >= 0.5 else "in, running" if g > 0 else "in, standing",
            "face": {"brow": round(clamp(f_(s["r"])), 2), "eyes": round(clamp(1.0 - left / 24.0), 2), "mouth": 0.4},
            "type": "-" if not nid else blood_type(nid) if typed else "not tasted yet",
            "fit": "-" if not typed else "%.1f of %.1f units" % (matched(hive, nid), bank),
            "unit": "-" if not nid else "running" if s["txh"] > 0 else "given" if s["tx"] else "none yet",
            "unitp": round(1.0 - s["txh"] / TX_H, 2) if s["tx"] else 0.0,
            "whole": hrs(*hours), "for_blood": hrs("hb"), "for_plasma": hrs("plasma"), "for_silk": hrs("plt"),
            "for_work": hrs("hunger", "thirst", "energy"),
            "why": ("Nobody lies here." if not nid else "Her line is out. Nothing reaches her." if s["out"] else
                    "Her valve is shut. She only rests." if s["shut"] else
                    "She is pulling at the line and it has sealed: half of it reaches her." if s["r"] >= 0.5 else
                    ("Whole enough to be used. The hive will come for her." if b is not None else
                     "Her blood is whole. The hive will come for her when it has looked her over.") if left <= 0 else
                    "Nothing climbs: the hive owes gel. It feeds her line past the tree, from its own store, and books the debt." if owed else
                    WHY[last]),
            "mend": {"pts": [[0, round(lacks[worst], 3)], [round(bend, 1), round(max(0.0, lacks[worst] + falls * bend), 3)],
                              [20, round(max(0.0, lacks[worst] + falls * 20), 3)]], "now": 0},
        }, lambda: self.tree(H, hive, dev, occ, owed))

    def tree(self, H, hive, dev, occ, owed):
        """The whole tree's figures (TREE)."""
        st, v2 = dev.get("st") or {}, ECO.is_v2(hive)
        fr = self.fruit(dev) / FRUIT
        have = {k: ECO.stock_of(hive, k) if v2 else 0.0 for k in ("gel", "salt", "water", "haem")}
        cap = {k: max(1.0, ECO.cap_of(hive, k)) if v2 else 1.0 for k in ("gel", "salt", "water")}
        drips = st.get("dr")
        drips = ([f_(x) for x in drips] if isinstance(drips, list) else []) + [0.0] * 6
        tx, rises = int(f_(st.get("tx"))), 1.0 if f_(st.get("up")) > 0 else 0.0
        drips, flow = drips[:6], clamp(sum(drips[:6]) / 4.2)
        return {
            "fruits": [round(fr * (0.6 + 0.4 * (1.0 if not o else 1.0 - 0.6 * d)), 2) for o, d in zip((list(occ) + [None] * 6)[:6], drips)],
            "red": {"angle": 0.0, "cells": [2 if tx >> i & 1 else 1 if drips[i] > 0 else 0 for i in range(6)]},
            "drip6": [round(d, 2) for d in drips],
            "trunk": "dry" if owed else "still" if not any(occ) else "swallow",
            "fr": round(fr, 2),
            "sap": {"e": {"g": rises, "s": rises, "w": rises, "h": 1.0 if tx else 0.0, "up": rises, "dn": round(flow, 2)},
                    "n": {"fruit": 1 if fr < 1 / 3 else 0, "gel": 2 if owed else 0}},
            "gelh": round(clamp(have["gel"] / cap["gel"]), 2),
            "salth": round(clamp(have["salt"] / cap["salt"]), 2),
            "waterh": round(clamp(have["water"] / cap["water"]), 2),
            "bank": round(have["haem"], 1),
            "ring": [{"who": P._txt(H.name_of(o)), "drip": "%d%%" % round(100 * drips[i]),
                      "had": "%d ml" % its["ml"], "unit": "yes" if its["tx"] else "no"}
                     for i, o, its in [(i, o, self.look(dev, i)) for i, o in enumerate(occ[:6]) if o]],
            "canister": "wanted" if fr < 1 / 3 else "not wanted",
        }

    # --------------------------------------------------------------------------------------------- the player's hand
    def do_full(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot)["full"] = True
        self.note(H, dev, "full", dev["occ"][slot])
        return P.Done("The drip quickens. Drops fall on each other's heels.")

    def do_transfuse(self, H, hive, dev, slot, arg, by, conn):
        nid = dev["occ"][slot]
        why = self.no_unit(hive, dev, slot, nid)
        if why:
            return why
        self.start_unit(H, hive, dev, slot, nid)
        n = H.s.npcs.active.get(nid)
        if n is not None and isinstance(n.d.get("ahold"), dict):
            n.d["ahold"]["tx_ev"] = True             # (her next tick: she sees the fruit go red)
        return P.Done("The fruit over her goes red, and the red comes down the line.")

    def do_pour(self, H, hive, dev, slot, arg, by, conn):
        have = foods(H.s.player)
        if not have:
            return NO_FOOD
        _, name, key, gel = have[0]
        H.s.player.inv.remove(key, 1)
        self.top_up(dev, gel)
        H.s.push_inventory(conn)
        H.devices.log(dev, "poured")
        return P.Done("The root takes it: %s. A swell starts up the trunk." % name.lower())

    def do_close(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot).update(shut=True, seal_t=round(H.now(), 1))

    def do_easeout(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot).update(out=True, seal_t=round(H.now(), 1))

    # =============================================================================================== the mind's hooks
    def scores(self, c, d, cm, now):
        """Her modes.  The better she mends the more she has to lose by it: the strong-willed pull the line to stay ill."""
        lack = max(c["plasma"], c["hb"], c["plt"], f_(cm.get("orchard_lack")))      # (her body's part: feel, a moment ago)
        mended = clamp(1.0 - lack / 0.3)
        beside = [f for f in c["fel"] if f[1] <= 3.0]
        return {"rest": 0.42 + 0.35 * lack + 0.2 * c["tired"] + 0.2 * c["calm"] - 0.35 * c["F"] - 0.3 * c["Ag"],
                "eat": 0.34 + 0.25 * c["disciplined"] + 0.25 * c["will"] + 0.15 * lack - 0.2 * c["Ag"],
                "refuse": 0.6 * d["resist"] + 0.3 * c["proud"] - 0.5 * c["plasma"] - 0.4 * c["tired"]
                + 0.2 * mended * c["stub"],
                "whisper": (0.3 + 0.3 * c["outgoing"] + 0.2 * c["kind"] + 0.3 * c["ties"][1] - 0.3 * c["quell"]) if beside else -1.0,
                "doze": 0.15 + 0.8 * c["tired"] + (0.3 if c["night"] else 0.0) - 0.5 * c["F"] - 0.3 * c["Ag"]}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """Fed, warm, and afraid of what it is for."""
        w = n.d.get("hollow_where")
        lack = cm["orchard_lack"] = lack_of(n.d.get("med") or {}, n.body, self.limb_of(n))[0]
        if lack > 0.2:
            n.mind.approach("contentment", 0.2, 0.01, None, "warmth and food, after what they took", w, now)
        elif c["held_d"] > GH:
            n.mind.approach("anxiety", 0.4, 0.015, None, "I am getting better, and I know what they do with better", w, now)

    @staticmethod
    def limb_of(n):
        """How warm her hands and feet are, C (None: not known)."""
        ah = n.d.get("ahold")
        return f_(ah.get("limb"), None) if isinstance(ah, dict) else None

    def body_text(self, n, now):
        med = n.d.get("med") or {}
        lack, what = lack_of(med, n.body, self.limb_of(n))
        if lack > 0.12 and what in OF_BODY:
            return OF_BODY[what]
        if lack > 0.3:
            return "You are light-headed and heavy at once; the line in your left forearm is warm, and each drop seems to matter."
        if lack > 0.12:
            return "Your strength is coming back from the fingertips inward; your left forearm aches a little where the line lies."
        return "You feel well. You have not felt this well in days, and it frightens you."

    # ================================================================================================= the table
    controls = P.Controls(
        head=[W.gauge("bank", "Haem bank", src="stock.haem", lo=0, hi=18, unit="u", dec=1, marks=[(BANK_MIN, "none given under this", 1)],
                      bands=[(0.0, BANK_MIN, 1)], tip="Transfusions are drawn from this, one unit a stay.")],
        slotmap={"layout": "ring6", "names": ["root", "second", "third", "far", "fifth", "sixth"],
                 "fields": [("drip", "Drip", "%", "s.dr"), ("limb", "Hands, feet", "C", "s.limb"), ("plasma", "Plasma lost", "", "med.plasma")]},
        tabs={
            "held": [
                W.note("why", "What is happening to her", src="fn:why", scope="slot"),
                W.section("line", "Her line", [
                    W.meter("drip", "Drip, this stay", src="fn:ml", lo=0, hi=1.5, unit="L", dec=2, scope="slot",
                            marks=[(1.5, "her cap", 1)], tip="A litre and a half a stay. Past it the line is only kept open."),
                    W.wave("drops", "The drops", src="fn:drops", shape="breath", scope="slot"),
                    W.readout("flow", "Through the line", scope="slot", rows=[("lineis", "The line", "fn:lineis"), ("rate", "ml an hour", "fn:rate"), ("share", "Of the hive's setting", "fn:share")]),
                    W.meter("pull", "How hard she pulls at it", src="fn:pull", lo=0, hi=1, scope="slot", marks=[(0.5, "it seals", 1)],
                            tip="She cannot tear it. It seals, and half of it stops.")]),
                W.section("lack", "What she lacks", [
                    W.bars("needs", "Her needs", items=[("hunger", "Hunger", "fn:hunger"), ("thirst", "Thirst", "fn:thirst"),
                                                        ("plasma", "Plasma", "fn:plasma"), ("hb", "Red", "fn:hb"),
                                                        ("plt", "Clot", "fn:plt")], scope="slot"),
                    W.curve("mend", "Her worst lack, from now", src="fn:mend", xhi=20, yhi=0.6, xunit="h", scope="slot",
                            marks=[(0.1, "whole enough", 1)])]),
                W.section("again", "Whole enough for", [
                    W.readout("uses", "What the hive will use again", scope="slot",
                              rows=[("for_blood", "Her blood", "fn:for_blood"), ("for_plasma", "Her plasma", "fn:for_plasma"),
                                    ("for_silk", "Her clotting", "fn:for_silk"), ("for_work", "Her strength", "fn:for_work"), ("whole", "All of her", "fn:whole")],
                              tip="This is what the care is for.")]),
                W.section("unit", "Blood returned", [
                    W.readout("type", "Her type", scope="slot", rows=[("type", "Tasted", "fn:type"), ("fit", "Safe for her", "fn:fit"),
                                                                      ("unit", "This stay", "fn:unit")]),
                    W.meter("unitp", "The unit", src="fn:unitp", lo=0, hi=1, scope="slot")]),
                W.face("face", "Her face", src="fn:face", scope="slot"),
                W.dial("warm"), W.seq("out"), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.flow("sap", "From the floor to the arm", src="fn:sap",
                       nodes=[{"id": "gel", "label": "Gel", "x": 0, "y": 0.1, "kind": "gland"}, {"id": "salt", "label": "Salt", "x": 0, "y": 0.4, "kind": "bone"},
                              {"id": "water", "label": "Water", "x": 0, "y": 0.7, "kind": "gland"}, {"id": "haem", "label": "Haem", "x": 0, "y": 1, "kind": "gland"},
                              {"id": "trunk", "label": "Trunk", "x": 0.4, "y": 0.5, "kind": "bone"}, {"id": "fruit", "label": "Fruit", "x": 0.7, "y": 0.2, "kind": "gland"},
                              {"id": "arm", "label": "Six arms", "x": 1, "y": 0.7, "kind": "bone"}],
                       edges=[{"id": "g", "a": "gel", "b": "trunk", "res": "sap"}, {"id": "s", "a": "salt", "b": "trunk", "res": "calm"},
                              {"id": "w", "a": "water", "b": "trunk", "res": "water"}, {"id": "h", "a": "haem", "b": "fruit", "res": "haem"},
                              {"id": "up", "a": "trunk", "b": "fruit", "res": "sap"}, {"id": "dn", "a": "fruit", "b": "arm", "res": "sap"}]),
                W.lamp("trunk", "The trunk", {"swallow": ("Swallowing", 0), "still": ("Still", 0), "dry": ("Nothing climbs: fed past it", 2)}, src="fn:trunk"),
                W.bars("fruit", "What the fruit is made of", items=[("gel", "Gel", "fn:gelh"), ("salt", "Salt", "fn:salth"), ("water", "Water", "fn:waterh")]),
                W.series("fruits", "The six fruits", n=6, src="fn:fruits"),
                W.ring("red", "Round the crown", n=6, src="fn:red", tip="Lit: dripping. Red: blood going back."),
                W.strip("drip6", "The six drips", n=6, src="fn:drip6"),
                W.spark("swell", "Broth in the crown, the last minutes", src="fn:fr", n=60, every=2.0, marks=[(0.34, "a Drone is wanted", 1)]),
                W.list("ringl", "Who lies here", cols=[("who", "Name"), ("drip", "Drip"), ("had", "Had"), ("unit", "Blood")], src="fn:ring")],
            "hive": [
                W.readout("feeds", "What the hive sends it", rows=[("gel", "Gel in the vats", "stock.gel"), ("salt", "Salt", "stock.salt"),
                                                                  ("haem", "Haem", "stock.haem"), ("can", "A Drone with a canister", "fn:canister")])]},
        dials=[Dial("warm", "Couch warmth", unit="C", hive=36.6, lim=36.9, step=0.1, dir=1, on="slot",
                    tip="Warms her toward this and never past it; cold hands and feet take 0.6 C an hour. A Wright's service puts it back.")],
        verbs=[
            Verb("full", "care", on="slot", label="Open her drip to full", tip="She mends a quarter faster. The fruit goes down the sooner.",
                 when=lambda c: ("Her drip is at full." if c.v["full"] else "Her line is shut." if not (c.v["valve"] and c.v["line"]) else
                                 "She has had her litre and a half." if not c.v["under"] else
                                 None if c.v["spare"] else "The hive holds no spare gel.")),
            Verb("transfuse", "care", on="slot", label="Return fluids", hold=1.0, tip="One unit a stay, of a type that suits her.",
                 when=lambda c: c.v["nounit"] or (None if c.v["loss"] > LOSS_MIN else "She has lost no blood to speak of.")),
            Verb("pour", "care", label="Pour food into the root", tip="The plainest food you carry. The fruit fills for all six by what is in it.",
                 when=lambda c: "The fruit is full." if f_(c.v["st.fr"]) > 0.98 else None if foods(c.player) else NO_FOOD),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "look", "breathe")),
            Verb("tap", "care", on="slot", label="Tap the couch", fx="tap", arg=ArgSpec.keys("hope", "together", "wait")),
            Verb("close", "release", on="slot", label="Close the valve", when=lambda c: None if c.v["valve"] else "The valve is shut."),
            Verb("easeout", "release", on="slot", label="Ease the line out", hold=1.0,
                 when=lambda c: "Close the valve first." if c.v["valve"] else None if c.v["line"] else "The line is out."),
            Verb("free", "release", on="slot", label="Open the cuffs", fx="free",
                 when=lambda c: "Ease the line out first." if c.v["line"] else None),
            Verb("dripflask", "loot", label="Take a Drip Flask", effect="take:drip_flask:1", tip="Food and water, for someone too weak to eat.",
                 when=lambda c: None if spare(c.hive, gel=0.2, water=0.3) else "No broth to spare: the flasks stay in the rack."),
            Verb("salt", "loot", label="Take salt", effect="take:salt:1", when=lambda c: None if spare(c.hive, salt=1.0) else "No spare salt.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
            Step("close", done=lambda v: not v["valve"], label="Close the valve"),
            Step("easeout", done=lambda v: not v["line"], ready=lambda v: not v["valve"], why="Close the valve first.", label="Ease the line out"),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["line"], why="Ease the line out first.", label="Open the cuffs")])],
        override="Trip the cuffs", exposure=("held_s",), states={"slack": ("fruit hangs slack", 1)},
        vit=("hr", "bp", "temp", "pain", "energy", "con"),
        cos=[Cos("fruit", "color", "Fruit glow", "#f28f29"), Cos("veins", "range", "Trunk veins", 0.5, lo=0, hi=1, step=0.05)],
        presets={"Hive": {"fruit": "#f28f29", "veins": 0.5}, "Moon": {"fruit": "#e8e8f8", "veins": 0.3}},
        logs={"refilled": "{name} refilled", "transfusion": "A unit returned to {name}", "full": "{name}'s drip opened to full",
              "poured": "A stranger fed the root"})
