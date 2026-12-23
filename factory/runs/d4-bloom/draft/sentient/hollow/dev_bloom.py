"""The Root Bloom (docs/hollow-kinds/bloom.md): a trough-bed of bone ribs under five flasks of living glass, and the one place where a hive gets what
it grows its new machines from.

A cycle has two halves, days apart.
* The TONIC (a visit of 0.2 game hours).  A needle prick through the sleeve of her upper arm.  Over the next 48 game hours the young cells of her marrow come
  out into her blood by themselves: med.mob.t is when it was given, her `marrow` clamp((now - t) / 48 gh).  She spends them wherever the hive had her.
* The COLLECTION (4 game hours, once marrow >= 0.8).  Two lines at her inner elbows: blood out to the separator at the bed's foot and back.  The separator
  keeps the young cells (and a little plasma); at most CIRCUIT of her blood is in the lines, and all of it goes back into her on every way out (give_back).
  What it keeps sets in the first unripe flask, fed with ichor: 1 bloom a cycle.  A ripe flask is cut down into the tray (cut).

Her back aches as the marrow works (at most ACHE1).  An ache under her left ribs is the sign that she must not go on: it comes at about 1 % a collecting hour,
stops the draw at once, gives the circuit back and bars her for good.  It is one event and never a worsening (audit D9).  Never two cycles in 20 days, three in all.

State.  dev["proc"]: "fl" the five flasks (0..1, exact; st.fl shows tenths), "ripe", "want" (a tonic waits), "grow" (a paid growth waits to be started),
"s": [the woman's own record: who, mode ("tonic", "collect", "wait", "over"), given, h (hours collected), pend (hours not yet set in glass), ml (in the
circuit), ret, lines, drawing, ease_t, rib (the collecting hour her rib ache is due)].  med.mob: {t, n, last, bar}; med.draw_t: every draw stamps it.
All rates are a game hour's, in closed form over the step; the rib ache's hour is drawn once from her id, so a step's length changes nothing.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp, hash64
from . import dev_basic
from . import devices as DV
from . import economy as ECO
from . import growth as GROWTH
from . import kindspec as KS
from . import logistics as LG
from . import panel as P
from . import panel_math as PM
from .dev_cradle import (BMAX0, REGEN, blood_mark, blood_now, dev_on, f_, fresher, fx, med_of, mirror, settle, shown, sm_med,
                         stamp, tell)
from .devices import sense
from .panel import Alarm, Cos, Dial, Seq, Step, Verb
from .panel import Wd as W

GH = KS.GAME_HOUR
DAY = KS.GAME_DAY
MOB_S = PM.BLOOM_MOB_S            # the tonic to full marrow (48 gh)
COLLECT_H = PM.BLOOM_COLLECT_S / GH          # a collection (4 gh)
TONIC_H = 0.2                     # a tonic visit
PRICK_S = 7.0                     # clock s into the visit: the bed's own thorn gives the tonic if no Wright came
READY = 0.8                       # marrow a collection needs
CYCLES, REST_D = 3, 20.0          # three cycles in all, 20 game days apart
FLASKS = 5
RIPE = 1.0 - 1e-6
CELLS_H = 0.25                    # a flask an effective collecting hour (== the row's makes: 1 a cycle)
PLASMA_H, HB_H = 0.025, 0.005     # what a collecting hour costs her
CIRCUIT, CIRCUIT_TOP, CIRCUIT_MIN = 0.07, 0.08, 0.02      # the share of her blood in the lines; the total kept under TOP when she came short of blood
FILL_S, RETURN_S = 10.0, 15.0     # clock s: the circuit fills, and runs back
RIB_H = 0.01                      # the rib ache's hazard a collecting hour
ACHE0, ACHE1 = 0.2, 0.35          # her back: as the tonic starts to work, and at full marrow
EASE_H, EASE_K = 2.0, 0.5         # "Warm her back": half the ache for two hours
TENSE_K, TENSE_BG = 0.3, 0.1      # what a full `tense` takes from the separator (the row's `reads`), and out of the world
TELL = {"mob": 0.05, "col": 0.05, "fl": 0, "sep": 0.1, "chill": 0, "wth": 0, "on": 0}


def mob_of(med):
    m = med.get("mob")
    return m if isinstance(m, dict) else {}


def marrow(med, now):
    t = mob_of(med).get("t")
    return 0.0 if t is None else clamp((now - f_(t)) / MOB_S)


def eligible(med, now):
    """May she be given a tonic: not barred, not mobilising, fewer than three cycles, 20 days since the last."""
    m = mob_of(med)
    last = m.get("last")
    return (not m.get("bar") and m.get("t") is None and f_(m.get("n")) < CYCLES
            and (last is None or now - f_(last) >= REST_D * DAY))


def visit(med, now):
    """What this bed would do with her now: "collect", "tonic", or "wait" (nothing: she is sent on)."""
    if mob_of(med).get("bar"):
        return "wait"
    if marrow(med, now) >= READY:
        return "collect"
    return "tonic" if eligible(med, now) else "wait"


def give(med, now):
    m = mob_of(med)
    med["mob"] = {"t": round(now, 1), "n": int(f_(m.get("n"))), "last": m.get("last"), "bar": bool(m.get("bar"))}
    med["draw_t"] = round(now, 1)


def close(med, now, bar=False):
    """Her cycle is over, however it ended: nothing mobilises any more, and it counts."""
    m = mob_of(med)
    if m.get("t") is None and not bar:
        return False
    med["mob"] = {"t": None, "n": int(f_(m.get("n"))) + (0 if m.get("t") is None else 1), "last": round(now, 1),
                  "bar": bool(m.get("bar")) or bar}
    return True


def rib_hour(nid, med):
    """The collecting hour at which her ribs would ache this cycle (exponential, RIB_H an hour): one draw a cycle, hers."""
    u = random.Random(hash64(str(nid), "bloom:rib", int(f_(mob_of(med).get("n"))))).random()
    return -math.log(max(1e-12, 1.0 - u)) / RIB_H


@DV.register
@dev_basic.from_spec
class Bloom(DV.Kind):
    kind = "bloom"

    def body_at(self, dev, slot, n=None):
        """On her back in the trough, over the anchor's cell and the foot bar's: head toward the facing, feet away from it (a woman
        lying faces up with her head along her yaw, 0.71 of her height before her origin and her soles 0.3 behind it)."""
        a = dev["a"]
        dx, dz = DV.DIRS[int(dev.get("f", 0)) & 3]
        k = 0.5 + 0.2065 * dev_basic._h(n)
        return [a[0] + 0.5 - dx * k, a[1] + 0.5, a[2] + 0.5 - dz * k], DV.yaw_of(dev.get("f", 0))

    def st0(self, dev):
        return {"on": True, "mob": 0.0, "col": 0.0, "fl": [0.0] * FLASKS, "sep": 0.0, "chill": 0, "wth": -1}

    # ------------------------------------------------------------------------------------------------- its records
    def proc(self, dev):
        p = dev.get("proc")
        if not isinstance(p, dict):
            p = dev["proc"] = {}
        fl = p.get("fl")
        if not isinstance(fl, list) or len(fl) != FLASKS:
            p["fl"] = [0.0] * FLASKS
        for k, v in (("ripe", 0), ("want", False), ("grow", False)):
            p.setdefault(k, v)
        if not isinstance(p.get("s"), list) or not p["s"] or not isinstance(p["s"][0], dict):
            p["s"] = [self.fresh()]
        return p

    @staticmethod
    def fresh(who=None, mode="wait", now=0.0):
        return {"who": who, "mode": mode, "t": round(now, 1), "given": False, "h": 0.0, "pend": 0.0, "ml": 0.0, "ml0": 0.0,
                "ret": False, "lines": mode == "collect", "drawing": mode == "collect", "ease_t": None, "rib": 1e9, "ached": 0.0,
                "base": 0.0}

    def rec(self, dev, nid, med, now):
        """Her record in this bed, begun afresh when she is new to it (put in, or found in it out of the world)."""
        p = self.proc(dev)
        s = p["s"][0]
        if s.get("who") != nid:
            s = p["s"][0] = self.fresh(nid, visit(med, now), now)
            p["want"] = s["mode"] == "tonic"
            if s["mode"] == "collect":
                s["rib"] = rib_hour(nid, med)
                med["draw_t"] = round(now, 1)
        return s

    def place(self, dev, med=None, now=0.0):
        """The same for reading, never written to: with her med, what the bed will do with a woman it has not worked on yet."""
        s, nid = P._place(dev, 0), (dev.get("occ") or [None])[0]
        if med is not None and nid and (not s or s.get("who") != nid):
            return dict(self.fresh(nid, visit(med, now), now), rib=1e9)
        return s if s else self.fresh()

    def mine(self, H, dev, slot):
        """Her record for a player's verb: (record, med, the woman in the world or None, now)."""
        nid, now = dev["occ"][slot or 0], H.now()
        n = H.s.npcs.active.get(nid)
        med = self.med_for(H, nid, n)
        return self.rec(dev, nid, med, now), med, n, now

    def med_for(self, H, nid, n):
        return med_of(n) if n is not None else sm_med(H.s.npcs.index.setdefault(nid, {}))

    # ------------------------------------------------------------------------------------------------- the one formula
    def drive(self, hive, dev):
        """The separator's speed before her own part in it: the clamp x the deck's power; 0 when it cannot turn."""
        if not ECO.running(dev) or not dev_on(dev):
            return 0.0
        return f_(P.dial(dev, "clamp"), 1.0) * PM.power_f(P.power_at(hive, dev))

    def speed(self, hive, dev, ah):
        """The collection's rate (1: the hive's own): x (1 - 0.3 tense)."""
        return self.drive(hive, dev) * (1.0 - TENSE_K * clamp(KS.will(ah, "tense", TENSE_BG)))

    def ache_now(self, s, med, now):
        """How much her back aches (0..ACHE1)."""
        if s["mode"] not in ("collect", "tonic") or (s["mode"] == "tonic" and not s["given"]):
            return 0.0
        a = ACHE0 + (ACHE1 - ACHE0) * marrow(med, now)
        return a * (EASE_K if s["ease_t"] is not None and now < s["ease_t"] else 1.0)

    def step(self, H, hive, dev, s, med, loss, bmax, dtc, now, ah):
        """dtc clock seconds of whatever is under way: (her blood out of her, ml - negative: given back -, event words)."""
        out, ev = 0.0, []
        if s["ret"]:
            back = min(s["ml"], max(1.0, s["ml0"]) * dtc / RETURN_S)
            s["ml"] = round(s["ml"] - back, 4)
            if s["ml"] < 1.0:
                back, s["ml"] = back + s["ml"], 0.0
            return -back, ev
        if s["mode"] != "collect" or not s["drawing"]:
            return out, ev
        v = self.speed(hive, dev, ah)
        if v <= 0:                                           # (stopped, frosted or dark: what is in the lines runs home by itself)
            back = min(s["ml"], CIRCUIT * bmax * dtc / RETURN_S)
            s["ml"] = round(s["ml"] - back, 4)
            return -back, ev
        want = clamp(CIRCUIT_TOP - loss + s["ml"] / bmax, CIRCUIT_MIN, CIRCUIT) * bmax
        fill = min(CIRCUIT * bmax * dtc / FILL_S, max(0.0, want - s["ml"]))
        s["ml"] = round(s["ml"] + fill, 4)
        out += fill
        h = min(dtc / GH, COLLECT_H - s["h"], s["rib"] - s["h"])
        h = max(0.0, h)
        s["h"] = round(s["h"] + h, 6)
        s["pend"] = round(s["pend"] + h * v, 7)
        med["plasma"] = round(clamp(f_(med.get("plasma")) + PLASMA_H * h * v), 6)
        med["hb"] = round(clamp(f_(med.get("hb")) + HB_H * h * v), 6)
        if s["h"] >= s["rib"] - 1e-6 and s["rib"] < COLLECT_H:
            ev.append("ribs")
            self.over(H, hive, dev, s, med, now, bar=True)
            out -= s["ml"]
            s["ml"] = 0.0
        elif s["h"] >= COLLECT_H - 1e-6:
            self.over(H, hive, dev, s, med, now)
            s["ret"], s["ml0"] = True, s["ml"]
        return out, ev

    def over(self, H, hive, dev, s, med, now, bar=False):
        """Her part is done (collected, cancelled, or stopped by the ache): the cycle closed, the bed asks nothing more of her."""
        close(med, now, bar)
        s["mode"], s["drawing"] = "over", False
        self.proc(dev)["want"] = False
        n = H.s.npcs.active.get(s["who"])
        if n is not None and isinstance(n.d.get("ahold"), dict):
            n.d["ahold"]["done"] = True
        DV.lower_end(H, s["who"], now + RETURN_S)
        if bar:
            H.devices.log(dev, "barred", 2)

    # ------------------------------------------------------------------------------------------------- in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        med = med_of(n)
        self.proc(dev)["s"][0]["who"] = None                 # (a new visit, the same woman or another)
        s = self.rec(dev, n.id, med, now)
        part = DV.body_part(n.body, "back") or {}
        s["base"] = f_(part.get("pain"))
        ah.pop("done", None)
        mirror(n, med, now)
        self.show(hive, dev, s, med, now, ah)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if not n.alive or not n.d.get("ahold"):
            return []
        med, b = med_of(n), n.body
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        s = self.rec(dev, n.id, med, now)
        dtc = max(0.0, f_(dtc))
        out, ev = self.step(H, hive, dev, s, med, b.blood_loss, max(1.0, b.blood_max), dtc, now, ah)
        b.blood = min(b.blood_max, b.blood - out)
        for k in ("tonic_ev", "flask_ev"):
            if ah.pop(k, None):
                ev.append(k[:-3])
        self.back(b, s, self.ache_now(s, med, now))
        mirror(n, med, now)
        self.show(hive, dev, s, med, now, ah)
        tell(H, dev, TELL)
        return ev

    def back(self, b, s, level):
        """The ache in her back, kept at `level`: raised, or let down when it was the bed's own; never below what she came with."""
        p = DV.body_part(b, "back")
        if p is None:
            return
        cur, mine = f_(p.get("pain")), f_(s.get("ached"))
        if cur < level or (mine > 0 and cur <= mine + 1e-3):
            p["pain"] = round(max(level, min(cur, f_(s.get("base")))), 4)
        s["ached"] = round(level, 4)

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her body is failing: the circuit runs back into her and nothing is drawn."""
        if not n.alive or not n.d.get("ahold"):
            return []
        med = med_of(n)
        s = self.rec(dev, n.id, med, now)
        self.return_all(H, s, n, now)
        self.back(n.body, s, 0.0)
        mirror(n, med, now)
        st = dev["st"]
        st["col"] = st["sep"] = 0.0
        tell(H, dev, TELL)
        return []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        settle(H, n, now, dtc)

    # ------------------------------------------------------------------------------------------------- out of it
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med = sm_med(sm)
        dtc = max(0.0, f_(dtc))
        s = self.rec(dev, nid, med, now - dtc)
        bmax = max(1000.0, f_(med.get("bmax"), BMAX0))
        loss = blood_now(med, now - dtc) or 0.0
        out, _ = self.step(H, hive, dev, s, med, loss, bmax, dtc, now, None)
        blood_mark(med, max(0.0, loss + out / bmax - REGEN * dtc / GH), now)
        stamp(med, now)
        self.show(hive, dev, s, med, now, None)

    def show(self, hive, dev, s, med, now, ah):
        st = dev["st"]
        st["mob"] = round(marrow(med, now), 3)
        v = self.speed(hive, dev, ah) if s["mode"] == "collect" and s["drawing"] and not s["ret"] else 0.0
        st["col"] = round(clamp(v), 3)
        st["sep"] = round(clamp(v if v > 0 else 0.3 if s["ret"] and s["ml"] > 0 else 0.0), 3)

    # ------------------------------------------------------------------------------------------------- the bed itself
    def eco_units(self, hive, dev, res, occ):
        """It works only while cells are coming: 1 then (the ichor by the clamp), else 0."""
        s = self.place(dev)
        on = s["mode"] == "collect" and s["drawing"] and not s["ret"] and ECO.running(dev) and any(o and not o["failing"] for o in occ)
        return (f_(P.dial(dev, "clamp"), 1.0) if res == "ichor" else 1.0) if on else 0.0

    def work(self, H, hive, dev, dtc, now):
        p, st = self.proc(dev), dev["st"]
        nid = (dev.get("occ") or [None])[0]
        s = p["s"][0]
        if not nid:
            st["mob"] = st["col"] = st["sep"] = 0.0
            p["want"] = False
        elif p["want"] and s["who"] == nid and not s["ret"] and now - f_(s["t"], now) >= PRICK_S:
            self.prick(H, dev, nid, now)                     # (no Wright came: the bed's own thorn)
        if s["pend"] > 0:
            self.set_cells(H, hive, dev, p, CELLS_H * s["pend"] * ECO._rest_rate(dev) if ECO.is_v2(hive) else CELLS_H * s["pend"])
            s["pend"] = 0.0
        self.shelf(dev, p)
        self.growths(H, hive, dev, p)
        return shown(dev, TELL)

    def set_cells(self, H, hive, dev, p, q):
        """q flasks' worth of cells set in glass: the first unripe flask first, what is over in the next."""
        fl = p["fl"]
        for i in range(FLASKS):
            if q <= 0:
                break
            if fl[i] >= RIPE:
                continue
            add = min(q, 1.0 - fl[i])
            q -= add
            fl[i] = round(fl[i] + add, 7)
            if dev["st"].get("wth") == i and fl[i] >= 0.5:
                dev["st"]["wth"] = -1
            if fl[i] >= RIPE:
                fl[i] = 1.0
                H.devices.log(dev, "ripe")
                n = H.s.npcs.active.get((dev.get("occ") or [None])[0])
                if n is not None and isinstance(n.d.get("ahold"), dict):
                    n.d["ahold"]["flask_ev"] = True

    def shelf(self, dev, p):
        p["ripe"] = sum(1 for v in p["fl"] if v >= RIPE)
        dev["st"]["fl"] = [math.floor(v * 10.0 + 1e-6) / 10.0 for v in p["fl"]]        # (a new list: `shown` compares it)

    def growths(self, H, hive, dev, p):
        """What the flasks are for: a paid growth waiting for a hand (`grow`), and one finished since (the log)."""
        q = ((hive.get("eco") or {}).get("growth") or {}).get("queue") or ()
        p["grow"] = any(isinstance(e, dict) and e.get("paid") and e.get("t0") is None for e in q)
        grown = hive.get("grown") or ()
        if p.get("seen") is not None and len(grown) > p["seen"] and isinstance(grown[-1], dict):
            k = str(grown[-1].get("kind"))
            H.devices.log(dev, "grown", kind=KS.SPECS[k]["name"] if k in KS.SPECS else k)
        p["seen"] = len(grown)

    # ------------------------------------------------------------------------------------------------- the hive's hands
    def prick(self, H, dev, nid, now):
        p = self.proc(dev)
        n = H.s.npcs.active.get(nid)
        med = self.med_for(H, nid, n)
        s = self.rec(dev, nid, med, now)
        if s["mode"] != "tonic" or s["given"] or s["ret"]:      # (once someone lets her out, nothing more is given)
            return False
        give(med, now)
        if n is not None:
            stamp(med, now)
            sense(n.body, "l_upper_arm", "pain", 0.2)
            if isinstance(n.d.get("ahold"), dict):
                n.d["ahold"]["tonic_ev"] = True
        s["given"], p["want"] = True, False
        return True

    def tonic(self, H, hive, dev, by=None, now=None):
        """The Wright's chore: the tonic given at the bed's service point."""
        nid = (dev.get("occ") or [None])[0]
        if not nid or not DV.hive_hand(H, hive, by):
            return False
        return self.prick(H, dev, nid, H.now() if now is None else now)

    def cut(self, H, hive, dev, by=None, now=None):
        """The Wright's chore: one ripe flask cut down into the tray (none while the tray is full)."""
        p = self.proc(dev)
        i = next((k for k, v in enumerate(p["fl"]) if v >= RIPE), None)
        room = KS.spec("bloom")["tray"]["bloom"] - f_((dev.get("tray") or {}).get("bloom"))
        if i is None or room < 1.0 - 1e-6 or not DV.hive_hand(H, hive, by):
            return False
        LG.put(hive, "bloom", 1.0, dev)
        self.take_down(H, dev, i)
        return True

    def take_down(self, H, dev, i):
        p = self.proc(dev)
        p["fl"][i] = 0.0
        self.shelf(dev, p)
        a = dev["a"]
        pos = [a[0] + 0.5, a[1] + 2.2, a[2] + 0.5]
        fx(H, {"t": "fx", "kind": "hollow_flask", "pos": pos, "k": "bloom"}, pos)

    def grow(self, H, hive, dev, by=None, now=None):
        """The Wright's chore: the first paid growth started at its alcove."""
        if not DV.hive_hand(H, hive, by):
            return False
        ok = GROWTH.grow_start(H, hive, dev, by=by, now=now)
        self.growths(H, hive, dev, self.proc(dev))
        return ok

    def restart(self, H, hive, dev, by=None, push=True):
        if not DV.hive_hand(H, hive, by) or ECO.running(dev) or not ECO.resume(dev, by, hive):
            return False
        dev["st"]["chill"] = 0
        if push:
            H.devices.touch(dev, now=True)
        return True

    # ------------------------------------------------------------------------------------------------- her way out
    def return_all(self, H, s, n, now):
        """The circuit's blood back into her at once, wherever she is.  The ml given back."""
        ml = f_(s.get("ml"))
        s["ml"] = 0.0
        if ml <= 0:
            return 0.0
        if n is not None:
            n.body.blood = min(n.body.blood_max, n.body.blood + ml)
        else:
            med = self.med_for(H, s["who"], None)
            loss = blood_now(med, now)
            if loss is not None:
                blood_mark(med, max(0.0, loss - ml / max(1000.0, f_(med.get("bmax"), BMAX0))), now)
                stamp(med, now)
        return ml

    def give_back(self, H, hive, dev, slot, nid, n):
        s = self.place(dev)
        if s.get("who") != nid:
            return 0.0
        ml = self.return_all(H, s, n, H.now())
        if n is not None:
            self.back(n.body, s, 0.0)                       # (the ache is the bed's: it ends here, D9)
        s["drawing"] = False
        return ml

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        p = self.proc(dev)
        s = p["s"][0]
        # (moved on by the hive she keeps mobilising; out any other way, or taken out in mid-collection, her cycle is over)
        if s.get("who") == nid and (how != "transfer" or (s["mode"] == "collect" and s["h"] > 0)):
            close(self.med_for(H, nid, n), H.now())
        p["s"][0] = dict(self.fresh(), pend=s.get("pend", 0.0))          # (cells already drawn still set)
        p["want"] = False
        st = dev["st"]
        st["mob"] = st["col"] = st["sep"] = 0.0

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        s = self.place(dev)
        if s.get("who") != nid:
            return
        if s["mode"] == "collect":
            med = self.med_for(H, nid, n)
            if s["drawing"] and not s["ret"]:                 # (the clock's last few seconds, short of a tick)
                self.step(H, hive, dev, s, med, CIRCUIT_TOP, BMAX0, min(5.0, max(0.0, COLLECT_H - s["h"]) * GH), now, (n.d.get("ahold") if n is not None else None))
            if s["mode"] == "collect":
                self.over(H, hive, dev, s, med, now)
                s["ret"], s["ml0"] = True, s["ml"]
        elif s["mode"] == "tonic" and not s["given"]:
            self.prick(H, dev, nid, now)

    def emergency(self, H, hive, dev, slot):
        s = self.mine(H, dev, slot)[0] if (dev.get("occ") or [None])[0] else self.proc(dev)["s"][0]
        H.devices.give_back(hive, dev, slot, "override")
        s.update(drawing=False, ret=False, lines=False)

    def safe_circuit(self, dev, slot=None):
        return self.place(dev)["ml"] <= 1.0

    # ------------------------------------------------------------------------------------------------- what the panel reads
    def session_s(self, H, hive, dev, slot, med):
        return (COLLECT_H if visit(med or {}, H.now()) == "collect" else TONIC_H) * GH

    def exposure(self, H, hive, dev, slot, n, sm):
        """Up to her exit: the plasma it will still take, at the hive's rate with no resistance of hers, and the ache."""
        med = med_of(n) if n is not None else ((sm or {}).get("med") or {})
        now = H.now()
        s = self.place(dev, med, now)
        bmax = n.body.blood_max if n is not None else f_(med.get("bmax"), BMAX0)
        h = 0.0
        if s["mode"] == "collect" and s["drawing"] and not s["ret"]:
            h = min(COLLECT_H - s["h"], P.horizon_s(H, hive, dev, slot, self, n, sm) / GH)
        ml = PLASMA_H * 0.55 * bmax / 1.7 * max(0.0, h) * self.drive(hive, dev)
        # (the ache at the most this visit can bring: it is the bed's, and climbs with her marrow whatever a hand does)
        ache = ACHE1 * (EASE_K if s["ease_t"] is not None and now < s["ease_t"] else 1.0) if s["mode"] in ("collect", "tonic") else 0.0
        return {"plasma_ml": ml, "ache": ache}

    def vals(self, H, hive, dev, slot, n, sm):
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        now, p = H.now(), dev.get("proc") or {}
        s = self.place(dev, med, now)
        mob, fl = mob_of(med), p.get("fl") or [0.0] * FLASKS
        held = bool((dev.get("occ") or [None])[0])
        coll = held and s["mode"] == "collect" and s["drawing"] and not s["ret"]
        t0 = mob.get("t")
        if not held:
            phase = "empty"
        elif mob.get("bar"):
            phase = "barred"
        elif s["ret"] and s["ml"] > 0:
            phase = "returning"
        elif coll:
            phase = "collecting, hour %d of %d" % (min(int(COLLECT_H), int(s["h"]) + 1), int(COLLECT_H))
        elif t0 is not None:
            phase = "mobilising, day %d of 2" % min(2, 1 + int((now - f_(t0)) / DAY))
        else:
            phase = "resting"
        gp = ((hive.get("eco") or {}).get("growth") or {}).get("plan")
        return {"phase": phase, "collecting": coll, "ache": round(self.ache_now(s, med, now), 3) if held else 0.0,
                "eased": s["ease_t"] is not None and now < s["ease_t"], "mobbing": held and t0 is not None,
                "curve": PM.bloom_curve(t0, now) if held and t0 is not None else {"pts": [], "now": 0.0, "v": 0.0},
                "yield": round(clamp(CELLS_H * s["h"] * self.drive(hive, dev)), 3) if held else 0.0,
                "ml": round(s["ml"], 1), "lines": bool(s["lines"]), "ret": bool(s["ret"]),
                "back": 1.0 - clamp(s["ml"] / max(1.0, s["ml0"])) if s["ret"] else 0.0,
                "cycles": "%d of %d" % (int(f_(mob.get("n"))), CYCLES), "ripe": sum(1 for v in fl if v >= RIPE),
                "growing": any(v > 0 for v in fl), "f0": fl[0], "f1": fl[1], "f2": fl[2], "f3": fl[3], "f4": fl[4],
                "plan": (gp or {}).get("text") or "next: nothing planned", "glass": "frosted" if dev["st"].get("chill") else "clear"}

    def vitals(self, H, dev, slot, n, sm):
        s = self.place(dev)
        return {"circuit_ml": int(round(s["ml"])), "collected_h": round(s["h"], 2)}

    def snap(self, H, dev, slot, n, ah):
        return {"mob": round(clamp(f_(dev["st"].get("mob"))), 2), "col": round(clamp(f_(dev["st"].get("col"))), 2)}

    # ------------------------------------------------------------------------------------------------- the player's verbs
    def do_ease(self, H, hive, dev, slot, arg, by, conn):
        s, med, n, now = self.mine(H, dev, slot)
        s["ease_t"] = round(now + EASE_H * GH, 1)
        if n is not None:
            part = DV.body_part(n.body, "back") or {}
            self.back(n.body, s, min(f_(part.get("pain")), self.ache_now(s, med, now)))      # (only ever down)

    def do_cancel(self, H, hive, dev, slot, arg, by, conn):
        s, med, _, now = self.mine(H, dev, slot)
        self.over(H, hive, dev, s, med, now)
        s["ret"], s["ml0"] = s["ml"] > 0, s["ml"]
        dev["st"]["mob"] = dev["st"]["col"] = 0.0

    def do_wither(self, H, hive, dev, slot, arg, by, conn):
        """(The panel's buttons carry no index: the flask that is worth the most to the hive.)"""
        p = self.proc(dev)
        i = max(range(FLASKS), key=lambda k: (p["fl"][k], -k))
        if p["fl"][i] <= 0:
            return "No flask grows."
        p["fl"][i] = round(max(0.0, p["fl"][i] - 0.5), 7)
        dev["st"]["wth"] = i
        self.shelf(dev, p)

    def do_chill(self, H, hive, dev, slot, arg, by, conn):
        p, s = self.proc(dev), self.proc(dev)["s"][0]
        p["fl"] = [0.0] * FLASKS
        self.shelf(dev, p)
        dev["st"]["chill"] = 1
        dev["st"]["col"] = dev["st"]["sep"] = 0.0
        s["pend"] = 0.0

    def do_flask(self, H, hive, dev, slot, arg, by, conn):
        p = self.proc(dev)
        if not isinstance(arg, int) or isinstance(arg, bool) or not 0 <= arg < FLASKS or p["fl"][arg] < RIPE:
            return "No flask is ripe."
        self.take_down(H, dev, arg)
        return P.Done(items=[{"k": "bloom_flask", "n": 1}])

    def do_ret(self, H, hive, dev, slot, arg, by, conn):
        s = self.mine(H, dev, slot)[0]
        s.update(ret=True, drawing=False, ml0=s["ml"])
        dev["st"]["col"] = 0.0

    def do_withdraw(self, H, hive, dev, slot, arg, by, conn):
        self.mine(H, dev, slot)[0].update(lines=False, drawing=False)

    # ------------------------------------------------------------------------------------------------- her mind
    def scores(self, c, d, cm, now):
        """The bed holds little of her: she lies and looks up.  The ache pulls at her, the flasks at the curious."""
        mob = f_(c["st"].get("mob"))
        fl = max([f_(v) for v in c["st"].get("fl") or ()] or [0.0])
        wave = max(0.0, math.sin(now / 9.0))                 # (it comes and goes; the ribs of the trough do their part before the tonic does)
        return {"ache": 0.2 + 0.4 * mob + 0.45 * wave + 0.3 * c["pain"] + 0.2 * c["tired"] - 0.25 * c["will"],
                "watch": d["watch"] + 0.2 + 0.35 * fl, "struggle": d["resist"] + 0.1 * c["Ag"] - 0.25 * mob}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        w = n.d.get("hollow_where")
        if f_(c["st"].get("mob")) > 0.3:
            n.mind.approach("discomfort", 0.2 + 0.2 * f_(c["st"].get("mob")), 0.03, None, "a deep ache all along my back", w, now)
        if max([f_(v) for v in c["st"].get("fl") or ()] or [0.0]) > 0.4:
            n.mind.approach("anxiety", 0.35, 0.01, None, "that white branching over my head, and nobody saying what it is for", w, now)

    def body_text(self, n, now):
        med = n.d.get("med") or {}
        m = marrow(med, now)
        if f_((n.d.get("ahold") or {}).get("col")) > 0 or m >= READY:
            return "Your back aches deep and slow, and two lines at your elbows carry your blood down past your feet and home again."
        return "There is a slow ache starting in your back." if m > 0.05 else "Your arm is sore through the sleeve where the needle went in."

    # ================================================================================================= the table
    controls = P.Controls(
        head=[W.readout("phase", "Cycle", rows=[("phase", "Cycle", "fn:phase")], scope="slot")],
        tabs={
            "held": [
                W.curve("mob", "Young cells in her blood", src="fn:curve", xhi=52, yhi=1, xunit="h", scope="slot",
                        marks=[(48, "full", 0)], tip="Two days after the tonic they are ready to be collected."),
                W.meter("ache", "Ache in her back", src="fn:ache", scope="slot", lo=0, hi=0.4,
                        marks=[(ACHE0, "eased", 0), (ACHE1, "the most it asks", 2)]),
                W.meter("yield", "Set in glass this time", src="fn:yield", scope="slot", lo=0, hi=1),
                W.readout("line", "Her circuit", rows=[("ml", "Blood in the lines, ml", "fn:ml"), ("cycles", "Cycles of her", "fn:cycles")], scope="slot"),
                W.seq("out")],
            "machine": [
                W.bars("flasks", "The flasks", items=[("f%d" % i, "Flask %d" % (i + 1), "fn:f%d" % i) for i in range(FLASKS)],
                       tip="A flask at 1 is ripe: a Wright cuts it down."),
                W.readout("glass", "The glass", rows=[("glass", "The glass", "fn:glass"), ("ripe", "Ripe", "fn:ripe")]),
                W.tray("flask", "Ripe for cutting", src=lambda c: [{"i": i, "k": "bloom_flask", "label": "Flask %d" % (i + 1), "n": 1}
                                                                   for i in range(FLASKS) if c.v["f%d" % i] >= RIPE]),
                W.gauge("sep", "The separator", src="st.sep", lo=0, hi=1), W.dial("clamp")],
            "hive": [W.readout("plan", "What it will grow", rows=[("plan", "Planned", "fn:plan")]),
                     W.meter("bank", "Bloom in the vaults", src="stock.bloom", lo=0, hi=5, dec=0, marks=[(3, "a machine's worth", 0)])]},
        dials=[Dial("clamp", "Draw clamp", unit="x", hive=1.0, lim=0.3, step=0.05, dir=-1, tip="Slower lines, less taken. She is let up at the same hour.")],
        verbs=[
            Verb("ease", "care", on="slot", label="Warm her back", cd=EASE_H * GH, when=lambda c: None if c.v["ache"] > 0.1 else "She feels no ache."),
            Verb("cancel", "care", on="slot", label="Cancel the cycle", when=lambda c: None if c.v["mobbing"] else "Nothing to cancel."),
            Verb("wither", "sabotage", label="Wither the fullest flask", tip="Half of what is set in it dies.",
                 alarm=Alarm(found=0.03), effect="stock_spoil:bloom:flask", when=lambda c: None if c.v["growing"] else "No flask grows."),
            Verb("chill", "sabotage", label="Chill the glass", alarm=Alarm(found=0.05), effect="stop",
                 when=lambda c: None if c.v["growing"] else "Nothing to chill."),
            Verb("flask", "loot", label="Take a ripe flask", gives=("bloom_flask", 1), alarm=Alarm(found=0.03), effect="take:bloom_flask:1", when=lambda c: None if c.v["ripe"] else "No flask is ripe."),
            Verb("ret", "release", on="slot", label="Return the circuit",
                 when=lambda c: "It is running back." if c.v["ret"] and c.v["ml"] > 1 else None if c.v["ml"] > 1 else "The circuit is empty."),
            Verb("withdraw", "release", on="slot", label="Withdraw the lines", hold=1.0,
                 when=lambda c: "Return the circuit first." if c.v["ml"] > 1 else None if c.v["lines"] else "The lines are out."),
            Verb("free", "release", on="slot", label="Release her", fx="free", when=lambda c: "Withdraw the lines first." if c.v["lines"] else None)],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
            Step("ret", done=lambda v: v["ml"] <= 1.0, run=lambda v: v["ret"] and v["ml"] > 1.0, prog=lambda v: v["back"]),
            Step("withdraw", done=lambda v: not v["lines"], ready=lambda v: v["ml"] <= 1.0, why="Return the circuit first."),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["lines"], why="Withdraw the lines first.")])],
        override="Spring the trough", overload=True, hive_verbs=("restart", "retune"),
        toll={"collecting": "fn:collecting", "ache": "fn:ache"},
        cos=[Cos("flask", "color", "Flask glass", "#9fe0a0"), Cos("coral", "color", "Coral", "#f0ece0")],
        presets={"Hive": {}, "Blood-root": {"flask": "#e08080", "coral": "#f8e0d8"}},
        logs={"ripe": "A flask ripened", "grown": "Grown: {kind}", "barred": "An ache under the ribs: she is barred"},
        exposure=("plasma_ml", "ache"), procedure=("st.col",))
