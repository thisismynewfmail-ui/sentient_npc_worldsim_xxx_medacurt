"""The Hollow's session subsystem (session.hollow): hives, their people, their stock, their decisions.

Everything here runs on the game thread (step, messages) except http_get, which only reads.  The manager:

* rolls once per world whether (and how many) hives grow, by the world option "hollow" (world/options.py), and founds
  them near towns, out of their sight (site.py), from a blueprint (hive_gen.py) stamped into the chunks (stamp.py) - at
  any time later too (an admin button, a UFO sent at someone with no hive near her town);
* keeps hollow.json: hives (devices, stock, knowledge, power, reach, alarm), ships, town watch, recent events;
* activates and releases the hive's people itself: aliens (index flag ax "unit") and captives (ax "captive") are never
  brought in by the generic activation pass nor lived by the town background - they are where the hive put them;
* beats the hive's heart: power, reach, the devices at work (devices.py), the Cantor's decisions (stock rotation,
  missions), drones and the vaults (logistics.py), ships (ufo.py), the human side (town_watch.py) - a v1 hive's as it
  always was (_hive_beat_v1), a factory hive's by its ledger (beat2.run) at the cadence of its distance (_beats2);
* takes people: strip (items, never clothes), the abduction record, the intake; frees them; learns what they knew;
* answers the browser: hive places for the map and travel, ships, the F6 buttons, the device panels.

The alien and captive minds are in alien_mind.py and captive_mind.py; every call into them is guarded, so a broken mind
never stops the hive.
"""
import copy
import json
import math
import os
import random
import secrets
import time
from concurrent.futures import wait as cf_wait

from ..core import errors
from ..core.rng import hash64, clamp
from ..world import blocks as B
from ..items import items as I
from ..persist import writer
from ..life.memory import GAME_HOUR, GAME_DAY
from ..life.npc import NPC
from ..world.chunk import H as CHUNK_H
from . import CASTES, CREW, DOCTRINES, TARGET_SEX, ADULT, target_ok, takeable, takeable_id, is_hollow, held_kind, \
    player_hidden, pen_room
from . import lore as LORE
from . import units as U
from . import kindspec as KS
from . import site as SITE
from . import route as ROUTE
from .stamp import Stamper, ChunkWrites, compile_hive, compile_hive2, transform, world_meta
from .devices import Devices, KINDS
from .dev_maw import band_record

ACTIVE_R = 72.0                 # the hive's people come into the world this close to the player (as everyone: npcs.ACTIVE_RADIUS)
HIVE_EXTRA = 40                 # a hive's people may fill the world this far past npcs.MAX_ACTIVE (nearest first): a big hive
                                # holds sixty and more, and no town is ever within reach of the player at the same time
HALF = 34                       # a hive reaches this far from its centre (footprint 60 + skirt 6, halved, plus a margin)
HIVE_R = 44.0                   # "inside the hive" for the player's visit and for escapes (from its centre, horizontally)
ESCAPED_R = 140.0               # a loose captive this far from her hive has got away
DECK_PENALTY = 40.0             # (v2) activation: a person on another deck than the player's, out of the halls the player
                                # can see, counts this much farther per deck between ...
RESPONDERS = ("keeper", "sentinel")     # ... but for the castes that answer what happens in the world (an order for
                                # someone in it, a captive loose, an alarm): whatever their deck, they come as v1's do
SEEN_R = 14.0                   # (v2) someone on the player's deck this close to them counts as in sight whatever the rooms
KEEPER_LATE = 90.0              # (v2) clock s past a move's reckoned time that a Keeper on his way to her is still waited for
END_LATE = 15.0                 # ... past her session's end, if she has one, only this long: the restraints open at 25
KEEPER_NEAR = 12.0              # ... and one this close to her is always left to it
LEAVE_MAX = 3                   # (v2) women of one hive, at most, who leave the world for their moves in a second (a record
                                # written each)
FAST_CLOCK = 2.0                # from this pace of the clock on nobody's legs keep step with it (people walk in real seconds)
LEAVE_FAST = 8                  # ... then the held out of the player's sight live by the clock, out of the world: this many
                                # of a hive leave it in a second at most
SEEN_OUT = 6.0                  # ... each once she is this much farther off than SEEN_R (nobody in and out at its edge)
CANTOR_EVERY = 30.0             # clock seconds between the Cantor's decisions
FREED_ALARM = 0.35                # the hive's alarm when one woman is freed (CONTROLS 3.9; later ones of a mass release: 0.10)
FAR_EVERY = 20.0                # clock seconds between two background beats of a hive far from the player
NEAR_EVERY = 1.0
BEAT_REAL = 1.0                 # (v2) real seconds at least between two beats of one hive: a fast clock makes them longer, not
                                # more of them
CATCH_DAYS = 30                 # (v2) a hive with more than a game day to live through lives it in steps of a day, one a
                                # tick - this many days of it at most
EVENTS_MAX = 60
ROLLS = {                       # world option -> (chance of any hive at all, how many at most, hives per 60 towns)
    "off": (0.0, 0, 0.0), "rare": (0.25, 1, 0.5), "sometimes": (0.55, 2, 1.0), "often": (0.85, 4, 2.0), "always": (1.0, 6, 3.0),
}
PREFILL = (0.20, 0.40)          # a new hive already holds this share of its capacity
PREFILL2 = (0.38, 0.45)         # ... a factory hive this (economy_minds.md 10.1: the share its ledger is balanced for)
PREFILL_WORK = 0.5              # ... half of them at work in its machines (economy_minds.md 10.2 H11: 35-65 % are not),
PREFILL_PEN = 0.15              # this share waiting in its pens, the rest where the allocator puts a newcomer
PREFILL_OPEN = 3.0              # game hours at most a woman found in a machine without a session's length has been in it
LEDGER_SIZE = {"small": 0.75, "medium": 1.0, "large": 1.5}      # a factory hive saved before it had a ledger: its founding
LEDGER_OWN = 1.5                # stocks for its size, its doctrine's own goods this much more (_ledger_on_load)
SIZES = ("small", "medium", "large")
FOUND_BUDGET = 0.004            # game-thread seconds a tick for founding jobs (found.FoundJob)
RESTORE_NEAR = 220.0            # at load, a v2 hive farther than its reach + this from the player gets its plan from a worker
NEW_GEN = 2                     # the generator new hives grow from: 2, the three-deck factory (hive_gen2); a hive saved
                                # without "gen" is a v1 hive (hive_gen, frozen) and keeps it
PLAN_R = 220.0                  # the browser has a v2 hive's plan message from its join on, and from when the player first
                                # comes this near (horizontally, from the hive's centre) to one founded or restored later
BUD_STEP = 0.05                 # a growth's progress reaches the browser in steps of this (send_bud)
LEVELS_EVERY = 2.0              # real seconds between two looks at the levels message (P-2) while the player is near
EDITS_MAX = 256                 # block writes a hive keeps queued for chunks not loaded (place_blocks; integration G-19)
ADMIN_KEY_FILE = "hollow_admin.key"     # the tools API's key, in the world's own folder (never in the repository)


def _cap(s):
    return s[:1].upper() + s[1:] if s else s


def _along(pts, dock):
    """Metres along a polyline (cell centres) from its first point to its point nearest the dock cell's centre - a
    station's `s` in the plan message (integration P-1 (c)).  Distances are the same in the hive's frame and the world's."""
    c = (float(dock[0]) + 0.5, float(dock[1]) + 0.5, float(dock[2]) + 0.5)
    best, run = None, 0.0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        ab = [float(b[k]) - float(a[k]) for k in range(3)]
        l2 = sum(v * v for v in ab)
        t = 0.0 if l2 <= 1e-12 else max(0.0, min(1.0, sum((c[k] - float(a[k])) * ab[k] for k in range(3)) / l2))
        q = [float(a[k]) + ab[k] * t for k in range(3)]
        d = math.dist(q, c)
        ln = math.sqrt(l2)
        if best is None or d < best[0] - 1e-9:
            best = (d, run + ln * t)
        run += ln
    return round(best[1], 2) if best is not None else 0.0


def _vec(p):
    return [round(float(v), 3) for v in p]


def _t_of(v, d=None):
    """A clock time as saved (a finite number), or d."""
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        return d
    return float(v)


def _lived_to(hive, now):
    """The clock time a v2 hive has lived to when a session begins to beat it: its ledger's (eco["t"]: the last beat of
    the session that saved it, its founding), so nothing between is skipped - now for a hive without one."""
    t = _t_of((hive.get("eco") or {}).get("t")) if isinstance(hive.get("eco"), dict) else None
    return t if t is not None and t <= now else now


def _clock_back(hive, now):
    """The world's clock set back (/time, the admin's dial) past a v2 hive's last beat: the hive's own clocks that stood
    later come back with it - its ledger's, its next decision's, its devices', the times of the moves on their way (each
    keeps the time it had left) - or it would stand still until the old hour came round again.  Returns now."""
    eco = hive.get("eco") if isinstance(hive.get("eco"), dict) else {}
    was = _t_of(eco.get("t"), now)
    for rec, keys in ((eco, ("t", "cantor_t", "gal_t")), (eco.get("cantor"), ("t",))):
        for k in keys if isinstance(rec, dict) else ():
            if _t_of(rec.get(k), now) > now:
                rec[k] = round(now, 1)
    pw = eco.get("power")
    for k in ("lit_t", "fail_t", "rel_t") if isinstance(pw, dict) else ():
        if isinstance(pw.get(k), list):
            pw[k] = [round(now, 1) if _t_of(v, now) > now else v for v in pw[k]]
    for dev in (hive.get("devices") or {}).values():
        if _t_of(dev.get("wt"), now) > now:
            dev["wt"] = round(now, 3)
        for e in (dev.get("ws") or {}).values() if isinstance(dev.get("ws"), dict) else ():
            if isinstance(e, list) and len(e) == 2 and _t_of(e[1], now) > now:
                e[1] = round(now, 3)
    back = was - now
    for m in hive.get("moves") or () if isinstance(hive.get("moves"), list) and back > 0 else ():
        if not isinstance(m, dict):
            continue
        for rec, keys in [(m, ("eta", "t"))] + [(lg, ("t0", "t1")) for lg in m.get("legs") or () if isinstance(lg, dict)]:
            for k in keys:
                if _t_of(rec.get(k)) is not None:
                    rec[k] = round(rec[k] - back, 1)
    return now


def _ledger_on_load(hive, now):
    """A factory hive saved before it had a ledger gets one, once (economy.init_eco): what a hive of its size has in
    store, more of what its doctrine's own lines make, never past what its tanks bank.  One with a ledger: its gaps
    filled and its junk made sane (economy.ensure).  True when it was given one."""
    if int(hive.get("gen", 1) or 1) < 2:
        return False
    from . import economy as ECO
    eco = hive.get("eco")
    if isinstance(eco, dict) and isinstance(eco.get("stock"), dict):
        ECO.ensure(hive)
        return False
    ECO.init_eco(hive, None, now)
    own = set()
    for k in KS.doctrine_wants(hive.get("doctrine"), 2) or ():
        own.update(KS.field(k, "makes", 2) or ())
    f = LEDGER_SIZE.get(hive.get("size"), 1.0)
    for res, n in ECO.STOCK0.items():
        hive["eco"]["stock"][res] = round(min(ECO.cap_of(hive, res), n * f * (LEDGER_OWN if res in own else 1.0)), 3)
    return True


def _records_on_load(hive):
    """The device records of an older save brought up to the kinds as they are: a state key a kind has shown since
    (Kind.st0) gets its first value; a factory hive's records the framework's own (devices.migrate_record) - a v1 hive's
    are brought to it as each is first written, as ever."""
    from .devices import migrate_record
    v2 = int(hive.get("gen", 1) or 1) >= 2
    for dev in (hive.get("devices") or {}).values():
        k = KINDS.get(dev.get("kind"))
        if k is None:
            continue
        try:
            st = dev.get("st")
            if not isinstance(st, dict):
                st = dev["st"] = {}
            for key, v in (k.st0(dev) or {}).items():
                if key not in st:
                    st[key] = copy.deepcopy(v)
            if v2:
                migrate_record(dev)
        except Exception:
            errors.report("the Hollow: an older device record", who=dev.get("id"))
    if v2:
        from . import background as BG
        for pen in hive.get("pens") or ():
            if isinstance(pen, dict) and "deck" not in pen and pen.get("cells"):
                pen["deck"] = BG.deck_at(hive, pen["cells"][0])      # (a record from before a pen knew its deck)


def _enters(kd, med, body=None):
    """May a woman enter this kind (alloc's plan row) now: the kind's own entry gate, and none of its stops passed.  Out
    of the world (body None) nobody sees her body or her face: their clauses give way (as alloc.heart_fit reads them)."""
    ctx = {"med": med if isinstance(med, dict) else {}, "body": body, "waive": kd.world_paths if body is None else None}
    if not kd.entry_fn(ctx):
        return False
    return kd.stops_fn is None or not kd.stops_fn(dict(ctx, waive=None))


def _first_station2(H, hive, who, fail):
    """first_station in a factory hive: where the Cantor's own allocator puts her (alloc.place_one over its snapshot of
    the hive: ECONOMY 4.5) - failing, a place of recovery that treats what fails; caught again after an escape, rest;
    a newcomer, holding.  The device, or None: a pen."""
    from . import alloc as A
    from . import cantor as CANTOR
    n = None if isinstance(who, dict) else who
    d = who if n is None else n.d
    nid = d.get("id")
    sm = (H.s.npcs.index.get(nid) if nid else None) or {}
    tk = d.get("taken") or sm.get("taken") or {}
    now = H.now()
    # (a record without a person - the Maw's, of someone the hive holds: devices.put_record checks who she is again)
    c = {"nid": nid, "sex": d.get("sex") or sm.get("sex") or (TARGET_SEX if nid is None else None),
         "age": d.get("age", sm.get("age", ADULT if nid is None else None)), "alive": sm.get("alive", True),
         "med": dict(d.get("med") or sm.get("med") or {}), "body": n.body if n is not None else None,
         "mind": getattr(getattr(n, "mind", None), "emotions", None) or None, "world": n is not None,
         "taken": tk, "held_h": max(0.0, (now - _t_of(tk.get("t"), now)) / GAME_HOUR)}
    whys = ("failing:%s" % fail,) if fail else ("returned", "intake") if tk.get("stage") == "loose" else ("intake",)
    snap = CANTOR.snapshot(H, hive, now)
    for why in whys:
        m = A.place_one(snap, c, why, now=now)
        dev = (hive.get("devices") or {}).get(m.dest) if m is not None else None
        if dev is not None and H.devices.free_slot(dev, nid) is not None:
            return dev
    return None


def _hers(hive, items, nid, how):
    """Things taken from someone keep whose they are and how they came (logistics' identity: "owner", "from") - in a
    factory hive, whose hoard knows them by it: a stone of hers is never the hive's own product, and what is taken
    back out of a vault is her very ring.  A v1 hive's stores: as ever."""
    if hive is None or int(hive.get("gen", 1) or 1) < 2 or not nid:
        return
    for it in items:
        it.setdefault("owner", nid)
        it.setdefault("from", how)


def _resumed(bp, now, holds):
    """`preg` of someone let go at a load, from where it stood: put forward by the time she was held - since its own
    stamp ("paused"), else since the last of `holds` there is (a device's or a stand's hold of her, her last release from
    one: that moved it already, her taking) - as the stasis rule does (devices._let_go).  What cannot be read is left as
    it is."""
    if not isinstance(bp, dict):
        return bp
    out = {k: v for k, v in bp.items() if k != "paused"}
    try:
        t0, due, at = float(bp["t0"]), float(bp["due"]), bp.get("paused")
        if at is None:
            at = max((float(h["t"]) for h in holds if isinstance(h, dict) and h.get("t") is not None), default=now)
        held = max(0.0, now - max(float(at), t0))
        out["t0"], out["due"] = round(t0 + held, 1), round(due + held, 1)
    except (KeyError, TypeError, ValueError, OverflowError):
        pass
    return out


class HollowManager:
    def __init__(self, session):
        self.s = session
        self.path = os.path.join(session.dir, "hollow.json")
        self.hives = {}             # hid -> hive record (saved)
        self.ships = None           # ufo.Ships (made lazily: it imports this module)
        self.watch = None           # town_watch.TownWatch
        self.logi = None            # logistics.Logistics
        self.events = []            # recent happenings (F10, the director)
        self.next_id = {"hive": 1, "ufo": 1}
        self.refused = None         # why the last found_hive at an admin's spot was refused ("changed": edited ground)
        self.rolled = False
        self.plans = {}             # hid -> blueprint (rebuilt from the seed; never saved)
        self.jobs = []              # founding jobs in hand (found.FoundJob), stepped a few milliseconds a tick
        self.found_log = []         # the last founding jobs: where their work ran (audit 3.4), their phases' times, refusals
        self.found_pool = None      # the Hollow's own worker process for founding (found.pool_of), retired at shutdown
        self.restoring = {}         # hid -> Future: a saved v2 hive far from the player, its plan and stamp coming from a worker
        self.builds = {}            # (seed, doctrine, size) -> a v2 plan built for founding (or its Future): a town given up
                                    # on and the next one tried use the same
        self.rng = random.Random(hash64(session.seed, "hollow"))
        self.stamper = Stamper(session)
        session.chunk_hooks.append(self._on_chunk)      # (after the stamp's safety net, before the devices push their tiles)
        self.devices = Devices(self)
        self._plans_out = set()     # hids whose plan message the browsers have had since the last join (plan_msg)
        self._buds = {}             # (hid, alcove id) -> the last growth step sent (send_bud)
        self._levels = {}           # hid -> the last levels message sent (P-2)
        self._levels_t = -1e9
        self.admin_key = secrets.token_hex(16)      # the tools API's key (G-14: admin only) - kept in the world's folder
        try:
            writer.write_bytes(os.path.join(session.dir, ADMIN_KEY_FILE), self.admin_key.encode("ascii"))
        except Exception:
            errors.report("the Hollow: writing the tools API's key")
        self._t1 = -1e9
        self._beat = {}             # hid -> clock time of its last beat
        self._beat_tt = {}          # hid -> game-tick seconds of a v2 hive's last beat (_beats2)
        self._moving = {}           # hid -> the last moves message's list the browsers had (moves_out): who is on her way
        self._fills = {}            # hid -> the women a factory hive just grown already holds, still being placed (_prefill2)
        self._looks = []            # ids of an older save's held women whose look is not cached yet (_looks_step)
        self._power_held = {}       # hid -> the power the admin holds a hive at (the tour's dark shots); never saved
        self._cantor = {}           # hid -> clock time of its Cantor's last decision
        self._gal = {}              # hid -> clock time the gallery was last looked over
        self._roll_wait = 0.0
        self._visit_t = -1e9
        self.met = False            # the player has seen one of them (or a hive) and been told what people say of them
        self.news = []              # [{"id", "t", "text"}]: word that reaches the player later (a favourite taken)
        self._parts()

    # ================================================================== parts made late (they import this module)
    def _parts(self):
        try:
            from .ufo import Ships
            self.ships = Ships(self)
        except Exception:
            errors.report("the Hollow: the ships")
            self.ships = None
        try:
            from .town_watch import TownWatch
            self.watch = TownWatch(self)
        except Exception:
            errors.report("the Hollow: the town watch")
            self.watch = None
        try:
            from .logistics import Logistics
            self.logi = Logistics(self)
        except Exception:
            errors.report("the Hollow: logistics")
            self.logi = None

    # ================================================================== small helpers
    def now(self):
        return self.s.clock.t

    def option(self):
        o = (self.s.meta.get("world_options") or {}) if isinstance(getattr(self.s, "meta", None), dict) else {}
        v = o.get("hollow", "sometimes")
        return v if v in ROLLS else "sometimes"

    def log(self, text, hive=None, kind="hollow"):
        self.events.append({"t": round(self.now(), 1), "text": text, "hive": hive})
        if len(self.events) > EVENTS_MAX:
            del self.events[:len(self.events) - EVENTS_MAX]

    def town(self, tid):
        return self.s.town_by_id.get(tid) if tid else None

    def hive_of(self, n):
        """The hive a person belongs to (an alien's) or is held by (a captive's), or None."""
        d = n if isinstance(n, dict) else getattr(n, "d", None) or {}
        hid = (d.get("hollow") or {}).get("hive") or (d.get("taken") or {}).get("hive") or (d.get("ahold") or {}).get("hive")
        return self.hives.get(hid) if hid else None

    def hive_at(self, pos, r=None, pad=0.0):
        """The living hive whose reach holds pos (r: a radius of the caller's; else the hive's own - a v2 hive reaches
        its farthest hall - or HIVE_R; pad: added to the hive's own)."""
        for h in self.hives.values():
            if not h.get("dead") and math.hypot(pos[0] - h["x"], pos[2] - h["z"]) <= (r if r is not None else
                                                                                       float(h.get("r", HIVE_R)) + pad):
                return h
        return None

    def reach_of(self, hive):
        """How far the hive reaches from its centre (horizontally): v2 its farthest walked cell + 4, v1 HIVE_R."""
        return float(hive.get("r", HIVE_R))

    def inside(self, hive, pos, pad=0.0):
        """Is pos in the hive?  v1: within the core's box (horizontally).  v2: within the compound's surface zone or a
        room's box (by deck: the land over the deep wings is not inside; layout.md 20.2) - until its plan meta is there,
        within its extent's box."""
        if int(hive.get("gen", 1) or 1) >= 2:
            r = ROUTE.inside(self, hive, pos, pad)
            if r is not None:
                return r
        b = hive.get("bounds")
        if not b:
            return math.hypot(pos[0] - hive["x"], pos[2] - hive["z"]) <= HIVE_R
        return b[0] - pad <= pos[0] <= b[2] + 1 + pad and b[1] - pad <= pos[2] <= b[3] + 1 + pad

    def follow_hold(self, n, pos):
        """Audit C1(c): where a follower under ADULT waits instead of following toward `pos` - None when she may follow
        (route.follow_hold: grown, or pos clear of every hive and MINOR_PAD round it).  npcs.py's party catch-up and
        teleports and the Follow action read it."""
        try:
            return ROUTE.follow_hold(self, n, pos)
        except Exception:
            errors.report("the Hollow: where a young follower waits", who=getattr(n, "id", None))
            return None

    def minor_place(self, n, pos):
        """Audit C1: someone under ADULT about to be put down at `pos` (a teleport, a catch-up): None when pos is clear of
        every hive (MINOR_PAD round it), else the hive's gate spot to put her at instead."""
        try:
            if not ROUTE._young(n):
                return None
            h = ROUTE.minor_hive(self, pos)
            return ROUTE.gate_spot(self, h) if h is not None else None
        except Exception:
            errors.report("the Hollow: where a young person is put down", who=getattr(n, "id", None))
            return None

    def minor_zones(self):
        """[(hive id, x, z, r)]: a circle round every hive holding all that minor_hive counts (its reach, the compound's
        corners, MINOR_PAD; one fallen silent too) - npcs._minors_out's cheap test before it asks minor_out about
        anyone."""
        return [(hid, float(h["x"]) + 0.5, float(h["z"]) + 0.5, float(h.get("r") or 44.0) + ROUTE.MINOR_PAD + 31.0)
                for hid, h in self.hives.items()]

    def _minors_clear(self):
        """Audit C1: a hive just founded may stand round someone under ADULT (a wanderer, a townsgirl, a follower; F6
        "Hive here" keeps no distance from a town): she is put out at its gate spot at once (npcs._minors_out - a hive
        new to it counts its pad as set down), before the rest of the tick, the browsers included, sees her there."""
        mgr = getattr(self.s, "npcs", None)
        if mgr is None or not hasattr(mgr, "_minors_out"):
            return
        try:
            mgr._minors_out()
        except Exception:
            errors.report("the Hollow: the young put out of a new hive")

    def minor_out(self, n, placed=False):
        """Audit C1: where someone under ADULT in the world must be put at once, or None - the hive's gate spot when she
        stands in the hive itself (its compound, a hall), or when she was set down (placed: not walked - fast travel's
        arrival beside the player before a hive's very gate, a catch-up, a drag, a hive founded round her, her first tick
        in the world) anywhere within MINOR_PAD round it.  One who walks through the pad's edge on her own way (no walk of a
        minor's ever aims into it: minor_refused) is left to walk on.  npcs._minors_out asks for everyone under ADULT."""
        try:
            if not ROUTE._young(n):
                return None
            h = ROUTE.minor_hive(self, n.pos)
            if h is None:
                return None
            if placed or self.inside(h, n.pos, 0.0):
                return ROUTE.gate_spot(self, h)
            return None
        except Exception:
            errors.report("the Hollow: a young follower kept out of a hive", who=getattr(n, "id", None))
            return None

    def minor_refused(self, n, goal):
        """Audit C1 (decisions: no one under 18 is ever routed into a hive - curious townsfolk too): is `n` under ADULT
        and the cell `goal` inside a hive (its compound, a hall on any deck) or MINOR_PAD round it?  Every walk of
        the generic actions asks (ai/actions.py Action.go through npcs.NPCManager.minor_refused: a noise heard from a
        hive's courtyard, a scream for a young guard, a wander, a flight) - no walk there at all; one already inside may
        still walk out (a goal outside).  In doubt: refused."""
        try:
            if not ROUTE._young(n) or goal is None:
                return False
            gw = (float(goal[0]) + 0.5, float(goal[1]), float(goal[2]) + 0.5)
            return ROUTE.minor_hive(self, gw) is not None
        except Exception:
            errors.report("the Hollow: a young walker's goal", who=getattr(n, "id", None))
            return True

    def deck_of(self, hive, pos):
        """0 the surface, 1-3 a v2 hive's decks below (by height; a v1 hive's deck below is 1)."""
        return ROUTE.deck_of(hive, pos)

    def level(self, hive, pos):
        """'surface' or 'under' (the factory below the compound) for a position in or near a hive."""
        return "under" if pos[1] < hive["y"] - 5 else "surface"

    def waypoints(self, hive, frm, to):
        """The legs of a walk inside a hive: between the surface and the underground halls the way runs down (or up) the
        ramp - a straight search from the gate to the cradles would cost more nodes than one search may spend (a path in
        legs through the ramp's top and bottom stays small).  A list of cells to go through before `to` (often empty)."""
        a = hive.get("a") or {}
        top, bot = a.get("ramp_top"), a.get("ramp_bottom")
        if not top or not bot:
            return []
        lf, lt = self.level(hive, frm), self.level(hive, to)
        if lf == lt:
            return []
        return [list(top), list(bot)] if lf == "surface" else [list(bot), list(top)]

    def units_of(self, hive, caste=None):
        out = []
        idx = self.s.npcs.index
        for nid in hive.get("units") or ():
            sm = idx.get(nid)
            if sm is None or not sm.get("alive"):
                continue
            if caste is not None:
                if (sm.get("hcaste") or "") != caste:
                    continue
            out.append(nid)
        return out

    def captives_of(self, hive):
        idx = self.s.npcs.index
        return [nid for nid in hive.get("captives") or () if (idx.get(nid) or {}).get("alive")]

    def npc(self, nid):
        return self.s.npcs.active.get(nid)

    def name_of(self, nid):
        try:
            return self.s.npcs.name_of(nid)
        except Exception:
            return str(nid)

    # ================================================================== persistence
    def save(self):
        if self._fills:
            self._fill_step(1e9)                        # (a hive grown a moment ago: saved with everyone it holds)
        d = {"v": 1, "rolled": self.rolled, "next_id": self.next_id, "hives": self.hives, "events": self.events[-EVENTS_MAX:],
             "met": self.met, "news": self.news[-20:]}
        if self.ships is not None:
            try:
                d["ufos"] = self.ships.to_json()
            except Exception:
                errors.report("the Hollow: saving the ships")
        if self.watch is not None:
            try:
                d["towns"] = self.watch.to_json()
            except Exception:
                errors.report("the Hollow: saving the town watch")
        if self.logi is not None:
            try:
                d["logi"] = self.logi.to_json()
            except Exception:
                errors.report("the Hollow: saving logistics")
        writer.write_json(self.path, d)

    def restore(self):
        writer.flush()
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            d = None
        if not isinstance(d, dict):
            d = {}
        self.rolled = bool(d.get("rolled"))
        self.met = bool(d.get("met"))
        self.news = [x for x in (d.get("news") or []) if isinstance(x, dict)][-20:]
        nid = d.get("next_id") if isinstance(d.get("next_id"), dict) else {}
        self.next_id = {"hive": int(nid.get("hive", 1) or 1), "ufo": int(nid.get("ufo", 1) or 1)}
        self.hives = {}
        for hid, h in (d.get("hives") or {}).items():
            if isinstance(h, dict) and h.get("id") == hid:
                self.hives[hid] = h
        self.events = [e for e in (d.get("events") or []) if isinstance(e, dict)][-EVENTS_MAX:]
        pp = getattr(getattr(self.s, "player", None), "pos", None)
        self.restoring = {}
        for h in self.hives.values():
            try:
                _records_on_load(h)
                _ledger_on_load(h, self.now())
            except Exception:
                errors.report("the Hollow: an older hive's record", who=h.get("id"))
            try:
                if int(h.get("gen", 1) or 1) >= 2 and pp is not None and \
                        math.hypot(h["x"] - pp[0], h["z"] - pp[2]) > float(h.get("r", HIVE_R)) + RESTORE_NEAR:
                    self._restore_later(h)          # (far from the player: its plan from a worker, off the load)
                else:
                    self._republish(h)              # (the player's own: at once - the ground under her is the hive's)
            except Exception:
                errors.report("the Hollow: rebuilding a hive's stamp", who=h.get("id"))
            self.devices.index_hive(h)
        if self.ships is not None:
            try:
                self.ships.from_json(d.get("ufos") or {})
            except Exception:
                errors.report("the Hollow: restoring the ships")
        if self.watch is not None:
            try:
                self.watch.from_json(d.get("towns") or {})
            except Exception:
                errors.report("the Hollow: restoring the town watch")
        if self.logi is not None:
            try:
                self.logi.from_json(d.get("logi") or {})
            except Exception:
                errors.report("the Hollow: restoring logistics")
        self._heal()
        self._heal_let_go()

    def _heal(self):
        """Index flags and device records in step after a load (a crash between two saves, an old save)."""
        mgr = self.s.npcs
        held = {}
        for h in self.hives.values():
            for dev in (h.get("devices") or {}).values():
                for slot, nid in enumerate(dev.get("occ") or ()):
                    if nid:
                        held[nid] = (h["id"], dev["id"], slot)
        for nid, sm in mgr.index.items():
            tk = sm.get("taken")
            if isinstance(tk, dict) and tk.get("stage") == "held" and tk.get("dev"):
                if held.get(nid, (None, None))[1] != tk["dev"]:
                    # the device forgot her (or never knew): trust the device - she is loose in her hive
                    tk = dict(tk)
                    tk["stage"] = "loose"
                    tk.pop("dev", None)
                    tk.pop("slot", None)
                    sm["taken"] = tk                     # (read, voice... kept)
            if sm.get("ax") and not sm.get("alive"):
                sm.pop("ax", None)
        for nid, (hid, did, slot) in held.items():
            sm = mgr.index.get(nid)
            if sm is None or not sm.get("alive"):
                hive, dev = self.devices.get(did)
                if dev is not None and 0 <= slot < len(dev["occ"]):
                    dev["occ"][slot] = None
                    self.devices._leftovers(hive, dev, slot, nid, None, None, "death" if sm is not None else "gone")
                continue
            sm["ax"] = "captive"
            sm["pinned"] = True
            tk = dict(sm.get("taken") or {})
            tk.update({"hive": hid, "stage": "held", "dev": did, "slot": slot})
            sm["taken"] = tk
        # their looks (sm["hl"]), where an older save has none: worked out a few a tick (_looks_step)
        self._looks = [nid for h in self.hives.values() for nid in h.get("captives") or ()
                       if isinstance(nid, str) and nid in mgr.index and not mgr.index[nid].get("hl")]

    def _heal_let_go(self):
        """Decisions (Dec 19): the Hollow never takes anyone the base game's `preg` is set for (hollow.takeable) - and whoever
        an older save still holds is let go at the load, whatever holds her.  Her record is read, not the index alone: the
        entry can be behind it.  (Nobody is in the world yet: records and the index only.)"""
        mgr = self.s.npcs
        ids = [nid for nid, sm in mgr.index.items() if sm.get("ax") == "captive" or sm.get("taken")]
        ids += [nid for h in self.hives.values() for nid in h.get("captives") or ()]
        for nid in dict.fromkeys(ids):
            try:
                sm = mgr.index.get(nid)
                rec = mgr.load_record(nid) if sm is not None and sm.get("alive") and nid not in mgr.active else None
                bp = ((rec.get("body") or {}).get("pregnant") or sm.get("preg")) if isinstance(rec, dict) else None
                if bp:
                    self._let_go_at_load(nid, sm, rec, bp)
            except Exception:
                errors.report("the Hollow: letting someone go at the load", who=nid)

    def _let_go_at_load(self, nid, sm, rec, bp):
        """One of them: out of her device by its own release (quiet, as at a session's bound: what it holds of her given
        back, no alarm), off a stand, a crown, a cord, out of a ship's rack and her pen; set down before her hive's gate
        and free (escaped) - the hive's alarm as it was.  bp (`preg`) goes on from where it stood (_resumed)."""
        from . import background as BG
        from . import holds as HOLDS
        mgr, now = self.s.npcs, self.now()
        tk = next((t for t in (rec.get("taken"), sm.get("taken")) if isinstance(t, dict)), {})
        hive = self.hives.get(tk.get("hive")) or next((h for h in self.hives.values() if nid in (h.get("captives") or ())), None)
        bp = _resumed(bp, now, (rec.get("ahold"), rec.get("display"), rec.get("placed"), tk))
        due = bp.get("due") if isinstance(bp, dict) else None
        self.devices.release_record(nid, "bound")   # (also where a device alone still has her: a save cut short)
        if rec.get("display") and getattr(self.s, "displays", None) is not None:
            self.s.displays.release_record(nid, "gone")
        rec = mgr.load_record(nid)
        if not isinstance(rec.get("taken"), dict):
            rec["taken"] = dict(tk)                 # (a save's junk, or none: `escaped` reads whose she was from it)
        if rec.get("crown"):
            HOLDS.crown_off_record(self, rec, "bound")
        for u in (self.ships.ships.values() if self.ships is not None else ()):
            if nid in u["cargo"]:
                u["cargo"].remove(nid)
        if isinstance(rec.get("body"), dict):
            rec["body"]["pregnant"] = bp            # (whatever a release above made of it)
        if sm.get("preg") or (isinstance(due, float) and due > now):
            sm["preg"] = bp                         # (one long past due the entry never had: her record's alone, as it was)
        rec.pop("ctx", None)                        # (what she was doing in there: nothing of it resumed before the gate)
        sm.pop("tow", None)                         # (off whoever's cord it was: cantor's background no longer carries her)
        if hive is not None:
            BG.cancel(self, hive, nid)
            hive["orders"] = [o for o in hive.get("orders") or () if not (isinstance(o, dict) and o.get("id") == nid)]
            x, y, z = ROUTE.gate_spot(self, hive)
            if self.ships is not None:
                y = self.ships._ground(x, z) + 1.01     # (nothing is in the world yet: the land's height there by the map)
            rec["pos"] = _vec((x, y, z))
            sm["pos"], sm["pos_valid"] = list(rec["pos"]), True
            mgr._note_loose(nid, sm["pos"])
        mgr._write(rec)
        alarm = hive.get("alarm", 0.0) if hive is not None else 0.0
        self.escaped(nid, hive, why="let go")
        if hive is not None:
            hive["alarm"] = alarm

    def _plan(self, hive, grid=True):
        """The hive's blueprint, rebuilt from its seed (never saved) by the generator it grew from: v1 for a hive without
        "gen" (an old save), v2 for gen 2.  A v2 plan keeps only its meta once compiled (_compile drops the grid): grid=False
        asks for the meta alone (rooms, portals, devices' specs...) without building the grid again."""
        p = self.plans.get(hive["id"])
        if p is None or (grid and int(hive.get("gen", 1)) >= 2 and p.get("grid") is None):
            p = self._build_plan(hive.get("gen", 1), hive["seed"], hive.get("doctrine", "harvest"), hive.get("size", "medium"),
                                 hive.get("grown") or ())
            self.plans[hive["id"]] = p
        return p

    @staticmethod
    def _build_plan(gen, seed, doctrine, size, grown=()):
        if int(gen or 1) >= 2:
            from .hive_gen2 import build_hive2
            return build_hive2(int(seed), doctrine, size, grown=grown)
        from .hive_gen import build_hive
        return build_hive(int(seed), doctrine, size)

    def _compile(self, hive, plan):
        """The hive's per-chunk writes (v1: cell by cell; v2: column runs and its record's devices), and for v2 the
        plan's heavy parts dropped (the grid, tiles and columns: only the meta stays for the session)."""
        if int(hive.get("gen", 1)) >= 2:
            writes = compile_hive2(hive, plan)
            plan["grid"] = None
            plan["tiles"] = None
            plan["columns"] = None
            return writes
        return compile_hive(hive, plan)

    def _republish(self, hive):
        plan = self._plan(hive)
        writes = self._compile(hive, plan)
        self.stamper.publish(hive["id"], writes)
        self._heal2(hive, plan)
        return writes

    def _heal2(self, hive, plan):
        """A v2 hive saved before its record kept them: the consoles map (from the plan meta), the grown list, the queue of
        block writes."""
        if int(hive.get("gen", 1) or 1) < 2 or not isinstance(plan, dict):
            return
        if not isinstance(hive.get("consoles"), dict):
            hive["consoles"] = self._consoles_of(hive, plan)
        if not isinstance(hive.get("grown"), list):
            hive["grown"] = []
        if not isinstance(hive.get("edits"), list):
            hive["edits"] = []
        if isinstance(hive.get("eco"), dict) and not hive["eco"].get("decks"):
            from . import economy as ECO
            ECO.init_eco(hive, plan)                    # (a ledger made at load, before the plan was here: its decks)

    def _consoles_of(self, hive, plan, to_world=None):
        """hive["consoles"] (integration N-4, G-15): "x,y,z" (a world cell - a console socket LAYOUT keeps within 7 m of a
        standing cell, or a device's anchor) -> the id of the device it works, for every console of a device in the record
        (a placement the hive has not built, or of a kind the game has no device for, has none until it grows)."""
        if to_world is None:
            to_world, _ = transform(hive, plan)
        devs = hive.get("devices") or {}
        out = {}
        for c in plan.get("consoles") or ():
            did = "%s:%s" % (hive["id"], c.get("dev"))
            cell = c.get("cell")
            if did not in devs or not cell:
                continue
            X, Y, Z = to_world(int(cell[0]), int(cell[1]), int(cell[2]))
            out["%d,%d,%d" % (X, Y, Z)] = did
        return out

    def _restore_later(self, hive):
        """A saved v2 hive's plan and stamp at load from a worker (layout.md 17.4): until they come, its people out of the
        world live as ever, walkers fall back to their plain search (route.py: no meta, no graph) and inside() to the
        record's bounds; once published, any of its chunks loaded meanwhile is stamped (the safety net, _restore_step)."""
        from . import found as FOUND
        fut = FOUND.submit(self, FOUND.restore_job, FOUND.geom_of(hive), int(hive["seed"]), hive.get("doctrine", "harvest"),
                           hive.get("size", "medium"), tuple(hive.get("grown") or ()))
        self.restoring[hive["id"]] = fut
        return fut

    def _restore_step(self):
        """Saved hives whose plan came back from the worker: their meta kept, their stamp published, their loaded chunks
        queued for stamping (nearest the player first).  One that failed is rebuilt here, at once (as before).  A session
        ticked by its caller (found.driven: a test, a tool) waits for them here."""
        from . import found as FOUND
        drv = FOUND.driven(self.s)
        for hid, fut in list(self.restoring.items()):
            if drv and not fut.done():
                cf_wait([fut], timeout=FOUND.DRIVEN_WAIT)
            if not fut.done():
                continue
            self.restoring.pop(hid, None)
            hive = self.hives.get(hid)
            if hive is None:
                continue
            r = None
            try:
                if not fut.cancelled():
                    r = fut.result()
            except Exception:
                errors.report("the Hollow: a hive's plan from the worker", who=hid)
            try:
                if r is None:
                    self._republish(hive)
                    writes = self.stamper.hives.get(hid) or {}
                else:
                    self.plans[hid] = r["meta"]
                    writes = r["writes"]
                    self.stamper.publish(hid, writes)
                    self._heal2(hive, r["meta"])
                w = self.s.world
                self.stamper.queue_loaded([k for k in writes if k in w.chunks])
            except Exception:
                errors.report("the Hollow: rebuilding a hive's stamp", who=hid)

    # ================================================================== the roll and founding
    def _maybe_roll(self):
        if self.rolled:
            return
        towns = [t for t in self.s.towns if not t.get("destroyed")]
        if not towns:
            return
        self.rolled = True
        opt = self.option()
        chance, most, per60 = ROLLS[opt]
        rng = random.Random(hash64(self.s.seed, "hollow-roll"))
        if rng.random() >= chance:
            self.log("No hive grew in this world (%s)." % opt)
            return
        n = max(1, min(most, int(round(per60 * len(towns) / 60.0 + rng.uniform(-0.4, 0.6)))))
        if opt == "always":
            n = max(2, n)
        # near which towns: any town may have one (a hive is always near some people), the bigger ones a little likelier
        pool = sorted(towns, key=lambda t: -(float(t.get("r", 40)) + rng.uniform(0, 60)))
        # (a v2 hive's halls need more room than a v1 compound, and a world dense with towns has little: every town is
        # looked at, in this order, before the roll gives up - a town with no room is given up on in a few ticks, its
        # plan kept for the next; the first n that have room grow theirs, and a roll that still falls short says so)
        self._found_q = [t["id"] for t in (pool if NEW_GEN >= 2 else pool[:n * 3])]
        self._found_n = self._found_n0 = n
        self.log("The Hollow will grow %d hive%s in this world." % (n, "" if n == 1 else "s"))

    def _found_step(self):
        """The roll's hives, one town at a time: a founding job each (the town leaves the queue when its job is done)."""
        q = getattr(self, "_found_q", None)
        if not q or getattr(self, "_found_n", 0) <= 0:
            if q and getattr(self, "_found_n", 0) <= 0:
                self._found_q = []
            return
        job = getattr(self, "_found_job", None)
        if job is not None:
            if job.done or job not in self.jobs:
                self._found_job = None
                if q and q[0] == getattr(job, "tid", None):
                    q.pop(0)
                if job.hive is not None:
                    self._found_n -= 1
                if not q and self._found_n > 0:
                    n0 = int(getattr(self, "_found_n0", 0) or 0)
                    self.log("The Hollow found room for only %d of its %d hives: no town has room for another."
                             % (max(0, n0 - self._found_n), n0))
            return
        tid = q[0]
        t = self.town(tid)
        if t is None:
            q.pop(0)
            return
        rng = random.Random(hash64(self.s.seed, "hollow-found", tid, len(self.hives)))
        if NEW_GEN < 2:
            q.pop(0)
            if self.found_hive(t, rng) is not None:
                self._found_n -= 1
            return
        job = self.start_found(t, rng)
        job.tid = tid
        self._found_job = job

    def found_hive(self, town, rng=None, doctrine=None, size=None, at=None, why="roll", gen=None):
        """A new hive beside `town` (or at `at` = (x, z), an admin's choice): sited, planned, stamped, peopled and stocked,
        at once.  gen: the generator (default NEW_GEN; 1 grows a v1 hive, as an old save has).  Returns the hive record or
        None (no site; for `at`, ground that will not do - self.refused says why).  The game's own founding goes through
        start_found (a job a few milliseconds a tick); this runs the same job to its end (tests, tools)."""
        gen = NEW_GEN if gen is None else int(gen)
        rng = rng or random.Random(self.rng.random())
        try:
            if gen >= 2:
                from .found import FoundJob
                self.refused = None
                h = FoundJob(self, town, rng, doctrine, size, at, why, gen).run()
            else:
                h = self._found(town, rng, doctrine, size, at, why, gen)
        except Exception:
            errors.report("the Hollow: founding a hive")
            return None
        if h is not None:
            self._minors_clear()                        # (audit C1: grown round someone under ADULT - out at once)
        return h

    def start_found(self, town, rng=None, doctrine=None, size=None, at=None, why="roll", gen=None, on_done=None):
        """Found a hive as a job (layout.md 17.4: its plan built in a worker, its siting and the rest in slices of the
        game's ticks): on_done(job) when it is done (job.hive, job.refused).  A v1 hive (gen 1) is founded at once."""
        gen = NEW_GEN if gen is None else int(gen)
        rng = rng or random.Random(self.rng.random())
        if gen < 2:
            h = self.found_hive(town, rng, doctrine, size, at, why, gen)
            if on_done is not None:
                class _J:
                    pass
                j = _J()
                j.hive, j.refused, j.done, j.at = h, self.refused, True, at
                on_done(j)
            return None
        from .found import FoundJob
        if at is not None:
            self.refused = None
        job = FoundJob(self, town, rng, doctrine, size, at, why, gen, on_done=on_done)
        self.jobs.append(job)
        return job

    def _jobs_step(self):
        """The founding jobs in hand, oldest first, within FOUND_BUDGET of a tick (a session ticked by its caller - found.
        driven: a test, a tool - has no tick to keep on time: its jobs run as far as they go, waiting on the worker)."""
        if not self.jobs:
            if self.builds and not getattr(self, "_found_q", None):
                self.builds.clear()                 # (plans built for hives that never grew: nobody will try them again)
            return
        from . import found as FOUND
        budget = 1e9 if FOUND.driven(self.s) else FOUND_BUDGET
        t0 = time.perf_counter()
        for job in list(self.jobs):
            left = budget - (time.perf_counter() - t0)
            if left <= 0:
                break
            try:
                job.step(left)
            except Exception:
                errors.report("the Hollow: a founding job")
                job.done = True
            if job.done:
                self.jobs.remove(job)

    @staticmethod
    def cap(s_):
        return _cap(s_)

    def _new_record(self, hid, seed, doctrine, size, site, town, why, gen=1):
        """A new hive's record before its plan is laid in (_make_record)."""
        s = self.s
        hive = {"id": hid, "seed": seed, "doctrine": doctrine, "size": size, "x": int(site["x"]), "z": int(site["z"]),
                "y": int(site["y"]), "rot": int(site["rot"]), "hidden": bool(site.get("hidden")), "near": town["id"] if town else None,
                "founded": round(self.now(), 1), "year": getattr(getattr(s, "hist", None), "present_year", None), "why": why,
                "name": LORE.human_hive_name(s.seed, hid, town.get("name") if town else None),
                "alien_name": LORE.alien_hive_name(s.seed, hid), "visited": False, "found_by": None, "devices": {}, "pens": [],
                "stands": [], "units": [], "captives": [], "cantor": None, "known": {}, "known_places": {}, "lures": {},
                "faces": 0, "power": 1.0, "reach": 0.6, "alarm": 0.0, "lumen": 12, "parts": 0, "vault_q": [], "money": 0.0,
                "stats": {"taken": 0, "freed": 0, "gems": 0, "geodes": 0, "parts": 0, "lost": 0, "missions": 0},
                "missions": [], "dead": False, "a": {}}
        if gen >= 2:
            hive["gen"] = gen
            if int(getattr(s.wm, "worldgen", 0) or 0) >= 4:
                hive["apron"] = 1                           # (the land round it graded: stamp.py)
        return hive

    def _make_record(self, hive, plan, gen=1):
        """A hive's record from its plan (world coordinates): its bounds, the anchors the minds and devices read, its rooms,
        devices (only of the live kinds: kindspec.live) and pens - and a v2 hive's own fields (_record2)."""
        hid = hive["id"]
        to_world, rot = transform(hive, plan)
        w, d, sk = plan["w"], plan["d"], plan.get("skirt", 6)
        xs, zs = [], []
        corners = ((0, 0), (w - 1, d - 1), (0, d - 1), (w - 1, 0))
        if gen >= 2:
            ex = plan["extent"]
            corners = ((ex[0], ex[1]), (ex[2], ex[3]), (ex[0], ex[3]), (ex[2], ex[1]))
        for (lx, lz) in corners:
            X, _, Z = to_world(lx, 0, lz)
            xs.append(X)
            zs.append(Z)
        hive["bounds"] = [min(xs), min(zs), max(xs), max(zs)]

        def wv(c):
            return list(to_world(*c)) if c else None
        a = hive["a"]
        a["gate_out"] = wv((plan.get("gate") or {}).get("outside"))
        a["gate_in"] = wv((plan.get("gate") or {}).get("inside"))
        a["gate_doors"] = [wv(c) for c in (plan.get("gate") or {}).get("doors") or ()]
        a["pad"] = wv(plan.get("pad"))
        a["ramp_top"] = wv((plan.get("ramp") or {}).get("top"))
        a["ramp_bottom"] = wv((plan.get("ramp") or {}).get("bottom"))
        a["nexus"] = wv(plan.get("nexus"))
        a["skinvat"] = wv(plan.get("skinvat"))
        a["rest"] = [wv(c) for c in plan.get("rest") or ()]
        a["patrol"] = [wv(c) for c in plan.get("patrol") or ()]
        a["spawn"] = [wv(c) for c in plan.get("spawn") or ()]
        a["vaults"] = [wv(c) for c in plan.get("vaults") or ()]
        a["gullet"] = wv(plan.get("gullet"))
        a["belts"] = [list(to_world(c[0], c[1], c[2])) + [(int(c[3]) + rot) & 3] for c in plan.get("belts") or ()]
        a["rooms"] = {}
        for name, box in (plan.get("rooms") or {}).items():
            if isinstance(box, dict):
                box = box["box"]                          # (a v2 room: {"deck", "kind", "box", ...})
            p0 = to_world(box[0], box[1], box[2])
            p1 = to_world(box[3], box[4], box[5])
            a["rooms"][name] = [min(p0[0], p1[0]), min(p0[1], p1[1]), min(p0[2], p1[2]), max(p0[0], p1[0]), max(p0[1], p1[1]),
                                max(p0[2], p1[2])]
        if gen >= 2:
            self._record2(hive, plan, to_world, rot)
        for spec in plan.get("devices") or ():
            k = spec.get("kind")
            if k == "stand":
                hive["stands"].append(wv(spec["a"]))
                continue
            if k == "pen" or k not in KINDS or not KS.live(k):      # (a stub's place stays an empty bay)
                continue
            dev = self.devices.make(hive, spec, to_world, rot)
            hive["devices"][dev["id"]] = dev
        for pen in plan.get("pens") or ():
            hive["pens"].append({"id": "%s:%s" % (hid, pen.get("id")), "cells": [wv(c) for c in pen.get("cells") or ()],
                                 "door": wv(pen.get("door")), "outside": wv(pen.get("outside")), "inside": wv(pen.get("inside")),
                                 "surface": bool(pen.get("surface")), "occ": []})
            if gen >= 2:
                hive["pens"][-1]["deck"] = int(pen.get("deck", 1))      # (whose power lights it: economy, the Cantor)
        if gen >= 2:
            hive["consoles"] = self._consoles_of(hive, plan, to_world)
            from . import economy as ECO
            ECO.init_eco(hive, plan, self.now())        # (its ledger, from its founding on: ECONOMY 1.3)

    def _found(self, town, rng, doctrine, size, at, why, gen=1):
        """Founding at once (the v1 generator's way: siting, plan, record, stamp, people, prefill in one call)."""
        s = self.s
        self.refused = None
        if at is not None:
            x, z = int(at[0]), int(at[1])
            try:
                from ..ai import routes as R
                lm = R.landmap(s.wm)
                y = int(round(lm.column(x, z)[0]))
            except Exception:
                y = 64
            site = {"x": x, "z": z, "y": y, "rot": rng.randrange(4), "hidden": False, "d": 0.0}
        else:
            p = s.player
            avoid = (p.pos[0], p.pos[2], 160.0) if why != "admin" else None
            site = SITE.choose_site(s, town, rng, HALF, hives=list(self.hives.values()), avoid=avoid)
        if site is None:
            self.log("No place for a hive near %s." % town.get("name"))
            return None
        hid = "h%d" % self.next_id["hive"]
        self.next_id["hive"] += 1
        seed = int(hash64(s.seed, "hive", hid) % 2000000000)
        doctrine = doctrine if doctrine in DOCTRINES else rng.choice(DOCTRINES)
        size = size if size in SIZES else rng.choice(("small", "medium", "medium", "large"))
        hive = self._new_record(hid, seed, doctrine, size, site, town, why, gen)
        plan = self._build_plan(gen, seed, doctrine, size)
        self.plans[hid] = plan
        self._make_record(hive, plan, gen)
        writes = self._compile(hive, plan)
        if at is not None and not all(SITE._chunks_free(s, k[0] << 4, k[1] << 4, (k[0] << 4) + 15, (k[1] << 4) + 15)
                                      for k, e in writes.items() if e.cols or e.cells or e.tiles or e.runs):
            # an admin's own spot (F6 "Hive here"): only on ground nobody has changed.  A chunk edited (touched in memory:
            # built on, dug, a door opened) or saved is never stamped (stamp.py), so the hive would grow there with holes
            # in it - devices without their blocks, halls never dug (choose_site never picks such ground for a rolled
            # hive).  Refused, and nothing of it is kept: no record, plan, stamp or people, its id not used up
            self.plans.pop(hid, None)
            self.next_id["hive"] -= 1
            self.refused = "changed"
            self.log("No hive could grow at %d, %d: the ground there has been changed." % (x, z))
            return None
        self.hives[hid] = hive
        self.devices.index_hive(hive)
        self.stamper.publish(hid, writes)
        hive["chunks"] = [list(k) for k in sorted(writes.keys())]
        if gen >= 2 and at is None:
            self.stamper.queue_loaded(list(writes.keys()))    # (off the critical path: a few chunks a tick, nearest first)
        else:
            self.stamper.stamp_loaded(list(writes.keys()))    # (v1; F6 "Hive here": at once, beside the player)
        self._people(hive, rng, town)
        self._prefill(hive, rng, town)
        self.log("%s grew beside %s." % (_cap(hive["name"]), town.get("name") if town else "the wilds"), hid)
        self.broadcast_hives()
        return hive

    def _record2(self, hive, plan, to_world, rot):
        """A v2 hive's record from its plan (layout.md 15): v1's anchors keep their meaning (the gate, the pad, the turned
        ramp's ends, the nexus, the skin vat, the rest niches surface first, the surface patrol, every spawn point, deck 1's
        vaults and gullet, every belt line's cells, every room) so the old kinds and minds work as in a v1 hive; the decks'
        own (belt lines, gullets, decks, doors, patrols, posts, spawn points and rest niches by deck, stations) are added;
        the reach, extent and zones.  Devices are made only of the live kinds (kindspec.live): every other placement
        is an empty bay."""
        def wv(c):
            return list(to_world(*c)) if c else None
        a = hive["a"]
        oy = int(hive["y"])
        a["belt_lines"] = [{"id": ln["id"], "deck": ln["deck"], "gullet": wv(ln["gullet"]),
                            "cells": [list(to_world(c[0], c[1], c[2])) + [(int(c[3]) + rot) & 3] for c in ln["cells"]]}
                           for ln in plan.get("belt_lines") or ()]
        a["gullets"] = [{"id": g_["id"], "deck": g_["deck"], "a": wv(g_["a"]), "s": wv(g_["s"]), "dock": wv(g_["dock"])}
                        for g_ in plan.get("gullets") or ()]
        a["decks"] = [{"id": dk["id"], "name": dk["name"], "feet": oy + dk["feet"], "floor": oy + dk["floor"],
                       "top": oy + dk["top"], "band": [oy + dk["band"][0], oy + dk["band"][1]]} for dk in plan.get("decks") or ()]
        a["doors"] = [{"id": d_["id"], "deck": d_["deck"], "cells": [wv(c) for c in d_["cells"]], "f": (int(d_["f"]) + rot) & 3,
                       "sap": bool(d_["sap"]), "role": d_["role"]} for d_ in plan.get("doors") or ()]
        a["patrols"] = [[wv(c) for c in pts] for pts in plan.get("patrols") or ()]
        a["spawn_by_deck"] = [[wv(c) for c in pts] for pts in plan.get("spawn_by_deck") or ()]
        a["rest_by_deck"] = [[wv(c) for c in pts] for pts in plan.get("rest_by_deck") or ()]
        a["posts"] = [{"k": p_["k"], "deck": p_["deck"], "p": wv(p_["p"]), "f": (int(p_["f"]) + rot) & 3, "room": p_["room"]}
                      for p_ in plan.get("posts") or ()]
        a["stations"] = [{"dev": "%s:%s" % (hive["id"], st["dev"]), "deck": st["deck"], "name": st["name"], "dock": wv(st["dock"]),
                          "stand": wv(st["stand"]), "run": st["run"]} for st in plan.get("stations") or ()]
        hive["extent"] = list(hive["bounds"])
        hive["half"] = int(plan["half"])
        hive["r"] = float(plan["radius"])
        hive["escaped_r"] = max(ESCAPED_R, hive["r"] + 60.0)
        hive["zones"] = []
        for zn in plan.get("zones") or ():
            b = zn["box"]
            p0, p1 = to_world(b[0], 0, b[1]), to_world(b[2], 0, b[3])
            hive["zones"].append({"deck": zn["deck"], "box": [min(p0[0], p1[0]), min(p0[2], p1[2]), max(p0[0], p1[0]),
                                                              max(p0[2], p1[2])], "y": [oy + zn["y"][0], oy + zn["y"][1]]})
        hive["doors"] = {}
        hive["grown"] = []                          # (the one list of devices grown since: N-17; grow_device)
        hive["edits"] = []                          # (block writes queued for chunks not loaded: place_blocks)

    # ------------------------------------------------------------------ the hive's people
    def _people(self, hive, rng, town):
        mgr = self.s.npcs
        crew = dict(CREW.get(hive["size"], CREW["medium"]))
        culture = (town or {}).get("culture") or "hearth"
        spawn = [c for c in hive["a"].get("spawn") or () if c] or [[hive["x"], hive["y"] + 1, hive["z"]]]
        rest = [c for c in hive["a"].get("rest") or () if c]
        guards = None
        sbd = [[c for c in pts if c] for pts in hive["a"].get("spawn_by_deck") or ()]
        if sbd and sbd[0]:
            # (v2) the Sentinels' homes: most on the surface (the gate, the courtyard), a third below on deck 1 (the ramp's
            # foot, the towers' heads) - the spawn points are listed deck by deck, so taking them in turn would put every
            # Sentinel on deck 1
            n = crew.get("sentinel", 0)
            up = n - n // 3
            guards = [sbd[0][k % len(sbd[0])] for k in range(up)]
            below = sbd[1] if len(sbd) > 1 and sbd[1] else sbd[0]
            guards += [below[k % len(below)] for k in range(n - up)]
        i = 0
        k_s = 0
        hist = getattr(self.s, "hist", None)
        for caste in ("cantor", "mask", "pilot", "seeker", "reaper", "keeper", "wright", "sentinel", "drone"):
            for _ in range(crew.get(caste, 0)):
                nid = mgr.new_id()
                d = U.make_alien(rng, nid, hive, caste, culture, hist, self.s.seed)
                if caste == "sentinel" and guards:
                    c = guards[k_s % len(guards)]
                    k_s += 1
                else:
                    c = rest[i % len(rest)] if rest and caste not in ("sentinel",) else spawn[i % len(spawn)]
                i += 1
                d["pos"] = [c[0] + 0.5, c[1] + 0.01, c[2] + 0.5]
                d["state"] = "background"
                d["hollow"]["home"] = list(c)
                mgr._register(d)
                sm = mgr.index[nid]
                sm.update({"ax": "unit", "pos": list(d["pos"]), "pos_valid": True, "hcaste": caste, "loc": {"kind": "street", "key": None}})
                mgr._write(d)
                hive["units"].append(nid)
                if caste == "cantor":
                    hive["cantor"] = nid
                mgr._note_loose(nid, sm["pos"])

    def _prefill(self, hive, rng, town):
        """A hive found already holding people (20-40% of its capacity): women taken on the roads before anyone knew it
        was there, spread over its devices and pens in every state.  A factory hive: _prefill2, at once in a session its
        caller ticks, else a few women a tick (_fill_step)."""
        if int(hive.get("gen", 1) or 1) >= 2 and isinstance(hive.get("eco"), dict):
            from . import found as FOUND
            fill = self._prefill2(hive, rng)
            if FOUND.driven(self.s):
                for _ in fill:
                    pass
            else:
                self._fills[hive["id"]] = fill
            return
        mgr = self.s.npcs
        cap = self.capacity_of(hive)
        want = int(round(cap * rng.uniform(*PREFILL)))
        if want <= 0:
            return
        towns = sorted([t for t in self.s.towns if not t.get("destroyed")],
                       key=lambda t: math.hypot(t["x"] - hive["x"], t["z"] - hive["z"]))[:12]
        if not towns:
            return
        by_kind = {}
        for dev in hive["devices"].values():
            k = KINDS.get(dev["kind"])
            if k is None or not k.holds or not k.capacity:
                continue
            for s_ in range(int(dev.get("slots", 1))):
                by_kind.setdefault(dev["kind"], []).append((dev, s_))
        for lst in by_kind.values():
            rng.shuffle(lst)
        # every kind of device has someone in it, the doctrine's twice as often (a harvest hive's frames, a choir hive's
        # alcoves...): a round over the kinds, the doctrine's kinds coming up twice in each round
        fav = KS.prefill_fav(hive.get("doctrine"), 1)
        kinds = sorted(by_kind.keys(), key=lambda k_: rng.random())
        slots = []
        while any(by_kind.values()):
            for k_ in kinds:
                for _ in range(2 if k_ in fav else 1):
                    if by_kind.get(k_):
                        slots.append(by_kind[k_].pop())
        hist = getattr(self.s, "hist", None)
        pens = list(hive.get("pens") or [])
        made = 0
        for i in range(want):
            t = towns[min(len(towns) - 1, int(abs(rng.gauss(0, 3))))]
            nid = mgr.new_id()
            d = U.make_traveller(rng, nid, t, hist)
            if not target_ok(d.get("sex"), d.get("age")):
                continue
            d["state"] = "background"
            d["pos"] = [hive["x"] + 0.5, hive["y"] + 1.01, hive["z"] + 0.5]
            items, money = U.strip_items(d)
            self._stow(hive, items, money)
            held_days = rng.uniform(0.5, 12.0)
            d["taken"] = {"hive": hive["id"], "by": None, "t": round(self.now() - held_days * GAME_DAY, 1), "how": "road",
                          "from": None, "town": t["id"], "mark": False, "stage": "loose", "items": len(items), "known": {}}
            d["med"] = {"plasma": 0.0, "bone": 1.0, "hush": clamp(held_days / 12.0 * 0.6), "strain": 0.0, "hoarse": 0.0,
                        "memgap": []}
            band_record(hive, d, nid)                   # (through the Maw long since: the hive's band on her wrist, no glyph)
            mgr._register(d)
            sm = mgr.index[nid]
            sm.update({"ax": "captive", "pos": list(d["pos"]), "pos_valid": True, "loc": {"kind": "street", "key": None},
                       "taken": {"hive": hive["id"], "stage": "loose"}, "wallet": 0.0, "med": dict(d["med"])})
            band_record(hive, sm, nid)                  # (the index's mirror of it: dev_maw's one door)
            mgr._write(d)
            hive["captives"].append(nid)
            hive["stats"]["taken"] += 1
            placed = False
            # most in devices, some in the pens (rested stock waiting for a station)
            if slots and (rng.random() < 0.8 or not pens):
                while slots and not placed:
                    dev, s_ = slots.pop(0)
                    if dev["occ"][s_]:
                        continue
                    placed = self.devices.put_record(nid, dev["id"], s_, by=hive.get("cantor"), how="road") is None
            if not placed and pens:
                placed = self.pen_put_record(hive, self.pen_for(hive), nid)
            made += 1
            try:
                if self.watch is not None:
                    self.watch.missing_old(t["id"], nid, held_days)
            except Exception:
                errors.report("the Hollow: an old disappearance")
        self.log("%s already holds %d people." % (_cap(hive["name"]), made), hive["id"])

    def _prefill2(self, hive, rng):
        """A factory hive is found at work (economy_minds.md 4.5, 10.1): the women it holds already - PREFILL2 of its
        capacity, taken on the roads before anyone knew of it - half of them in its machines (the wheels first: what
        everything else draws on; then a round over the working kinds, the doctrine's own twice in each), each let in by
        the kind's own gate and somewhere in the middle of her session (its end staggered, her body brought up to it by
        the device's own first turn: her clock stands where it began), a few in the pens, the rest where the Cantor's
        allocator puts a newcomer (first_station).  Their belongings are in the hoard, each thing hers by name.  A
        generator, one woman a step."""
        from . import alloc as A
        from . import background as BG
        from .devices import session_s
        mgr = self.s.npcs
        want = int(round(self.capacity_of(hive) * rng.uniform(*PREFILL2)))
        towns = sorted([t for t in self.s.towns if not t.get("destroyed")],
                       key=lambda t: math.hypot(t["x"] - hive["x"], t["z"] - hive["z"]))[:12]
        if want <= 0 or not towns:
            return
        rows = A.plan_of(None).kinds
        n_work, n_pen = int(round(want * PREFILL_WORK)), int(round(want * PREFILL_PEN))
        free = {}                                       # a working kind -> its places [(device, slot)]
        for dev in hive["devices"].values():
            kd = rows.get(dev["kind"])
            if kd is not None and kd.work and kd.greedy and kd.capacity:
                free.setdefault(dev["kind"], []).extend((dev, s_) for s_ in range(int(dev.get("slots", 1))))
        for k_ in sorted(free):
            rng.shuffle(free[k_])
        seats = []
        for k_ in KS.kinds_making("power", 2):
            seats += free.pop(k_, [])
        del seats[max(1, n_work // 2):]
        fav = KS.prefill_fav(hive.get("doctrine"), 2, (self.plans.get(hive["id"]) or {}).get("counts"))
        kinds = sorted(sorted(free), key=lambda k_: (k_ not in fav, rng.random()))
        while len(seats) < n_work and any(free.values()):
            for k_ in kinds:
                for _ in range(2 if k_ in fav else 1):
                    if free[k_]:
                        seats.append(free[k_].pop())
        del seats[n_work:]
        rest = ["pen"] * n_pen + ["first"] * max(0, want - len(seats) - n_pen)
        rng.shuffle(rest)
        hist = getattr(self.s, "hist", None)
        made = 0
        for _ in range(want):
            if self.hives.get(hive["id"]) is not hive or hive.get("dead"):
                return
            t = towns[min(len(towns) - 1, int(abs(rng.gauss(0, 3))))]
            nid = mgr.new_id()
            d = U.make_traveller(rng, nid, t, hist)
            if not target_ok(d.get("sex"), d.get("age")):
                continue
            now = self.now()
            d["state"] = "background"
            d["pos"] = [hive["x"] + 0.5, hive["y"] + 1.01, hive["z"] + 0.5]
            items, money = U.strip_items(d)
            self._stow(hive, items, money, owner=nid, frm="road")
            held_days = rng.uniform(0.5, 12.0)
            d["taken"] = {"hive": hive["id"], "by": None, "t": round(now - held_days * GAME_DAY, 1), "how": "road",
                          "from": None, "town": t["id"], "mark": False, "stage": "taken", "items": len(items), "known": {}}
            d["med"] = {"plasma": 0.0, "bone": 1.0, "hush": round(clamp(held_days / 12.0 * 0.6), 4),
                        "strain": round(rng.uniform(0.0, 0.2), 4), "hoarse": round(rng.uniform(0.0, 0.15), 4), "memgap": []}
            band_record(hive, d, nid)                   # (through the Maw long since: the hive's band on her wrist, no glyph)
            mgr._register(d)
            sm = mgr.index[nid]
            sm.update({"ax": "captive", "pos": list(d["pos"]), "pos_valid": True, "loc": {"kind": "street", "key": None},
                       "taken": {"hive": hive["id"], "stage": "taken"}, "wallet": 0.0, "med": dict(d["med"])})
            band_record(hive, sm, nid)                  # (the index's mirror of it: dev_maw's one door)
            mgr._write(d)
            hive["captives"].append(nid)
            hive["stats"]["taken"] += 1
            seat = next((s_ for s_ in seats if _enters(rows[s_[0]["kind"]], d["med"])), None)
            placed = False
            if seat is not None:
                seats.remove(seat)
                dev, s_ = seat
                T = session_s(self, hive, dev, s_, d["med"])
                gone = rng.uniform(0.0, 0.9) * (T if T is not None else PREFILL_OPEN * GAME_HOUR)
                if self.devices.put_record(nid, dev["id"], s_, by=hive.get("cantor"), how="road",
                                           end_t=now + T - gone if T is not None else None) is None:
                    BG.left_world(self, nid, now - gone)
                    placed = True
            elif rest and rest.pop() == "first":
                placed = self._to_first_station(hive, d, "road")
            if not placed and hive.get("pens"):
                self.pen_put_record(hive, self.pen_for(hive), nid)
            made += 1
            try:
                if self.watch is not None:
                    self.watch.missing_old(t["id"], nid, held_days)
            except Exception:
                errors.report("the Hollow: an old disappearance")
            yield made
        self.log("%s already holds %d people." % (_cap(hive["name"]), made), hive["id"])

    def _to_first_station(self, hive, rec, how):
        """Someone out of the world put in her first station (first_station); False when there is none for her: a pen."""
        dev = self.first_station(hive, rec)
        return dev is not None and \
            self.devices.put_record(rec["id"], dev["id"], None, by=hive.get("cantor"), how=how) is None

    def _fill_step(self, budget=None):
        """The women the factory hives just grown hold already (_prefill2), one after another within FOUND_BUDGET of a
        tick (budget: these seconds instead; a save finishes them first)."""
        t0 = time.perf_counter()
        budget = FOUND_BUDGET if budget is None else budget
        for hid in list(self._fills):
            while True:
                try:
                    next(self._fills[hid])
                except StopIteration:
                    del self._fills[hid]
                    break
                except Exception:
                    errors.report("the Hollow: the women a new hive already holds", who=hid)
                    del self._fills[hid]
                    break
                if time.perf_counter() - t0 >= budget:
                    return

    def _looks_step(self, n=2):
        """An older save's held women out of the world: their looks (sm["hl"]: the figures the browser draws behind the
        far glass) worked out from their records once, n of them a tick at most, and shown on their places."""
        mgr = self.s.npcs
        while self._looks and n > 0:
            nid = self._looks.pop()
            sm = mgr.index.get(nid)
            if sm is None or not sm.get("alive") or nid in mgr.active or sm.get("hl") or not isinstance(sm.get("taken"), dict):
                continue                                # (in the world: her first tick in her place writes it)
            n -= 1
            try:
                rec = mgr.load_record(nid)
                look = self.devices._look_rec(sm, rec) if rec is not None else None
                hive, dev = self.devices.get(sm["taken"].get("dev"))
                slot = sm["taken"].get("slot")
                if look and dev is not None and isinstance(slot, int) and dev["occ"][slot:slot + 1] == [nid]:
                    self.devices._look_slot(dev, slot, look)
                    self.devices.touch(dev)
            except Exception:
                errors.report("the Hollow: a look for the crowd", who=nid)

    # ------------------------------------------------------------------ pens
    def pen_capacity(self, hive):
        """The people the hive's pens hold: PEN_ROOM each (hollow.pen_room)."""
        return sum(pen_room(p) for p in hive.get("pens") or ())

    def capacity_of(self, hive):
        """The people a hive can keep: its devices' places that count (Devices.capacity) and its pens' room.  The prefill and
        the Cantor's takings (cantor._capacity_left) both read this."""
        return self.devices.capacity(hive) + self.pen_capacity(hive)

    def pen_for(self, hive):
        """The pen to shut someone in: the emptiest with room, else (every pen full: nobody is ever left nowhere) the
        emptiest of all.  None when the hive has no pens."""
        pens = [p for p in hive.get("pens") or () if p.get("cells")]
        if not pens:
            return None
        room = [p for p in pens if len(p.get("occ") or ()) < pen_room(p)]
        return min(room or pens, key=lambda p: len(p.get("occ") or ()))

    def pen_put_record(self, hive, pen, nid):
        """Someone out of the world shut in a pen (standing on one of its cells; the ordinary captivity takes over when she
        comes into the world)."""
        mgr = self.s.npcs
        cells = pen.get("cells") or []
        if not cells:
            return False
        sm = mgr.index.get(nid)
        rec = mgr.load_record(nid)
        if sm is None or rec is None:
            return False
        occ = pen.setdefault("occ", [])
        c = cells[len(occ) % len(cells)]
        pos = [c[0] + 0.5, c[1] + 0.01, c[2] + 0.5]
        rec["pos"] = pos
        if int(hive.get("gen", 1) or 1) >= 2:
            rec.pop("crown", None)                      # (off the loom or the wheel: the crown stays there, as when a
                                                        #  machine without one takes her: Devices.put_record)
        tk = rec.setdefault("taken", {"hive": hive["id"]})
        tk["stage"] = "pen"
        tk["pen"] = pen["id"]
        mgr._write(rec)
        if nid not in occ:
            occ.append(nid)
        sm.update({"pos": pos, "pos_valid": True, "ax": "captive", "pinned": True})
        self.devices._look_rec(sm, rec)                 # (her look, once: the figures drawn of her out of the world)
        sm["taken"] = {"hive": hive["id"], "stage": "pen", "pen": pen["id"]}
        mgr._note_loose(nid, pos)
        return True

    def pen_of(self, hive, pid):
        for p in hive.get("pens") or ():
            if p.get("id") == pid:
                return p
        return None

    def pen_at(self, hive, pos):
        c = (int(math.floor(pos[0])), int(math.floor(pos[1] + 0.05)), int(math.floor(pos[2])))
        for p in hive.get("pens") or ():
            for cc in p.get("cells") or ():
                if cc and cc[0] == c[0] and cc[2] == c[2] and abs(cc[1] - c[1]) <= 1:
                    return p
        return None

    # ================================================================== taking people
    def strip(self, n, by=None, why="contact", hive=None):
        """Every item a person carries (pockets, the item in her hand, her purse) is taken at once; her clothes stay.  The
        items go to the alien that took them (its haul, deposited in a vault once she is put away) or to the hive.
        Returns the number of items taken."""
        mgr = self.s.npcs
        items = []
        for i, it in enumerate(n.inv.slots):
            if it and not str(it.get("k", "")).startswith("cloth:"):
                items.append(it)
                n.inv.slots[i] = None
        money = float(getattr(n, "wallet", 0.0) or n.d.get("wallet", 0.0) or 0.0)
        n.held = None
        try:
            n.wallet = 0.0
        except Exception:
            pass
        n.d["wallet"] = 0.0
        sm = mgr.index.get(n.id)
        if sm is not None:
            sm["wallet"] = 0.0
        if not items and money <= 0:
            return 0
        a = mgr.active.get(by) if by else None
        hive = hive or self.hive_of(n) or (self.hive_of(a) if a is not None else None)
        _hers(hive, items, n.id, (n.d.get("taken") or {}).get("how") or why)
        if a is not None and is_hollow(a):
            h = a.d.setdefault("hollow", {})
            h.setdefault("haul", []).extend(items)
            h["haul_money"] = round(float(h.get("haul_money", 0.0)) + money, 2)
            h.setdefault("stats", {})["stripped"] = h.get("stats", {}).get("stripped", 0) + len(items)
        elif hive is not None:
            self._stow(hive, items, money)
        tk = n.d.get("taken")
        if isinstance(tk, dict):
            tk["items"] = int(tk.get("items", 0)) + len(items)
        self.s.app.broadcast({"t": "fx", "kind": "hollow_strip", "id": n.id, "pos": [round(v, 2) for v in n.pos], "n": len(items)})
        try:
            from . import captive_mind as CM
            CM.on_stripped(self, n, by, len(items), money)
        except Exception:
            errors.report("the Hollow: the mind on being stripped", who=n.id)
        return len(items)

    def strip_record(self, rec):
        items, money = U.strip_items(rec)
        _hers(self.hive_of(rec), items, rec.get("id"), (rec.get("taken") or {}).get("how") or "contact")
        return items, money

    def _stow(self, hive, items, money=0.0, owner=None, frm=None, why="strip"):
        """Into the hive's stores: the vaults when they are loaded, else the vault queue (filled in when they are).  A
        factory hive's: the hoard (logistics.hoard_add), each thing with whose it was (owner) and how it came (frm) -
        already on it, or given here."""
        if money:
            hive["money"] = round(float(hive.get("money", 0.0)) + float(money), 2)
        if not items:
            return
        if int(hive.get("gen", 1) or 1) >= 2 and isinstance(hive.get("eco"), dict):
            try:
                from . import logistics as LOGI
                LOGI.hoard_add(hive, items, why, owner=owner, frm=frm)
                return
            except Exception:
                errors.report("the Hollow: storing items in the hoard")
        if self.logi is not None:
            try:
                self.logi.store(hive, items)
                return
            except Exception:
                errors.report("the Hollow: storing items")
        hive.setdefault("vault_q", []).extend(items)

    def deposit(self, hive, items, money=0.0, why="haul"):
        if int(hive.get("gen", 1) or 1) >= 2:
            self._stow(hive, items, money, why=why)
        else:
            self._stow(hive, items, money)

    def mark_taken(self, d, hive, by, how="grab", stage="held"):
        """The abduction record on a person (record dict): created once, its stage moved on after."""
        tk = d.get("taken")
        now = round(self.now(), 1)
        if not isinstance(tk, dict) or tk.get("hive") != hive["id"]:
            tk = {"hive": hive["id"], "by": by, "t": now, "how": how, "from": _vec(d.get("pos") or [0, 0, 0]), "town": d.get("town"),
                  "mark": False, "stage": stage, "items": 0, "known": {}}
            d["taken"] = tk
            if d["id"] not in hive.setdefault("captives", []):
                hive["captives"].append(d["id"])
                hive["stats"]["taken"] = hive["stats"].get("taken", 0) + 1
        tk["stage"] = stage
        d.setdefault("med", {"plasma": 0.0, "bone": 1.0, "hush": 0.0, "strain": 0.0, "hoarse": 0.0, "memgap": [], "mark": False})
        return tk

    def unhook(self, n, keep_crown=False):
        """Off a tow tether, out of a ship's beam; the crown off too unless kept (a crowned worker going to her seat)."""
        if n.d.get("tether"):
            try:
                from . import holds as HOLDS
                HOLDS.tether_off(self, n, why="device")     # (doors the cord opened shut again; the browser told)
            except Exception:
                errors.report("the Hollow: off the tether", who=n.id)
        n.d.pop("tether", None)
        n.d.pop("beam", None)
        if not keep_crown and n.d.get("crown"):
            try:
                from . import holds as HOLDS
                HOLDS.crown_off(self, n, why="device")
            except Exception:
                n.d.pop("crown", None)

    def take(self, n, by=None, how="grab", hive=None):
        """The moment someone is taken (a Reaper's grab, the beam's lift, a lure sprung): everything she carries is gone,
        she is the hive's - out of her party, off her expedition, missing from her town.  Live (n in the world)."""
        mgr = self.s.npcs
        a = mgr.active.get(by) if by else None
        if hive is None:
            hive = self.hive_of(a) if a is not None else None
        if hive is None and by:
            sm_by = mgr.index.get(by) or {}
            rec_by = mgr.load_record(by) if sm_by.get("ax") == "unit" else None
            hive = self.hive_of(rec_by) if rec_by else None      # (a Pilot aboard its ship: out of the world)
        if hive is None:
            hive = self.hive_at(n.pos, r=600.0) or (next(iter(self.hives.values())) if self.hives else None)
        if hive is None or not target_ok(n.sex, n.age, n.alive):
            return None
        if not (n.d.get("taken") or n.d.get("ahold") or (mgr.index.get(n.id) or {}).get("ax")) and not takeable(n):
            return None                                  # (at this moment as at every other: whoever is not to be taken is not)
        self._unparty(n.id)
        self.strip(n, by, why=how or "take", hive=hive)
        tk = self.mark_taken(n.d, hive, by, how=how, stage="taken")
        X = getattr(self.s, "explorers", None)
        if X is not None:
            try:
                ex = X.expedition_of(n.id)
                if ex is not None:
                    X._drop_member(ex, n.id, "taken")
                    self.learn_explorer(hive, n.id, n.d)
            except Exception:
                errors.report("the Hollow: an explorer taken")
        sm = mgr.index.get(n.id)
        if sm is not None:
            sm["ax"] = "captive"
            sm["taken"] = {"hive": hive["id"], "stage": "taken"}
            sm.pop("travel", None)
            sm.pop("exp", None)
            self.devices._look_live(n)                  # (as she is dressed now: sm["hl"], drawn for her out of the world)
        n.d.pop("exp", None)
        try:
            if self.watch is not None:
                self.watch.on_taken(n, hive, by, how)
        except Exception:
            errors.report("the Hollow: the town hears of a disappearance")
        self.log("%s was taken (%s)." % (n.name, how), hive["id"])
        self._favourite(n.id, n.name, how, hive)
        return tk

    def abduct_record(self, hive, nid, how="raid", by=None):
        """Someone out of the world taken (a background mission): stripped, the hive's, put through the intake."""
        mgr = self.s.npcs
        if nid in mgr.active:
            n = mgr.active[nid]
            if self.take(n, by, how, hive=hive) is None:
                return False
            return True
        sm = mgr.index.get(nid)
        rec = mgr.load_record(nid)
        if sm is None or rec is None or not sm.get("alive") or not target_ok(sm.get("sex"), sm.get("age")):
            return False
        if not (rec.get("taken") or rec.get("ahold") or sm.get("ax")) and not (takeable(sm) and takeable(rec)):
            return False                                 # (the index can be behind her record: both are asked)
        self._unparty(nid)
        items, money = U.strip_items(rec)
        _hers(hive, items, nid, how)
        self._stow(hive, items, money)
        rec["pos"] = list(sm.get("pos") or rec.get("pos") or [hive["x"], hive["y"], hive["z"]])
        self.mark_taken(rec, hive, by, how=how, stage="taken")
        rec["taken"]["items"] = len(items)
        X = getattr(self.s, "explorers", None)
        if X is not None:
            try:
                ex = X.expedition_of(nid)
                if ex is not None:
                    X._drop_member(ex, nid, "taken")
                    self.learn_explorer(hive, nid, rec)
            except Exception:
                errors.report("the Hollow: an explorer taken (background)")
        rec.pop("exp", None)
        mgr._write(rec)
        sm.update({"ax": "captive", "wallet": 0.0})
        sm["taken"] = {"hive": hive["id"], "stage": "taken"}
        sm.pop("travel", None)
        sm.pop("exp", None)
        try:
            if self.watch is not None:
                self.watch.on_taken_record(nid, rec, hive, how)
        except Exception:
            errors.report("the Hollow: the town hears of a disappearance (background)")
        self.log("%s vanished (%s)." % (rec.get("name", nid), how), hive["id"])
        self._favourite(nid, rec.get("name", nid), how, hive)
        self.intake_record(hive, nid)
        return True

    def _favourite(self, nid, name, how, hive):
        """The player's favourite taken: word of it reaches the player some hours later (her town talks, someone saw)."""
        if getattr(self.s.player, "favorite_npc", None) != nid:
            return
        when = self.now() + (GAME_HOUR * 0.2 if how == "ufo" else GAME_HOUR * random.uniform(3.0, 8.0))
        text = ("Word reaches you: %s has vanished. Some say lights were seen in the sky; some only shake their heads. "
                "Whatever took her came from %s." % (name, "the sky" if how == "ufo" else "the dark beyond the town"))
        self.news.append({"id": nid, "t": round(when, 1), "text": text, "hive": hive["id"]})

    def _unparty(self, nid):
        p = self.s.player
        mgr = self.s.npcs
        if nid in getattr(p, "party", ()):
            try:
                p.party.remove(nid)
            except ValueError:
                pass
        n = mgr.active.get(nid)
        if n is not None:
            n.d["party"] = False
            n.d.pop("party_wait", None)
            if getattr(p, "leash", None) == nid:
                try:
                    mgr.collar_off(n, None, why="hollow")
                except Exception:
                    p.leash = None
            mgr.engaged.pop(nid, None)
            for k in [k for k, v in list(mgr.convos.items()) if k == nid or (v or {}).get("with") == nid]:
                mgr.convos.pop(k, None)
        sm = mgr.index.get(nid)
        if sm is not None:
            sm["party"] = False
            sm.pop("travel", None)

    def learn_explorer(self, hive, nid, rec):
        """An explorer taken: where she is from is known at once, however far (her guild's tokens, her maps); her guild's
        whole map is read out later on the Memory Loom."""
        tid = rec.get("town")
        t = self.town(tid)
        if t is not None:
            self.learn_town(hive, t, how="explorer", by=nid)

    def learn_town(self, hive, t, how="seen", by=None):
        k = hive.setdefault("known", {})
        if t["id"] in k:
            return False
        k[t["id"]] = {"x": t["x"], "z": t["z"], "t": round(self.now(), 1), "how": how, "by": by, "name": t.get("name")}
        self.log("%s learned of %s (%s)." % (_cap(hive["name"]), t.get("name"), how), hive["id"])
        return True

    # ------------------------------------------------------------------ the intake
    def intake_record(self, hive, nid):
        """Someone just brought in (out of the world): through the Maw (searched, scanned, the hive's band closed round her
        wrist - dev_maw.band_record, never a glyph) and to her first station."""
        mgr = self.s.npcs
        rec = mgr.load_record(nid)
        if rec is None:
            return
        tk = rec.get("taken") or {}
        rec["taken"] = tk
        band_record(hive, rec, nid)
        sm = mgr.index.get(nid)
        if sm is not None:
            band_record(hive, sm, nid)
        mgr._write(rec)
        dev = self.first_station(hive, rec)
        if dev is not None and self.devices.put_record(nid, dev["id"], None, by=hive.get("cantor"), how=tk.get("how", "raid")) is None:
            return
        pen = self.pen_for(hive)
        if pen is not None:
            self.pen_put_record(hive, pen, nid)

    def first_station(self, hive, rec_or_n):
        """Where the Cantor sends someone first: the frantic and the hurt to a Hush Cradle, the rest where the doctrine
        wants stock (a free slot), else a stasis berth; None: a pen.  A body failing (devices.failing: the vital floor's)
        goes to recovery only - a free Hush Cradle, else a berth, else a pen: no working device would take her.  In a
        factory hive the allocator says (_first_station2)."""
        d = rec_or_n if isinstance(rec_or_n, dict) else rec_or_n.d
        med = d.get("med") or {}
        fail = None
        try:
            from . import devices as DEV
            fail = DEV.failing(self, rec_or_n)
        except Exception:
            errors.report("the Hollow: is she failing", who=d.get("id"))
        gen = int(hive.get("gen", 1) or 1)
        if gen >= 2 and isinstance(hive.get("eco"), dict):
            try:
                return _first_station2(self, hive, rec_or_n, fail)
            except Exception:
                errors.report("the Hollow: her first station", who=d.get("id"))
        for kind in KS.first_order_v1(med, hive.get("doctrine"), bool(fail)):
            if not fail and not KS.rested(med, (kind,), gen=gen, body=getattr(rec_or_n, "body", None)):
                continue                            # (the kind's own gate; none of v1's first stations has one)
            for dev in self.devices.devices_of(hive, kind):
                if dev.get("on", True) and not dev.get("broken") and self.devices.free_slot(dev) is not None:
                    return dev
        return None

    # ------------------------------------------------------------------ freed and escaped
    def on_freed(self, hive, nid, by, dev=None, level=FREED_ALARM):
        """Someone let out of one of the hive's devices (Devices.free_slot_by): the hive's alarm through the one door
        (alarm.raise_alarm, integration F-5: freed 0.35 - a mass release's later women 0.10 each, CONTROLS 3.7 - one
        on_alarm("freed") a woman; nothing raised or heard for the player in creative mode, F-6), the count and the log.
        For the player hidden from the Hollow (creative mode) nothing at all - no level, no count, no line - as holds'
        own rescue alarm (holds._alarm): she is simply gone from the device."""
        try:
            from . import alarm as AL
            if AL.hidden(self, by):
                return
        except Exception:
            errors.report("the Hollow: the alarm")
        n = self.s.npcs.active.get(nid)
        if n is not None and isinstance(n.d.get("taken"), dict):
            n.d["taken"]["freed"] = round(self.now(), 1)       # (by a hand, not by the hive's own clock: _keep_pace)
        hive.setdefault("stats", {})["freed"] = hive["stats"].get("freed", 0) + 1
        k = KINDS.get(dev["kind"]) if dev else None
        self.log("%s was freed from %s." % (self.name_of(nid), (k.noun if k is not None else "a pen")), hive["id"])
        pos = None
        if dev and dev.get("a"):
            a = dev["a"]
            pos = (a[0] + 0.5, a[1] + 0.5, a[2] + 0.5)
        try:
            from . import alarm as AL
            AL.raise_alarm(self, hive, "freed", level, by, nid=nid, pos=pos)
        except Exception:
            errors.report("the Hollow: the alarm")

    def escaped(self, nid, hive=None, why="escaped"):
        """She is out of the hive's reach: an ordinary person again, with the memory.  The hive's band comes off her wrist
        (med["band"] gone, from her record and the index's mirror); nothing is left on her skin - a glyph an older save's
        Maw set fades within three game days of this release (dev_cradle.mark_glows, from was_taken["back"]), and no
        "scar" is ever written (decisions: the v1 Maw bands, never marks)."""
        mgr = self.s.npcs
        sm = mgr.index.get(nid)
        hive = hive or self.hives.get(((sm or {}).get("taken") or {}).get("hive"))
        if sm is not None:
            sm.pop("ax", None)
            sm.pop("taken", None)
            sm.pop("pinned", None)
            sm.pop("hl", None)                          # (she dresses as she likes again: a look is made anew if retaken)
            if isinstance(sm.get("med"), dict):
                sm["med"].pop("band", None)
        n = mgr.active.get(nid)
        d = n.d if n is not None else mgr.load_record(nid)      # (out of the world: her record, written back below)
        if d is not None:
            tk = d.pop("taken", None)
            d["was_taken"] = {"hive": (tk or {}).get("hive"), "t": (tk or {}).get("t"), "back": round(self.now(), 1), "why": why}
            med = d.setdefault("med", {})
            med.pop("band", None)
            d.pop("tether", None)
            d.pop("crown", None)
            d.pop("beam", None)
            if n is None:
                mgr._write(d)
        if hive is not None:
            if nid in hive.get("captives", []):
                hive["captives"].remove(nid)
            for p in hive.get("pens") or ():
                if nid in (p.get("occ") or ()):
                    p["occ"].remove(nid)
            hive["stats"]["lost"] = hive["stats"].get("lost", 0) + 1
            hive["alarm"] = clamp(hive.get("alarm", 0.0) + 0.2)
            self.log("%s got away from %s." % (self.name_of(nid), hive["name"]), hive["id"])
        try:
            if self.watch is not None:
                self.watch.on_back(nid, hive, why)
        except Exception:
            errors.report("the Hollow: someone back home")

    def free_person(self, n, by, conn=None):
        """The NPC menu's "free": out of her device, off her tether, the crown prised off - whatever holds her.  A device
        whose release is a sequence (CONTROLS 3.7: devices.sequence_release - a v2 table's release sequence on her
        place) is not freed from the menu: the player is told to open its panel (the menu's free carries free_panel,
        which the browser turns into that panel on her place)."""
        if n.d.get("ahold"):
            hive, dev = self.devices.get(n.d["ahold"].get("dev"))
            slot = n.d["ahold"].get("slot", 0)
            if dev is not None and by is not None and by == getattr(self.s.player, "id", None):
                from .devices import sequence_release
                if sequence_release(dev.get("kind")):
                    if conn is not None:
                        self.s.send(conn, {"t": "notify", "kind": "info", "text": "Open her device's panel to free her."})
                    return
            if dev is not None:
                self.devices.free_slot_by(hive, dev, slot, by, conn)
            else:
                self.devices.release(n, "freed", by, conn)
            return
        try:
            from . import holds as HOLDS
            fn = getattr(HOLDS, "free", None)
            if fn is not None:
                text = fn(self, n, by, conn)
            else:
                if n.d.get("tether"):
                    HOLDS.tether_off(self, n, why="freed")
                if n.d.get("crown"):
                    HOLDS.crown_off(self, n, why="prised")
                text = "%s is free." % n.d.get("first", "She")
            if conn is not None and text:
                self.s.send(conn, {"t": "notify", "kind": "info", "text": text})
        except Exception:
            errors.report("the Hollow: freeing someone", who=n.id)

    def carried(self, n, dt, gh, now):
        """The update of someone carried (in a ship's beam, slung behind a Reaper): her carrier places her body every tick
        (ufo.py, holds.py); here the mind goes on (holds.update_carried) - or, if that fails, she simply stays put."""
        try:
            from . import holds as HOLDS
            fn = getattr(HOLDS, "update_carried", None)
            if fn is not None:
                return fn(self, n, dt, gh, now)
        except Exception:
            errors.report("the Hollow: someone carried", who=n.id)
        n.vel = [0.0, 0.0, 0.0]
        n.mind.decay(dt)

    def on_capture(self, n):
        """Creative mode: someone the Hollow holds (or one of them) drawn into a capsule - out of every hold; a captive
        set down later is free (the hive lost her)."""
        if n.d.get("ahold"):
            self.devices.release(n, "capture")
        try:
            from . import holds as HOLDS
            if n.d.get("tether"):
                HOLDS.tether_off(self, n, why="capture")
            if n.d.get("crown"):
                HOLDS.crown_off(self, n, why="capture")
        except Exception:
            n.d.pop("tether", None)
            n.d.pop("crown", None)
        n.d.pop("beam", None)
        if not is_hollow(n) and (n.d.get("taken") or (self.s.npcs.index.get(n.id) or {}).get("ax")):
            self.escaped(n.id, why="capsule")

    # ================================================================== the beat
    def step(self, dt):
        s = self.s
        now = self.now()
        if not self.rolled:
            if not getattr(self, "warmed", False) and NEW_GEN >= 2 and self.option() != "off":
                from . import found as FOUND
                FOUND.prewarm(self)                     # (the worker process up while the roll waits)
            self._roll_wait += dt
            if self._roll_wait > 2.0:
                self._maybe_roll()
        n_hives = len(self.hives)
        self._found_step()
        self._jobs_step()
        if self._fills:
            self._fill_step()
        if self._looks:
            self._looks_step()
        if len(self.hives) > n_hives:
            self._minors_clear()                        # (audit C1: a hive founded round someone under ADULT - out at once)
        if self.restoring:
            self._restore_step()
        if self.stamper.queue:
            try:
                from . import found as FOUND
                # (a few chunks a tick, nearest the player first; a session ticked by its caller: every queued one now)
                self.stamper.step_queue(*((1e9,) if FOUND.driven(s) else ()))
            except Exception:
                errors.report("the Hollow: stamping a new hive's chunks")
        self._left_world(now)
        try:
            self.devices.step(dt)
        except Exception:
            errors.report("the Hollow: the devices")
        if self.ships is not None:
            try:
                self.ships.step(dt)
            except Exception:
                errors.report("the Hollow: the ships")
        if self.logi is not None:
            try:
                self.logi.step(dt)
            except Exception:
                errors.report("the Hollow: logistics")
        try:
            from . import holds as HOLDS
            HOLDS.step(self, dt)
        except Exception:
            errors.report("the Hollow: tethers and crowns")
        if self.watch is not None:
            try:
                self.watch.step(dt)
            except Exception:
                errors.report("the Hollow: the town watch")
        tt = s.tick_n * 0.05
        if tt - self._t1 < 1.0:
            if self._beats2(now) is None:               # (the factory hives', one at most a tick ...
                self._land_between(now)                 #  ... or one woman of theirs is where she was led to)
            return
        self._t1 = tt
        if not self.hives:
            return
        self._beats2(now, late=0.5 * BEAT_REAL)         # (this tick has the hives' people to look over: only one overdue)
        p = s.player
        for hive in self.hives.values():
            try:
                self._keep_pace(hive, p, now)
            except Exception:
                errors.report("the Hollow: the moves nobody has the legs for", who=hive.get("id"))
        self._activation(p)
        self._visits(p)
        try:
            self._browser_step(p)
        except Exception:
            errors.report("the Hollow: plans and levels for the browser")
        if not self.met:
            self._first_sight(p)
        if self.news:
            now = self.now()
            due = [x for x in self.news if x.get("t", 0) <= now]
            if due:
                self.news = [x for x in self.news if x.get("t", 0) > now]
                for x in due:
                    sm = self.s.npcs.index.get(x.get("id")) or {}
                    if sm.get("ax") == "captive":          # (still theirs: free already, nobody needs telling)
                        self.s.notify("world", x["text"])
        for hive in list(self.hives.values()):
            if hive.get("dead") or int(hive.get("gen", 1) or 1) >= 2:
                continue                                # (a factory hive's beats: _beats2)
            near = math.hypot(hive["x"] - p.pos[0], hive["z"] - p.pos[2]) < 220
            last = self._beat.get(hive["id"])
            if last is None:
                self._beat[hive["id"]] = now
                continue
            every = NEAR_EVERY if near else FAR_EVERY
            if now - last < every:
                continue
            dtc = min(GAME_DAY, now - last)
            self._beat[hive["id"]] = now
            try:
                self._hive_beat(hive, dtc, now, near)
            except Exception:
                errors.report("the Hollow: a hive's beat", who=hive.get("id"))

    def _left_world(self, now):
        """The held who left the world this tick with the hive's part of it (the player walked away): forgotten by the
        devices at once - a factory hive's works on them from this very moment (background.left_world: the world ticked
        her until now), no second of her session done twice or skipped."""
        active = self.s.npcs.active
        gone = [nid for nid in self.devices.held if nid not in active]
        if not gone:
            return
        from . import background as BG
        for nid in gone:
            self.devices.held.discard(nid)
            try:
                BG.left_world(self, nid, now)
            except Exception:
                errors.report("the Hollow: a held person leaves the world", who=nid)

    def _beats2(self, now, late=0.0):
        """The factory hives' beats (gen 2; economy_minds.md 9.1): each hive's when its tier's cadence has run out
        (background.due: the player in or near it every clock second, far every 20, remote every 120), at most once in
        BEAT_REAL real seconds - and one hive's at most in a tick, the one that has waited longest first: three hives
        standing close together never beat in the same one.  A hive with more than a game day to live through (a long
        road, the clock set on) lives it in steps of a day, a step a tick - the background's own closed form (D6): not
        dropped, and not played out in thousands of beats.  late: only a hive that has waited this much longer.
        Returns the hive that beat, or None."""
        from . import background as BG
        tt = self.s.tick_n * 0.05
        pick = None
        for hive in self.hives.values():
            if hive.get("dead") or int(hive.get("gen", 1) or 1) < 2:
                continue
            hid = hive["id"]
            last = self._beat.get(hid)
            if last is None:
                last = self._beat[hid] = _lived_to(hive, now)
            elif now < last:
                last = self._beat[hid] = _clock_back(hive, now)
            wait = tt - self._beat_tt.get(hid, -1e9)
            if wait < BEAT_REAL + late - 1e-6 and now - last <= GAME_DAY:
                continue
            if (pick is None or wait > pick[0]) and BG.due(self, hive, now, last):
                pick = (wait, hive, last)
        if pick is None:
            return None
        hive, last = pick[1], max(pick[2], now - CATCH_DAYS * GAME_DAY)
        dtc = min(GAME_DAY, now - last)
        self._beat[hive["id"]] = last + dtc
        self._beat_tt[hive["id"]] = tt
        try:
            self._hive_beat(hive, dtc, last + dtc, None)
        except Exception:
            errors.report("the Hollow: a hive's beat", who=hive.get("id"))
        return hive

    lands_between = True        # (background.io_moves: moves land between the beats too)

    def _land_between(self, now):
        """In a tick without a beat: of the factory hives' moves that are due one lands, the hive's first whose have waited
        longest (background.land_between: a record or two read and written).  True when one landed."""
        from . import background as BG
        due = []
        for hid, hive in self.hives.items():
            if hive.get("moves") and not hive.get("dead"):
                t = BG.next_due(hive, now)
                if t is not None:
                    due.append((t, hid))
        for _t, hid in sorted(due):
            try:
                if BG.land_between(self, self.hives[hid], now):
                    return True
            except Exception:
                errors.report("the Hollow: a move landing between two beats", who=hid)
        return False

    def _hive_beat(self, hive, dtc, now, near):
        """One beat of a hive over dtc clock seconds, by the generator it grew from: v1's as it always was, frozen
        (_hive_beat_v1); a factory hive's by its ledger (beat2.run) - and right after it what the beat took from the
        stocks taken out of the vault chests that offered it (logistics.after_beat: no chest ever offers what the hive
        no longer has), whoever the Cantor's decision found no place of rest for sent to a pen (background.turned_away),
        the women on their way between the halls told to the browsers (moves_out).  near: v1's flag (a v2 hive reads its
        own: beat2.near)."""
        if hive["id"] in self._power_held:
            self._set_power(hive, self._power_held[hive["id"]])
        if int(hive.get("gen", 1) or 1) < 2:
            return self._hive_beat_v1(hive, dtc, now, near)
        from . import beat2
        if beat2.near(self, hive):
            self._doors_warden(hive, now)
        out = beat2.run(self, hive, dtc, now)
        try:
            from . import background as BG
            BG.turned_away(self, hive, now)             # (the Cantor's decision done: whoever got no place of rest from it)
        except Exception:
            errors.report("the Hollow: whoever got no place after a decision", who=hive.get("id"))
        if self.logi is not None:
            try:
                self.logi.after_beat(hive)
            except Exception:
                errors.report("the Hollow: the vaults after a beat", who=hive.get("id"))
        self.moves_out(hive, now)
        for uid in hive.get("units") or ():
            n = self.s.npcs.active.get(uid)
            if n is not None and self._face_learned(n, hive):
                self.s.app.broadcast({"t": "npc_look", "id": uid, "app": n.appearance()})
        return out

    def _face_learned(self, n, hive=None):
        """What a factory hive has learned of faces (its study `mimic`, the Mimic Glass's) worn by one of its Masks:
        its tells fall by it (hooks.tell_of).  In steps worth a look; True when this one's changed."""
        h = n.d.get("hollow") if n is not None else None
        if not isinstance(h, dict) or h.get("form") != "mask" or not isinstance(h.get("mask"), dict):
            return False
        try:
            from . import economy as ECO
            hive = hive if hive is not None else self.hive_of(n)
            v = round(ECO.study(hive, "mimic"), 2) if hive is not None else 0.0
            if abs(v - float(h["mask"].get("mimic") or 0.0)) < 0.05:
                return False
            h["mask"]["mimic"] = v
            return True
        except Exception:
            errors.report("the Hollow: what a hive has learned of faces", who=n.id)
            return False

    @staticmethod
    def _set_power(hive, v):
        """The hive's power as the admin holds it: every deck's bank of a factory hive, a v1 hive's one bank."""
        hive["power"] = round(v, 4)
        pw = (hive.get("eco") or {}).get("power") if isinstance(hive.get("eco"), dict) else None
        if isinstance(pw, dict) and isinstance(pw.get("bank"), list):
            pw["bank"] = [round(v, 6)] * len(pw["bank"])

    def _hive_beat_v1(self, hive, dtc, now, near):
        """A v1 hive's beat, frozen: the hives of old saves go on exactly as they were (test_hollow_economy E11)."""
        # 1. power: the dynamo's walkers and burnt lumen against what the devices draw
        made = 0.0
        need = 0.02
        for dev in hive["devices"].values():
            k = KINDS.get(dev["kind"])
            if k is None:
                continue
            if dev["kind"] == "dynamo" and not (dev.get("st") or {}).get("jam") and not dev.get("broken"):
                occ = sum(1 for o in dev.get("occ") or () if o)
                walking = int(round(float((dev.get("st") or {}).get("spin", 0.25 * occ)) / 0.25))
                made += 0.35 * max(0, min(occ, walking))   # (the walkers on their feet: a jammed axle, a collapsed one, nothing)
            if any(dev.get("occ") or ()) and k.draw:
                need += k.draw * sum(1 for o in dev.get("occ") or () if o)
        if made < need and hive.get("lumen", 0) > 0:
            burn = min(hive["lumen"], max(1, int(math.ceil((need - made) * dtc / 600.0))))
            if dtc >= 1 and random.random() < min(1.0, dtc / 120.0):
                hive["lumen"] -= burn
            made = need
        bal = made - need
        was = hive.get("power", 1.0)
        hive["power"] = round(clamp(was + bal * dtc / 300.0), 4)
        if was > 0.05 >= hive["power"]:
            self.log("The power failed in %s." % hive["name"], hive["id"])
            self.devices.power_fail(hive)
        # 2. reach: the Choir Organ's voices (and the Cantor alive)
        voices = sum(1 for dev in self.devices.devices_of(hive, "organ") for o in dev.get("occ") or () if o)
        want = clamp(0.25 + 0.15 * voices) if hive.get("cantor") else 0.1
        hive["reach"] = round(hive.get("reach", 0.5) + (want - hive.get("reach", 0.5)) * min(1.0, dtc / 200.0), 4)
        # 3. alarm fades
        hive["alarm"] = round(max(0.0, hive.get("alarm", 0.0) - dtc / 600.0), 4)
        if near and int(hive.get("gen", 1) or 1) >= 2:
            self._doors_warden(hive, now)
        # 4. the devices at work, background occupants
        self.devices.work(hive, dtc, now)
        # 5. its people out of the world (missions, rounds)
        try:
            from . import cantor as CANTOR
            CANTOR.advance(self, hive, dtc, now, near)
        except Exception:
            errors.report("the Hollow: the missions", who=hive.get("id"))
        try:
            from . import alien_mind as AM
            AM.bg_hive(self, hive, dtc, now, near)
        except Exception:
            errors.report("the Hollow: the hive's people (background)", who=hive.get("id"))
        # 6. the Cantor decides
        if now - self._cantor.get(hive["id"], -1e9) >= CANTOR_EVERY:
            self._cantor[hive["id"]] = now
            try:
                from . import cantor as CANTOR
                CANTOR.decide(self, hive, now, near)
            except Exception:
                errors.report("the Hollow: the Cantor", who=hive.get("id"))
        # 7. the gallery stocked and tidied while the player is near (gallery.py; Keepers carry the orders out)
        if near and now - self._gal.get(hive["id"], -1e9) > 30.0:
            self._gal[hive["id"]] = now
            try:
                from . import gallery as GAL
                GAL.stock(self, hive)
            except Exception:
                errors.report("the Hollow: the gallery", who=hive.get("id"))
        # 8. a body outside the devices that move it themselves mends and forgets: the drain, the strain, the hoarseness
        #    and the hush fade as they do anywhere (dev_cradle.drift); escaped people: a captive loose far enough from
        #    her hive is free
        mgr = self.s.npcs
        hours = dtc / GAME_HOUR
        try:
            from . import dev_cradle as DCR
        except Exception:
            DCR = None
        for nid in list(hive.get("captives") or ()):
            sm = mgr.index.get(nid)
            if sm is None or not sm.get("alive"):
                hive["captives"].remove(nid)
                continue
            if DCR is not None and hours > 0:
                try:
                    n = mgr.active.get(nid)
                    ah = (n.d.get("ahold") if n is not None else (sm.get("taken") or {}).get("dev") and {"dev": (sm.get("taken") or {})["dev"]})
                    k = KINDS.get(((self.devices.get(ah.get("dev"))[1] or {}).get("kind")) if ah else None)
                    if not (k is not None and getattr(k, "med_drift", False)):
                        if n is not None and isinstance(n.d.get("med"), dict):
                            DCR.drift(n.d["med"], hours, DCR.OUT_BODY)
                            try:
                                n.d["med"]["bone"] = round(n.body.bone_density(), 4)
                            except Exception:
                                pass
                            sm["med"] = dict(n.d["med"])
                        elif n is None and isinstance(sm.get("med"), dict):
                            DCR.drift(sm["med"], hours)
                except Exception:
                    errors.report("the Hollow: a captive mending", who=nid)
            tk = sm.get("taken") or {}
            if tk.get("stage") == "loose":
                pos = sm.get("pos")
                if pos and math.hypot(pos[0] - hive["x"], pos[2] - hive["z"]) > float(hive.get("escaped_r", ESCAPED_R)):
                    self.escaped(nid, hive)

    # ------------------------------------------------------------------ activation of the hive's people
    def _doors_warden(self, hive, now):
        """A v2 hive's seal-doors (and its gate) left standing open or unlocked - a walk cut short, a save made while one
        stood open, one a captive forced - are shut and locked again by the hive itself, every few seconds while the
        player is near (their chunks loaded), never on anyone in or by the doorway.  (The hive's own walkers shut theirs
        behind them; this is the rule for the rest: its doors never stand open.)"""
        wt = self.__dict__.setdefault("_warden_t", {})
        if now - wt.get(hive["id"], -1e9) < 5.0:
            return
        wt[hive["id"]] = now
        w = self.s.world
        mgr = self.s.npcs
        door = B.bid("hollow_door")
        state = hive.get("doors") or {}
        for d in (hive.get("a") or {}).get("doors") or ():
            if d.get("role") == "pen":
                continue                            # (the pens are the Keepers': lock_pen)
            if (state.get(d.get("id")) or {}).get("slack"):
                continue                            # (its sap gone slack: it holds nothing shut - ECONOMY's to mend)
            for c in d.get("cells") or ():
                if not c:
                    continue
                for yy in (c[1], c[1] + 1):
                    try:
                        if w.get(c[0], yy, c[2]) != door:
                            continue
                        m = w.get_meta(c[0], yy, c[2])
                        if not (m & 4) and m & B.DOOR_LOCKED:
                            continue
                        if mgr.door_occupied(c[0], yy, c[2]):
                            continue
                        w.set(c[0], yy, c[2], door, (m & ~4) | B.DOOR_LOCKED, ("hollow", hive["id"]))
                        if m & 4:
                            mgr.on_door(c[0], yy, c[2], False)
                    except Exception:
                        errors.report("the Hollow: a seal-door shut again", who=hive.get("id"))

    def _activation(self, p):
        """The hive's people within ACTIVE_R of the player (horizontally, as v1) come into the world, nearest first, up
        to the cap (MAX_ACTIVE + HIVE_EXTRA).  In a v2 hive the decks count in that order (layout.md 20.4; decisions 5(a):
        prefer, and keep the cap): someone on another deck than the player's, in a hall the player cannot see, counts
        DECK_PENALTY farther per deck between - so when a big hive fills the world, the people of the deck the player
        walks and of the halls open to it (the column's landings, a gallery seen through glass) come in first, and those
        decks away are the ones left out.  The Keepers and Sentinels (RESPONDERS) count no decks: an order for someone in
        the world, a captive loose in it, an alarm are carried out only by those in it.  A captive who
        left the world for her move comes back when it has landed, or when the player comes to see her place before
        (_keep_pace).  Never anyone under ADULT inside a hive (audit C1(b))."""
        from ..sim.npcs import MAX_ACTIVE
        mgr = self.s.npcs
        for d, nid, pos in self.activation_order(p):
            if len(mgr.active) >= MAX_ACTIVE + HIVE_EXTRA:
                break
            self.activate(nid, pos)

    def activation_order(self, p):
        """The hive's people out of the world _activation would bring in, in its order: [(d, nid, pos)] (d: the horizontal
        distance, plus DECK_PENALTY a deck between for those a v2 hive's decks keep from the player)."""
        mgr = self.s.npcs
        px, pz = p.pos[0], p.pos[2]
        cand = []
        fast = self.s.clock.scale >= FAST_CLOCK
        for hive in self.hives.values():
            ids = list(hive.get("units") or ()) + list(hive.get("captives") or ())
            g, pdeck, sees = self._sight(hive, p)
            unseen = {m.get("id") for m in hive.get("moves") or () if isinstance(m, dict) and m.get("unseen")} \
                if pdeck is not None else ()
            for nid in ids:
                if nid in mgr.active:
                    continue
                sm = mgr.index.get(nid)
                if sm is None or not sm.get("alive") or not sm.get("ax") or sm.get("state") == "capsule":
                    continue
                pos = sm.get("pos") if sm.get("pos_valid") else None
                if not pos:
                    continue
                d = math.hypot(pos[0] - px, pos[2] - pz)
                if d >= ACTIVE_R:
                    continue
                if self._minor_inside(sm, pos):
                    continue                        # (audit C1(b): never a minor brought into the world inside a hive)
                if (nid in unseen or (fast and pdeck is not None and (sm.get("taken") or {}).get("stage") in ("held", "pen"))) \
                        and not self._in_sight(hive, p, pos, g, pdeck, sees):
                    continue                        # (on her way: the browser draws her walk - background.moves_msg; or
                                                    #  the clock runs faster than anyone's legs: she lives by it - _keep_pace)
                if pdeck is not None and sm.get("hcaste") not in RESPONDERS:
                    dk = ROUTE.deck_of(hive, pos)
                    if dk != pdeck and not (sees and g.room_at(pos) in sees):
                        d += DECK_PENALTY * abs(dk - pdeck)     # (later in the order: first to miss the cap)
                cand.append((d, nid, pos))
        cand.sort(key=lambda c: (c[0], c[1]))
        return cand

    def _sight(self, hive, p):
        """What a player in or by a factory hive looks at: (its graph, the deck they are on, the rooms open to them - the
        one they stand in and those it sees: the column's landings, a gallery through its glass).  The deck None: a v1
        hive, one without its plan, a player too far off."""
        g = ROUTE.graph(self, hive) if int(hive.get("gen", 1) or 1) >= 2 else None
        if g is None or math.hypot(hive["x"] - p.pos[0], hive["z"] - p.pos[2]) >= ACTIVE_R + float(hive.get("r", HIVE_R)):
            return g, None, None
        room = g.room_at(p.pos)
        sees = set((g.rooms.get(room) or {}).get("sees") or ()) if room else set()
        if room:
            sees.add(room)
        return g, ROUTE.deck_of(hive, p.pos), sees

    def _in_sight(self, hive, p, pos, g, pdeck, sees, pad=0.0):
        """Could the player see someone standing at pos (_sight's: the rooms open to them, or close by on their deck -
        SEEN_R + pad; at a fast clock close by only)?"""
        if pdeck is None:
            return False
        if ROUTE.deck_of(hive, pos) == pdeck and math.hypot(pos[0] - p.pos[0], pos[2] - p.pos[2]) < SEEN_R + pad:
            return True
        return bool(sees) and self.s.clock.scale < FAST_CLOCK and g.room_at(pos) in sees

    def _keep_pace(self, hive, p, now):
        """A factory hive's moves its people have not the legs for.  Its clock, its machines and its Cantor's decisions
        run in clock seconds, a Keeper in the world walks in real ones, and only so many of them walk: found the first
        time the live ledger ran round a player (plan WP-30) - two Keepers carried out two of six orders in four game
        hours, at a fast clock none, while the same hive with nobody near went on as it should.  So they carry out what
        the player can see and what one of them has taken up already; an order for a captive out of the player's sight is
        walked out of the world: she leaves it, her move goes by its legs as in a hive far from everyone
        (background.adopt; the browser shows her place's stand-in and draws the walk near the player: moves_out), and
        she is back in the world at the other end when it has landed.  So too one a Keeper is on his way to but late for
        - by KEEPER_LATE past what the walk takes (background.order_eta), by END_LATE past her session's end (the
        restraints open soon after).  Nobody on a cord, riding the hive's tube, in the player's sight or next to the
        Keeper who has come for her is ever taken out of the world.  An order that cannot be carried out any more (its
        place filled, broken or dark meanwhile: background.barred) is dropped: the Cantor thinks again at its next decision.
        At a fast clock (FAST_CLOCK) only what is close to the player counts as in sight; everybody held out of it lives by
        the clock out of the world, as in a hive far from everyone, the Drones' sort at the vaults and the goods riding the
        running belts go on by it too (_sort_by_the_clock, _belts_by_the_clock), and whoever the hive's own bound or a
        dark deck let go is met on the halls' round by it (background.catch) - never one a hand has freed.  Returns how many left the world."""
        if hive.get("dead") or int(hive.get("gen", 1) or 1) < 2:
            return 0
        g, pdeck, sees = self._sight(hive, p)
        if pdeck is None:
            return 0
        from . import background as BG
        from . import alien_actions as AA
        mgr = self.s.npcs
        out = []
        for o in list(hive.get("orders") or ()):
            n = mgr.active.get(o.get("id")) if isinstance(o, dict) else None
            if n is None or not n.alive or n.id in out or AA.stage_of(self, n) not in ("held", "pen") \
                    or n.d.get("tether") or n.d.get("beam") or o.get("via") or self._in_sight(hive, p, n.pos, g, pdeck, sees):
                continue                            # (via: under way in the hive's own tube - its ride brings her out)
            eta = o.get("eta")
            if eta is None:
                eta = BG.order_eta(self, hive, o, now)
                if eta is None:
                    continue                        # (the Maw, a stand: carried out only in the world, or its own way)
                o["eta"] = eta
            if BG.barred(self, hive, o):
                hive["orders"].remove(o)
                continue
            k = mgr.active.get(o.get("by")) if now - float(o.get("bt") or -1e9) < 90.0 else None
            if k is not None:                       # (taken up: his, while he can still be in time)
                end = (n.d.get("ahold") or {}).get("end_t")
                late = max(float(eta), float(end)) + END_LATE if end is not None else float(eta) + KEEPER_LATE
                if now < late or math.dist(k.pos, n.pos) < KEEPER_NEAR:
                    continue
            out.append(n.id)
        most = LEAVE_MAX
        if self.s.clock.scale >= FAST_CLOCK:
            most = LEAVE_FAST
            self._sort_by_the_clock(hive, p, now, g, pdeck, sees)
            self._belts_by_the_clock(hive, p, g, pdeck, sees)
            hands = {o.get("id"): o.get("by") for o in hive.get("orders") or () if isinstance(o, dict)}
            for nid in list(hive.get("captives") or ()):
                n = mgr.active.get(nid)
                if n is None or nid in out or not n.alive or AA.stage_of(self, n) not in ("held", "pen") or n.d.get("tether") \
                        or n.d.get("beam") or n.d.get("party") or self._in_sight(hive, p, n.pos, g, pdeck, sees, SEEN_OUT):
                    continue
                k = mgr.active.get(hands.get(nid))
                if k is not None and math.dist(k.pos, n.pos) < KEEPER_NEAR:
                    continue
                if any(o.get("id") == nid and o.get("via") for o in hive.get("orders") or () if isinstance(o, dict)):
                    continue
                out.append(nid)
            since = self.__dict__.setdefault("_loose_t", {})
            for nid in list(hive.get("captives") or ()):
                n = mgr.active.get(nid)
                if n is None or not n.alive or AA.stage_of(self, n) != "loose" or n.d.get("tended") \
                        or (n.d.get("taken") or {}).get("freed") is not None or n.d.get("party") \
                        or self._in_sight(hive, p, n.pos, g, pdeck, sees) or not self.inside(hive, n.pos, 2.0):
                    since.pop(nid, None)
                elif now - since.setdefault(nid, now) >= BG.ROUND_MIN and not AA.claimed(self, nid, None, now):
                    out.append(nid)
        out = out[:most]
        for nid in out:
            mgr.release(nid)
        if out:
            self._left_world(now)
            BG.adopt(self, hive, now)
            for nid in out:
                m = BG.pending(hive, nid)
                if m is not None:
                    m["unseen"] = True              # (she stays out of the world till it lands: activation_order)
        return len(out)

    def _sort_by_the_clock(self, hive, p, now, g, pdeck, sees):
        """The Drones' sort of what was taken from people, at a clock their hands cannot keep step with: as logistics lets
        it go on in a hive nobody is near (its rate, no Lexicon Well, a Drone alive) - unless the player is at the
        vaults, where it is only what they can see the Drones do."""
        from . import logistics as LOGI
        kept = self.__dict__.setdefault("_sorted_t", {})
        was, todo = kept.get(hive["id"]), 0.0
        kept[hive["id"]] = (now, 0.0)
        vaults = (hive.get("a") or {}).get("vaults") or ()
        if was is None or now <= was[0] or now - was[0] > GAME_HOUR or self.logi is None or not vaults \
                or self._in_sight(hive, p, vaults[0], g, pdeck, sees) or self.logi._lexicon(hive) or not self.units_of(hive, "drone"):
            return
        todo = was[1] + LOGI.ROUTE_DRONES * (now - was[0]) / GAME_HOUR
        if todo >= 1.0:
            LOGI.hoard_route(hive, int(todo), by="drones")
        kept[hive["id"]] = (now, todo % 1.0)

    def _belts_by_the_clock(self, hive, p, g, pdeck, sees):
        """The hive's own goods on its running belts, at a clock the belts (they move in real seconds) cannot keep step
        with: what rides out of the player's sight reaches its line's gullet at once, as in a hive nobody is near - so the
        stocks do not wait hours of the clock for a ride of real minutes.  Standing belts keep what lies on them, and what
        the player can see rides on.  Returns how many things arrived."""
        from . import logistics as LOGI
        from . import economy as ECO
        if ECO.level(hive, "torque") < LOGI.BELT_RUN:
            return 0
        w, ents, own, n = self.s.world, self.s.entities, "hive:" + str(hive["id"]), 0
        for ln in (hive.get("a") or {}).get("belt_lines") or ():
            cells = {(int(c[0]), int(c[1]), int(c[2])) for c in ln.get("cells") or ()}
            if not cells:
                continue
            lo = [min(c[k] for c in cells) for k in range(3)]
            hi = [max(c[k] for c in cells) + 1 for k in range(3)]
            got = []
            for e in ents.near(tuple((lo[k] + hi[k]) / 2.0 for k in range(3)), math.dist(lo, hi) / 2.0 + 4.0):
                c = (int(math.floor(e.pos[0])), int(math.floor(e.pos[1] - 0.05)), int(math.floor(e.pos[2])))
                if getattr(e, "owner", None) == own and c in cells and w.get(*c) == LOGI.BELT \
                        and not self._in_sight(hive, p, e.pos, g, pdeck, sees, SEEN_OUT):
                    ents.remove(e.id)
                    got.append(dict(e.item))
            if got:
                LOGI.gullet_put(hive, max(1, min(3, int(ln.get("deck") or 2))), {"n": {}, "q": got})
                n += len(got)
        return n

    def _minor_inside(self, sm, pos):
        """Someone under ADULT (an index record) at a position inside a living hive (MINOR_PAD round it)?"""
        a = sm.get("age")
        try:
            if a is None or float(a) >= ADULT:
                return False
        except (TypeError, ValueError):
            return False
        return any(not h.get("dead") and self.inside(h, pos, ROUTE.MINOR_PAD) for h in self.hives.values())

    def activate(self, nid, pos=None):
        """Bring one of the hive's people into the world exactly where the hive has them (never someone under ADULT
        inside a hive: audit C1(b))."""
        mgr = self.s.npcs
        sm = mgr.index.get(nid)
        if sm is None or nid in mgr.active:
            return mgr.active.get(nid)
        pos = pos or sm.get("pos")
        if not pos:
            return None
        if self._minor_inside(sm, pos):
            return None
        n = mgr.activate(nid, at=list(pos))
        if n is None:
            return None
        if n.d.get("ahold"):
            try:
                from . import background as BG
                BG.on_return(self, nid, self.now())     # (a factory hive's work on her up to now: her body is told next)
            except Exception:
                errors.report("the Hollow: a held person's time out of the world", who=nid)
        rec_ah = n.d.get("ahold")
        if rec_ah:
            hive, dev = self.devices.get(rec_ah.get("dev"))
            if dev is None or dev["occ"][rec_ah.get("slot", 0)] not in (None, nid):
                n.d.pop("ahold", None)
            else:
                dev["occ"][rec_ah.get("slot", 0)] = nid
                self.devices._pin(n, rec_ah)
                self.devices.held.add(nid)
        else:
            n.pos = [float(pos[0]), float(pos[1]), float(pos[2])]
            n.vel = [0.0, 0.0, 0.0]
        try:
            from . import alien_mind as AM
            if is_hollow(n):
                AM.on_activate(self, n)
                self._face_learned(n)
        except Exception:
            errors.report("the Hollow: an alien comes into the world", who=nid)
        try:
            from . import holds as HOLDS
            HOLDS.on_activate(self, n)
        except Exception:
            errors.report("the Hollow: a held person comes into the world", who=nid)
        return n

    def _first_sight(self, p):
        """The first time the player sees one of the Hollow in its true form (close, by a clear line of sight): what
        people say of them, once."""
        from ..ai import perception as P
        eye = (p.pos[0], p.pos[1] + 1.6, p.pos[2])
        for n in self.s.npcs.active.values():
            if not is_hollow(n) or (n.d.get("hollow") or {}).get("form") == "mask" or not n.alive:
                continue
            if math.dist(n.pos, p.pos) > 22:
                continue
            try:
                vis = P.raycast_visibility(self.s.world, eye, (n.pos[0], n.pos[1] + 1.2, n.pos[2]), max_steps=40)
            except Exception:
                vis = 1.0
            if vis > 0.4:
                self._tell_lore("Something stands there that is not a person: a long black skull, a carapace ribbed like "
                                "a spine, eyes that glow green. ")
                return

    def _tell_lore(self, first):
        if self.met:
            return
        self.met = True
        self.s.notify("world", first + LORE.LORE_TEXT)

    def _visits(self, p):
        """The player walking inside a hive's walls: visited (fast travel there from now on; the map knows it)."""
        for hive in self.hives.values():
            if hive.get("visited") or hive.get("dead"):
                continue
            if self.inside(hive, p.pos):
                hive["visited"] = True
                hive["found_by"] = p.id
                hive["visited_t"] = round(self.now(), 1)
                self.s.notify("world", "You stand inside %s - a hive of the Hollow." % hive["name"])
                self._tell_lore("")
                self.log("The player found %s." % hive["name"], hive["id"])
                self.broadcast_hives()

    # ================================================================== the browser
    def hive_list(self):
        out = []
        for h in self.hives.values():
            out.append({"id": h["id"], "name": h["name"], "alien": h.get("alien_name"), "x": h["x"], "z": h["z"], "y": h["y"],
                        "r": self.reach_of(h), "visited": bool(h.get("visited")), "alive": not h.get("dead"), "near": h.get("near"),
                        "size": h.get("size"), "doctrine": h.get("doctrine") if h.get("visited") else None})
        return out

    def broadcast_hives(self):
        try:
            self.s.app.broadcast({"t": "hollow", "kind": "hives", "list": self.hive_list()})
        except Exception:
            pass

    def on_join(self, conn):
        self.s.send(conn, {"t": "hollow", "kind": "hives", "list": self.hive_list()})
        try:
            self.devices.send_states(conn)          # every device near the player as it is now (hdev_state)
        except Exception:
            errors.report("the Hollow: device states for a browser joining")
        # every v2 hive's plan (layout.md 20.6; integration P-1 / 3.3) - and its levels with it (P-2); never a v1 hive's
        self._plans_out = set()
        for hive in list(self.hives.values()):
            try:
                if self._send_plan(hive, conn):
                    self._plans_out.add(hive["id"])
                self.moves_out(hive, conn=conn)
            except Exception:
                errors.report("the Hollow: a hive's plan for a browser joining", who=hive.get("id"))

    # ------------------------------------------------------------------ the browser's plan message and its companions
    def plan_msg(self, hive):
        """The browser's plan message for a v2 hive (layout.md 20.6; integration P-1 and 3.3), in world coordinates, built
        from the plan meta the session keeps (no plan schema change): decks, wells (the Vital Column, the Paddock's
        light-shaft, the Bell-Well, the Spark spire), portals (the stair runs and the two ways down from the surface: the
        decks they join), halls (every room: its key, its display name from hive2.ROOM_TITLES, deck, kind and box), runs
        (the client-drawn veins and mains), stations (a Throatway's dock as metres along its run), tanks, buds (every growth
        slot not grown yet, with the progress of a growth queued there).  None: a v1 hive (never), a dead one, or a v2 hive
        whose meta is not here yet (a founding or a restore in the worker: it is sent once the meta comes)."""
        if int(hive.get("gen", 1) or 1) < 2 or hive.get("dead"):
            return None
        plan = self.plans.get(hive["id"])
        if not isinstance(plan, dict) or not plan.get("rooms"):
            return None
        from .hive2 import room_title
        hid = hive["id"]
        oy = int(hive["y"])
        to_world, rot = transform(hive, plan)

        def wbox(b):
            p0 = to_world(int(b[0]), int(b[1]), int(b[2]))
            p1 = to_world(int(b[3]), int(b[4]), int(b[5]))
            return [min(p0[0], p1[0]), min(p0[1], p1[1]), min(p0[2], p1[2]), max(p0[0], p1[0]), max(p0[1], p1[1]),
                    max(p0[2], p1[2])]

        def wpt(q):                                 # a point at a cell's centre (x + 0.5, z + 0.5), local -> world
            X, Y, Z = to_world(float(q[0]) - 0.5, float(q[1]), float(q[2]) - 0.5)
            return [round(X + 0.5, 2), round(Y, 2), round(Z + 0.5, 2)]

        rooms = plan.get("rooms") or {}
        decks = [{"id": int(d["id"]), "y0": oy + int(d["feet"]), "y1": oy + int(d["top"])} for d in plan.get("decks") or ()]

        def deck_y(y):                              # (local y -> deck: layout.md 20.1)
            return 0 if y >= -3 else 1 if y >= -15 else 2 if y >= -26 else 3
        wells = []
        col = (plan.get("column") or {}).get("box") or (rooms.get("column_core") or {}).get("box")
        if col:
            wells.append({"id": "column", "box": wbox(col), "decks": [1, 2, 3]})
        for wid, key, dks in (("light", "light_shaft", [1]), ("bell", "bell_well", [1]), ("spire", "spire_shaft", [0, 1])):
            r = rooms.get(key)
            if r and r.get("box"):
                wells.append({"id": wid, "box": wbox(r["box"]), "decks": dks})
        portals = []
        for st in plan.get("stairs") or ():
            r = rooms.get(st.get("id"))
            if r and r.get("box"):
                box = wbox(r["box"])
            else:
                t_, b_ = st["top"], st["bottom"]
                box = wbox([min(t_[0], b_[0]), min(t_[1], b_[1]), min(t_[2], b_[2]),
                            max(t_[0], b_[0]), max(t_[1], b_[1]) + 3, max(t_[2], b_[2])])
            portals.append({"id": st["id"], "box": box, "a": int(st["from"]), "b": int(st["to"])})
        halls = [{"id": k, "name": room_title(k), "deck": r.get("deck"), "kind": r.get("kind"), "box": wbox(r["box"])}
                 for k, r in sorted(rooms.items()) if isinstance(r, dict) and r.get("box")]
        runs, by_id = [], {}
        for t in plan.get("tubes") or ():
            pts = [wpt(q) for q in t.get("pts") or ()]
            if len(pts) < 2:
                continue
            dks = sorted({deck_y(float(q[1])) for q in t["pts"]})
            runs.append({"id": t["id"], "type": t.get("kind"), "deck": deck_y(float(t["pts"][0][1])), "decks": dks,
                         "r": t.get("r"), "pts": pts})
            by_id[t["id"]] = t["pts"]
        stations = []
        for st in plan.get("stations") or ():
            pts = by_id.get(st.get("run"))
            if not pts or not st.get("dock"):
                continue
            stations.append({"dev": "%s:%s" % (hid, st["dev"]), "run": st["run"], "s": _along(pts, st["dock"])})
        tanks = [{"id": t["id"], "kind": t["kind"], "deck": t.get("deck"), "box": wbox(t["box"])}
                 for t in plan.get("tanks") or () if t.get("box")]
        grown = {g.get("slot") for g in hive.get("grown") or () if isinstance(g, dict)}
        prog = self._growth_progress(hive)
        buds = []
        for al in plan.get("alcoves") or ():
            if al["id"] in grown:
                continue
            X, Y, Z = to_world(*al["a"])
            buds.append({"id": al["id"], "a": [X, Y, Z], "f": (int(al.get("f", 0)) + rot) & 3, "deck": al.get("deck"),
                         "kinds": list(al.get("kinds") or ()), "gr": prog.get(al["id"], 0.0)})
        b = hive.get("extent") or hive.get("bounds") or [hive["x"], hive["z"], hive["x"], hive["z"]]
        return {"t": "hollow", "kind": "plan", "hive": hid, "gen": 2, "rot": rot, "ext": [b[0], b[1], b[2], b[3]],
                "surf": oy, "decks": decks, "wells": wells, "portals": portals, "halls": halls, "runs": runs,
                "stations": stations, "tanks": tanks, "buds": buds}

    @staticmethod
    def _growth_progress(hive):
        """{alcove id: 0..1} - the growths queued in the hive's economy (eco["growth"]["queue"] entries naming their slot,
        ECONOMY 3.2: "slot" or "alcove", progress "gr"), quantised to BUD_STEP."""
        out = {}
        q = ((hive.get("eco") or {}).get("growth") or {}).get("queue") if isinstance(hive.get("eco"), dict) else None
        for e in q or ():
            if not isinstance(e, dict):
                continue
            aid = e.get("slot") or e.get("alcove")
            try:
                gr = float(e.get("gr", 0.0) or 0.0)
            except (TypeError, ValueError):
                continue
            if aid and gr == gr:
                out[aid] = round(math.floor(clamp(gr) / BUD_STEP + 1e-9) * BUD_STEP, 2)
        return out

    def _send_plan(self, hive, conn=None):
        """The plan message of one v2 hive - to one browser (conn) or to every one - and its levels (P-2) after it.  True
        when sent."""
        m = self.plan_msg(hive)
        if m is None:
            return False
        if conn is not None:
            self.s.send(conn, m)
        else:
            self.s.app.broadcast(m)
        lv = self._levels_of(hive)
        if lv is not None:
            if conn is not None:
                self.s.send(conn, lv)
            else:
                self.s.app.broadcast(lv)
            self._levels[hive["id"]] = lv
        return True

    @staticmethod
    def _levels_of(hive):
        """The levels message of a v2 hive (economy.levels_msg: P-2), or None (a v1 hive, or no ledger yet)."""
        if int(hive.get("gen", 1) or 1) < 2 or not isinstance(hive.get("eco"), dict):
            return None
        try:
            from . import economy as ECO
            return ECO.levels_msg(hive)
        except Exception:
            errors.report("the Hollow: a hive's levels", who=hive.get("id"))
            return None

    def _browser_step(self, p):
        """Once a second: a v2 hive's plan to the browsers when the player first comes within PLAN_R of it (one founded or
        restored since the join); every LEVELS_EVERY real seconds a near v2 hive's levels when they changed (P-2)."""
        now_r = time.time()
        lv_due = now_r - self._levels_t >= LEVELS_EVERY
        if lv_due:
            self._levels_t = now_r
        for hive in list(self.hives.values()):
            if int(hive.get("gen", 1) or 1) < 2 or hive.get("dead"):
                continue
            if math.hypot(hive["x"] - p.pos[0], hive["z"] - p.pos[2]) >= PLAN_R:
                continue
            if hive["id"] not in self._plans_out:
                if self._send_plan(hive):
                    self._plans_out.add(hive["id"])
                continue
            if lv_due:
                lv = self._levels_of(hive)
                if lv is not None and lv != self._levels.get(hive["id"]):
                    self._levels[hive["id"]] = lv
                    self.s.app.broadcast(lv)

    def send_bud(self, hive, alcove_id, gr):
        """A growth in progress in a v2 hive's growth slot (integration P-1): {t: 'hollow', kind: 'bud', hive, id, gr} to
        the browsers whenever gr crosses a BUD_STEP step (gr quantised down to it; the first call sends its step).  Growth
        (ECONOMY 3.2) calls it as the work goes on; at 1.0 grow_device makes the record and the browser drops the bud whose
        cell now holds an anchor.  Nothing for a v1 hive.  True when a message went out."""
        if int(hive.get("gen", 1) or 1) < 2 or not alcove_id:
            return False
        try:
            g = clamp(float(gr))
        except (TypeError, ValueError):
            return False
        if g != g:
            return False
        step = int(math.floor(g / BUD_STEP + 1e-9))
        key = (hive["id"], str(alcove_id))
        if self._buds.get(key) == step:
            return False
        self._buds[key] = step
        self.s.app.broadcast({"t": "hollow", "kind": "bud", "hive": hive["id"], "id": str(alcove_id),
                              "gr": round(step * BUD_STEP, 2)})
        return True

    def moves_out(self, hive, now=None, conn=None):
        """The women of a v2 hive on their way between its halls out of the world, near the player (audit 2 #5:
        background.moves_msg - their legs with their clock times; the browser walks them): to the browsers when the list
        changed since the last one, and one empty list when nobody is on her way near the player any more - they walk
        until then.  conn: to this browser alone (joining), as things stand.  True when a message went out."""
        hid = hive["id"]
        had = self._moving.get(hid)
        m = None
        if hive.get("moves") and not hive.get("dead"):
            try:
                from . import background as BG
                m = BG.moves_msg(self, hive, now)
            except Exception:
                errors.report("the Hollow: who is on her way", who=hid)
        if conn is not None:
            if m is not None:
                self.s.send(conn, m)
            return m is not None
        lst = m["list"] if m is not None else []
        if lst == (had or []):
            return False
        if m is not None:
            self._moving[hid] = lst
        else:
            self._moving.pop(hid, None)
            m = {"t": "hollow", "kind": "moves", "hive": hid, "list": []}
        self.s.app.broadcast(m)
        return True

    # ------------------------------------------------------------------ blocks placed after the founding (G-19)
    def _wright_of(self, hive):
        """Someone of the hive to answer for an unseen chore's blocks: a Wright, else its Cantor, else the hive itself."""
        w = self.units_of(hive, "wright")
        return w[0] if w else (hive.get("cantor") or hive["id"])

    def place_blocks(self, hive, writes, by=None):
        """Blocks a hive places after its founding - a grown device, a regrown anchor, a wall mended (integration G-19;
        layout.md 13.3): writes [{"cell": [x, y, z] (world), "bid", "meta", "tile"}].  A loaded chunk gets them now, as
        tracked World.set writes with the cause ("npc", by) (by: the Wright's id; for an unseen chore any Wright of the
        hive - _wright_of); a chunk not loaded but saved (touched: never stamped again) gets them queued in hive["edits"]
        (at most EDITS_MAX; the oldest go first), applied by _on_chunk when it loads, before the devices push their tiles;
        a chunk never saved needs nothing (the stamp of a grown device is published with it: grow_device).  A loaded chunk
        still waiting for its stamp (Stamper.queue: a hive founded beside the player, one restored from the worker) is
        stamped first - a tracked write marks a chunk touched, and the stamp passes a touched chunk by for good.  Returns
        {"now": n, "queued": n, "stamp": n}."""
        w = self.s.world
        by = by or self._wright_of(hive)
        out = {"now": 0, "queued": 0, "stamp": 0}
        q = hive.setdefault("edits", [])
        for e in writes or ():
            try:
                x, y, z = (int(v) for v in e["cell"])
                bid, meta = int(e["bid"]), int(e.get("meta", 0) or 0)
            except (KeyError, TypeError, ValueError):
                continue
            if not 1 <= y < CHUNK_H:
                continue                                # (no block there to place: World.set refuses it)
            tile = e.get("tile")
            key = (x >> 4, z >> 4)
            if key in w.chunks:
                self._stamp_first(key)
                if self._write_block(x, y, z, bid, meta, tile, by) > 0:
                    out["now"] += 1
                continue
            path = w._chunk_path(key[0], key[1])
            if os.path.exists(path) or writer.pending(path) is not None:
                q.append({"cell": [x, y, z], "bid": bid, "meta": meta, "tile": dict(tile) if tile else None, "by": by})
                out["queued"] += 1
            else:
                out["stamp"] += 1
        if len(q) > EDITS_MAX:
            errors.report("the Hollow: a hive's queued block writes overflowed (%d)" % len(q), who=hive.get("id"))
            del q[:len(q) - EDITS_MAX]
        return out

    def _stamp_first(self, key):
        """A loaded chunk still waiting for a hive's stamp (in Stamper.queue, or any published list not yet in it) gets it
        now, before a hive's own tracked write marks it touched (place_blocks)."""
        st = self.stamper
        try:
            lst = st.by_chunk.get(key)
            if not lst:
                return
            c = self.s.world.chunks.get(key)
            if c is None or getattr(c, "touched", False):
                return
            if all(("hive:" + e.hid) in (c.structures or ()) for e in lst):
                return
            if key in st.queue:
                st.queue.remove(key)
            st.stamp_loaded([key])
        except Exception:
            errors.report("the Hollow: a waiting chunk stamped before a hive's write")

    def _write_block(self, x, y, z, bid, meta, tile, by):
        """One block of a hive's own placed in a loaded chunk (tracked: the chunk is saved with it).  1: written now; 0: the
        world holds it already; -1: not written (its chunk is not loaded)."""
        w = self.s.world
        if (x >> 4, z >> 4) not in w.chunks:
            return -1
        if w.get(x, y, z) == bid and w.get_meta(x, y, z) == meta and (tile is None or w.get_tile(x, y, z) == tile):
            return 0
        return 1 if w.set(x, y, z, bid, meta, ("npc", by), tile=dict(tile) if tile else None) else -1

    def _on_chunk(self, ch):
        """A chunk arrived (the game thread; after the stamp's safety net, before the devices push their tiles): the block
        writes a hive queued for it while it was not loaded (place_blocks) are made - each only where the world does not
        hold it already (a chunk generated afresh has them from its stamp).  An entry leaves the queue only once it is
        made or the world holds it: a chunk dropped again before its hook ran keeps its writes for its next load."""
        key = (ch.cx, ch.cz)
        if key not in self.s.world.chunks:
            return
        for hive in list(self.hives.values()):
            q = hive.get("edits")
            if not q:
                continue
            mine = [e for e in q if (int(e["cell"][0]) >> 4, int(e["cell"][2]) >> 4) == key]
            if not mine:
                continue
            left = []
            for e in mine:
                try:
                    x, y, z = (int(v) for v in e["cell"])
                    r = self._write_block(x, y, z, int(e["bid"]), int(e.get("meta", 0) or 0), e.get("tile"),
                                          e.get("by") or self._wright_of(hive))
                except Exception:
                    errors.report("the Hollow: a queued block write", who=hive.get("id"))
                    continue                            # (a broken entry: reported once, not kept to fail again)
                if r < 0:
                    left.append(e)
            done = set(map(id, mine)) - set(map(id, left))
            hive["edits"] = [e for e in hive.get("edits") or () if id(e) not in done]

    def grow_device(self, hive, alcove_id, kind=None, by=None):
        """A device grown in one of a v2 hive's growth slots (layout.md 13.3; integration N-17, G-19) - growth (ECONOMY
        3.2) calls it when a growth completes: the slot's own spec (a growth slot of a hall's cap: its kind is fixed) or
        a one-slot device of `kind` at a dedicated shell's anchor (hive_gen2.grown_spec); hive["grown"] gains {"slot",
        "kind", "t"} (the one grown list: a plan built again from the seed places it); the plan meta kept for the session
        follows; the device record (Devices.make, index_hive) and its consoles; its blocks and tiles in the published stamp
        (a chunk generated afresh) and through place_blocks (a loaded chunk now, a saved one when it loads); its tile pushed
        to the browsers.  Returns the record, or None: a v1 hive, no meta here, no such slot or one grown already, a kind the
        slot does not take, or a kind no hive builds yet (kindspec.live - only the live ones can be grown)."""
        if int(hive.get("gen", 1) or 1) < 2 or hive.get("dead"):
            return None
        plan = self.plans.get(hive["id"])
        if not isinstance(plan, dict):
            return None
        from . import hive_gen2 as G2
        if any(isinstance(g, dict) and g.get("slot") == alcove_id for g in hive.get("grown") or ()):
            return None
        al = next((a for a in plan.get("alcoves") or () if a.get("id") == alcove_id), None)
        if al is None:
            return None
        if al.get("spec") is not None:
            spec = al["spec"]
            if kind not in (None, spec.get("kind")):
                return None
            kind = spec["kind"]
        else:
            if kind not in (al.get("kinds") or ()):
                return None
            spec = G2.grown_spec(al, kind)
        if kind not in KINDS or not KS.live(kind) or B.HOLLOW_DEVICE.get(kind) is None:
            return None
        hid = hive["id"]
        hive.setdefault("grown", []).append({"slot": alcove_id, "kind": kind, "t": round(self.now(), 1)})
        plan["alcoves"] = [a for a in plan.get("alcoves") or () if a is not al]
        spec["grown"] = True
        plan.setdefault("devices", []).append(spec)
        cnt = plan.setdefault("counts", {})
        cnt[kind] = int(cnt.get(kind, 0)) + 1
        to_world, rot = transform(hive, plan)
        dev = self.devices.make(hive, spec, to_world, rot)
        hive["devices"][dev["id"]] = dev
        self.devices.index_hive(hive)
        cons = hive.setdefault("consoles", {})
        for c in plan.get("consoles") or ():
            if c.get("dev") == spec["id"] and c.get("cell"):
                X, Y, Z = to_world(int(c["cell"][0]), int(c["cell"][1]), int(c["cell"][2]))
                cons["%d,%d,%d" % (X, Y, Z)] = dev["id"]
        writes = []
        for (x, y, z, name, m) in spec["parts"]:
            bid = G2.part_block(name)
            if bid is None:
                continue
            X, Y, Z = to_world(int(x), int(y), int(z))
            tile = None
            if [int(x), int(y), int(z)] == [int(v) for v in spec["a"]]:
                tile = dict(G2.device_tile(spec), f=(int(spec["f"]) + rot) & 3, dev=dev["id"])
                tile["occ"] = [None] * int(spec["slots"])
            elif name == G2.HB.SOCKET_NAME:
                tile = {"type": "hpart", "dev": dev["id"]}
            writes.append({"cell": [X, Y, Z], "bid": bid, "meta": world_meta(bid, int(m), rot) if bid else 0, "tile": tile})
        self._stamp_more(hive, writes)
        self.place_blocks(hive, writes, by)
        self._buds.pop((hid, alcove_id), None)
        self.devices.touch(dev, now=True)
        self.log("%s grew %s." % (_cap(hive["name"]), (KINDS[kind].noun if getattr(KINDS[kind], "noun", None) else kind)), hid)
        return dev

    def _stamp_more(self, hive, writes):
        """A hive's published stamp with more of its own blocks in it (a grown device): new ChunkWrites for the chunks they
        fall in - the published lists are replaced whole, never edited (other threads read them) - so a chunk generated
        afresh from now on is stamped with them."""
        hid = hive["id"]
        cur = dict(self.stamper.hives.get(hid) or {})
        if not cur:
            return
        box = next(iter(cur.values())).box
        changed = {}
        for e in writes:
            x, y, z = e["cell"]
            key = (x >> 4, z >> 4)
            ce = changed.get(key)
            if ce is None:
                old = cur.get(key)
                ce = ChunkWrites(hid, old.box if old is not None else box)
                if old is not None:
                    for f in ("cols", "cells", "tiles", "blight", "displays", "runs", "apron"):
                        setattr(ce, f, list(getattr(old, f)))
                changed[key] = ce
            idx = (((x & 15) << 4) | (z & 15)) * CHUNK_H + y
            ce.cells.append((idx, int(e["bid"]), int(e["meta"])))
            if e.get("tile"):
                ce.tiles.append((idx, dict(e["tile"])))
        cur.update(changed)
        self.stamper.publish(hid, cur)

    def places(self):
        """Hive places for /api/travel (sim/travel.py): always listed, travel only once visited (survival)."""
        return [{"id": "hive:" + h["id"], "kind": "hive", "name": h["name"], "x": h["x"], "z": h["z"], "r": self.reach_of(h),
                 "visited": bool(h.get("visited")), "alive": not h.get("dead")} for h in self.hives.values()]

    def travel_spot(self, hid):
        h = self.hives.get(hid)
        if h is None:
            return None
        g = (h.get("a") or {}).get("gate_out")
        if g:
            return [g[0] + 0.5, g[1] + 0.01, g[2] + 0.5]
        return [h["x"] + 0.5, h["y"] + 1.01, h["z"] - int(h.get("half", HALF)) - 4.5]

    def snapshots(self, ppos):
        if self.ships is None:
            return []
        try:
            return self.ships.snapshots(ppos)
        except Exception:
            errors.report("the Hollow: ship snapshots")
            return []

    def admin_ok(self, key=None, conn=None):
        """The tools API's gate (integration G-14: admin only): the session's own key (admin_key - written into the world's
        folder as ADMIN_KEY_FILE for the tools on this machine: the tour, the tests), or - for a message - a connection
        that has joined this session (the game's own browser, whose overseer panel sends every admin op).  Anyone else
        (a request without the key, a socket that never joined) is refused."""
        if isinstance(key, str) and key and secrets.compare_digest(key.encode("utf-8", "replace"),
                                                                   self.admin_key.encode("ascii")):
            return True
        return isinstance(conn, dict) and conn.get("player") is not None

    def http_get(self, path, q):
        if path in ("hollow/plan", "hollow/activate"):
            # the tools API (integration G-14; CLIENT I-12): admin only
            if not self.admin_ok(q.get("key")):
                return 403, {"error": "admin only"}, "json"
            if path == "hollow/plan":
                hid = str(q.get("hive") or "")
                h = self.hives.get(hid) if hid else next((x for x in self.hives.values()
                                                          if int(x.get("gen", 1) or 1) >= 2 and not x.get("dead")), None)
                m = self.plan_msg(h) if h is not None else None
                if m is None:
                    return 404, {"error": "no plan for that hive (a v1 hive has none; a v2 hive's comes once it stands)",
                                 "hive": hid or None}, "json"
                return 200, m, "json"
            nid = str(q.get("nid") or "")
            mgr = self.s.npcs
            sm = mgr.index.get(nid)
            if sm is None or not sm.get("ax") or not sm.get("alive"):
                return 404, {"error": "not one of the Hollow's people", "nid": nid or None}, "json"
            pos = sm.get("pos") or ()
            loaded = len(pos) >= 3 and (int(math.floor(pos[0])) >> 4, int(math.floor(pos[2])) >> 4) in self.s.world.chunks
            n = self.activate(nid)                  # (never someone under ADULT inside a hive: audit C1(b))
            # (her chunk not loaded: npcs.activate has asked for it - the caller asks again once it is: "pending")
            pending = n is None and len(pos) >= 3 and not loaded and not self._minor_inside(sm, pos)
            return 200, {"ok": n is not None, "nid": nid, "active": nid in mgr.active, "pending": bool(pending),
                         "pos": [round(v, 2) for v in n.pos] if n is not None else None,
                         "hold": (n.d.get("ahold") or {}).get("dev") if n is not None else None}, "json"
        if path == "hollow/ufos":
            lst = []
            if self.ships is not None:
                try:
                    lst = self.ships.api_list()
                except Exception:
                    errors.report("the Hollow: the ships for the map")
            return 200, {"t": round(self.now(), 1), "list": lst}, "json"
        if path == "hollow/hives":
            return 200, {"t": round(self.now(), 1), "list": self.hive_list()}, "json"
        if path == "hollow/debug":
            return 200, self.debug(), "json"
        if path == "hollow/devices":
            # every device of a hive (for tools: the screenshot tour, tests): kind, anchor, facing, where a Keeper stands,
            # who is in it; plus the hive's anchors (gate, pad, ramp, nexus...)
            h = self.hives.get(str(q.get("hive") or "")) or (next(iter(self.hives.values())) if self.hives else None)
            if h is None:
                return 200, {"hive": None, "devices": []}, "json"
            devs = [{"id": d["id"], "kind": d["kind"], "a": d["a"], "f": d.get("f", 0), "stand": d.get("stand"),
                     "occ": [o for o in d.get("occ") or () if o], "st": d.get("st"), "room": d.get("room")}
                    for d in h["devices"].values()]
            return 200, {"hive": h["id"], "name": h["name"], "x": h["x"], "y": h["y"], "z": h["z"], "rot": h.get("rot"),
                         "a": {k: v for k, v in (h.get("a") or {}).items() if k not in ("rooms",)},
                         "stands": h.get("stands"), "pens": h.get("pens"), "devices": devs}, "json"
        return None

    def debug(self):
        mgr = self.s.npcs
        out = {"rolled": self.rolled, "option": self.option(), "hives": []}
        for h in self.hives.values():
            devs = {}
            for dev in h["devices"].values():
                e = devs.setdefault(dev["kind"], [0, 0])
                e[0] += int(dev.get("slots", 1))
                e[1] += sum(1 for o in dev.get("occ") or () if o)
            out["hives"].append({"id": h["id"], "name": h["name"], "x": h["x"], "z": h["z"], "y": h["y"], "rot": h["rot"],
                                 "doctrine": h["doctrine"], "size": h["size"], "power": h.get("power"), "reach": h.get("reach"),
                                 "alarm": h.get("alarm"), "lumen": h.get("lumen"), "parts": h.get("parts"),
                                 "units": len(self.units_of(h)), "captives": len(self.captives_of(h)), "devices": devs,
                                 "known": sorted((h.get("known") or {}).keys()), "missions": h.get("missions"),
                                 "active": sum(1 for nid in (h.get("units") or []) + (h.get("captives") or []) if nid in mgr.active)})
        if self.ships is not None:
            try:
                out["ships"] = self.ships.api_list()
            except Exception:
                pass
        out["events"] = self.events[-20:]
        # the safety layer's counters: a player's verb refused by the guard (devices.REFUSED, by kind and reason) and an
        # act the panel's monitor undid (panel.MONOTONE, CONTROLS 3.10 - any count is a kind's bug)
        try:
            from . import devices as DV
            out["refused"] = {"total": int(sum(DV.REFUSED.values())),
                              "by": {"%s %s: %s" % k: v for k, v in sorted(DV.REFUSED.items())[:40]}}
            out["monotone"] = {"total": int(sum(DV.MONOTONE.values())),
                               "by": {"%s %s" % k: v for k, v in sorted(DV.MONOTONE.items())[:40]}}
        except Exception:
            errors.report("the Hollow: the debug counters")
        return out

    # ------------------------------------------------------------------ messages
    PANEL_MESSAGES = ("hdev_open", "hdev_focus", "hdev_act", "hdev_cfg", "hdev_preset", "hdev_find", "hdev_close")

    def on_message(self, conn, msg):
        t = msg.get("t")
        if t in self.PANEL_MESSAGES:
            return self.devices.on_message(conn, msg)
        if t == "hollow_admin":
            self.admin(conn, msg)
            return True
        return False

    def admin(self, conn, msg):
        op = msg.get("op")
        p = self.s.player
        if not self.admin_ok(msg.get("key"), conn):
            if isinstance(conn, dict) and conn.get("ws") is not None:
                self.s.send(conn, {"t": "notify", "kind": "info", "text": "Only the admin can do that."})
            return
        if op == "hive_found":
            pos = msg.get("pos") or p.pos
            try:
                x, z = float(pos[0]), float(pos[2] if len(pos) > 2 else pos[1])
            except (TypeError, ValueError, IndexError):
                return
            towns = [t for t in self.s.towns if not t.get("destroyed")]
            town = min(towns, key=lambda t: math.hypot(t["x"] - x, t["z"] - z)) if towns else None
            self.refused = None
            if town is None:
                self.s.send(conn, {"t": "notify", "kind": "info", "text": "No hive could grow there."})
                return

            def told(job, town=town):
                h = job.hive
                if h:
                    text = "%s grew near %s." % (_cap(h["name"]), town.get("name"))
                elif job.refused == "changed":
                    text = "No hive can grow there: that ground has been changed (built on, dug or lived in). Look at untouched land."
                elif job.refused:
                    text = "No hive can grow there: %s." % SITE.REASONS.get(job.refused, job.refused)
                else:
                    text = "No hive could grow there."
                self.s.send(conn, {"t": "notify", "kind": "world" if h else "info", "text": text})
            size = msg.get("size") if msg.get("size") in SIZES else None             # (G-14: the tour's size and doctrine)
            doctrine = msg.get("doctrine") if msg.get("doctrine") in DOCTRINES else None
            self.start_found(town, at=(x, z) if msg.get("here") else None, why="admin", on_done=told, size=size,
                             doctrine=doctrine)
            return
        if op == "ufo_fly":
            pos = msg.get("pos") or [p.pos[0], p.pos[2]]
            try:
                x, z = float(pos[0]), float(pos[-1])
            except (TypeError, ValueError, IndexError):
                return
            hive = self.nearest_hive(x, z)
            if hive is None or self.ships is None:
                self.s.send(conn, {"t": "notify", "kind": "info", "text": "There is no hive to send a ship from."})
                return
            u = self.ships.launch(hive, {"kind": "fly", "tx": x, "tz": z, "by": "admin"})
            self.s.send(conn, {"t": "notify", "kind": "world", "text": "A harrow-ship rises from %s." % hive["name"] if u else
                               "The hive has no ship ready."})
            return
        if op == "power":
            # (integration G-14: the tour's dark shots) the nearest hive's power - or that of the hive named - held at v
            # until it is asked for at 1 again: its halls dim, its machines rest and let go as they do at that power
            hive = self.hives.get(str(msg.get("hive"))) if msg.get("hive") else self.nearest_hive(p.pos[0], p.pos[2])
            v = _t_of(msg.get("v"))
            if hive is None or hive.get("dead") or v is None:
                self.s.send(conn, {"t": "notify", "kind": "info", "text": "There is no hive to set the power of."})
                return
            v = clamp(v)
            if v < 1.0:
                self._power_held[hive["id"]] = v
            else:
                self._power_held.pop(hive["id"], None)
            self._set_power(hive, v)
            self.s.send(conn, {"t": "notify", "kind": "world", "text": "%s: its power %s." % (
                _cap(hive["name"]), "held at %d%%" % round(100 * v) if v < 1.0 else "is its own again")})

    def nearest_hive(self, x, z, alive=True):
        best = None
        for h in self.hives.values():
            if alive and h.get("dead"):
                continue
            d = math.hypot(h["x"] - x, h["z"] - z)
            if best is None or d < best[0]:
                best = (d, h)
        return best[1] if best else None

    # ------------------------------------------------------------------ F6: send a ship at someone
    def _place_of(self, nid):
        """Where somebody is, as far as anyone can tell: herself in the world, else her record's place, her home, her town.  (The
        entry of someone who has never been in the world yet has the map's corner for a place.)"""
        w = self.ships._where(nid) if self.ships is not None else None
        if w is not None:
            return [w[0], w[1], w[2]]
        n = self.s.npcs.active.get(nid)
        return list(n.pos) if n is not None else None

    def ufo_check(self, nid):
        """May a ship be sent for this person (F6)?  {"ok", "why", "hive"}."""
        mgr = self.s.npcs
        sm = mgr.index.get(nid) or {}
        n = mgr.active.get(nid)
        sex = n.sex if n is not None else sm.get("sex")
        age = n.age if n is not None else sm.get("age")
        alive = n.alive if n is not None else sm.get("alive")
        if not alive:
            return {"ok": False, "why": "Not alive.", "hive": None}
        if is_hollow(n.d if n is not None else (mgr.load_record(nid) or {})):
            return {"ok": False, "why": "One of the Hollow.", "hive": None}
        if not target_ok(sex, age, True):
            return {"ok": False, "why": "The Hollow take only adult women.", "hive": None}
        if sm.get("ax") or (n is not None and (n.d.get("ahold") or n.d.get("taken"))):
            return {"ok": False, "why": "Already held by the Hollow.", "hive": None}
        if (n is not None and n.d.get("display")) or sm.get("state") == "capsule":
            return {"ok": False, "why": "Held elsewhere.", "hive": None}
        if self.ships is not None and self.ships.after(nid):
            return {"ok": False, "why": "A ship is already on its way for her.", "hive": None}
        if not takeable_id(mgr, nid):                               # (as the ship itself will find: it would not set out)
            return {"ok": False, "why": "The Hollow will not take her as she is.", "hive": None}
        pos = self._place_of(nid) or [0, 0, 0]
        h = self.nearest_hive(pos[0], pos[2])
        return {"ok": True, "why": None if h else "No hive yet: one will grow near her town first.",
                "hive": h["name"] if h else None}

    def ufo_abduct(self, nid, conn=None):
        """F6: a ship sent for her (founding a hive near her town first if the world has none near enough)."""
        chk = self.ufo_check(nid)
        if not chk["ok"]:
            if conn is not None:
                self.s.send(conn, {"t": "notify", "kind": "info", "text": chk["why"]})
            return False
        mgr = self.s.npcs
        sm = mgr.index.get(nid) or {}
        pos = self._place_of(nid)
        town = self.town(sm.get("town"))
        if pos is None and town is not None:
            pos = [town["x"], 64, town["z"]]
        if pos is None:
            return False
        hive = self.nearest_hive(pos[0], pos[2])
        if hive is None or math.hypot(hive["x"] - pos[0], hive["z"] - pos[2]) > 1600:
            near = town or min(self.s.towns, key=lambda t: math.hypot(t["x"] - pos[0], t["z"] - pos[2]))
            if NEW_GEN < 2:
                hive = self.found_hive(near, why="ufo")
            else:
                # (a hive grows near her town first - a job of a second or two - and its ship sets out once it stands)
                def grown(job, nid=nid, conn=conn):
                    if job.hive is None:
                        if conn is not None:
                            self.s.send(conn, {"t": "notify", "kind": "info", "text": "No hive could grow near her."})
                        return
                    self._abduct_from(job.hive, nid, conn)
                self.start_found(near, why="ufo", on_done=grown)
                if conn is not None:
                    self.s.send(conn, {"t": "notify", "kind": "world", "text": "A hive stirs under the land near %s; its ship will "
                                       "follow." % (near.get("name") or "her town")})
                return True
            if hive is None:
                if conn is not None:
                    self.s.send(conn, {"t": "notify", "kind": "info", "text": "No hive could grow near her."})
                return False
        return self._abduct_from(hive, nid, conn)

    def _abduct_from(self, hive, nid, conn=None):
        """F6: the hive's ship sent for her."""
        if self.ships is None:
            return False
        if not self.ufo_check(nid)["ok"]:
            return False
        sm = self.s.npcs.index.get(nid) or {}
        u = self.ships.launch(hive, {"kind": "abduct", "target": nid, "by": "admin"})
        if conn is not None:
            self.s.send(conn, {"t": "notify", "kind": "world" if u else "info",
                               "text": ("A harrow-ship rises from %s, seeking %s." % (hive["name"], sm.get("name") or nid)) if u else
                               "The hive's ship is not ready."})
        return bool(u)

    # ------------------------------------------------------------------ world edits
    def on_block_broken(self, x, y, z, bid, meta, tile, cause):
        if bid in B.DEVICE_KIND:
            self.devices.on_block_broken(x, y, z, bid, meta, tile, cause)
        hive = self.hive_at((x, y, z), pad=8.0)
        if hive is not None and bid == B.HOLLOW_VAULT and self.logi is not None:
            try:
                self.logi.mirror(hive)                  # (a factory hive's vault: what it showed is spilled - booked as it breaks)
            except Exception:
                errors.report("the Hollow: a vault broken open", who=hive.get("id"))
        if hive is not None and bid == B.HOLLOW_DOOR and int(hive.get("gen", 1) or 1) >= 2:
            # a seal-door broken: no door to anyone now (route.door_open reads the world for every keyless walker's
            # plan); the routes kept for the doors as they were go (layout.md 19.2)
            ROUTE.doors_changed(self, hive)
        if hive is not None and bid not in B.DEVICE_KIND and int(hive.get("gen", 1) or 1) >= 2:
            try:
                from . import growth as G
                G.on_block_broken(self, x, y, z, bid, meta, tile, cause, hive=hive)     # (a wall for its Wrights to mend)
            except Exception:
                errors.report("the Hollow: a wall to mend", who=hive.get("id"))
        if hive is not None and cause and cause[0] == "player" and not player_hidden(self.s):     # (creative: unheard)
            hive["alarm"] = clamp(hive.get("alarm", 0.0) + (0.25 if B.BLOCKS[bid]["name"] in ("hollow_door", "hollow_bars") else 0.03))
            try:
                from . import alien_mind as AM
                AM.on_alarm(self, hive, "noise", None, cause[1] if len(cause) > 1 else None, pos=(x, y, z))
            except Exception:
                errors.report("the Hollow: the alarm (a block broken)")

    def shutdown(self):
        pool, self.found_pool = getattr(self, "found_pool", None), None
        if pool is not None:
            from ..core import pools
            pools.retire(pool)                          # (in the background: never blocks quitting)
        # what the factory's modules keep of this world's hives between two beats, by their ids: let go with the world
        # (the next one's hives have the same ids)
        try:
            from . import ambient, background, economy, social
            economy.forget()
            for hid, hive in self.hives.items():
                background.forget(hid, hive)            # (its queue and budgets: of this very record)
                ambient.forget(hid)                     # (tables built again when next asked for)
                social.forget(hid)
        except Exception:
            errors.report("the Hollow: forgetting a world's hives")
