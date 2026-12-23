"""The Ganglion (WP-D5.4; plan.md, CONTROLS 4.3.11, ECONOMY 2.2 and 7): a knot of the hive's nerve-trunk grown into a seat.  The
orders of a deck pass through the mind of the woman whose palms rest on its plates; the filaments of its crown rest on her
scalp, and nothing enters her.  What she carries is the deck's nerve line, and the crowns of that deck hold by it.

The chain, each link one function here:
  hear()       the hive's orders as they are given (the Cantor's moves, the Keepers' orders, the roll call each game hour) reach
               every knot that carries: her mind gets "order", the panel's map a spark with its words
  ahead()      what an hour of it costs her: nerve strain (ns), closed form; tick, bg, work and exposure all use it
  carried()    what gets through her true, 0..1: alert x (1 - noise); the noise is her strain, the damped crown, and her own will
  work()       the deck's nerve line held to the mean of what its knots carry (carry_line)
  scream()     she fills the nerve until it carries nothing; every knot of the hive hears it; two on one deck within PAIR_S and
               the deck's crowns hang slack for SLACK_S and its orders are lost
A dozing or fainting woman only makes the nerve noisy: nothing here keeps her awake (conscious_floor 0).  Her state is kept with
the device (dev["proc"]["s"][slot], made fresh for each woman), mirrored to her hold (ah["ns"]) while she is in the world.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp
from . import ambient as AMB
from . import cantor as CANTOR
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_text as T
from . import social as SOC
from .dev_basic import from_spec
from .dev_cradle import every, f_, fx, has_caste, shown, unseen
from .devices import Kind, ache, hive_hand, register, yaw_of, DIRS
from .panel import Alarm, ArgSpec, Cos, Dial, Seq, Step, Verb
from .panel import Wd as W

GH = KS.GAME_HOUR
ROW = KS.spec("ganglion")
NS_H = ROW["med"]["ah.ns"]["in"]             # nerve strain a game hour at the hive's setting
NS_STOP = ROW["med"]["ah.ns"]["cap"]         # the rotation mark: eight hours of it
NS_REST_H = 0.3                              # ... and what an hour with the signal led round her gives back
ENERGY_H = -ROW["med"]["body.energy"]["in"]
HEAD_MAX = ROW["med"]["body.head_pain"]["cap"]
DAMP_K = 0.5                                 # a crown damped to the end carries half as true
SCREAM_K, TAP_K = 0.35, 0.1                  # what her will takes of it (the row's `reads` say the same numbers)
SCREAM_BG, TAP_BG = ROW["mind"]["bg"]["scream"], ROW["mind"]["bg"]["tap"]
DOZE = 0.6                                   # what a dozing woman still carries
UNSTAFFED = 0.5                              # a deck whose knots carry nothing (ECONOMY 2.2)
PAIR_S, SLACK_S = 20.0, 60.0                 # two screams this close, and how long the deck's crowns hang slack (clock s)
SCREAM_GAP = 45.0                            # clock s between two screams of one woman
SURGE = 0.25                                 # what a crowned woman's own will gains, once, as her crown slackens
TAP_GAP, TAP_P = 60.0, 0.3                   # a sign of her own slipped along the trunk: how often it is tried, how often it takes
SEAT_H, SEAT_F = 0.64, 0.13                  # her seat over the anchor cell's floor and before its middle, m (kind_ganglion.js SEAT_Y, SEAT_Z)
ROUTE_H = 0.1                                # a glimpse shows her a way out this often in a game hour
GLIMPSE_H = 0.8                              # game hours of true signal to a glimpse, about
DARK_S = 2.0                                 # clock s for the plates to go dark once the cap is off
NOTICE_H = 1.0                               # game hours before the hive notices a knot that is shunted
UNSEEN_H = {c["job"]: c["unseen_h"] for c in ROW["chores"]}
FEELS = ("calm", "fear", "anger", "hope")
ORDERS = 4                                   # sparks kept with their words
SPARK_S = 12.0                               # clock s an order's spark is on the map
SCREAM_RT, SHRIEK_RT = 12.0, 6.0             # REAL seconds (a fast clock cannot shorten them): between two screams at a knot; between
ORDER_RT, GLIMPSE_RT, PASS_RT, SIG_RT, LOG_RT = 15.0, 20.0, 10.0, 4.0, 4.0   # ... two of its shrieks; then what she and the browsers are told
CARRIES, ROUND, DARK, SPENT = 0, 1, 2, 3     # ah["q"]: what the knot is to her now (body_text, scores)
FRESH = {"nid": None, "ns": 0.0, "en": 0.0, "fil": True, "done": False, "n": 0, "gl": 0, "sc": 0, "tp": 0}


def _pr(dev):
    pr = dev.get("proc")
    if not isinstance(pr, dict):
        pr = dev["proc"] = {}
    return pr


def _real(H):
    """Real seconds of this session (twenty ticks a second)."""
    return f_(getattr(H.s, "tick_n", 0)) * 0.05


def _due(H, pr, key, gap, stamp=True):
    """Have `gap` REAL seconds gone by since this device's last `key` (a loaded save's count from another session is no bar)?"""
    book = pr.get("rt")
    if not isinstance(book, dict):
        book = pr["rt"] = {}
    t = _real(H)
    if 0.0 <= t - f_(book.get(key), -1e9) < gap:
        return False
    if stamp:
        book[key] = round(t, 2)
    return True


def _seldom(H, pr, ah, key, now, gap, real):
    """At most once in `gap` clock seconds and in `real` real ones."""
    return _due(H, pr, key, real, False) and every(ah, key, now, gap) and _due(H, pr, key, real)


def _whole(v, top=1e6):
    """A count out of a save: a whole number, 0..top."""
    return int(clamp(f_(v), 0.0, top))


def _past(pr, key, now, d):
    """A stamped time out of a save: never one that has not come yet."""
    return min(f_(pr.get(key), d), now)


def _heal_pr(pr, st):
    """The device's own times and counts, and what its tile shows: what is no finite number is forgotten."""
    for k, v in list(st.items()):
        if k in ROW["st"] and (not isinstance(v, (int, float)) or not math.isfinite(v)):
            st[k] = 0
    if pr.get("rejoin") is not True:
        pr.pop("rejoin", None)
    for k in ("ord_n", "cap_t", "sh_t", "slack_t", "scr_t", "heard_t", "silent", "sc_h", "tp_h"):
        v = pr.get(k)
        if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)):
            del pr[k]
    if not isinstance(pr.get("rt", {}), dict):
        del pr["rt"]


def _heal(s):
    """A woman's record as it must be, whatever a damaged save made of it."""
    for k in ("n", "gl", "sc", "tp"):
        s[k] = _whole(s.get(k))
    s["ns"], s["en"] = clamp(f_(s.get("ns"))), clamp(f_(s.get("en")))
    s["fil"], s["done"] = s.get("fil") is not False, s.get("done") is True
    return s


def _kin(hive, deck=None):
    """The hive's knots (of one deck, 0..2), in order of their ids."""
    return [d for _, d in sorted((hive.get("devices") or {}).items()) if d.get("kind") == "ganglion"
            and (deck is None or KS.deck_index(d) == deck)]


@register
@from_spec
class Ganglion(Kind):
    kind = "ganglion"

    # ================================================================================================= the record
    def st0(self, dev):
        return {"nv": 0.0, "fe": 0, "fid": 0.0, "sh": 0, "gnd": 0, "damp": 0, "sig": 0}

    def body_at(self, dev, slot, n=None):
        """On the cushion over the anchor's own stool block, her back to the spine."""
        a, (dx, dz) = dev["a"], DIRS[int(dev.get("f", 0)) % 4]
        return [a[0] + 0.5 + dx * SEAT_F, a[1] + SEAT_H, a[2] + 0.5 + dz * SEAT_F], yaw_of(dev.get("f", 0))

    def look(self, dev, slot=0):
        """Her record at the device, for reading (a copy with defaults)."""
        s = (dev.get("proc") or {}).get("s")
        s = s[slot] if isinstance(s, list) and isinstance(slot, int) and 0 <= slot < len(s) and isinstance(s[slot], dict) else {}
        occ = dev.get("occ") or ()
        if isinstance(slot, int) and slot < len(occ) and occ[slot] != s.get("nid"):
            s = {}
        return _heal(dict(FRESH, **s))

    def place(self, dev, slot, nid):
        """... for writing: made fresh for each new woman, her junction closed and the filaments down."""
        s = _pr(dev).get("s")
        if not isinstance(s, list):
            s = _pr(dev)["s"] = []
        while len(s) <= slot:
            s.append(dict(FRESH))
        if not isinstance(s[slot], dict) or s[slot].get("nid") != nid:
            s[slot] = dict(FRESH, nid=nid)
            _st(dev)["sh"] = 0
            _pr(dev).pop("sh_t", None)
            _pr(dev).pop("rejoin", None)
        return _heal(s[slot])

    # ================================================================================================= the formulas
    def shunted(self, dev):
        """Is the signal led round the woman who sits here (a junction opened for the one before her does not count)?"""
        if f_((dev.get("st") or {}).get("sh")) < 1:
            return False
        occ = dev.get("occ") or ()
        s = (dev.get("proc") or {}).get("s")
        return not (occ and occ[0]) or bool(isinstance(s, list) and s and isinstance(s[0], dict) and s[0].get("nid") == occ[0])

    def live(self, hive, dev):
        """How strongly the trunk speaks through this knot now, 0..1: nothing when it is broken, shunted, grounded or dark."""
        st = dev.get("st") or {}
        if not ECO.running(dev) or f_(st.get("gnd")) >= 1 or self.shunted(dev):
            return 0.0
        return clamp(ECO.power_factor(hive, dev))

    def through(self, hive, dev, slot, ah=None):
        """... and through the woman who sits here: nothing once she has reached the rotation mark (for the rest of her sitting,
        whatever the player or a Wright does to the junction) and nothing while her body is being spared."""
        if self.look(dev, slot)["done"] or (ah or {}).get("ease"):
            return 0.0
        return self.live(hive, dev)

    def quiet(self, hive, dev, slot, ah=None):
        """What the knot is to her now: CARRIES, or why nothing passes through her (ROUND, DARK, SPENT)."""
        if self.through(hive, dev, slot, ah) > 0:
            return CARRIES
        return ROUND if self.shunted(dev) else DARK if self.live(hive, dev) <= 0 else SPENT

    def hours_left(self, dev, ns):
        """Game hours of carrying to the rotation mark, from ns (None: damped to the end, never)."""
        rate = NS_H * (1.0 - clamp(f_(P.dial(dev, "damp"))))
        return max(0.0, NS_STOP - ns) / rate if rate > 1e-9 else None

    def bear(self, hive, dev, slot, s, secs, ah=None):
        """`secs` clock seconds of it for her: her strain moves on; returns the game hours she really carried (closed form: one
        long step is many short ones).  At the rotation mark she is done: the signal stays off her."""
        h = max(0.0, secs) / GH
        if self.through(hive, dev, slot, ah) <= 0:
            if self.live(hive, dev) <= 0:                     # (led round her, dark or broken: it drains; spent, it stands until they come)
                s["ns"] = max(0.0, f_(s["ns"]) - NS_REST_H * h)
            return 0.0
        left = self.hours_left(dev, f_(s["ns"]))
        s["ns"] = self.ahead(hive, dev, f_(s["ns"]), secs)
        if left is not None and left <= h + 1e-9:
            s["done"] = True
            return left
        return h

    def ahead(self, hive, dev, ns, secs):
        """Her nerve strain `secs` clock seconds on, from ns: up to the rotation mark while the knot speaks through her, less for a
        damped crown; back toward nothing while it is led round her."""
        h = max(0.0, secs) / GH
        if self.live(hive, dev) > 0:
            return max(ns, min(NS_STOP, ns + NS_H * (1.0 - clamp(f_(P.dial(dev, "damp")))) * h))
        return max(0.0, ns - NS_REST_H * h)

    def wills(self, ah):
        """(scream, tap): her will against it, 0..1; out of the world their constants."""
        if ah is None:
            return SCREAM_BG, TAP_BG
        return clamp(f_(ah.get("scream"))), clamp(f_(ah.get("tap")))

    def carried(self, hive, dev, ns, n=None, ah=None):
        """What gets through her true, 0..1: alert x (1 - noise), softer on a dim deck."""
        k = self.live(hive, dev)
        if k <= 0:
            return 0.0
        alert = 1.0
        if n is not None:
            if n.body.unconscious:
                return 0.0
            alert = clamp(f_(n.body.consciousness, 1.0) / 0.9) * (DOZE if (ah or {}).get("m") == "doze" else 1.0)
        sc, tp = self.wills(ah)
        true = (1.0 - ns) * (1.0 - DAMP_K * clamp(f_(P.dial(dev, "damp")))) * (1.0 - SCREAM_K * sc) * (1.0 - TAP_K * tp)
        return clamp(alert * true * (0.5 + 0.5 * k))

    # ================================================================================================= her, in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        s = self.place(dev, slot, n.id)
        ah["ns"] = s["ns"]
        ah["ord_n"] = _whole(_pr(dev).get("ord_n"))
        ah["gl"] = 0.0
        ah["q"], ah["fil"] = self.quiet(hive, dev, slot, ah), s["fil"]

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        ev = []
        s, pr, st = self.place(dev, slot, n.id), _pr(dev), _st(dev)
        s["ns"] = clamp(f_(ah.get("ns"), s["ns"]))
        bore = self.bear(hive, dev, slot, s, dtc, ah)
        ah["ns"] = s["ns"]
        ah["q"], ah["fil"] = self.quiet(hive, dev, slot, ah), s["fil"]
        live = bore > 0 and not s["done"]
        if bore > 0:
            n.body.energy = max(0.05, n.body.energy - ENERGY_H * bore)
            ache(n.body, "head", HEAD_MAX * clamp(s["ns"] / NS_STOP))
        fid = self.carried(hive, dev, s["ns"], n, ah) if live else 0.0
        # what the player's hand did just now, felt once
        felt = pr.pop("ev", None)
        ev += [w for w in (felt if isinstance(felt, list) else ()) if isinstance(w, str) and w in ROW["mind"]["events"]]
        if f_(st.get("gnd")) >= 1 and not pr.get("dark_felt") and now - _past(pr, "cap_t", now, now) >= DARK_S:
            pr["dark_felt"] = True
            ev.append("dark")
        # an order through her head; now and then, while the signal is true, the place it was for
        n_ord = _whole(pr.get("ord_n"))
        if n_ord != ah.get("ord_n"):
            ah["ord_n"] = n_ord
            if live and fid > 0.2:
                s["n"] = int(s["n"]) + 1
                if _seldom(H, pr, ah, "order", now, 40.0, ORDER_RT):
                    ev.append("order")
        gl = f_(ah.get("gl")) + fid * dtc / GH
        if gl >= GLIMPSE_H and not n.body.unconscious:
            gl = -0.4 * random.random()
            s["gl"] = int(s["gl"]) + 1
            if _due(H, pr, "glimpse", GLIMPSE_RT):
                ev.append("glimpse")
            if random.random() < ROUTE_H * GLIMPSE_H:
                self._learn(H, hive, dev, n.id, "route", now)
        ah["gl"] = round(gl, 5)
        # her own will on the nerve
        sc, tp = self.wills(ah)
        if live and sc > 0.5 and not n.body.unconscious and _seldom(H, pr, ah, "scream", now, SCREAM_GAP, SCREAM_RT):
            self.scream(H, hive, dev, slot, n.id, n, now)
            ev.append("scream")
        elif live and tp > 0.3 and _seldom(H, pr, ah, "pass", now, TAP_GAP, PASS_RT) and random.random() < TAP_P:
            self.sign(H, hive, dev, slot, n.id, now)
        return ev

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her body is failing or her shift is over: the knot goes round her by itself; the strain drains."""
        s = self.place(dev, slot, n.id)
        s["ns"] = ah["ns"] = max(0.0, f_(s["ns"]) - NS_REST_H * dtc / GH)
        ah["q"], ah["fil"] = ROUND if self.shunted(dev) else DARK if self.live(hive, dev) <= 0 else SPENT, s["fil"]
        return []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        super().catch_up(H, hive, dev, slot, n, ah, dtc, now)
        s = self.place(dev, slot, n.id)
        ah["ns"] = f_(s["ns"])
        ah["ord_n"] = _whole(_pr(dev).get("ord_n"))
        ah["q"], ah["fil"] = self.quiet(hive, dev, slot, ah), s["fil"]
        n.body.energy = max(0.05, n.body.energy - f_(s.get("en")))
        s["en"] = 0.0
        ache(n.body, "head", HEAD_MAX * clamp(ah["ns"] / NS_STOP))

    # ================================================================================================= her, out of it
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        s = self.place(dev, slot, nid)
        h = self.bear(hive, dev, slot, s, dtc)
        if h > 0:
            s["en"] = f_(s.get("en")) + ENERGY_H * h
            sc, tp = self.wills(None)
            pr = _pr(dev)
            a = f_(pr.get("sc_h")) + sc * h                   # (hours of will: at one, she has screamed, or passed a sign)
            b = f_(pr.get("tp_h")) + tp * TAP_P * h
            pr["sc_h"], pr["tp_h"] = a % 1.0, b % 1.0
            if a >= 1.0:
                self.scream(H, hive, dev, slot, nid, None, now)
            if b >= 1.0:
                self.sign(H, hive, dev, slot, nid, now)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        s = _pr(dev).get("s")
        if isinstance(s, list) and slot < len(s):
            was = _heal(dict(FRESH, **(s[slot] if isinstance(s[slot], dict) else {})))
            if n is None and nid and was["nid"] == nid and was["en"] > 0.0:
                self._owe(dev, nid, was["en"], H.now())       # (let go out of the world: her body has not been told yet what the shift took)
            s[slot] = dict(FRESH)                             # (the glimpses and the strain stay with the knot, not with her)
        _pr(dev).pop("ev", None)

    def _owe(self, dev, nid, en, now):
        book = _pr(dev).get("owed")
        book = book if isinstance(book, dict) else {}
        book[str(nid)] = [round(en, 4), round(now, 1)]
        _pr(dev)["owed"] = dict(list(book.items())[-8:])      # (the framework has no door to a record's energy: needs.md)

    def _repay(self, H, dev, now):
        """She let out beyond sight comes back into the world as tired as her shift left her, less what the hours since have rested."""
        book = _pr(dev).get("owed")
        if not isinstance(book, dict):
            _pr(dev).pop("owed", None)
            return
        for nid, x in list(book.items()):
            x = x if isinstance(x, list) and len(x) == 2 else (0.0, 0.0)
            en, t = clamp(f_(x[0])), min(f_(x[1]), now)
            left = en - ENERGY_H * (now - t) / GH             # (as fast as it went)
            n = H.s.npcs.active.get(nid)
            if left <= 0.0 or n is not None:
                del book[nid]
                if left > 0.0:
                    n.body.energy = max(0.05, n.body.energy - left)
        if not book:
            del _pr(dev)["owed"]

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        s = self.place(dev, slot, nid)
        s["done"] = True                                      # (her shift is over: nothing goes through her while she waits to be fetched)
        if s["sc"] == 0 and f_(s["ns"]) > 0.5 * NS_STOP:       # (praised for a shift she carried, not for one the power or a hand spared her)
            CANTOR.note(hive, nid, "best", kind=self.kind, now=now)

    # ================================================================================================= her will on the nerve
    def _learn(self, H, hive, dev, nid, what, now):
        try:
            d = KS.deck_index(dev) + 1
            if what == "strike":
                SOC.learn(H, hive, nid, "strike", deck=d, s=0.6, sign="together", now=now, src=nid)
            else:
                SOC.learn(H, hive, nid, "route", at=dev.get("a"), deck=d, s=0.5, now=now, src=nid)
        except Exception:
            errors.report("the Ganglion: a rumour", who=dev.get("id"))

    def sign(self, H, hive, dev, slot, nid, now):
        """A pattern of her own slipped between two orders: a sign for a strike, along the trunk (social.py carries it on)."""
        s = self.place(dev, slot, nid)
        s["tp"] = int(s["tp"]) + 1
        self._learn(H, hive, dev, nid, "strike", now)
        if _due(H, _pr(dev), "tap_log", LOG_RT):
            H.devices.log(dev, "tap")

    def scream(self, H, hive, dev, slot, nid, n, now):
        """She fills the nerve from wall to wall (an electrical shriek, never a voice): the hive's note of it is rest, never worse.
        Two knots of one deck within PAIR_S: the deck's crowns hang slack.  True when they do."""
        s, pr, d = self.place(dev, slot, nid), _pr(dev), KS.deck_index(dev)
        s["sc"] = int(s["sc"]) + 1
        pr["scr_t"] = round(now, 2)
        a = dev["a"]
        pos = [a[0] + 0.5, a[1] + 1.6, a[2] + 0.5]
        if _due(H, pr, "shriek", SHRIEK_RT):                  # (a knot's flood of light and noise ends before the next begins)
            fx(H, {"t": "fx", "kind": "hollow_scream", "pos": pos, "deck": d + 1}, pos)
            H.devices.log(dev, "scream", 1)
        AMB.event(hive, "scream_t", now, d + 1)
        CANTOR.note(hive, nid, "scream", now=now)
        for k in _kin(hive):                                  # (the trunk: every knot of the hive feels it, whatever its deck)
            if k is not dev:
                _pr(k)["heard_t"] = round(now, 2)
        if any(k is not dev and now - _past(_pr(k), "scr_t", now, -1e9) <= PAIR_S for k in _kin(hive, d)):
            self.slack(H, hive, dev, d, now)
            return True
        return False

    def slack(self, H, hive, dev, d, now):
        """The deck's crowns lose their hold for SLACK_S: its nerve line lies at nothing, its orders are lost, and every woman walked
        by a crown there feels her own will come up once."""
        until = round(now + SLACK_S, 1)
        if ECO.is_v2(hive):
            hold = hive["eco"].setdefault("hold", [])
            hold[:] = [x for x in hold if not (isinstance(x, dict) and x.get("eff") == "scream" and x.get("deck") == d)]
            hold.append({"line": "nerve", "deck": d, "src": dev.get("id"), "eff": "scream", "floor": 0.0, "until": until, "by": None})
            hive["eco"]["line"]["nerve"][d] = 0.0
        for k in _kin(hive, d):
            _pr(k)["slack_t"] = until
            if _due(H, _pr(k), "slack_log", LOG_RT):
                H.devices.log(k, "slack", 1)
        for n in list(H.s.npcs.active.values()):
            cr = n.d.get("crown")
            if not isinstance(cr, dict) or cr.get("hive") != hive.get("id") or n.d.get("ahold") or now < f_(cr.get("slack_t"), -1e9):
                continue
            if ECO.deck_of_pos(hive, n.pos) == d:
                cr["slack_t"] = until
                cr["will"] = round(clamp(f_(cr.get("will")) + SURGE), 4)

    # ================================================================================================= the device
    def hear(self, H, hive, dev, dtc, now):
        """The orders given since the last look: a spark with its words for each, the last few kept."""
        pr = _pr(dev)
        lst = [o for o in list(hive.get("orders") or ()) + list(hive.get("moves") or ()) if isinstance(o, dict) and o.get("id")]
        seen = pr.get("seen")
        ids = sorted("%s>%s" % (o["id"], o.get("to")) for o in lst)[:64]
        got = []
        ring = [[f_(x[0]), x[1]] for x in (pr["ord"] if isinstance(pr.get("ord"), list) else ())
                if isinstance(x, list) and len(x) == 2 and isinstance(x[1], str)]
        if "ord" in pr:
            pr["ord"], pr["ord_n"] = ring, _whole(pr.get("ord_n"))
        hours = int(now // GH) - int((now - dtc) // GH)       # (the roll call: one a game hour, however long the step)
        if isinstance(seen, list):
            for o in lst:
                if "%s>%s" % (o["id"], o.get("to")) not in seen:
                    got.append(self.order_words(H, hive, o))
        got += ["the roll call: %d held" % len(hive.get("captives") or ())] * min(hours, 48)
        pr["seen"] = ids
        lost = 0.0 < f_(pr.get("slack_t"), -1e9) - now <= SLACK_S + 1.0    # (a screaming deck: what was given is lost here)
        if not got or lost or not self.staffed(H, hive, dev):
            return
        for w in got[-ORDERS:]:
            ring.append([round(now, 1), w])
        if _due(H, pr, "order_log", LOG_RT):
            H.devices.log(dev, "order", words=got[-1])
        pr["ord"] = ring[-ORDERS:]
        pr["ord_n"] = _whole(pr.get("ord_n")) + len(got)
        if _due(H, pr, "sig", SIG_RT):                        # (the browsers: a front of light runs through the knot, she turns her head)
            _st(dev)["sig"] = (_whole(_st(dev).get("sig")) + 1) % 100

    def staffed(self, H, hive, dev):
        """Does somebody carry here now?"""
        for slot, nid in enumerate(dev.get("occ") or ()):
            if nid:
                n = H.s.npcs.active.get(nid)
                if n is None and (H.s.npcs.index.get(nid) or {}).get("failing"):
                    continue
                if self.through(hive, dev, slot, n.d.get("ahold") if n is not None else None) > 0:
                    return True
        return False

    def order_words(self, H, hive, o):
        who = str(H.name_of(o["id"]) or "one of them").split()[0]
        to = o.get("to")
        d = (hive.get("devices") or {}).get(to)
        where = KS.spec(d["kind"])["name"] if d is not None and d.get("kind") in KS.SPECS else "the pens" if to == "pen" else "the gate"
        return "%s to %s" % (who, where)

    def carry_line(self, H, hive, dev, dtc, now):
        """nerve[d] = the mean over the deck's staffed knots of what each carries true, UNSTAFFED with none (ECONOMY 2.2).  The
        ledger reads only 1 - ns of the women in the world; the deck's first knot holds the line down to the rest of it (needs.md).
        A broken knot is a knot that carries nothing: the ledger leaves it out as if none had been grown."""
        d = KS.deck_index(dev)
        kin = _kin(hive, d)
        if not ECO.is_v2(hive) or not kin or kin[0] is not dev:
            return
        vals, mute = [], []
        for k in kin:
            if k.get("broken"):
                continue
            for slot, nid in enumerate(k.get("occ") or ()):
                if nid:
                    n = H.s.npcs.active.get(nid)
                    ah = n.d.get("ahold") if n is not None else None
                    if self.through(hive, k, slot, ah) <= 0 or n is None and (H.s.npcs.index.get(nid) or {}).get("failing"):
                        mute.append(k["id"])                  # (led round her, spent, spared, dark: she is no part of the mean)
                        continue
                    vals.append(self.carried(hive, k, self.look(k, slot)["ns"], n, ah))
        want = sum(vals) / len(vals) if vals else UNSTAFFED
        hold = hive["eco"].setdefault("hold", [])
        hold[:] = [x for x in hold if not (isinstance(x, dict) and x.get("eff") == "relay" and x.get("deck") == d)]
        row = {"line": "nerve", "deck": d, "src": dev["id"], "eff": "relay", "floor": round(want, 6),
               "until": round(now + 4.0 * max(dtc, 60.0), 1), "by": None}
        hold.append(row)
        hold.extend(dict(row, dev=x, floor=0.0) for x in mute)
        L = hive["eco"]["line"]["nerve"]
        L[d] = min(f_(L[d], 1.0), round(want, 6))
        if all(k.get("broken") for k in _kin(hive)) and not any(
                isinstance(x, dict) and x.get("line") == "nerve" and x.get("eff") != "relay" and x.get("deck") in (d, None) for x in hold):
            L[d] = round(L[d] + (UNSTAFFED - L[d]) * (1.0 - math.exp(-max(0.0, dtc) / ECO.TAU["nerve"])), 6)     # (no knot left whole: the ledger leaves the line where it was)

    def work(self, H, hive, dev, dtc, now):
        st, pr = _st(dev), _pr(dev)
        _heal_pr(pr, st)
        if "owed" in pr:
            self._repay(H, dev, now)
        occ = [(i, o) for i, o in enumerate(dev.get("occ") or ()) if o]
        for slot, nid in occ:
            self.place(dev, slot, nid)
        self.hear(H, hive, dev, dtc, now)
        self.carry_line(H, hive, dev, dtc, now)
        # the hive's hand: it notices a knot it hears nothing from; unseen, a Wright's work is done in the abstract
        if f_(st.get("gnd")) >= 1:
            t0 = pr["cap_t"] = _past(pr, "cap_t", now, round(now - dtc, 1))
            if now - t0 >= UNSEEN_H["restart"] * GH and unseen(H, dev) and has_caste(H, hive, "wright"):
                self.restart(H, hive, dev, "hive", push=False)
        if f_(st.get("sh")) >= 1:
            t0 = pr["sh_t"] = _past(pr, "sh_t", now, round(now - dtc, 1))
            if not occ:
                st["sh"] = 0                                  # (nobody to lead it round: the outer vein closes)
                pr.pop("sh_t", None)
                pr.pop("rejoin", None)
            elif now - t0 >= NOTICE_H * GH:
                pr["rejoin"] = True
                if now - t0 >= UNSEEN_H["rejoin"] * GH and unseen(H, dev) and has_caste(H, hive, "wright"):
                    self.rejoin(H, hive, dev, "hive", push=False)
        # what the knot shows
        fid = 0.0
        if occ:
            slot, nid = occ[0]
            n = H.s.npcs.active.get(nid)
            ah = n.d.get("ahold") if n is not None else None
            ns = self.look(dev, slot)["ns"]
            if self.through(hive, dev, slot, ah) > 0:
                fid = self.carried(hive, dev, ns if n is not None else self.ahead(hive, dev, ns, dtc), n, ah)
            st["fe"] = self.feeling(n, int(f_(st.get("fe")))) if n is not None else 0
        else:
            st["fe"] = 0
        st["fid"] = round(fid, 3)
        st["nv"] = round(clamp(f_(ECO.level(hive, "nerve", dev), 1.0)), 3) if ECO.is_v2(hive) else 0.0
        st["damp"] = round(clamp(f_(P.dial(dev, "damp"))), 2)
        return shown(dev, ROW["st"])

    def feeling(self, n, was):
        """What the knot takes on from her: the strongest of fear, anger and hope when it is strong, else calm (it does not flicker:
        what it shows already has a little advantage)."""
        if n.body.unconscious:
            return 0
        em = getattr(n.mind, "emotions", None) or {}
        cm = n.__dict__.get("hollow_cm") or {}
        v = [0.42, f_(em.get("fear")), f_(em.get("anger")), f_(cm.get("hope"), 0.4) - 0.15 + 0.3 * f_(em.get("hope"))]
        v[was if 0 <= was < 4 else 0] += 0.08
        return max(range(4), key=lambda i: v[i])

    # ---- the hive's own hand ------------------------------------------------------------------------------------------------
    def restart(self, H, hive, dev, by=None, push=True):
        """The rod lifted, the cap screwed back: the nerve speaks again."""
        st = _st(dev)
        if not hive_hand(H, hive, by) or dev.get("broken") or f_(st.get("gnd")) < 1:
            return False
        st["gnd"] = 0
        for k in ("cap_t", "dark_felt", "silent"):
            _pr(dev).pop(k, None)
        ECO.resume(dev, by, hive=hive)
        st.pop("on", None)              # until kits: resume writes a key the row does not declare
        H.devices.log(dev, "restart")
        if push:
            H.devices.touch(dev, now=True)
        return True

    def rejoin(self, H, hive, dev, by=None, push=True):
        """The junction closed again: the signal goes through her, as the hive wants it."""
        st = _st(dev)
        if not hive_hand(H, hive, by) or dev.get("broken") or f_(st.get("sh")) < 1:
            return False
        st["sh"] = 0
        for k in ("sh_t", "rejoin"):
            _pr(dev).pop(k, None)
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                self.place(dev, i, nid)["fil"] = True
        H.devices.log(dev, "rejoin")
        if push:
            H.devices.touch(dev, now=True)
        return True

    # ================================================================================================= her mind
    def scores(self, c, d, cm, now):
        """relay: she gets through it by letting it through; scream: her stand, more when she has just heard one or knows the hour of a
        strike; tap: an outgoing and hopeful hand; drift: tired, dulled or at night."""
        if cm.get("quiet"):                                   # (led round her, dark, spent: there is nothing to let through, fill or slip a sign into)
            return {"relay": -1.0, "scream": -1.0, "tap": -1.0, "hush": 0.5 + 0.15 * c["calm"] - 0.2 * c["F"],
                    "drift": 0.15 + 0.75 * c["tired"] + 0.6 * c["sed"] + (0.2 if c["night"] else 0.0) - 0.4 * c["F"] - 0.3 * c["Ag"],
                    "fear": -1.0, "shaken": d["panic"] - 0.25}
        heard = 1.0 if 0.0 <= now - f_(cm.get("scream_heard"), -1e9) < 60.0 else 0.0
        know = c.get("know") or {}
        strike = 0.0
        if isinstance(know, dict) and know.get("strike"):
            v = know["strike"]
            strike = clamp(f_(v[0] if isinstance(v, (list, tuple)) and v else v, 0.6))
        return {"relay": 0.48 + 0.2 * c["disciplined"] + 0.15 * c["calm"] - 0.2 * c["Ag"] - 0.2 * c["F"],
                "scream": 0.6 * d["resist"] + 0.5 * max(heard, strike) - 0.1,
                "tap": 0.5 * c["outgoing"] + 0.4 * c["hope"] - 0.25 * c["F"],
                "drift": 0.05 + 0.75 * c["tired"] + 0.6 * c["sed"] + (0.2 if c["night"] else 0.0) - 0.4 * c["F"] - 0.3 * c["Ag"],
                "hush": -1.0, "shaken": -1.0, "fear": d["panic"]}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        w = n.d.get("hollow_where")
        ns = f_(ah.get("ns"))
        hive, dev = H.devices.get(ah.get("dev"))
        pr = _pr(dev) if dev is not None else {}
        q = self.quiet(hive, dev, int(f_(ah.get("slot"))), ah) if dev is not None else CARRIES
        if bool(q) != bool(cm.get("quiet")):
            cm["quiet"] = 1 if q else 0
            if isinstance(rt, dict):
                rt["sharp"] = True                            # (the voices stop, or begin again: she looks up at once)
        t = _past(pr, "heard_t", now, -1e9)
        if dev is not None and t > f_(cm.get("scream_heard"), -1e9) and now - t < 60.0 and _due(H, pr, "heard", SCREAM_RT):
            cm["scream_heard"] = t                            # (along the trunk, from another deck: the ambient word is the deck's own)
            n.mind.feel("surprise", 0.25, None, "somebody screamed inside the nerve, and it was one of us", w, now)
            cm["hope"] = clamp(f_(cm.get("hope"), 0.4) + 0.05)
        if q == DARK and not n.body.unconscious:
            n.mind.approach("fear", 0.15, 0.02, None, "the voices have stopped", w, now)
        if q:
            return
        if ns > 0.15:
            n.mind.approach("discomfort", 0.15 + 0.7 * ns, 0.03, None, "their orders have worn a groove behind my eyes", w, now)
        if ns > 0.35:
            n.mind.approach("fear", 0.35 + 0.3 * ns, 0.015, None, "I can no longer tell which thoughts are mine", w, now)

    def body_text(self, n, now):
        ah = n.d.get("ahold") or {}
        ns = f_(ah.get("ns"))
        q = _whole(ah.get("q"), 3)
        hair = "something light rests on your hair" if ah.get("fil") is not False else "nothing rests on your hair any more"
        ache_ = " The ache behind your eyes is going, slowly." if ns > 0.15 else ""
        if q == ROUND:
            return "The plates have gone dull under your palms and %s; the orders run past outside you.%s" % (hair, ache_)
        if q == DARK:
            return "The plates are dark and cold under your palms and %s. Nothing speaks.%s" % (hair, ache_)
        if q == SPENT:
            return "The plates have let go of your thoughts and %s; you are only sitting here now.%s" % (hair, " Your head still aches." if ns > 0.15 else "")
        if ns > 0.4:
            return "Your head aches from the inside and strangers' orders finish before your own thoughts do."
        if ns > 0.15:
            return "There is a dull ache behind your eyes, in time with the light in the plates."
        return "The plates are warm under your palms; something light rests on your hair and hums."

    def snap(self, H, dev, slot, n, ah):
        return {"nz": round(clamp(f_(ah.get("ns")) / NS_STOP), 2), "fl": 1 if self.look(dev, slot)["fil"] else 0}

    # ================================================================================================= the panel
    def exposure(self, H, hive, dev, slot, n, sm):
        ns = f_(self.look(dev, slot)["ns"])
        if self.look(dev, slot)["done"]:
            return {"nerve": 0.0, "head": 0.0}
        secs = P.horizon_s(H, hive, dev, slot, self, n, sm)
        up = max(0.0, self.ahead(hive, dev, ns, secs) - ns)
        return {"nerve": up, "head": HEAD_MAX * up / NS_STOP}

    def emergency(self, H, hive, dev, slot):
        """The override: the signal led round her first, then the filaments up."""
        st = _st(dev)
        nid = (dev.get("occ") or [None])[slot]
        if nid:
            s = self.place(dev, slot, nid)                    # (first: a new record closes the junction)
            st["sh"] = 1
            s["fil"] = False

    def lamp(self, H, hive, dev):
        st = dev.get("st") or {}
        if dev.get("broken"):
            return None
        return "grounded" if f_(st.get("gnd")) >= 1 else "shunted" if f_(st.get("sh")) >= 1 else None

    def dark(self, dev, now):
        """The plates' own light going out after the cap, 0..1."""
        pr = dev.get("proc") or {}
        if f_((dev.get("st") or {}).get("gnd")) < 1:
            return 0.0
        return clamp((now - _past(pr, "cap_t", now, now - DARK_S)) / DARK_S)

    def crowned(self, H, hive, d):
        """The women on this deck who wear the crown: walking under it, or worked by it in a device."""
        out = []
        for n in H.s.npcs.active.values():
            cr = n.d.get("crown")
            if not isinstance(cr, dict) or cr.get("hive") != hive.get("id"):
                continue
            ah = n.d.get("ahold")
            dv = (hive.get("devices") or {}).get(ah.get("dev")) if isinstance(ah, dict) else None
            deck = KS.deck_index(dv) if dv is not None else ECO.deck_of_pos(hive, n.pos)
            if deck == d:
                slack = H.now() < f_(cr.get("slack_t"), -1e9)
                out.append({"who": str(H.name_of(n.id) or "someone").split()[0][:18],
                            "dev": KS.spec(dv["kind"])["name"][:18] if dv is not None else "on her feet",
                            "grip": "slack" if slack else "%d%%" % round(100 * clamp(f_(cr.get("grip"), 0.7)))})
        return sorted(out, key=lambda r: r["who"])[:8]

    def vals(self, H, hive, dev, slot, n, sm):
        st, pr, now = dev.get("st") or {}, dev.get("proc") or {}, H.now()
        s = self.look(dev, slot if slot is not None else 0)
        occ = (dev.get("occ") or [None])[slot if slot is not None else 0]
        ah = (n.d.get("ahold") if n is not None else None)
        ns = f_(s["ns"]) if occ else 0.0
        live = self.through(hive, dev, slot if slot is not None else 0, ah) if occ else 0.0
        spent, spared = bool(occ and s["done"]), bool((ah or {}).get("ease"))
        d = KS.deck_index(dev)
        damp = clamp(f_(P.dial(dev, "damp")))
        fid = self.carried(hive, dev, ns, n, ah) if live > 0 else 0.0
        sc, tp = self.wills(ah) if occ and (ah is not None or n is None) else (0.0, 0.0)
        fe = FEELS[int(clamp(f_(st.get("fe")), 0, 3))]
        gnd, dk, sh = int(f_(st.get("gnd"))), self.dark(dev, now), self.shunted(dev)
        slack = 0.0 < f_(pr.get("slack_t"), -1e9) - now <= SLACK_S + 1.0
        rate = NS_H * (1.0 - damp) if live > 0 else 0.0 if spent and self.live(hive, dev) > 0 else -NS_REST_H
        left = (NS_STOP - ns) / rate if rate > 0 else None
        line = [clamp(f_(x, 1.0)) for x in ((hive.get("eco") or {}).get("line") or {}).get("nerve") or (1.0, 1.0, 1.0)]
        ords = [x for x in (pr["ord"] if isinstance(pr.get("ord"), list) else ())
                if isinstance(x, list) and len(x) == 2 and f_(x[0], -1.0) >= 0.0 and isinstance(x[1], str)]
        tok = [{"id": "o%d" % (int(x[0]) % 9973), "e": "t%d" % (d + 1), "t": round(clamp((now - x[0]) / SPARK_S), 2), "tone": 0,
                "label": x[1][:34]} for x in ords if 0 <= now - x[0] < SPARK_S][-3:]
        if slack or now - _past(pr, "scr_t", now, -1e9) < 6.0:
            tok.append({"id": "scr", "e": "t%d" % (d + 1), "t": 0.5, "tone": 2, "label": "a scream"})
        kin = _kin(hive)
        rows = []
        for k in kin[:7]:
            ks = k.get("st") or {}
            held = any(k.get("occ") or ())
            rows.append({"at": "Deck %d%s" % (KS.deck_index(k) + 1, ", here" if k is dev else ""),
                         "how": "broken" if k.get("broken") else "grounded" if f_(ks.get("gnd")) >= 1 else "shunted" if f_(ks.get("sh")) >= 1
                         else "empty" if not held else "carrying", "fid": "%d%%" % round(100 * f_(ks.get("fid")))})
        plate = 0.0 if gnd >= 1 and dk >= 1 else live * (1.0 - dk)
        return {
            "speaks": 1.0 if live > 0 else 0.0, "load": round(max(0.15, clamp(ns / NS_STOP)), 2) if live > 0 else 0.0, "quiet": sh or gnd >= 1, "sh": sh, "fil": bool(s["fil"]), "gnd": gnd, "dark": dk, "capped": gnd == 0,
            "silent": gnd == 2, "ns": ns, "fid": round(fid, 3), "feeling": fe if occ else "none",
            "rate": round(max(0.0, rate) / NS_H, 2) if occ else 0.0,
            "left": "reached: they will come for her" if spent else "resting" if occ and rate <= 0 else T.held_words(left * GH) if occ and left is not None else "none",
            "asleep": bool(n is not None and n.body.unconscious),
            "sig": {"hz": round(0.4 + 1.2 * live * (1.0 - damp), 2) if live > 0 else 0.0, "amp": round(0.7 * fid, 2), "ph0": 0.0},
            "head": {"brow": round(clamp(ns / NS_STOP), 2), "eyes": round(clamp(1.0 - ns), 2), "mouth": round(0.3 + 0.5 * sc, 2)},
            "plate_l": round(plate, 2), "plate_r": round(plate * (1.0 - 0.3 * tp), 2),
            "n_ord": int(s["n"]), "n_gl": int(s["gl"]), "n_sc": int(s["sc"]), "n_tp": int(s["tp"]),
            "n_strain": round(ns, 2), "n_will": round(1.0 - (1.0 - SCREAM_K * sc) * (1.0 - TAP_K * tp), 2), "n_damp": round(DAMP_K * damp, 2),
            "word": self.word(occ, n, gnd, dk, sh, live, ns, sc, tp, ords, spent, spared),
            "path": {"e": {"in": round(live, 2), "up": round(live, 2), "lf": round(plate, 2), "rt": round(plate, 2), "out": round(fid, 2),
                           "by": 1.0 if sh and gnd == 0 else 0.0, "rod": 1.0 if gnd == 2 else 0.0},
                     "n": {"her": 1 if ns > 0.35 else 0, "cap": 2 if gnd else 0}},
            "curve": {"pts": [[h, round(clamp(ns + rate * h, 0.0, max(ns, NS_STOP)), 3)] for h in range(0, 9, 2)] if occ else [], "now": 0},
            "map": {"tok": tok, "e": {"t1": round(line[0], 2), "t2": round(line[1], 2), "t3": round(line[2], 2)}},
            "crowned": self.crowned(H, hive, d), "knots": rows,
            "nd1": line[0], "nd2": line[1], "nd3": line[2],
            "cap": "off" if gnd == 1 else "rod" if gnd == 2 else "on",
            "crown_n": round(ECO._grip_f(hive, d), 2) if ECO.is_v2(hive) else 1.0,
            "back": T.held_words(clamp(f_(pr.get("silent")) - now, 0.0, GH)) if gnd == 2 and f_(pr.get("silent")) > now else "-",
        }

    def word(self, occ, n, gnd, dk, sh, live, ns, sc, tp, ords, spent=False, spared=False):
        if not occ:
            return "Nobody is at the plates. The deck's orders go the long way round."
        if gnd:
            return "The plates are dark. Nothing passes." if dk >= 1 else "The light is going out of the plates."
        if sh:
            return "The signal goes round her by the outer vein. She rests."
        if spared:
            return "Her body is failing. The knot has let go of her by itself."
        if spent:
            return "She has given enough. The signal passes her by until they come to change her."
        if n is not None and n.body.unconscious:
            return "She has fainted. Nothing passes, and nothing here wakes her."
        if live <= 0:
            return "The trunk is quiet."
        if sc > 0.5:
            return "She is filling the nerve with herself. Little else gets through."
        if tp > 0.3:
            return "Under the orders there is a second rhythm. The hive has not remarked on it."
        if ns > 0.4:
            return "Orders come out of her frayed. She answers some of them aloud."
        return ("Last through her: %s." % ords[-1][1][:60]) if ords else "Nothing but the hum of the trunk."

    # ---- the verbs --------------------------------------------------------------------------------------------------------
    def do_shunt(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot, dev["occ"][slot])               # (her own record first: a new one closes the junction)
        _st(dev)["sh"] = 1
        pr = _pr(dev)
        pr["sh_t"] = round(H.now(), 1)
        pr["ev"] = ["eased"]
        H.devices.log(dev, "shunt")

    def do_filaments(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot, dev["occ"][slot])["fil"] = False

    def do_cap(self, H, hive, dev, slot, arg, by, conn):
        _st(dev)["gnd"] = 1
        pr = _pr(dev)
        pr["cap_t"] = round(H.now(), 2)
        pr.pop("dark_felt", None)
        H.devices.log(dev, "cap", 1)

    def do_rod(self, H, hive, dev, slot, arg, by, conn):
        if self.dark(dev, H.now()) < 1.0:
            return "Wait for the plates to go dark."
        _st(dev)["gnd"] = 2
        _pr(dev)["silent"] = round(H.now() + GH, 1)           # (its effect= holds the deck's line at nothing that long)
        H.devices.log(dev, "rod", 2)

    controls = P.Controls(
        head=[W.gauge("nerve", "Nerve", src="line.nerve@deck", lo=0, hi=1, dec=2, marks=[(0.5, "nobody at the plates", 1)],
                      bands=[(0.0, 0.3, 2), (0.3, 0.6, 1)], tip="How surely this deck's orders arrive. The crowns hold by it.")],
        tabs={
            "held": [
                W.lamp("feeling", "The knot", {"calm": ("Green: calm", 0), "fear": ("White: fear", 1), "anger": ("Red-violet: anger", 2),
                                               "hope": ("Amber: hope", 0), "none": ("Nobody's", 0)}, src="fn:feeling",
                       tip="It takes on what she feels. The hive reads it as weather.", scope="slot"),
                W.meter("fid", "Fidelity", src="fn:fid", lo=0, hi=1, tip="What gets through her as it was sent.", scope="slot"),
                W.meter("strain", "Nerve strain", src="fn:ns", lo=0, hi=1, marks=[(NS_STOP, "rotation", 2)],
                        tip="Other people's orders wearing at her. It drains when the junction is shunted.", scope="slot"),
                W.section("carry", "What she carries", [
                    W.wave("sig", "The signal in her", src="fn:sig", shape="breath", scope="slot"),
                    W.note("word", "Now", src="fn:word", scope="slot"),
                    W.readout("tally", "This shift", rows=[("n_ord", "Orders through her", "fn:n_ord"), ("n_gl", "Glimpses", "fn:n_gl"),
                                                           ("n_sc", "Screams", "fn:n_sc"), ("left", "To rotation", "fn:left")], scope="slot")]),
                W.section("loss", "Where it is lost", [
                    W.bars("noise", "Noise", items=[("strain", "Her strain", "fn:n_strain"), ("will", "Her will", "fn:n_will"),
                                                    ("damp", "The damped crown", "fn:n_damp")], scope="slot"),
                    W.bars("plates", "Under her palms", items=[("l", "Left plate", "fn:plate_l"), ("r", "Right plate", "fn:plate_r")], scope="slot"),
                    W.curve("proj", "If she stays", src="fn:curve", xhi=8, yhi=0.7, xunit="h", marks=[(NS_STOP, "rotation", 2)], scope="slot"),
                    W.face("face", "Her face", src="fn:head", scope="slot")]),
                W.phrases("tap"), W.dial("damp"), W.seq("out")],
            "machine": [
                W.map("map", "The nerve", decks=[1, 2, 3],
                      nodes=[{"id": "root", "label": "Dais", "x": 0, "y": 0}] + [{"id": "d%d" % i, "label": "Deck %d" % i, "x": 1, "y": i} for i in (1, 2, 3)]
                      + [{"id": "k%d" % i, "label": "Crowns %d" % i, "x": 2, "y": i} for i in (1, 2, 3)],
                      edges=[{"id": "r%d" % i, "a": "root" if i == 1 else "d%d" % (i - 1), "b": "d%d" % i} for i in (1, 2, 3)]
                      + [{"id": "t%d" % i, "a": "d%d" % i, "b": "k%d" % i} for i in (1, 2, 3)], src="fn:map",
                      tip="Each spark is an order on its way, with its words."),
                W.flow("path", "Through the knot", src="fn:path",
                       nodes=[{"id": "trunk", "label": "Trunk", "x": 0, "y": 0.5, "kind": "nerve"}, {"id": "cap", "label": "Core and cap", "x": 0.3, "y": 0.5, "kind": "gland"},
                              {"id": "her", "label": "Her", "x": 0.6, "y": 0.5, "kind": "bone"}, {"id": "lp", "label": "Left plate", "x": 0.85, "y": 0.2, "kind": "metal"},
                              {"id": "rp", "label": "Right plate", "x": 0.85, "y": 0.8, "kind": "metal"}, {"id": "cr", "label": "Crowns", "x": 1, "y": 0.5, "kind": "nerve"}],
                       edges=[{"id": "in", "a": "trunk", "b": "cap", "res": "nerve"}, {"id": "up", "a": "cap", "b": "her", "res": "nerve"},
                              {"id": "lf", "a": "her", "b": "lp", "res": "nerve"}, {"id": "rt", "a": "her", "b": "rp", "res": "nerve"},
                              {"id": "out", "a": "her", "b": "cr", "res": "nerve"}, {"id": "by", "a": "trunk", "b": "cr", "res": "nerve"},
                              {"id": "rod", "a": "cap", "b": "trunk", "res": "power"}]),
                W.list("crowned", "Crowned on this deck", cols=[("who", "Name"), ("dev", "Where"), ("grip", "Grip")], src="fn:crowned"),
                W.meter("grip", "Crowned work done", src="fn:crown_n", lo=0, hi=1, marks=[(0.85, "with no nerve", 1)],
                        tip="How much of a crowned woman's labour at a machine of this deck the hive gets. A dead nerve costs it 0.15."),
                W.spark("trace", "Nerve, the last minutes", src="line.nerve@deck", n=60, every=1.0)],
            "hive": [
                W.bars("decks", "Nerve by deck", items=[("d1", "Deck 1", "fn:nd1"), ("d2", "Deck 2", "fn:nd2"), ("d3", "Deck 3", "fn:nd3")]),
                W.list("knots", "The trunk's knots", cols=[("at", "Where"), ("how", "State"), ("fid", "Fidelity")], src="fn:knots")],
            "tamper": [
                W.lamp("caplamp", "The core", {"on": ("Capped", 0), "off": ("Bare", 1), "rod": ("Grounded", 2)}, src="fn:cap"),
                W.seq("ground"),
                W.meter("darkm", "Plates gone dark", src="fn:dark", lo=0, hi=1, tip="The rod must wait for this. It takes the nerve into the floor, never through her."),
                W.readout("silence", "Silence", rows=[("back", "Left of it", "fn:back")])]},
        dials=[Dial("damp", "Damp the crown", unit="x", hive=0.0, lim=1.0, step=0.1, dir=1,
                    tip="Less strain for her, less fidelity for the hive. A Wright's service undoes it.")],
        verbs=[
            Verb("shunt", "care", on="slot", label="Shunt the junction", do="do_shunt", when=lambda c: "It is shunted." if c.v["sh"] else None,
                 tip="The signal goes round her by the outer vein, badly. She rests. In an hour or so they will notice."),
            Verb("tap", "care", on="slot", label="Tap a pattern on her palm plate", fx="tap", cd=60.0, arg=ArgSpec.keys("hope", "together", "wait"),
                 when=lambda c: "She is beyond your sight." if c.n is None else "She does not feel it now." if c.v["asleep"] else None),
            Verb("filaments", "release", on="slot", label="Lift the filaments", do="do_filaments",
                 when=lambda c: "They are lifted." if not c.v["fil"] else None if c.v["sh"] or c.v["broken"] else "Shunt the junction first."),
            Verb("free", "release", on="slot", label="Free her palms", fx="free", when=lambda c: "Lift the filaments first." if c.v["fil"] else None),
            Verb("cap", "sabotage", label="Unscrew the cap", hold=2.0, needs="metal", do="do_cap", effect="(step)",
                 when=lambda c: None if c.v["capped"] else "The cap is off."),
            Verb("rod", "sabotage", label="Touch the rod to the core", hold=3.0, needs="metal", do="do_rod", effect="nerve_zero:@deck:1",
                 alarm=Alarm(now=0.15, found=0.2, why="noise", noise=("crackle", 0.6)),
                 when=lambda c: "The nerve is silent already." if c.v["silent"] else None if c.v["gnd"] == 1 and c.v["dark"] >= 1.0
                 else "Wait for the plates to go dark.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
                  Step("shunt", done=lambda v: bool(v["sh"] or v["broken"])),          # (a broken knot carries nothing: nothing to shunt)
                  Step("filaments", done=lambda v: not v["fil"], ready=lambda v: bool(v["sh"] or v["broken"]), why="Shunt the junction first."),
                  Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["fil"], why="Lift the filaments first.")]),
              Seq("ground", "sabotage", on="device", label="Ground the knot", steps=[
                  Step("cap", done=lambda v: not v["capped"]),
                  Step(None, done=lambda v: v["dark"] >= 1.0, run=lambda v: v["gnd"] == 1 and v["dark"] < 1.0, prog=lambda v: v["dark"],
                       label="The plates go dark"),
                  Step("rod", done=lambda v: bool(v["silent"]), ready=lambda v: v["dark"] >= 1.0, why="Wait for the plates to go dark.")])],
        hive_verbs=("restart", "rejoin"), overload=True, states={"shunted": ("Shunted", 1), "grounded": ("Grounded", 2)},
        cos=[Cos("glow", "color", "Nerve glow hue", "#e8f0ff")], presets={"Hive": {"glow": "#e8f0ff"}, "Ice": {"glow": "#b0e0ff"}},
        logs={"order": "An order passed: {words}", "scream": "A relay screamed", "tap": "A pattern passed along the trunk",
              "slack": "The crowns of this deck hang slack", "shunt": "The junction is shunted", "rejoin": "The junction is closed again",
              "cap": "The core stands bare", "rod": "The nerve is in the floor", "restart": "The core is capped"},
        toll={"rate": "fn:load", "shunted": "fn:quiet"}, exposure=("nerve", "head"), procedure=())


def _st(dev):
    st = dev.get("st")
    if not isinstance(st, dict):
        st = dev["st"] = {}
    return st
