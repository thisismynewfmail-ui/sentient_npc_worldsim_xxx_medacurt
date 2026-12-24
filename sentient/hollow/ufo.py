"""Harrow-ships: the Hollow's UFOs (docs/hollow.md "The harrow-ship").

Every hive keeps a ship docked on its pad (a large hive a second, moored above the compound).  The hive sends it out
(cantor.py: a raid on a known town at night; F6: one woman, wherever she is; the admin's "fly": a look at a place) and
the ship does the rest from what it finds when it gets there:

    docked -> lift -> cruise -> seek -> hover -> beam -> lift -> cruise -> descend -> landed -> unload -> docked

* It lifts off the pad and cruises at CRUISE blocks a second at ALT above the land (the world map's height, looked
  ahead along the way: never into a hill), slowing to seek its target - a woman in the world where she is now, one out
  of it where her record has her, else her town.  It hovers 12-16 blocks over her head.
* The beam lifts only an alive adult woman (hollow.takeable, checked again at the moment of the beam): anyone else and the
  mission fails and the ship turns home.  In the world the beam is the moment she is taken (manager.take: the record,
  her items gone - never her clothes); her body rises at LIFT_V into the belly, where she leaves the world as cargo -
  her record rides with the ship (index position following it, pos_valid off so nothing activates her in mid-air).
* Under a roof the beam cannot reach her: with a Reaper or Keeper aboard the ship sets down on open ground near her
  and sends it in (a task {"k": "fetch", "target", "ufo"} for alien_mind); without one it hangs over the roof a while
  in case she comes out.  Either gives up in time and goes home.
* Home it descends onto the pad and unloads: near the player she is set down on the pad (in the world) and a Keeper is
  ordered to walk her through the Maw (hive["orders"]); far from the player the intake happens at once
  (manager.intake_record).
* Far from the player (beyond LIVE_R) a ship flies by time, in coarse steps, and the beam is a roll on her situation
  (under a roof, her town's alert, the hour, the hive's reach): the same takings, through manager.abduct_record.
* Near people it hums (a "ufo" noise every few seconds, a "beam" noise while it lifts someone); whoever can see it
  (line of sight, a range set by the daylight and its lights) is told to the town watch: on_ufo_seen, on_beam_seen.

Interface (manager.py and cantor.py call these):
    Ships(H)                    made by the manager
    .launch(hive, mission)      {"kind": "abduct"|"raid"|"fly", "target": nid, "tid", "tx", "tz", "by"} -> the ship record
                                or None (no docked ship, no Pilot, too far for the hive's reach, not a woman it may take)
    .after(nid)                 is a ship already on its way for this person?
    .alive(uid)                 is that ship still out on its mission?
    .step(dt)                   every tick
    .snapshots(ppos)            ents entries (type "ufo") within LIVE_R blocks
    .api_list()                 /api/hollow/ufos list
    .to_json() / .from_json(d)  in hollow.json (a ship in flight resumes its mission)

Ship record (hollow.json "ufos"): {"id": "u1", "hive", "slot", "state", "pos": [x, y, z], "yaw", "t" (state since), "mission":
{"kind", "target", "tid", "tx", "tz", "by", "t0", "phase": "out"|"home", ...} | None, "crew": [nids], "cargo": [nids],
"beam": {"on", "target", "lift", "from", "t"}, "route": [[x, z], [x, z]] | None, "out": [crew not aboard], "dir", "haul"}.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp
from ..ai import nav
from ..ai import perception as P
from . import takeable, takeable_id, is_hollow

CRUISE = 14.0            # blocks per clock second, out and home
SEEK_V = 7.0             # the last stretch toward her, and over her
CLIMB = 6.0              # up, blocks per clock second
SINK = 4.5               # down
ALT = 28.0               # cruising height over the land
HOVER = (12.0, 16.0)     # over her head
BELLY = 1.2              # the beam's mouth, below the ship's centre
DOCK_Y = 2.5             # the ship's centre over the cell it rests on (the browser's legs reach 2.45 below it: docs/hollow.md)
MOOR_Y = 14.0            # a second ship moors this high over the compound's middle
LIFT_V = 1.5             # how fast the beam lifts her
SEEK_R = 36.0            # from the cruise to the slower approach
LIVE_R = 700.0           # within this of the player a ship flies in full (and is drawn)
ABSTRACT_EVERY = 1.0     # clock seconds between two steps of a ship flown by time
RANGE0, RANGE1 = 400.0, 1600.0       # range = RANGE0 + RANGE1 * the hive's reach
HOVER_SETTLE = 1.5       # over her a moment before the beam
WAIT_T = 60.0            # over a roof with nobody aboard to fetch her: how long it waits for her to come out
FETCH_T = 150.0          # the crew's time to bring her out
BOARD_T = 40.0           # then to come back aboard
BOARD_WAIT = 12.0        # at launch: crew in the world walk to the pad this long before the ship leaves without waiting
BOARD_R = 6.0            # close enough to the ship to climb aboard
UNLOAD_T = 3.0
UNLOAD_WAIT = 120.0      # set down on the pad and no Keeper came for her: the hive takes her in anyway
FLY_HOVER = (25.0, 45.0)
RAID_SEARCH_T = 90.0     # over a town with nobody alone under the sky: how long it looks
PICK_R = 80.0            # a raid's live victim: this close to the ship
FAKE_BEAM = 4.0          # the beam shown over someone out of the world (live), before the roll
HUM_EVERY = 3.0          # clock seconds between two hums (a listener forgets a noise after 3)
WITNESS_EVERY = 1.5      # real seconds between two looks for witnesses
SEE_DAY = 170.0          # how far a ship is seen by day
SEE_NIGHT = (25.0, 120.0)            # by night: dark, and with every light lit
BEAM_P = 0.85            # the abstract beam: the chance with everything in its favour
STATES = ("docked", "lift", "cruise", "seek", "hover", "beam", "descend", "landed", "unload")
FETCHERS = ("reaper", "keeper")


def _r(v, k=3):
    return round(float(v), k)


class Ships:
    def __init__(self, H):
        self.H = H
        self.s = H.s
        self.ships = {}             # uid -> ship record (saved)
        self.pending = {}           # nid -> [hid, clock t]: unloaded on the pad, a Keeper ordered for her (saved)
        self._t_ensure = -1e9
        self._t_pend = -1e9
        self._lm = None

    # ================================================================== small helpers
    def _now(self):
        return self.s.clock.t

    def _tt(self):
        return self.s.tick_n * 0.05

    def _hive(self, u):
        return self.H.hives.get(u.get("hive"))

    def _of(self, hive):
        return [u for u in self.ships.values() if u.get("hive") == hive["id"]]

    def _ground(self, x, z):
        """The land's height at (x, z) by the world map (cached on a 4-block lattice; water counts as its surface)."""
        try:
            if self._lm is None:
                from ..ai import routes as R
                self._lm = R.landmap(self.s.wm)
            c = self._lm.column(x, z)
            h = float(c[0])
            if c[1] is not None:
                h = max(h, float(c[1]))
            return h
        except Exception:
            return 64.0

    def _top(self, x, z):
        """The highest block of a loaded column (trees and roofs included), or None."""
        try:
            top = self.s.world.surface_y(int(math.floor(x)), int(math.floor(z)))
        except Exception:
            return None
        return None if top is None or top == 255 else float(top)

    def _safe_alt(self, x, z, ux=0.0, uz=0.0, live=False):
        """The cruising height here: ALT over the highest land a little way ahead (and over a tower in the world)."""
        g = self._ground(x, z)
        if ux or uz:
            for k in (8.0, 20.0, 40.0):
                g = max(g, self._ground(x + ux * k, z + uz * k))
        y = g + ALT
        if live:
            # (towers, great works and giant trees stand far over the land: seen in time to climb over them - _fly holds back till then)
            for k in (0.0, 7.0, 14.0, 24.0, 36.0, 50.0) if ux or uz else (0.0,):
                for s in (0.0, -4.0, 4.0) if k else (0.0,):
                    top = self._top(x + ux * k - uz * s, z + uz * k + ux * s)
                    if top is not None:
                        y = max(y, top + 10.0)
        return y

    def _dock(self, hive, slot=0):
        """Where a ship rests: on the pad (slot 0), or moored high over the compound's middle (a large hive's second)."""
        if slot:
            return [hive["x"] + 0.5, hive["y"] + 1.0 + MOOR_Y, hive["z"] + 0.5]
        pad = (hive.get("a") or {}).get("pad")
        if pad:
            return [pad[0] + 0.5, pad[1] + DOCK_Y, pad[2] + 0.5]
        return [hive["x"] + 0.5, hive["y"] + 1.0 + DOCK_Y, hive["z"] + 0.5]

    def _pad(self, hive):
        pad = (hive.get("a") or {}).get("pad")
        if pad:
            return [pad[0], pad[1], pad[2]]
        return [hive["x"], hive["y"] + 1, hive["z"]]

    def range_of(self, hive):
        return RANGE0 + RANGE1 * clamp(float(hive.get("reach", 0.5) or 0.0))

    def _near_player(self, pos, r):
        p = self.s.player
        return math.hypot(pos[0] - p.pos[0], pos[2] - p.pos[2]) < r

    def _is_live(self, u):
        if self._near_player(u["pos"], LIVE_R):
            return True
        b = u.get("beam") or {}
        return bool(b.get("on") and b.get("target") in self.s.npcs.active)

    def _night(self):
        try:
            h = self.s.clock.hour
        except Exception:
            h = 12.0
        return h >= 21 or h < 5

    def _log(self, u, text):
        try:
            self.H.log(text, u.get("hive"))
        except Exception:
            pass

    def _fx(self, msg):
        try:
            self.s.app.broadcast(msg)
        except Exception:
            pass

    # ================================================================== the fleet
    def _ensure_hive(self, hive):
        if hive.get("dead"):
            return
        want = 2 if hive.get("size") == "large" else 1
        have = {u.get("slot", 0) for u in self._of(hive)}
        for slot in range(want):
            if slot not in have:
                self._new(hive, slot)

    def _new(self, hive, slot):
        nid = self.H.next_id
        k = int(nid.get("ufo", 1) or 1)
        while "u%d" % k in self.ships:
            k += 1
        uid = "u%d" % k
        nid["ufo"] = k + 1
        now = self._now()
        dock = self._dock(hive, slot)
        u = {"id": uid, "hive": hive["id"], "slot": int(slot), "state": "docked", "pos": [_r(v) for v in dock], "yaw": 0.0,
             "t": _r(now, 1), "mission": None, "crew": [], "cargo": [], "out": [],
             "beam": {"on": False, "target": None, "lift": 0.0}, "route": None, "dir": None, "upd": _r(now, 1), "trips": 0,
             "haul": [], "haul_money": 0.0}
        self._alt(u)
        self.ships[uid] = u
        return u

    def _busy_units(self, hive):
        """The hive's people already out: crew of a ship in flight, units of a mission."""
        busy = set()
        for u in self._of(hive):
            if u.get("mission"):
                busy.update(u.get("crew") or ())
        for m in hive.get("missions") or ():
            if m.get("unit"):
                busy.add(m["unit"])
        return busy

    def _pick_unit(self, hive, castes, keep=0):
        """A free unit of one of these castes - one out of the world first (it boards unseen), never one in the world with a
        woman on its tether or in the middle of taking one (taken aboard, her cord would fall slack); keep: leave at least
        this many of the caste at home."""
        mgr = self.s.npcs
        busy = self._busy_units(hive)
        for caste in castes:
            ids = self.H.units_of(hive, caste)
            if len(ids) <= keep:
                continue
            free = [nid for nid in ids if nid not in busy and not self._has_her(nid)]
            if not free:
                continue
            free.sort(key=lambda nid: (nid in mgr.active, nid))
            return free[0]
        return None

    TAKING = ("hollow_subdue", "hollow_lead", "hollow_order", "hollow_stalk", "hollow_lure")

    def _has_her(self, nid):
        """One of the hive's people in the world with a woman on its tether - or about to have one (stunning her, leading
        her, carrying out an order, stalking, luring)."""
        mgr = self.s.npcs
        n = mgr.active.get(nid)
        if n is None:
            return False
        if (n.d.get("hollow") or {}).get("lead"):
            return True
        br = mgr.brains.get(nid)
        cur = br.current if br is not None else None
        if cur is not None and getattr(cur, "name", None) in self.TAKING:
            return True
        try:
            from . import holds as HOLDS
            return bool(HOLDS.led_by(self.H, nid))
        except Exception:
            errors.report("the Hollow: who a unit leads", who=nid)
            return False

    # ================================================================== launch
    def launch(self, hive, mission):
        try:
            return self._launch(hive, mission)
        except Exception:
            errors.report("the Hollow: launching a ship", who=(hive or {}).get("id"))
            return None

    def _launch(self, hive, mission):
        if not isinstance(hive, dict) or hive.get("dead") or not isinstance(mission, dict):
            return None
        kind = mission.get("kind")
        if kind not in ("abduct", "raid", "fly"):
            return None
        self._ensure_hive(hive)
        u = next((x for x in sorted(self._of(hive), key=lambda x: x.get("slot", 0))
                  if x.get("state") == "docked" and not x.get("mission")), None)
        if u is None:
            return None
        mgr = self.s.npcs
        tid = mission.get("tid")
        if kind == "abduct":
            nid = mission.get("target")
            if not nid or not self._eligible(nid) or self.after(nid):
                return None                             # (the hard rule: only an adult woman, nobody already taken)
            w = self._where(nid)
            if w is None:
                return None
            dest = (w[0], w[2])
            tid = tid or (mgr.index.get(nid) or {}).get("town")
        elif kind == "raid":
            t = self.H.town(tid)
            if t is None or t.get("destroyed"):
                return None
            dest = (float(t["x"]), float(t["z"]))
        else:
            try:
                dest = (float(mission.get("tx")), float(mission.get("tz")))
            except (TypeError, ValueError):
                return None
        dock = self._dock(hive, u.get("slot", 0))
        if math.hypot(dest[0] - dock[0], dest[1] - dock[2]) > self.range_of(hive):
            return None                                 # beyond the chord's reach: the hive cannot steer it so far
        pilot = self._pick_unit(hive, ("pilot",))
        if pilot is None:
            return None
        crew = [pilot]
        if kind in ("abduct", "raid"):
            f = self._pick_unit(hive, FETCHERS[:1]) or self._pick_unit(hive, FETCHERS[1:], keep=1)
            if f is not None:
                crew.append(f)                          # (someone to go in after her under a roof)
        now = self._now()
        rng = random.Random()
        m = {"kind": kind, "target": mission.get("target") if kind == "abduct" else None, "tid": tid,
             "tx": _r(dest[0], 2), "tz": _r(dest[1], 2), "by": mission.get("by"), "t0": _r(now, 1), "phase": "out",
             "hover_h": _r(rng.uniform(*HOVER), 2), "fetcher": crew[1] if len(crew) > 1 else None}
        u.update({"mission": m, "crew": list(crew), "out": list(crew), "cargo": [], "t": _r(now, 1), "upd": _r(now, 1),
                  "route": [[_r(dock[0], 1), _r(dock[2], 1)], [_r(dest[0], 1), _r(dest[1], 1)]], "dir": None,
                  "beam": {"on": False, "target": None, "lift": 0.0}, "busy_set": False})
        t = self.H.town(tid) if tid else None
        what = {"abduct": "for %s" % self.H.name_of(m["target"]), "raid": "to raid %s" % (t or {}).get("name", "a town"),
                "fly": "over the land"}[kind]
        self._log(u, "A harrow-ship rose from %s %s." % (hive.get("name", "the hive"), what))
        return u

    def _eligible(self, nid):
        """Someone the Hollow may set out for at all: an alive adult woman not already theirs, held or in a capsule."""
        mgr = self.s.npcs
        sm = mgr.index.get(nid)
        if sm is None or not sm.get("alive") or sm.get("hcaste"):
            return False
        n = mgr.active.get(nid)
        if not takeable_id(mgr, nid):                   # (out of the world her record too: the entry can be behind it)
            return False
        if sm.get("ax") or sm.get("state") == "capsule" or sm.get("display"):
            return False
        if n is not None:
            d = n.d
            if is_hollow(n) or d.get("ahold") or d.get("taken") or d.get("display") or d.get("tether") or d.get("crown") \
                    or d.get("beam"):
                return False
        return True

    def _still_ok(self, u, nid):
        """The target is still someone this ship may take (an alive adult woman, not taken by anyone but this ship)."""
        mgr = self.s.npcs
        sm = mgr.index.get(nid)
        if sm is None or not sm.get("alive") or sm.get("state") == "capsule" or sm.get("display"):
            return False
        n = mgr.active.get(nid)
        if not takeable(n if n is not None else sm):    # (asked every step; the taking itself reads her record)
            return False
        d = n.d if n is not None else {}
        b = d.get("beam") or {}
        if b.get("ufo") == u["id"]:
            return True                                 # (in this ship's own beam)
        if sm.get("ax") or sm.get("hcaste"):
            return False
        if d.get("ahold") or d.get("tether") or d.get("crown") or d.get("display") or (n is not None and is_hollow(n)):
            return False
        return True

    def _where(self, nid):
        """(x, y, z, in_the_world) of a person: her body, her record's place, else her home or her town; or None."""
        mgr = self.s.npcs
        n = mgr.active.get(nid)
        if n is not None:
            return (n.pos[0], n.pos[1], n.pos[2], True)
        sm = mgr.index.get(nid) or {}
        p = sm.get("pos")
        if sm.get("pos_valid") and p:
            return (float(p[0]), float(p[1]), float(p[2]), False)
        e = self.s.townreg.by_key.get(sm.get("home") or "") if sm.get("home") else None
        if e is not None:
            return ((e["x0"] + e["x1"]) / 2.0, float(e.get("y", 64)), (e["z0"] + e["z1"]) / 2.0, False)
        t = self.H.town(sm.get("town"))
        if t is not None:
            return (float(t["x"]), float(t.get("h", 64)), float(t["z"]), False)
        if p:
            return (float(p[0]), float(p[1]), float(p[2]), False)
        return None

    # ================================================================== what others ask
    def after(self, nid):
        for u in self.ships.values():
            m = u.get("mission")
            if m and m.get("target") == nid and m.get("phase") == "out":
                return True
        return False

    def alive(self, uid):
        u = self.ships.get(uid)
        return bool(u and u.get("mission"))

    # ================================================================== the beat
    def step(self, dt):
        now = self._now()
        tt = self._tt()
        if tt - self._t_ensure >= 2.0:
            self._t_ensure = tt
            for hive in list(self.H.hives.values()):
                try:
                    self._ensure_hive(hive)
                except Exception:
                    errors.report("the Hollow: a hive's ships", who=hive.get("id"))
        for u in list(self.ships.values()):
            if u.get("state") == "docked" and not u.get("mission"):
                u["upd"] = _r(now, 2)
                continue                                # (resting on the pad: nothing to do)
            try:
                self._step_one(u, now, tt)
            except Exception:
                errors.report("the Hollow: a ship", who=u.get("id"))
                self._recover(u)
        if self.pending and tt - self._t_pend >= 2.0:
            self._t_pend = tt
            try:
                self._pending_intake(now)
            except Exception:
                errors.report("the Hollow: someone left on the pad")

    def _step_one(self, u, now, tt):
        hive = self._hive(u)
        if hive is None:
            self._orphan(u)
            return
        live = self._is_live(u)
        last = u.get("upd")
        last = now if last is None else float(last)
        if now < last:
            last = now                                  # (the clock was set back)
        dtc = now - last
        if not live and dtc < ABSTRACT_EVERY:
            return                                      # (flown by time: coarse steps)
        u["upd"] = _r(now, 2)
        u["live"] = live
        if not u.get("busy_set"):
            self._bookkeep(u, hive)
        self._run(u, dtc, live)
        if tt - u.get("fol_t", -1e9) >= 1.0 or u["state"] in ("docked", "unload"):
            u["fol_t"] = tt
            self._follow(u)
            self._alt(u)
        if live and u.get("state") != "docked":
            self._sounds(u, now)
            if tt - u.get("wit_t", -1e9) >= WITNESS_EVERY:
                u["wit_t"] = tt
                try:
                    self._witnesses(u)
                except Exception:
                    errors.report("the Hollow: who saw a ship", who=u.get("id"))

    def _run(self, u, dtc, live):
        """The state machine, on a time budget: a state that ends hands what is left of the time to the next one (a ship
        flown by time may cross several in one step); a state that goes on has used it all."""
        for _ in range(32):
            st = u.get("state")
            fn = getattr(self, "_st_" + str(st), None)
            if fn is None:
                u["state"] = "docked" if not u.get("mission") else "lift"
                continue
            left = fn(u, dtc, live)
            if u.get("state") == st:
                break
            dtc = max(0.0, float(left or 0.0))

    def _alt(self, u):
        """Its height over the land, 0..1 of the cruising height (kept on the record for the map, read off the game thread)."""
        u["alt"] = _r(clamp((u["pos"][1] - self._ground(u["pos"][0], u["pos"][2]) - DOCK_Y) / ALT), 2)

    def _set(self, u, state):
        u["state"] = state
        u["t"] = _r(self._now(), 2)

    # ------------------------------------------------------------------ moving
    def _fly(self, u, gx, gz, speed, dtc, live, want_y=None):
        """Toward (gx, gz) at speed, the height going to want_y (else the safe cruising height), held back while far
        below it.  Returns (arrived, time left)."""
        x, y, z = u["pos"]
        dx, dz = gx - x, gz - z
        d = math.hypot(dx, dz)
        ux, uz = (dx / d, dz / d) if d > 1e-6 else (0.0, 0.0)
        if not live:
            v = speed
            if d <= v * dtc:
                wy = want_y if want_y is not None else self._safe_alt(gx, gz, ux, uz, False)
                u["pos"] = [_r(gx), _r(wy), _r(gz)]
                if d > 1e-6:
                    u["yaw"] = _r(math.atan2(-ux, -uz), 4)
                u["dir"] = None
                return True, max(0.0, dtc - d / v)
            x, z = x + ux * v * dtc, z + uz * v * dtc
            wy = want_y if want_y is not None else self._safe_alt(x, z, ux, uz, False)
            u["pos"] = [_r(x), _r(wy), _r(z)]
            u["yaw"] = _r(math.atan2(-ux, -uz), 4)
            u["dir"] = [_r(ux, 3), _r(uz, 3)]
            return False, 0.0
        wy = want_y if want_y is not None else self._safe_alt(x, z, ux, uz, True)
        if y < wy:
            y = min(wy, y + CLIMB * dtc)
        else:
            y = max(wy, y - SINK * dtc)
        if d <= 1e-6:
            u["pos"] = [_r(x), _r(y), _r(z)]
            u["dir"] = None
            return abs(y - wy) < 0.05, 0.0 if abs(y - wy) >= 0.05 else dtc
        k = 1.0 if y >= wy - 3.0 else max(0.15, 1.0 - (wy - 3.0 - y) / 12.0)      # (never into the land: climb first)
        v = speed * k
        step = v * dtc
        u["yaw"] = _r(math.atan2(-ux, -uz), 4)
        if step >= d:
            u["pos"] = [_r(gx), _r(y), _r(gz)]
            u["dir"] = None
            return True, max(0.0, dtc - d / v)
        u["pos"] = [_r(x + ux * step), _r(y), _r(z + uz * step)]
        u["dir"] = [_r(ux, 3), _r(uz, 3)]
        return False, 0.0

    def _goal(self, u):
        """Where the cruise goes now: (x, z)."""
        m = u.get("mission") or {}
        hive = self._hive(u)
        if m.get("phase") == "home" or not m:
            d = self._dock(hive, u.get("slot", 0))
            return d[0], d[2]
        if m.get("kind") == "abduct" or m.get("target"):
            w = self._where(m.get("target"))
            if w is None:
                return None
            return w[0], w[2]
        if m.get("kind") == "raid":
            t = self.H.town(m.get("tid"))
            return (float(t["x"]), float(t["z"])) if t else None
        return float(m.get("tx", u["pos"][0])), float(m.get("tz", u["pos"][2]))

    def _hover_y(self, u, n):
        """Over her head: the mission's hover height, and always clear of her roof or tree."""
        m = u.get("mission") or {}
        head = n.pos[1] + 1.7
        y = head + float(m.get("hover_h", 14.0))
        top = self._top(n.pos[0], n.pos[2])
        if top is not None:
            y = max(y, top + 7.0)
            if top > head + 19.0:
                return y                            # (she is under a tower's roof, or a giant tree's: it hangs over that)
        return min(y, head + 26.0)

    # ------------------------------------------------------------------ the states
    def _st_docked(self, u, dtc, live):
        m = u.get("mission")
        if not m:
            return 0.0
        mgr = self.s.npcs
        hive = self._hive(u)
        now = self._now()
        dock = self._dock(hive, u.get("slot", 0))
        if m.get("board_until") is None:
            m["board_until"] = _r(now + (BOARD_WAIT if live else 0.0), 1)
            for nid in u.get("out") or ():
                n = mgr.active.get(nid)
                if n is not None:
                    n.d.setdefault("hollow", {})["task"] = {"k": "board", "ufo": u["id"]}
        waiting = False
        for nid in list(u.get("out") or ()):
            n = mgr.active.get(nid)
            if n is not None and n.alive and live and now < m["board_until"] and \
                    math.hypot(n.pos[0] - dock[0], n.pos[2] - dock[2]) > BOARD_R:
                waiting = True
                continue
            self._board(u, nid)
        if waiting:
            return 0.0
        self._set(u, "lift")
        return dtc

    def _st_lift(self, u, dtc, live):
        x, y, z = u["pos"]
        g = self._goal(u) or (x, z)
        dx, dz = g[0] - x, g[1] - z
        d = math.hypot(dx, dz) or 1.0
        want = max(self._safe_alt(x, z, dx / d, dz / d, live), self._dock(self._hive(u), u.get("slot", 0))[1] + 12.0)
        if y >= want - 0.05:
            self._set(u, "cruise")
            return dtc
        need = (want - y) / CLIMB
        if dtc >= need:
            u["pos"][1] = _r(want)
            self._set(u, "cruise")
            return dtc - need
        u["pos"][1] = _r(y + CLIMB * dtc)
        u["dir"] = None
        return 0.0

    def _st_cruise(self, u, dtc, live):
        m = u.get("mission")
        if not m:
            self._home(u)
            return dtc
        home = m.get("phase") == "home"
        goal = self._goal(u)
        if goal is None:
            self._fail(u, "lost")
            return dtc
        x, y, z = u["pos"]
        d = math.hypot(goal[0] - x, goal[1] - z)
        if not home and m.get("kind") != "fly" and d <= SEEK_R:
            self._set(u, "seek")
            return dtc
        arrived, left = self._fly(u, goal[0], goal[1], CRUISE, dtc, live)
        if not arrived:
            return 0.0
        if home:
            self._set(u, "descend")
        elif m.get("kind") == "fly":
            m["hover_until"] = _r(self._now() + random.uniform(*FLY_HOVER), 1)
            self._set(u, "hover")
        else:
            self._set(u, "seek")
        return left

    def _st_seek(self, u, dtc, live):
        m = u["mission"]
        if m.get("kind") == "raid" and not m.get("target"):
            return self._raid_search(u, dtc, live)
        nid = m.get("target")
        if not nid or not self._still_ok(u, nid):
            self._fail(u, "lost")
            return dtc
        w = self._where(nid)
        if w is None:
            self._fail(u, "lost")
            return dtc
        tx, ty, tz, act = w
        if not act:
            # out of the world: over where her record has her, then the reckoning (nobody sees her go)
            wy = (self._ground(tx, tz) + 2.0 + float(m.get("hover_h", 14.0))) if live else None
            arrived, left = self._fly(u, tx, tz, SEEK_V if live else CRUISE, dtc, live, want_y=wy)
            if arrived:
                m["roll"] = True
                self._set(u, "beam")
                return left
            return 0.0
        n = self.s.npcs.active[nid]
        wy = self._hover_y(u, n)
        arrived, left = self._fly(u, tx, tz, SEEK_V, dtc, True, want_y=wy)
        if arrived and abs(u["pos"][1] - wy) < 1.0:
            m["settle"] = _r(self._now() + HOVER_SETTLE, 2)
            self._set(u, "hover")
            return left
        return 0.0

    def _st_hover(self, u, dtc, live):
        m = u["mission"]
        now = self._now()
        if m.get("kind") == "fly":
            tx, tz = float(m.get("tx", u["pos"][0])), float(m.get("tz", u["pos"][2]))
            self._fly(u, tx, tz, SEEK_V, dtc, live, want_y=self._ground(tx, tz) + ALT * 0.6)
            if now >= float(m.get("hover_until", now)):
                self._home(u)
                return dtc
            return 0.0
        nid = m.get("target")
        if not nid or not self._still_ok(u, nid):
            self._fail(u, "lost")
            return dtc
        n = self.s.npcs.active.get(nid)
        if n is None:
            m["roll"] = True                            # (she left the world: the rest is reckoned)
            self._set(u, "beam")
            return dtc
        if not takeable(n):
            self._fail(u, "not a woman they take")      # (the hard rule, at the last moment too)
            return dtc
        self._fly(u, n.pos[0], n.pos[2], SEEK_V, dtc, True, want_y=self._hover_y(u, n))
        if now < float(m.get("settle", 0.0)):
            return 0.0
        if math.hypot(u["pos"][0] - n.pos[0], u["pos"][2] - n.pos[2]) > 2.5:
            return 0.0
        if self._open_sky(u, n):
            m.pop("wait_until", None)
            self._beam_start(u, n)
            return 0.0
        # under a roof: the crew goes in after her, or the ship waits for her to come out
        if m.get("wait_until") is None:
            if self._fetcher(u) and not m.get("no_spot"):
                spot = self._landing_spot(n)
                if spot is not None:
                    m["land"] = spot
                    self._set(u, "descend")
                    return dtc
                m["no_spot"] = True
            m["wait_until"] = _r(now + WAIT_T, 1)
        if now >= float(m["wait_until"]):
            self._fail(u, "under a roof")
            return dtc
        return 0.0

    def _st_beam(self, u, dtc, live):
        m = u.get("mission") or {}
        b = u.get("beam") or {}
        now = self._now()
        if m.get("roll"):
            if live and not b.get("on"):
                u["beam"] = {"on": True, "target": None, "lift": 0.0, "t": _r(now, 2),
                             "from": [u["pos"][0], self._ground(u["pos"][0], u["pos"][2]) + 1.0, u["pos"][2]]}
                self._fx({"t": "fx", "kind": "hollow_beam", "ufo": u["id"], "id": None, "on": True})
                return 0.0
            if live and now - float(b.get("t", now)) < FAKE_BEAM:
                return 0.0
            self._roll(u)
            return dtc
        nid = b.get("target")
        mgr = self.s.npcs
        n = mgr.active.get(nid) if nid else None
        if n is None:
            # out of the world in the middle of the lift (a save and a load, the player gone): she is aboard
            if nid and self._aboard_record(u, nid):
                self._beam_off(u)
                self._home(u)
            else:
                self._beam_off(u)
                self._fail(u, "lost")
            return dtc
        bm = n.d.get("beam") or {}
        if not n.alive or bm.get("ufo") != u["id"]:
            self._beam_off(u, n)
            self._fail(u, "lost")
            return dtc
        fr = b.get("from") or list(n.pos)
        x, y, z = u["pos"]
        end = y - BELLY - 1.75                          # (her feet, when her head is in the belly)
        total = max(1.0, end - fr[1])
        lift = clamp(float(b.get("lift", 0.0)) + LIFT_V * dtc / total)
        b["lift"] = _r(lift, 4)
        bm["lift"] = b["lift"]
        k = lift * lift * (3.0 - 2.0 * lift)            # (drawn in toward the beam's axis as she rises)
        n.pos = [fr[0] + (x - fr[0]) * k, fr[1] + (end - fr[1]) * lift, fr[2] + (z - fr[2]) * k]
        n.vel = [0.0, 0.0, 0.0]
        n.on_ground = False
        n.fall_start = None
        if lift >= 1.0:
            self._beam_off(u)
            self._aboard_victim(u, n)
            self._home(u)
            return 0.0
        return 0.0

    def _st_descend(self, u, dtc, live):
        m = u.get("mission") or {}
        if m.get("phase") == "home" or not m:
            dest = self._dock(self._hive(u), u.get("slot", 0))
        else:
            spot = m.get("land")
            if not spot:
                self._fail(u, "nowhere to land")
                return dtc
            dest = [spot[0] + 0.5, spot[1] + DOCK_Y, spot[2] + 0.5]
        x, y, z = u["pos"]
        if math.hypot(dest[0] - x, dest[2] - z) > 0.05:
            arrived, left = self._fly(u, dest[0], dest[2], SEEK_V, dtc, live, want_y=max(y, dest[1]))
            if not arrived:
                return 0.0
            dtc = left
        y = u["pos"][1]
        if y > dest[1] + 0.02 and live:
            need = (y - dest[1]) / SINK
            if dtc < need:
                u["pos"][1] = _r(y - SINK * dtc)
                return 0.0
            dtc -= need
        u["pos"] = [_r(dest[0]), _r(dest[1]), _r(dest[2])]
        u["dir"] = None
        self._set(u, "landed")
        self._fx({"t": "fx", "kind": "hollow_land", "ufo": u["id"], "pos": [_r(dest[0], 2), _r(dest[1] - DOCK_Y, 2), _r(dest[2], 2)]})
        return dtc

    def _st_landed(self, u, dtc, live):
        m = u.get("mission") or {}
        if m.get("phase") == "home" or not m:
            self._set(u, "unload")
            self._unload(u, live)
            return dtc
        return self._fetch(u, dtc, live)

    def _st_unload(self, u, dtc, live):
        if self._now() - float(u.get("t", 0.0)) < UNLOAD_T and live:
            return 0.0
        self._end(u)
        return dtc

    # ------------------------------------------------------------------ the beam
    def _open_sky(self, u, n):
        """Nothing built over her head and a clear line from her head to the ship's belly (a tree's crown lets it by)."""
        w = self.s.world
        c = (int(math.floor(n.pos[0])), int(math.floor(n.pos[1] + 0.05)), int(math.floor(n.pos[2])))
        try:
            if not nav.open_above(w, c[0], c[1], c[2]):
                return False
        except Exception:
            pass
        head = (n.pos[0], n.pos[1] + 1.7, n.pos[2])
        belly = (u["pos"][0], u["pos"][1] - BELLY, u["pos"][2])
        return P.raycast_visibility(w, head, belly) > 0.05

    def _pilot(self, u):
        mgr = self.s.npcs
        for nid in u.get("crew") or ():
            if (mgr.index.get(nid) or {}).get("hcaste") == "pilot":
                return nid
        return (u.get("crew") or [None])[0]

    def _fetcher(self, u):
        mgr = self.s.npcs
        for nid in u.get("crew") or ():
            sm = mgr.index.get(nid) or {}
            if sm.get("alive") and sm.get("hcaste") in FETCHERS and nid not in (u.get("out") or ()):
                return nid
        return None

    def _strip_aboard(self, u, n):
        """What she carries goes up with her into the ship's hold (the vaults get it when it lands); her clothes stay."""
        items = []
        for i, it in enumerate(n.inv.slots):
            if it and not str(it.get("k", "")).startswith("cloth:"):
                items.append(it)
                n.inv.slots[i] = None
        money = float(n.d.get("wallet", 0.0) or 0.0)
        n.held = None
        try:
            n.wallet = 0.0
        except Exception:
            pass
        n.d["wallet"] = 0.0
        sm = self.s.npcs.index.get(n.id)
        if sm is not None:
            sm["wallet"] = 0.0
        if items or money > 0:
            u.setdefault("haul", []).extend(items)
            u["haul_money"] = _r(float(u.get("haul_money", 0.0) or 0.0) + money, 2)
            self._fx({"t": "fx", "kind": "hollow_strip", "id": n.id, "pos": [_r(v, 2) for v in n.pos], "n": len(items)})
            try:
                from . import captive_mind as CM
                fn = getattr(CM, "on_stripped", None)
                if fn is not None:
                    fn(self.H, n, None, len(items), money)
            except Exception:
                errors.report("the Hollow: the mind on being stripped", who=n.id)
        return len(items)

    def _claim(self, d, hive):
        """manager.take chooses a hive by place when the taker is not in the world: hers is this ship's."""
        tk = d.get("taken")
        if not isinstance(tk, dict) or tk.get("hive") == hive["id"]:
            return
        other = self.H.hives.get(tk.get("hive"))
        if other is not None and d.get("id") in (other.get("captives") or []):
            other["captives"].remove(d["id"])
            st = other.setdefault("stats", {})
            st["taken"] = max(0, int(st.get("taken", 0)) - 1)
        tk["hive"] = hive["id"]
        if d.get("id") not in hive.setdefault("captives", []):
            hive["captives"].append(d["id"])
            hive.setdefault("stats", {})["taken"] = int(hive["stats"].get("taken", 0)) + 1
        sm = self.s.npcs.index.get(d.get("id"))
        if sm is not None and isinstance(sm.get("taken"), dict):
            sm["taken"] = dict(sm["taken"], hive=hive["id"])

    def _beam_start(self, u, n):
        hive = self._hive(u)
        if not takeable(n) or is_hollow(n):
            self._fail(u, "not a woman they take")
            return
        mgr = self.s.npcs
        br = mgr.brains.get(n.id)
        if br is not None and br.current is not None:
            br.finish(mgr, interrupted=True)            # (an Eat puts her food back in her pocket first)
        k = self._strip_aboard(u, n)
        tk = self.H.take(n, self._pilot(u), "ufo")
        if tk is None:
            self._fail(u, "refused")
            return
        self._claim(n.d, hive)
        tk = n.d.get("taken")
        if isinstance(tk, dict):
            tk["items"] = int(tk.get("items", 0)) + k
        now = self._now()
        n.d["beam"] = {"ufo": u["id"], "lift": 0.0}
        n.vel = [0.0, 0.0, 0.0]
        n.sitting = None
        n.sleeping = False
        n.fall_start = None
        u["beam"] = {"on": True, "target": n.id, "lift": 0.0, "from": [_r(v) for v in n.pos], "t": _r(now, 2)}
        self._set(u, "beam")
        self._fx({"t": "fx", "kind": "hollow_beam", "ufo": u["id"], "id": n.id, "on": True})
        self._log(u, "A harrow-ship's beam took %s." % n.name)

    def _beam_off(self, u, n=None):
        b = u.get("beam") or {}
        was = b.get("on")
        tgt = b.get("target")
        u["beam"] = {"on": False, "target": None, "lift": 0.0}
        if n is not None and (n.d.get("beam") or {}).get("ufo") == u["id"]:
            n.d.pop("beam", None)
            self._set_down_live(n)                      # (let go of in mid-air: set down below, never dropped)
        if was:
            self._fx({"t": "fx", "kind": "hollow_beam", "ufo": u["id"], "id": tgt, "on": False})

    def _set_down_live(self, n):
        w = self.s.world
        c = (int(math.floor(n.pos[0])), int(math.floor(n.pos[1])), int(math.floor(n.pos[2])))
        try:
            top = self._top(n.pos[0], n.pos[2])
            cell = nav.nearest_ground(w, c[0], c[2], y_ref=c[1], radius=4)
            if cell is None and top is not None:
                cell = nav.nearest_standable(w, c[0], int(top) + 1, c[2], 3)
            if cell is not None:
                sy = nav.surface(w, *cell)
                n.pos = [cell[0] + 0.5, (sy if sy is not None else cell[1]) + 0.01, cell[2] + 0.5]
        except Exception:
            errors.report("the Hollow: setting someone down from a beam", who=n.id)
        n.vel = [0.0, 0.0, 0.0]
        n.fall_start = None

    def _aboard_victim(self, u, n):
        """Into the ship: out of the world, her record riding with it."""
        mgr = self.s.npcs
        hive = self._hive(u)
        n.d.pop("beam", None)
        if n.d.get("tether"):
            try:
                from . import holds as HOLDS
                HOLDS.tether_off(self.H, n, why="ufo")
            except Exception:
                n.d.pop("tether", None)
        tk = n.d.get("taken")
        if not isinstance(tk, dict):
            tk = self.H.mark_taken(n.d, hive, self._pilot(u), how="ufo", stage="ufo")
        tk["stage"] = "ufo"
        n.pos = [u["pos"][0], u["pos"][1] - BELLY, u["pos"][2]]
        n.vel = [0.0, 0.0, 0.0]
        mgr.release(n.id)
        sm = mgr.index.get(n.id)
        if sm is not None:
            sm["ax"] = "captive"
            sm["taken"] = {"hive": hive["id"], "stage": "ufo"}
            sm["pos"] = [_r(v, 2) for v in u["pos"]]
            sm["pos_valid"] = False                     # (nothing brings her into the world in mid-air)
            sm.pop("pinned", None)
        if n.id not in u["cargo"]:
            u["cargo"].append(n.id)
        (u.get("mission") or {})["took"] = n.id

    def _aboard_record(self, u, nid):
        """Someone in this ship's beam while out of the world: aboard on her record.  False if she is not the ship's any
        more (a capsule took her, she is dead...)."""
        mgr = self.s.npcs
        hive = self._hive(u)
        sm = mgr.index.get(nid)
        if sm is None or not sm.get("alive") or sm.get("state") == "capsule" or sm.get("ax") != "captive":
            return False
        if ((sm.get("taken") or {}).get("hive")) not in (None, hive["id"]):
            return False
        rec = mgr.load_record(nid)
        if rec is None:
            return False
        rec.pop("beam", None)
        tk = rec.get("taken")
        if not isinstance(tk, dict):
            tk = self.H.mark_taken(rec, hive, self._pilot(u), how="ufo", stage="ufo")
        tk["stage"] = "ufo"
        rec["pos"] = [_r(v) for v in u["pos"]]
        mgr._write(rec)
        sm["taken"] = {"hive": hive["id"], "stage": "ufo"}
        sm["pos"] = [_r(v, 2) for v in u["pos"]]
        sm["pos_valid"] = False
        if nid not in u["cargo"]:
            u["cargo"].append(nid)
        (u.get("mission") or {})["took"] = nid
        return True

    def _roll(self, u):
        """The beam over someone out of the world: a roll on her situation - under a roof, her town's alert, the hour,
        the hive's reach - and, if it takes her, the taking on her record (abduct_record: the intake at once)."""
        m = u.get("mission") or {}
        hive = self._hive(u)
        nid = m.get("target")
        mgr = self.s.npcs
        sm = mgr.index.get(nid) if nid else None
        took = False
        if sm is not None and nid not in mgr.active and self._still_ok(u, nid) and takeable_id(mgr, nid):
            p = BEAM_P
            if ((sm.get("loc") or {}).get("kind")) in ("home", "work", "visit"):
                p *= 0.3                                # (under a roof: the ship waits for her to step out, mostly in vain)
            tid = sm.get("town")
            if tid and self.H.watch is not None:
                try:
                    p *= 1.0 - 0.55 * float(self.H.watch.alert(tid))
                except Exception:
                    pass
            if not self._night():
                p *= 0.65
            p *= 0.55 + 0.45 * clamp(float(hive.get("reach", 0.5) or 0.0))
            if m.get("by") == "admin":
                p = max(p, 0.85)
            if random.random() < p:
                took = bool(self.H.abduct_record(hive, nid, how="ufo", by=self._pilot(u)))
                if took:
                    m["took"] = nid
                    self._log(u, "A harrow-ship took %s far from anyone's eyes." % self.H.name_of(nid))
                    self._sighting(u, (sm.get("town")))
        if not took:
            m["fail"] = m.get("fail") or "missed"
            self._log(u, "A harrow-ship's beam found nobody it could take (%s)." % self.H.name_of(nid) if nid else
                      "A harrow-ship found nobody it could take.")
        self._beam_off(u)
        self._home(u)

    def _sighting(self, u, tid):
        """A ship over a town far from the player: someone may have seen the lights."""
        W = self.H.watch
        fn = getattr(W, "sighting", None) if W is not None else None
        if fn is None or not tid:
            return
        try:
            if random.random() < (0.55 if self._night() else 0.3):
                fn(tid, "ufo", [_r(v, 1) for v in u["pos"]])
        except Exception:
            errors.report("the Hollow: lights over a town")

    # ------------------------------------------------------------------ a raid: whoever is out alone
    def _raid_search(self, u, dtc, live):
        m = u["mission"]
        t = self.H.town(m.get("tid"))
        now = self._now()
        if t is None or t.get("destroyed"):
            self._fail(u, "no town")
            return dtc
        x, y, z = u["pos"]
        if m.get("search_t0") is None:
            if math.hypot(t["x"] - x, t["z"] - z) > float(t.get("r", 40)) * 0.8:
                self._fly(u, float(t["x"]), float(t["z"]), SEEK_V * 1.5 if live else CRUISE, dtc, live)
                return 0.0
            m["search_t0"] = _r(now, 1)
            if not live:
                self._sighting(u, t["id"])
        town_live = live and self._town_live(t)
        if now - float(m.get("pick_t", -1e9)) >= 2.0:
            m["pick_t"] = _r(now, 1)
            if town_live:
                nid = self._pick_live(u, t)
            else:
                # its people out of the world: whoever the background has alone at this hour (cantor's own reckoning)
                try:
                    from . import cantor as CANTOR
                    nid = CANTOR._pick_victim(self.H, t, lone=True)
                except Exception:
                    errors.report("the Hollow: a ship choosing someone")
                    nid = None
                if nid is not None and not self._eligible(nid):
                    nid = None
            if nid is not None:
                m["target"] = nid
                return 0.0
            if not town_live:
                self._fail(u, "nobody")
                return dtc
        if now - float(m["search_t0"]) > RAID_SEARCH_T:
            self._fail(u, "nobody")
            return dtc
        # circle over the town, looking
        wp = m.get("wp")
        if not wp or math.hypot(wp[0] - x, wp[1] - z) < 2.0:
            a = random.uniform(0, math.tau)
            r = random.uniform(0.1, 0.7) * float(t.get("r", 40))
            wp = m["wp"] = [_r(t["x"] + math.cos(a) * r, 1), _r(t["z"] + math.sin(a) * r, 1)]
        self._fly(u, wp[0], wp[1], SEEK_V, dtc, live, want_y=self._ground(wp[0], wp[1]) + ALT * 0.75)
        return 0.0

    def _town_live(self, t):
        """Are this town's people in the world (the player near it)?"""
        return self._near_player((t["x"], 0, t["z"]), float(t.get("r", 40)) * 1.3 + 72.0)

    def _pick_live(self, u, t):
        """A woman alone under the open sky near the ship: the nearest, the loneliest, the one in the dark."""
        mgr = self.s.npcs
        reg = self.s.townreg
        x, z = u["pos"][0], u["pos"][2]
        people = [o for o in mgr.active.values() if o.alive and not is_hollow(o)]
        best = None
        for o in people:
            if not takeable(o):
                continue
            d = o.d
            if d.get("taken") or d.get("ahold") or d.get("display") or d.get("tether") or d.get("crown") or d.get("beam"):
                continue
            dist = math.hypot(o.pos[0] - x, o.pos[2] - z)
            if dist > PICK_R or self.after(o.id):
                continue
            try:
                if reg.room_at(o.pos[0], o.pos[1], o.pos[2])[1] is not None:
                    continue                            # (indoors)
            except Exception:
                pass
            others = sum(1 for q in people if q is not o and not q.sleeping and
                         abs(q.pos[0] - o.pos[0]) < 10 and abs(q.pos[2] - o.pos[2]) < 10)
            score = dist / PICK_R + 0.8 * others + random.uniform(0.0, 0.3)
            if best is None or score < best[0]:
                best = (score, o.id)
        return best[1] if best else None

    # ------------------------------------------------------------------ fetching her out from under a roof
    def _landing_spot(self, n):
        """Open ground near her, wide enough for the ship (nothing taller than a fence within four blocks of it)."""
        w = self.s.world
        c = (int(math.floor(n.pos[0])), int(math.floor(n.pos[1] + 0.05)), int(math.floor(n.pos[2])))
        best = None
        for r in (7, 11, 15, 20, 26):
            for k in range(8):
                a = k * math.pi / 4.0 + r * 0.37
                x = int(math.floor(c[0] + math.cos(a) * r))
                z = int(math.floor(c[2] + math.sin(a) * r))
                try:
                    cell = nav.nearest_ground(w, x, z, y_ref=c[1], radius=3)
                except Exception:
                    cell = None
                if cell is None or not self._clear(cell):
                    continue
                d = math.hypot(cell[0] - c[0], cell[2] - c[2])
                if best is None or d < best[0]:
                    best = (d, [int(cell[0]), int(cell[1]), int(cell[2])])
            if best is not None:
                break
        return best[1] if best else None

    def _clear(self, cell):
        for dx in (-4, -2, 0, 2, 4):
            for dz in (-4, -2, 0, 2, 4):
                top = self._top(cell[0] + dx + 0.5, cell[2] + dz + 0.5)
                if top is None or top > cell[1] + 2:
                    return False
        return True

    def _fetch(self, u, dtc, live):
        m = u["mission"]
        mgr = self.s.npcs
        now = self._now()
        nid = m.get("target")
        f = m.get("fetch")
        spot = u["pos"]
        if f is None:
            fid = self._fetcher(u)
            fn = None
            if fid is not None and live:
                land = m.get("land") or [int(spot[0]), int(spot[1]), int(spot[2])]
                at = [land[0] + 0.5 + 3.5 * math.cos(u.get("yaw", 0.0)), land[1] + 0.01, land[2] + 0.5 + 3.5 * math.sin(u.get("yaw", 0.0))]
                rec = mgr.load_record(fid)
                if rec is not None:
                    rec.setdefault("hollow", {})["task"] = {"k": "fetch", "target": nid, "ufo": u["id"]}
                    mgr._write(rec)
                sm = mgr.index.get(fid)
                if sm is not None:
                    sm["pos"] = [_r(v, 2) for v in at]
                    sm["pos_valid"] = True
                fn = self.H.activate(fid, at)
            if fn is None:
                self._fail(u, "nobody to fetch her")
                return dtc
            fn.d.setdefault("hollow", {})["task"] = {"k": "fetch", "target": nid, "ufo": u["id"]}
            if fid not in u["out"]:
                u["out"].append(fid)
            m["fetch"] = {"by": fid, "t0": _r(now, 1), "give_up": None}
            self._log(u, "A harrow-ship set down and sent %s in after %s." % (self.H.name_of(fid), self.H.name_of(nid)))
            return 0.0
        fid = f.get("by")
        fn = mgr.active.get(fid) if fid else None
        if not live:
            # the player went away while the crew was out: the rest is reckoned
            if nid and nid not in u["cargo"] and nid not in mgr.active and self._still_ok(u, nid) and random.random() < 0.4:
                hive = self._hive(u)
                if takeable_id(mgr, nid) and self.H.abduct_record(hive, nid, how="ufo", by=fid or self._pilot(u)):
                    m["took"] = nid
            for x in list(u.get("out") or ()):
                self._board(u, x)
            self._home(u)
            return dtc
        n = mgr.active.get(nid) if nid else None
        if n is not None and nid not in u["cargo"] and isinstance(n.d.get("taken"), dict) and n.alive and \
                math.hypot(n.pos[0] - spot[0], n.pos[2] - spot[2]) < BOARD_R:
            self._claim(n.d, self._hive(u))
            self._aboard_victim(u, n)                   # (brought out to the ship: up the ramp into the rack)
        done = (nid in u["cargo"]) or f.get("give_up") is not None
        if fn is not None and not fn.alive:
            if fid in u["out"]:
                u["out"].remove(fid)
            if fid in u["crew"]:
                u["crew"].remove(fid)
            fn = None
            done = True
            f["give_up"] = f.get("give_up") or _r(now, 1)
        elif fn is None and fid in (u.get("out") or ()):
            self._board(u, fid)                         # (gone from the world - the player moved away: it came back aboard)
        if done and fn is not None and math.hypot(fn.pos[0] - spot[0], fn.pos[2] - spot[2]) < BOARD_R:
            self._board(u, fid)
        if done and fid not in (u.get("out") or ()):
            self._home(u)
            return dtc
        if f.get("give_up") is None and now - float(f["t0"]) > FETCH_T:
            f["give_up"] = _r(now, 1)
            if fn is not None:
                fn.d.setdefault("hollow", {})["task"] = {"k": "board", "ufo": u["id"]}
        if f.get("give_up") is not None and now - float(f["give_up"]) > BOARD_T:
            # it does not come back: the ship leaves without it (it walks home on its own)
            if fid in u["out"]:
                u["out"].remove(fid)
            if fid in u["crew"]:
                u["crew"].remove(fid)
            if fn is not None:
                fn.d.setdefault("hollow", {})["task"] = {"k": "idle"}
            self._home(u)
            return dtc
        return 0.0

    # ------------------------------------------------------------------ crew aboard and ashore
    def _board(self, u, nid):
        """A crew member comes aboard: out of the world, its record riding with the ship."""
        mgr = self.s.npcs
        task = {"k": "ufo", "ufo": u["id"]}
        n = mgr.active.get(nid)
        if n is not None:
            n.d.setdefault("hollow", {})["task"] = task
            n.pos = [u["pos"][0], u["pos"][1] - BELLY, u["pos"][2]]
            n.vel = [0.0, 0.0, 0.0]
            mgr.release(nid)
        else:
            rec = mgr.load_record(nid)
            if rec is not None:
                if isinstance(rec.get("hollow"), dict):
                    rec["hollow"]["task"] = task
                rec["pos"] = [_r(v) for v in u["pos"]]
                mgr._write(rec)
        sm = mgr.index.get(nid)
        if sm is not None:
            sm["pos"] = [_r(v, 2) for v in u["pos"]]
            sm["pos_valid"] = False
        if nid in (u.get("out") or ()):
            u["out"].remove(nid)

    def _ashore(self, nid, pos, near, task=None):
        """A crew member or a captive off the ship at pos: its record and index there (and into the world if near)."""
        mgr = self.s.npcs
        rec = mgr.load_record(nid)
        if rec is not None:
            if task is not None and isinstance(rec.get("hollow"), dict):
                rec["hollow"]["task"] = task
            rec["pos"] = [_r(v) for v in pos]
            rec.pop("beam", None)
            mgr._write(rec)
        sm = mgr.index.get(nid)
        if sm is not None:
            sm["pos"] = [_r(v, 2) for v in pos]
            sm["pos_valid"] = True
            mgr._note_loose(nid, sm["pos"])
        if near and nid not in mgr.active:
            try:
                return self.H.activate(nid, pos)
            except Exception:
                errors.report("the Hollow: off a ship into the world", who=nid)
        return mgr.active.get(nid)

    def _pad_spot(self, hive, i, crew=False):
        p = self._pad(hive)
        if crew:
            off = ((-3.5, 0.0), (3.5, 0.0), (0.0, -3.5), (0.0, 3.5))[i % 4]
        else:
            off = ((-1.5, 2.0), (1.5, 2.0), (-1.5, -2.0), (1.5, -2.0))[i % 4]
        return [p[0] + 0.5 + off[0], p[1] + 0.01, p[2] + 0.5 + off[1]]

    def _unload(self, u, live):
        """Home: the goods into the vaults, the captives off - onto the pad for a Keeper near the player, else straight
        through the intake - and the crew back to their places."""
        hive = self._hive(u)
        mgr = self.s.npcs
        now = self._now()
        pad = self._pad(hive)
        near = self._near_player(pad, 80.0)
        if u.get("haul") or u.get("haul_money"):
            try:
                self.H.deposit(hive, list(u.get("haul") or []), float(u.get("haul_money", 0.0) or 0.0), why="ufo")
            except Exception:
                errors.report("the Hollow: a ship's hold into the vaults", who=u.get("id"))
            u["haul"] = []
            u["haul_money"] = 0.0
        for i, nid in enumerate(list(u.get("cargo") or [])):
            sm = mgr.index.get(nid)
            if sm is None or not sm.get("alive") or nid in mgr.active:
                continue
            pos = self._pad_spot(hive, i)
            rec = mgr.load_record(nid)
            if rec is not None:
                tk = rec.get("taken")
                if isinstance(tk, dict):
                    tk["stage"] = "taken"
                    mgr._write(rec)
            sm["taken"] = {"hive": hive["id"], "stage": "taken"}
            sm["ax"] = "captive"
            n = self._ashore(nid, pos, near)
            if n is not None:
                self._order(hive, nid, now)
                self.pending[nid] = [hive["id"], _r(now, 1)]
            else:
                try:
                    self.H.intake_record(hive, nid)
                except Exception:
                    errors.report("the Hollow: the intake off a ship", who=nid)
        for i, nid in enumerate(list(u.get("crew") or [])):
            if nid in mgr.active:
                n = mgr.active[nid]
                n.d.setdefault("hollow", {})["task"] = {"k": "idle"}
                continue
            sm = mgr.index.get(nid)
            if sm is None or not sm.get("alive"):
                continue
            if near:
                pos = self._pad_spot(hive, i, crew=True)
            else:
                rec = mgr.load_record(nid) or {}
                hm = (rec.get("hollow") or {}).get("home")
                pos = [hm[0] + 0.5, hm[1] + 0.01, hm[2] + 0.5] if hm else self._pad_spot(hive, i, crew=True)
            self._ashore(nid, pos, near, task={"k": "idle"})
        n_c = len(u.get("cargo") or [])
        if n_c:
            self._log(u, "A harrow-ship came home to %s with %d aboard." % (hive.get("name", "its hive"), n_c))
        u["cargo"] = []

    def _order(self, hive, nid, now):
        orders = hive.setdefault("orders", [])
        if not any(o.get("id") == nid for o in orders):
            orders.append({"id": nid, "to": "maw", "why": "ufo", "t": _r(now, 1)})

    def _pending_intake(self, now):
        """Set down on the pad and nobody came for her: the hive takes her in anyway (a Keeper's work done unseen)."""
        mgr = self.s.npcs
        for nid, ent in list(self.pending.items()):
            hid, t0 = ent[0], float(ent[1])
            hive = self.H.hives.get(hid)
            sm = mgr.index.get(nid)
            if hive is None or sm is None or not sm.get("alive") or sm.get("ax") != "captive" or \
                    (sm.get("taken") or {}).get("stage") != "taken":
                self.pending.pop(nid, None)             # (a Keeper took her in - or she got away, or died)
                continue
            n = mgr.active.get(nid)
            if n is not None and (n.d.get("tether") or n.d.get("ahold") or n.d.get("crown") or n.d.get("beam")):
                continue                                # (in a Keeper's hands right now)
            ordered = any(o.get("id") == nid for o in hive.get("orders") or ())
            if now - t0 < (UNLOAD_WAIT if ordered else 3.0 * UNLOAD_WAIT):
                continue
            hive["orders"] = [o for o in hive.get("orders") or () if o.get("id") != nid]
            self.pending.pop(nid, None)
            if n is not None:
                dev = self.H.first_station(hive, n)
                if dev is not None:
                    self.H.devices.put(n, dev["id"], None, by=hive.get("cantor"), how="ufo")
            else:
                self.H.intake_record(hive, nid)

    def _follow(self, u):
        """The index places of everyone aboard follow the ship (a player who follows it sees them come off at the end)."""
        mgr = self.s.npcs
        pos = [_r(v, 2) for v in u["pos"]]
        out = set(u.get("out") or ())
        for nid in list(u.get("crew") or ()) + list(u.get("cargo") or ()):
            if nid in out or nid in mgr.active:
                continue
            sm = mgr.index.get(nid)
            if sm is not None:
                sm["pos"] = list(pos)
                sm["pos_valid"] = False

    # ------------------------------------------------------------------ ends
    def _home(self, u):
        m = u.get("mission") or {"kind": "fly", "by": None, "t0": _r(self._now(), 1)}
        m["phase"] = "home"
        u["mission"] = m
        hive = self._hive(u)
        if hive is not None:
            d = self._dock(hive, u.get("slot", 0))
            u["route"] = [[_r(u["pos"][0], 1), _r(u["pos"][2], 1)], [_r(d[0], 1), _r(d[2], 1)]]
        self._set(u, "lift")

    def _fail(self, u, why):
        m = u.get("mission") or {}
        m["fail"] = why
        u["mission"] = m
        if m.get("phase") != "home":
            self._log(u, "A harrow-ship turned home (%s)." % why)
        b = u.get("beam") or {}
        n = self.s.npcs.active.get(b.get("target")) if b.get("on") else None
        self._beam_off(u, n)
        for nid in list(u.get("out") or ()):
            n2 = self.s.npcs.active.get(nid)
            if n2 is None:
                self._board(u, nid)
        self._home(u)

    def _end(self, u):
        hive = self._hive(u)
        if hive is not None:
            u["pos"] = [_r(v) for v in self._dock(hive, u.get("slot", 0))]
        u.update({"state": "docked", "mission": None, "crew": [], "cargo": [], "out": [], "route": None, "dir": None,
                  "beam": {"on": False, "target": None, "lift": 0.0}, "t": _r(self._now(), 1), "busy_set": False})
        u["trips"] = int(u.get("trips", 0)) + 1
        self._alt(u)

    def _recover(self, u):
        """A flight that broke: home at once and put away (never left hanging in the sky)."""
        try:
            hive = self._hive(u)
            for nid in list(u.get("cargo") or []):
                if hive is not None and nid not in self.s.npcs.active:
                    self.H.intake_record(hive, nid)
            self._end(u)
        except Exception:
            u["state"] = "docked"
            u["mission"] = None

    def _orphan(self, u):
        """Its hive is gone: whoever it carried is let go where it is; the ship is left."""
        mgr = self.s.npcs
        for nid in list(u.get("cargo") or []):
            try:
                g = self._ground(u["pos"][0], u["pos"][2])
                self._ashore(nid, [u["pos"][0], g + 1.01, u["pos"][2]], False)
                self.H.escaped(nid, None, why="ufo")
            except Exception:
                errors.report("the Hollow: a ship without a hive", who=nid)
        u["cargo"] = []
        u["mission"] = None
        u["state"] = "docked"
        if not u.get("dead"):
            u["dead"] = True
            self.ships.pop(u["id"], None)

    def _bookkeep(self, u, hive):
        """The hive's missions list: the crew Reaper is out with the ship (so the Cantor sends nobody else with it)."""
        u["busy_set"] = True
        m = u.get("mission") or {}
        f = m.get("fetcher")
        if not f:
            return
        ms = hive.setdefault("missions", [])
        mine = next((x for x in ms if x.get("ship") == u["id"]), None)
        if mine is not None:
            if not mine.get("unit"):
                mine["unit"] = f
            return
        now = self._now()
        ms.append({"id": "m%du%s" % (int(now), u["id"][1:]), "kind": "ufo", "unit": f, "ship": u["id"], "tid": m.get("tid"),
                   "state": "out", "t0": _r(now, 1), "t": _r(now, 1), "cargo": []})

    # ------------------------------------------------------------------ the hum, and who saw it
    def _sounds(self, u, now):
        x, y, z = u["pos"]
        if not self._near_player(u["pos"], 300.0):
            return
        mgr = self.s.npcs
        if now - float(u.get("hum_t", -1e9)) >= HUM_EVERY:
            u["hum_t"] = _r(now, 2)
            g = self._ground(x, z)
            mgr.hear_noise((x, g + 1.5, z), 1.0, "ufo", None)
        b = u.get("beam") or {}
        if b.get("on") and now - float(u.get("bn_t", -1e9)) >= 2.0:
            u["bn_t"] = _r(now, 2)
            fr = b.get("from") or [x, y - 10.0, z]
            mgr.hear_noise((fr[0], fr[1] + 1.0, fr[2]), 1.0, "beam", None)

    def _witnesses(self, u):
        """Everyone in the world who can see the ship (a line of sight, and a range by the daylight and its lights)."""
        W = self.H.watch
        if W is None:
            return
        fn_seen = getattr(W, "on_ufo_seen", None)
        fn_beam = getattr(W, "on_beam_seen", None)
        if fn_seen is None and fn_beam is None:
            return
        mgr = self.s.npcs
        w = self.s.world
        x, y, z = u["pos"]
        day = self.s.clock.daylight()
        lights = self._lights(u)
        rng = SEE_DAY * day + (SEE_NIGHT[0] + (SEE_NIGHT[1] - SEE_NIGHT[0]) * lights) * (1.0 - day)
        b = u.get("beam") or {}
        victim = b.get("target") if b.get("on") else None
        for o in list(mgr.active.values()):
            if not o.alive or o.sleeping or o.body.unconscious or is_hollow(o) or o.id == victim:
                continue
            d = o.d
            if d.get("taken") or d.get("ahold") or d.get("display") or d.get("beam"):
                continue
            dd = math.sqrt((o.pos[0] - x) ** 2 + (o.pos[1] + 1.6 - y) ** 2 + (o.pos[2] - z) ** 2)
            if dd > rng:
                continue
            eye = (o.pos[0], o.pos[1] + 1.62, o.pos[2])
            vis = P.raycast_visibility(w, eye, (x, y - 0.5, z))
            if vis < 0.15:
                vis = P.raycast_visibility(w, eye, (x + 3.5, y, z)) if dd < 60 else 0.0
            if vis < 0.15:
                continue
            if fn_seen is not None:
                fn_seen(o, u)
            if victim and fn_beam is not None:
                fn_beam(o, u, victim)

    # ================================================================== the browser
    def _lights(self, u):
        st = u.get("state")
        if st == "docked":
            return 0.6 if u.get("mission") else 0.15
        if st == "beam":
            return 1.0
        if st in ("seek", "hover"):
            return 0.45 if self._night() else 0.7         # (dimmed while it hangs over someone in the dark)
        if st in ("landed", "unload"):
            return 0.5
        return 0.85

    def _beam_k(self, u):
        b = u.get("beam") or {}
        if not b.get("on"):
            return 0.0
        return clamp((self._now() - float(b.get("t", self._now()))) / 0.6)

    def snapshots(self, ppos):
        out = []
        for u in list(self.ships.values()):
            x, y, z = u["pos"]
            if math.hypot(x - ppos[0], z - ppos[2]) > LIVE_R:
                continue
            b = u.get("beam") or {}
            out.append({"id": u["id"], "type": "ufo", "p": [_r(x, 2), _r(y, 2), _r(z, 2)], "yaw": _r(u.get("yaw", 0.0), 3),
                        "st": u.get("state", "docked"), "beam": _r(self._beam_k(u), 2),
                        "bt": b.get("target") if b.get("on") else None, "lights": _r(self._lights(u), 2)})
        return out

    def api_list(self):
        """(Read on the HTTP thread: copies only, nothing computed from shared caches.)"""
        out = []
        for u in list(self.ships.values()):
            x, y, z = u["pos"]
            dr = u.get("dir")
            out.append({"id": u["id"], "pos": [_r(x, 1), _r(z, 1)], "state": u.get("state", "docked"),
                        "alt": _r(u.get("alt", 0.0) or 0.0, 2),
                        "beam": _r(self._beam_k(u), 2), "dir": list(dr) if dr else None})
        return out

    # ================================================================== persistence
    def to_json(self):
        return {"ships": self.ships, "pending": self.pending}

    def from_json(self, d):
        d = d if isinstance(d, dict) else {}
        ships = {}
        top = 0
        for uid, u in (d.get("ships") or {}).items():
            if not isinstance(u, dict) or u.get("id") != uid or not u.get("hive"):
                continue
            p = u.get("pos")
            if not (isinstance(p, list) and len(p) == 3):
                continue
            if u.get("state") not in STATES:
                u["state"] = "docked" if not u.get("mission") else "lift"
            if u.get("mission") is not None and not isinstance(u.get("mission"), dict):
                u["mission"] = None
            for k in ("crew", "cargo", "out", "haul"):
                if not isinstance(u.get(k), list):
                    u[k] = []
            if not isinstance(u.get("beam"), dict):
                u["beam"] = {"on": False, "target": None, "lift": 0.0}
            u.setdefault("slot", 0)
            ships[uid] = u
            try:
                top = max(top, int(uid[1:]))
            except ValueError:
                pass
        self.ships = ships
        if top:
            self.H.next_id["ufo"] = max(int(self.H.next_id.get("ufo", 1) or 1), top + 1)
        pend = d.get("pending") or {}
        self.pending = {k: [v[0], float(v[1])] for k, v in pend.items() if isinstance(v, (list, tuple)) and len(v) == 2}
