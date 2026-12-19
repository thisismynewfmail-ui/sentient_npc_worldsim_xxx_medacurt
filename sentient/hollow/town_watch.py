"""What people make of the Hollow (docs/hollow.md, the design's "human side"): terror at the true form, suspicion of a
Mask, lights in the sky, the missing and the families who search for them, the town's alert and its curfew, the rescued
coming home.

Nothing here is told to anyone who did not see, hear or learn it: a person reacts to what their own eyes give them
(perceived: the percepts of their perception pass, by light and line of sight), to a cry they hear, to a ship they can
see (ufo.py asks), to a disappearance in their own family once they are about to miss her.  The town keeps what its
people have come to know:

    towns[tid] = {"alert": 0..1, "aware": bool, "level": "unknown"|"rumour"|"known", "ev": evidence,
                  "missing": [{"id", "t", "seen", "how", "back", "kin_told": [ids], "name", "first", "pos", "hive",
                               "noticed", "due", "kin": [ids], "home", "old"}],
                  "sightings": [{"t", "kind", "pos"}], "curfew": bool, "t", "news": {key: t}, "hives": {hid: {...}},
                  "seen": {alien id: {"by": [ids], "guard", "t"}}, "beams": {nid: n}}

The level rises with each thing the town notices (a disappearance, lights, a witnessed taking, one of them seen, a woman
come home); the alert rises the same way and decays over days.  High alert at night is a curfew (women and children
indoors), guards on the town's edge, strangers watched harder; cantor.py reads alert() (lures and raids fail more).

A person's own share is n.d["hw"] (saved with them): {"fear": {"id", "t", "pos", "what"}, "susp": {alien: [s, t, seen,
flags]}, "seen": {alien: t}, "held": {nid: t}, "kin": {nid: {"t", "name"}}, "escort": {...}, "warned": t, ...}.

Interface (manager.py, ufo.py and the hooks in ai/ and sim/ call these; every call guarded by its caller):
    TownWatch(H)
    .step(dt)
    .perceived(n, pc, now)                 a person percept of one of them (pc["hollow"] / pc["mask"] / pc["cloak"]),
                                            of someone they hold (pc["held"], pc["held_by"]) or have taken (pc["taken"])
    .candidates(br, ctx, n, out, add, sch) an ordinary person's candidates while hives exist
    .on_ufo_seen(n, ship) / .on_beam_seen(n, ship, victim)
    .sighting(tid, kind, pos)              lights over a town far from the player (no one in the world saw them)
    .on_taken(n, hive, by, how)            someone taken in the world (and who saw it)
    .on_taken_record(nid, rec, hive, how)  someone taken out of the world (missed at home later)
    .missing_old(tid, nid, days)           a woman taken on the road before the hive was found
    .on_back(nid, hive, why)               she is free
    .alert(tid) -> 0..1, .rumour_level(tid) -> "unknown"|"rumour"|"known"
    .to_json() / .from_json(d)
"""
import math
import random

from ..core import errors
from ..core.rng import clamp, hash64
from ..ai import actions as A
from ..ai import nav
from ..ai import perception as P
from ..life.memory import GAME_HOUR, GAME_DAY
from . import is_hollow, masked, ADULT
from . import route as ROUTE

LEVELS = ("unknown", "rumour", "known")
EV_RUMOUR, EV_KNOWN = 1.5, 4.5     # evidence for each level
ALERT_DECAY = 1.0 / (4.0 * GAME_DAY)   # per clock second (a quarter a day)
CURFEW_A = 0.5                     # alert above this at night: the curfew
WATCH_A = 0.4                      # guards on the edge at night above this
FEAR_T = 90.0                      # an alien seen (or cried about) keeps people in this long after
SEEN_EVERY = 20.0                  # one person's full reaction to the same alien, at most this often
CRY_EVERY = 30.0                   # one person cries out at most this often
CRY_R = 40.0                       # a cry is heard (and believed) this far
UFO_EVERY = 40.0                   # one person's full reaction to a ship
HELD_EVERY = 45.0
AVOID_S, WARN_S, REPORT_S = 0.35, 0.5, 0.65     # suspicion of a Mask: keep clear, warn others, tell a guard
TEAR_K = 0.03                      # a guard grappling a Mask tears this much of its face each look
LURE_TASKS = ("lure", "lure_lead", "stalk", "follow", "watch_woman", "court")
LURE_CUE_MAX = 0.01                # a Mask seen leading a woman off (pc["luring"]): the most that adds to suspicion's rate
MISSING_KEEP = 6 * GAME_DAY        # a missing entry who came home is forgotten after this
MINOR_MARGIN = 24.0                # (audit C1(a)) a searcher under ADULT keeps this far past every hive's extent and reach
MINOR_STEP = 6.0                   # ... her search drawn back toward her town in steps of this until it is clear
FALLBACK = {
    "w_alien_terror": "What - what is that thing?!", "guard_alien": "Hollow! To arms!", "w_ufo": "Lights in the sky - look!",
    "w_beam": "She's going up into the light!", "w_abduction": "They took {name}!", "w_suspicion": "There's something wrong with that stranger.",
    "w_warn": "Don't follow strangers off the road. Not now.", "w_report_alien": "Guard! There's something wrong with the stranger.",
    "w_mask_shed": "His face - it's coming off!", "kin_missing": "Has anyone seen {name}? She never came home.",
    "kin_search_call": "{name}! {name}, answer me!", "kin_grief": "She only went out for a moment...",
    "kin_reunion": "{name}! You're home!", "curfew": "Curfew! Women indoors by dark!",
}


def _r(v, k=1):
    return round(float(v), k)


def _ground_y(s, x, z):
    try:
        from ..ai import routes as R
        return float(R.landmap(s.wm).column(x, z)[0])
    except Exception:
        return 64.0


def _guard(n):
    """A guard or a soldier - grown: the watch's fights, pursuits, watches on the dark and rescues are for adults only
    (audit C1(a): every intent that can lead into a hive's extent needs ADULT; a guard of 17.9 shelters with the rest)."""
    return n.profession in ("guard", "soldier") and _adult(n)


def _adult(n):
    try:
        return float(getattr(n, "age", 0.0)) >= ADULT
    except (TypeError, ValueError):
        return False


def minor_clear(H, pos, margin=MINOR_MARGIN):
    """Is pos clear of every living hive - outside its extent (its record's bounding box over every deck, or a v1 core's
    bounds) and its reach, plus the margin, horizontally?  (Audit C1(a): younger kin search only in town and on roads
    outside a hive's extent plus a margin.)  In doubt: not clear."""
    try:
        x, z = float(pos[0]), float(pos[2])
    except (TypeError, ValueError, IndexError, KeyError):
        return False
    for hive in list((getattr(H, "hives", None) or {}).values()):
        if not isinstance(hive, dict) or hive.get("dead"):
            continue
        try:
            b = hive.get("extent") or hive.get("bounds")
            if b:
                dx = max(float(b[0]) - x, 0.0, x - (float(b[2]) + 1.0))
                dz = max(float(b[1]) - z, 0.0, z - (float(b[3]) + 1.0))
                if math.hypot(dx, dz) <= margin:
                    return False
            reach = float(H.reach_of(hive)) if hasattr(H, "reach_of") else float(hive.get("r") or 44.0)
            if math.hypot(x - float(hive["x"]), z - float(hive["z"])) <= reach + margin:
                return False
        except (TypeError, ValueError, KeyError):
            return False
    return True


def _held(d):
    return d.get("taken") or _in_hold(d)


def _in_hold(d):
    return d.get("ahold") or d.get("tether") or d.get("crown") or d.get("display") or d.get("beam")


class TownWatch:
    def __init__(self, H):
        self.H = H
        self.s = H.s
        self.towns = {}
        self.pending = {}           # kin id -> [[tid, missing nid], ...]: to be told when next in the world (rebuilt on load)
        self._t1 = -1e9
        self._al = None
        self._al_t = -1e9

    # ================================================================== small helpers
    def _now(self):
        return self.s.clock.t

    def _t(self, tid):
        t = self.towns.get(tid)
        if t is None:
            t = self.towns[tid] = self._blank()
        return t

    def _blank(self):
        return {"alert": 0.0, "aware": False, "level": "unknown", "ev": 0.0, "missing": [], "sightings": [], "curfew": False,
                "t": _r(self._now()), "news": {}, "hives": {}, "seen": {}, "beams": {}}

    def _hw(self, n):
        hw = n.d.get("hw")
        if not isinstance(hw, dict):
            hw = n.d["hw"] = {}
        return hw

    def _lines(self):
        if self._al is None and self._now() - self._al_t > 60.0:
            self._al_t = self._now()
            try:
                from . import alien_lines
                self._al = alien_lines
            except Exception:
                self._al = None
        return self._al

    def line(self, key, n=None, cat=None, **fmt):
        """A line of alien_lines.py (the speaker's temper, the strong variant when mature), else a plain one."""
        AL = self._lines()
        if AL is not None:
            try:
                s = AL.pick(self.s.npcs, key, n, None, cat, **fmt)
                if s and s != "...":
                    return s
            except Exception:
                errors.report("the Hollow: a line of the town watch")
        s = FALLBACK.get(key, "...")
        try:
            return s.format(**{k: (v or "her") for k, v in dict({"name": "her"}, **fmt).items()})
        except (KeyError, IndexError, ValueError):
            return s

    def _town_of(self, n):
        if n.town:
            return n.town
        t = self.s.townreg.town_at(n.pos[0], n.pos[2])
        return t["id"] if t else None

    def _post(self, tid, key, text, every):
        rec = self._t(tid)
        now = self._now()
        if now - float(rec["news"].get(key, -1e9)) < every:
            return False
        rec["news"][key] = _r(now)
        try:
            self.s.director.post(text, "hollow", tid)
        except Exception:
            errors.report("the Hollow: the town's news")
        return True

    def _tname(self, tid):
        t = self.s.town_by_id.get(tid)
        return t["name"] if t else "the town"

    def _evidence(self, rec, k, at_least=None):
        rec["ev"] = _r(float(rec.get("ev", 0.0)) + k, 2)
        rec["aware"] = True
        lvl = rec.get("level") or "unknown"
        want = lvl
        if rec["ev"] >= EV_KNOWN:
            want = "known"
        elif rec["ev"] >= EV_RUMOUR:
            want = "rumour" if lvl == "unknown" else lvl
        if at_least is not None and LEVELS.index(at_least) > LEVELS.index(want):
            want = at_least
        if LEVELS.index(want) > LEVELS.index(lvl):
            rec["level"] = want

    def _alert(self, rec, k):
        rec["alert"] = _r(clamp(float(rec.get("alert", 0.0)) + k), 4)

    def _say(self, n, text, kind=None):
        mgr = self.s.npcs
        try:
            if kind:
                mgr.shout(n, text, kind)
            else:
                mgr.say(n, text)
        except Exception:
            errors.report("the Hollow: someone's words", who=n.id)

    def _interrupt(self, n, why="hollow"):
        br = self.s.npcs.brains.get(n.id)
        if br is not None:
            br.interrupt = why

    # ================================================================== what the town knows
    def alert(self, tid):
        return clamp(float((self.towns.get(tid) or {}).get("alert", 0.0)))

    def rumour_level(self, tid):
        lvl = (self.towns.get(tid) or {}).get("level")
        return lvl if lvl in LEVELS else "unknown"

    def sighting(self, tid, kind, pos):
        """Lights over a town far from the player: somebody saw them; the town talks."""
        if not tid or tid not in self.s.town_by_id:
            return
        rec = self._t(tid)
        now = self._now()
        last = rec["sightings"][-1] if rec["sightings"] else None
        if last and last.get("kind") == kind and now - float(last.get("t", 0)) < GAME_HOUR * 2:
            return
        self._sight(rec, kind, pos, now)
        self._alert(rec, 0.05)
        self._evidence(rec, 0.6)
        self._post(tid, "lights", "Lights in the sky over %s." % self._tname(tid), GAME_DAY * 0.5)

    def _sight(self, rec, kind, pos, now):
        rec["sightings"].append({"t": _r(now), "kind": kind, "pos": [_r(v) for v in (pos or [0, 0, 0])]})
        if len(rec["sightings"]) > 24:
            del rec["sightings"][:len(rec["sightings"]) - 24]

    # ================================================================== the beat
    def step(self, dt):
        tt = self.s.tick_n * 0.05
        if tt - self._t1 < 1.0:
            return
        self._t1 = tt
        now = self._now()
        for tid, rec in list(self.towns.items()):
            try:
                self._town_tick(tid, rec, now)
            except Exception:
                errors.report("the Hollow: a town's watch", who=tid)
        if self.pending:
            try:
                self._tell_kin(now)
            except Exception:
                errors.report("the Hollow: telling the families")

    def _town_tick(self, tid, rec, now):
        dtc = max(0.0, now - float(rec.get("t", now)))
        rec["t"] = _r(now)
        floor = 0.12 if rec.get("level") == "known" else 0.0
        if rec["alert"] > floor:
            rec["alert"] = _r(max(floor, rec["alert"] - dtc * ALERT_DECAY), 4)
        try:
            h = self.s.clock.hour
        except Exception:
            h = 12.0
        cur = rec["alert"] > CURFEW_A and (h >= 20 or h < 6)
        if cur != bool(rec.get("curfew")):
            rec["curfew"] = cur
            if cur:
                self._curfew_on(tid, rec, now)
        keep = []
        for m in rec.get("missing") or ():
            if m.get("back") is None and not m.get("noticed") and now >= float(m.get("due", 1e18)):
                self._notice(tid, rec, m, now)
            if m.get("back") is not None and not m.get("home"):
                self._homecoming(tid, rec, m, now)
            if m.get("home") and now - float(m["home"]) > MISSING_KEEP:
                continue
            keep.append(m)
        if len(keep) > 40:
            keep = keep[-40:]
        rec["missing"] = keep
        if rec.get("seen") and len(rec["seen"]) > 16:
            for k in sorted(rec["seen"], key=lambda k: rec["seen"][k].get("t", 0))[:8]:
                rec["seen"].pop(k, None)

    def _curfew_on(self, tid, rec, now):
        """The curfew begins: a guard calls it in the street; women and children make for home."""
        mgr = self.s.npcs
        cried = False
        for o in list(mgr.active.values()):
            if o.town != tid or not o.alive or o.sleeping or o.body.unconscious or is_hollow(o) or _held(o.d):
                continue
            if not cried and _guard(o):
                self._say(o, self.line("curfew", o), "shout")
                cried = True
            if o.sex == "f" or o.age < 16:
                self._interrupt(o, "curfew")
        self._post(tid, "curfew", "%s keeps its women indoors after dark, for fear of the Hollow." % self._tname(tid), GAME_DAY * 2)

    # ================================================================== the missing
    def _due(self, t):
        """When her absence is noticed: the first night she does not come home (or the morning, if taken at night)."""
        df = t / 1200.0 + 0.25
        h = (df % 1.0) * 24.0
        base = math.floor(df)
        if h >= 21.0 or h < 6.0:
            target = base + (7.0 / 24.0 if h < 6.0 else 1.0 + 7.0 / 24.0)
        else:
            target = base + 22.0 / 24.0
        return _r((target - 0.25) * 1200.0 + random.uniform(0.0, 1.5) * GAME_HOUR)

    def _entry(self, tid, nid):
        rec = self.towns.get(tid)
        for m in (rec or {}).get("missing") or ():
            if m.get("id") == nid and not m.get("home"):
                return m
        return None

    def _find(self, nid):
        for tid, rec in self.towns.items():
            for m in rec.get("missing") or ():
                if m.get("id") == nid and not m.get("home"):
                    return tid, m
        return None, None

    def _add_missing(self, tid, nid, name, first, pos, hive, how, t=None):
        rec = self._t(tid)
        m = self._entry(tid, nid)
        now = self._now() if t is None else t
        if m is None:
            m = {"id": nid, "t": _r(now), "seen": False, "how": how, "back": None, "kin_told": [], "name": name, "first": first,
                 "pos": [_r(v) for v in pos] if pos else None, "hive": (hive or {}).get("id"), "noticed": False,
                 "due": self._due(now), "kin": None, "home": None}
            rec["missing"].append(m)
        else:
            m.update({"t": _r(now), "how": how, "back": None, "home": None, "noticed": False, "due": self._due(now)})
        return m

    def on_taken(self, n, hive, by, how):
        tid = n.d.get("town")
        if not tid or tid not in self.s.town_by_id:
            return
        m = self._add_missing(tid, n.id, n.name, n.d.get("first") or n.name, n.pos, hive, how)
        if how != "ufo":
            self._witness_taking(n, by, how, tid, m)          # (the beam's witnesses come from the ship: on_beam_seen)

    def on_taken_record(self, nid, rec, hive, how):
        tid = (rec or {}).get("town")
        if not tid or tid not in self.s.town_by_id:
            return
        self._add_missing(tid, nid, rec.get("name") or nid, rec.get("first") or rec.get("name") or "her", rec.get("pos"), hive, how)

    def missing_old(self, tid, nid, days):
        """A woman taken on the road days ago: her town noticed long since (a mystery, a little more fear)."""
        if not tid or tid not in self.s.town_by_id:
            return
        sm = self.s.npcs.index.get(nid) or {}
        t0 = self._now() - float(days) * GAME_DAY
        m = self._add_missing(tid, nid, sm.get("name") or nid, sm.get("first") or "her", None, None, "road", t=t0)
        m["noticed"] = True
        m["old"] = True
        m["kin"] = self._kin_of(nid)
        for k in m["kin"]:
            self.pending.setdefault(k, []).append([tid, nid])
        rec = self._t(tid)
        self._evidence(rec, 0.6)
        self._alert(rec, 0.04)

    def _kin_of(self, nid):
        """Who misses her: her parents, children, brothers and sisters, her husband, her close friends."""
        idx = self.s.npcs.index
        sm = idx.get(nid) or {}
        ids = list(sm.get("kin") or []) + [sm.get("partner")]
        for oid, r in (sm.get("rel") or {}).items():
            try:
                if float(r[0]) > 0.45 or float(r[1]) > 0.3:
                    ids.append(oid)
            except (TypeError, ValueError, IndexError):
                continue
        out = []
        for k in ids:
            if not k or k == nid or k in out:
                continue
            sk = idx.get(k)
            if sk is None or not sk.get("alive") or sk.get("ax") or sk.get("hcaste"):
                continue
            out.append(k)
        return out[:10]

    def _notice(self, tid, rec, m, now):
        m["noticed"] = True
        m["kin"] = self._kin_of(m["id"])
        for k in m["kin"]:
            if k not in m["kin_told"]:
                self.pending.setdefault(k, []).append([tid, m["id"]])
        self._alert(rec, 0.12)
        self._evidence(rec, 1.0)
        if not m.get("old"):
            self._post(tid, "missing:" + m["id"], "%s has gone missing from %s." % (m.get("name") or "A woman", self._tname(tid)),
                       GAME_DAY * 30)

    def _tell_kin(self, now):
        mgr = self.s.npcs
        for kid in list(self.pending.keys()):
            n = mgr.active.get(kid)
            if n is None:
                if kid not in mgr.index or not (mgr.index.get(kid) or {}).get("alive"):
                    self.pending.pop(kid, None)
                continue
            if not n.alive or is_hollow(n) or _held(n.d):
                self.pending.pop(kid, None)
                continue
            if n.sleeping or n.body.unconscious:
                continue                                 # (told when they are awake)
            for tid, vid in self.pending.pop(kid, []):
                try:
                    self._tell(n, tid, vid, now)
                except Exception:
                    errors.report("the Hollow: someone told of the missing", who=kid)

    def _search_pos(self, tid, m):
        """Where they go to look for her: where she was last seen (the town's edge toward it when that is far)."""
        t = self.s.town_by_id.get(tid)
        p = m.get("pos")
        if t is None:
            return p
        if p is None:
            a = (hash64(m["id"], "lastseen") % 1000) / 1000.0 * math.tau
            r = float(t.get("r", 40)) * 0.95
            x, z = t["x"] + math.cos(a) * r, t["z"] + math.sin(a) * r
            return [_r(x), _r(_ground_y(self.s, x, z) + 1.0), _r(z)]
        d = math.hypot(p[0] - t["x"], p[2] - t["z"])
        lim = float(t.get("r", 40)) + 60.0
        if d > lim:
            k = lim / d
            x, z = t["x"] + (p[0] - t["x"]) * k, t["z"] + (p[2] - t["z"]) * k
            return [_r(x), _r(_ground_y(self.s, x, z) + 1.0), _r(z)]
        return list(p)

    def minor_spot(self, tid, p):
        """Where someone under ADULT may look for her (audit C1(a)): `p` if it is clear of every hive (minor_clear), else
        the first point clear of them on the way from `p` back to the middle of her town (MINOR_STEP at a time) - the
        town's own streets and the roads out of it - or None when not even the town is (she stays home)."""
        H = self.H
        if p is not None and minor_clear(H, p):
            return list(p)
        t = self.s.town_by_id.get(tid)
        if t is None:
            return None
        if p is None:
            p = [t["x"], 0.0, t["z"]]
        d = math.hypot(p[0] - t["x"], p[2] - t["z"])
        k = int(d // MINOR_STEP) + 1
        for i in range(1, k + 1):
            f = max(0.0, 1.0 - i * MINOR_STEP / d) if d > 0 else 0.0
            x, z = t["x"] + (p[0] - t["x"]) * f, t["z"] + (p[2] - t["z"]) * f
            q = [_r(x), _r(_ground_y(self.s, x, z) + 1.0), _r(z)]
            if minor_clear(H, q):
                return q
        return None

    def _tell(self, n, tid, vid, now):
        m = self._entry(tid, vid)
        if m is None or n.id in (m.get("kin_told") or []):
            return
        m.setdefault("kin_told", []).append(n.id)
        if m.get("back") is not None:
            return
        name = m.get("first") or "her"
        old = bool(m.get("old"))
        text = ("%s was taken by the Hollow" % name) if m.get("seen") else ("%s never came home" % name)
        if old:
            text = "%s never came home, all those days ago" % name
        n.mind.remember(now, "missing", text, who=vid, where=m.get("pos"), valence=-0.85, importance=0.9,
                        tags=["missing", "hollow"], about=vid)
        k = 0.5 if old else 1.0
        n.mind.feel("fear", 0.35 * k, vid, "%s is missing" % name, None, now)
        n.mind.feel("anxiety", 0.5 * k, vid, "where is %s?" % name, None, now)
        n.mind.feel("grief", 0.45 * k + (0.2 if m.get("seen") else 0.0), vid, "%s is gone" % name, None, now)
        n.mind.feel("sadness", 0.3 * k, vid, "%s is gone" % name, None, now)
        hw = self._hw(n)
        kin = hw.setdefault("kin", {})
        kin[vid] = {"t": _r(now), "name": name}
        searched = old and now - float(m.get("t", now)) > 2 * GAME_DAY       # (days ago: the searching was done long since)
        spot = self._search_pos(tid, m)
        if not _adult(n):
            spot = self.minor_spot(tid, spot)        # (audit C1(a): in town and on the roads, clear of every hive)
        if n.age >= 12 and not searched and spot is not None:
            n.mind.intents.add("hollow_search", 0.5 if old else 0.95, now, target=vid,
                               data={"pos": spot, "name": name, "tid": tid}, ttl=GAME_DAY * 3)
            if not old and not m.get("seen"):
                self._say(n, self.line("kin_missing", n, name=name))
        n.mind.think(now, "%s... where are you?" % name)

    def on_back(self, nid, hive, why):
        tid, m = self._find(nid)
        now = self._now()
        sm = self.s.npcs.index.get(nid) or {}
        if m is None:
            tid = sm.get("town")
            if not tid or tid not in self.s.town_by_id:
                return
            m = self._add_missing(tid, nid, sm.get("name") or nid, sm.get("first") or "her", None, hive, "unknown")
            m["noticed"] = True
        m["back"] = _r(now)
        m["why"] = why
        if hive is not None:
            m["hive"] = hive.get("id")
            m["from"] = [hive.get("x"), hive.get("z")]
        self._alert(self._t(tid), 0.05)

    def _homecoming(self, tid, rec, m, now):
        mgr = self.s.npcs
        vid = m["id"]
        sm = mgr.index.get(vid)
        if sm is None or not sm.get("alive"):
            m["home"] = _r(now)
            return
        if sm.get("ax") or sm.get("taken"):
            return                                       # (taken again on the way)
        t = self.s.town_by_id.get(tid)
        if t is None:
            m["home"] = _r(now)
            return
        n = mgr.active.get(vid)
        if n is not None:
            if math.hypot(n.pos[0] - t["x"], n.pos[2] - t["z"]) > float(t.get("r", 40)) * 1.1:
                return
            if _in_hold(n.d):
                return
        else:
            fr = m.get("from") or [t["x"], t["z"]]
            try:
                far = math.hypot(float(fr[0]) - t["x"], float(fr[1]) - t["z"])
            except (TypeError, ValueError, IndexError):
                far = 300.0
            if now < float(m["back"]) + far / 1.2 + GAME_HOUR:
                return                                   # (still walking home, out of the world)
        self._reunion(tid, rec, m, n, now)

    def _reunion(self, tid, rec, m, n, now):
        """She is home: her family's joy, the town's fear made certain - it knows now where they keep them."""
        mgr = self.s.npcs
        vid = m["id"]
        m["home"] = _r(now)
        name = m.get("first") or "her"
        spoke = False
        kin = [mgr.active[k] for k in (m.get("kin") or self._kin_of(vid)) if k in mgr.active]
        kin.sort(key=lambda o: (o.age < 14, math.dist(o.pos, n.pos) if n is not None else 0.0))   # (a grown-up speaks first)
        for o in kin:
            k = o.id
            if not o.alive or o.sleeping or o.body.unconscious or _held(o.d):
                continue
            near = n is not None and math.dist(o.pos, n.pos) < 60.0
            o.mind.feel("joy", 0.8 if near else 0.5, vid, "%s came home" % name, None, now)
            o.mind.feel("hope", 0.4, vid, "%s is alive" % name, None, now)
            o.mind.remember(now, "missing", "%s came home from the Hollow" % name, who=vid, valence=0.85, importance=0.9,
                            tags=["missing", "hollow", "home"], about=vid)
            hw = o.d.get("hw") or {}
            (hw.get("kin") or {}).pop(vid, None)
            for it in list(o.mind.intents.of("hollow_search")):
                if it.get("target") == vid:
                    o.mind.intents.drop(it)
            if near and not spoke:
                self._say(o, self.line("kin_reunion", o, name=name))
                spoke = True
                if n is not None:
                    o.look = ("ent", vid)
        if n is not None:
            n.mind.feel("joy", 0.6, None, "I'm home", None, now)
            n.mind.remember(now, "missing", "I came home from the Hollow", valence=0.7, importance=0.9, tags=["hollow", "home"])
        hid = m.get("hive")
        hive = self.H.hives.get(hid) if hid else None
        self._evidence(rec, 3.0, at_least="known")
        self._alert(rec, 0.25)
        if hive is not None:
            rec.setdefault("hives", {})[hid] = {"t": _r(now), "how": "came home", "by": vid, "x": hive.get("x"), "z": hive.get("z")}
            self._guild_learns(tid, hive, vid, now)
        self._post(tid, "home:" + vid, "%s came home to %s from the dark - from the Hollow." % (m.get("name") or "A woman", self._tname(tid)),
                   GAME_DAY * 30)

    def _guild_learns(self, tid, hive, by, now):
        """The town's explorers' guild hears where the hive is (a known place: routes and outings may keep clear of it)."""
        X = getattr(self.s, "explorers", None)
        g = (getattr(X, "guilds", None) or {}).get(tid) if X is not None else None
        if not isinstance(g, dict):
            return
        known = g.setdefault("known", {})
        key = "hive:" + hive["id"]
        if key not in known:
            known[key] = {"kind": "hive", "name": hive.get("name"), "x": hive.get("x"), "z": hive.get("z"), "y": hive.get("y"),
                          "t": _r(now), "by": by, "how": "told", "id": hive["id"], "res": None}

    # ================================================================== a taking in the world, and who saw it
    def _witness_taking(self, n, by, how, tid, m):
        mgr = self.s.npcs
        w = self.s.world
        now = self._now()
        try:
            tl = P.light_at(w, n.pos, self.s.clock.daylight(), mgr.light_cache)
        except Exception:
            tl = 0.5
        rng = min(28.0, 8.0 + 32.0 * max(tl, 0.15))
        chest = (n.pos[0], n.pos[1] + 1.2, n.pos[2])
        seen = 0
        for o in list(mgr.active.values()):
            if o is n or o.id == by or not o.alive or o.sleeping or o.body.unconscious or is_hollow(o) or _held(o.d):
                continue
            if abs(o.pos[0] - n.pos[0]) > rng or abs(o.pos[2] - n.pos[2]) > rng or math.dist(o.pos, n.pos) > rng:
                continue
            eye = (o.pos[0], o.pos[1] + 1.62, o.pos[2])
            if P.raycast_visibility(w, eye, chest) < 0.2:
                continue
            seen += 1
            try:
                self._saw_taking(o, n, by, how, tid, now)
            except Exception:
                errors.report("the Hollow: someone who saw a taking", who=o.id)
        if seen:
            self._seen_taken(tid, m, now, seen)

    def _saw_taking(self, o, n, by, how, tid, now):
        mgr = self.s.npcs
        name = n.d.get("first") or "her"
        pos = [_r(v) for v in n.pos]
        courage = o.stats.get("courage", 0.5)
        o.mind.feel("fear", 0.5 * (1.3 - courage), by, "they took %s" % name, pos, now)
        if courage > 0.55:
            o.mind.feel("anger", 0.35, by, "they took %s" % name, pos, now)
        if by:
            r = o.mind.rel_of(by)
            r["fear"] = round(max(float(r.get("fear", 0.0)), 0.25 if _guard(o) else 0.6), 3)    # (as in _saw_alien)
            o.mind.adjust(by, like=-0.7, trust=-0.7)
        try:
            from ..ai import society as SOCIETY
            if by:
                SOCIETY.witnessed(mgr, o, "kidnapping", by, n.id, pos, now)
        except Exception:
            errors.report("the Hollow: a kidnapping witnessed", who=o.id)
        hw = self._hw(o)
        if now - float(hw.get("cry_t", -1e9)) >= CRY_EVERY:
            hw["cry_t"] = _r(now)
            self._say(o, self.line("w_abduction", o, name=name), "shout")
        if by and by in mgr.active:
            hw["fear"] = {"id": by, "t": _r(now), "pos": pos, "what": "alien"}
            if _guard(o) and o.body.health() > 0.45:
                self._go_fight(o, by)
            else:
                self._interrupt(o)
        if o.id in (self._kin_of(n.id) or ()):
            self._tell(o, tid, n.id, now)                # (her own family saw it: no waiting for the night)

    def _seen_taken(self, tid, m, now, k):
        """A taking someone saw: the town knows at once that she is gone - and who took her."""
        rec = self._t(tid)
        first_time = not m.get("seen")
        m["seen"] = True
        if first_time:
            self._alert(rec, 0.25)
            self._evidence(rec, 2.0, at_least="known" if k >= 2 else "rumour")
        elif k >= 2:
            self._evidence(rec, 0.5, at_least="known")
        if not m.get("noticed"):
            m["noticed"] = True
            m["kin"] = self._kin_of(m["id"])
            for kk in m["kin"]:
                if kk not in m["kin_told"]:
                    self.pending.setdefault(kk, []).append([tid, m["id"]])
        how = m.get("how")
        text = ("%s was lifted into the sky over %s!" if how == "ufo" else "%s was taken from %s by the Hollow!") % \
            (m.get("name") or "A woman", self._tname(tid))
        self._post(tid, "taken:" + m["id"], text, GAME_DAY * 30)

    # ================================================================== what one person sees
    def perceived(self, n, pc, now):
        d = n.d
        if not n.alive or n.sleeping or n.body.unconscious or d.get("species") or _held(d) or pc.get("id") == n.id:
            return
        if pc.get("hollow"):
            self._saw_alien(n, pc, now)
        elif pc.get("mask") is not None:
            self._saw_mask(n, pc, now)
        elif pc.get("held"):
            self._saw_held(n, pc, now)
        elif pc.get("taken"):
            self._saw_taken(n, pc, now)

    # ------------------------------------------------------------------ the true form
    def _saw_alien(self, n, pc, now):
        mgr = self.s.npcs
        aid = pc["id"]
        cl = float(pc.get("cloak") or 0.0)
        if cl > 0.0 and random.random() < cl * 0.75:
            return                                       # (a shimmer in the dark, not made out this time)
        hw = self._hw(n)
        apos = [_r(v) for v in pc.get("pos") or n.pos]
        courage = n.stats.get("courage", 0.5)
        guard = _guard(n)
        k = 0.45 if guard else 1.0
        n.mind.approach("fear", (0.85 - 0.3 * cl) * (1.25 - courage * 0.6) * k, 0.25, aid, "one of the Hollow", apos, now)
        hw["fear"] = {"id": aid, "t": _r(now), "pos": apos, "what": "alien"}
        seen = hw.setdefault("seen", {})
        last = float(seen.get(aid, -1e9))
        if now - last < SEEN_EVERY:
            if guard:
                self._go_fight(n, aid)
            return
        seen[aid] = _r(now)
        if len(seen) > 12:
            for kk in sorted(seen, key=lambda kk: seen[kk])[:6]:
                seen.pop(kk, None)
        # (a guard's fear of it stays a soldier's: above 0.4 every look at it would feed the fright - mind.appraise_sight)
        r = n.mind.rel_of(aid)
        r["fear"] = round(max(float(r.get("fear", 0.0)), 0.25 if guard else 0.6), 3)
        if last < 0:
            n.mind.adjust(aid, like=-0.7, trust=-0.6)
            n.mind.feel("surprise", 0.5, aid, "it has no face", apos, now)
        su = (hw.get("susp") or {}).get(aid)
        shed = su is not None                            # (the stranger it was - the face gone)
        if not (hw.get("rem") or {}).get(aid):
            hw.setdefault("rem", {})[aid] = _r(now)
            what = "the stranger I knew - his face came away, and it was one of the Hollow underneath" if shed else \
                "one of the Hollow: black, shining, no face at all"
            n.mind.remember(now, "hollow", "I saw %s" % what, who=aid, where=apos, valence=-0.85, importance=0.9,
                            tags=["hollow", "danger"])
        tid = self._town_of(n)
        if now - float(hw.get("cry_t", -1e9)) >= CRY_EVERY and n.age >= 5:
            hw["cry_t"] = _r(now)
            key = "guard_alien" if guard else ("w_mask_shed" if shed else "w_alien_terror")
            self._cry(n, aid, apos, now, self.line(key, n))
        if tid:
            self._alien_seen(tid, aid, n.id, guard, apos, now, shed)
        if guard or (n.profession == "hunter" and courage > 0.6 and mgr.armed(n)):
            self._go_fight(n, aid)
        else:
            self._interrupt(n)

    def _go_fight(self, n, aid):
        """A guard (or a soldier, a hunter with a weapon, a woman's own family) goes for it: a revealed alien is a hostile
        like a beast.  Never anyone under ADULT: a fight with one of them can lead into its hive (audit C1(a))."""
        mgr = self.s.npcs
        br = mgr.brains.get(n.id)
        if br is None or n.body.health() < 0.4 or aid not in mgr.active or not _adult(n):
            return
        cur = br.current
        if cur is not None and cur.name == "fight" and getattr(cur, "target", cur.kw.get("target")) == aid:
            return
        if n.mind.emotions.get("fear", 0.0) > n.stats.get("courage", 0.5) + (0.5 if _guard(n) else 0.3):
            return                                       # (lost heart: shelters with the rest)
        br.switch(A.Fight(target=aid), mgr)

    def _cry(self, n, aid, apos, now, text):
        """A cry of terror: heard and believed by everyone near - where it is, a fright, a reason to act now."""
        mgr = self.s.npcs
        self._say(n, text, "alarm")
        for o in list(mgr.active.values()):
            if o is n or not o.alive or o.sleeping or o.body.unconscious or is_hollow(o) or _held(o.d):
                continue
            if abs(o.pos[0] - n.pos[0]) > CRY_R or abs(o.pos[2] - n.pos[2]) > CRY_R or math.dist(o.pos, n.pos) > CRY_R:
                continue
            hw = self._hw(o)
            f = hw.get("fear")
            if f and f.get("id") == aid and now - float(f.get("t", 0.0)) < 10.0:
                continue
            hw["fear"] = {"id": aid, "t": _r(now), "pos": list(apos), "what": "alien", "heard": n.id}
            lkp = o.d.setdefault("lkp", {})
            e = lkp.get(aid)
            if e is None or not e[2] or now - e[1] > 1.0:
                lkp[aid] = (list(apos), now, False)
            # (a guard hears a cry as a call to arms, not as a fright)
            o.mind.feel("fear", 0.25 * (1.2 - o.stats.get("courage", 0.5)) * (0.25 if _guard(o) else 1.0), aid,
                        "%s cried out: one of the Hollow" % n.d.get("first", "someone"), apos, now)
            self._interrupt(o)

    def _alien_seen(self, tid, aid, by, guard, apos, now, shed=False):
        rec = self._t(tid)
        s = rec["seen"].get(aid)
        new = s is None or now - float(s.get("t", 0.0)) > GAME_HOUR * 2
        if s is None or new:
            s = rec["seen"][aid] = {"by": [], "guard": False, "t": _r(now)}
        s["t"] = _r(now)
        fresh_witness = by not in s["by"]
        if fresh_witness:
            s["by"].append(by)
            del s["by"][:-8]
        if new:
            self._alert(rec, 0.15)
            self._evidence(rec, 1.0, at_least="rumour")
            self._sight(rec, "alien", apos, now)
        if guard and not s.get("guard"):
            s["guard"] = True
            self._alert(rec, 0.1)
        if shed and not s.get("shed"):
            s["shed"] = True
            self._alert(rec, 0.2)
            self._evidence(rec, 2.0, at_least="known")
        if s["guard"] or len(s["by"]) >= 3:
            self._evidence(rec, 0.0, at_least="known")
        if fresh_witness and len(s["by"]) in (1, 3):
            if shed:
                self._post(tid, "shed", "A stranger in %s shed his face - one of the Hollow, wearing a man." % self._tname(tid), GAME_DAY)
            elif rec.get("level") == "known":
                self._post(tid, "alien", "One of the Hollow was seen in %s." % self._tname(tid), GAME_DAY)
            else:
                self._post(tid, "alien", "Something black and faceless was seen in %s." % self._tname(tid), GAME_DAY)

    # ------------------------------------------------------------------ a Mask
    def _saw_mask(self, n, pc, now):
        mgr = self.s.npcs
        aid = pc["id"]
        tell = clamp(float(pc.get("mask") or 0.0))
        hw = self._hw(n)
        su = hw.setdefault("susp", {})
        e = su.get(aid)
        if e is None:
            if len(su) > 10:
                for kk in sorted(su, key=lambda kk: su[kk][1])[:5]:
                    su.pop(kk, None)
            e = su[aid] = [0.0, _r(now), 0.0, 0]
        gap = max(0.0, now - float(e[1]))
        if gap > 5.0:
            e[0] = float(e[0]) * 0.5 ** (gap / (2.0 * GAME_DAY))      # (forgotten slowly between sightings)
        dt = min(1.0, gap)
        e[1] = _r(now)
        e[2] = _r(float(e[2]) + dt)
        light = 1.0
        try:
            light = float((n.debug or {}).get("light", 1.0))
        except (TypeError, ValueError, AttributeError):
            pass
        dark = clamp(1.0 - light)
        o = mgr.active.get(aid)
        cue = 0.0
        if o is not None:
            task = (((o.d.get("hollow") or {}).get("task")) or {}).get("k")
            br_o = mgr.brains.get(aid)
            cur = br_o.current.name if br_o is not None and br_o.current is not None else ""
            if task in LURE_TASKS or "lure" in cur or "stalk" in cur:
                cue = 0.004                              # (always there when a woman walks home alone)
        lured = pc.get("luring")                         # (alien_mind.percept: whom it is walking off with)
        if lured and lured != n.id:
            # leading a woman off out of the lights: plainer than anything it says - plainer still when she is one of
            # their own; a cue among the others, bounded, never proof by itself
            r = n.mind.rel.get(lured) or {}
            close = bool(r.get("kin")) or float(r.get("like", 0.0) or 0.0) > 0.4
            cue = min(LURE_CUE_MAX, cue + (0.006 if close else 0.003))
        per = float(n.stats.get("perception", 0.5))
        tg = n.tags
        wary = clamp(tg.get("cautious", 0.0) * 0.5 + tg.get("anxious", 0.0) * 0.4 + tg.get("intellectual", 0.0) * 0.3 +
                     tg.get("curious", 0.0) * 0.2)
        tid = self._town_of(n)
        alert = self.alert(tid) if tid else 0.0
        k_time = min(1.0, float(e[2]) / GAME_DAY)        # (never eats, never sleeps: the longer one knows him, the plainer)
        rate = (0.0006 + 0.012 * tell * (0.35 + 1.3 * dark) + cue) * (0.4 + per) * (0.7 + wary) * (1.0 + 1.5 * alert) * \
            (1.0 + 0.6 * k_time)
        s = clamp(float(e[0]) + rate * dt)
        e[0] = round(s, 4)
        flags = int(e[3])
        name = pc.get("name") or "that stranger"
        if s >= AVOID_S and not flags & 1:
            flags |= 1
            n.mind.approach("anxiety", 0.35, 0.5, aid, "something is wrong with %s" % name, None, now)
            n.mind.think(now, "Something is wrong with %s. I can't say what." % name)
        if s >= WARN_S and not flags & 2:
            flags |= 2
            n.mind.remember(now, "suspicion", "There is something wrong with %s - the eyes, the stillness" % name, who=aid,
                            where=[_r(v) for v in pc.get("pos") or n.pos], valence=-0.55, importance=0.6, tags=["hollow", "suspicion"])
            n.mind.adjust(aid, trust=-0.3, like=-0.15)
            self._warn(n, aid, name, now)
        if s >= REPORT_S and not flags & 4:
            flags |= 4
            self._report_mask(n, aid, name, pc, now, tid, s)
        e[3] = flags
        # a guard grappling with it tears at its face
        if _guard(n) and o is not None and math.dist(o.pos, n.pos) < 2.4:
            br = mgr.brains.get(n.id)
            cur = br.current if br is not None else None
            if cur is not None and cur.name == "fight" and cur.kw.get("target") == aid:
                self._tear(o, n.id, TEAR_K, now)

    def _warn(self, n, aid, name, now):
        """Past a doubt: they tell whoever is beside them (a woman is warned off him)."""
        mgr = self.s.npcs
        best = None
        for o in mgr.active.values():
            if o is n or o.id == aid or not o.alive or o.sleeping or is_hollow(o) or _held(o.d) or o.age < 10:
                continue
            dd = math.dist(o.pos, n.pos)
            if dd < 6.0 and (best is None or dd < best[0]):
                best = (dd, o)
        if best is None:
            return
        o = best[1]
        woman = o.sex == "f" and o.age >= 14
        self._say(n, self.line("w_warn" if woman and random.random() < 0.6 else "w_suspicion", n))
        hw = self._hw(o)
        su = hw.setdefault("susp", {})
        e = su.get(aid)
        if e is None:
            e = su[aid] = [0.0, _r(now), 0.0, 0]
        e[0] = round(clamp(float(e[0]) + 0.12 + 0.1 * max(0.0, o.mind.rel_of(n.id).get("trust", 0.3) - 0.3)), 4)
        if woman:
            hw["warned"] = _r(now)                        # (warned: a stranger's errand in the dark is refused more often)

    def _report_mask(self, n, aid, name, pc, now, tid, s):
        pos = [_r(v) for v in pc.get("pos") or n.pos]
        if _guard(n):
            n.mind.intents.add("pursue", 0.9, now, target=aid, data={"crime": "hollow", "pos": pos, "by": n.id}, ttl=GAME_DAY * 0.5)
        elif n.age >= 10:
            mem = n.mind.remember(now, "suspicion", "%s is not what he seems - one of the Hollow, I'd swear it" % name, who=aid,
                                  where=pos, valence=-0.6, importance=0.7, tags=["crime", "hollow"])
            n.mind.intents.add("report", min(1.3, 0.5 + 0.6 * s), now, target=aid, about=mem.get("id"),
                               data={"crime": "hollow", "pos": pos, "victim": None}, ttl=GAME_DAY)
        if tid:
            rec = self._t(tid)
            self._alert(rec, 0.04)
            self._evidence(rec, 0.4)

    def _tear(self, o, by, k, now):
        """Its grown face torn at: worn through, it sheds (alien_mind's own shedding if it has one)."""
        h = o.d.get("hollow") or {}
        if h.get("form") != "mask":
            return
        mk = h.setdefault("mask", {})
        integ = float(mk.get("integrity", 1.0) or 0.0) - k
        mk["integrity"] = round(max(0.0, integ), 3)
        if integ > 0.02:
            return
        try:
            from . import alien_mind as AM
            fn = getattr(AM, "shed", None)
            if fn is not None:
                fn(self.H, o, "torn")
                return
        except Exception:
            errors.report("the Hollow: a Mask torn", who=o.id)
            return
        h["form"] = "true"
        o.d["app_v"] = int(o.d.get("app_v", 0) or 0) + 1
        try:
            self.s.app.broadcast({"t": "fx", "kind": "hollow_shed", "id": o.id, "pos": [_r(v, 2) for v in o.pos]})
        except Exception:
            pass
        self.H.log("%s's face was torn away: one of the Hollow." % (o.name,), h.get("hive"))

    # ------------------------------------------------------------------ someone they hold
    def _saw_held(self, n, pc, now):
        mgr = self.s.npcs
        vid = pc["id"]
        kind = pc.get("held")
        by = pc.get("held_by")
        hw = self._hw(n)
        hs = hw.setdefault("held", {})
        last = float(hs.get(vid, -1e9))
        alien_by = bool(by) and by in mgr.active and is_hollow(mgr.active[by])
        if now - last < HELD_EVERY:
            if kind == "tether" and alien_by and _guard(n):
                self._go_fight(n, by)
            return
        hs[vid] = _r(now)
        if len(hs) > 10:
            for kk in sorted(hs, key=lambda kk: hs[kk])[:5]:
                hs.pop(kk, None)
        name = pc.get("name") or "a woman"
        pos = [_r(v) for v in pc.get("pos") or n.pos]
        r = n.mind.rel.get(vid) or {}
        close = bool(r.get("kin")) or r.get("like", 0.0) > 0.4 or r.get("romance", 0.0) > 0.3 or vid in (hw.get("kin") or {})
        courage = n.stats.get("courage", 0.5)
        n.mind.feel("fear", 0.3 * (1.3 - courage), by, "they have %s" % name, pos, now)
        n.mind.feel("disgust", 0.3, by, "what they do to her", pos, now)
        if close:
            n.mind.feel("anger", 0.45, by, "they have %s" % name, pos, now)
            n.mind.feel("grief", 0.3, vid, "%s, in their hands" % name, pos, now)
        what = {"tether": "led on a cord by one of the Hollow", "crown": "with one of their crowns on her head"}.get(
            kind, "held in one of the Hollow's machines")
        rem = hw.setdefault("rem", {})
        if now - float(rem.get(vid, -1e9)) > GAME_DAY:
            rem[vid] = _r(now)
            n.mind.remember(now, "hollow", "I saw %s %s" % (name, what), who=by, where=pos, valence=-0.85, importance=0.9,
                            tags=["hollow", "captive"], about=vid)
        tid = (mgr.index.get(vid) or {}).get("town")
        m = self._entry(tid, vid) if tid else None
        if kind == "tether" and alien_by:
            # being taken, right now: a kidnapping in front of them
            try:
                from ..ai import society as SOCIETY
                SOCIETY.witnessed(mgr, n, "kidnapping", by, vid, pos, now)
            except Exception:
                errors.report("the Hollow: a kidnapping seen", who=n.id)
            if now - float(hw.get("cry_t", -1e9)) >= CRY_EVERY:
                hw["cry_t"] = _r(now)
                self._say(n, self.line("w_abduction", n, name=pc.get("name") or "her"), "shout")
            hw["fear"] = {"id": by, "t": _r(now), "pos": pos, "what": "alien"}
            if _guard(n) or (close and courage > 0.6 and n.body.health() > 0.6):
                self._go_fight(n, by)
            else:
                self._interrupt(n)
            if m is not None:
                self._seen_taken(tid, m, now, 1)
        else:
            if n.age >= 10 and by:
                n.mind.intents.add("report", 0.6, now, target=by, data={"crime": "kidnapping", "pos": pos, "victim": vid},
                                   ttl=GAME_DAY)
            if (close or _guard(n)) and courage > 0.5 and _adult(n) and kind not in ("tether", "crown"):
                # (a rescue leads to the device she is held in, wherever it stands: never anyone under ADULT - audit C1(a))
                n.mind.intents.add("hollow_rescue", 0.9 if close else 0.6, now, target=vid, data={"kind": kind}, ttl=GAME_DAY)
            if tid and m is not None and not m.get("held_seen"):
                m["held_seen"] = _r(now)
                rec = self._t(tid)
                self._evidence(rec, 1.0, at_least="rumour")
                self._alert(rec, 0.1)
        if close and vid not in (hw.get("kin") or {}) and tid and m is not None:
            self._tell(n, tid, vid, now)

    # ------------------------------------------------------------------ one of theirs, loose: found
    def _saw_taken(self, n, pc, now):
        mgr = self.s.npcs
        vid = pc["id"]
        v = mgr.active.get(vid)
        if v is None or _in_hold(v.d):
            return
        hw = self._hw(n)
        fs = hw.setdefault("found", {})
        if now - float(fs.get(vid, -1e9)) < 300.0:
            return
        r = n.mind.rel.get(vid) or {}
        close = bool(r.get("kin")) or r.get("like", 0.0) > 0.4 or r.get("romance", 0.0) > 0.3 or vid in (hw.get("kin") or {})
        knows = close or r.get("familiarity", 0.0) > 0.1 or (v.town and v.town == n.town)
        if not knows:
            return
        fs[vid] = _r(now)
        name = v.d.get("first") or "her"
        n.mind.feel("joy", 0.6 if close else 0.3, vid, "%s is alive" % name, None, now)
        n.mind.feel("surprise", 0.4, vid, "%s got away from them" % name, None, now)
        n.mind.remember(now, "hollow", "I found %s - she got away from the Hollow" % name, who=vid, valence=0.6, importance=0.8,
                        tags=["hollow", "missing"], about=vid)
        if close:
            self._say(n, self.line("kin_reunion", n, name=name))
        else:
            self._say(n, "%s? Gods - where have you been? Come, I'll take you home." % name)
        hw["escort"] = {"id": vid, "t": _r(now), "close": bool(close)}
        self._interrupt(n)

    # ================================================================== the ships
    def on_ufo_seen(self, n, ship):
        if not n.alive or is_hollow(n) or _held(n.d):
            return
        now = self._now()
        hw = self._hw(n)
        pos = [_r(v) for v in ship.get("pos") or n.pos]
        courage = n.stats.get("courage", 0.5)
        tid = self._town_of(n)
        level = self.rumour_level(tid) if tid else "unknown"
        fear_k = {"unknown": 0.35, "rumour": 0.55, "known": 0.75}[level]
        n.mind.approach("fear", fear_k * (1.3 - courage), 0.3, None, "lights in the sky", pos, now)
        last = float(hw.get("ufo_t", -1e9))
        afraid = n.mind.emotions.get("fear", 0.0) > courage * 0.8
        if afraid:
            f = hw.get("fear")
            if not f or f.get("what") == "ufo" or now - float(f.get("t", 0.0)) > 20.0:
                hw["fear"] = {"id": None, "t": _r(now), "pos": pos, "what": "ufo"}
        if now - last < UFO_EVERY:
            return
        hw["ufo_t"] = _r(now)
        n.mind.feel("surprise", 0.45, None, "a great wheel of lights in the sky", pos, now)
        if n.tags.get("curious", 0.0) > 0.4 and not afraid:
            n.mind.feel("curiosity", 0.35, None, "what is that up there?", pos, now)
        if now - float(hw.get("ufo_mem", -1e9)) > GAME_DAY * 0.5:
            hw["ufo_mem"] = _r(now)
            n.mind.remember(now, "hollow", "I saw lights in the sky - a great black wheel ringed with green, humming", where=pos,
                            valence=-0.5, importance=0.7, tags=["hollow", "ufo"])
        if now - float(hw.get("cry_t", -1e9)) >= CRY_EVERY and n.age >= 5 and random.random() < 0.5:
            hw["cry_t"] = _r(now)
            self._say(n, self.line("w_ufo", n), "shout")
        if afraid:
            self._interrupt(n)
        if tid:
            rec = self._t(tid)
            sid = ship.get("id")
            if now - float(rec.get("ufo_seen", {}).get(sid, -1e9)) > GAME_HOUR * 2:
                rec.setdefault("ufo_seen", {})[sid] = _r(now)
                self._sight(rec, "ufo", pos, now)
                self._alert(rec, 0.05)
                self._evidence(rec, 0.6)
                self._post(tid, "lights", "Lights in the sky over %s." % self._tname(tid), GAME_DAY * 0.5)

    def on_beam_seen(self, n, ship, victim):
        if not n.alive or is_hollow(n) or _held(n.d) or n.id == victim:
            return
        mgr = self.s.npcs
        now = self._now()
        hw = self._hw(n)
        bs = hw.setdefault("beam", {})
        pos = [_r(v) for v in ship.get("pos") or n.pos]
        hw["fear"] = {"id": None, "t": _r(now), "pos": pos, "what": "ufo"}
        if now - float(bs.get(victim, -1e9)) < 60.0:
            return
        bs[victim] = _r(now)
        if len(bs) > 6:
            for kk in sorted(bs, key=lambda kk: bs[kk])[:3]:
                bs.pop(kk, None)
        sm = mgr.index.get(victim) or {}
        name = sm.get("first") or "her"
        courage = n.stats.get("courage", 0.5)
        n.mind.feel("fear", 0.6 * (1.3 - courage), None, "the light took %s" % name, pos, now)
        n.mind.feel("surprise", 0.6, None, "she went up into the sky", pos, now)
        if courage > 0.6:
            n.mind.feel("anger", 0.3, None, "they took %s" % name, pos, now)
        n.mind.remember(now, "witness", "I saw %s lifted into the sky in a beam of light, into a ship" % name, where=pos,
                        valence=-0.9, importance=0.95, tags=["crime", "kidnapping", "hollow"], about=victim)
        if n.age >= 10:
            n.mind.intents.add("report", 0.75, now, target=None, about=victim,
                               data={"crime": "kidnapping", "pos": pos, "victim": victim}, ttl=GAME_DAY)
        if now - float(hw.get("cry_t", -1e9)) >= 8.0:
            hw["cry_t"] = _r(now)
            self._say(n, self.line("w_beam", n, name=name), "shout")
        self._interrupt(n)
        tid = sm.get("town")
        if tid and tid in self.s.town_by_id:
            rec = self._t(tid)
            cnt = rec.setdefault("beams", {})
            cnt[victim] = int(cnt.get(victim, 0)) + 1
            if len(cnt) > 12:
                for kk in list(cnt)[:6]:
                    cnt.pop(kk, None)
            m = self._entry(tid, victim)
            if m is None:
                m = self._add_missing(tid, victim, sm.get("name") or victim, name, pos, None, "ufo")
            self._seen_taken(tid, m, now, cnt[victim])
            if n.id in (m.get("kin") or self._kin_of(victim)):
                self._tell(n, tid, victim, now)

    # ================================================================== what they do about it
    def candidates(self, br, ctx, n, out, add, sch):
        d = n.d
        if not n.alive or d.get("taken") or d.get("species") or n.age < 3:
            return
        now = ctx.now()
        hw = d.get("hw")
        if hw:
            if hw.get("fear") and self._c_fear(ctx, n, add, hw, now):
                return                                   # (terror first: nothing else this time)
            if hw.get("susp"):
                self._c_mask(ctx, n, add, hw, now)
            if hw.get("escort"):
                self._c_escort(ctx, n, add, hw, now)
            if hw.get("kin"):
                self._c_grief(ctx, n, add, hw, now, sch)
        its = n.mind.intents.items
        if its:
            for it in list(its):                        # (a copy: a candidate may drop its intent - _c_rescue)
                k = it.get("kind")
                if k == "hollow_search":
                    self._c_search(ctx, n, add, it, sch)
                elif k == "hollow_rescue":
                    self._c_rescue(ctx, n, add, it, hw)
        rec = self.towns.get(n.town) if n.town else None
        if rec is not None:
            if rec.get("curfew") and (n.sex == "f" or n.age < 16):
                self._c_curfew(ctx, n, add)
            if rec.get("alert", 0.0) > WATCH_A and _guard(n):
                self._c_watch(ctx, n, add, rec, sch)

    def _c_fear(self, ctx, n, add, hw, now):
        f = hw.get("fear") or {}
        age = now - float(f.get("t", -1e9))
        if age > FEAR_T or age < -5.0:
            hw.pop("fear", None)
            return False
        aid = f.get("id") if f.get("what") == "alien" else None
        fear = n.mind.emotions.get("fear", 0.0)
        if aid and _guard(n) and n.body.health() > 0.45:
            if ctx.known_pos(n, aid, 12.0) is not None and ctx.entity_alive(aid):
                add(1.85, A.Fight, "One of the Hollow - stand and fight!", target=aid)
                return True
            if f.get("pos") and age < 40.0:
                add(1.45, A.Investigate, "Where did that thing go?", pos=list(f["pos"]))
            return False
        k = 1.0 - age / FEAR_T
        if ctx.indoors(n):
            add((1.45 + fear) * (0.45 + 0.55 * k), A.Shelter, "That thing is out there - I'm staying in", threat=aid, stay=True)
        else:
            what = "One of the Hollow" if aid else "Lights in the sky"
            add((1.6 + fear) * (0.45 + 0.55 * k), A.Shelter, "%s - I have to get inside" % what, threat=aid)
            if aid and age < 25.0 and ctx.known_pos(n, aid, 20.0) is not None:
                add(0.95 + fear * 0.5, A.Flee, "Run - it's one of them!", threat=aid)
        return False

    def _c_mask(self, ctx, n, add, hw, now):
        if _guard(n):
            return                                       # (a guard watches it: the pursue intent does the rest)
        for aid, e in hw["susp"].items():
            if float(e[0]) < AVOID_S:
                continue
            o = ctx.npc(aid)
            if o is None or not o.alive or not masked(o):
                continue
            if math.dist(o.pos, n.pos) < 7.0:
                add(0.85 + float(e[0]) * 0.6, HollowAvoid, "I don't like the look of %s" % o.d.get("first", "him"), threat=aid)
                return

    def _c_escort(self, ctx, n, add, hw, now):
        es = hw.get("escort") or {}
        v = ctx.npc(es.get("id"))
        if v is None or not v.alive or now - float(es.get("t", 0.0)) > 300.0 or not (v.d.get("taken") or {}) or \
                _in_hold(v.d) or math.dist(v.pos, n.pos) > 30.0:
            hw.pop("escort", None)
            return
        add(1.25 if es.get("close") else 0.75, A.Follow, "I'm taking %s home" % v.d.get("first", "her"), target=v.id, dist=2.4,
            until=120.0)

    def _c_grief(self, ctx, n, add, hw, now, sch):
        kin = hw.get("kin") or {}
        for vid, k in list(kin.items()):
            if now - float(k.get("t", 0.0)) > 5 * GAME_DAY:
                kin.pop(vid, None)
        if not kin:
            hw.pop("kin", None)
            return
        em = n.mind.emotions
        grief = em.get("grief", 0.0) + em.get("sadness", 0.0) * 0.5
        if grief < 0.15 or now - getattr(n, "last_emote_t", -1e9) < 75.0:
            return
        vid, k = next(iter(kin.items()))
        name = k.get("name") or "her"
        kind = "cry" if grief < 0.5 or random.random() < 0.6 else "despair"
        add(0.3 + grief * 0.7, A.Emote, "%s..." % name, kind=kind, line=self.line("kin_grief", n, name=name))

    def _c_search(self, ctx, n, add, it, sch):
        w = float(it.get("w", 0.0))
        h = sch.get("h", 12.0)
        if w < 0.12 or sch.get("night") or not (6.5 <= h < 20.5) or n.age < 12:
            return
        data = it.get("data") or {}
        if not data.get("pos"):
            return
        if not _adult(n) and not minor_clear(self.H, data["pos"]):
            spot = self.minor_spot(data.get("tid") or n.town, data["pos"])    # (an older intent, a hive grown since)
            if spot is None:
                return
            data["pos"] = spot
        add(0.55 + 0.7 * w, HollowSearch, "I have to find %s" % (data.get("name") or "her"), intent=it)

    def _c_rescue(self, ctx, n, add, it, hw):
        if not _adult(n):
            n.mind.intents.drop(it)                     # (an older save's, or one of 17 who has the intent: never - C1(a))
            return
        v = ctx.npc(it.get("target"))
        if v is None or not v.alive or not v.d.get("ahold"):
            return
        f = (hw or {}).get("fear") or {}
        if f and ctx.now() - float(f.get("t", -1e9)) < 15.0:
            return                                       # (not with one of them in sight)
        add(0.9 + float(it.get("w", 0.5)) * 0.6, HollowFree, "I have to get %s out of that thing" % v.d.get("first", "her"),
            target=v.id, intent=it)

    def _c_curfew(self, ctx, n, add):
        reg = ctx.s.townreg
        home = reg.by_key.get((n.d.get("home") or {}).get("key") or "") if (n.d.get("home") or {}).get("key") else None
        if home is None:
            return
        e = reg.building_at(n.pos[0], n.pos[2])
        if e is not None and e.get("key") == home.get("key"):
            return                                       # (home already)
        try:
            spot = ctx._inner_spot(home)
        except Exception:
            spot = None
        spot = spot or home.get("door")
        if not spot:
            return
        add(1.35 if n.sex == "f" else 1.25, HollowCurfew, "Curfew - I have to get home", pos=list(spot), label="hurrying home before the curfew")

    def _c_watch(self, ctx, n, add, rec, sch):
        try:
            h = ctx.s.clock.hour
        except Exception:
            return
        if not (h >= 20 or h < 6):
            return
        toward = None
        for k in (rec.get("hives") or {}).values():
            if k.get("x") is not None:
                toward = [k["x"], k["z"]]
                break
        add(0.9 + float(rec.get("alert", 0.0)) * 0.6, HollowWatch, "Somebody has to watch the dark", toward=toward)

    # ================================================================== persistence
    def to_json(self):
        return {"towns": self.towns}

    def from_json(self, d):
        d = d if isinstance(d, dict) else {}
        towns = {}
        for tid, rec in (d.get("towns") or {}).items():
            if not isinstance(rec, dict):
                continue
            base = self._blank()
            base.update(rec)
            for k in ("missing", "sightings"):
                if not isinstance(base.get(k), list):
                    base[k] = []
            for k in ("news", "hives", "seen", "beams"):
                if not isinstance(base.get(k), dict):
                    base[k] = {}
            if base.get("level") not in LEVELS:
                base["level"] = "unknown"
            base["alert"] = clamp(float(base.get("alert", 0.0) or 0.0))
            towns[tid] = base
        self.towns = towns
        self.pending = {}
        for tid, rec in towns.items():
            for m in rec["missing"]:
                if not isinstance(m, dict) or not m.get("id"):
                    continue
                m.setdefault("kin_told", [])
                if m.get("noticed") and not m.get("home") and m.get("back") is None:
                    for k in m.get("kin") or ():
                        if k not in m["kin_told"]:
                            self.pending.setdefault(k, []).append([tid, m["id"]])
            rec["missing"] = [m for m in rec["missing"] if isinstance(m, dict) and m.get("id")]


# ====================================================================== the actions (names "hollow_*", existing groups)
@A.register
class HollowCurfew(A.GoTo):
    """Home before the curfew: women and children off the streets after dark while the town is afraid."""
    name = "hollow_curfew"
    label = "hurrying home before the curfew"
    group = "safety"


@A.register
class HollowAvoid(A.Action):
    """A stranger something is wrong with: away from him, without a scene."""
    name = "hollow_avoid"
    label = "keeping clear of someone"
    group = "safety"

    def start(self, npc, ctx):
        tp = ctx.known_pos(npc, self.kw.get("threat"), 20.0)
        if tp is None:
            return False
        c = A.feet_cell(npc)
        dx, dz = npc.pos[0] - tp[0], npc.pos[2] - tp[2]
        d = math.hypot(dx, dz) or 1.0
        goal = nav.nearest_standable(ctx.world, int(c[0] + dx / d * 12), c[1], int(c[2] + dz / d * 12), 4)
        return bool(goal) and self.go(npc, ctx, goal, near=1.5, max_nodes=2000)

    def step(self, npc, ctx, dt):
        self.t += dt
        r = self.move(npc, ctx, dt)
        npc.anim = "walk" if self.mover is not None else "idle"
        if r in ("arrived", "stuck") or self.t > 30.0:
            return "done"
        return "run"


@A.register
class HollowSearch(ROUTE.LegWalk, A.Action):
    """Out looking for someone who never came home: about where she was last seen, calling her name.  (Through a v2
    hive's decks leg by leg, as a rescuer walks - and never anywhere inside a hive for a searcher under eighteen: audit
    C1(b), route.minor_refused.)"""
    name = "hollow_search"
    label = "searching for someone missing"
    group = "safety"

    def start(self, npc, ctx):
        self.it = self.kw.get("intent") or {}
        data = self.it.get("data") or {}
        self.who = data.get("name") or "her"
        self.center = data.get("pos")
        if not self.center:
            return False
        H = getattr(ctx.s, "hollow", None)
        if not _adult(npc) and H is not None and not minor_clear(H, self.center):
            return False                                # (audit C1(a): a search under ADULT only clear of every hive)
        self.dur = random.uniform(70.0, 130.0)
        self.next_call = random.uniform(1.0, 4.0)
        return self._next(npc, ctx)

    def _next(self, npc, ctx):
        c = self.center
        H = getattr(ctx.s, "hollow", None)
        young = not _adult(npc)
        for _ in range(4):
            a = random.uniform(0.0, math.tau)
            r = random.uniform(2.0, 14.0)
            goal = nav.nearest_standable(ctx.world, int(c[0] + math.cos(a) * r), int(c[1]), int(c[2] + math.sin(a) * r), 4)
            if goal and young and H is not None and not minor_clear(H, goal):
                continue                                # (audit C1(a): under ADULT, never toward a hive's extent)
            if goal and self.go_route(npc, ctx, goal, near=1.5, who={"key": False, "slack_ok": True, "capsule": False},
                                      fallback_nodes=5000):
                return True
        return False

    def step(self, npc, ctx, dt):
        self.t += dt
        self.next_call -= dt
        if self.next_call <= 0.0:
            self.next_call = random.uniform(6.0, 12.0)
            W = getattr(getattr(ctx.s, "hollow", None), "watch", None)
            line = W.line("kin_search_call", npc, name=self.who) if W is not None else "%s! Answer me!" % self.who
            ctx.shout(npc, line, "shout")
        r = self.move(npc, ctx, dt)
        npc.anim = "walk" if self.mover is not None else "look_around"
        if r in ("arrived", "stuck", "door", "capsule"):
            if self.t > self.dur or not self._next(npc, ctx):
                self._done(npc)
                return "done"
        if self.t > self.dur + 40.0:
            self._done(npc)
            return "done"
        return "run"

    def _done(self, npc):
        it = self.it
        if it:
            it["w"] = round(max(0.0, float(it.get("w", 0.0)) - 0.15), 3)


@A.register
class HollowWatch(A.Action):
    """A guard on the town's edge at night while the town is afraid, looking out into the dark (toward the hive if the
    town knows where it is)."""
    name = "hollow_watch"
    label = "keeping watch on the dark"
    group = "work"

    def start(self, npc, ctx):
        t = ctx.s.town_by_id.get(npc.town)
        if t is None:
            return False
        tw = self.kw.get("toward")
        a = (math.atan2(tw[1] - t["z"], tw[0] - t["x"]) + random.uniform(-0.6, 0.6)) if tw else random.uniform(0.0, math.tau)
        r = float(t.get("r", 40)) * random.uniform(0.85, 1.05)
        x, z = t["x"] + math.cos(a) * r, t["z"] + math.sin(a) * r
        y = _ground_y(ctx.s, x, z) + 1.0
        goal = nav.nearest_standable(ctx.world, int(math.floor(x)), int(y), int(math.floor(z)), 5)
        self.out = a
        self.dur = random.uniform(30.0, 60.0)
        return bool(goal) and self.go(npc, ctx, goal, near=1.5, max_nodes=6000)

    def step(self, npc, ctx, dt):
        if self.phase == "go":
            r = self.move(npc, ctx, dt)
            npc.anim = "walk" if self.mover is not None else "idle"
            if r in ("arrived", "stuck"):
                self.phase = "watch"
            return "run"
        self.t += dt
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "idle"
        if random.random() < dt * 0.3:
            # (the yaw that faces out from the town: forward is (-sin, -cos))
            npc.look = ("yaw", math.atan2(-math.cos(self.out), -math.sin(self.out)) + random.uniform(-0.7, 0.7))
        npc.mind.needs["purpose"] = min(1.0, npc.mind.needs["purpose"] + dt * 0.001)
        return "done" if self.t > self.dur else "run"


@A.register
class HollowFree(ROUTE.LegWalk, A.Action):
    """Someone they love (or a guard who found her) prising a woman out of one of the Hollow's machines - only with none
    of them about; it takes a while, and it is noisy."""
    name = "hollow_free"
    label = "trying to free someone"
    group = "safety"

    def start(self, npc, ctx):
        H = getattr(ctx.s, "hollow", None)
        v = ctx.npc(self.kw.get("target"))
        ah = (v.d.get("ahold") if v is not None else None) or {}
        if H is None or not ah or not _adult(npc):
            return False                                # (never a child near a device: audit C1(a))
        hive, dev = H.devices.get(ah.get("dev"))
        if dev is None:
            return False
        self.dev_id, self.slot = ah.get("dev"), int(ah.get("slot", 0))
        st = dev.get("stand") or ah.get("at") or v.pos
        goal = nav.nearest_standable(ctx.world, int(math.floor(st[0])), int(math.floor(st[1])), int(math.floor(st[2])), 3)
        self.need = random.uniform(6.0, 11.0)
        self.bang = 0.0
        # (a v2 hive: leg by leg over its portal graph - through its seal-doors only with its sigil, or one gone slack)
        try:
            sigil = bool(npc.inv.has("hive_sigil"))
        except Exception:
            sigil = False
        return bool(goal) and self.go_route(npc, ctx, goal, near=1.6, who={"key": sigil, "slack_ok": True, "capsule": False},
                                            fallback_nodes=4000)

    def step(self, npc, ctx, dt):
        v = ctx.npc(self.kw.get("target"))
        ah = (v.d.get("ahold") if v is not None else None) or {}
        if not ah or ah.get("dev") != self.dev_id:
            return "done"
        if self.phase == "go":
            r = self.move(npc, ctx, dt)
            npc.anim = "walk" if self.mover is not None else "idle"
            if r in ("stuck", "door", "capsule"):
                return "fail"                   # (a door between that will not give: no way to her today)
            if r == "arrived":
                self.phase = "work"
            return "run"
        self.t += dt
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "work"
        npc.look = ("ent", v.id)
        self.bang -= dt
        if self.bang <= 0.0:
            self.bang = 2.0
            ctx.hear_noise(npc.pos, 0.5, "bang", npc.id)
        if self.t < self.need:
            return "run"
        H = ctx.s.hollow
        hive, dev = H.devices.get(self.dev_id)
        if dev is not None and H.devices.free_slot_by(hive, dev, self.slot, npc.id):
            ctx.say(npc, random.choice(["Come on - out, out! Hold on to me.", "I've got you. I've got you - come on!",
                                        "Lean on me. We're leaving."]))
            npc.mind.remember(ctx.now(), "rescue", "I got %s out of one of the Hollow's machines" % v.d.get("first", "her"),
                              who=v.id, valence=0.6, importance=0.85, tags=["hollow", "rescue"], about=v.id)
            it = self.kw.get("intent")
            if it:
                npc.mind.intents.drop(it)
        return "done"
