"""The Grading Carousel (plan WP-D3.1): six women stand on a wheel, their backs to six ribbed plates, and the wheel carries each of
them past the hive's six questions - weight, blood, breath, nerve, bone, band.  What it learns is her ledger entry, each reading as
sure as the dial and the dwell that took it; the Cantor sends her on by it.

The wheel is ONE number, the phase (proc.ph: swings turned since it was built).  Its whole part is st.k, the station the first
plate stands at; a woman's progress is the phase now less the phase she came at, six swings a grading.  Everything the wheel does to
anyone is an integral over the phase (_press), cut where a station ends, so a far step of a game day and a day of near ticks agree.

What turns it: the Stair's torque.  Under a torque of 0.3 it moves at a third of the pace, and only with a Keeper's weight on the
capstan bar (the chore `turn`; out of your sight the hive leans on it by itself); in your sight with no Keeper there it stands.

What she can do: falter.  Shallow breath, a slack grip and a steady stare at the wrong lamp cost her stamina, voice and nerve
readings a third of their worth, and the hive sends her somewhere by a number she chose.
"""
import math
import zlib
from types import SimpleNamespace

from ..core.rng import clamp
from . import background as BG
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_math as PM
from .devices import Kind, ache, hive_hand, lower_end, register, sense
from .dev_basic import from_spec
from .dev_cradle import f_, fx, med_of, sm_med, tell, unseen
from .panel import Alarm, Cos, Dial, Seq, Step, Verb
from .panel import Wd as W

GH, DAY = PM.GAME_HOUR, PM.GAME_DAY
ROW = KS.spec("carousel")
STATIONS = ("plate", "lancets", "horn and grip", "bell", "pane", "bander")
WEIGHT, LANCET, HORN, BELL, PANE, BAND = range(6)
SWINGS_GH = 6.0                         # swings a game hour at the hive's pace: six stations, one game hour
SLOW, TORQUE_MIN = 1.0 / 3.0, 0.3       # hand-turned: a third of the pace, when the line shaft gives less than this
HAND_S = 60.0                           # clock s a Keeper's lean on the capstan lasts
LONGEST_GH = 3.5                        # no grading is planned longer than this
SWING_S = 4.0                           # clock s the wheel takes to swing to rest once the ratchet is locked
SPO2_LOW, SPO2_DROP = 94.6, 3.4         # the breath horn: how far her oxygen may dip (the row's stop is 94)
STRAIN = ROW["med"]["strain"]           # the grip bulb
FALTER_K, FALTER_BG = 0.35, ROW["mind"]["bg"]["falter"]
STALE_S = (3.0 * DAY, 2.0 * DAY)        # a ledger entry's life (an archive hive's)
MAG, MAG_GH = 12.0, 0.75                # the bander's magazine, and the bands it grows a game hour
SPARES = 6                              # what a Drone carries off to a Tally
LOOT_DAY = 4                            # spare bands a player finds a game day
STATION_WORD = ("weighed", "blood", "breath", "nerve", "bone", "band")
DOING = ("The disc under her feet dips and settles: her weight, her height, the span of her shoulders.",
         "A cup closes on her fingertips: five drops climb five glass threads.",
         "The horn waits a hand from her mouth and asks for one long breath; the bulb asks for her grip.",
         "Behind her head a clapper swings. It will not say when.",
         "A pane of light stands beside her: her bones, her vessels, her heart and lungs at work.",
         "A clamp lays a soft band over her sleeve, and somewhere a vial lights.")
GATES = ("ward", "blood", "quiet", "works", "atelier", "rest")
GATE_LABEL = {"ward": "ward", "blood": "blood", "quiet": "quiet", "works": "works", "atelier": "atelier", "rest": "rest"}
# which of the hub's six gates leads to a kind (the halls' own directions); what is not here goes by the works gate
GATE_OF = dict([(k, "blood") for k in ("orrery", "spinneret", "thorn", "bellows", "bloom", "inmost", "frame", "organ", "cocoon", "maw")]
               + [(k, "rest") for k in ("orchard", "arbour", "cradle", "berth", "somnarium", "consoler", "vine")]
               + [(k, "quiet") for k in ("murmur", "vigil", "mindseye", "lattice", "ganglion", "echo", "memory")]
               + [(k, "atelier") for k in ("mimic", "lexicon", "mirrorhands", "palate")] + [("shelfward", "ward")])
READS = ("hb", "plt", "plasma", "titre", "tone", "hush")
NEWCOMER = {"towndust": 0.2, "reflex": 0.04, "anatomy": 0.06}  # what one new subject leaves
AT = ("at the plate", "the lancets", "at the horn", "at the bell", "at the pane", "at the clamp")      # (the slot map shows twelve letters)
SPARED = "The floor is sparing her: the wheel carries her on, and the arms stay folded while she passes."
GUESS_CF = 0.3                          # how sure a reading is that nobody could take (no record of her): under a half, so none
PH_MAX = 1e9                            # (no wheel has turned this far: a phase past it is junk)
FRESH = {"id": None, "p0": 0.0, "p": 0.0, "dw": [0.0] * 6, "q": [0.0] * 6, "rd": [0.0] * 6, "tru": None, "cuff": True, "done": False, "sp": False}
# the halls a reading speaks for, the best first
WAYS = {"build": ("orrery", "frame"), "stamina": ("stepmill", "dynamo"), "voice": ("lung", "organ"), "nerve": ("inmost", "vigil"),
        "mind": ("lattice", "loom")}
PRESSED = {"stamina": HORN, "voice": HORN, "nerve": BELL}       # what she can falter at, and the station that reads it


def _rec():
    return {k: list(v) if isinstance(v, list) else v for k, v in FRESH.items()}


def _hash01(*parts):
    """A number 0..1 of the words: the same near and far, today and after a reload."""
    return (zlib.crc32("|".join(str(p) for p in parts).encode()) & 0xFFFFFF) / float(0x1000000)


def _first(name):
    return str(name or "someone").split()[0]


def _stat(d, k, dflt=0.5):
    return clamp(f_((d or {}).get(k), dflt))


def _ok(v):
    """A finite number (what a save may hold where a number belongs, and may not)."""
    return type(v) in (int, float) and v - v == 0


def herself(rec):
    """Her saved record, readable as she is in the world: her stats, her leanings, her skills, her body's measures."""
    d = lambda k: rec.get(k) if isinstance(rec.get(k), dict) else {}
    b = d("body")
    return SimpleNamespace(stats=d("stats"), tags=d("tags"), skills=d("skills"),
                           body=SimpleNamespace(height=b.get("height"), mass=b.get("mass"), hygiene=b.get("hygiene")))


def truths(n, sm, nid):
    """What a patient, honest wheel would read of her: build, stamina, voice, nerve, mind (0..1).  From herself (in the world, or
    `herself` out of it); with no record of her, what the index says and an even guess for the rest."""
    if n is not None:
        s, t, sk = n.stats, n.tags, n.skills
        b = getattr(n, "body", None)
        h, m = f_(getattr(b, "height", 1.65), 1.65), f_(getattr(b, "mass", 60.0), 60.0)
        return {"build": clamp(0.5 * (h - 1.45) / 0.45 + 0.5 * (m - 42.0) / 46.0),
                "stamina": clamp(0.5 * _stat(s, "endurance") + 0.3 * _stat(s, "strength") + 0.2 * _stat(s, "agility")),
                "voice": clamp(0.5 * _stat(s, "charisma") + 0.5 * _stat(sk, "singing", _stat(sk, "music", 0.3))),
                "nerve": clamp(0.4 * _stat(s, "courage") + 0.3 * _stat(s, "self_control") + 0.2 * _stat(s, "willpower")
                               + 0.1 * _stat(t, "calm", 0.3)),
                "mind": clamp(0.6 * _stat(s, "intelligence") + 0.2 * _stat(s, "perception")
                              + 0.2 * max(_stat(t, "curious", 0.0), _stat(t, "intellectual", 0.0)))}
    sm = sm or {}
    g = lambda k: 0.3 + 0.4 * _hash01(nid, k)
    return {"build": g("build"), "stamina": g("stamina"), "voice": g("voice"), "mind": g("mind"),
            "nerve": clamp(0.4 * f_(sm.get("courage"), 0.5) + 0.3 * f_(sm.get("sc"), 0.5) + 0.3 * g("nerve"))}


def gate_of(kind):
    return GATE_OF.get(kind, "works")


class Vals(dict):
    """What the panel may ask of a place: each value worked out when it is first read (VALUES), since the slot map asks a few of
    six places at every pass and a tab asks the rest of one."""

    __slots__ = ("k", "H", "hive", "dev", "n", "sm", "nid", "ph", "p", "st")

    def __init__(self, k, H, hive, dev, slot, n, sm):
        occ = dev.get("occ") or ()
        self.k, self.H, self.hive, self.dev, self.n, self.sm = k, H, hive, dev, n, sm
        self.nid = occ[slot] if isinstance(slot, int) and 0 <= slot < len(occ) else None
        self.ph = k.phase(dev)
        self.p = k.look(dev, slot, self.ph) if self.nid else FRESH
        self.st = (slot + int(self.ph)) % 6 if self.nid else None

    def __contains__(self, key):
        return key in VALUES

    def __missing__(self, key):
        v = self[key] = VALUES[key](self)
        return v

    def get(self, key, d=None):
        return self[key] if key in VALUES else d


def _at(v):
    return "" if v.st is None else "graded" if v.p["done"] else "spared" if v["eased"] else AT[v.st]


def _card(v):
    """{grade: (value, confidence)} of her entry; a guess is the population's middle with no confidence."""
    e = v["entry"][0] or {}
    g, cf, out = e.get("g") or {}, e.get("cf") or {}, {}
    for k in KS.GRADES:
        x = g.get(k)
        out[k] = (0.5, 0.0) if x is None else (f_(x), clamp(f_(cf.get(k), f_(g.get("c")))))
    return out


def _kin(v):
    """Who of her own the hive holds, and where."""
    kin = {k for k in (v.sm or {}).get("kin") or () if isinstance(k, str)}
    if not kin:
        return ()
    idx, out = v.H.s.npcs.index, []
    for dv in (v.hive.get("devices") or {}).values():
        for o in dv.get("occ") or ():
            if o and o in kin:
                lab = (KS.SPECS.get(dv.get("kind")) or {}).get("name", "somewhere")
                out.append("%s, %s, %s" % (_first((idx.get(o) or {}).get("name")), lab, str(dv.get("room") or "a hall").replace("_", " ")))
    return out


VALUES = {
    "card": _card,
    "kin": _kin,
    "pw": lambda v: v.k.pace(v.H, v.hive, v.dev),
    "pace": lambda v: v["pw"][0] if any(v.dev.get("occ") or ()) else 0.0,
    "why": lambda v: v["pw"][1],
    "station": lambda v: v.st,
    "done": lambda v: bool(v.p["done"]),
    "prog": lambda v: 0.0 if v.nid is None else 1.0 if v.p["done"] else clamp((v.ph - v.p["p0"]) / 6.0),
    "cuff": lambda v: bool(v.p["cuff"]),
    "rest": lambda v: v.k._rest(v.H, v.dev),
    "entry": lambda v: v.k._entry(v.hive, v.nid, v.H.now()) if v.nid else (None, None, True),
    "stale": lambda v: bool(v["entry"][2]),
    "aged": lambda v: v["entry"][1] is None,
    "bands": lambda v: int(f_((v.dev.get("tray") or {}).get("census"))),
    "halt": lambda v: bool((v.dev.get("proc") or {}).get("halt")),
    "eased": lambda v: bool(v.nid) and not v.p["done"] and v.k._spared(v.H, v.p, v.nid, v.n, v.sm),
    "stn": _at,
    "bound": lambda v: v.k.bound(v.H, v.hive, v.nid) if v.nid else ("shelfward", False),
    "gate": lambda v: "%s gate" % GATE_LABEL[gate_of(v["bound"][0])] if v.nid else "",
    "vial": lambda v: v.k._vial(v.hive, v.nid, (v.n.d if v.n is not None else v.sm or {}).get("med")),
}


@from_spec
class Carousel(Kind):
    kind = "carousel"

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._have = (None, 0, frozenset())
        self._run = {}                  # what one stretch of the wheel leaves for the next hook of the same turn (never saved)

    def _rt(self, dev):
        """This device's running notes: seg [t0, t1, phase0, phase1, stop], the pace over it, the bands it could not hold."""
        got = self._run.get(id(dev))
        if got is None or got["dev"] is not dev:
            if len(self._run) > 64:
                self._run.clear()
            got = self._run[id(dev)] = {"dev": dev, "seg": None, "r": 0.0, "spill": 0.0}
        return got

    @staticmethod
    def _eased(H, nid, n=None, sm=None):
        """Is the vital floor sparing her now (Kind.ease in tick's place)?"""
        n = n if n is not None else H.s.npcs.active.get(nid)
        ah = n.d.get("ahold") if n is not None else (sm or H.s.npcs.index.get(nid) or {}).get("taken")
        return bool(isinstance(ah, dict) and ah.get("ease"))

    @staticmethod
    def _at_stop(b):
        """Is she past one of the row's own stops (kspec stops: her breath, her senses)?  Her breath is judged with the margin
        the horn keeps from the stop: the horn never takes her under it, so whoever is there has another trouble, and a breath
        that has just begun to come back does not hide it."""
        return bool(f_(getattr(b, "spo2", 98.0), 98.0) < SPO2_LOW + 0.05 or getattr(b, "unconscious", False))

    def _spared(self, H, p, nid, n=None, sm=None):
        """Does nothing ask anything of her now: the floor spares her, or she came to a stop on this visit (place.sp: it holds
        until she leaves - whoever fainted here is not handed the horn again because she has opened her eyes)."""
        return bool(p.get("sp")) or self._eased(H, nid, n, sm)

    # ------------------------------------------------------------------------------------------------ its state
    def st0(self, dev):
        dev.setdefault("tray", {}).setdefault("census", 9.0)
        return {"k": 0, "tq": 0.5, "act": 0, "mute": 0, "pane": 0, "jam": 0, "lock": 0, "cuf": 0, "ban": 0, "mag": 9}

    def _proc(self, dev):
        pr = dev.get("proc")
        if not isinstance(pr, dict):
            pr = dev["proc"] = {}
        if "ph" not in pr:                                      # (what a hand has set already stays)
            for k, v in {"ph": 0.0, "pt": None, "rate": 0.0, "run": False, "halt": False, "halt_ph": None, "s": [], "bt": [],
                       "day": -1, "today": {}, "loot": []}.items():
                pr.setdefault(k, v)
        self._mend_proc(pr)
        if pr.get("halt") and pr.get("halt_ph") is None:        # (halted by whatever hand: the next station is where it stops)
            pr["halt_ph"] = math.ceil(f_(pr["ph"]) - 1e-9)
        return pr

    @staticmethod
    def _mend_proc(pr):
        """What a save may have spoiled, back at its default: the wheel turns on from there."""
        ph = pr["ph"]
        if not (_ok(ph) and 0.0 <= ph <= PH_MAX):
            pr["ph"] = 0.0
        for k in ("pt", "halt_ph", "hand_t", "lock_t", "sw_t"):
            v = pr.get(k)
            if v is not None and not (_ok(v) and 0.0 <= v <= PH_MAX * GH):
                pr[k] = None
        for k in ("s", "bt", "loot"):
            if type(pr.get(k)) is not list:
                pr[k] = []
        if pr["loot"] and not all(_ok(t) for t in pr["loot"]):
            pr["loot"] = [t for t in pr["loot"] if _ok(t)]
        if type(pr.get("today")) is not dict or not all(_ok(v) for v in pr["today"].values()):
            pr["today"] = {}
        if not _ok(pr.get("day")):
            pr["day"] = -1
        if pr.get("halt") and pr.get("halt_ph") is not None and pr["halt_ph"] > pr["ph"] + 1.0:
            pr["halt_ph"] = None                                # (a halt is never further off than the next station)

    @staticmethod
    def _sound(r, ph):
        """Is a place's record whole: her swings, dwells and readings all numbers, and none of them ahead of the wheel?"""
        if type(r) is not dict or not (_ok(r.get("p0")) and _ok(r.get("p"))) or r["p0"] > ph + 1e-6 or r["p"] > ph + 1e-6 \
                or r["p"] < r["p0"] - 1e-6:
            return False
        for k in ("dw", "q", "rd"):
            v = r.get(k)
            if type(v) is not list or len(v) != 6:
                return False
            for x in v:
                if not (_ok(x) and x >= 0.0):
                    return False
        t = r.get("tru")
        return t is None or type(t) is dict and all(_ok(t.get(k)) for k in KS.GRADES)

    @staticmethod
    def _mend(r, nid, ph):
        """A spoiled record made whole: what can still be read of it stays, and she stands as far round as her dwells say."""
        out = _rec()
        if type(r) is not dict:
            return out                                          # (nothing left of it: she begins again)
        for k in ("dw", "q", "rd"):
            v = r.get(k)
            if type(v) is list and len(v) == 6 and all(_ok(x) and 0.0 <= x <= 2.0 for x in v):
                out[k] = list(v)
        t = r.get("tru")
        if type(t) is dict and all(_ok(t.get(k)) for k in KS.GRADES):
            out["tru"] = dict(t)
        gone = min(6.0, sum(out["dw"]))
        out.update(id=nid, p0=ph - gone, p=ph, cuff=r.get("cuff") is not False, done=r.get("done") is True, sp=r.get("sp") is True)
        return out

    def look(self, dev, slot, ph=None):
        """A place's record for reading (vals, exposure, exit_t: nothing is written)."""
        pr = dev.get("proc")
        s = pr.get("s") if isinstance(pr, dict) else ()
        s = s if type(s) is list else ()
        occ = dev.get("occ") or ()
        r = s[slot] if isinstance(slot, int) and 0 <= slot < len(s) else None
        nid = occ[slot] if isinstance(slot, int) and 0 <= slot < len(occ) else None
        if ph is None:
            ph = self.phase(dev)
        if nid and type(r) is dict and r.get("id") == nid:
            p0, p = r.get("p0"), r.get("p")                     # (the board asks this often: only what it reads; `place` weighs all)
            return r if _ok(p0) and _ok(p) and p0 <= p <= ph + 1e-6 else self._mend(r, nid, ph)
        return dict(FRESH, id=nid, p0=ph, p=ph)

    def place(self, dev, slot, nid=None):
        """The same for writing: a fresh record for whoever stands there now."""
        pr = self._proc(dev)
        while len(pr["s"]) <= slot:
            pr["s"].append(_rec())
        occ = dev.get("occ") or ()
        nid = nid or (occ[slot] if slot < len(occ) else None)
        r = pr["s"][slot]
        if type(r) is not dict or r.get("id") != nid:
            r = pr["s"][slot] = _rec()
            r.update(id=nid, p0=pr["ph"], p=pr["ph"])
        elif not self._sound(r, pr["ph"]):
            r = pr["s"][slot] = self._mend(r, nid, pr["ph"])
        return r

    def body_at(self, dev, slot, n=None):
        """On the wheel: her plate's place at the first station's phase (n None: the geometry the tile carries), or where the
        wheel has carried it (n: whoever stands there now)."""
        w = dev.get("wheel") or [dev["a"][0] + 0.5, dev["a"][1], dev["a"][2] + 0.5]
        sc = dev.get("sc")
        if isinstance(sc, list) and 0 <= slot < len(sc):
            x, z = sc[slot][0] + 0.5 - w[0], sc[slot][2] + 0.5 - w[2]
            a, r = math.atan2(z, x), math.hypot(x, z)
        else:
            a, r = slot * math.pi / 3.0 + (int(f_(dev.get("f"))) & 3) * math.pi / 2.0, 2.6      # (turned with the anchor)
        if n is not None:
            a += int(f_((dev.get("st") or {}).get("k"))) * math.pi / 3.0
        c, s = math.cos(a), math.sin(a)
        return [w[0] + r * c, dev["a"][1] + 0.32, w[2] + r * s], math.atan2(-c, -s)

    # ------------------------------------------------------------------------------------------------ the wheel
    def phase(self, dev, t=None):
        """The phase at a clock time in the last stretch the wheel was moved over (None: now)."""
        pr = dev.get("proc") if isinstance(dev.get("proc"), dict) else {}
        ph = pr.get("ph")
        ph = ph if _ok(ph) and 0.0 <= ph <= PH_MAX else 0.0
        if t is None:
            return ph
        rt = self._rt(dev)
        seg = rt["seg"]
        if not seg or t >= seg[1] or seg[3] != ph:
            return ph
        t0, t1, p0, p1, stop = seg
        r = rt["r"]
        return min(p1, p0 + r * max(0.0, min(t, stop) - t0) / GH)

    def pace(self, H, hive, dev, now=None):
        """Swings a game hour the wheel would make with somebody on it (0: it stands), and why: "ok", "hand", or what holds it."""
        st, pr = dev.get("st") or {}, dev.get("proc") or {}
        if not ECO.running(dev):
            return 0.0, "jam" if dev.get("jam") else "stopped"
        if st.get("lock"):
            return 0.0, "lock"
        if pr.get("halt") and f_(pr.get("ph")) >= f_(pr.get("halt_ph")) - 1e-9:
            return 0.0, "halt"
        for nid in dev.get("occ") or ():
            n = H.s.npcs.active.get(nid) if nid else None
            if n is not None and getattr(n.body, "unconscious", False):
                return 0.0, "faint"
        pf = f_(ECO.power_factor(hive, dev), 1.0)
        if pf <= 0.0:
            return 0.0, "dark"
        r = SWINGS_GH * f_(dev.get("mx"), 1.0) * pf
        if f_(ECO.level(hive, "torque", dev), 0.5) >= TORQUE_MIN:
            return r, "ok"
        now = H.now() if now is None else now
        if pr.get("hand_t") is not None and 0.0 <= now - f_(pr["hand_t"]) <= HAND_S or unseen(H, dev):
            return r * SLOW, "hand"
        return 0.0, "idle"

    def _stop_t(self, H, dev, pr, t0, r):
        """When the wheel has nobody left to turn for: the last grading's finish, or her session's end if sooner."""
        stop = t0
        for i, nid in enumerate(dev.get("occ") or ()):
            if not nid:
                continue
            p = self.place(dev, i, nid)
            if p["done"]:
                continue
            t = t0 + max(0.0, 6.0 - (pr["ph"] - p["p0"])) / r * GH
            end = self._end(H, dev, nid)
            stop = max(stop, t if end is None else min(t, end))
        if pr.get("halt"):
            stop = min(stop, t0 + max(0.0, f_(pr.get("halt_ph")) - pr["ph"]) / r * GH)
        return stop

    @staticmethod
    def _end(H, dev, nid):
        n = H.s.npcs.active.get(nid)
        ah = (n.d.get("ahold") if n is not None else (H.s.npcs.index.get(nid) or {}).get("taken")) or {}
        e = ah.get("end_t")
        return f_(e) if e is not None else None

    def advance(self, H, hive, dev, now, dtc=0.0):
        """The wheel moved on to `now` (once: a second call at the same time does nothing)."""
        pr, st = self._proc(dev), dev.setdefault("st", {})
        if pr["pt"] is None or pr["pt"] > max(now, H.now()) + GH:      # (never moved yet; or a clock out of the future)
            pr["pt"] = now - max(0.0, dtc)
        r, why = self.pace(H, hive, dev, now)
        t0 = pr["pt"]
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                self.place(dev, i, nid)
        turning = False
        if now > t0:
            p0 = pr["ph"]
            stop = min(now, self._stop_t(H, dev, pr, t0, r)) if r > 0 else t0
            pr["ph"] = p0 + r * max(0.0, stop - t0) / GH
            if pr.get("halt") and abs(pr["ph"] - f_(pr.get("halt_ph"))) < 1e-9:
                pr["ph"] = float(pr["halt_ph"])
            rt = self._rt(dev)
            rt["seg"], rt["r"] = [t0, now, p0, pr["ph"], stop], r
            pr["pt"] = now
            turning = pr["ph"] > p0
            if int(pr["ph"]) != int(p0):
                pr["sw_t"] = stop - ((pr["ph"] - int(pr["ph"])) / r * GH if r > 0 else 0.0)     # (a halt met by a rounding)
        pr["rate"], pr["why"] = r, why
        if pr.get("hand") and not 0.0 <= now - f_(pr.get("hand_t")) <= 0.5 * HAND_S:
            pr["hand"] = False                                  # (the next Keeper is called while this one's push still turns it)
        pr["run"] = bool(turning or (r > 0 and any(o and not self.look(dev, i)["done"] for i, o in enumerate(dev.get("occ") or ()))))
        k = int(pr["ph"]) % 6
        act = pane = 0
        for i, nid in enumerate(dev.get("occ") or ()):
            p = self.look(dev, i) if nid else None
            if nid and not p["done"] and not self._spared(H, p, nid):      # (no arm unfolds over a woman who is spared)
                s = (i + k) % 6
                act |= 1 << s
                pane = 1 if s == PANE else pane
        st.update(k=k, tq=round(f_(ECO.level(hive, "torque", dev), 0.5), 2), act=act, pane=pane)
        self._shows(dev)

    def _shows(self, dev):
        """What the tile says of the cuffs (a bit a plate whose pair hangs open), of the bands (a bit a woman whose bracelet
        has its light) and of the bander's stack (whole bands)."""
        cuf = ban = 0
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                p = self.look(dev, i)
                cuf |= 0 if p["cuff"] else 1 << i
                ban |= 1 << i if p["done"] or p["dw"][5] >= 0.5 else 0
        dev["st"].update(cuf=cuf, ban=ban, mag=int(clamp(f_((dev.get("tray") or {}).get("census")), 0.0, MAG) + 1e-6))

    def _done_t(self, dev, p, now):
        """The clock time her sixth station ended, in the stretch just turned."""
        rt = self._rt(dev)
        seg, goal = rt["seg"], p["p0"] + 6.0
        if not seg or rt["r"] <= 0 or not seg[2] <= goal <= seg[3] + 1e-6:
            return now
        return min(now, seg[0] + (goal - seg[2]) / rt["r"] * GH)

    def _strength(self, H, dev):
        """How sure a full dwell at each station is (0..1): the dials' own settings (panel_math's projection)."""
        c = (PM.proj_carousel(self._dials(dev)) or {}).get("conf") or {}
        mute = bool((dev.get("st") or {}).get("mute"))
        return [1.0, f_(c.get("lancet"), 1.0), f_(c.get("horn"), 1.0), 0.0 if mute else f_(c.get("bell"), 1.0), 1.0, 1.0]

    def _dials(self, dev):
        return {k: f_(P.dial(dev, k), d) for k, d in (("lancet", 5.0), ("horn", 1.0), ("grip", 1.0), ("bell", 1.0))}

    def _press(self, H, hive, dev, slot, nid, n, med, ah, t):
        """Her passage up to clock time t: the one place the wheel touches her record - near and far.  Returns the stations she
        came to in this stretch."""
        p = self.place(dev, slot, nid)
        if p["done"]:
            return []
        if p.get("sp"):                                         # (she came to a stop: the wheel carries her on, unread)
            p["p"] = max(p["p"], min(self.phase(dev, t), p["p0"] + 6.0))
            return []
        e = (hive.get("ledger") or {}).get(nid)
        if isinstance(e, dict) and e.get("fin"):                # (a mark of another visit: she is not read yet)
            e.pop("fin")
        falter = FALTER_BG if ah is None else clamp(f_(ah.get("falter")))
        if p["tru"] is None and n is not None:                  # (out of the world her record is opened once, when it is written: _finish)
            p["tru"] = {k: round(v, 4) for k, v in truths(n, None, nid).items()}
        a, b = p["p"], min(self.phase(dev, t), p["p0"] + 6.0)
        w, grip, came = self._strength(H, dev), self._dials(dev)["grip"], []
        while a < b - 1e-12:
            e = min(b, math.floor(a + 1e-9) + 1.0)
            i = (slot + int(math.floor(a + 1e-9))) % 6
            d = e - a
            if p["dw"][i] <= 0.0:
                came.append(i)
            p["dw"][i] += d
            p["q"][i] += d * w[i]
            p["rd"][i] += d * (1.0 - FALTER_K * falter)     # (how much of herself she lets be read, turn by turn)
            if i == HORN and f_(med.get("strain")) < STRAIN["cap"]:
                med["strain"] = min(STRAIN["cap"], f_(med.get("strain")) + STRAIN["in"] * grip * d)
            a = e
        p["p"] = max(p["p"], b)
        return came

    # ------------------------------------------------------------------------------------------------ her passage
    def session_s(self, H, hive, dev, slot, med):
        r, _ = self.pace(H, hive, dev)
        if r <= 0.0:
            r = SWINGS_GH if f_(ECO.level(hive, "torque", dev), 0.5) >= TORQUE_MIN else SWINGS_GH * SLOW
        return min(LONGEST_GH, 6.0 / r) * GH + 2.0              # (two seconds to be read out and told off to a gate)

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self.advance(H, hive, dev, now)
        pr = self._proc(dev)
        while len(pr["s"]) <= slot:
            pr["s"].append(_rec())
        pr["s"][slot] = _rec()
        self.place(dev, slot, n.id)["tru"] = {k: round(v, 4) for k, v in truths(n, None, n.id).items()}
        ah["st"] = (slot + int(pr["ph"])) % 6

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if self._at_stop(n.body):
            self.place(dev, slot, n.id)["sp"] = True
        self.advance(H, hive, dev, now)
        pr, b, ev = self._proc(dev), n.body, []
        for i in self._press(H, hive, dev, slot, n.id, n, med_of(n), ah, now):
            ev += self._arrive(H, hive, dev, slot, n, i, now)
        s = self._carry(dev, slot, n, ah)
        p = self.place(dev, slot)
        if s == HORN and pr["rate"] > 0 and not p["done"] and not p.get("sp"):
            low = max(SPO2_LOW, 98.0 - SPO2_DROP * self._dials(dev)["horn"])
            if b.spo2 > low:
                b.spo2 = max(low, b.spo2 - 0.5 * dtc)
        still = pr["why"] in ("halt", "lock", "idle", "faint")
        if still and not ah.get("still") and not p["done"]:
            ev.append("still")
        ah["still"], ah["spare"] = still, bool(p.get("sp"))
        if not p["done"] and p["p"] - p["p0"] >= 6.0 - 1e-6:
            self._finish(H, hive, dev, slot, n.id, n, n.d.setdefault("med", {}), self._done_t(dev, p, now))
            lower_end(H, n.id, math.floor(now * 10.0) / 10.0)
            ev.append("gate")
        tell(H, dev, ROW["st"])
        return ev

    def _carry(self, dev, slot, n, ah):
        """The wheel has her: the station she stands at now, and where that is (her hold's place and turn go with the plate)."""
        s = (slot + int(self._proc(dev)["ph"])) % 6
        if s != ah.get("st") or "stk" not in ah:
            at, yaw = self.body_at(dev, slot, n)
            ah["at"], ah["yaw"], ah["stk"], ah["st"] = [round(v, 3) for v in at], round(yaw, 4), 1, s
        return s

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Spared by the floor: the wheel carries her on, and what passes her meanwhile asks and learns nothing."""
        self.advance(H, hive, dev, now)
        self._carry(dev, slot, n, ah)
        p = self.place(dev, slot, n.id)
        if not p["done"]:
            p["p"] = max(p["p"], min(self.phase(dev, now), p["p0"] + 6.0))
        tell(H, dev, ROW["st"])
        return []

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        if (dev.get("proc") or {}).get("pt") is None or now > f_(dev["proc"]["pt"]):
            self.advance(H, hive, dev, now)
        med = sm_med(sm)
        self._press(H, hive, dev, slot, nid, None, med, None, now)
        p = self.place(dev, slot, nid)
        if not p["done"] and p["p"] - p["p0"] >= 6.0 - 1e-6:
            self._finish(H, hive, dev, slot, nid, None, med, self._done_t(dev, p, now))
            lower_end(H, nid, math.floor(now * 10.0) / 10.0)

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        """Her time is up with stations still to come (halted, slowed): what was read is all the hive learns of her."""
        p = self.place(dev, slot, nid)
        if not p["done"]:
            med = n.d.setdefault("med", {}) if n is not None else sm_med(sm)
            self._press(H, hive, dev, slot, nid, n, med, (n.d.get("ahold") if n is not None else None), now)
            self._finish(H, hive, dev, slot, nid, n, med, now)

    def _arrive(self, H, hive, dev, slot, n, i, now):
        """A station closes on her: what she feels of it, and its word for her mind."""
        b, name = n.body, _first(H.name_of(n.id))
        if i == WEIGHT:
            return ["weigh"]
        if i == LANCET:
            v = 0.2 * self._dials(dev)["lancet"] / 5.0
            sense(b, "l_hand", "pain", v, "the lancet cup")
            ache(b, "l_hand", 0.15 * self._dials(dev)["lancet"] / 5.0)
            return ["lancet"]
        if i == HORN:
            return ["horn"]
        if i == BELL:
            if (dev.get("st") or {}).get("mute"):
                return []
            fx(H, {"t": "fx", "kind": "hollow_startle", "pos": self.body_at(dev, slot, n)[0], "slot": slot, "dev": dev["id"]},
               self.body_at(dev, slot, n)[0])
            H.devices.log(dev, "startle", name=name, s=round(3.0 + 20.0 * (1.0 - f_((self.look(dev, slot)["tru"] or {}).get("nerve"), 0.5)), 1))
            return ["bell"]
        if i == PANE:
            return ["pane"]
        return ["bander"] if self._band(H, hive, dev, n.id, n.d, H.s.npcs.index.get(n.id), now) else []

    def _band(self, H, hive, dev, nid, d, sm, now):
        """A band closed over her sleeve, a vial lit in the Tally: one from the magazine.  One she wears already is only read."""
        from .dev_maw import band_record
        if not isinstance(hive.get("census"), dict) or not isinstance(sm, dict):
            return False
        rec = d if d is not None else sm
        old = (rec.get("med") or {}).get("band")
        have = f_((dev.get("tray") or {}).get("census"))
        new = not old or str(old) not in hive["census"]
        if new and have < 1.0:
            return False
        band = band_record(hive, rec, nid)
        if rec is not sm:
            band_record(hive, sm, nid)
        if new:                             # (what the full magazine could not hold this turn grows into the gap)
            rt = self._rt(dev)
            back = min(1.0, rt["spill"])
            rt["spill"] -= back
            dev["tray"]["census"] = have - 1.0 + back
        was = hive["census"].get(str(band))
        hive["census"][str(band)] = {"nid": nid, "col": 0, "deck": dev.get("deck", 1), "dev": dev["id"],
                                     "pos": [round(f_(v), 1) for v in self.body_at(dev, 0)[0]], "t": round(now, 1),
                                     "dim": bool((was or {}).get("dim"))}
        return new

    # ------------------------------------------------------------------------------------------------ what it learns
    def _finish(self, H, hive, dev, slot, nid, n, med, now):
        """The ledger entry.  A test's confidence is its dwell x its dial; one under a half is no reading (None: the hive takes
        the population's mean, F-10).  c, the entry's own, is the mean of the four the dials steer."""
        p, pr = self.place(dev, slot, nid), self._proc(dev)
        p["done"] = True
        led = hive.get("ledger")
        if not isinstance(led, dict):
            return
        old = led.get(nid) if isinstance(led.get(nid), dict) else None
        known = p["tru"] is not None or n is not None
        if p["tru"] is None:
            p["tru"] = {k: round(v, 4) for k, v in truths(n, H.s.npcs.index.get(nid), nid).items()}
        tru, grip = p["tru"], self._dials(dev)["grip"]
        e = self._write(H, hive, nid, n, med, p, tru, grip, old, now, known)
        if not known:
            # (nobody of the hive has opened her record: the background's queue does, and the entry is made good - see _known)
            job = {k: list(v) if isinstance(v, list) else v for k, v in p.items()}
            BG.io(H, hive, ("carousel", nid), self._known, H, hive, nid, job, grip, old, now, e, writes=0, prio=2)
        led[nid]["fin"] = True                                  # (read on this visit: the row's exit lets her go to a gate)
        if n is None:
            if p["dw"][BAND] > 0:
                self._band(H, hive, dev, nid, None, H.s.npcs.index.get(nid), now)
        if old is None:                                         # (a new subject: what the hive learns from her of everyone)
            if p["dw"][LANCET] > 0:
                ECO.put(hive, "towndust", NEWCOMER["towndust"], dev)
            if p["q"][BELL] > 0:
                ECO.learn(hive, "reflex", NEWCOMER["reflex"] * clamp(p["q"][BELL]))
            bt = "%d%d" % (int(tru["build"] * 5.0), int(tru["stamina"] * 3.0))
            if p["dw"][PANE] > 0 and bt not in pr["bt"]:
                ECO.learn(hive, "anatomy", NEWCOMER["anatomy"] * clamp(p["dw"][PANE]))
            pr["bt"] = (pr["bt"] + [bt])[-20:]
        gate = self.gate(H, hive, nid)
        day = int(now // DAY)
        if pr["day"] != day:
            pr["day"], pr["today"] = day, {}
        pr["today"][gate] = pr["today"].get(gate, 0) + 1
        H.devices.log(dev, "graded", name=_first(H.name_of(nid)), gate=GATE_LABEL[gate])

    def _write(self, H, hive, nid, n, med, p, tru, grip, old, now, known=True, hyg=None):
        """Her entry from the dwells of `p` and what she truly is, put in the ledger over `old` if it is worth more.  known
        False: her truths are only a guess, and count as no reading.  -> the entry now in force."""
        led = hive["ledger"]
        t = f_(old.get("t")) if old else 0.0
        stale = t <= 0 or now - t >= self._life(hive)
        grip = p["dw"][HORN] * grip
        cf = {"build": p["q"][WEIGHT], "stamina": 0.5 * (p["q"][HORN] + grip), "voice": p["q"][HORN], "nerve": p["q"][BELL],
              "mind": p["dw"][PANE], "blood": p["q"][LANCET]}
        if not known:
            cf = {k: v if k == "blood" else min(v, GUESS_CF) for k, v in cf.items()}
            grip = min(grip, GUESS_CF)
        shown = {key: p["rd"][i] / p["dw"][i] for key, i in PRESSED.items() if p["dw"][i] > 0}
        g = {}
        for key in KS.GRADES:
            v = f_(tru.get(key), 0.5) * shown.get(key, 1.0) + (1.0 - clamp(cf[key])) * 0.3 * (_hash01(nid, key, int(now // DAY)) - 0.5)
            g[key] = round(clamp(v), 3) if cf[key] >= 0.5 else None
        c = round(clamp((cf["blood"] + cf["voice"] + grip + cf["nerve"]) / 4.0), 3)
        e = {"bt": ("O", "A", "B", "AB")[int(_hash01(nid, "bt") * 3.999)] if cf["blood"] > 0 else None, "marrow": None, "hyg": None,
             "g": dict(g, c=c), "cf": {k: round(clamp(v), 3) for k, v in cf.items()}, "t": round(max(0.1, now), 1),
             "sus": bool((old or {}).get("sus"))}
        for key in READS:
            e[key] = round(f_(med.get(key), KS.MED_DEFAULTS[key]), 3) if cf["blood"] >= 0.5 else None
        if cf["blood"] >= 0.5:
            e["marrow"] = round(clamp((f_(med.get("bone"), 1.0) - 0.6) / 0.4), 3)
            e["hyg"] = round(f_(getattr(getattr(n, "body", None), "hygiene", hyg), 0.8), 3)
        og = (old or {}).get("g")
        og = og if isinstance(og, dict) else {}
        if t > 0 and f_(og.get("c")) >= 0.5 and c >= 0.5 and n is not None:      # (the last sure entry, however old: not a clouded one)
            off = [k for k in PRESSED if og.get(k) is not None and g[k] is not None and g[k] < og[k] - 0.15]
            if len(off) >= 2:                                   # (a second reading that disagrees: she held back - 5.11)
                from . import cantor
                cantor.note(hive, nid, "falter", now=now)
                e["sus"] = True
        if old is not None and not stale and c < 0.5 <= f_(og.get("c")):
            led[nid] = old                                      # (a poor reading never replaces a good fresh one)
            return old
        led[nid] = e
        grade = dict({k: (g[k] if g[k] is not None else 0.5) for k in KS.GRADES}, t=e["t"], sus=e["sus"])
        med["grade"] = grade
        sm = H.s.npcs.index.get(nid)
        if n is not None and isinstance(sm, dict) and isinstance(sm.get("med"), dict):
            sm["med"]["grade"] = dict(grade)
        return e

    def _known(self, H, hive, nid, p, grip, old, now, e):
        """Her record opened by the background's I/O queue: the entry made of a guess is made of her (one load a grading)."""
        led, sm, n = hive.get("ledger"), H.s.npcs.index.get(nid), H.s.npcs.active.get(nid)
        if not isinstance(led, dict) or led.get(nid) is not e or not isinstance(sm, dict):
            return 0, 0                                         # (read again since, or gone)
        rec = None if n is not None else H.s.npcs.load_record(nid)
        if n is None and not isinstance(rec, dict):
            return 1, 0
        who = n if n is not None else herself(rec)
        med = n.d.setdefault("med", {}) if n is not None else sm_med(sm)
        fin, t = e.get("fin"), e.get("t")
        new = self._write(H, hive, nid, None, med, p, truths(who, None, nid), grip, old, now, True, hyg=f_(who.body.hygiene, 0.8))
        if n is not None and isinstance(sm.get("med"), dict) and med.get("grade"):
            sm["med"]["grade"] = dict(med["grade"])
        if e is not old and not f_(t):                          # (clouded while it waited: it stays so)
            new["t"] = 0
        if fin:
            new["fin"] = True
        return (0 if n is not None else 1), 0

    @staticmethod
    def _life(hive):
        """How long an entry is good for (clock s): shorter in an archive hive."""
        return STALE_S[1 if hive.get("doctrine") == "archive" else 0]

    def bound(self, H, hive, nid):
        """The kind she is bound for: the Cantor's own order for her, else the hall her best reading speaks for; (kind, sure)."""
        for lst in (hive.get("orders"), hive.get("moves")):
            for o in lst or ():
                if isinstance(o, dict) and o.get("id") == nid:
                    dv = (hive.get("devices") or {}).get(o.get("to") or o.get("dev")) or {}
                    if dv.get("kind") and dv["kind"] != self.kind:
                        return dv["kind"], True
        g = ((hive.get("ledger") or {}).get(nid) or {}).get("g") or {}
        best = sorted([(f_(g[k]), k) for k in KS.GRADES if g.get(k) is not None], reverse=True)
        have = self._built(hive) if best else ()
        for v, k in best:
            for kd in WAYS[k]:
                if kd in have:
                    return kd, False
        return "shelfward", False

    def _built(self, hive):
        """The kinds this hive has (asked for six women at every pass of the board: gone through once a building)."""
        devs = hive.get("devices") or {}
        got = self._have
        if got[0] is not devs or got[1] != len(devs):
            got = self._have = (devs, len(devs), frozenset(d.get("kind") for d in devs.values()))
        return got[2]

    def gate(self, H, hive, nid):
        return gate_of(self.bound(H, hive, nid)[0])

    def eco_units(self, hive, dev, res, occ_list):
        """Grading is an event (_finish makes its things); only the shaft's torque is drawn, by every plate that turns."""
        pr = dev.get("proc") or {}
        if res != "torque" or not pr.get("run") or pr.get("why") != "ok":
            return 0.0
        return float(sum(1 for o in occ_list if not o.get("failing")))

    # ------------------------------------------------------------------------------------------------ the hive's turn
    def work(self, H, hive, dev, dtc, now):
        self.advance(H, hive, dev, now, dtc)
        tray = dev.setdefault("tray", {})
        have = f_(tray.get("census"))
        if ECO.running(dev):
            want = have + MAG_GH * dtc / GH
            tray["census"] = max(have, min(MAG, want))
            self._rt(dev)["spill"] = max(0.0, want - max(have, MAG))
        self._shows(dev)
        from .dev_cradle import shown
        return shown(dev, ROW["st"])

    def turn(self, H, hive, dev, by=None, push=True):
        """A Keeper's weight on the capstan bar."""
        if not hive_hand(H, hive, by) or not ECO.running(dev) or f_(ECO.level(hive, "torque", dev), 0.5) >= TORQUE_MIN \
                or not any(dev.get("occ") or ()):
            return False
        now = H.now()
        pr = self._proc(dev)
        self.advance(H, hive, dev, now)
        if now - f_(pr.get("hand_t"), -1e18) > HAND_S:
            H.devices.log(dev, "handturn")
        pr["hand_t"], pr["hand"] = round(now, 1), True
        return True

    def restart(self, H, hive, dev, by=None, push=True):
        """The ratchet freed, the cuffs closed again by its lever, the wheel let go."""
        if not hive_hand(H, hive, by) or dev.get("broken") or dev.get("jam"):
            return False
        pr, st = self._proc(dev), dev["st"]
        if not (pr.get("halt") or st.get("lock") or not ECO.running(dev)):
            return False
        self.advance(H, hive, dev, H.now())
        pr.update(halt=False, halt_ph=None, lock_t=None)
        st["lock"] = 0
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                self.place(dev, i)["cuff"] = True
        self._shows(dev)
        ECO.resume(dev, by, hive=hive)
        if push:
            H.devices.touch(dev, now=True)
        return True

    def unjam(self, H, hive, dev, by=None, push=True):
        if not hive_hand(H, hive, by) or dev.get("broken") or not dev.get("jam"):
            return False
        ECO.resume(dev, by, hive=hive)
        dev["st"]["jam"] = 0
        if push:
            H.devices.touch(dev, now=True)
        return True

    def retune(self, H, hive, dev, by):
        """The Wright's round: the dials back, the clapper's wrap cut away."""
        if not hive_hand(H, hive, by):
            return False
        did = bool(P.retune(H, hive, dev, by))
        if dev["st"].get("mute"):
            dev["st"]["mute"] = 0
            did = True
        return did

    def service(self, H, hive, dev, by=None, push=True):
        if not hive_hand(H, hive, by):
            return False
        self.retune(H, hive, dev, by)
        dev["p_low"] = False
        dev["svc_t"] = round(H.now(), 1)
        if push:
            H.devices.touch(dev, now=True)
        return True

    def collect(self, H, hive, dev, by=None, push=True):
        """Spare bands carried to the Tally (none built: back into the bander's growing cup)."""
        tray = dev.setdefault("tray", {})
        if not hive_hand(H, hive, by) or f_(tray.get("census")) < SPARES:
            return False
        tray["census"] = f_(tray["census"]) - SPARES
        for d in (hive.get("devices") or {}).values():
            if d.get("kind") == "tally" and not d.get("broken"):
                t = d.setdefault("tray", {})
                t["census"] = min(48.0, f_(t.get("census")) + SPARES)
                break
        return True

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        self.advance(H, hive, dev, H.now())
        self._proc(dev)
        if slot < len(dev["proc"]["s"]):
            dev["proc"]["s"][slot] = _rec()
        e = (hive.get("ledger") or {}).get(nid)
        if isinstance(e, dict):
            e.pop("fin", None)
        self.advance(H, hive, dev, H.now())

    # ------------------------------------------------------------------------------------------------ her mind
    def scores(self, c, d, cm, now):
        near = cm.get("rail") or [f for f in c["fel"] if f[1] <= 3.0]
        return {"falter": 0.7 * d["resist"] + 0.3 * c["will"] + 0.2 * c["courage"],
                # (a hand over the rail: the kind and the talkative, and it steadies whoever is not past hearing)
                "whisper": 0.5 + 0.35 * c["outgoing"] + 0.35 * c["kind"] + 0.3 * c["ties"][1] - 0.25 * c["F"] - 0.2 * c["shy"] if near else -1.0,
                # (nobody has to be near for it: the wheel itself is asked to be reasonable)
                "plead": max(d["plead"], 0.15 + 0.4 * (1.0 - c["courage"]) + 0.25 * c["F"] + 0.2 * c["shy"] - 0.3 * c["Ag"]),
                "watch": d["watch"] + 0.1 * c["curious"]}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        D, s = getattr(H, "devices", None), ah.get("st")
        hive, dev = D.get(ah.get("dev")) if D is not None and hasattr(D, "get") else (None, None)
        w = (hive or {}).get("name")
        occ, i = (dev or {}).get("occ") or (), int(f_(ah.get("slot")))
        cm["rail"] = sum(1 for j in (i - 1, i + 1) if occ and occ[j % len(occ)] and occ[j % len(occ)] != n.id)
        if cm["rail"]:                  # (a hand over the rail: she can reach whoever stands beside her, and holds on)
            n.mind.approach("trust", 0.3, 0.01, None, "a stranger's hand over the rail, holding mine", w, now)
        if s == BELL and not ah.get("still"):
            n.mind.approach("anxiety", 0.45, 0.03, None, "something hangs behind my head and I can hear it breathe", w, now)
        elif s == BAND:
            n.mind.approach("anger", 0.3, 0.02, None, "a bracelet I can take off and am not allowed to", w, now)
        if c["held_d"] < 0.5 * GH:
            n.mind.approach("curiosity", 0.25, 0.02, None, "six gates, and I do not know which is mine", w, now)

    def body_text(self, n, now):
        ah = n.d.get("ahold") or {}
        s = ah.get("st")
        if ah.get("ease") or ah.get("spare"):
            return "The plate carries you past one folded arm after another. None of them comes down to you."
        return ("The plate under your feet dips by a finger's breadth as it weighs you.",
                "Five fingertips sting a little; five threads of glass hold a drop each.",
                "The horn's rim is cold in front of your mouth, the bulb in your hand pushes back.",
                "Your shoulders have climbed up round your ears, waiting for the bell.",
                "Beside you, on a pane of light, a heart is beating. It is yours.",
                "A cool band lies round your sleeve, its little light turning on.")[s if isinstance(s, int) and 0 <= s < 6 else 0]

    # ------------------------------------------------------------------------------------------------ what the panel reads
    def snap(self, H, dev, slot, n, ah):
        return {"st": int(f_(ah.get("st")))}

    def exit_t(self, H, hive, dev, slot, n, sm):
        p = self.look(dev, slot)
        if p["done"]:
            return H.now()
        r, _ = self.pace(H, hive, dev)
        return H.now() + self._left(dev, p) / r * GH if r > 0 else None

    def _left(self, dev, p):
        return max(0.0, 6.0 - (self.phase(dev) - p["p0"]))

    def exposure(self, H, hive, dev, slot, n, sm):
        """What the stations still ahead of her will ask, up to her exit: a formula of the same phase the wheel turns."""
        p = self.look(dev, slot)
        out = {"lancet": 0.0, "spo2": 0.0, "grip": 0.0, "fear": 0.0}
        r, _ = self.pace(H, hive, dev)
        nid = p["id"]
        if p["done"] or r <= 0 or nid and self._spared(H, p, nid, n, sm):       # (spared: nothing is asked of her)
            return out
        a = self.phase(dev)
        stop = min(p["p0"] + 6.0, a + r * P.horizon_s(H, hive, dev, slot, self, n, sm) / GH)
        pr = dev.get("proc") or {}
        if pr.get("halt"):
            stop = min(stop, f_(pr.get("halt_ph")))
        x = self._dials(dev)
        bell = 0.0 if (dev.get("st") or {}).get("mute") else x["bell"]
        while a < stop - 1e-9:
            e = min(stop, math.floor(a + 1e-9) + 1.0)
            i, d = (slot + int(math.floor(a + 1e-9))) % 6, e - a
            if i == LANCET:
                out["lancet"] += d * x["lancet"]
            elif i == HORN:
                out["spo2"] += d * SPO2_DROP * x["horn"]
                out["grip"] += d * x["grip"]
            elif i == BELL:
                out["fear"] += d * 0.2 * bell
            a = e
        return out

    def keep_ends(self, H, hive, dev):
        """Before the wheel is slowed or stopped: everyone's end brought down to the finish she had."""
        r, _ = self.pace(H, hive, dev)
        if r <= 0:
            return
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                t = H.now() + self._left(dev, self.look(dev, i)) / r * GH
                lower_end(H, nid, math.floor(t * 10.0) / 10.0)

    def emergency(self, H, hive, dev, slot):
        self.keep_ends(H, hive, dev)
        dev["st"]["lock"] = 1
        self._proc(dev)["lock_t"] = round(H.now(), 2)
        self.place(dev, slot)["cuff"] = False
        self._shows(dev)

    def lamp(self, H, hive, dev):
        why = self.pace(H, hive, dev)[1]
        if why in ("jam", "stopped", "dark"):
            return None
        return {"lock": "locked", "halt": "halted", "hand": "hand", "idle": "idlewheel", "faint": "halted"}.get(
            why, "turning" if any(dev.get("occ") or ()) else None)

    def _rest(self, H, dev):
        """0..1: how far a locked wheel has swung to rest."""
        t = (dev.get("proc") or {}).get("lock_t")
        return 0.0 if not (dev.get("st") or {}).get("lock") else clamp((H.now() - f_(t)) / SWING_S)

    def _entry(self, hive, nid, now):
        """(her ledger entry or None, its age in clock s or None, stale?)"""
        e = (hive.get("ledger") or {}).get(nid)
        if not isinstance(e, dict):
            return None, None, True
        t = f_(e.get("t"))
        age = now - t if t > 0 else None
        return e, age, age is None or age >= self._life(hive)

    def vals(self, H, hive, dev, slot, n, sm):
        return Vals(self, H, hive, dev, slot, n, sm)

    @staticmethod
    def _vial(hive, nid, med):
        """What her vial in the Tally shows: none, lit, dark (by the number on her band)."""
        if not nid:
            return ""
        band = med.get("band") if isinstance(med, dict) else None
        r = (hive.get("census") or {}).get(str(band)) if band is not None else None
        return "no band" if not isinstance(r, dict) or r.get("nid") != nid else "dark" if r.get("dim") else "lit"

    # ------------------------------------------------------------------------------------------------ the verbs
    def do_halt(self, H, hive, dev, slot, arg, by, conn):
        pr = self._proc(dev)
        self.keep_ends(H, hive, dev)
        ph = self._ph_now(H, hive, dev)
        pr["halt"], pr["halt_ph"] = True, float(math.ceil(ph - 1e-6)) if any(dev.get("occ") or ()) else pr["ph"]
        H.devices.log(dev, "halt", station=STATIONS[int(pr["halt_ph"]) % 6])

    def _ph_now(self, H, hive, dev):
        """Where the wheel is at this very moment (it is moved once a second): never less than its last step."""
        pr = dev.get("proc") or {}
        if pr.get("pt") is None or not pr.get("run"):
            return f_(pr.get("ph"))
        return f_(pr.get("ph")) + self.pace(H, hive, dev)[0] * max(0.0, min(2.0, H.now() - f_(pr["pt"]))) / GH

    def do_mute(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["mute"] = 1

    def do_lock(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev)
        dev["st"]["lock"] = 1
        self._proc(dev)["lock_t"] = round(H.now(), 2)

    def do_cuffs(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot)["cuff"] = False
        self._shows(dev)

    def do_cloud(self, H, hive, dev, slot, arg, by, conn):
        nid = dev["occ"][slot]
        e = (hive.get("ledger") or {}).get(nid)
        if not isinstance(e, dict):
            return "She has no entry yet."
        e["t"] = 0
        H.devices.log(dev, "stale")

    def do_jam(self, H, hive, dev, slot, arg, by, conn):
        pos = [dev["a"][0] + 0.5, dev["a"][1] + 0.6, dev["a"][2] + 0.5]
        fx(H, {"t": "fx", "kind": "hollow_jam", "pos": pos, "dev": dev["id"]}, pos)

    def do_band(self, H, hive, dev, slot, arg, by, conn):
        pr = self._proc(dev)
        pr["loot"] = [t for t in pr["loot"] if H.now() - t < DAY][-LOOT_DAY:] + [round(H.now(), 1)]


    # ------------------------------------------------------------------------------------------------ the board's pictures
    def _station_key(self, c):
        s = c.v["station"]
        return "none" if s is None else "done" if c.v["done"] else "s%d" % s

    def _doing(self, c):
        s = c.v["station"]
        if s is None:
            return "The plate is empty; its cuffs hang open."
        if c.v["done"]:
            return "Six questions asked. The wheel is only waiting for a hand to lead her off."
        if c.v["eased"]:
            return SPARED
        if s == BELL and num(c.v["st.mute"]):
            return "The clapper is bound. The wheel waits for a fright that does not come."
        return DOING[s]

    @staticmethod
    def _her(c):
        """(her entry, its age, stale?): worked out once a pass, as everything of VALUES."""
        return c.fnv()["entry"]

    def _bar(self, k):
        return lambda c: c.fnv()["card"][k][0] if c.nid else None

    def _tail(self, k):
        return lambda c: c.fnv()["card"][k][1] if c.nid else None

    def _verdict(self, c):
        if not c.nid:
            return None
        kd, sure = c.fnv()["bound"]
        lab = (KS.SPECS.get(kd) or {}).get("name", kd)
        g = gate_of(kd)
        return "%s for the %s gate (%s)" % ("Bound" if sure else "As it reads now, she is meant", GATE_LABEL[g], lab)

    def _led(self, key, fmt):
        def src(c):
            e, _, stale = self._her(c)
            if e is None or e.get(key) is None:
                return "a guess" if c.nid else None
            return fmt(e[key]) + ("  (stale: a guess)" if stale else "")
        return src

    def _read_t(self, c):
        e, age, stale = self._her(c)
        if not c.nid:
            return None
        if e is None:
            return "never"
        if age is None:
            return "clouded: it reads as long ago"
        d = age / DAY
        return "today" if d < 1 else "%d day%s ago%s" % (int(d), "" if int(d) == 1 else "s", ", stale" if stale else "")

    def _home(self, c):
        if not c.nid:
            return None
        t = (getattr(c.H.s, "town_by_id", None) or {}).get(c.sm.get("town"))
        return t.get("name") if isinstance(t, dict) else "it does not know"

    def _kin(self, i):
        def src(c):
            if not c.nid:
                return None
            out = c.fnv()["kin"]
            return out[i] if i < len(out) else ("none that it knows of" if i == 0 else None)
        return src

    def _note(self, c):
        from . import cantor
        return cantor.verdict(c.hive, c.nid, c.now) if c.nid else None

    def _ring(self, c):
        """Six cells, one a station: 0 nobody, 1 a woman there, and the wheel's angle as it stands."""
        k, occ = int(num(c.v["st.k"])), c.dev.get("occ") or ()
        cells = [0] * 6
        for i, o in enumerate(occ):
            if o:
                cells[(i + k) % 6] = 1
        return {"cells": cells, "angle": k * math.pi / 3.0}

    def _chain(self, c):
        run = 1.0 if c.v["pace"] > 0 else 0.0
        tq = clamp(num(c.v["line.torque"], 0.5))
        return {"e": {"climb": tq, "turn": tq * run, "feed": clamp(num(c.v["hive.power"], 1.0)), "read": run * 0.6, "vial": run * 0.3},
                "n": {"shaft": 1 if tq < TORQUE_MIN else 0, "wheel": 2 if num(c.v["st.jam"]) else 0}}

    def _today(self, g):
        def src(c):
            pr = c.dev.get("proc") or {}
            return int((pr.get("today") or {}).get(g, 0)) if pr.get("day") == int(c.now // DAY) else 0
        return src

    def _turns(self, c):
        """The wheel's swings as they come: how far into this dwell she stands."""
        return self.phase(c.dev) % 1.0

    @staticmethod
    def _loot_why(c):
        if num(c.v["tray.census"]) < 1:
            return "The magazine is empty."
        pr = c.dev.get("proc") or {}
        return "It counts them: no more today." if sum(1 for t in pr.get("loot") or () if c.now - t < DAY) >= LOOT_DAY else None

    def _ledger_why(self, c):
        e, _, stale = self._her(c)
        return "She has no entry yet." if e is None else "Her entry is already old." if stale else None


def num(v, d=0.0):
    return f_(v, d)


def _controls(k):
    """The table (CONTROLS 4.1.1): the readings come from the kind's own methods, so it is built on one instance of it."""
    pct = lambda v: "%d in 100" % round(100.0 * f_(v))
    grades = (("build", "Build"), ("stamina", "Stamina"), ("voice", "Voice"), ("nerve", "Nerve"), ("mind", "Mind"))
    return P.Controls(
        head=[W.gauge("pace", "Wheel", src="fn:pace", lo=0, hi=12, unit="swings/h", dec=1, marks=[(4, "hand-turned", 1)], bands=[(0, 4, 1)],
                      tip="Six swings are one grading. Under the mark the Stair gives too little and a Keeper turns it by hand.")],
        tabs={
            "held": [
                W.lamp("station", "Station", {"none": ("Nobody", 1), "s0": ("Plate", 0), "s1": ("Lancets", 0), "s2": ("Horn and grip", 0),
                                              "s3": ("Bell", 1), "s4": ("Pane", 0), "s5": ("Bander", 0), "done": ("Graded", 0)},
                       src=k._station_key, scope="slot"),
                W.note("doing", "What it does", src=k._doing, scope="slot"),
                W.meter("way", "Her way round", src="fn:prog", lo=0, hi=1, dec=2, scope="slot",
                        marks=[(i / 6.0, STATIONS[i], 0) for i in range(1, 6)]),
                W.section("cards", "Grade card", [
                    W.bars("card", "Grades", items=[(g, lab, k._bar(g)) for g, lab in grades], scope="slot",
                           tip="Where a reading is too unsure the hive takes the middle of all women."),
                    W.bars("conf", "How sure it is", items=[(g, lab, k._tail(g)) for g, lab in grades], scope="slot"),
                    W.note("verdict", "Verdict", src=k._verdict, scope="slot")]),
                W.readout("ledger", "Ledger entry", rows=[
                    ("bt", "Blood type", k._led("bt", str)), ("hb", "Haemoglobin short by", k._led("hb", pct)), ("plt", "Platelets short by", k._led("plt", pct)),
                    ("titre", "Titre", k._led("titre", pct)), ("marrow", "Marrow", k._led("marrow", pct)), ("hyg", "Cleanliness", k._led("hyg", pct)),
                    ("tone", "Muscle tone", k._led("tone", pct)), ("hush", "Hush", k._led("hush", pct)), ("t", "Read", k._read_t)], scope="slot"),
                W.readout("read", "Read her", rows=[("home", "Home", k._home)] + [("kin%d" % i, "Kin held here" if i == 0 else "and", k._kin(i)) for i in range(3)]
                          + [("note", "The hive's note", k._note)], scope="slot"),
                W.seq("out")],
            "machine": [
                W.ring("ring", "Stations", n=6, labels=[w.capitalize() for w in STATION_WORD], src=k._ring,
                       tip="Each plate stops at each. The arms never touch anyone but at the fingertips and the sleeve."),
                W.spark("swing", "The dwell, and the swing", src=k._turns, n=60, every=1.0),
                W.meter("torque", "Line shaft", src="line.torque", lo=0, hi=1, marks=[(TORQUE_MIN, "a Keeper must turn it", 1)],
                        tip="The Endless Stair's climbers turn this shaft."),
                W.meter("rhythm", "The Lung's rhythm", src="line.rhythm", lo=0, hi=1),
                W.flow("chain", "What turns it, and what it turns", src=k._chain,
                       nodes=[{"id": i, "label": l, "x": x, "y": y, "kind": "bone"} for i, l, x, y in
                              (("stair", "Stair", 0, .3), ("shaft", "Shaft", .3, .3), ("wheel", "Wheel", .6, .5), ("ledger", "Ledger", .95, .2),
                               ("bank", "Deck bank", 0, .8), ("tally", "Tally", .95, .8))],
                       edges=[{"id": "climb", "a": "stair", "b": "shaft", "res": "torque"}, {"id": "turn", "a": "shaft", "b": "wheel", "res": "torque"},
                              {"id": "feed", "a": "bank", "b": "wheel", "res": "power"}, {"id": "read", "a": "wheel", "b": "ledger", "res": "nerve"},
                              {"id": "vial", "a": "wheel", "b": "tally", "res": "nerve"}]),
                W.readout("bander", "Bander", rows=[("n", "Bands in the magazine", "fn:bands"), ("grow", "It grows another", lambda c: "full" if num(c.v["tray.census"]) >= MAG
                                                    else "in %d min" % math.ceil((1.0 - num(c.v["tray.census"]) % 1.0) / MAG_GH * 60.0))]),
                W.strip("bands", "Magazine", n=12, src=lambda c: [clamp(num(c.v["tray.census"]) - i) for i in range(12)]),
                W.dial("lancet"), W.dial("horn"), W.dial("grip"), W.dial("bell")],
            "hive": [
                W.readout("gates", "Out-gates, today", rows=[(g, GATE_LABEL[g].capitalize(), k._today(g)) for g in GATES]),
                W.meter("reflex", "What it teaches: reflex", src="study.reflex", lo=0, hi=1,
                        tip="Every new subject the bell startles teaches the Reapers how people flinch."),
                W.meter("anatomy", "What it teaches: anatomy", src="study.anatomy", lo=0, hi=1,
                        tip="A build the hive has not lately seen, read by lantern, teaches the arbours to mend.")]},
        dials=[Dial("lancet", "Lancets", unit="drops", hive=5, lim=1, step=1, dir=-1, tip="Fewer drops: her blood is read less surely."),
               Dial("horn", "Breath horn", unit="x", hive=1.0, lim=0.4, step=0.1, dir=-1, tip="A shorter breath: voice and stamina are read less surely."),
               Dial("grip", "Grip bulb", unit="x", hive=1.0, lim=0.4, step=0.1, dir=-1, tip="A softer bulb: stamina is read less surely."),
               Dial("bell", "Startle bell", unit="x", hive=1.0, lim=0.2, step=0.1, dir=-1, tip="Quieter: under a half, her nerve is only guessed.")],
        verbs=[
            Verb("halt", "care", label="Halt the wheel", tip="It stops at the next station. A Keeper sets it going again.",
                 when=lambda c: "The wheel is still." if c.v["halt"] or num(c.v["st.lock"]) or num(c.v["st.jam"]) else None),
            Verb("mute", "care", label="Mute the startle bell", tip="No fright, and no reading of her nerve, until a Wright finds the wrap.",
                 when=lambda c: "The bell is muted." if num(c.v["st.mute"]) else None),
            Verb("cloud", "sabotage", on="slot", label="Cloud her ledger entry", hold=1.0, effect="(step)", alarm=Alarm(found=0.05), when=k._ledger_why),
            Verb("jam", "sabotage", label="Jam the ratchet", trap=True, hold=2.0, effect="jam",
                 alarm=Alarm(now=0.10, found=0.05, noise=("bang", 0.8)),
                 when=lambda c: "Someone stands on the wheel: it must be empty." if any(c.dev.get("occ") or ()) else
                 ("It is wedged already." if num(c.v["st.jam"]) else None)),
            Verb("lock", "release", label="Lock the ratchet", when=lambda c: "The ratchet is locked." if num(c.v["st.lock"]) else None),
            Verb("cuffs", "release", on="slot", label="Open her cuffs", when=lambda c: "Lock the ratchet first." if c.v["rest"] < 1.0 else
                 (None if c.v["cuff"] else "Her cuffs are open.")),
            Verb("free", "release", on="slot", label="Lower her plate", fx="free", when=lambda c: "Open her cuffs first." if c.v["cuff"] else None),
            Verb("band", "loot", label="Take a spare band", gives=("hive_band", 1), when=Carousel._loot_why)],
        seqs=[Seq("out", "release", on="slot", label="Let her down", steps=[
            Step("lock", done=lambda v: num(v["st.lock"]) > 0),
            Step(None, done=lambda v: v["rest"] >= 1.0, run=lambda v: num(v["st.lock"]) > 0 and v["rest"] < 1.0, prog=lambda v: v["rest"], label="Swinging to rest"),
            Step("cuffs", done=lambda v: not v["cuff"], ready=lambda v: v["rest"] >= 1.0, why="Lock the ratchet first."),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["cuff"], why="Open her cuffs first.")])],
        override="Trip her cuffs", overload=True, hive_verbs=("restart", "unjam", "turn"),
        slotmap={"layout": "ring6", "fields": [("stn", "Station", "", "fn:stn"), ("gate", "Gate", "", "fn:gate"), ("vial", "Vial", "", "fn:vial")]},
        toll={"halted": lambda c: 1 if (c.dev.get("proc") or {}).get("halt") else 0, "locked": "st.lock", "muted": "st.mute"},
        states={"turning": ("Turning", 0), "hand": ("Hand-turned", 1), "halted": ("Halted", 1), "locked": ("Ratchet locked", 1), "idlewheel": ("Waiting for a Keeper", 1)},
        cos=[Cos("pane", "color", "Lantern-pane colour", "#7fe0d0"), Cos("arms", "range", "Arm glow", 0.6, lo=0, hi=1, step=0.05)],
        presets={"Hive": {"pane": "#7fe0d0", "arms": 0.6}, "Cold glass": {"pane": "#a8c8ff", "arms": 0.35}, "Ember": {"pane": "#ffb070", "arms": 0.5}},
        logs={"graded": "{name} graded: bound for the {gate} gate", "startle": "The bell behind {name}: she settled in {s} s",
              "stale": "A ledger entry clouded", "handturn": "Torque low: a Keeper turns the wheel", "halt": "The wheel halted at {station}"},
        exposure=("lancet", "spo2", "grip", "fear"), procedure=("pr.run",))


Carousel.controls = _controls(Carousel())
register(Carousel)
