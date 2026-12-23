"""The Ways: the living server of the factory's transport (docs/factory design: transport.md 3.2-3.7 and 10).

A way (plan["ways"], laid by hive2/ways.py) is a rail, a chain, a belt or a rope with places ("slots") at an even pitch.
Three things are true of every one, and everything here follows from them:

* Its motion is one number, the metres S it has travelled: slot k is at (k * pitch + S) mod len.  S is a closed form of the
  time since the last change of speed (metres()), so a long absence, a save or a skipped night cost one evaluation.  The
  speed it runs up to is k * (0.35 + 0.9 torque) * (0.9 + 0.1 rhythm) m a clock second while the shaft turns (torque >=
  0.3) and nothing holds it: "slow" x 0.4; "halt" (somebody's hand), "jam" and "cut" stand.
* What hangs on it is the hive's own store: a slot belongs to a resource by a fixed rule (ways_path.slot) and shows as many
  vessels as the stock of it fills.  Taking one takes it from the stock.  A machine's product rides on a named slot from
  the machine's station to the gullet (a "ride"): goods in transit, counted by logistics.pipeline, nobody's to draw.
* It wears by the metres it runs under load, and a worn one may jam, at a real station or bend.  It then stands until a
  Wright has been there.  Meanwhile the trays along it fill, spill, and the Cantor's need `ways` rises.

The state is hive["ways"] = {"w": {id: rec}, "ride": [...], "gone": [...], "sent": [...], "seq"} - saved with the hive, made
sane once a run.  rec: S, v0, v1, t0, tau (the motion since t0), st, why, by, wear, t (lived to), and: at (where it jammed,
metres), ts (since when it stands or is slowed), gt (since when it is dry enough for grease, or was last tried), day (the last
game day whose chance of a jam is over: drawn, or stood through), lv (what finding a player's hand raises), mis (until when
its points are set wrong), mby and mlv (whose hand set them so, what finding that raises), held ([st, why, by]: what the hive
wanted of it before a player's hand stopped it), lift {deck: when the hoist's last crate went up}.
A ride: {"id", "w", "k", "S0", "S1", "d", "fl", "res", "n", "dev"} booked, and from the moment S reaches S0 aboard, with "goods"
(a logistics bundle; until then a machine's lie in its tray, a crate for the hoist holds them at the foot of the chain:
_aboard); at S1 they are set down: "d" 1..3 a deck's gullet, 0 home (a hoist's crate, a parcel).  "fl": the deck in whose
gullet they end if the way is cut or taken away under them.

Chance is the hive's own: whether and when a way jams on a game day is drawn from its seed, the way and the day, so a day
lived in one step and a day lived in a thousand have the same jam at the same moment (_run goes from event to event).

A v1 hive is never touched and never written to.  A hive whose plan is not here yet, or has no ways, keeps today's paths.
No door raises: a fault is reported and the neutral answer given.
"""
import functools
import importlib
import importlib.util
import json
import math
import re
import zlib

from ..core import errors
from ..items import items as I
from . import economy as ECO
from . import kindspec as K

GAME_HOUR = K.GAME_HOUR
GAME_DAY = K.GAME_DAY
KINDS = ("rack", "hoist", "bridge", "stack", "belt", "post", "rope", "auger", "lane")
STATES = ("run", "slow", "halt", "jam", "cut")
RUN = 0.3                       # torque the ways run at (logistics.BELT_RUN: one shaft drives both)
SLOW = 0.4                      # a slowed way's share of its speed
TAU_UP, TAU_DOWN, TAU_JAM = 2.5, 1.2, 0.25     # clock s to gain speed, to lose it, to jerk to a stand
RETARGET = 0.03                 # m/s: a smaller change of the speed it should run at is let pass
REBASE = 600.0                  # clock s after which the motion is written down afresh (rounding never adds up)
V_REF = 0.854                   # m/s at k 1, torque 0.6, rhythm 0.6: the speed the wear is reckoned at
WEAR_DAYS = 6.0                 # game days at V_REF, half loaded, that wear a way through (0 -> 1)
WEAR_JAM = 0.6                  # from here on it may jam ...
JAM_P = 0.7                     # ... at wear 1 with this chance a game day (none at WEAR_JAM; at most one a day)
WEAR_MAX = 1.5
GREASE_AT = 0.45                # a Wright who passes greases a way worn this far ...
GREASE_UNSEEN = 0.7             # ... out of sight the hive's hand does at this
GREASE_RESIN = 0.2
UNSEEN_H = {"jam": 1.0, "halt": 1.5, "slow": 2.0, "cut": 6.0, "grease": 1.0}  # game hours until the unseen hand has done it
UNSEEN_R = 80.0                 # a place this far from the player, or on another deck, is out of sight (growth, chores)
RIDES_MAX = 64                  # rides a hive at most; the rest waits in the trays
RIDES_MSG = 18
LEAD_S = 2.5                    # clock s an arm needs: no slot nearer than that is booked
LOOK_AHEAD = 24                 # slots looked over for an empty one
HAND_WAIT = 1.0                 # game hours a Drone is waited for at a "hand" station; then the goods go by the floor
LIFT_S = 6.0                    # clock s between two crates on the hoist
CARE = ("haem", "serum", "medicine", "gel", "clotsilk")       # goods that go up in the capsules first
MSG_EVERY = 0.5                 # real s between two messages of a hive at least ...
RESYNC = 15.0                   # ... and at most, near the player
MSG_BYTES = 1480
MSG_R = 120.0                   # m beyond its extent a hive's ways are told of
COUNT_MIN, COUNT_MAX = 5, 99     # racks a woman has counted before she says so; past the last she begins again
HEAR_R = 14.0                   # m a woman hears and sees a way over her
SAY_H = 2.0                     # game hours between two words of one woman about the ways

# the vessels of a full rack (vessels.js draws just so many: that table and this one are one)
VESSELS = {"haem": 9, "ichor": 9, "serum": 9, "clotsilk": 9, "silk": 6, "plates": 6, "lumen": 12, "gems": 6, "geodes": 6,
           "salt": 9, "resin": 9, "gel": 9, "bloom": 9, "designs": 6, "tools": 6, "medicine": 6, "food": 6, "water": 9,
           "crowns": 6, "hoard": 6}
VESSELS_ANY = 9                 # ... of anything else
# what one vessel of a resource is in the hand and how much of the stock it holds (economy.LOOT's units); gems, geodes and
# the hoard by what they are
ITEM = {"haem": ("haem_flask", 1.0), "ichor": ("ichor_vial", 50.0), "gel": ("hollow_gel", 0.2), "serum": ("serum_vial", 1.0),
        "clotsilk": ("clot_silk", 1.0), "silk": ("neural_silk", 1.0), "plates": ("chitin_plate", 1.0),
        "lumen": ("lumen_cell", 1.0), "salt": ("salt", 1.0), "resin": ("hush_resin", 1.0), "bloom": ("bloom_flask", 1.0),
        "designs": ("design_slate", 1.0), "medicine": ("splint", 1.0),
        "tools": ("copper_hammer", 1.0), "food": ("bread", 1.0), "crowns": ("thrall_crown", 1.0)}
SOLIDS = ("plates", "silk", "gems", "geodes", "crowns", "salt", "resin", "designs", "clotsilk", "tools")
BOTTLED = ("haem", "ichor", "serum", "gel")
STACK_CAP, BOTTLE_CAP = 0.15, 0.20     # what one Ossuary Stack adds to the solids' caps; the Decanters to a fluid's
SORT_BAD = 0.6                  # the Sorting Crown's right hands without nerve (under 0.3)
HOARD_FULL = 120.0              # stacks of people's things that fill the racks kept for them
# what a player's hand on a way raises when the hive finds it, and the noise it makes at once
ACT = {"halt": (0.05, None), "slow": (0.03, None), "jam": (0.08, ("crash", 0.5)), "cut": (0.1, ("crash", 0.7)),
       "missort": (0.04, None)}
TAKE_LV, TIP_LV, TIP_NOISE = 0.03, 0.06, ("crash", 0.8)

# the castes' work at a way, as chores no machine hosts (chores.hive_jobs takes jobs(); chores.do calls do_job)
CHORES = {
    "unjam": {"job": "unjam", "caste": ("wright",), "when": None, "w": 1.4, "dur": 8.0, "anim": "work", "needs": {},
              "fn": "way_unjam", "unseen_h": None, "claim": "hive:way", "ttl": 60.0, "boost": None, "score": None},
    "grease": {"job": "grease", "caste": ("wright",), "when": None, "w": 0.5, "dur": 7.0, "anim": "work",
               "needs": {"resin": GREASE_RESIN}, "fn": "way_grease", "unseen_h": None, "claim": "hive:way", "ttl": 60.0,
               "boost": None, "score": None},
    "rack": {"job": "rack", "caste": ("drone",), "when": None, "w": 0.95, "dur": 4.0, "anim": "work", "needs": {},
             "fn": "way_rack", "unseen_h": None, "claim": "hive:way", "ttl": 45.0, "boost": None, "score": None},
}


# ====================================================================== small helpers
def _fin(v, d=0.0):
    if isinstance(v, bool):
        return d
    try:
        v = float(v)
    except (TypeError, ValueError, OverflowError):
        return d
    return v if math.isfinite(v) else d


def _clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def _door(default):
    """A door other packages call: it never raises; a fault is reported and the neutral answer given."""
    def deco(fn):
        @functools.wraps(fn)
        def run(*a, **kw):
            try:
                return fn(*a, **kw)
            except Exception:
                errors.report("the Hollow: the ways (%s)" % fn.__name__)
                return default() if callable(default) else default
        return run
    return deco


def _factory(hive):
    try:
        return isinstance(hive, dict) and int(hive.get("gen", 1) or 1) >= 2
    except (TypeError, ValueError):
        return False


def _LG():
    from . import logistics
    return logistics


# ====================================================================== the pure rules (as the browser has them)
# ways_path.py (the geometry package's) is the one rule of server, browser and generator.  Until that module is in the tree
# the port below stands in for it: the same rule, the same order of operations (tests/test_hollow_transit.py W1 holds
# whichever is used to its numbers).
M32 = 0xFFFFFFFF


def _mix32(i, k):
    h = (((int(i) + 1) * 0x9E3779B1) & M32) ^ (((int(k) + 1) * 0x85EBCA77) & M32)
    h ^= h >> 16
    h = (h * 0x85EBCA6B) & M32
    h ^= h >> 13
    h = (h * 0xC2B2AE35) & M32
    return h ^ (h >> 16)


def _slot(i, k, mix, q, N):
    """What hangs on slot k of way i, at a stock of q twentieths of its cap and N vessels to a full rack."""
    h = _mix32(i, k)
    out = {"gap": h % 9 == 0, "empties": False, "res": None, "u": (h >> 16) / 65536.0, "n": 0}
    tot = sum(int(w) for _, w in mix)
    if out["gap"]:
        return out
    if tot <= 0:
        out["empties"] = True
        return out
    r = ((h & 0xFFF) * tot) >> 12
    for res, w in mix:
        r -= int(w)
        if r < 0:
            out["res"] = res
            break
    out["empties"] = (h >> 8) % 7 == 0
    if not out["empties"]:
        out["n"] = shown(N, q / 20.0, out["u"])
    return out


def _slots(length, pitch):
    n = max(1, int(math.floor(float(length) / float(pitch) + 1e-9)))
    return n, float(length) / n


def _fillet(pts, loop):
    """The polygon with its corners rounded.  An arc wants rc tan(turn / 2) off each side beside it; two that want more of a
    side than it has share it in proportion."""
    n = len(pts)
    P = [(float(p[0]), float(p[1]), float(p[2])) for p in pts]
    if n < 2:
        return {"loop": bool(loop), "len": 0.0, "seg": []}
    m = n if loop else n - 1
    D, L = [], []
    for i in range(m):
        d = [P[(i + 1) % n][c] - P[i][c] for c in range(3)]
        ln = math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
        L.append(ln)
        D.append((d[0] / ln, d[1] / ln, d[2] / ln) if ln > 1e-9 else (0.0, 0.0, 0.0))
    want, turn = [0.0] * n, [None] * n
    for i in range(n):
        rc = float(pts[i][3]) if len(pts[i]) > 3 else 0.0
        if (not loop and i in (0, n - 1)) or rc <= 0.0:
            continue
        d0, d1 = D[(i - 1) % m], D[i % m]
        c = max(-1.0, min(1.0, d0[0] * d1[0] + d0[1] * d1[1] + d0[2] * d1[2]))
        th = math.acos(c)
        if th < 1e-6 or math.pi - th < 1e-6:
            continue
        turn[i] = (d0, d1, c, th, math.tan(th / 2.0))
        want[i] = rc * turn[i][4]
    f = []
    for i in range(m):                                  # (how much of what is wanted a side can give)
        w = want[i] + want[(i + 1) % n]
        f.append(L[i] / w if w > L[i] else 1.0)
    cut, arc = [0.0] * n, [None] * n
    for i in range(n):
        if turn[i] is None:
            continue
        d0, d1, c, th, k = turn[i]
        t = want[i] * min(f[(i - 1) % m], f[i % m])
        if t < 1e-9:
            continue
        r, sn = t / k, math.sin(th)
        a = tuple(P[i][j] - d0[j] * t for j in range(3))
        w = tuple((d1[j] - d0[j] * c) / sn for j in range(3))       # (towards the arc's centre)
        cut[i] = t
        arc[i] = {"r": r, "L": r * th, "c": tuple(a[j] + w[j] * r for j in range(3)), "u": tuple(-v for v in w), "v": d0}
    seg, s0 = [], 0.0
    for i in range(m):
        j = (i + 1) % n
        ln = L[i] - cut[i] - cut[j]
        if ln > 1e-9:
            seg.append({"s0": s0, "L": ln, "r": 0.0, "d": D[i], "a": tuple(P[i][c] + D[i][c] * cut[i] for c in range(3))})
            s0 += ln
        if arc[j] is not None:
            seg.append(dict(arc[j], s0=s0))
            s0 += arc[j]["L"]
    return {"loop": bool(loop), "len": s0, "seg": seg}


def _at(path, s):
    """(x, y, z, tx, ty, tz) s metres along (a loop wraps, an open path is held to its ends)."""
    seg, ln = path["seg"], path["len"]
    if not seg:
        return 0.0, 0.0, 0.0, 1.0, 0.0, 0.0
    s = float(s) % ln if path["loop"] else max(0.0, min(ln, float(s)))
    lo, hi = 0, len(seg) - 1
    while lo < hi:
        mid = (lo + hi + 1) >> 1
        if seg[mid]["s0"] <= s:
            lo = mid
        else:
            hi = mid - 1
    g = seg[lo]
    t = s - g["s0"]
    if g["r"] == 0.0:
        return tuple(g["a"][c] + g["d"][c] * t for c in range(3)) + tuple(g["d"])
    r, c, u, v = g["r"], g["c"], g["u"], g["v"]
    co, si = math.cos(t / r), math.sin(t / r)
    return tuple(c[j] + r * (co * u[j] + si * v[j]) for j in range(3)) + tuple(co * v[j] - si * u[j] for j in range(3))


def _shared():
    """ways_path.py's (mix32, slot, slots, fillet, at), or the port's while it is not in the tree."""
    name = __package__ + ".ways_path"
    if importlib.util.find_spec(name) is None:
        return _mix32, _slot, _slots, _fillet, _at
    m = importlib.import_module(name)
    return m.mix32, m.slot, m.slots, m.fillet, m.at


mix32, slot_of, slots_of, fillet, path_at = _shared()


def slot_rule(i, k, mix):
    """What slot k of way i is for: (resource, its threshold u 0..1), ("", 0) a rack of empties, None a gap."""
    x = slot_of(i, k, mix, 0, 1)
    return None if x["gap"] else ("", 0.0) if x["empties"] or x["res"] is None else (x["res"], x["u"])


def shown(N, q, u):
    """Vessels a rack of N shows at stock / cap q (0..1) and threshold u (the shared rule's n)."""
    return int(math.floor(N * _clamp((q * 1.15 - u) * 3.0 + 0.5) + 0.5))


def _full(res):
    return VESSELS.get(res, VESSELS_ANY)


def target(k, torque, rhythm, st="run"):
    """The speed a way runs up to, m a clock second."""
    if torque < RUN or st not in ("run", "slow"):
        return 0.0
    return k * (0.35 + 0.9 * torque) * (0.9 + 0.1 * rhythm) * (SLOW if st == "slow" else 1.0)


def speed(r, t):
    dt = max(0.0, t - r["t0"])
    return r["v1"] + (r["v0"] - r["v1"]) * math.exp(-min(dt / r["tau"], 700.0))


def metres(r, t):
    dt = max(0.0, t - r["t0"])
    return r["S"] + r["v1"] * dt + (r["v0"] - r["v1"]) * r["tau"] * -math.expm1(-min(dt / r["tau"], 700.0))


# ====================================================================== a way of the plan, made ready
class Way:
    """One entry of plan["ways"]: its rounded line, its stations, what it carries (local coordinates, metres)."""
    __slots__ = ("i", "id", "m", "deck", "loop", "path", "len", "slots", "pitch", "rock", "mix", "st", "k",
                 "spots", "rule", "racks", "halls")

    def __init__(self, i, d):
        self.i, self.id, self.m = i, str(d["id"]), str(d["m"])
        if self.m not in KINDS:
            raise ValueError("way %r of the unknown method %r" % (self.id, self.m))
        self.deck = int(_clamp(_fin(d.get("deck"), 1), 0, 3))
        self.loop = bool(d.get("loop"))
        pts = [tuple(_num(v) for v in p[:3]) + (max(0.0, _fin(p[3]) if len(p) > 3 else 0.0),) for p in d["pts"]]
        if not 2 <= len(pts) <= 512:
            raise ValueError("a way needs 2 to 512 points")
        self.path = fillet(pts, self.loop)
        self.len = self.path["len"]
        if self.len < 1.0:
            raise ValueError("way %r has no length" % self.id)
        self.slots = int(_clamp(_fin(d.get("slots"), 0) or slots_of(self.len, max(0.5, _fin(d.get("pitch"), 2.0)))[0], 1, 4000))
        self.pitch = self.len / self.slots
        self.k = _clamp(_fin(d.get("k"), 1.0), 0.05, 2.0)
        self.rock = []
        for r in d.get("rock") or ():
            if isinstance(r, (list, tuple)) and len(r) == 2:
                a, b = _fin(r[0], None), _fin(r[1], None)
                if a is not None and b is not None and a != b:
                    self.rock.append((_clamp(a, 0.0, self.len), _clamp(b, 0.0, self.len)))
        self.mix = [(str(e[0]), int(_fin(e[1]))) for e in d.get("mix") or ()
                    if isinstance(e, (list, tuple)) and len(e) == 2 and 0 < _fin(e[1]) < 4096
                    and (e[0] == "hoard" or e[0] in K.STOCKS)]
        self.st = []
        for s in d.get("st") or ():
            if not isinstance(s, dict) or s.get("do") not in ("load", "drop", "both"):
                continue
            at = _fin(s.get("s"), None)
            if at is None:
                continue
            at = at % self.len if self.loop else _clamp(at, 0.0, self.len)
            self.st.append({"id": str(s.get("id")), "s": at, "dev": s["dev"] if isinstance(s.get("dev"), str) else None,
                            "do": s["do"], "res": tuple(r for r in s.get("res") or () if isinstance(r, str)),
                            "p": _pt(s.get("p")) or self.at(at)[:3], "stand": _pt(s.get("stand")),
                            "arm": s.get("arm") if isinstance(s.get("arm"), str) else "claw"})
        self.st.sort(key=lambda s: (s["s"], s["id"]))
        # where it binds when it binds: a station or a bend, in the open
        self.spots = sorted({round(s["s"], 3) for s in self.st if not self.hidden(s["s"])}
                            | {round(g["s0"] + g["L"] / 2.0, 3) for g in self.path["seg"] if g["r"]
                               and not self.hidden(g["s0"] + g["L"] / 2.0)}) or [0.0]
        self.rule = [slot_rule(i, k, self.mix) for k in range(self.slots)]
        self.racks = sum(x is not None for x in self.rule)
        self.halls = None

    def hidden(self, s):
        """Is this metre inside the rock?  (A stretch may run over the loop's seam: s0 > s1.)"""
        return any(a <= s <= b if a <= b else (s >= a or s <= b) for a, b in self.rock)

    def at(self, s):
        """(x, y, z, tx, ty, tz): the point and the unit tangent at metre s."""
        return path_at(self.path, s % self.len if s > self.len or s < 0 else s)

    def nearest(self, p, step=0.5):
        """(distance, metre) of the open point of the line nearest to p (local)."""
        best = (1e9, 0.0)
        for g in self.path["seg"]:
            n = max(1, int(math.ceil(g["L"] / step))) if g["r"] else 1
            for j in range(n):
                s0, L = g["s0"] + g["L"] * j / n, g["L"] / n
                q = self.at(s0 + 1e-9)
                f = _clamp(sum((p[i] - q[i]) * q[3 + i] for i in range(3)), 0.0, L)
                d2 = sum((q[i] + q[3 + i] * f - p[i]) ** 2 for i in range(3))
                if d2 < best[0] and not self.hidden(s0 + f):
                    best = (d2, s0 + f)
        return math.sqrt(best[0]), best[1]

    def passed(self, s, S0, S1):
        """(the racks that went by metre s while the way travelled from S0 to S1, how many of them before the last gap that
        went by or None): slot k is at s whenever S is s - k pitches, a lap more or less; a gap is no rack."""
        a, b = int(math.floor((S0 - s) / self.pitch + 1e-9)), int(math.floor((S1 - s) / self.pitch + 1e-9))
        laps, rest = divmod(max(0, b - a), self.slots)
        c = laps * self.racks + sum(self.rule[-j % self.slots] is not None for j in range(b - rest + 1, b + 1))
        since = 0
        for j in range(b, max(a, b - self.slots), -1):
            if self.rule[-j % self.slots] is None:
                return c, c - since
            since += 1
        return c, None

    def ahead(self, a, b):
        """Metres from a on to b along the way (an open way: a slot past its end comes in again at its beginning)."""
        return (b - a) % self.len


def _num(v):
    f = _fin(v, None)
    if f is None or abs(f) > 1e4:
        raise ValueError("not a number: %r" % (v,))
    return f


def _pt(p):
    if not isinstance(p, (list, tuple)) or len(p) < 3:
        return None
    q = tuple(_fin(v, None) for v in p[:3])
    return None if any(v is None or abs(v) > 1e4 for v in q) else q


class Net:
    """A hive's ways ready for use: made from its plan once, again when the plan is another."""
    __slots__ = ("H", "hive", "plan", "raw", "n", "ways", "at_dev", "world", "back", "decks", "sent", "sent_t", "todo", "sig",
                 "near", "scale")

    def __init__(self, H, hive, plan):
        self.H, self.hive, self.plan, self.raw = H, hive, plan, plan.get("ways")
        self.n = len(self.raw)
        self.ways = {}
        for i, d in enumerate(self.raw):
            try:
                w = Way(i, d)
            except (KeyError, TypeError, ValueError, IndexError, AttributeError, OverflowError) as e:
                errors.note(("hollow-way", hive.get("id"), i), "[hollow] way %d of %s is left out: %s" % (i, hive.get("id"), e))
                continue
            self.ways.setdefault(w.id, w)
        self.at_dev = {}                                # a device's plan id -> [(way, its load station)], the nearest gullet first
        for w in self.ways.values():
            for s in w.st:
                if s["dev"] and s["do"] in ("load", "both"):
                    self.at_dev.setdefault(s["dev"], []).append((w, s))
        self.decks = [(int(_fin(d.get("id"), 1)), _fin(d.get("feet"))) for d in plan.get("decks") or () if isinstance(d, dict)]
        self._frame()
        self.sent, self.sent_t, self.todo, self.sig, self.near, self.scale = {}, -1e9, set(self.ways), None, {}, 1.0

    def _frame(self):
        """The hive's local -> world mapping (stamp.transform) as an origin and two axes, and back."""
        from .stamp import transform
        try:
            to_world, _ = transform(self.hive, self.plan)
        except (KeyError, TypeError):
            hx, hy, hz = self.hive.get("x", 0), self.hive.get("y", 0), self.hive.get("z", 0)

            def to_world(x, y, z):
                return hx + x, hy + y, hz + z
        o, a, b = to_world(0, 0, 0), to_world(1, 0, 0), to_world(0, 0, 1)
        ax, az, bx, bz = a[0] - o[0], a[2] - o[2], b[0] - o[0], b[2] - o[2]
        ox, oy, oz = o[0] + 0.5 * (1 - ax - bx), o[1], o[2] + 0.5 * (1 - az - bz)       # (cells -> points)
        self.world = lambda p: (ox + ax * p[0] + bx * p[2], oy + p[1], oz + az * p[0] + bz * p[2])
        self.back = lambda p: (ax * (p[0] - ox) + az * (p[2] - oz), p[1] - oy, bx * (p[0] - ox) + bz * (p[2] - oz))

    def turn(self, t):
        """A direction (local) in the world."""
        o, p = self.world((0.0, 0.0, 0.0)), self.world(t)
        return p[0] - o[0], p[1] - o[1], p[2] - o[2]

    def deck_at(self, y):
        """The deck (1..3) a local height is on: the highest one whose feet are not above it."""
        ds = [(f, d) for d, f in self.decks if f <= y + 0.6]
        return max(ds)[1] if ds else (max(d for d, _ in self.decks) if self.decks else 1)

    def current(self, H):
        ways = self.plan.get("ways")
        return (getattr(H, "plans", None) or {}).get(self.hive.get("id")) is self.plan and ways is self.raw \
            and len(ways) == self.n


_NET = {}                               # id(hive) -> its Net (holding the hive: the id is never another's)


def bind(H, hive):
    """The hive's Net (made or renewed from the plan the session keeps), or None: no factory hive, no plan, no ways."""
    if not _factory(hive):
        return None
    net = _NET.get(id(hive))
    if net is not None and net.hive is hive and net.H is H and net.current(H):
        return net
    plan = (getattr(H, "plans", None) or {}).get(hive.get("id"))
    if not isinstance(plan, dict) or not isinstance(plan.get("ways"), list) or not plan["ways"]:
        _NET.pop(id(hive), None)
        return None
    if len(_NET) > 64:
        _NET.clear()
    net = _NET[id(hive)] = Net(H, hive, plan)
    _state(hive)
    return net


def _net(hive):
    net = _NET.get(id(hive)) if isinstance(hive, dict) else None
    if net is None or net.hive is not hive:
        return None
    return net if net.current(net.H) else bind(net.H, hive)


def forget(hive=None):
    """A world unloaded, a hive taken away: nothing of it kept here."""
    if hive is None:
        _NET.clear()
        _CLEAN.clear()
    elif isinstance(hive, dict):
        _NET.pop(id(hive), None)
        _CLEAN.pop(id(hive.get("ways")), None)


# ====================================================================== the state (saved)
_CLEAN = {}                             # id(state) -> the state: made sane once a run


def _rec(now, wear=0.0):
    return {"S": 0.0, "v0": 0.0, "v1": 0.0, "t0": round(now, 3), "tau": TAU_UP, "st": "run", "why": None, "by": None,
            "wear": wear, "t": round(now, 3), "at": None, "ts": None, "gt": None, "day": None, "lv": 0.0, "mis": None,
            "mby": None, "mlv": 0.0, "held": None, "lift": {}}


def _rec_ok(r):
    if not isinstance(r, dict):
        return None
    out = _rec(0.0)
    for k, hi in (("S", 1e12), ("v0", 5.0), ("v1", 5.0), ("t0", 1e12), ("tau", 60.0), ("wear", WEAR_MAX), ("t", 1e12),
                  ("lv", 1.0), ("mlv", 1.0)):
        out[k] = _clamp(_fin(r.get(k), out[k]), 0.0, hi)
    out["tau"] = max(0.05, out["tau"])
    out["st"] = r["st"] if isinstance(r.get("st"), str) and r["st"] in STATES else "run"
    for k in ("why", "by", "mby"):
        out[k] = r[k] if isinstance(r.get(k), str) else None
    for k in ("at", "ts", "gt", "mis"):
        out[k] = _fin(r.get(k), None)
    out["day"] = None if _fin(r.get("day"), None) is None else int(_clamp(_fin(r["day"]), -1.0, 1e9))
    h = r.get("held")
    if isinstance(h, list) and len(h) == 3 and h[0] in ("halt", "slow"):
        out["held"] = [h[0]] + [v if isinstance(v, str) else None for v in h[1:]]
    if isinstance(r.get("lift"), dict):
        out["lift"] = {k: _fin(v) for k, v in r["lift"].items() if k in ("1", "2", "3") and _fin(v, None) is not None}
    return out


def _ride_ok(x):
    if not isinstance(x, dict) or not isinstance(x.get("w"), str):
        return None
    LG = _LG()
    s0, s1 = _fin(x.get("S0"), None), _fin(x.get("S1"), None)
    if s0 is None or s1 is None or s1 < s0:
        return None
    out = {"id": int(_clamp(_fin(x.get("id")), 0, 1e12)), "w": x["w"], "k": int(_clamp(_fin(x.get("k")), 0, 4000)), "S0": s0,
           "S1": s1, "d": int(_clamp(_fin(x.get("d")), 0, 3)), "fl": int(_clamp(_fin(x.get("fl"), 2), 1, 3)),
           "res": x["res"] if isinstance(x.get("res"), str) else "hoard",
           "n": int(_clamp(_fin(x.get("n")), 0, 1e6)), "dev": x["dev"] if isinstance(x.get("dev"), str) else None}
    for k in ("hall", "from"):
        if isinstance(x.get(k), str):
            out[k] = x[k]
    if isinstance(x.get("goods"), dict):
        out["goods"] = LG._bundle_ok(x["goods"])
        if LG._empty(out["goods"]):
            return None
    elif out["dev"] is None or out["n"] <= 0:
        return None
    return out


def _state(hive):
    """hive["ways"], made sane (json reads NaN and Infinity back; a save may hold anything)."""
    st = hive.get("ways")
    if isinstance(st, dict) and _CLEAN.get(id(st)) is st:
        return st
    old = st if isinstance(st, dict) else {}
    st = {"w": {}, "ride": [], "gone": [], "sent": [], "seq": int(_clamp(_fin(old.get("seq")), 0, 1e12))}
    for k, r in (old["w"] if isinstance(old.get("w"), dict) else {}).items():
        r = _rec_ok(r)
        if r is not None:
            st["w"][str(k)] = r
    for x in old["ride"] if isinstance(old.get("ride"), list) else ():
        try:
            x = _ride_ok(x)
        except (KeyError, TypeError, ValueError):
            x = None
        if x is not None:
            st["ride"].append(x)
    for g in old["gone"] if isinstance(old.get("gone"), list) else ():
        if isinstance(g, dict) and isinstance(g.get("w"), str) and _fin(g.get("S1"), None) is not None:
            st["gone"].append({"w": g["w"], "k": int(_clamp(_fin(g.get("k")), 0, 4000)),
                               "n": int(_clamp(_fin(g.get("n")), 0, 99)), "S1": _fin(g["S1"])})
    for p in old["sent"] if isinstance(old.get("sent"), list) else ():
        if isinstance(p, dict) and isinstance(p.get("hall"), str) and _fin(p.get("t"), None) is not None:
            st["sent"].append({"t": _fin(p["t"]), "hall": p["hall"], "n": int(_clamp(_fin(p.get("n")), 0, 999)),
                               "from": p["from"] if isinstance(p.get("from"), str) else None})
    hive["ways"] = st
    if len(_CLEAN) > 256:
        _CLEAN.clear()
    _CLEAN[id(st)] = st
    return st


def _lines(hive):
    """(torque, rhythm) now."""
    return ECO.level(hive, "torque"), ECO.level(hive, "rhythm")


def _q(hive, res):
    """How full a store is, 0..20."""
    if res == "hoard":
        q = hive.get("vault_q")
        return int(round(20.0 * _clamp((len(q) if isinstance(q, list) else 0) / HOARD_FULL)))
    if not ECO.is_v2(hive):
        return 0                                        # (no ledger yet: nothing is known to be there, dark glass)
    cap = ECO.cap_of(hive, res)
    q = _clamp(ECO.stock_of(hive, res) / cap) if cap > 0 else 0.0
    return max(1, int(round(20.0 * q))) if q > 0 else 0


def _load_of(hive, w):
    """How loaded a way is on the whole, 0..1 (its wear)."""
    tot = sum(x for _, x in w.mix)
    return sum(x * _q(hive, r) / 20.0 for r, x in w.mix) / tot if tot else 0.0


# ====================================================================== motion, wear, jams
def _set(w, r, t, st, tq, rh, why=None, by=None):
    """The way in state st from clock time t on: its motion written down there and turned to its new speed."""
    S, v = metres(r, t), speed(r, t)
    v1 = target(w.k, tq, rh, st)
    r.update(S=round(S, 4), v0=round(v, 5), v1=round(v1, 5), t0=round(t, 3),
             tau=TAU_JAM if st == "jam" else TAU_UP if v1 > v else TAU_DOWN)
    if st != r["st"]:
        r["ts"] = None if st == "run" else round(t, 3)
        r["st"] = st
    r["why"], r["by"] = why, by
    if st != "jam" and st != "cut":
        r["at"] = None


def _draw(net, w, day, salt):
    seed = zlib.crc32(("%s|%s|%s" % (net.hive.get("seed"), w.id, salt)).encode("utf-8"))
    return mix32(seed, day) / 4294967296.0


def _past(net, w, t):
    """The last game day whose hour for a jam is behind clock time t."""
    d = int(math.floor(t / GAME_DAY))
    return d if (d + _draw(net, w, d, "when")) * GAME_DAY <= t else d - 1


def _unmis(r):
    r["mis"], r["mby"], r["mlv"] = None, None, 0.0


def _wear_rate(w, load):
    """Wear a metre."""
    return (0.5 + load) / (V_REF * w.k * WEAR_DAYS * GAME_DAY)


class _Env:
    """What the hive's own hand can do now, asked once a turn: are there Wrights, who is looking, how far the shaft turns."""

    def __init__(self, net):
        self.net, H, hive = net, net.H, net.hive
        self.tq, self.rh = _lines(hive)
        self.wrights = _count(H, hive, "wright")
        try:
            p = H.s.player.pos
            self.eye = (float(p[0]), float(p[1]), float(p[2]))
        except Exception:
            self.eye = None

    def unseen(self, w, s):
        if self.eye is None:
            return True
        p = w.at(s)
        q = self.net.world(p)
        if math.hypot(q[0] - self.eye[0], q[2] - self.eye[2]) > UNSEEN_R:
            return True
        ly = self.net.back(self.eye)[1]
        if self.net.decks and ly > max(f for _, f in self.net.decks) + 11.0:
            return True                                 # (above ground)
        return self.net.deck_at(ly) != self.net.deck_at(p[1])


def _count(H, hive, caste):
    try:
        return len(H.units_of(hive, caste))
    except Exception:
        return 0


def _run(net, w, r, now, env):
    """One way lived from r["t"] to now, from event to event: the day's jam, the hive's unseen hand greasing it or setting
    it going again."""
    tq, rh = env.tq, env.rh
    if now < r["t"]:                                    # (the world's clock set back: it goes on from where it is)
        r["S"], r["v0"] = metres(r, r["t"]), speed(r, r["t"])
        r["t"] = r["t0"] = round(now, 3)
        r["ts"], r["gt"] = None if r["ts"] is None else min(r["ts"], round(now, 3)), None
        _unmis(r)
        r["day"] = None
        r["lift"] = {}
        return
    v1 = target(w.k, tq, rh, r["st"])
    if abs(v1 - r["v1"]) > RETARGET or (v1 == 0.0) != (r["v1"] == 0.0):
        _set(w, r, r["t"], r["st"], tq, rh, r["why"], r["by"])
    load = _load_of(net.hive, w)
    rate = _wear_rate(w, load)
    hand = env.wrights > 0
    t = r["t"]
    if r["day"] is None:
        r["day"] = _past(net, w, t)
    for _ in range(20000):
        ev, te = None, now
        if r["st"] != "run" and hand:
            h = UNSEEN_H[r["st"]] * GAME_HOUR
            at = max(t, (r["ts"] if r["ts"] is not None else t) + h)
            if at < te and env.unseen(w, r["at"] or 0.0):
                ev, te = "mend", at
        if r["v1"] > 0.0:
            day = r["day"] + 1                          # (the next day whose jam is still to be drawn)
            at = max(t, (day + _draw(net, w, day, "when")) * GAME_DAY)
            if at < te:
                ev, te = "jam", at
            if r["wear"] < GREASE_UNSEEN - 1e-6:
                r["gt"] = None
                at = t + (GREASE_UNSEEN - r["wear"]) / (rate * r["v1"])
                if at < te:
                    ev, te = "dry", at
            elif r["gt"] is None:
                r["gt"] = round(t, 3)
            if r["gt"] is not None and hand:
                at = max(t, r["gt"] + UNSEEN_H["grease"] * GAME_HOUR)
                if at < te and env.unseen(w, w.spots[0]):
                    ev, te = "grease", at
        if te > t:
            r["wear"] = min(WEAR_MAX, r["wear"] + max(0.0, metres(r, te) - metres(r, t)) * rate)
            t = te
            if r["v1"] <= 0.0:
                r["day"] = max(r["day"], _past(net, w, t))      # (a day it stood through has had its chance)
        if ev is None:
            break
        if ev == "mend":
            _mended(net, w, r, t, env)
        elif ev == "dry":
            r["wear"], r["gt"] = max(r["wear"], GREASE_UNSEEN), round(t, 3)
        elif ev == "grease":
            r["gt"] = round(t, 3)                       # (no resin: tried again an hour on)
            if ECO.is_v2(net.hive) and ECO.stock_of(net.hive, "resin") >= GREASE_RESIN \
                    and ECO.draw(net.hive, "resin", GREASE_RESIN) > 0.0:
                r["wear"] = 0.0
                _stat(net.hive, "greased")
        else:
            r["day"] += 1
            if _draw(net, w, r["day"], "if") < JAM_P * _clamp((r["wear"] - WEAR_JAM) / (1.0 - WEAR_JAM)):
                r["at"] = w.spots[int(_draw(net, w, r["day"], "where") * len(w.spots)) % len(w.spots)]
                at = r["at"]
                _set(w, r, t, "jam", tq, rh, "worn")
                r["at"] = at
                _stat(net.hive, "jams")
    r["t"] = round(now, 3)
    r["wear"] = round(r["wear"], 6)
    if r["mis"] is not None and r["mis"] <= now:
        _unmis(r)
    if now - r["t0"] > REBASE:
        r["S"], r["v0"], r["t0"] = round(metres(r, now), 4), round(speed(r, now), 5), round(now, 3)


def _mended(net, w, r, t, env, by=None):
    """A Wright was there: it runs again.  A player's hand on it is found now, and answered (the one alarm door)."""
    at = r["at"]
    lv, who = max((r["lv"], r["by"]), (r["mlv"], r["mby"]), key=lambda x: x[0] if x[1] is not None else -1.0)
    if r["st"] in ("jam", "cut"):
        r["wear"] = round(r["wear"] * 0.7, 6)           # (he clears the joints as he frees them)
    _set(w, r, t, "run", env.tq, env.rh)
    r["lv"], r["held"] = 0.0, None
    _unmis(r)
    _stat(net.hive, "mended")
    if lv > 0 and who is not None:
        _alarm(net, "sabotage", lv, who, w, at or 0.0)


def _stat(hive, key, n=1):
    if ECO.is_v2(hive):
        s = hive["eco"].setdefault("stats", {}).setdefault("ways", {})
        s[key] = round(_fin(s.get(key)) + n, 4)


def _alarm(net, why, lv, by, w, s, noise=None):
    from . import alarm as AL
    return AL.raise_alarm(net.H, net.hive, why, lv, by, pos=net.world(w.at(s)), noise=noise)


def advance(H, hive, now=None):
    """Every way of the hive brought to now, and what rides on them: goods taken up where their slot passes the machine,
    set down where it passes the gullet.  Closed form over any time.  Returns the hive's Net, or None (nothing to do)."""
    net = bind(H, hive)
    if net is None:
        return None
    now = float(H.now()) if now is None else float(now)
    st = _state(hive)
    env = _Env(net)
    for wid, w in net.ways.items():
        r = st["w"].get(wid)
        if r is None:
            r = st["w"][wid] = _rec(now)
            # (no two ways of a new hive are equally worn)
            r["wear"] = round(0.5 * mix32(zlib.crc32(str(hive.get("seed")).encode()), w.i) / 4294967296.0, 4)
            r["v0"] = r["v1"] = round(target(w.k, env.tq, env.rh), 5)
        _run(net, w, r, now, env)
    for wid in [x for x in st["w"] if x not in net.ways]:
        del st["w"][wid]                                # (a way the plan no longer has)
    if st["ride"]:
        _rides(net, st)
    if st["gone"]:
        st["gone"] = [g for g in st["gone"] if g["w"] in net.ways and metres(st["w"][g["w"]], now) < g["S1"]]
    return net


# ====================================================================== goods riding on named slots
def _aboard(x, S):
    """Do the ride's goods hang on its slot (S: the way's metres now)?  Until the slot has come to the loading station they
    are still in the machine's tray, or - a crate for the hoist - at the foot of the chain, promised to that bucket."""
    return "goods" in x and S >= x["S0"] - 1e-6


def _hung(st, w, slot, S):
    """The ride whose goods hang on a slot now, or None."""
    return next((x for x in st["ride"] if x["w"] == w.id and x["k"] == slot and _aboard(x, S)), None)


def _rides(net, st):
    """What the way's metres have done to the rides: up at S0, down at S1.  A way cut, or gone, lays its goods on the floor
    of a gullet (never home, and a parcel has not arrived); one that only stands holds them."""
    LG, hive = _LG(), net.hive
    keep, down = [], []
    for x in st["ride"]:
        w, r = net.ways.get(x["w"]), st["w"].get(x["w"])
        lost = w is None or r["st"] == "cut"
        S = metres(r, r["t"]) if r is not None else 0.0
        if "goods" not in x:
            if lost:
                continue                                # (still in the machine's tray)
            if S >= x["S0"] - 1e-6 and not _take_up(hive, x):
                continue                                # (somebody emptied the tray first)
        if "goods" in x and (lost or S >= x["S1"] - 1e-6):
            down.append((x, lost))
            continue
        keep.append(x)
    st["ride"] = keep                                   # (off the way before they are put down: never counted twice)
    for x, lost in down:
        if lost:
            LG.gullet_put(hive, x["fl"], x["goods"])
            continue
        if x.get("hall"):
            LG._receive(hive, x["goods"]["q"], "parcel", gut=True)
            LG.arrive(hive, {"n": x["goods"]["n"], "q": []}, "parcel")
            st["sent"] = (st["sent"] + [{"t": round(float(net.H.now()), 1), "hall": x["hall"], "n": x["n"],
                                         "from": x.get("from")}])[-8:]
        elif x["d"] == 0:
            LG.arrive(hive, x["goods"], "hoist")
        else:
            LG.gullet_put(hive, x["d"], x["goods"])
        _stat(hive, "rode", x["n"])


def _take_up(hive, x):
    dev = (hive.get("devices") or {}).get(x["dev"])
    tray = dev.get("tray") if isinstance(dev, dict) else None
    n = min(x["n"], int(_fin(tray.get(x["res"])) + 1e-9)) if isinstance(tray, dict) else 0
    if n <= 0:
        return False
    tray[x["res"]] = round(_fin(tray[x["res"]]) - n, 6)
    x["n"], x["goods"] = n, {"n": {x["res"]: float(n)}, "q": []}
    return True


def _plan_id(hive, dev):
    did = dev.get("id") if isinstance(dev, dict) else dev
    pre = "%s:" % hive.get("id")
    return did[len(pre):] if isinstance(did, str) and did.startswith(pre) else did


def _drop_for(w, s, res):
    """The gullet station a product hung at station s goes to: the next one that takes it."""
    best = None
    for d in w.st:
        if d["dev"] is None and d["do"] in ("drop", "both") and d is not s and (not d["res"] or res in d["res"]):
            m = w.ahead(s["s"], d["s"])
            if m > 0.5 and (w.loop or d["s"] > s["s"]) and (best is None or m < best[0]):
                best = (m, d)
    return best


def _routes(net, dev):
    """[(way, station, drop metres, drop station, res)] for what lies in the device's tray."""
    out = []
    tray = dev.get("tray") if isinstance(dev.get("tray"), dict) else {}
    for res in sorted(_LG()._whole(tray)):
        for w, s in net.at_dev.get(_plan_id(net.hive, dev), ()):
            if s["res"] and res not in s["res"]:
                continue
            d = _drop_for(w, s, res)
            if d is not None:
                out.append((w, s, d[0], d[1], res))
    return out


def _moving(net, w):
    r = _state(net.hive)["w"].get(w.id)
    return r is not None and r["v1"] > 0.0 and r["st"] in ("run", "slow")


def _next_slot(net, st, w, r, s, now, res):
    """(slot, S at which it passes metre s): the next one in time for an arm that carries nothing now - an empties rack, one
    whose own store does not fill it - else one of the same goods, else the next rack."""
    S, v = metres(r, now), speed(r, now)
    base = (s - S) / w.pitch
    k0 = int(math.floor(base))
    first = (base - k0) * w.pitch                       # (metres until slot k0 is there; each before it a pitch more)
    busy = {x["k"] for x in st["ride"] if x["w"] == w.id}
    skip = int(math.ceil(max(0.0, LEAD_S * max(v, r["v1"]) - first) / w.pitch))
    same = any_ = None
    for j in range(skip, skip + min(LOOK_AHEAD, w.slots)):
        k = (k0 - j) % w.slots
        rule = w.rule[k]
        if rule is None or k in busy:
            continue
        at = S + first + j * w.pitch
        if not rule[0] or shown(_full(rule[0]), _q(net.hive, rule[0]) / 20.0, rule[1]) == 0:
            return k, at
        if rule[0] == res and same is None:
            same = (k, at)
        any_ = any_ or (k, at)
    return same or any_


def _book(net, st, w, r, s, res, n, metres_on, d, now, **kw):
    if len(st["ride"]) >= RIDES_MAX:
        return None
    got = _next_slot(net, st, w, r, s["s"], now, res)
    if got is None:
        return None
    k, at = got
    if _astray(net, r, st["seq"], now):
        metres_on += w.len                              # (hung wrong: it goes round once more)
    st["seq"] += 1
    x = {"id": st["seq"], "w": w.id, "k": k, "S0": round(at, 4), "S1": round(at + metres_on, 4), "d": d, "fl": d or 1,
         "res": res, "n": int(n), "dev": None}
    x.update(kw)
    st["ride"].append(x)
    return x


def _astray(net, r, seq, now):
    if r["mis"] is not None and r["mis"] > now:
        return True
    good = mult(net.hive, "sort")
    return good < 1.0 and mix32(net.n, seq) / 4294967296.0 >= good


@_door(None)
def load_tray(H, hive, dev, now=None, hand=False):
    """The device's tray onto the rail, for a player to see: "ride" (slots are named for its whole units), "wait" (its way
    stands, the rail is full, or a Drone has to hang them), None (no station: today's path).  hand: a Drone does it."""
    net = _net(hive) or bind(H, hive)
    if net is None or not ECO.is_v2(hive):
        return None
    now = float(H.now()) if now is None else float(now)
    routes = _routes(net, dev)
    if not routes:
        return None
    st = _state(hive)
    whole = _LG()._whole(dev.get("tray"))
    for x in st["ride"]:
        if x["dev"] == dev.get("id") and "goods" not in x and x["res"] in whole:
            whole[x["res"]] -= x["n"]
    out = "wait" if any(v > 0 for v in whole.values()) else "ride"
    for w, s, on, d, res in routes:
        if not _moving(net, w) or (s["arm"] == "hand" and not hand and _drones(H, hive)):
            continue
        while whole.get(res, 0) > 0:
            n = min(whole[res], _full(res))
            if _book(net, st, w, st["w"][w.id], s, res, n, on, net.deck_at(d["p"][1]), now, dev=dev["id"]) is None:
                return "wait"
            whole[res] -= n
            out = "ride"
    # (what no station of its takes goes today's way, once the rest has been hung)
    if set(whole) - {x[4] for x in routes} and all(whole[x[4]] <= 0 for x in routes) \
            and not any(x["dev"] == dev["id"] and "goods" not in x for x in st["ride"]):
        return None
    return out


def _drones(H, hive):
    """Can a Drone hang the goods (the castes' chores are in the game and one lives here)?"""
    global _CASTES
    if _CASTES is None:
        import importlib.util
        _CASTES = importlib.util.find_spec("sentient.hollow.chores") is not None
    return _CASTES and _count(H, hive, "drone") > 0


_CASTES = None


def _belt_by(hive, dev):
    a = dev.get("a") or (0, 0, 0)
    return any((b[0] - a[0]) ** 2 + (b[2] - a[2]) ** 2 + 4 * (b[1] - a[1]) ** 2 < _LG().RIDE_D2
               for b in (hive.get("a") or {}).get("belts") or ())


def serves(hive, dev):
    """Does anything carry this device's goods away now: its way running, or a belt beside it turning?  A device without a
    station on a way (and any hive without ways): the shaft alone, as ever."""
    try:
        on = ECO.level(hive, "torque") >= RUN
        net = _net(hive)
        if net is None or not on or not isinstance(dev, dict):
            return on
        sts = [w for w, s in net.at_dev.get(_plan_id(hive, dev), ()) if any(_drop_for(w, s, r) for r in s["res"] or ("",))]
        return not sts or any(_moving(net, w) for w in sts) or _belt_by(hive, dev)
    except Exception:
        errors.report("the Hollow: the ways (serves)")
        return True


@_door(None)
def station_of(hive, dev):
    """(way id, station) where the device's goods are hung, or None."""
    net = _net(hive)
    got = net.at_dev.get(_plan_id(hive, dev)) if net is not None else None
    return (got[0][0].id, dict(got[0][1])) if got else None


def bundles(hive):
    """The goods aboard (logistics.pipeline)."""
    if not _factory(hive) or not isinstance(hive.get("ways"), dict):
        return []
    try:
        return [x["goods"] for x in _state(hive)["ride"] if "goods" in x]
    except Exception:
        errors.report("the Hollow: the ways (goods aboard)")
        return []


# ---------------------------------------------------------------------- the hoist: bulk crates up beside the capsules
def _hoist(net, deck):
    """(way, load station, metres up to the Fold) of a hoist that runs and takes on at this deck, or None."""
    for dev in (net.hive.get("devices") or {}).values():
        if isinstance(dev, dict) and dev.get("kind") == "hoist" and (dev.get("broken") or not ECO.running(dev)):
            return None
    for w in net.ways.values():
        if w.m != "hoist" or not _moving(net, w):
            continue
        for s in w.st:
            if s["dev"] is None and s["do"] in ("load", "both") and net.deck_at(s["p"][1]) == deck:
                up = [w.ahead(s["s"], d["s"]) for d in w.st if d["dev"] is None and d["do"] in ("drop", "both")
                      and net.deck_at(d["p"][1]) <= 1]
                if up and min(up) > 0.5:
                    return w, s, min(up)
    return None


@_door(None)
def lift(H, hive, deck, b, now, t0, watched, out=None, post=True):
    """The bulk of a gullet's goods (bundle b, in place) up the Marrow Hoist: a crate every LIFT_S clock seconds of (t0,
    now].  In sight each crate rides on a bucket of its own; out of sight it is up within the beat.  Returns the bulk still
    waiting, taken out of b (the caller puts it back once the capsules have had the care goods), or None: no hoist runs, the
    capsules take everything.  post False: no capsule flies, the hoist takes the care goods too."""
    net = _net(hive)
    LG = _LG()
    got = _hoist(net, deck) if net is not None else None
    if got is None:
        return None
    w, s, up = got
    st = _state(hive)
    r = st["w"][w.id]
    bulk = {"n": {k: b["n"].pop(k) for k in [k for k in b["n"] if not post or k not in CARE]}, "q": b["q"][:]}
    b["q"][:] = []
    every = LIFT_S / (SLOW if r["st"] == "slow" else 1.0)
    t = t0 if watched is False else max(t0, now - every)
    last = r["lift"].get(str(deck))
    if last is not None and last <= now:
        t = max(t, last + every)
    crates = 0
    while t <= now + 1e-9 and not LG._empty(bulk) and crates < LG.CRATES_BEAT:
        load = LG._split(bulk, LG.CRATE_N)
        if watched:
            res, n = _main(load)
            if _book(net, st, w, r, s, res, n, up, 0, now, goods=load, fl=deck) is None:
                LG._merge(bulk, load)
                break
        else:
            LG.arrive(hive, load, "hoist")
        crates += 1
        r["lift"][str(deck)] = round(t, 3)
        t += every
    if crates:
        _stat(hive, "lifted", crates)
        if out is not None:
            out["lifted"] = out.get("lifted", 0) + crates
    return bulk


def _main(goods):
    """(resource, vessels) a crate shows: what there is most of; people's things as "hoard"."""
    n = {r: v / ITEM.get(r, (None, 1.0))[1] for r, v in goods["n"].items()}
    q = sum(int(_fin(it.get("n"), 1)) for it in goods["q"])
    if q:
        n["hoard"] = n.get("hoard", 0) + q
    res = max(sorted(n), key=lambda x: n[x])
    return res, max(1, int(math.ceil(n[res] - 1e-9)))


# ====================================================================== the doors
def _way(hive, way_id):
    """(net, way, its record) - the record brought to nothing new (advance does that) - or (None, None, None)."""
    net = _net(hive)
    w = net.ways.get(way_id) if net is not None and isinstance(way_id, str) else None
    if w is None:
        return None, None, None
    st = _state(hive)
    r = st["w"].get(way_id)
    if r is None:
        advance(net.H, hive)
        r = st["w"][way_id]
    return net, w, r


@_door(None)
def state(hive, way_id):
    """{"st", "v", "v1", "S", "why", "by", "wear", "at", "len", "pitch", "slots", "m", "deck"} of a way now, or None."""
    net, w, r = _way(hive, way_id)
    if w is None:
        return None
    now = float(net.H.now())
    return {"st": r["st"], "v": speed(r, now), "v1": r["v1"], "S": metres(r, now), "why": r["why"], "by": r["by"],
            "wear": r["wear"], "at": r["at"], "len": w.len, "pitch": w.pitch, "slots": w.slots, "m": w.m, "deck": w.deck}


@_door(None)
def pos(hive, way_id, slot, now=None):
    """(x, y, z, tx, tz): where a slot is in the world and which way it goes, or None."""
    net, w, r = _way(hive, way_id)
    if w is None:
        return None
    now = float(net.H.now()) if now is None else float(now)
    p = w.at((int(slot) % w.slots * w.pitch + metres(r, now)) % w.len)
    q, t = net.world(p[:3]), net.turn(p[3:])
    return q[0], q[1], q[2], t[0], t[2]


@_door(None)
def slot_at(hive, way_id, s):
    """The slot nearest metre s of the way now, or None."""
    net, w, r = _way(hive, way_id)
    if w is None:
        return None
    return int(round((float(s) - metres(r, float(net.H.now()))) / w.pitch)) % w.slots


def _shows(net, st, w, r, slot, now):
    x = _hung(st, w, slot, metres(r, now))
    if x is not None:
        return {"res": x["res"], "n": x["n"], "N": max(x["n"], _full(x["res"])), "ride": x["goods"]}
    rule = w.rule[slot]
    if rule is None:
        return {"res": None, "n": 0, "N": 0, "ride": None}
    if not rule[0]:
        return {"res": None, "n": 0, "N": VESSELS_ANY, "ride": None}
    N = _full(rule[0])
    n = shown(N, _q(net.hive, rule[0]) / 20.0, rule[1])
    if st["gone"] and n:
        S = metres(r, now)
        n = max(0, n - sum(g["n"] for g in st["gone"] if g["w"] == w.id and g["k"] == slot and S < g["S1"]))
    return {"res": rule[0], "n": n, "N": N, "ride": None}


@_door(lambda: {"res": None, "n": 0, "N": 0, "ride": None, "free": 0})
def load_of(hive, way_id, slot):
    """{"res", "n", "N", "ride", "free"}: what hangs on a slot now - n of N vessels of res (None: empties, or, with N 0, no
    rack); ride: the goods in transit it carries instead of the store; free: how many of the n a hand may take (the hive
    keeps a reserve for the care of the women, and a store may be used up while its last racks still go round)."""
    net, w, r = _way(hive, way_id)
    if w is None:
        return {"res": None, "n": 0, "N": 0, "ride": None, "free": 0}
    ld = _shows(net, _state(hive), w, r, int(slot) % w.slots, float(net.H.now()))
    ld["free"] = min(ld["n"], _rideable(ld["ride"]) if ld["ride"] else _loose(hive, ld["res"]))
    return ld


def _loose(hive, res):
    """Vessels of a store that a hand which is not care's may take."""
    LG = _LG()
    if res == "hoard":
        return LG.stock_items(hive, "hoard")
    if res in ("gems", "geodes"):
        return min(int(LG._free(hive, res) + 1e-9), sum(LG._mix(hive, res).values())) if ECO.is_v2(hive) else 0
    if res not in ITEM or I.get(ITEM[res][0]) is None or not ECO.is_v2(hive):
        return 0
    return int(math.floor(LG._free(hive, res) / ITEM[res][1] + 1e-9))


def _rideable(goods):
    """Vessels of goods in transit that are something in the hand."""
    return sum(int(_fin(it.get("n"), 1)) for it in goods["q"]) + sum(
        int(_fin(v) / ITEM.get(r, (None, 1.0))[1] + 1e-9) for r, v in goods["n"].items() if r in ("gems", "geodes") or r in ITEM)


def _stacks(key, n, **kw):
    """n of an item in stacks no bigger than it allows (a tool is one by one)."""
    top = max(1, int(I.stack_size(key)))
    return [I.make(key, min(top, n - j), **kw) for j in range(0, n, top)]


def _items(hive, res, n):
    """n vessels of a store out of it as items: only what a hand that is not care's may take (logistics' rule)."""
    LG, out = _LG(), []
    if res == "hoard":
        LG.take(hive, "hoard", n, "rack", out)
    elif res in ("gems", "geodes"):
        for _ in range(n):
            mix = LG._mix(hive, res)
            if not mix or LG._free(hive, res) < 1.0 or ECO.draw(hive, res, 1.0) < 1.0 - 1e-9:
                break
            key = max(sorted(mix), key=lambda x: mix[x])
            LG._mix_take(hive, res, key, 1)
            LG._st(hive)["dirty"] = True
            out.append(I.make(key, 1, geode=1) if res == "geodes" else I.make(key, 1))
    elif res in ITEM and I.get(ITEM[res][0]) is not None:
        key, unit = ITEM[res]
        k = min(n, int(math.floor(LG._free(hive, res) / unit + 1e-9)))
        if k > 0:
            ECO.draw(hive, res, k * unit)
            LG._st(hive)["dirty"] = True
            out += _stacks(key, k)
    return out


def _off_ride(st, x, n):
    """n vessels off a ride, as items."""
    LG = _LG()
    unit = {r: ITEM.get(r, (None, 1.0))[1] for r in x["goods"]["n"]}
    out = []
    while n > 0 and x["goods"]["q"]:
        got = LG._split({"n": {}, "q": x["goods"]["q"]}, n)["q"]
        out += got
        n -= sum(int(it["n"]) for it in got)
        if not got:
            break
    for r in sorted(unit):
        key = ITEM.get(r, (None,))[0]
        if r in ("gems", "geodes"):
            key = LG.GEM0
        k = min(n, int(_fin(x["goods"]["n"][r]) / unit[r] + 1e-9))
        if key is None or I.get(key) is None or k <= 0:
            continue
        x["goods"]["n"][r] = round(x["goods"]["n"][r] - k * unit[r], 6)
        if x["goods"]["n"][r] <= 1e-9:
            del x["goods"]["n"][r]
        out += _stacks(key, k, geode=1) if r == "geodes" else _stacks(key, k)
        n -= k
    if LG._empty(x["goods"]):
        st["ride"].remove(x)
    else:
        x["res"], x["n"] = _main(x["goods"])
    return out


def _hidden(H, by):
    from . import alarm as AL
    return AL.hidden(H, by)


@_door(list)
def take(H, hive, way_id, slot, n, by):
    """Up to n vessels off a rack: item dicts, debited from exactly what hung there - the goods in transit, or the store the
    rack is part of (never under a care reserve).  The rack hangs so much emptier until it has been round.  By the player:
    goods are missing, and the hive finds it (never in creative mode)."""
    net, w, r = _way(hive, way_id)
    n = int(_clamp(_fin(n), 0, 99))
    if w is None or n <= 0 or not ECO.is_v2(hive):
        return []
    st, slot, now = _state(hive), int(slot) % w.slots, float(net.H.now())
    x = _hung(st, w, slot, metres(r, now))
    s = (slot * w.pitch + metres(r, now)) % w.len
    if x is not None:
        out, res, before = _off_ride(st, x, n), None, 0.0
    else:
        ld = _shows(net, st, w, r, slot, now)
        res = ld["res"]
        before = ECO.stock_of(hive, res) if res and res != "hoard" else 0.0
        out = _items(hive, res, min(n, ld["n"])) if res else []
        got = sum(int(it.get("n", 1)) for it in out)
        if got:
            st["gone"] = (st["gone"] + [{"w": w.id, "k": slot, "n": got, "S1": round(metres(r, now) + w.len, 3)}])[-64:]
    if out and by is not None and not _hidden(H, by):
        _stat(hive, "taken", sum(int(it.get("n", 1)) for it in out))
        if res:
            _LG()._tag_loot(hive, res, by, before, now)
        if _players(H, by):
            _alarm(net, "loot", TAKE_LV, by, w, s)
    return out


@_door(0)
def tip(H, hive, way_id, slot, by):
    """A rack tipped off its hooks: what it carried is lost, and it is heard.  Returns how many vessels broke."""
    net, w, r = _way(hive, way_id)
    if w is None or not ECO.is_v2(hive):
        return 0
    st, slot, now = _state(hive), int(slot) % w.slots, float(net.H.now())
    s = (slot * w.pitch + metres(r, now)) % w.len
    x = _hung(st, w, slot, metres(r, now))
    if x is not None:
        lost = x["n"]
        st["ride"].remove(x)
        goods = x["goods"]
    else:
        ld = _shows(net, st, w, r, slot, now)
        got = _items(hive, ld["res"], ld["n"]) if ld["res"] else []
        lost = sum(int(it.get("n", 1)) for it in got)
        goods = {"n": {ld["res"]: lost * ITEM.get(ld["res"], (None, 1.0))[1]} if lost else {}, "q": []}
        if lost:
            st["gone"] = (st["gone"] + [{"w": w.id, "k": slot, "n": lost, "S1": round(metres(r, now) + w.len, 3)}])[-64:]
    for res, v in goods["n"].items():
        _LG()._stat(hive, "tipped", res, v)
    for it in goods["q"]:
        _LG()._stat(hive, "tipped", "hoard", int(_fin(it.get("n"), 1)))
    if lost:
        _alarm(net, "loot", TIP_LV, by, w, s, TIP_NOISE)
    return lost


def _act(H, hive, way_id, st, by, why, s=None):
    """A hand on a way: the player's is found when a Wright comes to it (and then answered); creative mode leaves no trace
    of whose it was."""
    net, w, r = _way(hive, way_id)
    if w is None:
        return False
    now = float(net.H.now())
    env = _Env(net)
    _run(net, w, r, now, env)
    if r["st"] == st or r["st"] == "cut" or (r["st"] == "jam" and st in ("halt", "slow")):
        return False
    if st == "slow" and r["st"] == "halt" and not _may_start(H, r, by):
        return False                                    # (it would go again)
    lv, noise = ACT[st]
    mine = _players(H, by)
    if not mine:
        r["held"] = None
    elif r["st"] in ("halt", "slow") and not _may_start(H, r, by):
        r["held"] = [r["st"], r["why"], r["by"]]        # (what the hive wants of it, for when the hand lets go)
    _set(w, r, now, st, env.tq, env.rh, why if isinstance(why, str) else "hand", None if _hidden(H, by) else by)
    r["at"] = _clamp(_fin(s), 0.0, w.len) if s is not None else (_near_open(net, w, env.eye) if mine else w.spots[0])
    r["lv"] = max(r["lv"], lv) if mine and r["by"] is not None else 0.0
    if noise is not None and mine:
        from . import alarm as AL
        AL.noise(H, net.world(w.at(r["at"])), noise[1], noise[0], by)
    return True


def _players(H, by):
    return by is not None and by == getattr(getattr(H.s, "player", None), "id", None)


def _may_start(H, r, by):
    """May this hand set a halted or slowed way going?  One of the hive any; the player only what a hand like his stopped."""
    return not _players(H, by) or r["by"] in (None, by)


def _near_open(net, w, eye):
    return w.nearest(net.back(eye))[1] if eye is not None else w.spots[0]


@_door(False)
def halt(H, hive, way_id, by, why="hand"):
    """The way brought to a stand.  It holds what hangs on it."""
    return _act(H, hive, way_id, "halt", by, why)


@_door(False)
def slow(H, hive, way_id, by, why="hand"):
    """The way slowed to 0.4 of what the shaft runs it at."""
    return _act(H, hive, way_id, "slow", by, why)


@_door(False)
def jam(H, hive, way_id, s, by):
    """The way wedged at metre s: it jerks to a stand, and only a Wright frees it."""
    return _act(H, hive, way_id, "jam", by, "wedged", s)


@_door(False)
def cut(H, hive, way_id, by, why="cut"):
    """The way's line cut: its rides are laid on the gullet's floor; a Wright splices it."""
    ok = _act(H, hive, way_id, "cut", by, why)
    if ok:
        _rides(_net(hive), _state(hive))
    return ok


@_door(False)
def start(H, hive, way_id, by):
    """Set going again: by one of the hive any halted or slowed way, by the player only one a hand has stopped or slowed -
    never faster than the shaft runs it, never a jam (clear)."""
    net, w, r = _way(hive, way_id)
    if w is None or r["st"] not in ("halt", "slow"):
        return False
    if not _may_start(H, r, by):
        return False
    now, env = float(net.H.now()), _Env(net)
    _run(net, w, r, now, env)
    if r["st"] not in ("halt", "slow"):
        return r["st"] == "run"                         # (somebody was there before; or it has jammed)
    to = r["held"] if _players(H, by) and r["held"] else ["run", None, None]
    _set(w, r, now, to[0], env.tq, env.rh, to[1], to[2])
    r["lv"], r["held"] = 0.0, None
    return True


@_door(False)
def clear(H, hive, way_id, by):
    """Whatever holds the way undone, by one of the hive at the place (or "hive", its unseen hand).  Never the player."""
    from . import devices as D
    net, w, r = _way(hive, way_id)
    if w is None or r["st"] == "run" and r["mis"] is None or not (by == "hive" or D.hive_hand(H, hive, by)):
        return False
    now, env = float(net.H.now()), _Env(net)
    _run(net, w, r, now, env)
    _mended(net, w, r, now, env, by)
    return True


@_door(False)
def missort(H, hive, way_id, by, hours=6.0):
    """Its points set wrong for a while: what is hung on it goes round once more before it comes home."""
    net, w, r = _way(hive, way_id)
    if w is None:
        return False
    now = float(net.H.now())
    r["mis"] = round(now + _clamp(_fin(hours, 6.0), 0.1, 24.0) * GAME_HOUR, 1)
    if _players(H, by) and not _hidden(H, by):
        r["mby"], r["mlv"] = by, ACT["missort"][0]
    return True


@_door(None)
def send(H, hive, way_id, slot, items, to_hall, by):
    """A parcel on a rack for a hall the way passes: the things ride there and are the ward's.  Returns the ride's id, or
    None (nothing taken: the way stands, the rack is not free, it does not go there)."""
    net, w, r = _way(hive, way_id)
    LG = _LG()
    goods = LG._bundle_ok({"n": {}, "q": list(items or ())})
    if w is None or not goods["q"] or not ECO.is_v2(hive) or not _moving(net, w):
        return None
    st, slot, now = _state(hive), int(slot) % w.slots, float(net.H.now())
    if len(st["ride"]) >= RIDES_MAX or w.rule[slot] is None or any(x["w"] == w.id and x["k"] == slot for x in st["ride"]):
        return None
    S = metres(r, now)
    here = (slot * w.pitch + S) % w.len
    ons = [w.ahead(here, s) for s, hall in _hall_marks(net, w) if hall == to_hall]
    ons = [m for m in ons if m > 1.0]
    if not ons:
        return None
    st["seq"] += 1
    n = sum(int(it["n"]) for it in goods["q"])
    x = {"id": st["seq"], "w": w.id, "k": slot, "S0": round(S, 4), "S1": round(S + min(ons), 4), "d": 0,
         "fl": net.deck_at(w.at(here)[1]),
         "res": klass_of(goods["q"][0]), "n": n, "dev": None, "goods": goods, "hall": str(to_hall)}
    if isinstance(by, str) and not _hidden(H, by):
        x["from"] = by
    st["ride"].append(x)
    return x["id"]


def klass_of(it):
    """What a thing is shown as on a rack."""
    LG = _LG()
    p = LG.product(it)
    if p is not None:
        return p[0]
    c = LG.klass(it)
    return c if c in ("food", "tools", "medicine") else "hoard"


@_door(1.0)
def mult(hive, what):
    """What the Works give: "cap:<stock>" the factor on its cap (a standing Ossuary Stack 0.15 more for the solids, the
    Decanters 0.2 for what they bottle), "sort" the share of racks hung right (1; a Sorting Crown without nerve 0.6)."""
    devs = [d for d in (hive.get("devices") or {}).values() if isinstance(d, dict) and not d.get("broken")] \
        if _factory(hive) else []
    if what == "sort":
        c = [d for d in devs if d.get("kind") == "sorter"]
        return SORT_BAD if c and all(ECO.level(hive, "nerve", d) < 0.3 for d in c) else 1.0
    if isinstance(what, str) and what.startswith("cap:"):
        return cap_mult(what[4:], [d for d in devs if d.get("kind") == "stacks"], [d for d in devs if d.get("kind") == "decanter"])
    return 1.0


def cap_mult(res, stacks, decanters):
    """(economy._caps' form: the standing devices already picked out)"""
    if res in SOLIDS:
        return 1.0 + STACK_CAP * len(stacks)
    return 1.0 + BOTTLE_CAP if res in BOTTLED and decanters else 1.0


# ====================================================================== where a way goes
def _hall_marks(net, w):
    """[(metre, hall)] along the way, every two metres in the open: which hall of the plan it is in."""
    if w.halls is None:
        rooms = []
        for key, rm in (net.plan.get("rooms") or {}).items():
            b = rm.get("box") if isinstance(rm, dict) else None
            if isinstance(b, (list, tuple)) and len(b) >= 6:
                v = abs((b[3] - b[0]) * (b[4] - b[1]) * (b[5] - b[2]))
                rooms.append((v, key, b))
        rooms.sort(key=lambda x: (x[0], x[1]))          # (the smallest box a point lies in names it)
        out = []
        for j in range(int(w.len / 2.0) + 1):
            s = j * 2.0
            if s >= w.len or w.hidden(s):
                continue
            p = w.at(s)
            key = next((k for _, k, b in rooms if b[0] - 0.5 <= p[0] <= b[3] + 1.5 and b[1] - 1 <= p[1] <= b[4] + 2
                        and b[2] - 0.5 <= p[2] <= b[5] + 1.5), None)
            if key is not None:
                out.append((s, key))
        w.halls = out
    return w.halls


@_door(list)
def hall_of(hive, way_id):
    """The halls the way passes, in its order, each once."""
    net, w, r = _way(hive, way_id)
    return list(dict.fromkeys(h for _, h in _hall_marks(net, w))) if w is not None else []


@_door(list)
def near(H, pos, r=HEAR_R, hive=None):
    """The ways in the open within r metres of a place, nearest first: [{"hive", "way", "m", "d", "s", "v", "st", "why", "slot",
    "res", "n", "N"}] (the slot passing there now)."""
    p = (float(pos[0]), float(pos[1]), float(pos[2]))
    out = []
    for h in (hive,) if hive is not None else tuple(H.hives.values()):
        net = _net(h) if isinstance(h, dict) else None
        if net is None or h.get("dead"):
            continue
        q = net.back(p)
        key = (round(q[0], 1), round(q[1], 1), round(q[2], 1), round(float(r), 1))
        got = net.near.get(key)                         # (the held do not move: worked out once a place)
        if got is None:
            got = []
            dk = net.deck_at(q[1])
            for w in net.ways.values():
                d, s = w.nearest(q)
                if d <= r and (net.deck_at(w.at(s)[1]) == dk or not net.decks):
                    got.append((d, s, w))
            got.sort(key=lambda x: (x[0], x[2].i))
            if len(net.near) > 512:
                net.near.clear()
            net.near[key] = got
        st, now = _state(h), float(net.H.now())
        for d, s, w in got:
            rec = st["w"].get(w.id)
            if rec is None:
                continue
            k = int(round((s - metres(rec, now)) / w.pitch)) % w.slots
            ld = _shows(net, st, w, rec, k, now)
            out.append({"hive": h.get("id"), "way": w.id, "m": w.m, "d": d, "s": s, "v": speed(rec, now), "st": rec["st"],
                        "why": rec["why"], "slot": k, "res": ld["res"], "n": ld["n"], "N": ld["N"]})
    out.sort(key=lambda x: x["d"])
    return out


# ====================================================================== the hive notices: the Cantor's need, the castes' work
@_door(0.0)
def need(hive):
    """The Cantor's need `ways`, 0..1: goods waiting because a way stands - in the trays along it and hanging on it - and a
    little for the standing itself.  0 while the shaft is the reason (that is the need of torque)."""
    net = _net(hive)
    if net is None or not ECO.is_v2(hive):
        return 0.0
    st = _state(hive)
    down = {i for i, r in st["w"].items() if r["st"] in ("jam", "halt", "cut")}
    if not down:
        return 0.0
    wait = cap = 0.0
    LG = _LG()
    for did, sts in net.at_dev.items():
        if not any(w.id in down for w, _ in sts) or any(w.id not in down for w, _ in sts):
            continue
        dev = (hive.get("devices") or {}).get("%s:%s" % (hive.get("id"), did))
        if dev is None:
            continue
        wait += sum(LG._whole(dev.get("tray")).values())
        cap += sum(_fin(v) for v in LG._row_tray(dev).values())
    ride = sum(x["n"] for x in st["ride"] if x["w"] in down and "goods" in x)
    return round(_clamp(0.15 + 0.1 * min(3, len(down)) + 0.6 * (wait / cap if cap else 0.0) + ride / 60.0), 4)


@_door(list)
def jobs(H, hive, caste, now=None):
    """The castes' open work at the ways, as chores.hive_jobs lists it: [{"job", "dev": None, "kw", "cell" (where the unit
    stands), "at" (what its hands are at), "k": "ways", "t" (since when), "w" (its weight)}]."""
    net = _net(hive)
    if net is None or not ECO.is_v2(hive) or caste not in ("wright", "drone"):
        return []
    now = float(H.now()) if now is None else float(now)
    st, out = _state(hive), []
    if caste == "drone":
        for did, sts in sorted(net.at_dev.items()):
            dev = (hive.get("devices") or {}).get("%s:%s" % (hive.get("id"), did))
            if dev is None or not _LG()._whole(dev.get("tray")):
                continue
            for w, s in sts:
                if s["arm"] == "hand" and s["stand"] and _moving(net, w) and not any(
                        x["dev"] == dev["id"] and "goods" not in x for x in st["ride"]):
                    cell = _cell(net.world(s["stand"]))
                    out.append({"job": "rack", "dev": None, "kw": {"cell": cell, "way": w.id, "tray": dev["id"]}, "cell": cell,
                                "at": _cell(net.world(s["p"])), "k": "ways", "t": now, "w": CHORES["rack"]["w"]})
                    break
        return out
    nd = need(hive)
    for wid, r in sorted(st["w"].items()):
        w = net.ways.get(wid)
        job = "unjam" if r["st"] != "run" or r["mis"] is not None else "grease" if r["wear"] >= GREASE_AT else None
        if w is None or job is None:
            continue
        at = r["at"] if r["at"] is not None else w.spots[0]
        got = _stand(w, at)
        if got is None:
            continue
        cell = _cell(net.world(got["stand"]))
        out.append({"job": job, "dev": None, "kw": {"cell": cell, "way": wid}, "cell": cell, "at": _cell(net.world(w.at(at))),
                    "k": "ways", "t": r["ts"] if r["ts"] is not None else now,
                    "w": CHORES["unjam"]["w"] + 0.6 * nd if job == "unjam" else CHORES["grease"]["w"] + 0.6 * _clamp(r["wear"])})
    return out


def _stand(w, s):
    """The station with a place to stand nearest metre s."""
    best = None
    p = w.at(s)
    for x in w.st:
        if x["stand"] is not None:
            d = math.dist(p[:3], x["p"])
            if best is None or d < best[0]:
                best = (d, x)
    return best[1] if best is not None else None


def _cell(p):
    return [int(math.floor(p[0] + 1e-6)), int(math.floor(p[1] + 1e-6)), int(math.floor(p[2] + 1e-6))]


@_door(False)
def do_job(H, hive, job, by, now=None, way=None, tray=None, **kw):
    """The work of jobs() done by one of the hive who stands there (chores.do has judged the hand and takes the resin)."""
    net, w, r = _way(hive, way)
    if w is None:
        return False
    now = float(H.now()) if now is None else float(now)
    if job == "unjam":
        return clear(H, hive, way, by)
    if job == "grease":
        if r["wear"] < GREASE_AT * 0.5:
            return False
        r["wear"] = 0.0
        _stat(hive, "greased")
        return True
    if job == "rack":
        dev = (hive.get("devices") or {}).get(tray)
        return dev is not None and load_tray(H, hive, dev, now, hand=True) == "ride"
    return False


# ====================================================================== the browser
def _entry(w, r, now, k):
    """[S, v0, v1, tau, st] as the browser reads it: metres round the way, and real seconds (k: clock seconds in one)."""
    kk = k if k > 0 else 0.0
    return [round(metres(r, now) % w.len, 2), round(speed(r, now) * kk, 3), round(r["v1"] * kk, 3),
            round(r["tau"] / kk, 2) if kk else 1.0, r["st"]]


@_door(None)
def msg(hive, only=None):
    """The `ways` message of a hive: every way (or `only` those), how full each store is, what rides where.  None for a v1
    hive or one without ways."""
    net = _net(hive)
    if net is None or hive.get("dead"):
        return None
    st, now = _state(hive), float(net.H.now())
    w = {i: _entry(net.ways[i], st["w"][i], now, net.scale) for i in net.ways if i in st["w"] and (only is None or i in only)}
    res = sorted({r for x in net.ways.values() for r, _ in x.mix})
    return {"t": "hollow", "kind": "ways", "hive": hive.get("id"), "w": w, "q": {r: _q(hive, r) for r in res},
            "ride": _ride_list(net, st, now)}


def _ride_list(net, st, now):
    rows = []
    try:
        eye = net.back(net.H.s.player.pos)
    except Exception:
        eye = None
    for x in st["ride"]:
        w = net.ways.get(x["w"])
        if w is None:
            continue
        S = metres(st["w"][w.id], now)
        p = w.at((x["k"] * w.pitch + S) % w.len)
        rows.append((math.dist(p[:3], eye) if eye else 0.0, x["id"],
                     [w.id, x["k"], x["res"], x["n"], 0 if _aboard(x, S) else round(max(0.1, x["S0"] - S), 1),
                      round(max(0.0, x["S1"] - S), 1)]))
    for g in st["gone"]:                                # (a rack somebody took from shows what is left on it)
        w = net.ways.get(g["w"])
        if w is None or any(x["w"] == g["w"] and x["k"] == g["k"] for x in st["ride"]) \
                or any(row[2][0] == g["w"] and row[2][1] == g["k"] for row in rows):
            continue
        ld = _shows(net, st, w, st["w"][w.id], g["k"], now)
        if ld["res"]:
            p = w.at((g["k"] * w.pitch + metres(st["w"][w.id], now)) % w.len)
            rows.append((math.dist(p[:3], eye) if eye else 0.0, 0, [w.id, g["k"], ld["res"], ld["n"], 0, 0]))
    rows.sort(key=lambda x: (x[0], x[1]))
    return [x[2] for x in rows[:RIDES_MSG]]


def _size(m):
    return len(json.dumps(m, separators=(",", ":")))


def _near_hive(H, hive):
    try:
        p = H.s.player.pos
        b = hive.get("extent") or hive.get("bounds")
        if not (isinstance(b, (list, tuple)) and len(b) >= 4):
            r = _fin(hive.get("r"), 80.0)
            b = (hive["x"] - r, hive["z"] - r, hive["x"] + r, hive["z"] + r)
        return b[0] - MSG_R <= p[0] <= b[2] + MSG_R and b[1] - MSG_R <= p[2] <= b[3] + MSG_R
    except Exception:
        return False


def tick(H, dt=0.05):
    """Every game tick (HollowManager.step): twice a real second the hives near the player are brought to now and what has
    changed is told: a speed, a state, a store's step, a ride; everything every RESYNC."""
    try:
        t = H.s.tick_n * 0.05
        last = getattr(H, "_ways_t", None)
        if last is not None and 0.0 <= t - last < MSG_EVERY:
            return
        H._ways_t = t
        for hive in list(H.hives.values()):
            if not _factory(hive) or hive.get("dead") or not _near_hive(H, hive):
                continue
            try:
                net = advance(H, hive)
                if net is not None:
                    _tell(H, hive, net, t)
            except Exception:
                errors.report("the Hollow: a hive's ways", who=hive.get("id"))
    except Exception:
        errors.report("the Hollow: the ways")


def _tell(H, hive, net, t):
    st = _state(hive)
    c = H.s.clock
    scale = 0.0 if getattr(c, "paused", False) else _fin(getattr(c, "scale", 1.0), 1.0)
    full = t - net.sent_t >= RESYNC or t < net.sent_t or abs(scale - net.scale) > 1e-6
    net.scale = scale
    if full:
        net.todo = set(net.ways)
        net.sent_t = t
    for i in net.ways:
        r = st["w"][i]
        key = (r["st"], r["v1"], r["tau"])
        if net.sent.get(i) != key:
            net.todo.add(i)
    now = float(H.now())
    q = {r: _q(hive, r) for r in {r for w in net.ways.values() for r, _ in w.mix}}
    sig = (tuple(sorted(q.items())), tuple((x["id"], x["n"], x["w"] in net.ways and _aboard(x, metres(st["w"][x["w"]], now))) for x in st["ride"]),
           tuple((g["w"], g["k"], g["n"]) for g in st["gone"]))
    if not net.todo and sig == net.sig:
        return
    m = msg(hive, only=())
    size = _size(m)
    while size > MSG_BYTES and m["ride"]:
        m["ride"].pop()
        size = _size(m)
    for i in sorted(net.todo, key=lambda i: (net.sent.get(i, ("",))[0] == st["w"][i]["st"], net.ways[i].i)):
        e = _entry(net.ways[i], st["w"][i], now, scale)
        k = _size({i: e})
        if size + k > MSG_BYTES:
            break                                       # (the rest half a second on)
        m["w"][i] = e
        size += k
        net.todo.discard(i)
        r = st["w"][i]
        net.sent[i] = (r["st"], r["v1"], r["tau"])
    net.sig = sig
    H.s.app.broadcast(m)


def hello(H, hive):
    """The browsers have (another) plan of this hive: everything is told afresh at the next tick."""
    net = bind(H, hive) if isinstance(hive, dict) else None
    if net is not None:
        net.sent, net.todo, net.sig, net.sent_t = {}, set(net.ways), None, -1e9


# ====================================================================== the women under the rails
QUIET = ("count", "listen", "endure", "watch", "watch_gems", "work", "walk", "silence", "drift", "numb", "calm", "hum", "cold",
         "whisper", "muffled")          # the modes of hers with room for it


def notice(H, n, hive, cm, now, mode=None, hush=0.0, dim=False):
    """What a woman makes of the way over her now: (feelings [(name, amount, why)], hope, line or None, thought or None), or
    None.  A way that stops or starts again in her hearing is felt once, whatever else; a word about the ways at most once
    in SAY_H game hours, and only of what is really there."""
    try:
        return _notice(H, n, hive, cm, float(now), mode, _fin(hush), bool(dim))
    except Exception:
        errors.report("the Hollow: a woman and the ways", who=getattr(n, "id", None))
        return None


def _notice(H, n, hive, cm, now, mode, hush, dim):
    if _net(hive) is None or now - _fin(cm.get("way_l"), -1e9) < 1.0:
        return None
    cm["way_l"] = round(now, 1)
    got = [e for e in near(H, n.pos, hive=hive) if e["m"] == "rack"]        # (the words are for racks)
    if not got:
        return None
    e = got[0]
    net, w, r = _way(hive, e["way"])
    going = r["v1"] > 0.0
    was = cm.get("way")
    was = was if isinstance(was, list) and len(was) == 4 else None
    S = metres(r, now)
    here = [w.id, going, round(S, 4), round(e["s"], 4)]     # (which, does it go, and from what metre on she counts, where)
    if was is None or was[0] != w.id or abs(_fin(was[3], 1e9) - e["s"]) > 1.0:
        cm["way"] = here
        return None                                     # (new to her: she has nothing to compare it with yet)
    since = now - _fin(cm.get("way_t"), -1e9)
    told = since >= SAY_H * GAME_HOUR and not dim
    own = hush >= 0.5                                   # (one who lives by the beat of the place)
    key, feels, hope, fmt = None, [], 0.0, {}
    if was[1] != going:
        cm["way"] = here
        if going:
            key = "start.own" if own else "start"
            feels = [("calm", 0.03, "the racks go again")] if own else [("sadness", 0.04, "the racks go again")]
            hope = 0.0 if own else -0.01
        else:
            key = "halt.own" if own else "halt"
            feels = [("surprise", 0.15, "the racks over me stopped")]
            feels.append(("anxiety", 0.08, "the racks over me stopped") if own else ("calm", 0.02, "the racks over me stopped"))
            hope = 0.0 if own else 0.02
    elif told and _parcel(net, hive, n, cm, now):
        key, hope = "parcel", 0.05
        feels = [("surprise", 0.1, "something came on the racks for us"), ("joy", 0.05, "something came on the racks for us")]
    elif told and mode in QUIET:
        key, fmt = _sees(net, hive, n, w, r, e, w.passed(was[3], _fin(was[2], S), S), now, mode)
        if key == "count.new":
            cm["way"], key = here, "count.idle"         # (too many: she begins again)
        if key in ("own", "kin"):
            feels = [("sadness", 0.1, "our things on their racks"), ("anger", 0.08, "our things on their racks")]
    if key is None:
        return None
    line = thought = None
    if told:
        cm["way_t"] = round(now, 1)
        line, thought = _words(H, n, key, fmt)
    return feels, hope, line, thought


def _sees(net, hive, n, w, r, e, went, now, mode):
    """What there is to say of a way that does what it did: (key of klines/ways.py, what fills it).  went: the racks
    that have gone by since she began to count, and how many of them before the last gap (Way.passed)."""
    if r["v1"] <= 0.0:
        return ("still", {})
    st = _state(hive)
    rng = net.H.s.npcs.rng if hasattr(net.H.s.npcs, "rng") else None
    roll = rng.random() if rng is not None else 0.5
    # what passes in the next breaths, in the order it comes
    S = metres(r, now)
    k0 = int(round((e["s"] - S) / w.pitch))
    row = [_shows(net, st, w, r, (k0 - j) % w.slots, now) for j in range(8)]
    if any(x["res"] == "hoard" and x["n"] > 0 for x in row):
        fam = n.d.get("family") if isinstance(n.d.get("family"), dict) else {}
        kin = set()
        for v in fam.values():
            kin.update(v if isinstance(v, (list, tuple)) else (v,))
        for it in hive.get("vault_q") or ():
            who = it.get("owner") if isinstance(it, dict) else None
            if who is not None and (who == n.id or who in kin):
                thing = (I.get(it.get("k")) or {}).get("name")
                if thing:
                    f = {"thing": str(thing).lower()}
                    if who == n.id:
                        return "own", f
                    name = (net.H.s.npcs.index.get(who) or {}).get("first")
                    if name:
                        return "kin", dict(f, kin=name)
        return "hoard", {}
    if r["st"] == "slow":
        return "slow", {}
    if mode in ("listen", "silence", "hum", "muffled", "drift") and roll > 0.45:
        return "listen", {}
    c, gap = went
    if c > COUNT_MAX:
        return "count.new", {}
    if c >= COUNT_MIN and roll < (0.8 if mode == "count" else 0.45):
        if gap and c - gap < 10 and roll < 0.25:
            return "count.gap", {"a": number(c).capitalize(), "b": number(c + 1), "gap": ordinal(gap)}
        return "count", {"a": number(c).capitalize(), "b": number(c + 1), "c": number(c + 2)}
    full = [x for x in row if x["res"] and x["n"] >= x["N"] * 0.6]
    if not any(x["n"] for x in row):
        return "bare", {}
    if full and "load." + full[0]["res"] in _table():
        return "load." + full[0]["res"], {}
    marks = _hall_marks(net, w)
    if len({h for _, h in marks}) > 1:
        ahead = sorted((w.ahead(e["s"], s), h) for s, h in marks)
        here = min(marks, key=lambda x: abs(x[0] - e["s"]))[1]
        to = next((h for _, h in ahead if h != here), None)
        if to is not None:
            return "where", {"to": _hall_name(to)}
    return "count.idle", {}


def _parcel(net, hive, n, cm, now):
    """Did a parcel come lately for the hall she is in (once each)?"""
    sent = _state(hive)["sent"]
    if not sent or now - sent[-1]["t"] > GAME_HOUR or cm.get("way_p") == sent[-1]["t"]:
        return False
    q = net.back(n.pos)
    b = ((net.plan.get("rooms") or {}).get(sent[-1]["hall"]) or {}).get("box")
    if not b or not (b[0] - 1 <= q[0] <= b[3] + 2 and b[1] - 1 <= q[1] <= b[4] + 2 and b[2] - 1 <= q[2] <= b[5] + 2):
        return False
    cm["way_p"] = sent[-1]["t"]
    return True


def _hall_name(key):
    try:
        from .hive2 import room_title
        t = str(room_title(key))
    except Exception:
        t = str(key).replace("_", " ")
    return t if t.lower().startswith("the ") else "the " + t


def _table():
    from .klines import ways as W
    return W.LINES


def _words(H, n, key, fmt):
    from . import captive_lines as CL
    from .klines import ways as W
    line = CL.fill(CL.choose_line(W.LINES, H.s.npcs, key, n), n, CL.NAMES, fmt) if key in W.LINES else None
    if line and "a" in fmt:                             # ("{a}. {b}." - each number begins a sentence of its own)
        line = re.sub(r"(?<=[^.]\. )[a-z]", lambda m: m.group().upper(), line)
    th = W.THOUGHTS.get(key)
    thought = CL.fill(CL.random.choice(th), n, CL.NAMES, fmt) if th else None
    return line, thought


ONES = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen",
        "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen")
TENS = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}


def number(n):
    n = int(n)
    if n < 20:
        return ONES[max(0, n)]
    if n >= 100:
        return "a hundred and " + number(n - 100) if n > 100 else "a hundred"
    return TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")


def ordinal(n):
    head, sep, last = number(n).rpartition("-")
    last = ORD.get(last) or (last[:-1] + "ieth" if last.endswith("y") else last + "th")
    return head + sep + last


@_door("")
def tell(H, hive, n):
    """What a held woman knows of the ways over her, for the language model that speaks for her: where they come from and go
    to, what they carry, whether they stand - all of it true.  "" where there are none."""
    got = near(H, n.pos, hive=hive)
    if not got:
        return ""
    e = got[0]
    net, w, r = _way(hive, e["way"])
    halls = list(dict.fromkeys(h for _, h in _hall_marks(net, w)))
    here = min(_hall_marks(net, w), key=lambda x: abs(x[0] - e["s"]), default=(0, None))[1]
    others = [h for h in halls if h != here]
    first, bare, still, slow = TOLD.get(w.m) or TOLD["rack"]
    out = " " + first
    if others:
        i = halls.index(here) if here in halls else 0
        ring = halls[i + 1:] + halls[:i]
        out += "; it comes from %s and goes on to %s" % (_hall_name(ring[-1]), _hall_name(ring[0])) if len(ring) > 1 \
            else "; it goes to %s and back" % _hall_name(ring[0])
    carries = [WORD[x] for x, _ in w.mix if x in WORD and _q(hive, x) > 0][:3]
    out += ", carrying %s." % " and ".join(carries) if carries else ", %s." % bare if w.mix else "."
    return out + (" " + still if r["v1"] <= 0.0 else " " + slow if r["st"] == "slow" else "")


# how each method of carrying looks to somebody held beside it: (what it is, with little on it, standing, slowed)
TOLD = {
    "rack": ("Over you an endless line of racks hangs from a rail like a spine", "and its racks hang nearly bare",
             "It has stopped, and it is very quiet.", "It goes slower than it did."),
    "hoist": ("Near you a chain as thick as an arm runs up through the decks and lifts crates on its hooks", "and most of its hooks are bare",
              "It has stopped, and its hooks hang still in the shaft.", "It climbs slower than it did."),
    "belt": ("Near you a raised belt runs past on ribs of bone", "and there is little on it",
             "It has stopped, and what lies on it lies still.", "It creeps slower than it did."),
    "rope": ("Over you buckets go by, one after the other, on a long rope", "and most of the buckets are empty",
             "It has stopped, and the buckets sway where they hang.", "It goes slower than it did."),
    "post": ("Along the wall near you runs a thin pipe, and something small rushes through it now and then", "and it is mostly silent",
             "Nothing goes through it now.", "What goes through it goes slower than it did."),
    "auger": ("Near you a great screw turns in its trough and pushes things uphill", "and its trough is nearly empty",
              "It has stopped turning.", "It turns slower than it did."),
    "lane": ("A worn groove in the floor near you is the road the crates are walked along", "and few come by",
             "Nothing walks there now.", "They walk slower than they did."),
    "bridge": ("Over you a girder spans the hall, with a grab that travels along it", "and the grab mostly hangs empty",
               "It stands still now.", "It moves slower than it did."),
    "stack": ("Near you a wall of bays holds what the hive has put by", "and most of its bays are empty",
              "Nothing is put in or taken out now.", "It is served slower than it was."),
}
WORD = {"haem": "flasks of blood", "ichor": "gold-green flasks", "gel": "canisters of the gel they feed you", "serum": "pale vials",
        "clotsilk": "bobbins", "silk": "reels of black silk", "plates": "shell plates", "lumen": "cells of cold light",
        "gems": "cut gems", "geodes": "raw stones", "salt": "salt", "resin": "lumps of amber", "bloom": "dark flasks",
        "designs": "slates", "tools": "tools", "medicine": "medicine", "food": "food", "crowns": "their crowns",
        "hoard": "things that belonged to people"}
