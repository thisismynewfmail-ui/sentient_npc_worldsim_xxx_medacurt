"""The Mending Arbour (docs/hollow-kinds/arbour.md): slot 0 the patient's board, slot 1 the healer's step.

One closed form, advance(), moves a patient's record (dev["proc"]["s"][0]) on through her mending, in the world and out of
it: open wounds dressed, a break felt out, set, held in resin and knitted, and what the hive learns from a healer's hands
meanwhile.  In the world the record is read from her body and written back to it each step (_read, _write).  Out of it no
body is loaded: what is finished waits in her med record - a break at KNIT_OK in med.inj, a limb bound in med.bound - and
goes where she goes, until a body takes it (_read here; med.inj also by the framework: docs/hollow-kinds/arbour.md).
Everything it does to a body only mends, but for the one ache of a break being set and the sap's light sedation (never
above SED_MAX).  Limbs only, splints and dressings from outside only: a wound of the head or the trunk is not its work.

Its stocks go by the event: a dressing a wound, resin a cast (the Wright's chore `resin`, paid by the chores), a splint from
the rack - or a stolen medicine from the vaults - a setting, when there is one.
"""
import math

from ..core.rng import clamp
from . import background as BG
from . import cantor as CANTOR
from . import captive_mind as CM
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from .dev_basic import from_spec
from .dev_cradle import med_of, sedate, sm_med, tell, unsedate
from .devices import DIRS, Kind, ache, body_part, body_parts, register, sense, yaw_of
from .panel import ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

GH = PM.GAME_HOUR               # 50 clock seconds
KNIT_H = 0.133                  # a game hour, in resin
KNIT_OK = 0.8                   # the bone holds: the break is over
BARE = 0.5                      # ... in the bare ribs of the cage, before the resin
CURE_S = 0.5 * GH               # the resin sets (x the heat's factor)
FEEL_S, SET_S, DRESS_S = 10.0, 20.0, 4.0      # clock seconds: a limb felt along, a break set, a wound dressed
SPIKE = 0.3                     # the ache of a break set, before the player's guidance (at best half)
SED_MAX = 0.25                  # the sap in the board
INFECT_H, BONE_H = 0.08, 0.02
BOUND = 0.2                     # what a dressing leaves of a wound's bleeding
LEARN_H = 0.02                  # study.medicine from a healer's hands: from ABLE on in full, by her skill below it
ABLE = 0.7
CARE_K = 0.25                   # what a healer's skill adds to the knitting (whether or not she hides it)
TIRE_H = 0.1                    # her med.strain
SPELL_H = 4.0
UNKNOWN_H = 8.0                 # out of the world, her injuries not known: mended for as long as the worst takes
DRAUGHT_H = 0.5                 # what one stolen medicine takes off her pain
WARM_TO, WARM_BY = 36.9, 0.3
REBAND_S = 2.0 * GH             # opened and left so: the cage closes again
CLEAN_Q = 0.7                   # the player's two rings on the light, near enough to call it met
GUIDED = {"met": "The light and the ring meet; the fingers move a hair, and slow.",
          "near": "Near, not on it: the rings stand a little off the light. It will hurt somewhat less.",
          "off": "The rings are nowhere near the light. The fingers take no notice.",
          "held": "Worse than before: the fingers keep to the better line you gave them."}
CALL_S = GH                     # how often it asks for the injured, and for a healer
CANNOT_DRINK = "She cannot drink now: she would choke on it."
HIDE_K, HIDE_BG = 0.7, 0.2      # what a healer who hides her craft keeps from the hive (the row's `reads` and `bg`)

LIMB = {"l_upper_arm": 1, "l_forearm": 1, "l_hand": 1, "r_upper_arm": 2, "r_forearm": 2, "r_hand": 2,
        "l_thigh": 3, "l_shin": 3, "l_foot": 3, "r_thigh": 4, "r_shin": 4, "r_foot": 4}
WORD = {p: ("left " if p[0] == "l" else "right ") + p[2:].replace("_", " ") for p in LIMB}
PHASES = ("idle", "dress", "feel", "set", "knit")
# the patient's record.  inj: {limb part: [broken, bleeding, infection, dressed, knit]}, None while nobody has looked at her;
# open: the cage stands open (an emergency); silk: the limb last bound (as lim)
FRESH = {"nid": None, "ph": "idle", "el": 0.0, "part": None, "lim": 0, "q": 0.0, "cast": False, "cure": 0.0, "x": False,
         "inj": None, "h": 0.0, "bands": True, "lift": False, "open": False, "t_open": None, "said": 0, "act": False, "silk": 0,
         "owe": 0.0}
# the healer's: her hours, her skill (None: not looked at), how much of the board's work she has seen (proc.job)
FRESH1 = {"nid": None, "h": 0.0, "sk": None, "job": 0.0, "act": False}


# the two places, in the arbour's own frame: across (to the right), forward, up, the quarter turns of her facing (None: she lies)
PLACE = ((0.0, 0.95, 0.66, None), (0.95, 1.05, 0.05, 3))


def num(v, d=0.0):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else d


def healing(skills):
    return clamp(num((skills or {}).get("medicine")) if isinstance(skills, dict) else 0.0)


def hive_hand(H, hive, by):
    """Is `by` the hive's own (a unit of it, or its unseen hand)?  A chore is never the player's."""
    return by == "hive" or (isinstance(by, str) and by in (hive.get("units") or ()))


def whole(v):
    """The bone holds: this much knit ends a break."""
    return v >= KNIT_OK - 1e-6


def clean(r, fresh):
    """A place's record made sound, in place: every field there and of its own type (a save may hold anything)."""
    for k, d in fresh.items():
        v = r.get(k, d)
        if isinstance(d, bool):
            r[k] = v if isinstance(v, bool) else d
        elif isinstance(d, (int, float)):
            r[k] = v if isinstance(v, (int, float)) and num(v, -1.0) >= 0.0 and not isinstance(v, bool) and v < 1e7 else d
        elif k == "nid":
            r[k] = v if isinstance(v, str) else None
        elif k in ("t_open", "sk"):
            r[k] = num(v) if v is not None and num(v, None) is not None else None
    if "ph" not in fresh:
        return r
    inj = r.get("inj")
    if isinstance(inj, dict):
        ok = all(p in LIMB and isinstance(v, list) and len(v) == 5 and isinstance(v[0], bool) and isinstance(v[3], bool)
                 and all(num(v[i], -1.0) >= 0.0 for i in (1, 2, 4)) and v[4] <= 1.0 for p, v in inj.items())
        if not ok:
            r["inj"] = {p: [v[0] is True, max(0.0, num(v[1])), clamp(num(v[2])), v[3] is True, clamp(num(v[4]))]
                        for p, v in inj.items() if isinstance(p, str) and p in LIMB and isinstance(v, list) and len(v) == 5}
    else:
        r["inj"] = None
    part = r.get("part")
    if not isinstance(part, str) or part not in LIMB or part not in (r["inj"] or {}):
        r["part"] = part = None
    if r.get("ph") not in PHASES or part is None:
        r["ph"] = "idle"
    r["lim"] = LIMB[part] if part else 0
    r["q"], r["cure"], r["silk"] = min(1.0, r["q"]), min(1.0, r["cure"]), int(min(4, r["silk"]))
    return r


def tray_of(dev):
    t = dev.get("tray")
    if not isinstance(t, dict):
        t = dev["tray"] = {}
    return t


def keep_inj(med, inj):
    """Her breaks and how far each has knit, {part: 0..1}, in her med record: they go with her to the next device, and out
    of the world; gone when she is whole."""
    if inj:
        med["inj"] = inj
    else:
        med.pop("inj", None)


def occ_of(dev):
    """Who lies on the board, who stands by it (None: nobody)."""
    return (list(dev.get("occ") or ()) + [None, None])[:2]


@register
@from_spec
class Arbour(Kind):
    kind = "arbour"

    def st0(self, dev):
        tray_of(dev).update(clotsilk=2.0, medicine=1.0)       # (grown with its first dressings on the rack)
        return dict(KS.spec("arbour")["st"], lim=0, knit=0.0, cg=0.25, fing=0.0)

    def body_at(self, dev, slot, n=None):
        """The patient lies along the arbour, her head toward its anchor; the healer stands on her right, facing her, between
        her forearm and her shin (kind_arbour.js LIE, STAND: the same numbers)."""
        a = dev["a"]
        dx, dz = DIRS[int(dev.get("f", 0)) & 3]
        side, fwd, y, turn = PLACE[1 if slot == 1 else 0]
        return [a[0] + 0.5 + fwd * dx - side * dz, a[1] + y, a[2] + 0.5 + fwd * dz + side * dx], \
            math.atan2(dx, dz) if turn is None else yaw_of((int(dev.get("f", 0)) + turn) & 3)

    # ------------------------------------------------------------------------------------------------ the records
    def look(self, dev):
        """The patient's record for reading (a copy with defaults)."""
        return clean(dict(FRESH, **(P._place(dev, 0) or {})), FRESH)

    def recs(self, dev):
        """Both places' records, sound, for writing."""
        pr = dev.get("proc")
        if not isinstance(pr, dict):
            pr = dev["proc"] = {}
        s = pr.get("s")
        if not isinstance(s, list) or len(s) != 2 or not all(isinstance(r, dict) for r in s):
            old = s if isinstance(s, list) else []
            s = pr["s"] = [r if isinstance(r, dict) else dict(f) for r, f in zip((list(old) + [None, None])[:2], (FRESH, FRESH1))]
        clean(s[0], FRESH)
        clean(s[1], FRESH1)
        return s

    def rec(self, dev, nid=None):
        """... the patient's; a new patient begins a new one."""
        s = self.recs(dev)
        if nid is not None and s[0]["nid"] != nid:
            s[0] = dict(FRESH, nid=nid)
        return s[0]

    def rec1(self, dev, nid):
        """... the healer's.  (Both records are fetched before either is kept in hand.)"""
        s = self.recs(dev)
        if s[1]["nid"] != nid:
            s[1] = dict(FRESH1, nid=nid, job=self.job(dev))
        return s[1]

    @staticmethod
    def job(dev):
        """How long the arbour has worked on anybody in its life, clock seconds (what a healer's day is counted by)."""
        pr = dev.get("proc")
        return max(0.0, num(pr.get("job"))) if isinstance(pr, dict) else 0.0

    @staticmethod
    def _read(body, med, r):
        """The injuries of her limbs, from her body: {limb part: [broken, bleeding, infection, dressed, knit]}.  A break half
        knitted somewhere before goes on from there (med.inj), one that came to its end out of the world is whole, a wound
        bound there is bound.  Wounds of the head and the trunk are not the arbour's."""
        kn, bound = med.get("inj"), med.get("bound")
        kn, bound = kn if isinstance(kn, dict) else {}, bound if isinstance(bound, list) else ()
        inj = {}
        for name, p in body_parts(body):
            if name not in LIMB:
                continue
            k = clamp(num(kn.get(name)))
            if p.get("frac") and whole(k):
                p["frac"] = False
            if name in bound and not p.get("dressed"):
                p["dressed"], p["bleed"] = True, BOUND * num(p.get("bleed"))
            br = bool(p.get("frac"))
            if br or num(p.get("bleed")) > 0.0 or num(p.get("infect")) > 0.0:
                inj[name] = [br, max(0.0, num(p.get("bleed"))), clamp(num(p.get("infect"))), bool(p.get("dressed")), k if br else 0.0]
        r["inj"] = inj

    @staticmethod
    def _write(body, med, r):
        """The record's mending onto her body: only ever for the better."""
        kn = {}
        for name, (br, bleed, infect, dressed, k) in (r["inj"] or {}).items():
            p = body_part(body, name)
            if p is None or name not in LIMB:
                continue
            p["bleed"] = min(num(p.get("bleed")), bleed)
            p["infect"] = min(num(p.get("infect")), infect)
            p["dressed"] = bool(p.get("dressed")) or dressed
            if br:
                kn[name] = round(k, 8)                # (read back every second: coarser rounding would drift)
            elif p.get("frac"):
                p["frac"] = False
        med.pop("bound", None)
        keep_inj(med, kn)

    @staticmethod
    def _next(inj):
        """The break to mend next: the one nearest done, then the legs before the arms."""
        br = [(-v[4], -LIMB[p], p) for p, v in inj.items() if v[0]]
        return min(br)[2] if br else None

    # ------------------------------------------------------------------------------------------- the one formula
    def rate(self, hive, dev, r, hands=None, study=None):
        """The knitting of a break in resin, a game hour.  hands: hands()'s; study: the hive's medicine, if not as it is now."""
        m = num(ECO.study(hive, "medicine")) if study is None else study
        return KNIT_H * ECO.rate(hive, dev) * (1.0 + 0.5 * m) * (1.3 if r["x"] else 1.0) * (1.0 + CARE_K * (hands[0] if hands else 0.0))

    def hands(self, H, hive, dev):
        """The healer's part, or None (nobody there, or nobody fit to help): (her skill, the medicine the hive learns from
        her a game hour).  The same near and far: out of the world her skill is what it was when she was last seen
        (put there unseen: what the index says of it)."""
        nid = occ_of(dev)[1]
        if not nid:
            return None
        s1 = self.rec1(dev, nid)
        n = H.s.npcs.active.get(nid)
        if n is not None:
            if n.body.unconscious or self._hurt(n):
                return None
            s1["sk"] = healing(n.skills)
            ah = n.d.get("ahold")
        else:
            ah = None
            if s1["sk"] is None:
                s1["sk"] = healing((H.s.npcs.index.get(nid) or {}).get("skills"))
        return s1["sk"], self.teach(hive, dev, ah, s1["sk"])

    def teach(self, hive, dev, ah, skill):
        """What the hive learns from a healer's hands, a game hour: by her skill (a woman who knows nothing of healing
        teaches it nothing).  She can hide her craft: the patient mends as fast, the hive learns little."""
        hide = KS.will(ah, "hide", HIDE_BG)
        return LEARN_H * ECO.rate(hive, dev) * clamp(skill / ABLE) * (1.0 - HIDE_K * hide)

    def works(self, dev, r):
        return ECO.running(dev) and r["bands"] and not r["lift"]

    def advance(self, hive, dev, r, secs, hands=None):
        """Her record moved on by secs clock seconds, piece by piece to each change: closed form, so a long step lands
        where many short ones do - the healer's teaching with it (hands), since what the hive learns this hour quickens the
        mending of this hour.  Returns what happened in order: ("dress", part), ("set", part), ("knit", part)."""
        out = []
        inj = r.get("inj")
        if inj is None or not self.works(dev, r) or secs <= 0.0:
            return out
        speed = clamp(ECO.power_factor(hive, dev, ECO.row("arbour")))
        if speed <= 0.0:
            return out
        rot = max([v[2] for v in inj.values()] or [0.0])
        for v in inj.values():
            v[2] = max(0.0, v[2] - INFECT_H * speed * secs / GH)
        left, job = secs, 0.0
        m0 = m = num(ECO.study(hive, "medicine"))
        g = hands[1] / GH if hands else 0.0                   # (medicine learned a clock second while there is work)
        for _ in range(96):
            if left <= 1e-9:
                break
            ph = r["ph"]
            if ph == "idle":
                w = next((p for p, v in sorted(inj.items()) if v[1] > 0.0 and not v[3]), None)
                if w is not None and self._dressing(hive, dev):
                    r.update(ph="dress", part=w, el=0.0, lim=LIMB[w], silk=LIMB[w])
                    continue
                part = self._next(inj)
                if part is None:
                    r.update(part=None, lim=0)              # (whole: r.h, the hours since, once no wound festers)
                    clean = max(0.0, rot - 0.1) / (INFECT_H * speed) * GH
                    r["h"] += max(0.0, min(left, secs - clean)) / GH
                    break
                r["h"] = 0.0
                r.update(ph="feel" if inj[part][4] <= 0.0 else "knit", part=part, el=0.0, lim=LIMB[part], q=0.0,
                         cast=False, cure=0.0, x=False)
                continue
            v = inj.get(r["part"])
            if v is None:
                r["ph"] = "idle"
                continue
            if ph in ("dress", "feel", "set"):
                need = {"dress": DRESS_S, "feel": FEEL_S, "set": SET_S}[ph]
                step = min(left, max(0.0, need - r["el"]) / speed)
                r["el"] += step * speed
                left -= step
                job += step
                m = min(1.0, m + g * step)
                if r["el"] < need - 1e-6:
                    break
                if ph == "dress":
                    v[1], v[3] = BOUND * v[1], True
                    r["ph"] = "idle"
                    out.append(("dress", r["part"]))
                elif ph == "feel":
                    r.update(ph="set", el=0.0)
                    out.append(("feel", r["part"]))
                else:
                    r.update(ph="knit", el=0.0, x=self._splint(hive, dev))
                    v[4] = max(v[4], 1e-4)
                    out.append(("set", r["part"]))
                continue
            # knitting: bare until the resin is poured, half cured while it sets
            full = self.rate(hive, dev, r, hands, 0.0) / GH
            if full <= 0.0:
                break
            hot = 0.6 + 0.4 * clamp(num(ECO.level(hive, "heat", dev), 1.0))
            curing = r["cast"] and r["cure"] < 1.0
            f = full * (1.0 if r["cast"] and not curing else BARE)
            a, b = f * (1.0 + 0.5 * m), 0.25 * f * g          # (knit after s seconds: a s + b s^2, medicine rising by g)
            need = max(0.0, KNIT_OK - v[4])
            step = min(left, need / a if b <= 0.0 else 2.0 * need / (a + math.sqrt(a * a + 4.0 * b * need)))
            if curing:
                step = min(step, (1.0 - r["cure"]) * CURE_S / hot)
            if g > 0.0:
                step = min(step, (1.0 - m) / g)
            if curing:
                r["cure"] = min(1.0, r["cure"] + step * hot / CURE_S + 1e-9)
            v[4] = min(KNIT_OK, v[4] + a * step + b * step * step)
            m = min(1.0, m + g * step)
            if m >= 1.0 - 1e-12:
                m, g = 1.0, 0.0
            job += step
            left -= step
            if whole(v[4]):
                v[0], v[4] = False, KNIT_OK
                r["ph"] = "idle"
                out.append(("knit", r["part"]))
        if job > 0.0:
            dev["proc"]["job"] = round(self.job(dev) + job, 4)
            if m > m0:
                ECO.learn(hive, "medicine", m - m0)
                dev["proc"]["learned"] = round(max(0.0, num(dev["proc"].get("learned"))) + m - m0, 7)       # (in this arbour's own life)
        return out

    @staticmethod
    def _splint(hive, dev):
        """A splint for a break: from the rack, else one of the vaults' stolen medicines, else none (the cage alone)."""
        tray = tray_of(dev)
        if num(tray.get("medicine")) >= 1.0:
            tray["medicine"] = num(tray["medicine"]) - 1.0
            return True
        return ECO.draw(hive, "medicine", 1.0) >= 1.0

    def _dressing(self, hive, dev):
        """A dressing for a wound: from the tray, else from the vaults as care (what they lack is owed: she gets it)."""
        tray = tray_of(dev)
        if num(tray.get("clotsilk")) >= 1.0:
            tray["clotsilk"] = num(tray["clotsilk"]) - 1.0
            return True
        return ECO.draw(hive, "clotsilk", 1.0, care=True) >= 1.0

    # ------------------------------------------------------------------------------------ someone held, in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        ah.update(mended=0, spell=0.0, trunk=0, hurt=1 if self._hurt(n) else 0)
        CM._cm(n)["slot"] = slot                               # (her mind outlasts a hold: which place she had last)
        if slot == 0:
            self._read(n.body, med_of(n), self.rec(dev, n.id))
            self._relock(H, hive, dev)
        else:
            self.rec1(dev, n.id)

    @staticmethod
    def _hurt(n, where=None):
        """A break of a limb or an open wound: anywhere (a healer with one is no healer), of the limbs alone (True: what the
        board mends), or of the rest of her (False: what it does not)."""
        return any(((p.get("frac") and name in LIMB) or num(p.get("bleed")) > 0.02) and (where is None or (name in LIMB) is where)
                   for name, p in body_parts(n.body))

    def _relock(self, H, hive, dev):
        P.rekey(H, hive, dev, "set")

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        h = dtc / GH
        return self._patient(H, hive, dev, n, ah, dtc, h, now) if slot == 0 else self._healer(H, hive, dev, n, ah, h, now)

    def _patient(self, H, hive, dev, n, ah, dtc, h, now):
        b, evs = n.body, []
        hands = self.hands(H, hive, dev)
        r = self.rec(dev, n.id)
        self._read(b, med_of(n), r)
        part0 = r["part"]
        for what, part in self.advance(hive, dev, r, dtc, hands):
            name = str(H.name_of(n.id) or "someone").split()[0]
            if what == "set":
                ache(b, part, SPIKE * (1.0 - 0.5 * clamp(r["q"])), True)
                H.devices.log(dev, "set", quality="clean" if r["q"] >= CLEAN_Q else "good enough" if r["q"] >= 0.3 else "rough")
                r["said"] = 0
            elif what == "knit":
                H.devices.log(dev, "knit", name=name, part=WORD.get(part, "limb"), pct=100)
                self._relock(H, hive, dev)
            if what in ("set", "knit", "dress") and what not in evs:
                evs.append(what)
        self._write(b, med_of(n), r)
        hurt = self._hurt(n, True) or r["ph"] != "idle"
        works = self.works(dev, r)
        if works and hurt:
            sedate(b, SED_MAX, 20.0)
            if r["lim"] and r["ph"] == "knit":
                p = body_part(b, r["part"])
                helped = 1.6 if hands is not None else 1.0            # (kind hands on it, skilled or not: it aches less)
                if p is not None:
                    p["pain"] = max(0.0, num(p.get("pain")) - 0.12 * helped * h)
                sense(b, r["part"], "pressure", 0.2 * num(P.dial(dev, "cage", 0), 1.0))
            b.bone = min(1.0, b.bone_density() + BONE_H * h)
            med_of(n)["bone"] = round(b.bone_density(), 6)
        if ah.pop("tended", None):
            evs.append("tended")
        if r["cast"] and r["said"] == 0 and r["ph"] == "knit":
            r["said"] = 1
            evs.append("cast")
        if r["part"] != part0 and r["ph"] == "knit":
            r["said"] = 0
        v = (r["inj"] or {}).get(r["part"]) or [False, 0, 0, False, 0.0]
        pct = int(v[4] * 100) // 20 * 20
        if r["ph"] == "knit" and pct > num(ah.get("pct")):
            H.devices.log(dev, "knit", name=str(H.name_of(n.id) or "someone").split()[0], part=WORD.get(r["part"], "limb"), pct=pct)
        ah["pct"] = pct if r["ph"] == "knit" else 0
        ah["hurt"] = 1 if hurt else 0
        ah["trunk"] = 1 if not hurt and self._hurt(n, False) else 0       # (what is left is not the board's to mend: a cradle's)
        ah["mended"] = 1 if r["h"] >= 0.2 and not ah["trunk"] else 0
        self._show(H, dev, r)
        return evs

    def _healer(self, H, hive, dev, n, ah, h, now):
        ah["hurt"] = 1 if self._hurt(n) else 0
        ah["spell"] = round(num(ah.get("spell")) + h, 4)
        evs = []
        worked = self._worked(dev, self.rec1(dev, n.id), h)
        if ah["hurt"] or n.body.unconscious or worked <= 0.0:
            return evs
        self._tire(med_of(n), worked)
        k = int(ah["spell"] - 0.5)
        if k > num(ah.get("spk")):
            ah["spk"] = k
            pn = H.s.npcs.active.get(occ_of(dev)[0])
            if pn is not None and k % 2 == 1:
                pn.mind.approach("fear", 0.2, 0.05, None, "another captive's hands on my splint", None, now)
                (pn.d.get("ahold") or {})["tended"] = 1           # (her own next step tells her mind: _patient)
            if k % 2 == 0 and healing(n.skills) >= 0.1:           # (a woman with no craft has nothing copied from her)
                evs.append("taken_note")
        return evs

    def _worked(self, dev, s1, h):
        """How much of the last h game hours there was work on the board, for the healer whose record s1 is."""
        job = self.job(dev)
        done, s1["job"] = job - s1["job"], job
        return max(0.0, min(h, done / GH))

    @staticmethod
    def _tire(med, h):
        med["strain"] = round(min(max(0.4, num(med.get("strain"))), num(med.get("strain")) + TIRE_H * h), 5)

    def _patient_here(self, dev):
        r = self.look(dev)
        return bool(occ_of(dev)[0]) and self.works(dev, r) and r["ph"] != "idle"

    # ------------------------------------------------------------------------------------------- out of the world
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        h = dtc / GH
        med = sm_med(sm)
        if slot == 1:
            s1 = self.rec1(dev, nid)
            s1["h"] += h
            self._tire(med, self._worked(dev, s1, h))
            if s1["h"] >= SPELL_H:
                self._ask_out(H, hive, dev, nid)
            return
        hands = self.hands(H, hive, dev)
        r = self.rec(dev, nid)
        known = med["inj"] if isinstance(med.get("inj"), dict) else {}
        for p, k in known.items():                          # (what her med record says is broken: the framework's own word)
            if isinstance(p, str) and p in LIMB and not whole(clamp(num(k))):
                r["inj"] = r["inj"] or {}
                if not r["inj"].setdefault(p, [False, 0.0, 0.0, False, 0.0])[0]:
                    r["inj"][p][0], r["inj"][p][4] = True, clamp(num(k))
                    r["h"] = 0.0
        if r["inj"] is None:                                # (put here out of the world: nobody has looked at her yet)
            r["owe"] += dtc if self.works(dev, r) else 0.0
            if r["owe"] >= UNKNOWN_H * GH:
                self._ask_out(H, hive, dev, nid)
            return
        ended = [p for what, p in self.advance(hive, dev, r, dtc, hands) if what == "knit"]
        if self.works(dev, r) and r["ph"] != "idle":
            med["bone"] = round(min(1.0, num(med.get("bone"), 1.0) + BONE_H * h), 6)
        # (a break that is over stays there at KNIT_OK for whoever loads her next, and is not written again once it was taken)
        keep_inj(med, {p: round(v[4], 4) for p, v in r["inj"].items() if v[0] or p in ended or (p in known and whole(v[4]))})
        bound = sorted(p for p, v in r["inj"].items() if v[3])
        if bound:
            med["bound"] = bound
        if r["ph"] == "idle" and r["h"] >= 0.2:
            self._ask_out(H, hive, dev, nid)
        self._show(H, dev, r)

    @staticmethod
    def _ask_out(H, hive, dev, nid):
        CANTOR.ask_v2(H, hive, dev, nid, "replaced")

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        """Back in the world: her record's mending onto her body (or, had nobody looked at her, the hours owed)."""
        super().catch_up(H, hive, dev, slot, n, ah, dtc, now)
        med = med_of(n)
        if num(med.get("bone")) > 0.0:
            n.body.bone = clamp(max(n.body.bone_density(), num(med["bone"])), 0.0, 1.0)
        if slot == 1:
            ah["spell"] = max(num(ah.get("spell")), self.rec1(dev, n.id)["h"])
            return
        r = self.rec(dev, n.id)
        if r["inj"] is None:
            self._read(n.body, med, r)
            owe, r["owe"] = r["owe"], 0.0
            self.advance(hive, dev, r, owe)
        self._write(n.body, med, r)

    # -------------------------------------------------------------------------------------------- the machine itself
    def _show(self, H, dev, r):
        """The tile's state, from the record."""
        st = dev["st"]
        on = self.works(dev, r)
        ph = r["ph"]
        v = (r["inj"] or {}).get(r["part"]) if r["part"] else None
        st["lim"] = r["lim"] if ph != "idle" else 0
        st["knit"] = round(v[4], 3) if v and ph == "knit" else 0.0
        st["silk"] = r["silk"]
        tray = tray_of(dev)                                   # (the rack's true number of pieces: seen coming and going)
        st["roll"] = max(0, min(4, int(num(tray.get("clotsilk")) + 1e-6)))
        st["spl"] = max(0, min(2, int(num(tray.get("medicine")) + 1e-6)))
        # the way out is seen step by step: the bands hang first (tie), then the fingers fold, and the cage opens with her
        st["tie"] = 1 if r["bands"] else 0
        if r["open"]:
            st["cg"] = 0.1
        elif ph == "knit":
            st["cg"] = round((0.7 + (0.3 * r["cure"] if r["cast"] else 0.0)) * (0.8 + 0.2 * num(P.dial(dev, "cage", 0), 1.0)), 3)
        else:
            st["cg"] = 0.5 if ph == "set" else 0.25
        st["fing"] = 0.0 if ph == "idle" or r["lift"] or not ECO.running(dev) else 0.25 if ph == "knit" or not r["bands"] else 1.0
        r["act"] = bool(on and ph != "idle")
        dev["proc"]["wait"] = bool(on and ph == "knit" and not r["cast"])
        tell(H, dev, {"lim": 0, "knit": 0.05, "cg": 0.1, "fing": 0.2, "clue": 0, "tie": 0, "silk": 0, "roll": 0, "spl": 0})

    def work(self, H, hive, dev, dtc, now):
        occ = occ_of(dev)
        r = self.rec(dev)
        if not occ[0]:
            if r["nid"] is not None:
                dev["proc"]["s"][0] = r = dict(FRESH)
            self._show(H, dev, r)
        elif not self.works(dev, r) and r["t_open"] is not None and now - r["t_open"] >= REBAND_S and ECO.running(dev):
            r.update(bands=True, lift=False, open=False, t_open=None)
        if now - num(dev["proc"].get("call_t"), -1e9) >= CALL_S and ECO.running(dev):
            dev["proc"]["call_t"] = round(now, 1)
            self._call(H, hive, dev, occ, now)
        return False

    def _call(self, H, hive, dev, occ, now):
        """Nothing else in the hive sends for the injured or for a healer: the arbour does (needs.md)."""
        if not occ[0]:
            worst = None                                      # (most breaks, then the heaviest bleeding; far off by her med record)
            for nid in list(hive.get("captives") or ()):
                n = H.s.npcs.active.get(nid)
                sm = H.s.npcs.index.get(nid) or {}
                ah = (n.d.get("ahold") if n is not None else sm.get("taken")) or {}
                if not ah.get("dev") or str(ah["dev"]) == str(dev["id"]) or ah.get("kind") == "arbour":
                    continue
                if n is not None:
                    limbs = [p for name, p in body_parts(n.body) if name in LIMB]
                    bad = (sum(1 for p in limbs if p.get("frac")), sum(num(p.get("bleed")) for p in limbs))
                else:
                    kn = (sm.get("med") or {}).get("inj")
                    bad = (sum(1 for p, k in kn.items() if p in LIMB and not whole(num(k))) if isinstance(kn, dict) else 0, 0.0)
                if bad[0] and (worst is None or bad > worst[0]):
                    worst = (bad, nid)
            if worst is not None:
                CANTOR.ask_v2(H, hive, dev, worst[1], "failing:injury")
        elif not occ[1] and self._patient_here(dev):
            best = None
            for nid in list(hive.get("captives") or ()):
                sm = H.s.npcs.index.get(nid) or {}
                n = H.s.npcs.active.get(nid)
                where = (sm.get("taken") or {}).get("dev")
                hv, d2 = H.devices.get(where) if where else (None, None)
                if d2 is None or hv is not hive or d2.get("kind") not in ("rest", "berth"):
                    continue
                sk = healing(n.skills if n is not None else sm.get("skills"))
                if sk >= 0.35 and num((sm.get("med") or {}).get("strain")) < 0.25 and not (n is not None and self._hurt(n)) \
                        and (best is None or sk > best[0]):
                    best = (sk, nid)
            if best is not None:
                BG.move(H, hive, best[1], dev["id"], "a healer for the arbour", 1, ("rest",), now)

    def restart(self, H, hive, dev, by=None, push=True):
        dev["on"] = True
        r = self.rec(dev)
        r.update(bands=True, lift=False, open=False, t_open=None)
        if push:
            H.devices.touch(dev)
        return True

    # ---- the chores (chores.py checks the need, and spends it when these say True)
    def cast(self, H, hive, dev, by=None, now=None, kw=None):
        """Resin poured round a set break: geode dust and ichor."""
        r = self.rec(dev)
        if not hive_hand(H, hive, by) or not dev["proc"].get("wait"):
            return False
        r.update(cast=True, cure=0.0)
        dev["proc"]["wait"] = False
        H.devices.log(dev, "resin")
        return True

    def stock_silk(self, H, hive, dev, by=None, now=None, kw=None):
        """A Drone's dressing into the tray."""
        return self._stock(H, hive, dev, by, "clotsilk", 4.0)

    def stock_splint(self, H, hive, dev, by=None, now=None, kw=None):
        """A splint onto the rack: one of the stolen medicines, moved from the vaults, never made."""
        return self._stock(H, hive, dev, by, "medicine", 2.0)

    @staticmethod
    def _stock(H, hive, dev, by, res, cap):
        tray = tray_of(dev)
        if not hive_hand(H, hive, by) or num(tray.get(res)) > cap - 1.0 + 1e-9:
            return False
        tray[res] = num(tray.get(res)) + 1.0
        return True

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        if n is not None:
            unsedate(n.body, SED_MAX)
        if slot == 0:
            r = self.rec(dev)
            if n is not None and r["nid"] == nid and r["inj"]:
                self._write(n.body, med_of(n), r)           # (the splint goes with her: half a mend is kept)
            self.recs(dev)[0] = dict(FRESH)
            self._show(H, dev, self.rec(dev))
        else:
            self.recs(dev)[1] = dict(FRESH1)

    def emergency(self, H, hive, dev, slot):
        if slot == 0:
            self.rec(dev).update(bands=False, lift=True, open=True, t_open=round(H.now(), 1))
        super().emergency(H, hive, dev, slot)

    def snap(self, H, dev, slot, n, ah):
        st = dev.get("st") or {}
        # (which limb is held is the tile's `lim`, handed to every pose by the client's hx: a key here would win over it)
        return {"u": round(clamp(num(st.get("knit")) / KNIT_OK), 2)}

    # ------------------------------------------------------------------------------------------------ the panel
    def spike_ahead(self, r):
        """The ache of setting still to come to her."""
        inj = r["inj"] or {}
        todo = [p for p, v in inj.items() if v[0] and v[4] <= 0.0]
        q = clamp(r["q"]) if r["part"] in todo else 0.0
        return SPIKE * (len(todo) - 0.5 * q) if todo else 0.0

    def exposure(self, H, hive, dev, slot, n, sm):
        if slot != 0:
            return {"pain": 0.0, "sed": 0.0, "pressure": 0.0}
        r = self.look(dev)
        todo = bool(r["inj"]) and (self._next(r["inj"]) is not None or r["ph"] != "idle")
        cage = 0.2 * num(P.dial(dev, "cage", 0), 1.0) if todo else 0.0
        if not self.works(dev, r):
            return {"pain": 0.0, "sed": 0.0, "pressure": 0.0}
        return {"pain": round(self.spike_ahead(r), 4), "sed": SED_MAX if todo else 0.0, "pressure": round(cage, 4)}

    def lamp(self, H, hive, dev):
        ph = self.look(dev)["ph"]
        return "setting" if ph == "set" else "mending" if ph == "knit" else None

    def vals(self, H, hive, dev, slot, n, sm):
        r = self.look(dev)
        occ = occ_of(dev)
        works = self.works(dev, r)
        inj = r["inj"] or {}
        v = inj.get(r["part"]) if r["part"] else None
        st = dev.get("st") or {}
        bones = {}
        for p, x in inj.items():
            if p in LIMB and (x[0] or x[4] > 0.0):
                bones[p] = {"knit": round(clamp(x[4] / KNIT_OK), 2)}
        hands = self.hands(H, hive, dev)
        healer = hands[0] if hands else 0.0
        b = n.body if n is not None else None
        rate = self.rate(hive, dev, r, hands) * (1.0 if r["cast"] and r["cure"] >= 1.0 else BARE) if works and r["ph"] == "knit" else 0.0
        fing = "still" if not works else {"set": "setting", "dress": "dressing", "feel": "feeling"}.get(r["ph"], "idle")
        tray = tray_of(dev)
        med = num(ECO.study(hive, "medicine"))
        return {
            # (the cage never presses more than three quarters of what the cap allows; standing open it presses nobody)
            "press": round(0.75 * num(P.dial(dev, "cage", 0), 1.0), 3), "loose": slot == 1 or not (works and r["ph"] in ("feel", "dress", "set", "knit")),
            "healer": slot == 1, "out": bool(getattr(b, "unconscious", False)), "bands": bool(r["bands"]), "lift": bool(r["lift"]), "phase": r["ph"], "works": works,
            "set": r["ph"] in ("feel", "set"), "q": round(num(r["q"]), 2), "wait": bool(works and r["ph"] == "knit" and not r["cast"]),
            "knit": round(clamp((v[4] if v else 0.0)), 3), "knit_u": round(clamp((v[4] if v else 0.0) / KNIT_OK), 3),
            "left": T.held_words((KNIT_OK - v[4]) / rate * GH) if v and rate > 0.0 else "nothing knitting now",
            "limb": WORD.get(r["part"], "none") if r["part"] else "none",
            "bones": bones, "fing": fing, "cage": round(num(st.get("cg")), 2),
            "resin": "waiting" if r["ph"] == "knit" and not r["cast"] else "curing" if r["cast"] and r["cure"] < 1.0
                     else "hard" if r["cast"] and r["ph"] == "knit" else "none",
            "cure": round(clamp(num(r["cure"])), 2),
            "skill": round(healer, 2), "know": round(med, 3), "learned": round(clamp(num((dev.get("proc") or {}).get("learned"))), 3), "hands": {"her": round(healer, 2), "hive": round(med, 2)},
            "word": self._word(r, works, bool(hands), n is not None and slot == 0 and self._hurt(n, False)),
            "face": {"brow": round(clamp(num(getattr(b, "pain", 0.0))), 2), "eyes": 0.5, "mouth": 0.3},
            "pain": round(num(getattr(b, "pain", 0.0)), 3), "temp": round(num(getattr(b, "temp", 37.0), 37.0), 2),
            "sed": round(min(0.3, num(getattr(b, "sedation", 0.0))), 2) if b is not None and slot == 0 else 0.0,
            "wounds": sum(1 for x in inj.values() if x[1] > 0.0), "breaks": sum(1 for x in inj.values() if x[0]),
            "splints": [1.0 if i < int(num(tray.get("medicine"))) else 0.0 for i in range(2)],
            "silks": [1.0 if i < int(num(tray.get("clotsilk"))) else 0.0 for i in range(4)],
            "curve": {"pts": [[i, round(min(KNIT_OK, (v[4] if v else 0.0) + rate * i), 3)] for i in range(0, 9, 1)], "now": 0},
            "sap": {"e": {"sap": 0.6 if works else 0.0, "resin": round(clamp(num(r["cure"])), 2) if r["ph"] == "knit" else 0.0,
                          "silk": 1.0 if r["ph"] == "dress" else 0.0, "craft": round(healer, 2) if occ[1] else 0.0}, "n": {}},
        }

    @staticmethod
    def _word(r, works, helped, other=False):
        """What the panel says of it.  other: she has a wound that is none of a limb's."""
        if not works:
            return "The cage stands open. Nothing works on her." if r["open"] else "The fingers are folded. Nothing works on her." if r["lift"] \
                else "The bands hang loose. Nothing works on her." if not r["bands"] else "It lies still. Nothing works on her."
        s = {"idle": "What still bleeds is no limb of hers: a cradle must have her." if other else "Nothing left to mend.", "feel": "The fingers feel along the bone for the break.",
             "dress": "Clot-silk goes round an open wound.",
             "set": "The fingers are setting the break. This is the part that hurts.",
             "knit": "The resin holds and the bone knits." if r["cast"] else "The break is held in bare ribs. It waits for a Wright's resin."}[r["ph"]]
        return s + (" A captive's hands steady the splint." if helped and r["ph"] == "knit" else "")

    # ---- the verbs
    def do_guide(self, H, hive, dev, slot, arg, by, conn):
        r = self.rec(dev)
        if slot != 0 or r["ph"] not in ("feel", "set"):
            return "Nothing is being set."
        q, best = clamp(num(arg)), r["q"]
        r["q"] = max(best, q)                               # (a worse line never takes back a better one)
        if q >= CLEAN_Q:
            return P.Done(GUIDED["met"])
        if q > 0.0 and q >= best:
            return P.Done(GUIDED["near"])
        return P.Done(GUIDED["held"] if best > 0.0 else GUIDED["off"], changed=False)

    def do_draught(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get(occ_of(dev)[slot])
        if n is None:
            return "She is too far off."
        if n.body.unconscious:
            return CANNOT_DRINK
        if ECO.draw(hive, "medicine", 1.0) < 1.0:
            return "The vaults hold nothing for pain."
        for _, p in body_parts(n.body):
            p["pain"] = num(p.get("pain")) * (1.0 - DRAUGHT_H)

    def do_warm(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get(occ_of(dev)[slot])
        if n is None:
            return "She is too far off."
        n.body.temp = max(n.body.temp, min(WARM_TO, n.body.temp + WARM_BY))

    def do_bands(self, H, hive, dev, slot, arg, by, conn):
        self.rec(dev).update(bands=False, t_open=round(H.now(), 1))
        self._show(H, dev, self.rec(dev))

    def do_fingers(self, H, hive, dev, slot, arg, by, conn):
        self.rec(dev).update(lift=True, t_open=round(H.now(), 1))
        self._show(H, dev, self.rec(dev))

    controls = P.Controls(
        head=[W.gauge("knit", "Knit", src="fn:knit", lo=0, hi=1, dec=2, marks=[(KNIT_OK, "the bone holds", 0)],
                      tip="How far the break in the cage has knitted.")],
        tabs={
            "held": [
                W.note("word", "What it is doing", src="fn:word"),
                W.section("limb", "The limb", [
                    W.bones("bones", "Bone lantern", sorted(LIMB), src="fn:bones", scope="slot"),
                    W.readout("now", "In the cage", rows=[("limb", "Limb", "fn:limb"), ("left", "Until it holds", "fn:left"),
                                                          ("breaks", "Breaks left", "fn:breaks"), ("wounds", "Wounds open", "fn:wounds")]),
                    W.meter("sed", "Sap in her blood", src="fn:sed", lo=0, hi=0.3, scope="slot"),
                    W.face("face", "Her face", src="fn:face", scope="slot")]),
                W.lock("set"), W.dial("cage"), W.seq("out"),
                W.meter("skill", "Healer's skill", src="fn:skill", lo=0, hi=1), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.lamp("fingers", "The fingers", {"idle": ("Idle", 0), "feeling": ("Feeling for the break", 1),
                                                  "setting": ("Setting a break", 2), "dressing": ("Dressing", 1),
                                                  "still": ("Lifted clear", 0)}, src="fn:fing"),
                W.meter("cagem", "Cage", src="fn:cage", lo=0, hi=1),
                W.lamp("resin", "The resin", {"none": ("None poured", 0), "waiting": ("Waiting for a Wright", 1),
                                              "curing": ("Curing", 1), "hard": ("Hard", 0)}, src="fn:resin"),
                W.meter("cure", "Resin set", src="fn:cure", lo=0, hi=1),
                W.flow("sap", "What goes into a mend", src="fn:sap",
                       nodes=[{"id": "board", "label": "Board", "x": 0, "y": 0.5, "kind": "bone"},
                              {"id": "ribs", "label": "Sap ribs", "x": 0.35, "y": 0.1, "kind": "gland"},
                              {"id": "rack", "label": "Tray", "x": 0.35, "y": 0.9, "kind": "bone"},
                              {"id": "step", "label": "Healer", "x": 0.8, "y": 0.9, "kind": "bone"},
                              {"id": "cage", "label": "Cage", "x": 0.8, "y": 0.3, "kind": "gland"}],
                       edges=[{"id": "sap", "a": "ribs", "b": "board", "res": "sap"}, {"id": "resin", "a": "ribs", "b": "cage", "res": "ichor"},
                              {"id": "silk", "a": "rack", "b": "board", "res": "plasma"}, {"id": "craft", "a": "step", "b": "cage", "res": "calm"}]),
                W.curve("curve", "The knit, hours ahead", src="fn:curve", xhi=8, yhi=1, xunit="h", marks=[(KNIT_OK, "holds", 0)]),
                W.spark("kn", "Knit, the last minutes", src="st.knit", n=60, every=2.0),
                W.strip("splints", "Splints on the rack", n=2, src="fn:splints"), W.strip("silks", "Dressings", n=4, src="fn:silks")],
            "hive": [
                W.bars("craft", "Who knows how to mend", items=[("her", "The healer", "fn:skill"), ("hive", "The hive", "fn:know")]),
                W.meter("learned", "Copied here from healers", src="fn:learned", lo=0, hi=1, dec=2,
                        tip="What this arbour has taken from its healers' hands. One who hides her craft gives it little."),
                W.meter("geodes", "Geodes for resin", src="stock.geodes", lo=0, hi=12, dec=0),
                W.meter("silkb", "Clot-silk in the vaults", src="stock.clotsilk", lo=0, hi=12, dec=0),
                W.meter("medb", "Stolen medicine", src="stock.medicine", lo=0, hi=8, dec=0)]},
        dials=[Dial("cage", "Ease the cage", unit="x", hive=1.0, lim=0.5, step=0.05, dir=-1, on="slot",
                    tip="How closely the rings hold the limb. The bone knits as well either way.")],
        verbs=[
            Verb("guide", "care", on="slot", label="Guide the set", tip="Line both rings up with the light on the bone: the set hurts half as much.",
                 when=lambda c: None if c.v["set"] and not c.v["healer"] else "Nothing is being set."),
            Verb("draught", "care", on="slot", label="Give her a draught", cd=GH, tip="One of the hive's stolen medicines: her pain halved.",
                 when=lambda c: CANNOT_DRINK if c.v["out"] else "The vaults hold nothing for pain." if ECO.stock_of(c.hive, "medicine") < 1.0 else
                 None if c.v["pain"] > 0.02 else "She has no pain to speak of."),
            Verb("warm", "care", on="slot", label="Warm her", cd=0.2 * GH, when=lambda c: None if c.v["temp"] < WARM_TO else "She is warm."),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "look", "breathe")),
            Verb("tap", "care", on="slot", label="Tap the ribs", fx="tap", arg=ArgSpec.keys("hope", "together", "wait")),
            Verb("bands", "release", on="slot", label="Loosen the bands",
                 when=lambda c: "Nothing binds her: open the cage." if c.v["healer"] else None if c.v["bands"] else "The bands hang loose."),
            Verb("fingers", "release", on="slot", label="Lift the fingers clear",
                 when=lambda c: "Nothing binds her: open the cage." if c.v["healer"] else "They are lifted clear." if c.v["lift"]
                 else "The fingers are setting: wait." if c.v["works"] and c.v["phase"] == "set" else None),
            Verb("free", "release", on="slot", label="Open the cage", fx="free",
                 when=lambda c: None if c.v["healer"] or c.v["lift"] else "Lift the fingers first."),
            Verb("splint", "loot", label="Take a splint", effect="take:splint:1", when=lambda c: None if num((c.dev.get("tray") or {}).get("medicine")) >= 1 else "No splints."),
            Verb("silk", "loot", label="Take clot-silk", effect="take:clot_silk:1",
                 when=lambda c: None if num((c.dev.get("tray") or {}).get("clotsilk")) >= 1 else "No dressings.")],
        seqs=[Seq("out", "release", on="slot", label="Free the patient", steps=[
            Step("bands", done=lambda v: v["healer"] or not v["bands"]),
            Step("fingers", done=lambda v: v["healer"] or v["lift"], ready=lambda v: v["healer"] or not v["bands"], why="Loosen the bands first."),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["healer"] or v["lift"], why="Lift the fingers first.")])],
        locks=[Lock("set", "align", on="slot", label="Guide the set", n=2, verb="guide", tries=99)],
        override="Open the arbour", hive_verbs=("restart", "retune", "rekey"),
        slotmap={"layout": "pair", "fields": [("strain", "Tired", "", "med.strain")], "names": ["board", "healer"]},
        vit=("hr", "pain", "temp", "blood", "con"), states={"setting": ("Setting a break", 1), "mending": ("Mending", 0)},
        cos=[Cos("resin", "color", "Resin glow", "#ffbf50")],
        presets={"Hive": {"resin": "#ffbf50"}, "Honey": {"resin": "#e8a830"}},
        toll={"cage": "fn:press", "sed": "fn:sed", "healer": "fn:loose"},
        logs={"set": "A break set ({quality})", "knit": "{name}'s {part} knit to {pct}%", "resin": "Resin poured round the splint"},
        exposure=("pain", "sed", "pressure"), procedure=("s.act",))

    # ------------------------------------------------------------------------------------------------ her mind
    def scores(self, c, d, cm, now):
        """The patient's modes on the board, the healer's at her step: each rules the other's out."""
        F, Ag, pain = num(c["F"]), num(c["Ag"]), num(c["pain"])
        if cm.get("slot") is None:                             # (her first moment in it: she has not looked round yet)
            return {m: 0.3 if m in ("endure", "watch") else -1.0 for m in KS.spec("arbour")["mind"]["modes"]}
        if cm.get("slot") == 1:
            return {"tend": 0.55 + 0.25 * num(c["kind"]) - 0.2 * F, "hide": 0.5 * d["resist"] + 0.4 * num(c["kind"]) + 0.15 * Ag,
                    "chat": 0.3 + 0.3 * num(c["outgoing"]) + 0.2 * num(c["kind"]) if cm.get("board") else -1.0,
                    "pain": -1.0, "calm": -1.0, "endure": 0.2, "watch": 0.2, "plead": -1.0}
        return {"tend": -1.0, "hide": -1.0, "chat": -1.0, "endure": 0.35 + 0.3 * num(c["disciplined"]) + 0.2 * pain,
                "pain": 1.3 * pain - 0.1, "calm": 0.4 + 0.3 * num(c["sed"]) - 0.6 * pain - 0.4 * F,
                "watch": 0.35 + 0.25 * num(c.get("intellectual")) - 0.3 * pain, "plead": 0.3 + 0.5 * F - 0.2 * Ag}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        slot = int(ah.get("slot", 0))
        cm["slot"] = slot
        hive, dev = H.devices.get(ah.get("dev"))
        if dev is None:
            return
        if slot == 1:
            cm["board"] = bool(occ_of(dev)[0])
            if cm["board"]:
                n.mind.approach("trust", 0.4, 0.004, None, "someone needs my hands, and they still know how", None, now)
        else:
            ph = self.look(dev)["ph"]
            if ph in ("feel", "set"):
                n.mind.approach("fear", 0.6, 0.03, None, "bone fingers feeling along my broken limb", None, now)
            elif ph == "knit":
                n.mind.approach("fear", 0.3, 0.01, None, "they are mending me, and I know what for", None, now)

    def body_text(self, n, now):
        ah = n.d.get("ahold") or {}
        if int(ah.get("slot", 0)) == 1:
            return "Your arms ache from holding steady; there is dried resin on your fingers and it smells of honey."
        if not ah.get("hurt"):
            return "Nothing hurts now. The limb is stiff and warm and whole, and that frightens you more than the pain did."
        kn = med_of(n).get("inj") or {}
        part = max(kn, key=kn.get) if kn else None
        if part and kn[part] > 0.0:
            return "Your %s lies in a cage of warm resin; it itches deep in the bone, where it is growing together." % WORD.get(part, "limb")
        return "Something is broken and every breath finds it; the board under you is warm and hums."
