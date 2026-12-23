"""The Mind's-Eye Lathe (docs/hollow-kinds/mindseye.md; Vesisk-Ithe, "the slate that imagines for us").

The Hollow copies; it cannot imagine.  A woman reclines before a leaning pane of clouded resin on which three fragments of a
machine glow - the machine the hive is short of.  Whiskers rest on the skin at her temples (they never pierce it) and draw what
her mind completes.  A stolen tool on the shelf beside her is her reference, and a design wears one out.

Everything is moved in work(), in closed form, for a woman in the world and one out of it alike (one second or a game day at a
time: the same numbers):

* The drawing: 0.15 of a design a game hour x (0.5 + med.grade.mind) x (1 + 0.3 crafting) x how bright the slab is x the hive's
  own rate (rhythm, power, tools).  It is eco study.designs_p (a player's smear empties it); at 1 a slate drops into the tray, and
  while the tray is full the finished drawing waits on the slab and nothing more is asked of her.
* The false line: she may draw wrong on purpose (will flag `flaw`).  The false share of each drawing is summed (proc.bend); when a
  slate drops, that share is the chance that the plan is a false one: eco growth.flaws gets it, and the machine built from it
  faults days later (growth.py).  Never a harm to anyone.
* The headache: 0.12 a game hour of drawing x the slab's glare, never past 0.35, falling 0.1 an hour whenever nothing is drawn.
  It is kept with her place (proc.s) and laid on her head by tick, or by catch_up when she comes back into the world.
* Quiet: `rest` dims the slab for a game hour; lifted whiskers creep back after one.  Neither moves her session's end: three
  game hours after she was laid here she is let up, whatever was drawn.  Under a quarter of her strength nothing is asked of
  her at all until she is rested (proc.s.worn): the row's stop.
* No hand of the player's ever sets her to work again: whatever it does (a smear, a slate taken, a rest, a dial), she is drawn
  from at no moment at which she would not have been without it.  proc.s.free_t is when the drawing would have stopped by itself
  (the plan whole, the tray full), kept current by work(); an act nails it down as proc.s.till, and past it the slab stays dim
  until she is let up.  The next woman starts afresh.
* The shelf: a Drone's `tools` chore lays a tool there (paid for: worn before the hoard is touched again, proc.ref); with a bare
  shelf the belts pass tools straight from the hoard, and with no tool at all there is nothing to draw from.
"""
import math

from ..core import errors
from ..core.rng import clamp, hash64
from . import background as BG
from . import cantor as CANTOR
from . import devices as DV
from . import economy as ECO
from . import growth as GR
from . import kindspec as KS
from . import logistics as LG
from . import panel as P
from . import panel_text as T
from .dev_basic import from_spec
from .dev_cradle import f_, has_caste, med_of, shown, unseen
from .devices import Kind, hive_hand, register
from .kspec.mindseye import ROW
from .panel import Alarm, ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

GH = ECO.GAME_HOUR
RATE = 0.15                               # a design's share a game hour, and the tool's it wears (the row says 0.0: _finish and _draw book both)
SESSION_H = ROW["session"]["cap_h"]
ACHE, ACHE_CAP = ROW["med"]["body.head_pain"]["in"], ROW["med"]["body.head_pain"]["cap"]
ACHE_EASE = 0.1                           # what an unasked head loses a game hour (Body.tick's own pace)
COOL = 0.08                               # what a cool cloth takes off it
QUIET_S = GH                              # a rest, and how long lifted whiskers stay up
SMEAR_S = 20.0                            # clock seconds the smear shows
GLARE_DRAW = 0.4                          # what of the drawing goes with the slab's light
CRAFT_K = 0.3
SHELF_MAX, HIST_MAX, FLAWS_MAX = 4, 6, 8
UNSEEN_H = {c["job"]: c["unseen_h"] for c in ROW["chores"]}
STEPS = ROW["st"]
SHELF_KEYS = ("iron_axe", "iron_pickaxe", "iron_shovel", "iron_hoe", "fishing_rod", "compass", "lantern_item", "spyglass",
              "pocket_watch")
FRESH = {"nid": None, "ache": 0.0, "wh_t": 0.0, "craft": 0.0, "drawn": 0.0, "worn": 0, "free_t": None, "till": None}
WORN, RESTED = ROW["stops"][0][0][2], 0.3   # her strength: under the one nothing is asked of her, until the other
ASKS = 1e-9                               # a tool an hour the ledger is asked for: only so that it says whether the hoard has any (sat)
WHAT_S = 5.0                              # clock seconds between two looks at what the hive wants drawn


def ache_over(ache, stop_h, work_h, idle_h, rise):
    """Her headache after stop_h quiet hours, work_h of drawing at `rise` an hour and idle_h more with nothing to draw: THE rule,
    for work() and exposure() both."""
    a = max(0.0, ache - ACHE_EASE * stop_h)
    a = max(a, min(ACHE_CAP, a + rise * work_h)) if rise > 0 else max(0.0, a - ACHE_EASE * work_h)
    return max(0.0, a - ACHE_EASE * idle_h)


def num(x, dflt=None):
    """A clock time out of a record, or dflt (a save may hold anything)."""
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) else dflt


def words(x):
    """The names in a record's list, junk left out."""
    return [k for k in x if isinstance(k, str) and k] if isinstance(x, list) else []


def subject(pr):
    """What the slab shows: {"k", "dev"}, or {}."""
    w = pr.get("what")
    return w if isinstance(w, dict) and isinstance(w.get("k"), str) else {}


def designs(pr):
    """The designs she and the others drew, junk left out."""
    h = pr.get("hist")
    return [x for x in h if isinstance(x, dict) and isinstance(x.get("k"), (str, type(None)))
            and isinstance(x.get("by"), (str, type(None)))] if isinstance(h, list) else []


def tool_word(key):
    return str(key or "").replace("_item", "").replace("_", " ")


@register
@from_spec
class Mindseye(Kind):
    kind = "mindseye"

    def st0(self, dev):
        return {"on": True, "des": 0.0, "rest": 0, "smear": 0, "tools": 0, "kind": 0, "tray": 0}

    # ------------------------------------------------------------------------------------------------ its records
    def look(self, dev):
        """Her place's record, for reading (a copy with defaults)."""
        s = (dev.get("proc") or {}).get("s")
        return dict(FRESH, **(s[0] if isinstance(s, list) and s and isinstance(s[0], dict) else {}))

    def place(self, dev):
        """... for writing; a new woman gets a new one."""
        pr = dev.setdefault("proc", {})
        nid = (dev.get("occ") or [None])[0]
        s = pr.get("s")
        if not (isinstance(s, list) and s and isinstance(s[0], dict)) or s[0].get("nid") != nid:
            s = pr["s"] = [dict(FRESH, nid=nid)]
        for k, v in FRESH.items():
            s[0].setdefault(k, v)                       # (an older save's record)
        return s[0]

    def glare(self, dev):
        v = f_((dev.get("p") or {}).get("glare"), 1.0)
        return clamp(v, 0.4, 1.0)

    def quiet_left(self, dev, now):
        """Clock seconds until something is asked of her again (a rest, lifted whiskers)."""
        return max(0.0, f_((dev.get("proc") or {}).get("rest_t")) - now, f_(self.look(dev)["wh_t"]) - now)

    def last_t(self, H, dev):
        """When the drawing ends for the woman in it, whatever is on the slab: her session's end, or sooner the time she would have
        been done without the player's hand (till).  None with nobody there or no end.  THE rule: the drawing, the ledger's tools,
        the panel and the lamp all go by it."""
        nid = (dev.get("occ") or [None])[0]
        if not nid:
            return None
        t = [x for x in (P.end_of(H.s.npcs.active.get(nid), H.s.npcs.index.get(nid)), num(self.look(dev)["till"])) if x is not None]
        return min(t) if t else None

    def spent(self, H, dev, now):
        """Past that time: nothing more is asked of this woman, though she may lie here until a unit lets her up."""
        t = self.last_t(H, dev)
        return t is not None and now >= t

    def _spare(self, H, hive, dev):
        """Before any act of the player's that could move the drawing: it may end sooner for her, never later (and it has ended now
        if the plan waits whole)."""
        if (dev.get("occ") or [None])[0]:
            p = self.place(dev)
            t = [x for x in (num(p.get("till")), num(p.get("free_t")), H.now() if self.blocked(hive, dev) else None) if x is not None]
            p["till"] = min(t) if t else None

    def _works(self, H, hive, dev):
        """Is she being drawn from now?  proc.works: the flag the panel's monitor holds every act of the player's to."""
        now, p = H.now(), self.look(dev)
        w = bool((dev.get("occ") or [None])[0]) and ECO.running(dev) and ECO.rate(hive, dev) > 0 and not p["worn"] and \
            self.quiet_left(dev, now) <= 0 and not self.spent(H, dev, now) and not self.blocked(hive, dev)
        dev.setdefault("proc", {})["works"] = w
        return w

    def blocked(self, hive, dev):
        """A finished drawing waits: the tray holds a slate already."""
        return f_((dev.get("tray") or {}).get("designs")) >= 1.0 and ECO.study(hive, "designs_p") >= 1.0 - 1e-9

    # ------------------------------------------------------------------------------------------------ the rates
    def wits(self, dev, occ):
        """What the woman in it is worth to a drawing: (0.5 + mind) x (1 + 0.3 crafting) x the slab's light."""
        for o in occ or ():
            if o and not o.get("failing"):
                g = (o.get("med") or {}).get("grade")
                mind = clamp(f_(g.get("mind"), 0.5)) if isinstance(g, dict) else 0.5
                return (0.5 + mind) * (1.0 + CRAFT_K * clamp(f_(self.look(dev)["craft"]))) * \
                    (1.0 - GLARE_DRAW * (1.0 - self.glare(dev)))
        return 0.0

    def eco_units(self, hive, dev, res, occ):
        """The ledger's workers for the design it makes (the tool it wears is paid for by _draw)."""
        pr = dev.get("proc") or {}
        if not ECO.running(dev) or pr.get("quiet") or pr.get("spent") or self.look(dev)["worn"] or self.blocked(hive, dev):
            return 0.0
        return self.wits(dev, occ)

    def effort(self, hive, dev):
        """The share of the hive's pace the slab really runs at, 0..1."""
        return clamp(ECO.rate(hive, dev) / max(0.6, f_(dev.get("mx"), 1.0))) if ECO.running(dev) else 0.0

    def false_share(self, H, nid):
        """How much of what she draws now is wrong on purpose, 0..1."""
        n = H.s.npcs.active.get(nid)
        ah = n.d.get("ahold") if n is not None else None
        if ah is not None and ah.get("flaw") is not None:
            return clamp(f_(ah.get("flaw")))
        return KS.will(None, "flaw", 0.05)

    # ------------------------------------------------------------------------------------------------ her hold
    def body_at(self, dev, slot, n=None):
        """On the chair's seat, 0.55 m up and a hand's breadth back of the anchor's middle (kind_mindseye.js seats)."""
        a, (dx, dz) = dev["a"], DV.DIRS[int(dev.get("f", 0)) & 3]
        return [a[0] + 0.5 - 0.1 * dx, a[1] + 0.55, a[2] + 0.5 - 0.1 * dz], DV.yaw_of(dev.get("f", 0))

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        for k in ("s", "spent"):
            dev.setdefault("proc", {}).pop(k, None)
        self._craft(self.place(dev), n)
        self._pend(dev)
        ah.update(seen=self._counts(dev))

    def _craft(self, p, n):
        """Her hands' skill, with her place: read whenever she is in the world (the index keeps no skills: a woman the hive has
        only on its list counts as unskilled until she is seen)."""
        p["craft"] = round(clamp(f_((getattr(n, "skills", None) or {}).get("crafting"))), 3)

    def _worn(self, H, p, nid):
        """The row's stop, kept with her place: too weak to be drawn from, until she is rested.  Out of the world: as weak as she
        was when she was last seen."""
        n = H.s.npcs.active.get(nid) if nid else None
        e = getattr(n.body, "energy", 1.0) if n is not None else ((H.s.npcs.index.get(nid) or {}).get("needs") or {}).get("energy") if nid else 1.0
        e = num(e, 1.0)
        p["worn"] = 1 if e < WORN else 0 if e >= RESTED else 1 if p.get("worn") else 0
        return p["worn"]

    def _counts(self, dev):
        pr = dev.get("proc") or {}
        return [int(f_(pr.get(k))) for k in ("n_line", "n", "n_rest", "n_smear", "n_dark")]

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        p = self.place(dev)
        self._craft(p, n)
        a = f_(p["ache"])
        if a > 0:
            DV.ache(n.body, "head", a)
        was, is_ = ah.get("seen"), self._counts(dev)
        ah["seen"] = is_
        if not isinstance(was, list) or len(was) != len(is_):
            return []
        return [w for w, x, y in zip(("line", "slate", "rest", "smear", "dark"), was, is_) if y > x]

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        Kind.catch_up(self, H, hive, dev, slot, n, ah, dtc, now)
        p = self.place(dev)
        self._craft(p, n)
        a = f_(p["ache"])
        if a > 0:
            DV.ache(n.body, "head", a)

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        """Nothing here: her headache is her place's, and work() moves it (catch_up lays it on her when she is back)."""

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        for k in ("s", "spent"):
            (dev.get("proc") or {}).pop(k, None)

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        CANTOR.note(hive, nid, "best", kind=self.kind, now=now)

    # ------------------------------------------------------------------------------------------------ the device
    def work(self, H, hive, dev, dtc, now):
        if not ECO.is_v2(hive) or dtc <= 0:
            return False
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        h, on = dtc / GH, ECO.running(dev)
        occ = BG.occ_of(H, dev)
        lst = occ.get(dev["id"]) or [] if isinstance(occ, dict) else occ
        nid = (dev.get("occ") or [None])[0]
        p = self.place(dev)
        worn, wits, hive_x = self._worn(H, p, nid), self.wits(dev, lst), ECO.rate(hive, dev)
        rate = RATE * wits * hive_x if on and not worn else 0.0                        # (a design's share an hour of drawing)
        stop = min(h, max(0.0, self.quiet_left(dev, now - dtc) / GH))
        if num(pr.get("g")) is not None and abs(pr["g"] - self.glare(dev)) > 1e-9:
            self._spare(H, hive, dev)                                                 # (the dial was turned)
        pr["g"] = self.glare(dev)
        last = self.last_t(H, dev)
        till = clamp((last - (now - dtc)) / GH, 0.0, h) if last is not None else h     # (past her session's end nothing is asked)
        drawn = 0.0
        if rate > 0:
            prog, room = ECO.study(hive, "designs_p"), max(0.0, 1.0 - f_((dev.get("tray") or {}).get("designs")))
            drawn = min(max(0.0, till - stop), max(0.0, (1.0 - prog + (1.0 if room >= 1.0 else 0.0)) / rate), self._tools(hive, pr) / rate)
            self._draw(H, hive, dev, pr, nid, rate * drawn, room >= 1.0, now)
        if nid:
            rise = ACHE * self.glare(dev) * self.effort(hive, dev) if rate > 0 else 0.0
            p["ache"] = ache_over(f_(p["ache"]), stop, drawn, h - stop - drawn, rise)
            p["drawn"] = f_(p.get("drawn")) + rate * drawn
        self._chores(H, hive, dev, pr, st, nid, now, dtc)
        self._subject(hive, pr, now)
        quiet, spent = self.quiet_left(dev, now) > 0, self.spent(H, dev, now)
        if nid:                     # when the drawing will stop by itself, as things stand (at the hive's full pace, if it stands still now)
            pace = rate or RATE * wits * max(1.0, f_(dev.get("mx"), 1.0))
            left = 1.0 - ECO.study(hive, "designs_p") + (0.0 if f_((dev.get("tray") or {}).get("designs")) >= 1.0 else 1.0)
            p["free_t"] = now + self.quiet_left(dev, now) + max(0.0, left) / pace * GH if pace > 0 else None
        # what the tile shows
        pr["quiet"], pr["spent"] = quiet, spent
        self._works(H, hive, dev)
        st["des"] = round(ECO.study(hive, "designs_p"), 3)
        st["rest"] = 1 if quiet or spent or worn else round(0.5 * (1.0 - self.glare(dev)) / 0.6, 2)
        st["smear"] = 1 if now - f_(pr.get("smear_t"), -1e9) < SMEAR_S else 0
        st["tools"] = words(pr.get("shelf"))[-SHELF_MAX:] or 0
        st["kind"] = subject(pr).get("k") or 0
        self._tray_shown(dev)
        return shown(dev, STEPS)

    def _tray_shown(self, dev):
        """The whole slates in the tray, for the browser (it never sees dev["tray"])."""
        dev.setdefault("st", {})["tray"] = 1 if f_((dev.get("tray") or {}).get("designs")) >= 1.0 - 1e-9 else 0

    def _tools(self, hive, pr):
        """How much of a tool there is to draw from: the shelf's, and what the hoard can spare."""
        return clamp(f_(pr.get("ref"))) + max(0.0, ECO.stock_of(hive, "tools") - ECO.reserve_of(hive, "tools"))

    def _pend(self, dev):
        """The ledger's settle takes no tools for the Lathe: it charges whole beats, and she may have been drawn from for a part of one
        (an end, a rest).  _draw pays for exactly what was drawn; the settle only says whether the hoard has any."""
        dev["pend"] = {"tools": 0.0 if f_((dev.get("proc") or {}).get("ref")) > 0 else ASKS}

    def _draw(self, H, hive, dev, pr, nid, q, room, now):
        """q of a design drawn: the false share summed, the tool worn (the shelf's first, then the hoard's, by the belts), a slate
        dropped at the end of each drawing."""
        if q <= 0:
            return
        false = self.false_share(H, nid)
        ref = f_(pr.get("ref"))
        pr["ref"] = ref - q if ref - q >= 1e-6 else 0.0
        ECO.draw(hive, "tools", max(0.0, q - ref))
        while q > 1e-12:
            prog = ECO.study(hive, "designs_p")
            step = min(q, 1.0 - prog)
            pr["bend"] = f_(pr.get("bend")) + step * false
            new = ECO.learn(hive, "designs_p", step)
            if int(new * 4.0 + 1e-6) > int(prog * 4.0 + 1e-6) and new < 1.0 - 1e-6:
                pr["n_line"] = int(f_(pr.get("n_line"))) + 1
            q -= step
            if new < 1.0 - 1e-6 or not room:
                break
            room = self._finish(H, hive, dev, pr, nid, now)

    def _finish(self, H, hive, dev, pr, nid, now):
        """A drawing done: the slate into the tray, its flaw (if it is a false one) into the growth's list."""
        LG.put(hive, "designs", 1.0, dev)
        ECO.learn(hive, "designs_p", -1.0)
        k = pr["n"] = int(f_(pr.get("n"))) + 1
        roll = (hash64(int(f_(hive.get("seed"))), "mindseye:flaw", str(dev.get("id")), k) & 0xffffff) / float(0x1000000)
        by = pr["bent"] if isinstance(pr.get("bent"), str) else nid                   # (a line the player led astray is his, not hers)
        flaw = None
        if by and roll < f_(pr.get("bend")):
            g = hive["eco"]["growth"].setdefault("flaws", [])
            if len(g) < FLAWS_MAX:
                flaw = {"by": by, "t": round(now, 1), "n": "%s:%d" % (dev.get("id"), k)}
                g.append(flaw)
        pr["false"] = flaw["n"] if flaw else None                                     # (the slate now in the tray: which flaw is its own)
        what = subject(pr)
        pr["hist"] = (designs(pr) + [{"k": what.get("k"), "by": nid, "t": round(now, 1)}])[-HIST_MAX:]
        pr["bend"], pr["bent"], pr["what"], pr["what_t"] = 0.0, None, self._next(hive), round(now, 1)
        self._log(H, dev, "design", what=KS.SPECS[what["k"]]["label"] if what.get("k") in KS.SPECS else "a machine")
        return f_((dev.get("tray") or {}).get("designs")) < 1.0

    def _subject(self, hive, pr, now):
        """The slab follows the hive's wants: an upgrade or a growth newly planned changes the fragments at any time (what is drawn
        then goes to that); what it merely misses most, only before the first line."""
        t = num(pr.get("what_t"))
        if subject(pr) and t is not None and 0.0 <= now - t < WHAT_S:
            return
        pr["what_t"] = round(now, 1)
        new, was = self._next(hive), subject(pr)
        if new is not None and (not was or new.get("plan") or ECO.study(hive, "designs_p") < 0.02):
            pr["what"] = new

    def _next(self, hive):
        """The machine the slab shows her: the planned upgrade's, the next growth's, else the hive's worst bottleneck."""
        try:
            v = GR.view(hive)
            for u in v.get("up") or ():
                d = (hive.get("devices") or {}).get(u.get("dev"))
                if d is not None:
                    return {"k": d.get("kind"), "dev": d.get("id"), "plan": 1}
            for e in v.get("queue") or ():
                if e.get("kind") and not e.get("paid"):
                    return {"k": e["kind"], "dev": None, "plan": 1}
            b = GR._bottleneck_kind(hive) if "need" in hive["eco"]["growth"] else None
            if b and b[0] > 0:
                return {"k": b[1], "dev": None}
            own = sorted({d.get("kind") for d in (hive.get("devices") or {}).values() if KS.live(d.get("kind"))} - {self.kind})
            return {"k": own[int(f_(hive.get("seed"))) % len(own)] if own else self.kind, "dev": None}     # (it lacks nothing)
        except Exception:
            errors.report("the Mind's-Eye Lathe: what to draw", who=(hive or {}).get("id"))
            return None

    def _target(self, hive):
        """The device a finished design would go into: the planned upgrade, else the busiest of the kind drawn last."""
        for u in hive["eco"]["growth"].get("up") or ():
            d = (hive.get("devices") or {}).get(u.get("dev"))
            if d is not None and not d.get("broken") and int(f_(d.get("up"))) < GR.UP_MAX:
                return d
        return None

    def _chores(self, H, hive, dev, pr, st, nid, now, dtc):
        """What the chores' rules read, and the restart and the shelf done unseen."""
        pr["plan"] = 1 if ECO.stock_of(hive, "designs") >= 1.0 and self._target(hive) is not None else 0
        pr["ref"] = clamp(f_(pr.get("ref")))
        if ECO.running(dev) or dev.get("broken"):
            pr.pop("halt_t", None)
        else:
            t0 = pr["halt_t"] = num(pr.get("halt_t"), round(now - dtc, 1))
            if now - t0 >= UNSEEN_H["restart"] * GH and unseen(H, dev) and has_caste(H, hive, "wright"):
                self.restart(H, hive, dev, "hive", push=False)
        if not nid or pr["ref"] > 0:
            pr.pop("bare_t", None)
        else:
            pr["bare_t"] = num(pr.get("bare_t"), round(now - dtc, 1))
            due = pr["bare_t"] + UNSEEN_H["tools"] * GH
            if now >= due and unseen(H, dev) and has_caste(H, hive, "drone") and LG.take(hive, "tools", 1, "lathe") >= 1:
                self.stock_shelf(H, hive, dev, "hive")
        self._pend(dev)

    def _log(self, H, dev, key, **params):
        D = getattr(H, "devices", None)
        if D is not None and hasattr(D, "log"):
            D.log(dev, key, 0, **params)

    # ------------------------------------------------------------------------------------------------ the hive's hands
    def _hand(self, H, hive, dev, by, fn):
        try:
            if not hive_hand(H, hive, by) or dev.get("broken"):
                return False
            return bool(fn())
        except Exception:
            errors.report("the Mind's-Eye Lathe: a chore", who=(dev or {}).get("id"))
            return False

    def restart(self, H, hive, dev, by=None, push=True):
        def go():
            if ECO.running(dev):
                return False
            ECO.resume(dev, by, hive=hive)
            (dev.get("proc") or {}).pop("halt_t", None)
            if push:
                H.devices.touch(dev, now=True)
            return True
        return self._hand(H, hive, dev, by, go)

    def stock_shelf(self, H, hive, dev, by=None):
        """A Drone lays a stolen tool on the reference shelf (its needs paid)."""
        def go():
            pr = dev.setdefault("proc", {})
            if f_(pr.get("ref")) > 0:
                return False
            k = pr["n_tool"] = int(f_(pr.get("n_tool"))) + 1
            pr["ref"] = 1.0
            pr["shelf"] = (words(pr.get("shelf")) + [SHELF_KEYS[hash64(str(dev.get("id")), k) % len(SHELF_KEYS)]])[-SHELF_MAX:]
            dev.setdefault("st", {})["tools"] = list(pr["shelf"])
            self._pend(dev)
            H.devices.touch(dev)
            return True
        return self._hand(H, hive, dev, by, go)

    def apply(self, H, hive, dev, by=None):
        """A Wright reads a finished slate off the slab and works it into the device it was drawn for (needs paid)."""
        def go():
            d = self._target(hive)
            ok = d is not None and GR.upgrade(H, hive, d, by, H.now())
            if ok:
                dev.setdefault("proc", {})["plan"] = 0
                self._log(H, dev, "applied", what=KS.SPECS[d["kind"]]["label"] if d.get("kind") in KS.SPECS else "a machine")
            return ok
        return self._hand(H, hive, dev, by, go)

    # ------------------------------------------------------------------------------------------------ the panel's hooks
    def exposure(self, H, hive, dev, slot, n, sm):
        """Her headache at the end of the horizon, as things stand: drawn from until the plan is whole and the tray full (free_t), or
        until the time an act of the player's nailed down (till); 0 more while nothing can be asked of her."""
        now, p = H.now(), self.look(dev)
        secs = P.horizon_s(H, hive, dev, slot, self, n, sm) / GH
        stop = min(secs, self.quiet_left(dev, now) / GH)
        ends = [x for x in (num(p["till"]), num(p["free_t"])) if x is not None]
        work = clamp((min(ends) - now) / GH - stop, 0.0, secs - stop) if ends else secs - stop
        rise = ACHE * self.glare(dev) * self.effort(hive, dev)
        if p["worn"]:
            work = 0.0
        self._works(H, hive, dev)           # (the monitor asks for this first and for the procedure's flag after it: the flag as of now)
        return {"head": ache_over(f_(p["ache"]), stop, work, secs - stop - work, rise)}

    def lamp(self, H, hive, dev):
        return "resting" if any(dev.get("occ") or ()) and ECO.running(dev) and (
            self.quiet_left(dev, H.now()) > 0 or self.look(dev)["worn"] or self.spent(H, dev, H.now())) else None

    def snap(self, H, dev, slot, n, ah):
        """wh: the whiskers at her temples (lifted only by a hand: in a rest they lie still where they are); rs: the slab asks nothing of
        her; fl: a line of the drawing bends (she draws false: whoever watches can see it)."""
        st = dev.get("st") or {}
        return {"wh": 0 if f_(self.look(dev)["wh_t"]) > H.now() else 1, "rs": 1 if f_(st.get("rest")) >= 1 or not ECO.running(dev) else 0,
                "fl": 1 if f_(ah.get("flaw")) > 0.4 else 0}

    _SLOW = {}                          # device id -> (time, history's length, the lists): the panel asks several times a pass

    def _slow(self, H, hive, dev, pr, v2, now):
        """The panel's hive-wide lists, looked up at most once a second a device."""
        key, nh = (id(H), dev.get("id")), len(designs(pr))
        was = self._SLOW.get(key)
        if was is not None and 0.0 <= now - was[0] < 1.0 and was[1] == nh:
            return was[2]
        view = GR.view(hive) if v2 else {}
        devs = hive.get("devices") or {}

        def dname(d):
            return KS.SPECS[d["kind"]]["label"] if d and d.get("kind") in KS.SPECS else "a machine"
        ups = [{"what": dname(d), "deck": str(int(f_(d.get("deck"), 1))), "step": "%d of %d" % (int(f_(d.get("up"))), GR.UP_MAX)}
               for d in devs.values() if int(f_(d.get("up"))) > 0][:8]
        queue = [{"what": dname(devs.get(u.get("dev"))), "how": "an upgrade", "at": "waits for a slate"} for u in view.get("up") or ()]
        queue += [{"what": KS.SPECS[e["kind"]]["label"] if e.get("kind") in KS.SPECS else "a machine", "how": "a growth",
                   "at": "%d %%" % round(100 * f_(e.get("gr"))) if e.get("started") else "paid for" if e.get("paid") else "short of goods"}
                  for e in view.get("queue") or ()]
        hist = [{"what": KS.SPECS[x["k"]]["label"] if x.get("k") in KS.SPECS else "a machine",
                 "who": P._txt(H.name_of(x["by"])) if x.get("by") else "-", "when": T.ago_words(now - f_(x.get("t"), now))}
                for x in reversed(designs(pr))]
        out = {"queue": queue[:8], "ups": ups, "hist": hist, "hoard": "%d in the hoard" % (int(LG.stock_items(hive, "tools")) if v2 else 0)}
        if len(self._SLOW) > 64:
            self._SLOW.clear()
        self._SLOW[key] = (now, nh, out)
        return out

    def _curve(self, p, now, hrs, stop, rise):
        """Her headache over the hours left to her, as exposure() reckons it."""
        ends = [x for x in (num(p["till"]), num(p["free_t"])) if x is not None]
        top = max(0.0, (min(ends) - now) / GH - stop) if ends else hrs
        pts = []
        for i in range(7):
            t = hrs * i / 6.0
            q = min(t, stop)
            w = min(t - q, top)
            pts.append([round(t, 2), round(ache_over(f_(p["ache"]), q, w, t - q - w, rise), 3)])
        return pts

    def vals(self, H, hive, dev, slot, n, sm):
        now, st, pr, p = H.now(), dev.get("st") or {}, dev.get("proc") or {}, self.look(dev)
        nid = (dev.get("occ") or [None])[0]
        on, v2 = ECO.running(dev), ECO.is_v2(hive)
        des = ECO.study(hive, "designs_p") if v2 else 0.0
        left = self.quiet_left(dev, now)
        lst = [{"med": (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}, "failing": False}] if nid else []
        speed = ECO.rate(hive, dev) if v2 and on else 0.0
        eff = clamp(speed / max(0.6, f_(dev.get("mx"), 1.0)))
        full, worn, spent = v2 and self.blocked(hive, dev), bool(nid and p["worn"]), self.spent(H, dev, now)
        pace = RATE * self.wits(dev, lst) * speed if v2 and on and left <= 0 and not full and not worn and not spent else 0.0
        rise = ACHE * self.glare(dev) * eff if pace > 0 else 0.0
        tray = int(f_((dev.get("tray") or {}).get("designs")))
        wh = bool(nid) and f_(p["wh_t"]) <= now
        what = subject(pr)
        kn = KS.SPECS[what["k"]]["label"] if what.get("k") in KS.SPECS else None
        end = P.end_of(n, sm) if nid else None
        hrs = clamp((end - now) / GH, 0.0, SESSION_H) if end is not None and end == end and end < 1e300 else 0.0
        ache = f_(p["ache"])
        part = DV.body_part(n.body, "head") if n is not None else None
        head = max(ache, clamp(f_(part.get("pain")))) if part is not None else ache       # (in the world: her own head, whatever hurt it)
        shelf = words(pr.get("shelf"))[-SHELF_MAX:]
        ref = f_(pr.get("ref"))
        slow = self._slow(H, hive, dev, pr, v2, now)
        stage = ("the fragments wait" if des < 0.02 else "the first lines" if des < 0.25 else "the bones of it" if des < 0.5 else
                 "how it moves" if des < 0.75 else "the last joints" if des < 1.0 else "whole, and waiting for the tray")
        if not nid:
            doing = "The slab waits. Nobody is here to think for it."
        elif not on:
            doing = "The slab is dead. Nothing is asked of her."
        elif left > 0:
            doing = "The slab is dim. Nothing is asked of her for now."
        elif worn:
            doing = "She is worn out, and the slab has gone dim. Nothing is asked of her until she is rested."
        elif spent:
            doing = "Nothing more is asked of her. The slab stays dim until she is let up."
        elif full:
            doing = "The plan is whole and the tray is full. Nothing more is asked of her."
        elif pace <= 0:
            doing = "The fragments glow, but there is nothing on the shelf to draw from."
        else:
            doing = "Her mind closes the gaps; the whiskers draw what it closes them with."
        return {
            "head": head, "wh": wh, "resting": left > 0 or not nid or pace <= 0, "rate": round(rise / ACHE, 3),
            "quiet": left > 0, "idle": worn or spent, "quiet_h": T.held_words(left) if left > 0 else "-", "halted": not on, "des": des, "tray_n": tray,
            "what": ("an upgrade for the %s" % kn if what.get("dev") else "a plan for the %s" % kn) if kn else "nothing yet",
            "stage": stage, "doing": doing, "pace": round(pace, 3),
            "done_in": T.held_words((1.0 - des) / pace * GH) if pace > 0 else "not at this rate",
            "bends": bool(pr.get("bent")),
            "lines": [round(clamp(des * 8 - i), 2) for i in range(8)],
            "w_mind": round(clamp(f_(((lst[0]["med"].get("grade") or {}) if lst else {}).get("mind"), 0.5 if lst else 0.0)), 2),
            "w_craft": round(clamp(f_(p["craft"])), 2), "w_light": round(self.glare(dev), 2), "w_hive": round(eff, 2),
            "aches": {"pts": self._curve(p, now, hrs, left / GH, 0.0 if worn or not on else ACHE * self.glare(dev) * eff), "now": 0},
            "wave": {"hz": 0.9 if pace > 0 and wh else 0.0, "amp": 0.6 if pace > 0 and wh else 0.05, "ph0": 0.0},
            "face": {"brow": round(clamp(head / ACHE_CAP), 2), "eyes": 0.3 if left > 0 or worn or spent else 0.75, "mouth": 0.2},
            "whisk": "rest" if wh else "up", "slab": "dead" if not on else "dim" if left > 0 or worn or spent else "whole" if full else
            "lit" if pace > 0 else "bare" if nid else "waits",
            "train": {"e": {"see": eff if pace > 0 else 0.0, "think": 1.0 if pace > 0 else 0.0, "ink": round(clamp(pace / RATE), 2),
                            "drop": 1.0 if tray else 0.0, "ref": 1.0 if pace > 0 else 0.0},
                      "n": {"shelf": 0 if ref > 0 or pace > 0 else 1, "slab": 2 if not on else 0}},
            "shelf": [1.0 if i < len(shelf) - 1 else ref for i in range(len(shelf))] + [0.0] * (SHELF_MAX - len(shelf)),
            "tool": tool_word(shelf[-1]) if shelf and ref > 0 else "the hoard, by the belts" if pace > 0 else "nothing", "wear": "%d %% left in it" % round(100 * ref) if ref > 0 else "-",
            "hoard": slow["hoard"],
            "has_tool": ref > 0 and bool(shelf), "queue": slow["queue"], "ups": slow["ups"], "hist": slow["hist"],
            "tray": [{"i": 0, "k": "design_slate", "label": "Design Slate", "n": tray}] if tray else [],
            "slates": tray + (int(ECO.stock_of(hive, "designs")) if v2 else 0),
            "worth": "A false line is in it." if pr.get("bent") else "Nobody has touched it."}

    # ------------------------------------------------------------------------------------------------ the verbs
    def _count(self, dev, key):
        pr = dev.setdefault("proc", {})
        pr[key] = int(f_(pr.get(key))) + 1
        return pr

    def _quiet_now(self, H, dev):
        dev["proc"]["quiet"] = True
        dev.setdefault("st", {})["rest"] = 1
        H.devices.touch(dev, now=True)

    def do_rest(self, H, hive, dev, slot, arg, by, conn):
        self._spare(H, hive, dev)
        self._count(dev, "n_rest")["rest_t"] = round(H.now() + QUIET_S, 2)
        self._quiet_now(H, dev)
        self._log(H, dev, "rest")

    def do_cool(self, H, hive, dev, slot, arg, by, conn):
        p = self.place(dev)
        p["ache"] = max(0.0, f_(p["ache"]) - COOL)
        n = H.s.npcs.active.get(p["nid"]) if p["nid"] else None
        part = DV.body_part(n.body, "head") if n is not None else None
        if part is not None:
            part["pain"] = max(0.0, f_(part.get("pain")) - COOL)

    def do_whiskers(self, H, hive, dev, slot, arg, by, conn):
        self._spare(H, hive, dev)
        self.place(dev)["wh_t"] = round(H.now() + QUIET_S, 2)
        self._count(dev, "n_rest")
        self._quiet_now(H, dev)

    def do_smear(self, H, hive, dev, slot, arg, by, conn):
        """(its effect= empties the drawing, through the economy: the one drawing of the hive, on whichever slab it is)"""
        for d in (hive.get("devices") or {}).values():
            if d.get("kind") == self.kind:
                self._spare(H, hive, d)
        pr = self._count(dev, "n_smear")
        pr["smear_t"], pr["bend"], pr["bent"] = round(H.now(), 2), 0.0, None
        dev.setdefault("st", {}).update(des=0.0, smear=1)
        H.devices.touch(dev, now=True)
        self._log(H, dev, "smear")

    def do_bend(self, H, hive, dev, slot, arg, by, conn):
        """One line of the drawing led wrong: this slate will be a false one."""
        pr = dev.setdefault("proc", {})
        pr["bend"], pr["bent"] = 1.0, str(by or "a stranger")                         # (whose hand: never put down to her)
        return P.Done("One line goes where it should not. It looks right. It is not.")

    def do_root(self, H, hive, dev, slot, arg, by, conn):
        """(its effect= is the stop; a Wright's restart undoes it)"""
        self._spare(H, hive, dev)
        self._count(dev, "n_dark")

    def do_tool(self, H, hive, dev, slot, arg, by, conn):
        pr = dev.setdefault("proc", {})
        shelf = words(pr.get("shelf"))
        if not shelf or f_(pr.get("ref")) <= 0:
            return "Nothing on the shelf is worth taking."
        self._spare(H, hive, dev)
        key = shelf.pop()
        pr["shelf"], pr["ref"] = shelf, 0.0
        self._pend(dev)
        dev.setdefault("st", {})["tools"] = shelf or 0
        H.devices.touch(dev, now=True)
        return P.Done("You take back the %s." % tool_word(key), items=[{"k": key, "n": 1}])

    def do_slate(self, H, hive, dev, slot, arg, by, conn):
        tray = dev.setdefault("tray", {})
        if f_(tray.get("designs")) < 1.0:
            return "No finished slate."
        self._spare(H, hive, dev)
        tray["designs"] = round(f_(tray["designs"]) - 1.0, 6)
        self._tray_shown(dev)
        H.devices.touch(dev, now=True)
        pr, g = dev.setdefault("proc", {}), hive["eco"]["growth"]
        if pr.get("false"):                                                           # (a false slate takes its flaw with it)
            g["flaws"] = [x for x in g.get("flaws") or () if not (isinstance(x, dict) and x.get("n") == pr["false"])]
            pr["false"] = None
        return P.Done(items=[{"k": "design_slate", "n": 1}])

    # ================================================================================================= the table
    controls = P.Controls(
        head=[W.gauge("design", "Design", src="fn:des", lo=0, hi=1, dec=2, marks=[(1.0, "a slate drops", 0)],
                      tip="How much of the plan is on the slab. At the end of the scale a slate drops into the tray.")],
        tabs={
            "held": [
                W.section("temples", "At her temples", [
                    W.meter("headp", "Head pain", src="fn:head", lo=0, hi=0.5, marks=[(ACHE_CAP, "never past this", 2)],
                            tip="It rises while she draws, less under a dim slab, and falls whenever nothing is asked of her."),
                    W.lamp("whisk", "The whiskers", {"rest": ("Resting on her skin", 0), "up": ("Lifted away", 1)}, src="fn:whisk"),
                    W.wave("thought", "What they feel", src="fn:wave", shape="breath", scope="slot"),
                    W.face("face", "Her face", src="fn:face", scope="slot")]),
                W.curve("aches", "Her head, until she is let up", src="fn:aches", xhi=SESSION_H, yhi=0.5, xunit="h",
                        marks=[(ACHE_CAP, "never past this", 2)], scope="slot"),
                W.readout("slab", "On the slab", rows=[("what", "She draws", "fn:what"), ("stage", "So far", "fn:stage"),
                                                       ("quiet", "Quiet for", "fn:quiet_h")]),
                W.note("doing", "What is asked of her", src="fn:doing"),
                W.dial("glare"), W.seq("out"), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.section("drawing", "The drawing", [
                    W.lamp("slabl", "The slab", {"lit": ("Drawing", 0), "whole": ("Whole", 0), "waits": ("Waiting", 0), "dim": ("Dim", 1),
                                                 "bare": ("No tool to draw from", 1), "dead": ("Dead", 2)}, src="fn:slab"),
                    W.series("strokes", "Lines closed", n=8, src="fn:lines"),
                    W.readout("pace", "Its pace", rows=[("pace", "Designs an hour", "fn:pace"), ("done", "Whole in", "fn:done_in")]),
                    W.bars("wits", "What the pace is made of", items=[("mind", "Her mind", "fn:w_mind"), ("craft", "Her craft", "fn:w_craft"),
                                                                      ("light", "The slab's light", "fn:w_light"), ("hive", "The hive's share", "fn:w_hive")])
                ]),
                W.flow("train", "From a stolen tool to a slate", src="fn:train",
                       nodes=[{"id": "shelf", "label": "Shelf", "x": 0, "y": 0.8, "kind": "bone"}, {"id": "slab", "label": "Slab", "x": 0.5, "y": 0.2, "kind": "gland"},
                              {"id": "her", "label": "Her eyes", "x": 0.05, "y": 0.2, "kind": "bone"}, {"id": "whisk", "label": "Whiskers", "x": 0.5, "y": 0.8, "kind": "gland"},
                              {"id": "tray", "label": "Tray", "x": 0.95, "y": 0.5, "kind": "bone"}],
                       edges=[{"id": "ref", "a": "shelf", "b": "her", "res": "silk"}, {"id": "see", "a": "slab", "b": "her", "res": "power"},
                              {"id": "think", "a": "her", "b": "whisk", "res": "nerve"}, {"id": "ink", "a": "whisk", "b": "slab", "res": "power"},
                              {"id": "drop", "a": "slab", "b": "tray", "res": "ichor"}]),
                W.spark("grow", "The drawing, the last minute", src="fn:des", n=60, every=1.0),
                W.readout("tools", "Reference shelf", rows=[("tool", "She draws from", "fn:tool"), ("wear", "Wear", "fn:wear"), ("hoard", "Stolen tools", "fn:hoard")]),
                W.strip("shelf", "The shelf, piece by piece", n=SHELF_MAX, src="fn:shelf"),
                W.tray("slate", "The tray", src="fn:tray"),
                W.list("carries", "Her designs", cols=[("what", "Drawn for"), ("who", "By"), ("when", "When")], src="fn:hist")],
            "hive": [
                W.meter("bank", "Slates in the vaults", src="stock.designs", lo=0, hi=6, dec=0),
                W.meter("hoardm", "Stolen tools sorted", src="stock.tools", lo=0, hi=20, dec=0),
                W.list("queue", "Growth queue", cols=[("what", "Machine"), ("how", "How"), ("at", "Stands")], src="fn:queue"),
                W.list("ups", "Built from slates", cols=[("what", "Machine"), ("deck", "Deck"), ("step", "Upgrades")], src="fn:ups")],
            "tamper": [
                W.note("worth", "The line you would bend", src="fn:worth"), W.lock("frags")]},
        dials=[Dial("glare", "Dim the slab", unit="x", hive=1.0, lim=0.4, step=0.05, dir=-1,
                    tip="Less light, less headache, and a slower drawing. A Wright's service puts it back.")],
        verbs=[
            Verb("rest", "care", label="Let her rest", when=lambda c: T.WHY["empty_place"] if c.empty else "She is resting."
                 if c.v["quiet"] or c.v["halted"] else "Nothing is asked of her as it is." if c.v["idle"] else None, tip="The slab dims for a game hour. Her session ends when it would have ended."),
            Verb("cool", "care", on="slot", label="Cool her brow", cap_gh=2, hold=1.0,
                 when=lambda c: None if f_(c.v["head"]) > 0.02 else "Her head does not ache."),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "look", "breathe")),
            Verb("tap", "care", on="slot", label="Tap the armrest", fx="tap", arg=ArgSpec.keys("hope", "together", "wait")),
            Verb("whiskers", "release", on="slot", label="Lift the whiskers", when=lambda c: None if c.v["wh"] else "They are lifted already.",
                 tip="They creep back in a game hour if she is still here."),
            Verb("free", "release", on="slot", label="Open the cuffs", fx="free", when=lambda c: "Lift the whiskers first." if c.v["wh"] else None),
            Verb("smear", "sabotage", label="Smear the slate", effect="stale:designs", alarm=Alarm(found=0.05),
                 when=lambda c: None if f_(c.v["des"]) > 0 else "Nothing on the slate."),
            Verb("bend", "sabotage", label="Lead one line astray", effect="-", alarm=Alarm(found=0.03),
                 when=lambda c: "Nothing on the slate." if f_(c.v["des"]) <= 0 else "One line is wrong already." if c.v["bends"] else None),
            Verb("root", "sabotage", label="Pinch the slab's root", hold=1.5, effect="stop", alarm=Alarm(now=0.05, found=0.05, noise=("crunch", 0.4)),
                 when=lambda c: "It is dead already." if c.v["halted"] else None),
            Verb("slate", "loot", label="Take a Design Slate", alarm=Alarm(found=0.03), when=lambda c: None if c.v["tray_n"] >= 1 else "No finished slate."),
            Verb("tool", "loot", label="Take back the tool", alarm=Alarm(found=0.02),
                 when=lambda c: None if c.v["has_tool"] else "Nothing on the shelf is worth taking.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
            Step("whiskers", done=lambda v: not v["wh"]),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["wh"], why="Lift the whiskers first.")])],
        locks=[Lock("frags", "order", label="The three fragments", verb="bend", n=3,
                    ok_text="The line follows your finger.", bad_text="The line springs back.")],
        overload=True, hive_verbs=("restart", "retune", "rekey"), states={"resting": ("Resting", 1)},
        vit=("hr", "pain", "stress", "energy", "con"),
        cos=[Cos("slate", "color", "Slate glow", "#e0f0ff"), Cos("scratch", "range", "Scratching (what you hear)", 0.5, lo=0, hi=1, step=0.1)],
        presets={"Hive": {"slate": "#e0f0ff"}, "Chalk": {"slate": "#f0ece0"}, "Ember": {"slate": "#ffcf9a", "lk_hue": "#ffb36b"}},
        looks={"lk_hue": "#cfe4d8"},
        logs={"design": "A design: {what}", "applied": "A slate was built into the {what}", "rest": "The slab was dimmed", "smear": "The slab was wiped"},
        exposure=("head",), procedure=("pr.works",))

    # ------------------------------------------------------------------------------------------------ her mind
    def scores(self, c, d, cm, now):
        """Which way she goes.  The drawing pulls at a curious mind; the lie takes will and wit; the ache makes her sag."""
        st = c["st"]
        lit = st.get("on", True) and not (f_(st.get("rest")) >= 1)
        own = cm.get("lathe") if isinstance(cm.get("lathe"), dict) else {}            # (feel() puts them there: the framework's c has neither)
        ache, craft = clamp(f_(own.get("head"), c["pain"] * 3.0) / ACHE_CAP), clamp(f_(own.get("craft")))
        out = {"strain": 0.75 * ache + 0.35 * c["tired"], "endure": 0.42 + (0.25 if not lit else 0.0)}
        out["design"] = (0.42 + 0.3 * c["intellectual"] + 0.25 * c["curious"] + 0.2 * c["Cu"] - 0.35 * c["F"] - 0.2 * ache) if lit else -1.0
        out["flaw"] = (0.6 * d["resist"] + 0.4 * c["intellectual"] + 0.2 * craft - 0.25 * c["F"]) \
            if lit and f_(st.get("des")) > 0.02 else -1.0
        return out

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        w = n.d.get("hollow_where")
        head = DV.body_part(n.body, "head")
        a = f_((head or {}).get("pain"))
        cm["lathe"] = {"head": round(a, 3), "craft": round(clamp(f_((getattr(n, "skills", None) or {}).get("crafting"))), 3)}
        if a > 0.08:
            n.mind.approach("discomfort", 0.15 + 1.2 * a, 0.03, None, "the light in that slab is sitting behind my eyes", w, now)
        m = rt.get("cm")
        if m == "design":
            n.mind.approach("curiosity", 0.35, 0.02, None, "I could see how the thing went together", w, now)
        elif m == "flaw":
            n.mind.approach("pride", 0.35, 0.02, None, "I drew it wrong on purpose, and it looked right", w, now)

    def body_text(self, n, now):
        a = f_((DV.body_part(n.body, "head") or {}).get("pain"))
        if a > 0.25:
            return "Your head pounds behind the eyes; the glow of the slab leaves a stain on everything you look at."
        if a > 0.1:
            return "A headache has settled behind your eyes, and the whiskers at your temples tickle when you think."
        return "The whiskers lie on your temples as light as a cat's; your wrists are cuffed, and your mind keeps finishing the picture."
