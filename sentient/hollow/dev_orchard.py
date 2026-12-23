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
* Fluids.  At most CAP_ML a stay; past it the drip only keeps the line open and she mends at the hive's setting.
* A transfusion: one unit of haem, over an hour, once a stay, matched, never past her full volume, only while the bank holds
  BANK_MIN.  The tree gives it to who has given most (hb > 0.15, plasma > 0.4); a player's hand may ask it for anyone who has
  lost blood.  The line must have tasted her type first (TASTE_H).
* The fruit (proc.fr, units of gel, 0..FRUIT; the tile shows st.fr).  The trunk lifts what the row eats a couch; the drips
  let down what is really taken.  So the fruit of a woman who refuses swells, a drip at full draws it down, and with gel owed
  nothing climbs at all.  Under a third a Drone is wanted with a canister (the chore `carry` -> pour).
* A valve shut or a line drawn by a player stays so while he is near.  Left alone for UNSEEN_H, the hive's own hand sets the
  line again: it is care, and it is why she is still there.
"""
import math
import zlib

from ..core.rng import clamp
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
from .panel import Alarm, ArgSpec, Cos, Dial, Seq, Step, Verb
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
WHOLE = {"plasma": 0.12, "hb": 0.08, "plt": 0.1}    # the exit's marks: whole enough to be used
UNSEEN_H = 1.0
EPS = 1e-9
RING, SEAT_Y = 2.1, 0.68                            # the couches' ring and seat height, m (kind_orchard.js draws them there)
WHERE = "hollow" + "_where"                    # (n.d: the hive she is in; in two halves until wp31r: the runner takes hollow_* for an fx)
FRESH = {"ml": 0.0, "full": False, "shut": False, "out": False, "seal_t": None, "r": REFUSE_BG, "tx": 0, "txh": 0.0, "h": 0.0,
         "nid": None, "well": False, "dr": 0.0}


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


@register
@from_spec
class Orchard(Kind):
    kind = "orchard"

    # ------------------------------------------------------------------------------------------------ where they lie
    def body_at(self, dev, slot, n=None):
        """On a true ring round the trunk (the layout's six cells snap to it), head outward, facing the tree."""
        a, sc = dev["a"], dev.get("sc")
        if not isinstance(sc, list) or len(sc) < 2:
            f = math.radians(210 + 60 * slot)       # (a record without places: the couches of its own facing)
            yaw = yaw_of(dev.get("f", 0))
            x, z = RING * math.sin(f), -RING * math.cos(f)
            x0, z0 = RING * math.sin(math.radians(210)), -RING * math.cos(math.radians(210))
            c, s = math.cos(yaw), math.sin(yaw)
            dx, dz = x - x0, z - z0
            return [a[0] + 0.5 + dx * c + dz * s, a[1] + SEAT_Y, a[2] + 0.5 - dx * s + dz * c], math.pi - f + yaw
        cx = sum(c[0] for c in sc) / len(sc) + 0.5
        cz = sum(c[2] for c in sc) / len(sc) + 0.5
        c = sc[min(slot, len(sc) - 1)]
        b = math.radians(30.0 * round(math.degrees(math.atan2(c[2] + 0.5 - cz, c[0] + 0.5 - cx)) / 30.0))
        dx, dz = math.cos(b), math.sin(b)
        return [cx + RING * dx, c[1] + SEAT_Y, cz + RING * dz], math.atan2(dx, dz)

    def st0(self, dev):
        return {"dr": [0.0] * 6, "fr": round(FRUIT0 / FRUIT, 2), "tx": 0, "warm": 0.25}

    # -------------------------------------------------------------------------------------------------- its record
    def look(self, dev, slot):
        """The place's record for reading: a copy with defaults."""
        return dict(FRESH, **(P._place(dev, slot) or {}))

    def place(self, dev, slot):
        """The place's record for writing."""
        s = dev.setdefault("proc", {}).setdefault("s", [])
        while len(s) <= slot:
            s.append(dict(FRESH))
        return s[slot]

    def begin(self, dev, slot, nid):
        """Her place, made fresh the first time this woman is met in it."""
        s = self.place(dev, slot)
        if s.get("nid") != nid:
            s.clear()
            s.update(FRESH, nid=nid)
        return s

    def fruit(self, dev):
        return clamp(f_((dev.get("proc") or {}).get("fr"), FRUIT0), 0.0, FRUIT)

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

    def after(self, H, hive, dev, slot, nid, med, h, now):
        """Her place and her med over h hours: tick, bg and catch_up all come through here.  Returns (what the drip gave, in
        hours at a share of 1; what a transfusion gave, in units; whether one began)."""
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
            drift(med, dh, {k: self.rate_of(k, g) * 24.0 for k in RATES if k in med or k == "tone"})
            got += dh * g
            s["h"] = f_(s["h"]) + dh
            s["ml"] = min(CAP_ML, f_(s["ml"]) + ML_H * g * dh)
            if s["ml"] >= CAP_ML - 1e-6:
                s["ml"], s["full"] = CAP_ML, False
            left -= dh
        return got, gave, began

    # ------------------------------------------------------------------------------------------------ transfusions
    def no_unit(self, hive, dev, slot, nid):
        """Why no unit can be given her now (None: it can)."""
        s = self.look(dev, slot)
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
        self.begin(dev, slot, n.id)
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
        got, gave, began = self.after(H, hive, dev, slot, n.id, med, h, now)
        self.fill(b, h, got, gave, P.dial(dev, "warm", slot))
        if began or ah.pop("tx_ev", None):
            evs.append("transfusion")
        if was < 0.5 <= s["r"] and every(ah, "sealed", now, 40.0):
            evs.append("sealed")
        if s["full"] and every(ah, "drip", now, 200.0) or got > 0 and every(ah, "drip_slow", now, 260.0):
            evs.append("drip")
        if b.temp >= 37.0 and got > 0 and every(ah, "warm", now, 300.0):
            evs.append("warm")
        well = self.left_h(hive, dev, slot, med) <= 0.0 and s["h"] > 1.0
        if well and not s["well"]:
            evs.append("mended")
        s["well"] = well
        mirror(n, med, now)
        return evs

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
        warm = min(f_(warm, 36.6), 36.9)
        if b.temp < warm:
            b.temp = min(warm, b.temp + WARM_H * h)

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Past the end of her stay (she is never eased for failing: this is the care): rest alone."""
        med = med_of(n)
        drift(med, max(0.0, f_(dtc)) / GH, {k: self.rate_of(k, 0.0) * 24.0 for k in RATES if k in med})
        mirror(n, med, now)
        return []

    # ------------------------------------------------------------------------------------------- out of the world
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med, h = sm_med(sm), max(0.0, f_(dtc)) / GH
        s = self.begin(dev, slot, nid)
        s["r"] = KS.will(None, "refuse", REFUSE_BG)
        got, gave, _ = self.after(H, hive, dev, slot, nid, med, h, now)
        s["got"] = f_(s.get("got")) + got           # (what her body is owed when she is back: catch_up)
        if gave > 0:
            loss = blood_now(med, now)
            if loss is not None:
                blood_mark(med, loss - TX_ML * gave / f_(med.get("bmax"), 4000.0), now)
        stamp(med, now)

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        settle(H, n, now, dtc)
        s = self.begin(dev, slot, n.id)
        h = max(0.0, f_(dtc)) / GH
        self.fill(n.body, h, min(h * FULL_K, f_(s.pop("got", 0.0))), 0.0, P.dial(dev, "warm", slot), away=True)
        mirror(n, med_of(n), now)

    # ---------------------------------------------------------------------------------------------------- the tree
    def work(self, H, hive, dev, dtc, now):
        pr, st = dev.setdefault("proc", {}), dev.setdefault("st", {})
        h, occ = max(0.0, f_(dtc)) / GH, occupied(dev)
        used = 0.0
        for i, nid in occ:
            s = self.begin(dev, i, nid)
            used += USE_H * sum(dh * g for dh, g in self.spans(hive, dev, s, h))
            self.reset(H, hive, dev, i, s, now)
        owed = ECO.is_v2(hive) and f_(hive["eco"]["debt"].get("gel")) > 0
        up = 0.0 if owed or not ECO.running(dev) else USE_H * len(occ) * ECO.power_factor(hive, dev) * h
        fr = pr["fr"] = clamp(self.fruit(dev) + up - used, 0.0, FRUIT)
        pend = dev.setdefault("pend", {})
        pend["haem"] = 0.0                           # (haem is drawn by the unit, in start_unit, never by the hour)
        if fr >= FRUIT and h > 0:
            pend["gel"] = min(USE_H * len(occ), used / h)     # (a full tree swallows only what it lets down)
        else:
            pend.pop("gel", None)
        self.show(hive, dev, occ, st)
        return shown(dev, ROW["st"]) if not isinstance(st.get("dr"), list) else self.moved(dev, st)

    def show(self, hive, dev, occ, st):
        dr, tx, warm = [0.0] * 6, 0, 0.0
        for i, _ in occ:
            s = self.look(dev, i)
            g = self.share(hive, dev, s)
            dr[i] = round(clamp(0.7 * g), 2)
            self.place(dev, i)["dr"] = round(g, 2)   # (the slotmap's source)
            tx |= (1 << i) if s["txh"] > 0 and dr[i] > 0 else 0
            warm = max(warm, f_(P.dial(dev, "warm", i), 36.6) - 36.6)
        st["dr"], st["tx"] = dr, tx
        st["fr"] = round(self.fruit(dev) / FRUIT, 3)
        st["warm"] = round(clamp((0.35 if occ else 0.15) + warm / 0.3 * 0.65), 2)

    @staticmethod
    def moved(dev, st):
        """Worth telling the browsers: any drip a step over, or the rest by the row's own steps."""
        last = dev.setdefault("shown", {})
        was = last.get("dr") if isinstance(last.get("dr"), list) else []
        step = ROW["st"]["dr"]
        turn = len(was) != 6 or any(abs(a - b) >= step or (a > 0) != (b > 0) for a, b in zip(st["dr"], was))
        if turn:
            last["dr"] = list(st["dr"])
        return shown(dev, {k: v for k, v in ROW["st"].items() if k != "dr"}) or turn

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
        """The chore `carry`: a canister of gel and salt into the port at the root; the trunk swallows it at once."""
        if not hive_hand(H, hive, by) or dev.get("broken"):
            return False
        self.top_up(dev, 1.0)
        return True

    def top_up(self, dev, units):
        pr = dev.setdefault("proc", {})
        pr["fr"] = min(FRUIT, self.fruit(dev) + units)
        dev.setdefault("st", {})["fr"] = round(pr["fr"] / FRUIT, 3)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        s = self.place(dev, slot)
        if s.get("nid") == nid and s.get("well"):
            self.note(H, dev, "refilled", nid)
        s.clear()
        s.update(FRESH)

    def emergency(self, H, hive, dev, slot):
        self.place(dev, slot).update(shut=True, out=True, txh=0.0)

    # --------------------------------------------------------------------------------------- what the panel reads
    def left_h(self, hive, dev, slot, med):
        """Game hours until she is whole enough to be used again, at her drip as it runs."""
        g = self.share(hive, dev, self.look(dev, slot))
        return max([0.0] + [(f_(med.get(k)) - v) / -self.rate_of(k, g) for k, v in WHOLE.items()])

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
        st, occ = dev.get("st") or {}, dev.get("occ") or []
        nid = occ[slot] if slot is not None and slot < len(occ) else None
        s = self.look(dev, slot) if slot is not None else dict(FRESH)
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        b = n.body if n is not None else None
        g = self.share(hive, dev, s) if nid else 0.0
        fr = self.fruit(dev) / FRUIT
        v2 = ECO.is_v2(hive)
        have = {k: ECO.stock_of(hive, k) if v2 else 0.0 for k in ("gel", "salt", "water", "haem")}
        cap = {k: max(1.0, ECO.cap_of(hive, k)) if v2 else 1.0 for k in ("gel", "salt", "water")}
        debt = hive["eco"]["debt"] if v2 else {}
        owed = f_(debt.get("gel")) > 0
        bank = have["haem"]
        fit = matched(hive, nid) if nid else 0.0
        left = self.left_h(hive, dev, slot, med) if nid else 0.0
        drips = [f_(x) for x in (st.get("dr") or [0.0] * 6)]
        tx = int(f_(st.get("tx")))
        lacks = {k: clamp(f_(med.get(k))) for k in WHOLE}
        typed = bool(nid) and s["h"] >= TASTE_H - EPS
        worst = max(lacks, key=lambda k: lacks[k] - WHOLE[k])
        flow = clamp(sum(drips) / 4.2)
        rises = 0.0 if owed or not any(occ) else 1.0
        loss = f_(b.blood_loss) if b is not None else (blood_now(med, H.now()) or 0.0)

        def hrs(k):
            if not nid:
                return "-"
            d = max(0.0, (lacks[k] - WHOLE[k]) / -self.rate_of(k, g))
            return "now" if d <= 0 else "in %.1f h" % d
        return {
            "valve": not s["shut"], "line": not s["out"], "full": bool(s["full"]), "under": s["ml"] < CAP_ML,
            "spare": spare(hive, gel=EPS),
            "nounit": self.no_unit(hive, dev, slot, nid) if nid else None, "loss": loss,
            "warmed": f_(P.dial(dev, "warm", slot), 36.6) if slot is not None else 36.6,
            "ml": round(s["ml"] / 1000.0, 3), "rate": round(ML_H * g), "share": round(g, 2),
            "hunger": round(f_(b.hunger), 2) if b is not None else 0.2,
            "thirst": round(f_(b.thirst), 2) if b is not None else 0.2,
            "plasma": round(lacks["plasma"], 2), "hb": round(lacks["hb"], 2), "plt": round(lacks["plt"], 2),
            "pull": round(f_(s["r"]), 2),
            "drops": {"hz": round(min(1.8, 0.35 + 1.2 * g), 2) if g > 0 else 0.0, "amp": round(0.15 + 0.55 * min(1.0, g), 2) if g > 0 else 0.0,
                      "ph0": 0.0},
            "arm": {"l_forearm": {"knit": 1.0}},
            "face": {"brow": round(clamp(f_(s["r"])), 2), "eyes": round(clamp(1.0 - left / 24.0), 2), "mouth": 0.4},
            "type": "-" if not nid else blood_type(nid) if typed else "not tasted yet",
            "fit": "-" if not typed else "%.1f of %.1f units" % (fit, bank),
            "unit": "-" if not nid else "running" if s["txh"] > 0 else "given" if s["tx"] else "none yet",
            "unitp": round(1.0 - s["txh"] / TX_H, 2) if s["tx"] else 0.0,
            "whole": "-" if not nid else "now" if left <= 0 else "in %.1f h" % left,
            "for_blood": hrs("hb"), "for_plasma": hrs("plasma"), "for_silk": hrs("plt"),
            "why": ("Nobody lies here." if not nid else "Her line is out. Nothing reaches her." if s["out"] else
                    "Her valve is shut. She only rests." if s["shut"] else
                    "She is pulling at the line and it has sealed: half of it reaches her." if s["r"] >= 0.5 else
                    "Whole enough to be used. The hive will come for her." if left <= 0 else
                    "What was taken: %s. The tree is putting it back." % {"plasma": "her plasma", "hb": "her red cells",
                                                                          "plt": "her clotting"}[worst]),
            "mend": {"pts": [[i, round(max(0.0, lacks[worst] + self.rate_of(worst, g) * i), 3)] for i in range(0, 21, 4)], "now": 0},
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
            "bank": round(bank, 1),
            "ring": [{"who": P._txt(H.name_of(o)), "drip": "%d%%" % round(100 * drips[i]),
                      "had": "%d ml" % self.look(dev, i)["ml"], "unit": "yes" if self.look(dev, i)["tx"] else "no"}
                     for i, o in enumerate(occ) if o][:6],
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
        inv = H.s.player.inv
        key = next(iter(sorted(P._food_keys(H.s.player))), None)
        if key is None:
            return "You carry no food."
        inv.remove(key, 1)
        dev.setdefault("proc", {})["fr"] = min(FRUIT, self.fruit(dev) + 0.5)     # (the tile shows it at the next beat)
        H.s.push_inventory(conn)
        H.devices.log(dev, "poured")
        return P.Done("The root takes it. A swell starts up the trunk.")

    def do_close(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot).update(shut=True, seal_t=round(H.now(), 1))

    def do_easeout(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot).update(out=True, seal_t=round(H.now(), 1))

    # =============================================================================================== the mind's hooks
    def scores(self, c, d, cm, now):
        """Her modes.  The better she mends the more she has to lose by it: the strong-willed pull the line to stay ill."""
        lack = max(c["plasma"], c["hb"], c["plt"])
        mended = clamp(1.0 - lack / 0.3)
        beside = [f for f in c["fel"] if f[1] <= 3.0]
        return {"rest": 0.42 + 0.35 * lack + 0.2 * c["tired"] + 0.2 * c["calm"] - 0.35 * c["F"] - 0.3 * c["Ag"],
                "eat": 0.34 + 0.25 * c["disciplined"] + 0.25 * c["will"] + 0.15 * lack - 0.2 * c["Ag"],
                "refuse": 0.6 * d["resist"] + 0.3 * c["proud"] - 0.5 * c["plasma"] - 0.4 * c["tired"]
                + 0.2 * mended * c["stub"],
                "answer": (0.3 + 0.3 * c["outgoing"] + 0.2 * c["kind"] + 0.3 * c["ties"][1] - 0.3 * c["quell"]) if beside else -1.0,
                "doze": 0.15 + 0.8 * c["tired"] + (0.3 if c["night"] else 0.0) - 0.5 * c["F"] - 0.3 * c["Ag"]}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """Fed, warm, and afraid of what it is for."""
        w = n.d.get(WHERE)
        lack = max(c["plasma"], c["hb"], c["plt"])
        if lack > 0.2:
            n.mind.approach("contentment", 0.2, 0.01, None, "warmth and food, after what they took", w, now)
        elif c["held_d"] > GH:
            n.mind.approach("anxiety", 0.4, 0.015, None, "I am getting better, and I know what they do with better", w, now)

    def body_text(self, n, now):
        med = n.d.get("med") or {}
        lack = max(f_(med.get(k)) for k in WHOLE)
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
                 "fields": [("drip", "Drip", "%", "s.dr"), ("hunger", "Hunger", "", "vit.hunger"), ("thirst", "Thirst", "", "vit.thirst"),
                            ("temp", "Warmth", "C", "vit.temp"), ("plasma", "Plasma lost", "", "med.plasma")]},
        tabs={
            "held": [
                W.note("why", "What is happening to her", src="fn:why", scope="slot"),
                W.section("line", "Her line", [
                    W.meter("drip", "Drip, this stay", src="fn:ml", lo=0, hi=1.5, unit="L", dec=2, scope="slot",
                            marks=[(1.5, "her cap", 1)], tip="A litre and a half a stay. Past it the line is only kept open."),
                    W.wave("drops", "The drops", src="fn:drops", shape="breath", scope="slot"),
                    W.readout("flow", "Through the line", scope="slot", rows=[("rate", "ml an hour", "fn:rate"), ("share", "Of the hive's setting", "fn:share")]),
                    W.meter("pull", "How hard she pulls at it", src="fn:pull", lo=0, hi=1, scope="slot", marks=[(0.5, "it seals", 1)],
                            tip="She cannot tear it. It seals, and half of it stops."),
                    W.bones("arm", "Left forearm", ["l_forearm"], src="fn:arm", scope="slot")]),
                W.section("lack", "What she lacks", [
                    W.bars("needs", "Her needs", items=[("hunger", "Hunger", "fn:hunger"), ("thirst", "Thirst", "fn:thirst"),
                                                        ("plasma", "Plasma", "fn:plasma"), ("hb", "Red cells", "fn:hb"),
                                                        ("plt", "Clotting", "fn:plt")], scope="slot"),
                    W.curve("mend", "Her worst lack, from now", src="fn:mend", xhi=20, yhi=0.6, xunit="h", scope="slot",
                            marks=[(0.1, "whole enough", 1)])]),
                W.section("again", "Whole enough for", [
                    W.readout("uses", "What the hive will use again", scope="slot",
                              rows=[("for_blood", "Her blood", "fn:for_blood"), ("for_plasma", "Her plasma", "fn:for_plasma"),
                                    ("for_silk", "Her clotting", "fn:for_silk"), ("whole", "All of her", "fn:whole")],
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
                W.lamp("trunk", "The trunk", {"swallow": ("Swallowing", 0), "still": ("Still", 0), "dry": ("Nothing climbs", 2)}, src="fn:trunk"),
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
                    tip="Warms her toward this and never past it. A Wright's service puts it back.")],
        verbs=[
            Verb("full", "care", on="slot", label="Open her drip to full", tip="She mends a quarter faster. The fruit goes down the sooner.",
                 when=lambda c: ("Her drip is at full." if c.v["full"] else "Her line is shut." if not (c.v["valve"] and c.v["line"]) else
                                 "She has had her litre and a half." if not c.v["under"] else
                                 None if c.v["spare"] else "The hive holds no spare gel.")),
            Verb("transfuse", "care", on="slot", label="Return fluids", hold=1.0, tip="One unit a stay, of a type that suits her.",
                 when=lambda c: c.v["nounit"] or (None if c.v["loss"] > LOSS_MIN else "She has lost no blood to speak of.")),
            Verb("pour", "care", label="Pour food into the root", tip="Yours, not the hive's: the fruit fills for all six.",
                 when=lambda c: "The fruit is full." if f_(c.v["st.fr"]) > 0.98 else None if P._food_keys(c.player) else "You carry no food."),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "look", "breathe")),
            Verb("tap", "care", on="slot", label="Tap the couch", fx="tap", arg=ArgSpec.keys("hope", "together", "wait")),
            Verb("close", "release", on="slot", label="Close the valve", when=lambda c: None if c.v["valve"] else "The valve is shut."),
            Verb("easeout", "release", on="slot", label="Ease the line out", hold=1.0,
                 when=lambda c: "Close the valve first." if c.v["valve"] else None if c.v["line"] else "The line is out."),
            Verb("free", "release", on="slot", label="Open the cuffs", fx="free", alarm=Alarm(now=0.35, why="freed"),
                 when=lambda c: "Ease the line out first." if c.v["line"] else None),
            Verb("dripflask", "loot", label="Take a Drip Flask", effect="take:drip_flask:1", tip="Food and water, for someone too weak to eat.",
                 when=lambda c: None if spare(c.hive, gel=0.2, water=0.3) else "The rack is empty."),
            Verb("salt", "loot", label="Take salt", effect="take:salt:1", when=lambda c: None if spare(c.hive, salt=1.0) else "No spare salt.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
            Step("close", done=lambda v: not v["valve"], label="Close the valve"),
            Step("easeout", done=lambda v: not v["line"], ready=lambda v: not v["valve"], why="Close the valve first.", label="Ease the line out"),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["line"], why="Ease the line out first.", label="Open the cuffs")])],
        override="Trip the cuffs", exposure=("held_s",), states={"slack": ("fruit hangs slack", 1)},
        vit=("hr", "bp", "temp", "pain", "energy", "con"),
        cos=[Cos("fruit", "color", "Fruit glow", "#d8c890"), Cos("veins", "range", "Trunk veins", 0.5, lo=0, hi=1, step=0.05)],
        presets={"Hive": {"fruit": "#d8c890", "veins": 0.5}, "Moon": {"fruit": "#e8e8f8", "veins": 0.3}},
        logs={"refilled": "{name} refilled", "transfusion": "A unit returned to {name}", "full": "{name}'s drip opened to full",
              "poured": "A stranger fed the root"})
