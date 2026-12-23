"""The Reckoning Lattice (`lattice`, "Kaeyrek-Tesh", the ring that counts): the row is kspec/lattice.py, the words are
klines/lattice.py, the model is web/js/hollow/kind_lattice.js.

Six women sit in a ring under one great closing hand of bone and their minds do the hive's sums.  The machine sends them
nothing - no order, no pulse: it listens.  So the only one who can spoil a sum is a woman, or somebody standing beside her.

THE SUMS run in work() alone, for every place at once, in the world or out of it, in closed form between events (_run).
WHAT IT COSTS HER is one formula too (ache_rate, energy_rate): tick puts it on a woman in the world, _run on the place's own
record while she is out of it, and catch_up hands her what the record owes her.

    a sum       SUM_MH mind-hours; its light is st.sum, the ring's agreement st.cons
    reckon      + 0.05 a mind-hour (the row's makes) x ECO.rate x (1 - 0.8 dissent)(1 - 0.6 collude)
    her cost    energy - 0.06 a game hour, an ache rising 0.08 a game hour (x (1 + 0.6 dissent)) to 0.4 at the most
    out of it   at an ache of 0.4 or energy 0.15 the filaments lift by themselves and her session ends
    collusion   the ring's mean collusion over a sum, added up: at COLLUDE_RING the sum is false.  The hive goes back over it
                (cantor.cross_check): found, it is thrown away; not found, the next mission flies on it

dev["proc"]: prog (the sum under way, 0..1), gain (what it taught so far), s (six places' records, PLACE), pause_t (the ring
rests until then), lifted (places whose filaments somebody lifted), unread (sums on slates the Cantor has not read), last (the last
sum: {n, town, road, h, odds, false}), whis_t (a number goes round until then), housing, cover, set, thrown (sums thrown away).
"""
import math
import random
import zlib

from ..core import errors
from ..core.rng import clamp
from . import cantor as CANTOR
from . import devices as DV
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from .dev_basic import from_spec
from .dev_cradle import f_, has_caste, shown, unseen
from .devices import Kind, hive_hand, register
from .panel import Alarm, ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

GH = KS.GAME_HOUR                # 50 clock seconds
ROW = KS.SPECS["lattice"]
N = 6
RING_R = 2.72                    # the thrones' ring about the vault's centre (the socket blocks of its cells lie under the seats)
SEAT_H = 0.66                    # the seat's surface over the floor (over the socket blocks, which are 0.625)

SUM_MH = 4.0                     # mind-hours a sum takes: the whole ring's forty minutes, one woman's whole session
ENERGY_H = -ROW["med"]["body.energy"]["in"]          # what an hour of counting takes of her strength
ACHE_H = ROW["med"]["body.head_pain"]["in"]          # ... and puts behind her eyes
ACHE_OUT = ROW["med"]["body.head_pain"]["cap"]       # the ache at which her filaments lift
ACHE_EASE_H = 0.15               # what rest takes off it a game hour
ENERGY_OUT = 0.15
DISSENT_K, COLLUDE_K = 0.8, 0.6  # (the row's reads)
DISSENT_ACHE = 0.6
COLLUDE_BG, DISSENT_BG = ROW["mind"]["bg"]["collude"], ROW["mind"]["bg"]["dissent"]
COLLUDE_RING = 1.5               # minds agreeing on the same lie: the sum is false
COLLUDER = 0.2                   # ... and who among them the hive may find
PAUSE_S = GH                     # "every mind rests a game hour"
WHISPER_S = GH
CONS_TAU = 12.0                  # clock seconds the ring's light follows its agreement by
HOME_S = 2.0 * GH                # how long the name of her own town works in her
STALE_H = 0.2 / 24.0             # reckon goes out of date while no ring counts (a game hour's part of 0.2 a day)
SOOTHE = 0.08
UNSEEN_H = {c["job"]: c["unseen_h"] for c in ROW["chores"]}

ROADS = ("the mill road", "the ferry landing", "the well lane", "the orchard path", "the east gate", "the drovers' road",
         "the ford below the bridge", "the woodcutters' track", "the wash-house steps", "the lane behind the smithy")
PLACES = {"ruin": "the old ruin", "peak": "the high path", "site": "the old stones", "shop": "the shop door"}
HOURS = ("an hour before dawn", "at first light", "at dusk", "an hour after dusk", "two hours after dusk", "when the moon is down",
         "while the bell rings", "in the hour before rain")
PLACE_AT = ("ahead", "ahead right", "behind right", "the door side", "behind left", "ahead left")

# a place's own record.  net: the filaments rest on her hair; out: why she is out of the ring (None, "ache", "energy",
# "done", "lifted"); hp: the ache the ring has put in her head (0..0.4); e: her strength as the ring reads it (None: not
# yet); owe: strength taken and not yet handed to her body; col / dis: collusion and dissent x hours over this sum; h: hours
# counted on it; mh: over her session; cl, di: her wills as last read; give, tr: what
# her thread carries now and how it trembles (the panel's place map); ez: the machine has eased her (failing); ev: event words waiting for her
PLACE = {"nid": None, "t": 0.0, "net": True, "out": None, "hp": 0.0, "e": None, "owe": 0.0, "col": 0.0, "dis": 0.0, "h": 0.0,
         "mh": 0.0, "cl": 0.0, "di": 0.0, "give": 0.0, "tr": 0.0, "home_t": None, "ez": 0}
EV_MAX = 6
SLATES = 9                       # the ring owns nine slates: a sum goes out on one, and comes home wiped when it has been read


def centre(dev):
    """The ring's centre, world (the floor of the middle): the seats' centroid, to the half block the vault is centred on."""
    sc = dev.get("sc")
    if isinstance(sc, list) and len(sc) >= N:
        x = sum(f_(c[0]) + 0.5 for c in sc[:N]) / N
        z = sum(f_(c[2]) + 0.5 for c in sc[:N]) / N
        return [math.floor(x * 2 + 0.5) / 2.0, f_(sc[0][1]), math.floor(z * 2 + 0.5) / 2.0]
    a, f = dev.get("a") or [0, 0, 0], int(dev.get("f", 0)) & 3
    dx, dz = DV.DIRS[f]
    return [a[0] + 0.5 + dx * 3.5, float(a[1]), a[2] + 0.5 + dz * 3.5]


def seat_at(dev, slot):
    """([x, y, z], yaw) of a throne: the first straight ahead of the door-side one (the anchor's), then clockwise from above."""
    cx, cy, cz = centre(dev)
    dx, dz = DV.DIRS[int(dev.get("f", 0)) & 3]
    a = (int(slot) % N) * math.tau / N
    ux, uz = dx * math.cos(a) - dz * math.sin(a), dz * math.cos(a) + dx * math.sin(a)
    return [cx + ux * RING_R, cy + SEAT_H, cz + uz * RING_R], math.atan2(ux, uz)      # (facing the middle: -u)


def proc_of(dev):
    pr = dev.get("proc")
    if not isinstance(pr, dict):
        pr = dev["proc"] = {}
    return pr


def look(dev, slot):
    """A place's record for reading (a copy with every key)."""
    s = (dev.get("proc") or {}).get("s")
    r = s[slot] if isinstance(s, list) and isinstance(slot, int) and 0 <= slot < len(s) else None
    return dict(PLACE, **r) if isinstance(r, dict) else dict(PLACE)


def place(dev, slot):
    """... for writing."""
    pr = proc_of(dev)
    s = pr.get("s")
    if not isinstance(s, list):
        s = pr["s"] = []
    while len(s) < max(N, slot + 1):
        s.append(dict(PLACE))
    r = s[slot]
    if not isinstance(r, dict):
        r = s[slot] = dict(PLACE)
    for k, v in PLACE.items():
        r.setdefault(k, v)
    return r


def paused(dev, now):
    return f_((dev.get("proc") or {}).get("pause_t"), 0.0) > now


def effort(hive, dev):
    """How much of a mind-hour the ring really gets out of an hour now (0..1): stopped, dark or starved 0."""
    if not ECO.running(dev):
        return 0.0
    if not ECO.is_v2(hive):
        return clamp(ECO.rate(hive, dev))
    return min(1.0, ECO.rate(hive, dev) / max(0.6, f_(dev.get("mx"), 1.0)))


def turn_of(dev):
    return clamp(f_(P.dial(dev, "turn"), 1.0), 0.0, 1.0)


def bright_of(dev, slot):
    return clamp(f_(P.dial(dev, "bright", slot), 1.0), 0.0, 1.0)


def ache_rate(dev, slot, dissent, eff):
    """The ache a game hour of counting puts in her head now."""
    return ACHE_H * (1.0 + DISSENT_ACHE * dissent) * bright_of(dev, slot) * turn_of(dev) * eff


def energy_rate(dev, slot, eff):
    return ENERGY_H * bright_of(dev, slot) * turn_of(dev) * eff


class Vals(dict):
    """The panel's values, a dear one worked out when it is read (vals runs for every view of every place)."""

    def __init__(self, now, later):
        dict.__init__(self, now)
        self.later = later

    def __missing__(self, key):
        v = self[key] = self.later[key]()
        return v

    def __contains__(self, key):
        return dict.__contains__(self, key) or key in self.later

    def get(self, key, d=None):
        return self[key] if key in self else d


def tenth(t):
    """A clock time down to a tenth of a second, as an end is kept: never a moment later than it is."""
    return math.floor(t * 10.0) / 10.0


def strength(c):
    """Her strength as the panel's load reads it: her body in the world, the ring's own reckoning of it out of it."""
    if c.n is not None:
        return f_(c.n.body.energy, 0.8)
    e = look(c.dev, c.slot)["e"] if c.slot is not None else None
    return 0.85 if e is None else e


@register
@from_spec
class Lattice(Kind):
    kind = "lattice"
    eco_puts = ("reckon",)

    # ---------------------------------------------------------------------------------------------- where, and its state
    def body_at(self, dev, slot, n=None):
        return seat_at(dev, slot)

    def st0(self, dev):
        return {"sum": 0.0, "cons": 0.0, "cnt": 0, "mind": 0, "pause": 0, "fal": 0, "slates": 0, "clue": 0}

    def _fresh(self, H, dev, slot, nid, now):
        r = place(dev, slot)
        r.clear()
        r.update(PLACE, nid=nid, t=round(now, 2))
        return r

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        r = self._fresh(H, dev, slot, n.id, now)
        r["e"] = round(f_(n.body.energy, 0.8), 5)
        r["hp"] = round(min(ACHE_OUT, head_of(n.body)), 5)         # (an ache she came in with counts: it is her head)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        r = look(dev, slot)
        if n is not None and r["nid"] == nid:
            self._hand(dev, slot, n, ache=False)                   # (the last minutes' strength; her head is let alone)
        self._fresh(H, dev, slot, None, 0.0)
        self._count_lifted(dev)

    def give_back(self, H, hive, dev, slot, nid, n):
        return 0.0                                                 # (it takes nothing of her that it could keep)

    @staticmethod
    def _count_lifted(dev):
        occ = dev.get("occ") or ()
        proc_of(dev)["lifted"] = sum(1 for i, o in enumerate(occ) if o and not look(dev, i)["net"] and look(dev, i)["out"] is None)

    # ------------------------------------------------------------------------------------------------ her share of it
    def _hand(self, dev, slot, n, ache=True):
        """What the ring took since she was last seen to, onto her body: her strength, and the ache held at its level."""
        r = place(dev, slot)
        owe = f_(r["owe"])
        if owe:
            b = n.body
            b.energy = max(min(b.energy, ENERGY_OUT - 0.02), b.energy - owe)
            r["owe"] = 0.0
        r["e"] = round(f_(n.body.energy, 0.5), 6)
        if ache and r["hp"] > 0.0:
            DV.ache(n.body, "head", min(ACHE_OUT, r["hp"]))

    def _mine(self, H, hive, dev, slot, n, ah, now):
        """Her place's record, her wills read into it, the body's own strength read back from her."""
        if look(dev, slot)["nid"] != n.id:
            self.on_enter(H, hive, dev, slot, n, ah, now)
        r = place(dev, slot)
        col, dis = self.wills(ah)
        r["cl"], r["di"] = round(col, 3), round(dis, 3)
        return r

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        r = self._mine(H, hive, dev, slot, n, ah, now)
        self._hand(dev, slot, n)
        if r["net"] and r["out"] is None:                          # (a head that aches this much, or strength gone, from anywhere)
            h = head_of(n.body)                                    # (0.005: her body mends a hair of it before this is read)
            why = "ache" if h >= ACHE_OUT - 0.005 and h > r["hp"] + 0.01 else \
                "energy" if f_(n.body.energy, 1.0) < ENERGY_OUT else None
            if why:
                self._drop(H, dev, {"r": r, "slot": slot, "nid": n.id}, why, now - dtc)
        eff = effort(hive, dev)
        rest = min(dtc, max(0.0, f_(proc_of(dev).get("pause_t")) - (now - dtc)))       # (the part of this second it is paused)
        on = dtc - rest if eff > 0 and r["net"] and r["out"] is None else 0.0
        if on > 0:
            dhp, de = ache_rate(dev, slot, r["di"], eff) / GH, energy_rate(dev, slot, eff) / GH
            full = min(on, max(0.0, ACHE_OUT - r["hp"]) / dhp if dhp > 0 else on, max(0.0, r["e"] - ENERGY_OUT) / de if de > 0 else on)
            r["hp"] = min(ACHE_OUT, r["hp"] + dhp * full)
            r["owe"] = f_(r["owe"]) + de * full
            r["mh"] = round(r["mh"] + full / GH * eff, 6)
            why = "ache" if r["hp"] >= ACHE_OUT - 1e-7 else "energy" if r["e"] - r["owe"] <= ENERGY_OUT + 1e-7 else None
            if why:
                self._drop(H, dev, {"r": r, "slot": slot, "nid": n.id}, why, now - on + full)
            elif r["hp"] >= 0.25 and not r.get("felt"):
                r["felt"] = 1
                self._say(H, dev, slot, "ache")
        self._ease_head(r, dtc - on)
        self._hand(dev, slot, n)
        ev = r.pop("ev", None)
        return list(ev) if isinstance(ev, list) else []

    @staticmethod
    def _ease_head(r, secs):
        if secs > 0 and r["hp"] > 0:
            r["hp"] = max(0.0, r["hp"] - ACHE_EASE_H * secs / GH)
            if r["hp"] < 0.12:
                r.pop("felt", None)

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Failing, or her session over: the ring asks nothing of her.  What it owes her she still gets, and its last words."""
        r = self._mine(H, hive, dev, slot, n, ah, now)
        self._ease_head(r, dtc)
        self._hand(dev, slot, n)
        ev = r.pop("ev", None)
        return list(ev) if isinstance(ev, list) else []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        super().catch_up(H, hive, dev, slot, n, ah, dtc, now)
        r = place(dev, slot)
        if r["nid"] == n.id:
            self._hand(dev, slot, n)
            r.pop("ev", None)                                      # (what the sphere said while nobody was there is past)

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        r = place(dev, slot)
        if r["nid"] in (None, nid) and r["out"] is None:
            r["out"] = "done"
        if r["mh"] >= 2.0 and r["dis"] < 0.3 * max(r["h"], 1e-6):
            CANTOR.note(hive, nid, "best", kind=self.kind, now=now)

    # -------------------------------------------------------------------------------------------------- the ring's hours
    def wills(self, ah):
        """(collusion, dissent) of one woman now: her own in the world, the row's constants out of it (ah None)."""
        if ah is None:
            return COLLUDE_BG, DISSENT_BG
        return clamp(f_(ah.get("collude"))), clamp(f_(ah.get("dissent")))

    def _minds(self, H, dev, now):
        """The places as this turn finds them: [{slot, r, collude, dissent, end, ok}] - ok: she may be asked to count at all."""
        out = []
        for o in ECO.occ_of(H, dev).get(dev.get("id")) or ():
            slot, nid = o["slot"], o["nid"]
            if slot >= N:
                continue
            r = place(dev, slot)
            if r["nid"] != nid:                                    # (put in out of the world: on_enter never ran)
                r = self._fresh(H, dev, slot, nid, now)
                r["t"] = None
            ah = o["ah"]
            sm = H.s.npcs.index.get(nid) or {}
            tk = sm.get("taken") if isinstance(sm.get("taken"), dict) else {}
            end = f_((ah or tk).get("end_t"), math.inf) if (ah or tk).get("end_t") is not None else math.inf
            if r["e"] is None:
                r["e"] = 0.85
            col, dis = self.wills(ah)
            r["cl"], r["di"], r["ez"] = round(col, 3), round(dis, 3), 1 if o["failing"] else 0
            out.append({"slot": slot, "nid": nid, "r": r, "in": ah is not None, "col": col, "dis": dis, "end": end, "ok": not o["failing"]})
        return out

    def _counts(self, m, t, pause):
        r = m["r"]
        return (m["ok"] and r["net"] and r["out"] is None and t < m["end"] - 1e-9 and t >= pause - 1e-9
                and (r["t"] is None or t >= r["t"] - 1e-9))

    def work(self, H, hive, dev, dtc, now):
        try:
            self._run(H, hive, dev, max(0.0, f_(dtc)), now)
            self._unseen(H, hive, dev, dtc, now)
        except Exception:
            errors.report("the Reckoning Lattice at its sums", who=dev.get("id"))
        self._show(hive, dev, now)
        self._clue(H, hive, dev)
        return shown(dev, ROW["st"])

    @staticmethod
    def _clue(H, hive, dev):
        """The clue stands in the housing's glyph from the start, not from the first time somebody opens the panel."""
        if not (dev.get("st") or {}).get("clue"):
            P.ensure_clues(H, hive, dev)

    def _run(self, H, hive, dev, dtc, now):
        pr, st = proc_of(dev), dev.setdefault("st", {})
        minds = self._minds(H, dev, now)
        eff = effort(hive, dev)
        rate = ECO.rate(hive, dev) if eff > 0 else 0.0
        made = f_(ROW["makes"]["reckon"]) * rate
        turn = turn_of(dev)
        pause = f_(pr.get("pause_t"), 0.0)
        prog, gain, cons = f_(pr.get("prog")), f_(pr.get("gain")), f_(pr.get("cons"))
        t, idle_h, guard = now - dtc, 0.0, 0
        while t < now - 1e-9 and guard < 600:
            guard += 1
            act = [m for m in minds if eff > 0 and self._counts(m, t, pause)]
            # the next thing that changes a rate: a pause's end, a session's end, an entry, an ache or a strength at its end,
            # a sum done
            step = now - t
            if pause > t:
                step = min(step, pause - t)
            for m in minds:
                if m["end"] > t:
                    step = min(step, m["end"] - t)
                if m["r"]["t"] is not None and m["r"]["t"] > t:
                    step = min(step, m["r"]["t"] - t)
            pace = 0.0
            for m in act:
                m["share"] = (1.0 - DISSENT_K * m["dis"]) * bright_of(dev, m["slot"])
                m["dhp"] = 0.0 if m["in"] else ache_rate(dev, m["slot"], m["dis"], eff) / GH       # (in the world: tick's)
                m["de"] = 0.0 if m["in"] else energy_rate(dev, m["slot"], eff) / GH
                pace += m["share"] * eff * turn / GH / SUM_MH
                if m["dhp"] > 0:
                    step = min(step, max(0.0, ACHE_OUT - m["r"]["hp"]) / m["dhp"])
                if m["de"] > 0:
                    step = min(step, max(0.0, m["r"]["e"] - ENERGY_OUT) / m["de"])
            if pace > 0:
                step = min(step, max(0.0, 1.0 - prog) / pace)
            step = max(step, 1e-6)
            h = step / GH
            for m in minds:
                r = m["r"]
                if m in act:
                    if not m["in"]:
                        r["hp"] = min(ACHE_OUT, r["hp"] + m["dhp"] * step)
                        r["e"] -= m["de"] * step
                        r["owe"] += m["de"] * step
                        r["mh"] += h * eff
                    r["col"] += m["col"] * h
                    r["dis"] += m["dis"] * h
                    r["h"] += h
                    gain += made * turn * m["share"] * (1.0 - COLLUDE_K * m["col"]) * h
                elif not m["in"]:
                    self._ease_head(r, step)
            prog += pace * step
            want = sum(1.0 - DISSENT_K * m["dis"] for m in act) / N
            cons = want + (cons - want) * math.exp(-step / CONS_TAU)
            if not act:
                idle_h += h
            t += step
            for m in act:
                r = m["r"]
                why = None if m["in"] else "ache" if r["hp"] >= ACHE_OUT - 1e-7 else "energy" if r["e"] <= ENERGY_OUT + 1e-7 else None
                if why:
                    self._drop(H, dev, m, why, t)
            if pace > 0 and prog >= 1.0 - 1e-6:
                prog = max(0.0, prog - 1.0)
                gain = self._sum(H, hive, dev, minds, gain, t)
        # knowledge comes as it is counted; what a sum taught is known apart until it is agreed (a lie found takes it back)
        have = f_(pr.get("gain"))
        d = gain - have if gain >= have else gain
        if ECO.is_v2(hive):
            if d > 0:
                ECO.learn(hive, "reckon", d)
            elif idle_h > 0:
                ECO.learn(hive, "reckon", -STALE_H * idle_h)
        pr["prog"], pr["gain"], pr["cons"] = round(prog, 7), round(gain, 8), round(cons, 5)
        st["cnt"] = int(f_(st.get("cnt")))
        for m in minds:
            r = m["r"]
            if r["t"] is None:
                r["t"] = round(now - dtc, 2)

    def _drop(self, H, dev, m, why, t):
        """Her head or her strength is spent: the filaments lift by themselves, and her session is over."""
        r = m["r"]
        r["out"], r["net"] = why, False
        DV.lower_end(H, m["nid"], tenth(t))
        self._say(H, dev, m["slot"], "spent")
        H.devices.log(dev, "spent", name=first_name(H, m["nid"]))

    def _say(self, H, dev, slot, word):
        """An event word for the woman in a place (heard on her next second in the world)."""
        occ = dev.get("occ") or ()
        nid = occ[slot] if slot < len(occ) else None
        if not nid or H.s.npcs.active.get(nid) is None:
            return
        r = place(dev, slot)
        ev = r.get("ev")
        if not isinstance(ev, list):
            ev = r["ev"] = []
        if word not in ev and len(ev) < EV_MAX:
            ev.append(word)

    def _say_all(self, H, dev, word):
        for i, o in enumerate(dev.get("occ") or ()):
            if o:
                self._say(H, dev, i, word)

    # -------------------------------------------------------------------------------------------------------- a sum done
    def _sum(self, H, hive, dev, minds, gain, t):
        """The ring agrees on a sum: what it says, whether it is true, and what the hive makes of it.  Returns the gain the next
        sum starts with (0)."""
        pr, st = proc_of(dev), dev["st"]
        n = int(f_(st.get("cnt"))) + 1
        st["cnt"] = n
        ring, liars, stub = 0.0, [], None
        for m in minds:
            r = m["r"]
            c = r["col"] / r["h"] if r["h"] > 1e-9 else 0.0
            d = r["dis"] / r["h"] if r["h"] > 1e-9 else 0.0
            ring += c
            if c >= COLLUDER:
                liars.append(m["nid"])
            if d >= 0.6 and (stub is None or d > stub[0]):
                stub = (d, m["nid"])
            r["col"], r["dis"], r["h"] = 0.0, 0.0, 0.0
        said = self._words(H, hive, dev, n)
        lie = ring >= COLLUDE_RING
        said["false"] = lie
        found = bool(lie and CANTOR.cross_check(H, hive, dev, liars, t))
        pr["ring"] = round(ring, 3)
        if stub is not None and ECO.is_v2(hive):
            CANTOR.note(hive, stub[1], "falter", now=t)
        if found:
            # the sum is thrown away, and what it had taught with it
            pr["thrown"] = int(f_(pr.get("thrown"))) + 1
            if ECO.is_v2(hive):
                ECO.learn(hive, "reckon", -f_(pr.get("gain")))
            pr["gain"] = 0.0
            H.devices.log(dev, "collusion", 1)
            self._say_all(H, dev, "check")
        else:
            if ECO.is_v2(hive):
                ECO.learn(hive, "reckon", max(0.0, gain - f_(pr.get("gain"))))
            pr["gain"] = 0.0
            pr["last"] = said
            pr["unread"] = min(SLATES, int(f_(pr.get("unread"))) + 1)
            H.devices.log(dev, "sum", words=sum_words(said))
            for m in minds:
                sm = H.s.npcs.index.get(m["nid"]) or {}
                if said.get("tid") and sm.get("town") == said["tid"]:
                    m["r"]["home_t"] = round(t, 1)
                    self._say(H, dev, m["slot"], "home")
                elif lie and m["nid"] in liars:
                    self._say(H, dev, m["slot"], "false")
                else:
                    self._say(H, dev, m["slot"], "sum")
        pr["spoken"] = [round(t, 1), "lie" if found else "sum"]
        return 0.0

    def _words(self, H, hive, dev, n):
        """What the sum says: a town the hive knows, a road, an hour, the odds (the better the more it has learned)."""
        rng = random.Random(zlib.crc32(("%s|%s|%d" % (hive.get("id"), dev.get("id"), n)).encode()))
        known = hive.get("known") if isinstance(hive.get("known"), dict) else {}
        towns = sorted((str(k), v) for k, v in known.items() if isinstance(v, dict) and v.get("name"))
        kp = hive.get("known_places") if isinstance(hive.get("known_places"), dict) else {}
        tid, town = None, None
        if towns:
            tid, v = towns[rng.randrange(len(towns))]
            town = str(v["name"])[:24]
        near = sorted(str(p.get("kind")) for p in kp.values() if isinstance(p, dict) and p.get("kind") in PLACES)
        road = PLACES[near[rng.randrange(len(near))]] if near and rng.random() < 0.35 else ROADS[rng.randrange(len(ROADS))]
        odds = clamp(0.35 + 0.45 * f_(ECO.study(hive, "reckon")) + rng.uniform(-0.08, 0.08), 0.05, 0.95)
        return {"n": n, "tid": tid, "town": town, "road": road, "h": HOURS[rng.randrange(len(HOURS))], "odds": round(odds, 2)}

    def _show(self, hive, dev, now):
        """What the tile says (st), from the process."""
        pr, st = proc_of(dev), dev.setdefault("st", {})
        st["sum"] = round(clamp(f_(pr.get("prog"))), 3)
        st["cons"] = round(clamp(f_(pr.get("cons"))), 3)
        st["pause"] = 1 if paused(dev, now) else 0
        bits, ring = 0, 0.0
        run = effort(hive, dev) > 0 and not st["pause"]
        for i, o in enumerate((dev.get("occ") or ())[:N]):
            if not o:
                continue
            r = place(dev, i)
            r["give"] = r["tr"] = 0.0
            if run and r["net"] and r["out"] is None:
                bits |= 1 << i
                ring += r["cl"]
                r["give"] = round((1.0 - DISSENT_K * r["di"]) * bright_of(dev, i), 2)
                r["tr"] = round(max(0.0, r["cl"] - COLLUDE_BG), 2)
        st["mind"] = bits
        fal = 1 if ring >= COLLUDE_RING else 0
        if pr.get("fed") and not ((hive.get("eco") or {}).get("missions_v2") or {}).get("false_sum"):
            pr.pop("fed", None)                                    # (the mission it was meant for has flown)
        fal |= 2 if pr.get("fed") else 0
        fal |= 4 if pr.get("housing") else 0
        fal |= 8 if f_(pr.get("whis_t"), 0.0) > now else 0
        st["fal"] = fal
        st["slates"] = min(SLATES, max(0, int(f_(pr.get("unread")))))

    # ------------------------------------------------------------------------------------------------- the hive's own hands
    def _unseen(self, H, hive, dev, dtc, now):
        """Where nobody is watching the hive's chores happen by themselves, later than they would be done by hand."""
        pr = proc_of(dev)
        for job, on, fn in (("restart", not ECO.running(dev) and not dev.get("broken"), self.restart),
                            ("relay", f_(pr.get("lifted")) >= 1 and not dev.get("broken"), self.relay),
                            ("read", f_(pr.get("unread")) >= 1, self.read_sum)):
            key = job + "_t"
            if not on:
                pr.pop(key, None)
                continue
            t0 = f_(pr.setdefault(key, round(now - f_(dtc), 1)))
            caste = "cantor" if job == "read" else "wright"
            if now - t0 >= UNSEEN_H[job] * GH - 1e-6 and unseen(H, dev) and has_caste(H, hive, caste):
                fn(H, hive, dev, "hive")

    def restart(self, H, hive, dev, by=None, push=True):
        """A Wright's hand: the hood taken off the sphere, the housing shut; the ring counts again."""
        try:
            if not hive_hand(H, hive, by) or dev.get("broken") or ECO.running(dev):
                return False
            ECO.resume(dev, by, hive=hive)
            pr = proc_of(dev)
            for k in ("hood", "housing", "set", "restart_t"):
                pr.pop(k, None)
            if push:
                H.devices.log(dev, "restart")
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: restarting the Lattice", who=(dev or {}).get("id"))
            return False

    def relay(self, H, hive, dev, by=None):
        """The machine's own arm lets the filaments down again (worked from the back of the throne; never on her, never the
        player's hand, and never on a woman who is spent)."""
        if not hive_hand(H, hive, by) or dev.get("broken"):
            return False
        did = 0
        for i, o in enumerate(dev.get("occ") or ()):
            r = place(dev, i) if o else None
            if r is not None and not r["net"] and r["out"] is None:
                r["net"] = True
                did += 1
        self._count_lifted(dev)
        proc_of(dev).pop("relay_t", None)
        if did:
            H.devices.log(dev, "relay", n=did)
            H.devices.touch(dev, now=True)
        return did > 0

    def read_sum(self, H, hive, dev, by=None):
        """The Cantor stands at the rack and reads what is written there; the slates ride home, wiped."""
        pr = proc_of(dev)
        if not hive_hand(H, hive, by) or f_(pr.get("unread")) < 1:
            return False
        pr["heard"] = int(f_(pr.get("heard"))) + int(f_(pr.get("unread")))
        pr["unread"] = 0
        pr.pop("read_t", None)
        H.devices.log(dev, "read")
        return True

    # ------------------------------------------------------------------------------------------------------- her mind
    def scores(self, c, d, cm, now):
        """What a woman in the ring does with the counting.  Clever and quiet women lie to it; proud and stubborn ones argue."""
        nb = f_(cm.get("lat_nb"))                                  # (how far the two beside her agree on the wrong number)
        home = 0.35 if f_(cm.get("lat_home"), -1e9) > now else 0.0 # (it has said the name of her own town)
        whis = 0.3 * c["courage"] + 0.15 if f_(cm.get("lat_whis"), -1e9) > now else 0.0
        push = f_(cm.get("lat_dis"))                               # (another already argues with it: one is enough)
        head = clamp(f_(cm.get("lat_hp")) / ACHE_OUT)
        worn = clamp(c["tired"] * 0.8 + 0.7 * head - 0.25)
        return {"reckon": 0.42 + 0.3 * c["disciplined"] + 0.25 * c["intellectual"] + 0.2 * c["calm"] + 0.1 * c["F"]
                          - 0.2 * c["Ag"] - 0.25 * head,
                "collude": 0.5 * d["resist"] + 0.4 * c["kind"] + 0.35 * nb + 0.15 * c["selfc"] + home + whis
                           + 0.2 * f_(c.get("nres")) - 0.45 * c["F"] * (1.0 - c["courage"]) - 0.3 * c["quell"],
                "dissent": 0.55 * d["resist"] + 0.45 * c["stub"] + 0.25 * c["Ag"] + 0.4 * home - 0.35 * push - 0.35 * nb
                           - 0.3 * c["selfc"] - 0.45 * head,
                "strain": worn + 0.25 * d["weak"],
                "drift": d["numb"] + 0.25 * head + 0.13 * min(4.0, c["held_d"] / GH) + 0.15 * c["calm"] + (0.15 if c["night"] else 0.0)}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """Each real second: what the counting is like, and what the ring round her is doing (read by scores the next second)."""
        get = getattr(getattr(H, "devices", None), "get", None)       # (a stand-in world may keep no devices)
        hive, dev = (get(ah.get("dev")) or (None, None)) if get else (None, None)
        slot = ah.get("slot")
        if dev is None or not isinstance(slot, int):
            return
        r, pr = look(dev, slot), dev.get("proc") or {}
        occ = dev.get("occ") or ()
        near, argue = 0.0, 0.0
        for i, o in enumerate(occ[:N]):
            if not o or i == slot:
                continue
            q = look(dev, i)
            if not q["net"] or q["out"] is not None:
                continue
            if (i - slot) % N in (1, N - 1):
                near += 0.5 * q["cl"]
            argue = max(argue, q["di"])
        cm["lat_nb"], cm["lat_dis"], cm["lat_hp"] = round(near, 3), round(argue, 3), round(r["hp"], 3)
        cm["lat_home"] = f_(r["home_t"]) + HOME_S if r["home_t"] is not None else -1e9
        cm["lat_whis"] = f_(pr.get("whis_t"), -1e9)
        w = hive.get("name")
        if r["hp"] > 0.12 and r["net"]:
            n.mind.approach("discomfort", 0.15 + r["hp"], 0.03, None, "my head aches from the numbers going round in it", w, now)
        if c["held_d"] > 2.5 * GH and r["net"]:
            n.mind.approach("boredom", 0.3, 0.01, None, "sums, and more sums, and none of them mine", w, now)
        if near > 0.35 and r["cl"] > 0.35:
            n.mind.approach("affection", 0.3, 0.01, None, "the women beside me gave the same wrong number and never looked at me", w, now)
            cm["hope"] = clamp((cm.get("hope") or 0.0) + 0.0015 * dt)

    def body_text(self, n, now):
        p = f_(head_of(n.body))
        s = "The ring of bone on your hair and its threads weigh almost nothing. " if f_((n.d.get("ahold") or {}).get("t"), now) > now - GH else ""
        if p > 0.28:
            return s + "Your head aches behind both eyes, and the light of the sphere makes it worse."
        if p > 0.1:
            return s + "There is an ache starting behind your eyes."
        return s + "Numbers move through your head that you did not put there."

    # ------------------------------------------------------------------------------------------------------- the panel
    def snap(self, H, dev, slot, n, ah):
        r = look(dev, slot)
        return {"nt": 1 if r["net"] else 0, "hp": round(r["hp"], 2)}

    def vitals(self, H, dev, slot, n, sm):
        return {}

    def ahead(self, hive, dev, slot, r, now, secs):
        """(ache, energy) the machine will still cost her over its next hour within secs, at the rates tick and _run use - for a
        mind that only counts: what arguing adds is hers, and the panel shows it apart (dhp)."""
        if not r["net"] or r["out"] is not None:
            return 0.0, 0.0
        s = min(GH, max(0.0, secs - max(0.0, f_((dev.get("proc") or {}).get("pause_t")) - now)))      # (an hour of counting)
        eff = effort(hive, dev)
        dhp, de = ache_rate(dev, slot, 0.0, eff) / GH, energy_rate(dev, slot, eff) / GH
        if dhp > 0:
            s = min(s, max(0.0, ACHE_OUT - r["hp"]) / dhp)
        if de > 0 and r["e"] is not None:
            s = min(s, max(0.0, r["e"] - ENERGY_OUT) / de)
        return dhp * s, de * s

    def exposure(self, H, hive, dev, slot, n, sm):
        r = look(dev, slot)
        now = H.now()
        ache, energy = self.ahead(hive, dev, slot, r, now, P.horizon_s(H, hive, dev, slot, self, n, sm))
        return {"head": ache, "energy": energy}

    def drop_t(self, hive, dev, slot, now, scale=1.0):
        """The clock time her head or her strength would put her out of the ring at the rates that hold now (x scale), or None."""
        r = look(dev, slot)
        eff = effort(hive, dev)
        if eff <= 0 or not r["net"] or r["out"] is not None:
            return None
        dhp, de = ache_rate(dev, slot, r["di"], eff) * scale / GH, energy_rate(dev, slot, eff) * scale / GH
        s = min(max(0.0, ACHE_OUT - r["hp"]) / dhp if dhp > 0 else math.inf,
                max(0.0, r["e"] - ENERGY_OUT) / de if de > 0 and r["e"] is not None else math.inf)
        return None if s == math.inf else now + max(0.0, f_((dev.get("proc") or {}).get("pause_t")) - now) + s

    def keep_ends(self, H, hive, dev, only=None, scale=1.0):
        """Before anything that spares them: nobody's stay grows longer for a kindness.  Whoever would have been out of the ring
        sooner than her session's end keeps that hour as her end."""
        now = H.now()
        for i, nid in enumerate((dev.get("occ") or ())[:N]):
            if nid and (only is None or i == only):
                t = self.drop_t(hive, dev, i, now, scale)
                if t is not None:
                    DV.lower_end(H, nid, tenth(t))

    def scale_session(self, H, hive, dev, slot, p, old, new):
        if f_(new) > 0:
            self.keep_ends(H, hive, dev, slot if p == "bright" else None, f_(old, 1.0) / f_(new, 1.0))

    def emergency(self, H, hive, dev, slot):
        self.keep_ends(H, hive, dev, slot)
        place(dev, slot)["net"] = False
        self._count_lifted(dev)

    def lamp(self, H, hive, dev):
        if paused(dev, H.now()) and any(dev.get("occ") or ()):
            return "resting"
        return None

    def vals(self, H, hive, dev, slot, n, sm):
        st, pr, now = dev.get("st") or {}, dev.get("proc") or {}, H.now()
        occ = list(dev.get("occ") or ())[:N]
        occ += [None] * (N - len(occ))
        eff = effort(hive, dev)
        hood, rest = not ECO.running(dev), paused(dev, now)
        run = eff > 0 and not rest
        rows = [look(dev, i) for i in range(N)]
        there = isinstance(slot, int) and 0 <= slot < N
        r = rows[slot] if there else dict(PLACE)
        held = there and bool(occ[slot])
        if held and n is not None and (n.d.get("ahold") or {}).get("ease"):
            r["ez"] = 1                                            # (the machine has eased her: it asks nothing of her)
        on = [bool(run and o and q["net"] and q["out"] is None and not q["ez"]) for o, q in zip(occ, rows)]
        mine = held and on[slot]
        ring = sum(q["cl"] for q, k in zip(rows, on) if k)
        prog, cons = clamp(f_(pr.get("prog"))), f_(st.get("cons"))
        last = pr.get("last") if isinstance(pr.get("last"), dict) else None
        rk = f_(ECO.study(hive, "reckon"))
        head = head_of(n.body) if n is not None else r["hp"]
        energy = f_(n.body.energy, 0.8) if n is not None else (r["e"] if r["e"] is not None else 0.85)
        fed = bool(((hive.get("eco") or {}).get("missions_v2") or {}).get("false_sum"))
        dhp = ache_rate(dev, slot, r["di"], eff) if mine else 0.0
        size = lambda key: len(hive[key]) if isinstance(hive.get(key), dict) else 0                      # noqa: E731

        def nextw():
            pace = sum(V["shares"]) * eff * turn_of(dev) / SUM_MH                                        # (sums a game hour)
            return ("hooded: it counts nothing" if hood else "at rest" if rest else "nobody is counting" if pace <= 0 else
                    "agreed in about %s" % T.held_words((1.0 - prog) / pace * GH))

        V = Vals({
            "head": round(min(1.0, head), 3), "energy": round(clamp(energy), 3), "net": bool(r["net"]) if held else None,
            "out": r["out"], "resting": rest, "hooded": hood, "housing": bool(pr.get("housing")), "set": bool(pr.get("set")),
            "whispered": f_(pr.get("whis_t")) > now, "fed": fed, "thrown": int(f_(pr.get("thrown"))),
            "unread": int(f_(pr.get("unread"))), "mh": round(r["mh"], 2), "dhp": round(dhp, 3),
        }, {                                                       # (from here on: worked out when somebody reads it)
            # what each gives, how each thread trembles
            "shares": lambda: [round((1.0 - DISSENT_K * q["di"]) * bright_of(dev, i), 2) if on[i] else 0.0 for i, q in enumerate(rows)],
            "jit": lambda: [round(max(0.0, q["cl"] - COLLUDE_BG), 2) if on[i] else 0.0 for i, q in enumerate(rows)],
            "ringrow": lambda: {"cells": V["shares"]},
            "minds": lambda: "%d of 6" % sum(on), "towns": lambda: size("known"), "places": lambda: size("known_places"),
            "de": lambda: round(energy_rate(dev, slot, eff) if mine else 0.0, 3),
            "consw": lambda: ("silent" if not any(on) else
                              "falling into step" if cons < sum(1.0 - DISSENT_K * q["di"] for q, k in zip(rows, on) if k) / N - 0.15 else
                              "at odds" if cons < 0.35 else "agreeing" if cons < 0.75 else "of one mind"),
            "sumw": lambda: sum_words(last) if last else "No sum agreed yet.",
            "nextw": nextw,
            "oddsw": lambda: ("The hive reckons its missions %d in 100 better for this ring." % round(50 * rk)) if rk >= 0.01 else
                             "This ring has taught the hive nothing yet.",
            "sheword": lambda: her_word(r, held, rest, hood),
            "left": lambda: ("the filaments are off" if held and not r["net"] else "at rest" if rest else
                             T.held_words(max(0.0, ACHE_OUT - r["hp"]) / dhp * GH) if dhp > 0 else "nothing asked of her"),
            "flow": lambda: {"e": dict([("t%d" % i, x) for i, x in enumerate(V["shares"])], say=0.0 if hood else prog, home=clamp(rk)),
                             "n": {"sphere": 0 if any(on) else 1, "hive": 0 if rk > 0.05 else 1}},
            "map": lambda: self._map(hive, last, now),
            "wave": lambda: {"hz": 0.4 if mine else 0.0, "amp": round(0.2 + 0.7 * V["shares"][slot], 2) if held else 0.0, "ph0": 0.0},
            "face": lambda: {"brow": round(clamp(head / ACHE_OUT), 2), "eyes": 0.8 if r["net"] else 0.4, "mouth": 0.35 if mine else 0.1},
            "sixth": lambda: {"pts": [[k, round(min(ACHE_OUT, r["hp"] + dhp * k), 3)] for k in range(5)], "now": 0},
            "who": lambda: [{"who": first_name(H, o) if o else "nobody", "at": PLACE_AT[i], "does": her_word(rows[i], bool(o), rest, hood)}
                            for i, o in enumerate(occ)],
            "mission": lambda: ("a false sum is waiting for it" if fed else "it will fly on what this ring says" if last else "it will fly blind"),
            "falsew": lambda: ("One or two threads run out of step, never the same ones." if ring >= COLLUDE_RING else
                               "Somebody's thread trembles now and then." if ring >= 0.5 else "The six threads run even."),
            "hoodst": lambda: "hooded" if hood else "resting" if rest else "turning" if any(on) else "still",
        })
        return V

    @staticmethod
    def _map(hive, last, now):
        """The sphere's own picture of the last sum: the hive, the road, the town."""
        if not last:
            return {"tok": [], "e": {}}
        k = (now * 0.02) % 1.0
        return {"tok": [{"id": "m", "e": "road" if k < 0.5 else "lane", "t": round((k * 2) % 1.0, 2), "tone": 1 if last.get("false") else 0,
                         "label": (last.get("town") or "somewhere")}], "e": {}}

    # ---- what the hands do
    def do_pause(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev)
        proc_of(dev)["pause_t"] = round(H.now() + PAUSE_S, 1)
        dev["st"]["pause"] = 1
        self._say_all(H, dev, "quiet")
        H.devices.log(dev, "pause")

    def do_lift(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev, slot)
        place(dev, slot)["net"] = False
        place(dev, slot).update(give=0.0, tr=0.0)
        self._count_lifted(dev)
        dev["st"]["mind"] = int(f_(dev["st"].get("mind"))) & ~(1 << slot)

    def do_easeseat(self, H, hive, dev, slot, arg, by, conn):
        DV.lower_end(H, dev["occ"][slot], tenth(H.now()))

    def do_soothe(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev, slot)
        r = place(dev, slot)
        r["hp"] = max(0.0, r["hp"] - SOOTHE)
        n = H.s.npcs.active.get(dev["occ"][slot])
        p = DV.body_part(n.body, "head") if n is not None else None
        if p is not None:
            p["pain"] = round(max(0.0, f_(p.get("pain")) - SOOTHE), 4)

    def do_housing(self, H, hive, dev, slot, arg, by, conn):
        proc_of(dev)["housing"] = 1
        dev["st"]["fal"] = int(f_(dev["st"].get("fal"))) | 4

    def do_rings(self, H, hive, dev, slot, arg, by, conn):
        pr = proc_of(dev)
        if not pr.get("housing"):
            return "Open the housing first."                       # (a lock has no words for a `when`: 02_panel 4.6)
        pr["set"] = 1
        return None

    def do_closeh(self, H, hive, dev, slot, arg, by, conn):
        pr = proc_of(dev)
        for k in ("housing", "set"):
            pr.pop(k, None)
        pr["fed"] = 1                                              # (its effect= is the false sum itself)
        dev["st"]["fal"] = (int(f_(dev["st"].get("fal"))) | 2) & ~4

    def do_hood(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev)
        proc_of(dev)["hood"] = 1
        self._say_all(H, dev, "quiet")

    def do_whisper(self, H, hive, dev, slot, arg, by, conn):
        proc_of(dev)["whis_t"] = round(H.now() + WHISPER_S, 1)
        dev["st"]["fal"] = int(f_(dev["st"].get("fal"))) | 8

    # ================================================================================================= the table
    controls = P.Controls(
        head=[W.gauge("cons", "Consensus", src="st.cons", lo=0, hi=1, dec=2, needles=2,
                      marks=[(0.35, "they argue", 1)], bands=[(0.0, 0.35, 1)],
                      tip="How far the six agree. A stubborn mind pulls it down. A clever one does not show here."),
              W.readout("now", "Its sums", rows=[("minds", "Minds counting", "fn:minds"), ("next", "The sum under way", "fn:nextw"),
                                                 ("word", "The ring is", "fn:consw")])],
        tabs={
            "held": [
                W.section("mind", "Her mind", [
                    W.meter("headp", "Head pain", src="fn:head", lo=0, hi=0.6, marks=[(0.25, "it shows", 1), (ACHE_OUT, "she drops out", 2)],
                            scope="slot", tip="It rises with the counting and goes by itself in a few hours of rest."),
                    W.meter("energy", "Strength", src="fn:energy", lo=0, hi=1, marks=[(ENERGY_OUT, "she drops out", 2)], scope="slot"),
                    W.wave("thought", "Her thread", src="fn:wave", shape="breath", scope="slot"),
                    W.curve("ahead", "Her head, the hours ahead", src="fn:sixth", xhi=4, yhi=0.5, xunit="h", marks=[(ACHE_OUT, "out", 2)], scope="slot"),
                    W.face("face", "Her face", src="fn:face", scope="slot")]),
                W.readout("she", "What it asks of her", scope="slot",
                          rows=[("does", "She is", "fn:sheword"), ("mh", "Hours counted", "fn:mh"), ("left", "Until her head says no", "fn:left"),
                                ("dhp", "Ache an hour", "fn:dhp"), ("de", "Strength an hour", "fn:de")]),
                W.dial("bright"), W.seq("out"), W.button("soothe"), W.button("easeseat"), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.readout("sum", "The sum", rows=[("said", "It says", "fn:sumw"), ("next", "The next", "fn:nextw"), ("n", "Sums agreed", "st.cnt"), ("rack", "Slates in the rack", "st.slates"),
                                                  ("bad", "Thrown away", "fn:thrown")]),
                W.lamp("sphere", "The sphere", {"turning": ("Turning", 0), "resting": ("Resting", 1), "still": ("Still", 1), "hooded": ("Hooded", 2)},
                       src="fn:hoodst"),
                W.meter("prog", "The sum under way", src="st.sum", lo=0, hi=1, dec=2),
                W.ring("ring", "The ring: what each mind gives", n=6, src="fn:ringrow", labels=["1", "2", "3", "4", "5", "6"]),
                W.flow("threads", "Six threads, one figure", src="fn:flow",
                       nodes=[{"id": "p%d" % i, "label": "%d" % (i + 1), "x": 0, "y": round(i / 5.0, 2), "kind": "bone"} for i in range(6)]
                       + [{"id": "sphere", "label": "Sphere", "x": 0.45, "y": 0.5, "kind": "gland"}, {"id": "dais", "label": "Cantor", "x": 0.75, "y": 0.5, "kind": "bone"},
                          {"id": "hive", "label": "The hive", "x": 1.0, "y": 0.5, "kind": "bone"}],
                       edges=[{"id": "t%d" % i, "a": "p%d" % i, "b": "sphere", "res": "nerve"} for i in range(6)]
                       + [{"id": "say", "a": "sphere", "b": "dais", "res": "nerve"}, {"id": "home", "a": "dais", "b": "hive", "res": "nerve"}]),
                W.map("road", "What it is thinking about", decks=[1], src="fn:map",
                      nodes=[{"id": "h", "label": "Hive", "x": 0, "y": 1}, {"id": "r", "label": "Road", "x": 1, "y": 0}, {"id": "t", "label": "Town", "x": 2, "y": 1}],
                      edges=[{"id": "road", "a": "h", "b": "r"}, {"id": "lane", "a": "r", "b": "t"}]),
                W.spark("agree", "Agreement, the last minute", src="st.cons", n=60, every=1.0, marks=[(0.35, "they argue", 1)]),
                W.list("who", "Who sits where", cols=[("who", "Name"), ("at", "Place"), ("does", "Doing")], src="fn:who"),
                W.dial("turn"), W.button("pause")],
            "hive": [
                W.meter("reckon", "What the hive has learned", src="study.reckon", lo=0, hi=1, dec=2,
                        tip="It chooses its raids and its lures by this. It goes out of date when no ring counts."),
                W.note("odds", "What it is worth", src="fn:oddsw"),
                W.readout("maps", "What it counts with", rows=[("towns", "Towns it knows", "fn:towns"), ("places", "Roads and places", "fn:places"),
                                                              ("unread", "Sums the Cantor has not read", "fn:unread"), ("mission", "The next mission", "fn:mission")])],
            "tamper": [
                W.note("beads", "The beads in the threads", src="fn:falsew", tip="Beads run along each thread to the sphere. A lie runs out of step."),
                W.strip("tremble", "How each thread trembles", n=6, src="fn:jit"),
                W.seq("false"), W.lock("rings"), W.button("whisper"), W.button("hood")]},
        dials=[Dial("bright", "Dim her filaments", unit="x", hive=1.0, lim=0.4, step=0.05, dir=-1, on="slot", apply="scale_session",
                    tip="Fainter threads take less of her head and less of her strength. The ring hears less of her."),
               Dial("turn", "Slow the sphere", unit="x", hive=1.0, lim=0.5, step=0.05, dir=-1, apply="scale_session",
                    tip="The whole ring counts slower: fewer sums, less ache for all six.")],
        verbs=[
            Verb("pause", "care", label="Pause the ring", when=lambda c: "It is paused." if c.v["resting"] else "It is hooded: they rest." if c.v["hooded"] else
                 "Nobody sits here." if c.empty else None, tip="Every mind rests a game hour. Nobody stays longer for it."),
            Verb("lift", "care", on="slot", label="Lift her filaments", when=lambda c: None if c.v["net"] else "Her filaments are off."),
            Verb("easeseat", "care", on="slot", label="Ease her seat", when=lambda c: None if c.v["out"] is None else "Her session is over already.",
                 tip="Her session ends now. The hive has to take her somewhere to rest."),
            Verb("soothe", "care", on="slot", label="Cool gel at her temples", draws={"gel": 0.1}, cd=60.0, cap_gh=3,
                 when=lambda c: None if c.v["head"] > 0.02 else "Her head does not ache."),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "look", "breathe")),
            Verb("tap", "care", on="slot", label="Tap the arm of her throne", fx="tap", arg=ArgSpec.keys("hope", "together", "wait")),
            Verb("free", "release", on="slot", label="Open the cuffs", fx="free", when=lambda c: "Lift her filaments first." if c.v["net"] else None),
            Verb("housing", "sabotage", label="Open the housing", hold=1.0, effect="(step)", noise=("scrape", 0.25),
                 when=lambda c: "It stands open." if c.v["housing"] else None),
            Verb("rings", "sabotage", label="Turn the glyph rings", effect="(step)"),
            Verb("closeh", "sabotage", label="Close the housing", effect="false_sum", alarm=Alarm(found=0.10, why="the sums were turned"),
                 when=lambda c: "Set the rings first." if not c.v["set"] else None),
            Verb("hood", "sabotage", label="Hood the sphere", hold=1.5, effect="stop", alarm=Alarm(now=0.03, found=0.05),
                 when=lambda c: "It is hooded already." if c.v["hooded"] else None, tip="It counts nothing until a Wright takes the hood off."),
            Verb("whisper", "sabotage", label="Pass a number round", effect="(step)", alarm=Alarm(now=0.02),
                 when=lambda c: "It is going round already." if c.v["whispered"] else "Nobody here to pass it on." if c.empty else None,
                 tip="You give them one wrong number. Whoever has the nerve will use it."),
            Verb("cell", "loot", label="Take a lumen cell from the hub", hold=1.0, effect="take:lumen_cell:1", alarm=Alarm(found=0.03), cap_gh=1)],
        seqs=[Seq("false", "sabotage", on="device", label="Inject a false sum", steps=[
                  Step("housing", done=lambda v: bool(v["housing"])),
                  Step("rings", done=lambda v: bool(v["set"])),
                  Step("closeh", done=lambda v: bool(v["fed"]) and not v["housing"], ready=lambda v: bool(v["set"]), why="Set the rings first.")]),
              Seq("out", "release", on="slot", label="Free her", steps=[
                  Step("lift", done=lambda v: v["net"] is False),
                  Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["net"] is False, why="Lift her filaments first.")])],
        locks=[Lock("rings", "match", label="The falsifier's pattern", n=3, k=6, verb="rings", tries=3, lock_s=30,
                    ok_text="Three rings fall into line, and the sphere hesitates.", bad_text="The rings slip back.")],
        override="Lift every net", overload=True, hive_verbs=("restart", "retune", "rekey"),
        slotmap={"layout": "ring6", "names": list(PLACE_AT),
                 "fields": [("share", "Gives", "", "s.give"), ("ache", "Ache", "", "s.hp"), ("jit", "Trembles", "", "s.tr")]},
        vit=("hr", "stress", "energy", "con", "pain"), states={"resting": ("Resting", 1)},
        cos=[Cos("sphere", "color", "Sphere hue", "#ffe0a0"),
             Cos("nets", "range", "Frost on the nets", 0.5, lo=0, hi=1, step=0.05),
             Cos("beads", "range", "Beads in the threads", 0.6, lo=0, hi=1, step=0.05),
             Cos("script", "swatch", "Script on the floor", "#e8c98a", choices=["#e8c98a", "#c0e8ff", "#8fd0c0", "#d0b0ff"]),
             Cos("motes", "check", "Motes round the sphere", True),
             Cos("glass", "range", "The glass note (what you hear)", 0.6, lo=0, hi=1, step=0.05),
             Cos("whisp", "range", "The whispering (what you hear)", 0.6, lo=0, hi=1, step=0.05)],
        presets={"Hive": {"sphere": "#ffe0a0", "script": "#e8c98a"}, "Ice": {"sphere": "#c0e8ff", "script": "#c0e8ff"},
                 "Deep": {"sphere": "#8fd0c0", "script": "#8fd0c0", "nets": 0.3, "beads": 0.4}, "Frost": {"nets": 1.0, "script": "#c0e8ff"}},
        looks={"lk_hue": "#ffe0a0", "lk_hum": 0.5},
        logs={"sum": "A sum: {words}", "collusion": "The cross-check failed", "spent": "{name} is out of the ring", "relay": "Filaments let down again: {n}",
              "read": "The Cantor read the slates", "restart": "The hood is off", "pause": "The ring rests"},
        toll={"head": "s.hp", "energy": strength}, exposure=("head", "energy"), procedure=("st.mind",))


def head_of(b):
    """The ache in her head (0..1), from a body."""
    p = DV.body_part(b, "head")
    return f_(p.get("pain")) if isinstance(p, dict) else 0.0


def first_name(H, nid):
    try:
        return (str(H.name_of(nid) or "someone").split() or ["someone"])[0]
    except Exception:
        return "someone"


def sum_words(s):
    """A sum in plain words: "Next taking: Eastford, the mill road, two hours after dusk - 0.71"."""
    if not isinstance(s, dict):
        return "No sum agreed yet."
    return "Next taking: %s, %s, %s - %.2f" % (s.get("town") or "a town it has no name for", s.get("road"), s.get("h"), f_(s.get("odds")))


def her_word(r, held, rest, hood):
    if not held:
        return "empty"
    if r["out"] == "ache":
        return "out: her head"
    if r["out"] == "energy":
        return "out: worn out"
    if r["out"]:
        return "out: time is up"
    if not r["net"]:
        return "nets lifted"
    if hood or rest or r["ez"]:
        return "resting"
    return "arguing" if r["di"] >= 0.5 else "counting"
