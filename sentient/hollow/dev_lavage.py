"""The Lavage Colonnade (docs/hollow-kinds/lavage.md; plan WP-D3.5, controls 4.1.6): a moving floor of black scales under
a row of ribbed arches (eight; four on the short lane of a large hive).  Newcomers walk it, four at a time, dressed exactly
as they are: the first arches breathe a warm, dry antiseptic vapour through their clothes, the last ones warm air.  Nothing
here is ever anything but dry.

One truth moves everything: proc["d"], the metres the floor has carried since it last stood empty.  Each walker has her own
zero on it (proc["w"][slot]["o"]), so she is d - o metres along; where she stands, which arch breathes on her, how clean she
has come, when she is out and what the browser draws all follow from it.  `advance` moves it in closed form, once for any
stretch of time, whoever asks first (the device's work, a woman's tick, her background turn): one step of a game day is the
same walk as a thousand steps of a second.

What a player can find out: the floor feels them.  One woman who digs in her heels stands all four still for three seconds;
a woman who faints stops it until she is lifted; a slack line shaft leaves it dead and they walk it on foot; vented, it
carries them through and out as they came in, and each of them knows it."""
import math

from ..core import errors
from ..core.rng import clamp
from . import background as BG
from . import devices as DV
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from .dev_basic import from_spec
from .dev_cradle import f_, has_caste, shown, unseen
from .devices import Kind, body_parts, hive_hand, register
from .panel import Alarm, Cos, Dial, Seq, Step, Verb
from .panel import Wd as W

GH = KS.GAME_HOUR
ROW = KS.SPECS["lavage"]

# ---- the walk, metres and clock seconds
PACE = 0.5                  # the floor at the hive's setting, m/s
FOOT = 0.35                 # with the line shaft slack they walk it on foot, no faster than the woman before them
TORQUE_MIN = 0.3            # below it the shaft no longer turns the floor
GAP = 2.0                   # the least between two walkers
FLOOR = 0.085                     # m the moving floor's upper side lies over the deck
EDGE = 0.4, 0.25                  # ... and off its edge a stride down to the deck: this far out she stands on it, over this much
BED_X, BED_Z = 0.5, 0.45          # the floor's own edges: half its width, and how far behind the entry its lip lies
OUT_X = 1.1                       # m off the lane's middle: where they stand aside
CLEAR = 1.6                 # metres past the last pillars where the nearest place to step off is (its ribs stand 0.6 past them)
WAIT_X = {"long": 1.1, "short": 1.5}      # how far to a side they wait: the short lane's first ribs stand by the entry
ROUND = 0.4                 # ... and there they step round them, this far back
ASIDE = 1.2                 # off the last scale, a step to the side: out of the next one's way
SPARE = 6.0                 # clock seconds a session has over the walk itself
NOBODY = -99.0              # a free place's zero, as the tile shows it
# ---- the arches: (pillars of the lane, how many of them breathe vapour) by the length of the path
ARCHES = {"long": (tuple(range(3, 18, 2)), 5), "short": (tuple(range(1, 8, 2)), 3)}
HALF = 1.0                  # an arch reaches one metre to either side of its pillars
# ---- what a pass does
CLEAN = 0.55                # hygiene a whole pass gives ...
CLEAN_CAP = 0.95            # ... never past this
INFECT = 0.1                # and what it takes off an infection in every part a device may touch
WASHED = 0.5                # the share of a pass from which she counts as clean: her words, and where the hive sends her
VAP_HIVE, VAP_LIM = 35.0, 38.0      # the vapour's warmth: the hive's, and as warm as a hand on the dial makes it
WORK_E = 0.009              # body energy a game hour of this slow walk (the panel's honest estimate)
# ---- her will on it
STOP_K = 0.2                # a full `stop` flag costs the floor a fifth of its pace: three seconds in every fifteen
STOP_S = 3.0
STOP_CYCLE = STOP_S / STOP_K
STOP_BG = 0.1               # (the row's bg: a walker out of the world)
CON_MIN = 0.6               # under this she is not walking: the floor stands and the loop goes slack
UNSEEN_H = {c["job"]: (c["unseen_h"], c["caste"]) for c in ROW["chores"]}
FRESH = {"id": None, "o": 0.0, "q": 0.0, "a": 0.0, "out": None, "arch": 0}


def _frac(v):
    return clamp(f_(v))


def _num(v):
    """Is it a finite number (junk in a save heals: it never raises)?"""
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _curve(pillars, vap):
    a, b = max(0.0, pillars[0] - HALF), pillars[vap - 1] + HALF
    return [[k, round(clamp((k - a) / (b - a)), 3)] for k in range(0, pillars[-1] + 2)]


CURVES = {len(pil): _curve(pil, vap) for pil, vap in ARCHES.values()}      # (how much of a pass she has had, metre by metre)


@register
@from_spec
class Lavage(Kind):
    """Four walkers on a moving floor, a loop from the overhead rail round each right wrist."""
    kind = "lavage"
    _memo = None                # (what the device itself shows, worked out once a message: never saved)

    # ================================================================================================ the lane
    @staticmethod
    def lane(dev):
        """(pillars, vapour arches, cells) of this colonnade."""
        n = len(dev.get("path") or ()) or 20
        pillars, vap = ARCHES["short" if dev.get("var") == "short" or n < 15 else "long"]
        return pillars, vap, n

    @classmethod
    def is_short(cls, dev):
        return len(cls.lane(dev)[0]) < 8

    @classmethod
    def off_at(cls, dev, slot):
        """Metres along at which the woman of `slot` steps off, clear of the last ribs: two rows of two past the long
        lane; past the short one a single file, all to the left (the Lull Censer's console is worked from the right)."""
        row = 3 - (int(slot) & 3) if cls.is_short(dev) else 1 - ((int(slot) >> 1) & 1)
        return cls.lane(dev)[0][-1] + CLEAR + row

    @classmethod
    def through(cls, dev, p):
        """The share 0..1 of the vapour she has walked through at p metres: every vapour arch gives the same."""
        pillars, vap, _ = cls.lane(dev)
        a, b = max(0.0, pillars[0] - HALF), pillars[vap - 1] + HALF
        return clamp((p - a) / (b - a))

    @classmethod
    def arch_at(cls, dev, p):
        """Which arch she is under at p metres: 1..8 (1..4 on the short lane), 0 before the first, -1 past the last."""
        pillars = cls.lane(dev)[0]
        if p < pillars[0] - HALF:
            return 0
        if p >= pillars[-1] + HALF:
            return -1
        return 1 + min(len(pillars) - 1, int((p - pillars[0] + HALF) / 2.0))

    @staticmethod
    def side(slot):
        return -1.0 if int(slot) % 2 == 0 else 1.0

    @staticmethod
    def height(x, back):
        """How high her soles are at a place: x metres off the lane's middle, `back` behind its entry.  The moving floor's
        height as long as either foot of a broad woman can still be over it, and from there a stride down to the deck's."""
        d = max(abs(x) - BED_X, back - BED_Z)
        k = clamp((EDGE[0] - d) / EDGE[1])
        return FLOOR * k * k * (3.0 - 2.0 * k)

    @classmethod
    def stand_at(cls, dev, slot, p):
        """(across, along, turn, up) of the woman of `slot` at p metres, in the lane's own frame: across to her right,
        along the way the floor runs, turn in radians to her left, up the height her soles are at (the deck's, or the
        moving floor's: `height`, by the place she is at).  Waiting (p < 0) she stands beside the entry, and steps on over
        the floor's edge (the row behind comes round over its lip); walking she keeps to the lane's middle (the pillars
        leave a metre between them); past the last arch she steps aside.  The browser's slotFrame is this same formula
        (kind_lavage.js laneAt)."""
        s, row = cls.side(slot), (int(slot) >> 1) & 1
        off, short = cls.off_at(dev, slot), cls.is_short(dev)
        if p < 0.0:
            k = min(1.0, -p / 1.2)
            x = WAIT_X["short" if short else "long"] * (k * k if row else k)
            back = k if row else ROUND * 4.0 * k * (1.0 - k) if short else 0.0
            return s * x, -back, 0.0, cls.height(x, back)
        if p <= off:
            return 0.0, p, 0.0, FLOOR
        k = min(1.0, (p - off) / ASIDE)
        s = -1.0 if short else s
        return s * OUT_X * k, off, s * 0.5 * math.pi * k, cls.height(OUT_X * k, -off)

    def body_at(self, dev, slot, n=None):
        """Where she is now on the floor (a free place: beside the entry, where its next walker waits)."""
        w = self.walker(dev, slot)
        p = self.along(dev, slot) if w is not None else -2.0
        x, z, turn, up = self.stand_at(dev, slot, p)
        f = int(dev.get("f", 0) or 0) & 3
        dx, dz = DV.DIRS[f]
        a = dev["a"]
        return ([a[0] + 0.5 + dx * z - dz * x, a[1] + up, a[2] + 0.5 + dz * z + dx * x],
                DV.yaw_of(f) + turn)

    # ================================================================================================ its state
    def st0(self, dev):
        return {"d": 0.0, "v": 0.0, "o": [NOBODY] * int(dev.get("slots", self.slots) or self.slots), "vap": 0.35, "ht": 0.6,
                "vw": 0.0, "jam": False, "n": 0}

    @staticmethod
    def walker(dev, slot):
        """The walk record of the woman now in `slot`, or None."""
        ws = (dev.get("proc") or {}).get("w")
        occ = dev.get("occ") or ()
        if not isinstance(ws, list) or not (0 <= slot < len(ws)) or not (slot < len(occ)):
            return None
        w = ws[slot]
        return w if isinstance(w, dict) and w.get("id") and w["id"] == occ[slot] else None

    def along(self, dev, slot):
        """How many metres along she is (negative: waiting her turn beside the entry)."""
        w = self.walker(dev, slot)
        return f_((dev.get("proc") or {}).get("d")) - f_(w.get("o")) if w is not None else 0.0

    def goal(self, dev, slot):
        return self.off_at(dev, slot) + ASIDE

    def out(self, dev, slot):
        w = self.walker(dev, slot)
        return w is not None and w.get("out") is not None

    # ---------------------------------------------------------------------------------------- what moves the floor
    @staticmethod
    def torque(hive, dev):
        if not ECO.is_v2(hive):
            return 1.0
        return _frac((hive["eco"].get("line") or {}).get("torque"))

    @staticmethod
    def why(dev):
        """What holds the machine, or None: broken, jam, halt (a hand on it, or a stop from anywhere), vent (its vapour
        let out; the floor still turns)."""
        pr, st = dev.get("proc") or {}, dev.get("st") or {}
        if dev.get("broken"):
            return "broken"
        if dev.get("jam") or st.get("jam"):
            return "jam"
        if pr.get("halt"):
            return "halt"
        if st.get("on", True) is False or dev.get("on", True) is False:
            return "vent" if pr.get("vent") else "halt"
        return None

    def powered(self, hive, dev):
        """What the deck's power lets the arches do, 0..1."""
        return clamp(ECO.power_factor(hive, dev))

    def breath(self, hive, dev):
        """(vapour, warm air) as the arches breathe now, 0..1 each."""
        why = self.why(dev)
        pf = 0.0 if why == "broken" else self.powered(hive, dev)
        return (0.0 if why == "vent" else pf), pf * clamp(f_(P.dial(dev, "air"), 0.6))

    @staticmethod
    def warmer(dev):
        """How much warmer than the hive's own a hand has made the vapour, 0..1: softer in the nose, more of a comfort."""
        return clamp((f_(P.dial(dev, "vap"), VAP_HIVE) - VAP_HIVE) / (VAP_LIM - VAP_HIVE))

    def pace(self, hive, dev):
        """(m a clock second, "floor" | "foot" | None): the floor's, before anyone's will."""
        why = self.why(dev)
        if why in ("broken", "jam", "halt"):
            return 0.0, None
        if self.torque(hive, dev) < TORQUE_MIN or self.powered(hive, dev) <= 0.0:
            return FOOT, "foot"
        return clamp(f_(P.dial(dev, "floor"), PACE), 0.0, 0.6), "floor"

    def _sync(self, dev, now):
        """The walk records against the places, junk healed: whoever has gone is dropped; [(when, slot, what of the pass she
        had already)] of those who are on the lane without a record yet, in the order they came."""
        pr = dev.get("proc")
        if not isinstance(pr, dict):
            pr = dev["proc"] = {}
        occ = dev.get("occ") or []
        ws = pr.get("w")
        if not isinstance(ws, list) or len(ws) != len(occ):
            ws = pr["w"] = [None] * len(occ)
        lost = not _num(pr.get("d"))                    # (nobody's zero means anything without it: they join anew)
        if lost:
            pr["d"] = 0.0
        if not _num(pr.get("t")) or pr["t"] > now + 1.0:
            pr["t"] = now
        had = {}
        for i, nid in enumerate(occ):
            w = ws[i]
            if w is None:
                continue
            if not isinstance(w, dict) or not nid or w.get("id") != nid:
                ws[i] = None
                continue
            for k in ("q", "a"):
                w[k] = clamp(f_(w.get(k)))
            if not _num(w.get("out")):
                w["out"] = None
            if not isinstance(w.get("arch"), int):
                w["arch"] = 0
            if lost or not _num(w.get("o")):
                had[i], ws[i] = (w["q"], w["a"]), None
        came = pr.get("in") if isinstance(pr.get("in"), dict) else {}
        return sorted((clamp(f_(came.get(str(i)), now), pr["t"], now), i, had.get(i, (0.0, 0.0)))
                      for i, nid in enumerate(occ) if nid and ws[i] is None)

    def _join(self, dev, slot, had):
        """She steps up to the lane: her zero is behind whoever is still near the entry."""
        pr = dev["proc"]
        ws = pr["w"]
        if not any(ws):
            pr["d"] = 0.0                               # (an empty floor counts from nothing again)
        ws[slot] = dict(FRESH, id=dev["occ"][slot], o=round(self._zero(pr, ws), 4), q=had[0], a=had[1])
        if isinstance(pr.get("in"), dict):
            pr["in"].pop(str(slot), None)

    @staticmethod
    def _zero(pr, ws):
        last = [f_(w.get("o")) for w in ws if isinstance(w, dict) and w.get("out") is None]
        return max([f_(pr.get("d"))] + [o + GAP for o in last])

    def _stops(self, H, dev, dtc, will):
        """(the share of dtc the floor runs, down): each walker's `stop` holds it three seconds in fifteen, one who is
        down holds it until she is lifted."""
        active = H.s.npcs.active
        down = False
        for i, nid in enumerate(dev.get("occ") or ()):
            if not nid or self.out(dev, i):
                continue
            n = active.get(nid)
            b = getattr(n, "body", None)
            if b is not None and (getattr(b, "unconscious", False) or f_(getattr(b, "consciousness", 1.0), 1.0) < CON_MIN):
                down = True
        if down:
            return 0.0, True
        pr = dev["proc"]
        if will < 0.5 or dtc > STOP_S:
            return 1.0 - STOP_K * will, False           # (a faint will, or a long step: the same share, evenly)
        c0 = f_(pr.get("hc"), STOP_CYCLE - STOP_S - 1.0)
        c1 = c0 + dtc
        at = STOP_CYCLE - STOP_S
        still = max(0.0, min(c1, STOP_CYCLE) - max(c0, at)) * min(1.0, will)
        pr["hc"] = c1 - STOP_CYCLE if c1 >= STOP_CYCLE else c1
        return (1.0 - still / dtc) if dtc > 0 else 1.0, False

    def advance(self, H, hive, dev, now):
        """The floor up to clock time `now` (once for any stretch, whoever asks): its metres, what of the vapour each
        walker has had, who is out and when.  Whoever came in between is met at her own moment: the floor runs to it,
        she joins, it runs on.  `_run` reads the `stop` flag."""
        for at, i, had in self._sync(dev, now):
            self._run(H, hive, dev, at)
            self._join(dev, i, had)
        self._run(H, hive, dev, now)

    def _run(self, H, hive, dev, now):
        """The floor from where it stood up to `now`, nobody new on it: in closed form."""
        pr = dev["proc"]
        t0 = pr["t"]
        dtc = now - t0
        if dtc <= 0.0:
            return
        pr["t"] = now
        ws = pr["w"]
        walking = [i for i, w in enumerate(ws) if isinstance(w, dict) and w.get("out") is None]
        if not walking:
            pr["v"] = 0.0
            pr["how"] = None
            return
        v, how = self.pace(hive, dev)
        will = 0.0
        for i in walking:
            n = H.s.npcs.active.get((dev.get("occ") or ())[i])
            ah = (n.d.get("ahold") or {}) if n is not None else None          # (out of the world: her background share)
            will = max(will, KS.will(ah, "stop", STOP_BG))
        run, down = self._stops(H, dev, dtc, will) if v > 0.0 else (0.0, False)
        v *= run
        pr["how"], pr["down"] = how, down
        d0 = pr["d"]
        end = max(f_(ws[i]["o"]) + self.goal(dev, i) for i in walking)
        d1 = min(d0 + v * dtc, max(d0, end))
        vap = self.breath(hive, dev)[0]
        for i in walking:
            w = ws[i]
            p0, p1 = d0 - w["o"], d1 - w["o"]
            w["q"] = min(1.0, w["q"] + vap * (self.through(dev, p1) - self.through(dev, p0)))
            g = self.goal(dev, i)
            if p1 >= g - 1e-6:
                w["out"] = t0 + (max(0.0, w["o"] + g - d0) / v if v > 0.0 else 0.0)
        pr["d"] = d1
        pr["v"] = v if d1 < end - 1e-9 else 0.0

    # ================================================================================================ her session
    def session_s(self, H, hive, dev, slot, med):
        """The walk from where she joins the line to the step aside (clock s), at the pace the hive gives it now - its own,
        or a walk on foot with the shaft slack; never the player's dial - with one of them digging in her heels all the
        way, and a little over.  Whoever is out sooner is let off then (tick, bg).  The framework asks this at the moment
        it puts her in: the floor is brought up to it, so the line she joins is the one there is, and the moment is kept
        for her joining (a woman put in out of the world is met by the floor only at its next turn)."""
        now = H.now()
        self.advance(H, hive, dev, now)
        pr = dev["proc"]
        if self.walker(dev, slot) is None:
            if not isinstance(pr.get("in"), dict):
                pr["in"] = {}
            pr["in"][str(slot)] = round(f_(now), 3)
        ws = [w for i, w in enumerate(pr["w"]) if i != slot and isinstance(w, dict) and w.get("out") is None]
        wait = max(0.0, self._zero(pr, ws) - pr["d"]) if ws else 0.0
        pace = FOOT if self.pace(hive, dev)[1] == "foot" else PACE
        return (wait + self.goal(dev, slot)) / (pace * (1.0 - STOP_K)) + SPARE

    def exit_t(self, H, hive, dev, slot, n, sm):
        """When she will be off it at the pace the floor has now (None: it stands; the clock alone ends it)."""
        if self.out(dev, slot):
            return H.now()
        v = self.pace(hive, dev)[0]
        if v <= 0.0 or self.walker(dev, slot) is None:
            return None
        return H.now() + max(0.0, self.goal(dev, slot) - self.along(dev, slot)) / v

    @staticmethod
    def _end(H, nid, t):
        DV.lower_end(H, nid, math.floor(t * 10.0) / 10.0)      # (never a tenth later than the finish it stands for)

    def keep_ends(self, H, hive, dev, only=None):
        """Before anything that slows or stops the floor: each session's end lowered to the finish it had."""
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid and (only is None or i == only):
                t = self.exit_t(H, hive, dev, i, None, None)
                if t is not None:
                    self._end(H, nid, t)

    def scale_session(self, H, hive, dev, slot, p, old, new):
        """The dial `floor` has turned: she is let off when the old pace would have let her off."""
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid and not self.out(dev, i) and f_(old) > 0.0 and self.pace(hive, dev)[1] == "floor":
                self._end(H, nid, H.now() + max(0.0, self.goal(dev, i) - self.along(dev, i)) / f_(old))

    def exposure(self, H, hive, dev, slot, n, sm):
        """What the walk still takes of her in the next game hour, or up to her exit: a little strength, and the heat of
        any air over 40 C (the player's dial never gets there)."""
        secs = min(GH, P.horizon_s(H, hive, dev, slot, self, n, sm))
        run = 1.0 if self.pace(hive, dev)[0] > 0.0 and not self.out(dev, slot) else 0.0
        air = PM.lavage_air_c(P.dial(dev, "air"))
        return {"energy": WORK_E * run * secs / GH, "heat": max(0.0, air - 40.0) / 5.0 * run * secs / GH}

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self.advance(H, hive, dev, now)
        ah.update(done=False)
        self._place(dev, slot, ah)
        self._sense(hive, dev, slot, ah)
        self._publish(hive, dev)

    def _place(self, dev, slot, ah):
        p, yaw = self.body_at(dev, slot)
        ah["at"] = [round(v, 3) for v in p]
        ah["yaw"] = round(yaw, 4)

    def _sense(self, hive, dev, slot, ah):
        """What she can feel of the machine now, for her words and her body: what the arch over her breathes (in: "vapour",
        "warm", "air" - it breathes, and nothing is in it - or None), and the floor under her (fl: "wait", "aside",
        "down" - somebody lies on it -, "still", "foot", "go")."""
        p, pr = self.along(dev, slot), dev.get("proc") or {}
        arch, vap = self.arch_at(dev, p), self.lane(dev)[1]
        vapour, warm = self.breath(hive, dev)
        out = self.out(dev, slot)
        if arch <= 0 or out:
            ah["in"] = None
        elif arch > vap:
            ah["in"] = "warm" if warm > 0.1 else None
        else:
            ah["in"] = "vapour" if vapour > 0.2 else "air" if self.why(dev) == "vent" else None
        ah["fl"] = "aside" if out else "wait" if p <= 0.0 else \
            ("down" if pr.get("down") else "still") if f_(pr.get("v")) <= 1e-6 else "foot" if pr.get("how") == "foot" else "go"
        return arch, vap, vapour, warm

    @staticmethod
    def _washed(hive, nid, w):
        """The Cantor's exit "washed" reads the hive's notes on her - the one thing of hers it sees near and far alike - for
        as long as she still stands here clean (w None: she has gone)."""
        if not ECO.is_v2(hive) or not isinstance(nid, str):
            return
        notes = hive.get("notes")
        if w is not None and w.get("q", 0.0) >= WASHED:
            if not isinstance(notes, dict):
                notes = hive["notes"] = {}
            if not isinstance(notes.get(nid), dict):
                notes[nid] = {}
            notes[nid]["washed"] = 1
        elif isinstance(notes, dict) and isinstance(notes.get(nid), dict) and "washed" in notes[nid]:
            del notes[nid]["washed"]
            if not notes[nid]:
                del notes[nid]

    def _give(self, w, b):
        """What of the pass she has had and not yet been given, onto her body (a live one or a saved record's)."""
        k = f_(w.get("q")) - f_(w.get("a"))
        if k <= 0.0 or b is None:
            return
        w["a"] = w["q"]
        rec = isinstance(b, dict)
        h = f_(b.get("hygiene") if rec else getattr(b, "hygiene", None), 0.9)
        new = max(h, min(CLEAN_CAP, h + CLEAN * k))
        if rec:
            b["hygiene"] = round(new, 4)
        else:
            b.hygiene = new
        for _, part in body_parts(b):
            if f_(part.get("infect")) > 0.0:
                part["infect"] = max(0.0, f_(part["infect"]) - INFECT * k)

    @staticmethod
    def _keep(w, b):
        """Nothing settles on her while the arches breathe on her: she steps off as clean as they made her."""
        if f_(w.get("a")) <= 0.0:
            return
        w["h"] = max(f_(w.get("h")), f_(b.hygiene))
        b.hygiene = w["h"]

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        self.advance(H, hive, dev, now)
        w = self.walker(dev, slot)
        if w is None:
            return []
        self._give(w, n.body)
        self._keep(w, n.body)
        self._place(dev, slot, ah)
        ev, pr = [], dev["proc"]
        p = self.along(dev, slot)
        arch, vap, vapour, warm = self._sense(hive, dev, slot, ah)
        if p > 0.0 and not ah.get("loop"):
            ah["loop"] = True
            ev.append("loop")
        if arch != w["arch"]:
            old, w["arch"] = w["arch"], arch
            if 0 < arch <= vap and arch % 2 == 1 and vapour > 0.2:
                ev.append("vapour")                     # (the first, the third, the fifth: not every breath is worth a word)
            elif arch > vap and 0 <= old <= vap and warm > 0.1:
                ev.append("warm")
        still = pr.get("v", 0.0) <= 1e-6 or (pr.get("v", 0.0) < 0.6 * self.pace(hive, dev)[0])
        if w.get("out") is None and p > 0.0:
            if still and not ah.get("still"):
                ev.append("still")
                H.devices.log(dev, "still", name=self._first(H, n))
            ah["still"] = bool(still)
            if pr.get("how") == "foot" and not pr.get("foot"):
                pr["foot"] = True
                H.devices.log(dev, "foot")
        if w.get("out") is not None and not ah.get("done"):
            ah["done"], ah["clean"] = True, w["q"] >= WASHED
            ev.append("out" if ah["clean"] else "unwashed")
            self._washed(hive, n.id, w)
            self._passed(H, dev, n, n.body.hygiene)
            DV.lower_end(H, n.id, now)
        return ev

    @staticmethod
    def _first(H, n):
        return str(n.d.get("first") or n.d.get("name") or "someone").split()[0]

    def _passed(self, H, dev, n, h):
        H.devices.log(dev, "pass", name=self._first(H, n), h="%.2f" % f_(h))

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her session is over, or her body asks for rest: nothing more is breathed on her; the floor may still carry her
        the last steps out of the next one's way."""
        self.advance(H, hive, dev, now)
        if self.walker(dev, slot) is not None:
            self._place(dev, slot, ah)
            self._sense(hive, dev, slot, ah)
        return []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        super().catch_up(H, hive, dev, slot, n, ah, dtc, now)
        self.advance(H, hive, dev, now)
        w = self.walker(dev, slot)
        if w is not None:
            self._give(w, n.body)
            self._place(dev, slot, ah)
            self._sense(hive, dev, slot, ah)

    # ---- out of the world: the same floor; her body waits in her record until her session ends
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        self.advance(H, hive, dev, now)
        w = self.walker(dev, slot)
        if w is not None and w.get("out") is not None and not w.get("told"):
            w["told"] = True
            DV.lower_end(H, nid, w["out"])

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        """Her session's end: what she has walked through is hers, and past the last arch the pass is done though she has
        not stepped aside yet.  Out of the world nothing is read or written for it: the place keeps it, and it goes to
        her record once she is off (on_free)."""
        w = self.walker(dev, slot)
        if w is None:
            return
        if w.get("out") is None and self.arch_at(dev, self.along(dev, slot)) < 0:
            w["out"] = now
        if n is not None:
            self._give(w, n.body)
        self._washed(hive, nid, w)

    @staticmethod
    def _owed(dev):
        """{her id: the share of a pass she walked out of the world and does not have on her body yet}, junk dropped."""
        pr = dev.setdefault("proc", {})
        owe = pr.get("owe")
        if not isinstance(owe, dict):
            if owe is not None:
                pr.pop("owe")
            return {}
        for nid in [x for x in owe if not isinstance(x, str) or not _num(owe[x]) or owe[x] <= 0.0]:
            del owe[nid]
        if not owe:
            pr.pop("owe")
        return owe

    def _settle(self, H, hive, dev):
        """What she walked through out of the world goes to her: onto her body when she is in the world again, else into her
        record, by the background's I/O queue (one read and one write inside the beat's budget).  The debt stands in the
        machine until one of the two has paid it, however long that is - or until she is dead or gone."""
        owe = self._owed(dev)
        for nid in list(owe):
            n, sm = H.s.npcs.active.get(nid), H.s.npcs.index.get(nid)
            if n is not None:
                self._give({"q": owe.pop(nid), "a": 0.0}, n.body)
            elif sm is None or not sm.get("alive"):
                del owe[nid]
            else:
                BG.io(H, hive, ("lavage", dev.get("id"), nid), self._book, H, dev.get("id"), nid, prio=0)
        self._owed(dev)

    def _book(self, H, did, nid):
        """The queue's turn: her record read, given what she is owed, written.  -> (reads, writes)."""
        dev = H.devices.get(did)[1]
        owe = self._owed(dev) if dev is not None else {}
        if nid not in owe or nid in H.s.npcs.active:
            return 0, 0                                 # (paid, or she is here: _settle's next turn)
        rec = H.s.npcs.load_record(nid)
        k = owe.pop(nid)
        self._owed(dev)
        if rec is None or not isinstance(rec.get("body"), dict):
            return 1, 0
        self._give({"q": k, "a": 0.0}, rec["body"])
        H.s.npcs._write(rec)
        return 1, 1

    def _last_steps(self, H, hive, dev, slot, nid):
        """The floor up to the moment she is let off: her place is empty by now, and without her in it what she walked since
        its last turn (a whole beat, out of the world) would be nobody's."""
        occ = dev.get("occ") or []
        if not (0 <= slot < len(occ)) or occ[slot] not in (None, nid):
            return
        was, occ[slot] = occ[slot], nid
        try:
            self.advance(H, hive, dev, H.now())
        finally:
            occ[slot] = was

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        """She is off the floor by whatever way: her loop slides back along the rail.  Out of the world, what she had walked
        through is owed her (her record is in other hands just now)."""
        self._washed(hive, nid, None)
        ws = (dev.get("proc") or {}).get("w")
        if not isinstance(ws, list) or not (0 <= slot < len(ws)):
            return
        self._last_steps(H, hive, dev, slot, nid)
        ws = dev["proc"]["w"]
        w, ws[slot] = ws[slot], None
        if isinstance(w, dict) and w.get("id") == nid and how not in ("death", "gone") and f_(w.get("q")) > f_(w.get("a")):
            if n is not None:
                self._give(w, n.body)
            else:
                self._owed(dev)
                owe = dev["proc"].setdefault("owe", {})
                owe[nid] = round(min(1.0, f_(owe.get(nid)) + f_(w.get("q")) - f_(w.get("a"))), 4)
        if not any(ws):
            dev["proc"].update(d=0.0, v=0.0)
        self._publish(hive, dev)

    # ================================================================================================ the machine
    def _publish(self, hive, dev):
        """The tile's state from the floor."""
        st, pr = dev.setdefault("st", {}), dev.get("proc") or {}
        occ, ws = dev.get("occ") or [], pr.get("w") or []
        vap, ht = self.breath(hive, dev)
        n = sum(1 for o in occ if o)
        st["d"] = round(f_(pr.get("d")), 3)
        st["v"] = round(f_(pr.get("v")), 3) if n else 0.0
        st["o"] = [round(f_(ws[i].get("o")), 2) if i < len(ws) and isinstance(ws[i], dict) and occ[i] else NOBODY
                   for i in range(len(occ))]
        st["vap"] = round(vap * (1.0 if n else 0.35), 3)
        st["ht"] = round(ht, 3)
        st["vw"] = round(self.warmer(dev), 3)
        st["jam"] = bool(st.get("jam") or dev.get("jam"))
        st["n"] = n

    def work(self, H, hive, dev, dtc, now):
        if not isinstance(dev.get("proc"), dict):
            dev["proc"] = {}
        dev["proc"].setdefault("t", now - max(0.0, dtc))
        self.advance(H, hive, dev, now)
        self._settle(H, hive, dev)
        for i, nid in enumerate(dev.get("occ") or ()):
            if self.out(dev, i):
                self._washed(hive, nid, dev["proc"]["w"][i])
        pr, why = dev["proc"], self.why(dev)
        if pr.get("how") != "foot":
            pr.pop("foot", None)
        job = "unjam" if why == "jam" else "restart" if (dev.get("st") or {}).get("on", True) is False else None
        if job is None or why == "broken":
            pr.pop("held_t", None)
        else:
            if not _num(pr.get("held_t")):
                pr["held_t"] = round(now - dtc, 1)
            hours, castes = UNSEEN_H[job]
            if now - pr["held_t"] >= hours * GH and unseen(H, dev) and any(has_caste(H, hive, c) for c in castes):
                getattr(self, job)(H, hive, dev, "hive", push=False)
        self._publish(hive, dev)
        return shown(dev, ROW["st"])

    def _start(self, H, hive, dev, by, push):
        ECO.resume(dev, by, hive=hive)
        pr = dev.setdefault("proc", {})
        for k in ("halt", "vent", "held_t"):
            pr.pop(k, None)
        self._publish(hive, dev)
        if push:
            H.devices.touch(dev, now=True)
        return True

    def restart(self, H, hive, dev, by=None, push=True):
        """The restart chore's hand on the drive housing (a Wright's, a Keeper's, the hive's unseen one): the floor turns,
        the vapour glands are filled again.  A jam is not its to clear."""
        try:
            if not hive_hand(H, hive, by) or self.why(dev) not in ("halt", "vent"):
                return False
            return self._start(H, hive, dev, by, push)
        except Exception:
            errors.report("a Hollow device: restarting the lavage", who=(dev or {}).get("id"))
            return False

    def unjam(self, H, hive, dev, by=None, push=True):
        """The unjam chore: the wedged scale lifted out and the floor started."""
        try:
            if not hive_hand(H, hive, by) or self.why(dev) != "jam":
                return False
            return self._start(H, hive, dev, by, push)
        except Exception:
            errors.report("a Hollow device: unjamming the lavage", who=(dev or {}).get("id"))
            return False

    # ================================================================================================ her mind
    # (no snap of its own: her steps, the vapour and the warm air on her are the browser's to reckon from the floor it runs
    # between two messages - kind_lavage.js hx - and a snapshot's key would win over it)

    def scores(self, c, d, cm, now):
        """Walking is what the floor asks and most give it; the proud dig in, the quick count, two in step whisper."""
        near = [f for f in c["fel"] if f[1] <= 3.2]
        return {"walk": 0.42 + 0.25 * c["disciplined"] + 0.15 * c["calm"] + 0.2 * c["tired"] - 0.15 * c["Ag"],
                "stop": 0.72 * d["resist"] - 0.4 * c["tired"] - 0.05,
                "count": 0.12 + 0.4 * c["intellectual"] + 0.3 * c["curious"] - 0.4 * c["F"],
                "whisper": 0.4 + 0.35 * c["outgoing"] + 0.2 * c["kind"] + 0.3 * c["ties"][1] - 0.2 * c["shy"] if near else -1.0,
                "endure": 0.65 * d["endure"], "panic": d["panic"]}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """The arches on her feelings: the vapour a small dry discomfort (less of one the warmer it is), the warm ones a
        comfort she may resent; vented arches do nothing to her; out and aside, the fear of the first minutes goes down."""
        hive, dev = H.devices.get(ah.get("dev"))
        if dev is None:
            return
        where, at = (hive or {}).get("name"), ah.get("in")
        if at == "warm":
            n.mind.approach("contentment", 0.22, 0.02, None, "warm air, and nothing asked of me but walking", where, now)
        elif at == "vapour":
            n.mind.approach("discomfort", 0.16 - 0.08 * self.warmer(dev), 0.02, None,
                            "a dry warmth in my nose and between the threads of my clothes", where, now)
        elif self.arch_at(dev, self.along(dev, ah.get("slot", 0))) < 0:
            n.mind.approach("fear", min(0.45, c["F"]), 0.02, None, "it is behind me now, whatever it was for", where, now)

    def body_text(self, n, now):
        """What it is doing to her body now, for the persona: the arch over her, and the floor under her."""
        ah = n.d.get("ahold") or {}
        if ah.get("done"):
            if not ah.get("clean", True):
                return "You stand aside at the end of the lane exactly as you went in: nothing in those arches did anything to you."
            return "You stand aside at the end of the lane, dry and clean, your clothes warm and smelling of nothing at all."
        fl = ah.get("fl")
        if fl == "wait":
            return "You stand beside the entry of the lane; the loop has not taken your wrist yet and the ground under you is ordinary ground."
        over = {"warm": "Warm air moves through your sleeves and your hair; it would be pleasant anywhere else.",
                "vapour": "A warm dry breath comes out of the ribs beside you; it tastes of metal and the inside of your nose prickles.",
                "air": "The ribs beside you sigh, and what comes out is plain air: no smell, no taste, nothing in it."}.get(ah.get("in"))
        under = {"still": "The floor stands still under your shoes and the loop hangs slack from your right wrist.",
                 "down": "The floor has stopped: somebody on it is down. The loop hangs slack from your right wrist.",
                 "foot": "The floor is dead under you; you walk its scales yourself, the loop dragging along the rail beside you."}.get(fl)
        if over is None and under is None:
            return "The floor slides under your shoes and the loop keeps your right hand a little ahead of you."
        return " ".join(x for x in (under, over) if x)

    # ================================================================================================ the panel
    def lamp(self, H, hive, dev):
        why = self.why(dev)
        if why in ("halt", "vent"):
            return "halted" if why == "halt" else "vented"
        return "foot" if (dev.get("proc") or {}).get("how") == "foot" and any(dev.get("occ") or ()) else None

    def emergency(self, H, hive, dev, slot):
        """The override: the floor stands, the loops go slack."""
        self.keep_ends(H, hive, dev)
        self._halt(hive, dev)

    def _halt(self, hive, dev):
        pr, st = dev.setdefault("proc", {}), dev.setdefault("st", {})
        pr["halt"], pr["stopped"], pr["v"] = True, True, 0.0
        st["on"] = False
        self._publish(hive, dev)

    def vals(self, H, hive, dev, slot, n, sm):
        pr = dev.get("proc") or {}
        out = dict(self._floor(H, hive, dev))
        pillars, vap, _ = self.lane(dev)
        moving = f_(pr.get("v")) > 0.0
        w = self.walker(dev, slot) if slot is not None else None
        p = self.along(dev, slot) if w is not None else 0.0
        arch = self.arch_at(dev, p) if w is not None else 0
        q = f_(w.get("q")) if w is not None else 0.0
        done = w is not None and w.get("out") is not None
        left = max(0.0, self.goal(dev, slot) - p) if w is not None and not done else 0.0
        b = getattr(n, "body", None)
        where = T.TEXT["dash"]
        if w is not None:
            where = "aside, done" if done else "waiting" if p < 0 else "entry" if arch == 0 else "past the last" if arch < 0 \
                else "%d of %d" % (arch, len(pillars))
        out.update(
            where=where, q=round(q, 3), washed="%d %%" % round(100 * q), out=done,
            hyg=round(f_(b.hygiene), 3) if b is not None else None, left="%.1f m" % left if left > 0 else "none",
            eta=T.held_words(left / f_(pr.get("v"))) if left > 0 and moving else T.TEXT["dash"],
            warmth=round(out["warm"] if arch > vap else out["vapour"] * (0.6 + 0.3 * self.warmer(dev)) if arch > 0 else 0.1, 2),
            clean={"pts": CURVES[len(pillars)], "now": round(clamp(p, 0.0, float(pillars[-1] + 1)), 2)})
        return out

    def _floor(self, H, hive, dev):
        """What is the device's alone in vals: worked out once for all four walkers of one message."""
        pr, occ, st = dev.get("proc") or {}, dev.get("occ") or [], dev.get("st") or {}
        key = (dev.get("id"), H.now(), pr.get("d"), pr.get("v"), pr.get("halt"), pr.get("vent"), pr.get("down"), pr.get("how"),
               st.get("on"), st.get("jam"), dev.get("jam"), dev.get("broken"), str(dev.get("p")), tuple(occ),
               self.torque(hive, dev), self.powered(hive, dev))
        if self._memo is not None and self._memo[0] == key:
            return self._memo[1]
        why = self.why(dev)
        pillars, vap, _ = self.lane(dev)
        how = self.pace(hive, dev)[1]
        breath, warm = self.breath(hive, dev)
        on = [i for i, o in enumerate(occ) if o]
        moving = f_(pr.get("v")) > 0.0
        tok, under, roll = [], [0] * len(pillars), []
        for i in on:
            p = self.along(dev, i)
            a = self.arch_at(dev, p)
            t = p / max(0.5, pillars[0] - HALF) if a == 0 else (p - pillars[-1] - HALF) / 2.0 if a < 0 \
                else ((p - pillars[0] + HALF) / 2.0) % 1.0
            name = P._txt(str(H.name_of(occ[i]) or "someone"))
            tok.append({"id": "w%d" % i, "e": "e%d" % (0 if a == 0 else len(pillars) if a < 0 else a), "t": round(clamp(t), 2),
                        "tone": 0 if moving else 1, "label": name.split()[0] if name else ""})
            if a > 0:
                under[a - 1] = 1
            roll.append({"who": name, "arch": "aside" if self.out(dev, i) else "entry" if a == 0 else "end" if a < 0
                         else "%d of %d" % (a, len(pillars)),
                         "q": "%d %%" % round(100 * f_((self.walker(dev, i) or {}).get("q")))})
        heat = [round(breath * (0.8 + 0.2 * (i % 2)) if i < vap else warm, 2) for i in range(len(pillars))]
        word = {"broken": "The colonnade is dead.", "jam": "The floor is wedged. Nobody can walk it.",
                "halt": "The floor stands. The loops hang slack.",
                "vent": "The floor carries them through. The arches breathe nothing but air."}.get(why)
        if word is None:
            word = ("Somebody is down. The floor waits." if pr.get("down") and on else
                    "The shaft is slack. They walk it on foot." if how == "foot" and moving else
                    "It moves because someone is on it." if moving else
                    "It lies still and counts nobody." if not on else "Everyone is off the scales.")
        out = {
            "still": not moving, "vented": bool(pr.get("vent")) and why in ("vent", "halt"), "jam": why == "jam", "why": why,
            "vapour": round(breath, 3), "warm": round(warm, 3), "vap_c": f_(P.dial(dev, "vap"), 35.0) if breath > 0.0 else 30.0,
            "air_c": PM.lavage_air_c(P.dial(dev, "air")), "v": round(f_(pr.get("v")), 3),
            "strip": {"tok": tok, "e": {"e%d" % (i + 1): h for i, h in enumerate(heat)},
                      "n": {"a%d" % (i + 1): u for i, u in enumerate(under)}},
            "arches": {"cells": heat + [0.0] * (8 - len(heat))}, "loops": {"cells": [1 if i in on else 0 for i in range(4)]},
            "breath": {"hz": 0.25 if breath > 0.0 else 0.0, "amp": round(0.8 * breath, 2), "ph0": 0.0},
            "shaft": round(self.torque(hive, dev), 2), "deckp": round(self.powered(hive, dev), 2),
            "drive": "still" if not moving else "foot" if how == "foot" else "turning", "roll": roll, "word": word}
        self._memo = (key, out)
        return out

    # ---- the verbs
    def do_halt(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev)
        self._halt(hive, dev)

    def do_vent(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["vent"] = True          # (effect "stop" sets st.on: the mark says which stop it is)

    def do_jam(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["v"] = 0.0
        try:
            a = dev["a"]
            H.s.app.broadcast({"t": "fx", "kind": "hollow_jam", "pos": [a[0] + 0.5, a[1] + 0.3, a[2] + 0.5]})
        except Exception:
            errors.report("a Hollow device: the lavage's jam", who=dev.get("id"))

    def do_catch(self, H, hive, dev, slot, arg, by, conn):
        return None                                        # (fx free_all: every loop off the rail)

    controls = P.Controls(
        head=[W.gauge("warm", "Vapour warmth", src="fn:vap_c", lo=30, hi=40, unit="C", dec=1, bands=[(34.0, 38.0, 0)],
                      marks=[(38.0, "never warmer", 1)], tip="What the vapour arches breathe. Warm, dry, never hot.")],
        tabs={
            "held": [
                W.meter("hyg", "Hygiene", src="fn:hyg", lo=0, hi=1, marks=[(CLEAN_CAP, "where a pass ends", 0)], scope="slot",
                        tip="How clean she is, skin, hair and clothes."),
                W.section("walk", "Her walk", [
                    W.readout("way", "Where she is", rows=[("arch", "Arch", "fn:where"), ("washed", "Vapour had", "fn:washed"),
                                                           ("left", "Still to walk", "fn:left"), ("eta", "At this pace", "fn:eta")],
                              scope="slot"),
                    W.curve("clean", "Clean, arch by arch", src="fn:clean", xlo=0, xhi=18, ylo=0, yhi=1, xunit="m", scope="slot",
                            tip="The vapour arches do the work; the warm ones are only kind."),
                    W.meter("warmth", "Warmth about her", src="fn:warmth", lo=0, hi=1, scope="slot")]),
                W.seq("out"), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.flow("strip", "The arches", src="fn:strip",
                       tip="The long lane has five arches of vapour and three of warm air, the short one three and one.",
                       nodes=[{"id": "in", "label": "Entry", "x": 0.0, "y": 0.5, "kind": "bone"}] +
                             [{"id": "a%d" % i, "label": str(i), "x": round(i / 9.0, 3),
                               "y": 0.35 if i % 2 else 0.65, "kind": "gland" if i <= 5 else "bone"} for i in range(1, 9)] +
                             [{"id": "off", "label": "Aside", "x": 1.0, "y": 0.5, "kind": "bone"}],
                       edges=[{"id": "e0", "a": "in", "b": "a1", "res": "torque"}] +
                             [{"id": "e%d" % i, "a": "a%d" % i, "b": ("a%d" % (i + 1) if i < 8 else "off"),
                               "res": "pneuma" if i <= 5 else "heat"} for i in range(1, 9)]),
                W.note("word", "What it is doing", src="fn:word"),
                W.series("arches", "How hard they breathe", n=8, labels=["1", "2", "3", "4", "5", "6", "7", "8"], src="fn:arches"),
                W.section("floorbox", "The floor", [
                    W.meter("floor", "Floor", src="fn:v", lo=0, hi=0.6, unit="m/s", marks=[(PACE, "the hive's pace", 0)]),
                    W.lamp("drive", "The scales", {"turning": ("Turning", 0), "foot": ("On foot", 1), "still": ("Still", 2)},
                           src="fn:drive"),
                    W.spark("pace", "Pace, the last minute", src="st.v", n=60, lo=0, hi=0.6, every=1.0),
                    W.ring("loops", "Loops on the rail", n=4, src="fn:loops"), W.dial("floor"), W.button("halt")]),
                W.section("airbox", "Vapour and warm air", [
                    W.wave("breath", "The vapour's breath", src="fn:breath", shape="breath"),
                    W.gauge("air", "Warm-air arches", src="fn:air_c", lo=20, hi=45, unit="C", dec=0,
                            marks=[(40.0, "no farther by hand", 1), (45.0, "the arches' cap", 2)]),
                    W.dial("vap"), W.dial("air")]),
                W.bars("power", "What drives it", items=[("shaft", "Line shaft", "fn:shaft"),
                                                         ("deck", "Deck power", "fn:deckp")]),
                W.list("roll", "On the floor", cols=[("who", "Name"), ("arch", "Arch"), ("q", "Vapour had")], src="fn:roll"),
                W.seq("group")],
            "hive": [W.meter("torque", "Line shaft", src="line.torque", lo=0, hi=1,
                             marks=[(TORQUE_MIN, "below it they walk it on foot", 1)])]},
        dials=[Dial("vap", "Vapour warmth", unit="C", hive=VAP_HIVE, lim=VAP_LIM, step=0.5, dir=1,
                    tip="A warmer vapour, never past 38 C: it prickles less, and the throats glow deeper."),
               Dial("air", "Warm-air arches", unit="x", hive=0.6, lim=PM.LAVAGE_AIR_CAP, step=0.05, dir=1,
                    tip="Warmer air in the last arches: 40 C at most by hand."),
               Dial("floor", "Floor pace", unit="m/s", hive=PACE, lim=0.2, step=0.05, dir=-1, apply="scale_session",
                    tip="A slower floor. Nobody is kept on it longer for that.")],
        verbs=[
            Verb("halt", "care", label="Halt the floor",
                 when=lambda c: "The floor is still." if c.v["why"] in ("halt", "jam", "broken") else None,
                 tip="It stands until a Wright or a Keeper starts it. Her time runs on."),
            Verb("vent", "sabotage", label="Vent the vapour", effect="stop", alarm=Alarm(found=0.03, why="tamper"),
                 when=lambda c: "It is vented." if c.v["vented"] else "There is nothing in it." if c.v["why"] == "broken" else None,
                 tip="The arches breathe plain warm air until a Wright fills them. The walkers come out as they went in."),
            Verb("jam", "sabotage", label="Jam the floor", trap=True, effect="jam",
                 alarm=Alarm(now=0.10, why="noise", noise=("crunch", 0.6)),
                 when=lambda c: "It is jammed." if c.v["jam"] else "Someone is on the floor: it must be empty." if not c.empty
                 else "It is dead already." if c.v["why"] == "broken" else None,
                 tip="A wedge under one scale. The next four wait outside."),
            Verb("catch", "release", label="Open the rail catch", hold=1.0, fx="free_all",
                 when=lambda c: "Nobody is on the floor." if c.empty else None if c.v["still"] else "Halt the floor first.",
                 tip="Every loop slides off the end of the rail."),
            Verb("free", "release", on="slot", label="Slip her loop", fx="free",
                 when=lambda c: None if c.v["still"] else "Halt the floor first."),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=P.ArgSpec.keys("help", "hold", "name")),
            Verb("tap", "care", on="slot", label="Tap the rail", fx="tap", arg=P.ArgSpec.keys("hope", "wait"))],
        seqs=[Seq("out", "release", on="slot", label="Let her off", steps=[
                  Step("halt", done=lambda v: v["still"]),
                  Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["still"], why="Halt the floor first.")]),
              Seq("group", "release", on="device", label="Let them all off", steps=[
                  Step("halt", done=lambda v: v["still"]),
                  Step("catch", done=lambda v: not v["roll"], ready=lambda v: v["still"], why="Halt the floor first.")])],
        override="Trip the rail", overload=True, hive_verbs=("restart", "unjam", "retune"),
        slotmap={"layout": "strip4", "fields": [("where", "Arch", "", "fn:where"), ("hyg", "Hygiene", "", "fn:hyg"),
                                                ("warmth", "Warmth", "", "fn:warmth")],
                 "names": ["first", "second", "third", "fourth"]},
        vit=("hr", "temp", "stress", "energy", "con"),
        states={"halted": ("Halted", 1), "vented": ("Vented", 1), "foot": ("On foot", 1)},
        cos=[Cos("hue", "color", "Vapour hue", "#cfe8d8"), Cos("arch", "range", "Arch glow", 0.6, lo=0.0, hi=1.0, step=0.05)],
        presets={"Hive": {"hue": "#cfe8d8", "arch": 0.6}, "Warm": {"hue": "#f0d8b0", "arch": 0.8},
                 "Pale": {"hue": "#e8eef0", "arch": 0.4}},
        logs={"still": "{name} stood still: the floor stopped", "pass": "{name} passed: hygiene {h}",
              "foot": "Torque low: they walk it on foot"},
        exposure=("energy", "heat"), procedure=("pr.v",))
