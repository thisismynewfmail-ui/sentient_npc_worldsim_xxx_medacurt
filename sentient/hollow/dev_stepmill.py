"""The Endless Stair (economy_minds.md 3.5, 4.4; controls.md 4.3.2; client_arch.md 6.24): one drum of paddle-steps in six
segments on one axle, half sunk in its pit.  A crowned woman climbs in each of six ribbed stalls and never rises; the drum
turns the line shaft, and the line shaft turns the belts of every deck, the Carousel, the Ring and the Lavage floor.

One number drives all of it, climb(): how hard a stall's segment is climbed now, 0..1 = the drum's drag (the dial) x
(1 - 0.6 resist), nothing in a stopped stall, nothing on a jammed or dark drum.  Read by
  eco_units   torque 0.15 a climber (x tone_f x grip_f, economy_minds.md 2.7) and the waste heat, to the line shaft;
  ahead       what it takes of her (strain, energy): tick, bg and the panel's exposure, in closed form;
  work        the drum's speed st.w, eased; the brake of a jam is faster but never a jerk.
A stall stops when her body is empty (energy 0.08: she slumps on the rail; driven up again at 0.35), when the player stops
it, or eased by the framework's floor.  Only the hive's own hand starts anything (unjam, restart), and never under a woman
whose crown is off.  The trap rule (audit F6): the jam is offered with women on the stair because a jammed stall counts as
still - crown and free work at once on a jammed drum, and nobody's session is ever lengthened (tests/kinds/stepmill.py).
"""
import math
import random

from ..core import errors
from ..core.rng import clamp
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from .dev_basic import from_spec
from .dev_cradle import f_, has_caste, med_of, shown, sm_med, unseen
from .devices import DIRS, Kind, ache, hive_hand, register, yaw_of
from .panel import Alarm, ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

KIND = "stepmill"
GH = KS.GAME_HOUR
W_HIVE = 0.9                 # rad/s: the drum at the hive's setting, every climber willing
RISE_MS = 0.2                # m/s she climbs at that speed: the browser's gait, and the panel's "climbed"
STEP_M = 0.1702               # m from one paddle-step's lip to the next (pose_stepmill.js DRUM: 86 round the drum)
STEPS_RAD = RISE_MS / W_HIVE / STEP_M      # steps under her for a radian of `w`
STRAIN_H, STRAIN_CAP = 0.07, 0.6     # med.strain a game hour, and its end (the row's exit)
DRAIN_H = 0.06               # energy a game hour on top of the body's own exertion ...
EXERT_H = 0.065              # ... which out of the world is about this (v1's catch_up)
COLLAPSE, RISE = 0.08, 0.35  # energy: her stall stops; the crown drives her up again
RESIST_K, RESIST_BG = 0.6, 0.15
UNSEEN_E = 1.0               # her energy when she is seated out of the world: a body at rest, as the Cantor takes her
FIT_K = 0.15                 # what a rail set to her height spares her strain
SPIN_TAU, BRAKE_TAU = 3.0, 0.7       # clock seconds: the drum takes up a change; a jammed drum comes to rest (2 s)
PULSE_CLOCK, PULSE_REAL = 8.0, 4.0   # the crown's punishment, at least so far apart (v1's loom)
KIND_H = 0.5                 # game hours a stall stopped by a hand stands before the hive may start it, each by its own clock
COVER_H = 1.0                # game hours the gear box's cover stays up before its sinew has drawn it shut
NIP = (-1.14, 0.76, 0.18)    # where the drum's teeth meet the idler's: right of the block, up, the way it faces (kind_stepmill.js NIP)
CELL_H = 6.0                 # game hours the lamp over the gear box is dark once its cell is taken
MARK = 0.3                   # torque: the belts stop below it
UNSEEN_H = {"unjam": 2.0, "restart": 3.0}
CAM = [[True, False, False, True, False, False], [False, True, False, False, True, False], [False, False, True, False, False, True]]
FRESH = {"still": None, "still_t": 0.0, "e": None, "steps": 0.0, "c": 0.0, "crown": True}


def _ready(H, ah, key, gap):
    """At least `gap` real seconds since her last `key` (a floor a fast clock cannot shorten)."""
    t = H.s.tick_n * 0.05
    last = ah.get(key)
    if last is not None and 0.0 <= t - last < gap:
        return False
    ah[key] = round(t, 2)
    return True


def _toll_still(c):
    lst = (c.dev.get("proc") or {}).get("s")
    s = lst[c.slot] if isinstance(lst, list) and c.slot is not None and c.slot < len(lst) else {}
    return bool(isinstance(s, dict) and s.get("still")) or bool(c.ah.get("ease")) or not ECO.running(c.dev)


def _toll_rate(c):
    """The load on her: the climb, by how worn her legs are already - rested legs carry it at a third of what they
    bear, spent ones at all of it (so the panel's "at the limit" means her, and not every woman at the hive's pace)."""
    worn = clamp(f_(c.med.get("strain")) / 0.55)
    return (0.3 + 0.7 * worn) * (1.0 - FIT_K * clamp(f_((c.dev.get("proc") or {}).get("fit"))))


@register
@from_spec
class Stepmill(Kind):
    kind = KIND

    def st0(self, dev):
        return {"w": 0.0, "jam": 0, "stall": 0, "n": 0, "c": 0, "box": 0}

    def body_at(self, dev, slot, n=None):
        """The layout's cells (`sc`); a drum set down without them has its six places in the same frame: a row beside its axle,
        one step to its right, each woman facing the drum (kind_stepmill.js `seats`)."""
        if dev.get("sc"):
            return super().body_at(dev, slot, n)
        a, f = dev["a"], int(dev.get("f", 0) or 0) % 4
        ax, az = DIRS[f]                                     # down the axle; (-az, ax) is its right hand
        d = 6 - slot
        return [a[0] + 0.5 + ax * d - az, a[1] + 0.0625, a[2] + 0.5 + az * d + ax], yaw_of((f + 3) % 4)

    # ================================================================================================ the one rule
    def look(self, dev, slot):
        """A stall's record for reading (a copy with defaults)."""
        lst = (dev.get("proc") or {}).get("s")
        s = lst[slot] if isinstance(lst, list) and isinstance(slot, int) and 0 <= slot < len(lst) else None
        return self._sound(dict(FRESH, **s)) if isinstance(s, dict) else dict(FRESH)

    def place(self, dev, slot):
        """... and for writing.  What a save has spoilt is made good here, once: a list, a record, a key, a number."""
        pr = dev.setdefault("proc", {})
        s = pr.get("s")
        if not isinstance(s, list):
            s = pr["s"] = []
        while len(s) <= slot:
            s.append(dict(FRESH))
        if not isinstance(s[slot], dict):
            s[slot] = dict(FRESH)
        p = s[slot]
        for k, v in FRESH.items():
            p.setdefault(k, v)
        return self._sound(p)

    @staticmethod
    def _sound(p):
        if p["still"] not in (None, "hand", "slump"):
            p["still"] = None
        for k in ("still_t", "steps", "c"):
            if type(p[k]) not in (int, float) or p[k] - p[k] != 0:
                p[k] = 0.0
        if p["e"] is not None:
            p["e"] = f_(p["e"], UNSEEN_E)
        p["crown"] = p["crown"] is not False
        if not p["crown"] and p["still"] is None:               # (nothing drives a bare head: her stall is a stopped one)
            p["still"] = "hand"
        return p

    def _resist(self, ah):
        return clamp(f_(ah.get("resist"))) if ah is not None else RESIST_BG

    def _drag(self, dev):
        return clamp(f_(P.dial(dev, "drum"), 1.0))

    def _ease_f(self, dev):
        """What a rail set true leaves of the strain."""
        return 1.0 - FIT_K * clamp(f_((dev.get("proc") or {}).get("fit")))

    def climb(self, dev, slot, ah, power=1.0):
        """How hard this stall's segment is climbed now, 0..1.  ah: her hold in the world, None out of it.  Nothing drives a
        woman whose crown is off, whatever else her stall's record says.  (Power: on or off.  What a low bank takes, it takes of
        the torque, and the ledger books that: economy.activity.)"""
        p = self.look(dev, slot)
        if not ECO.running(dev) or power <= 0.0 or p["still"] or not p["crown"] or (ah is not None and ah.get("ease")):
            return 0.0
        return self._drag(dev) * (1.0 - RESIST_K * self._resist(ah))

    def _power(self, hive, dev):
        return ECO.power_factor(hive, dev) if hive is not None else 1.0

    def ahead(self, dev, slot, ah, energy, secs, own=0.0, power=1.0):
        """(strain, energy) the climb takes over the next secs clock seconds, and the seconds climbed: until her energy is
        gone.  own: the energy her body spends by itself in that time, a game hour.  Her strain's cap is the callers' (bear): what
        the stair asks of her does not grow when her feet are salved, only what she still has to give."""
        c = self.climb(dev, slot, ah, power)
        h = max(0.0, secs) / GH
        if c <= 0.0 or h <= 0.0 or energy < COLLAPSE:
            return 0.0, 0.0, 0.0
        use = DRAIN_H * c + own
        h = min(h, (energy - COLLAPSE) / use) if use > 0 else h
        return STRAIN_H * c * self._ease_f(dev) * h, DRAIN_H * c * h, h * GH

    @staticmethod
    def bear(strain, ds):
        return max(strain, min(STRAIN_CAP, strain + ds))

    def eco_units(self, hive, dev, res, occ):
        """Working climbers for the line shaft: each by her muscle, her crown's hold and how hard she climbs."""
        d = KS.deck_index(dev)
        grip = 0.85 + 0.15 * clamp(f_(((hive.get("eco") or {}).get("line") or {}).get("nerve", [1.0] * 3)[d], 1.0))
        u = 0.0
        for o in occ:
            if o is None or o["failing"]:
                continue
            u += (0.7 + 0.3 * clamp(f_((o["med"] or {}).get("tone"), 0.8))) * grip * self.climb(dev, o["slot"], o["ah"])
        return u

    # ================================================================================================ a woman on it
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self.place(dev, slot).update(FRESH)
        if n is not None:
            self.place(dev, slot)["e"] = round(f_(n.body.energy, 0.85), 5)
            n.d.setdefault("med", {}).setdefault("strain", 0.0)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        self.place(dev, slot).update(FRESH)
        st, left = dev.setdefault("st", {}), [o for i, o in enumerate(dev.get("occ") or ()) if o and i != slot]
        st.update(stall=int(f_(st.get("stall"))) & ~(1 << slot), n=len(left), c=self._paces(dev))

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        b, med, p, evs = n.body, med_of(n), self.place(dev, slot), []
        e = f_(b.energy, 1.0)
        if n.d.get("crown"):
            ah["cr"] = 1
        elif ah.get("cr"):
            p["crown"] = False                                  # (it came off her some other way: nothing drives her now)
            if p["still"] is None:
                p.update(still="hand", still_t=round(now, 2))
        if p["still"] == "slump" and e >= RISE and p["crown"] and not b.collapsed and not b.unconscious:
            p["still"] = None                                   # (the crown stands her up; the step takes her weight again)
            evs.append("moved")
        elif p["still"] is None and (e < COLLAPSE or b.collapsed or b.unconscious):
            p.update(still="slump", still_t=round(now, 2))
            evs.append("collapse")
            H.devices.log(dev, "slump", 1, name=self._first(H, dev, slot))
        told, ah["was"] = ah.get("was"), p["still"]
        if told != p["still"]:
            if p["still"] == "hand":
                evs.append("stilled")
            elif told == "hand":
                evs.append("moved")
        occ = dev.get("occ") or ()
        ah["beside"] = 1 if any(0 <= i < len(occ) and occ[i] for i in (slot - 1, slot + 1)) else 0
        c = self.climb(dev, slot, ah, self._power(hive, dev))
        strain = f_(med.get("strain"))
        if c > 0.0:
            ds, de, secs = self.ahead(dev, slot, ah, e, dtc, power=self._power(hive, dev))
            med["strain"] = strain = self.bear(strain, ds)
            b.energy = max(0.0, e - de)
            p["steps"] += W_HIVE * c * secs * STEPS_RAD
            r = self._resist(ah)
            if r > 0.3 and n.d.get("crown") and now - f_(ah.get("pulse_t"), -1e9) >= PULSE_CLOCK and _ready(H, ah, "pulse_r", PULSE_REAL):
                ah["pulse_t"] = round(now, 2)
                from . import holds as HOLDS
                HOLDS.pulse(H, n, "stair")
                evs.append("pulse")
            miss = (0.004 + 0.02 * strain + (0.03 if b.energy < 0.3 else 0.0)) * max(1.0, dtc)
            if random.random() < min(0.5, miss) and _ready(H, ah, "trip_r", 8.0):
                evs.append("stumble")
            elif r < 0.1 and now - ah.setdefault("step_t", now - 60.0) >= 90.0 and self._beside(H, dev, slot) and _ready(H, ah, "step_r", 30.0):
                ah["step_t"] = round(now, 2)
                evs.append("instep")
        for part in ("l_foot", "r_foot"):
            ache(b, part, 0.1 + 0.4 * strain)
        p["e"] = round(b.energy, 5)
        return evs

    def _beside(self, H, dev, slot):
        """Another climber past a partition, going, and not fighting it."""
        occ = dev.get("occ") or []
        for i in (slot - 1, slot + 1):
            o = H.s.npcs.active.get(occ[i]) if 0 <= i < len(occ) and occ[i] else None
            if o is not None and self._resist(o.d.get("ahold") or {}) < 0.1 and not self.look(dev, i)["still"]:
                return True
        return False

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        """Out of the world: the same rule at the will's constant, her energy kept in the stall's own record."""
        p, med = self.place(dev, slot), sm_med(sm)
        e = f_(p["e"], UNSEEN_E)
        strain = f_(med.get("strain"))
        pw = self._power(hive, dev)
        ds, de, secs = self.ahead(dev, slot, None, e, dtc, own=EXERT_H, power=pw)
        if secs > 0.0:
            med["strain"] = self.bear(strain, ds)
            p["e"] = e = max(0.0, e - de - EXERT_H * secs / GH)
            p["steps"] += W_HIVE * self.climb(dev, slot, None, pw) * secs * STEPS_RAD
        if p["still"] is None and e <= COLLAPSE + 1e-9:
            p.update(still="slump", still_t=round(now, 2))
            self._turn(H, hive, dev, dtc - secs, now)            # (the drum runs down for what is left of the step)

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        super().catch_up(H, hive, dev, slot, n, ah, dtc, now)
        e = self.look(dev, slot)["e"]
        if e is not None:
            n.body.energy = min(n.body.energy, max(0.05, e))

    # ================================================================================================ the drum
    def _turn(self, H, hive, dev, dtc, now):
        """Every stall as it stands, and the drum's speed eased toward its climbers' for dtc seconds (closed form).
        -> the stalls a hand stopped that the hive may start again."""
        st, act, occ, pw = dev.setdefault("st", {}), H.s.npcs.active, dev.get("occ") or [], self._power(hive, dev)
        bits = n = idle = 0
        paces = [0.0] * 6
        go = []
        for i, nid in enumerate(occ):
            if not nid:
                continue
            n += 1
            o = act.get(nid)
            p = self.place(dev, i)
            c = self.climb(dev, i, (o.d.get("ahold") or {}) if o is not None else None, pw)
            p["c"] = round(c, 2)
            if i < 6:
                paces[i] = c
            if c > 0.0:
                go.append(c)
            if p["still"]:
                bits |= 1 << i
                if p["still"] == "hand" and p["crown"] and now - f_(p["still_t"]) >= KIND_H * GH:
                    idle += 1
        want = W_HIVE * sum(go) / len(go) if go else 0.0
        jam = bool(st.get("jam") or dev.get("jam"))
        w = clamp(f_(st.get("w")), 0.0, 1.2)
        w = want + (w - want) * math.exp(-max(0.0, dtc) / (SPIN_TAU if ECO.running(dev) and not jam else BRAKE_TAU))
        dev.setdefault("proc", {})["go"] = round(clamp(w / want), 3) if want > 0 else 0.0
        st.update(w=0.0 if w < 1e-4 else w, jam=1 if jam else 0, stall=bits, n=n, c=self._paces(dev, paces))
        return idle

    @staticmethod
    def _paces(dev, now=None):
        """st.c: how hard each stall is climbed, a digit 0..9 a stall, the first stall's the lowest.  A digit moves when its climb has
        left it by most of a step, so that a will that wavers does not push the tile at every beat.  now None: read again who sits."""
        old, occ, out = int(f_((dev.get("st") or {}).get("c"))), dev.get("occ") or (), 0
        for i in range(6):
            d = max(0, old) // 10 ** i % 10
            if i >= len(occ) or not occ[i]:
                d = 0
            elif now is not None and (now[i] <= 0.0 or d == 0 or abs(now[i] * 9.0 - d) >= 0.8):
                d = 0 if now[i] <= 0.0 else max(1, int(round(now[i] * 9.0)))
            out += d * 10 ** i
        return out

    def _box(self, hive, dev, now):
        """st.box, what of the gear box shows: 1 its cover is up, 2 the shaft's wheel stands out of mesh, 4 its lamp has no cell."""
        pr = dev.setdefault("proc", {})
        slipped = self._slipped(hive, dev)
        if pr.get("cover") and not slipped and not 0.0 <= now - f_(pr.get("cover_t")) < COVER_H * GH:
            pr.pop("cover", None)
        if "cell_t" in pr and not 0.0 <= now - f_(pr.get("cell_t")) < CELL_H * GH:
            pr.pop("cell_t", None)
        return (1 if pr.get("cover") or slipped else 0) | (2 if slipped else 0) | (4 if "cell_t" in pr else 0)

    def work(self, H, hive, dev, dtc, now):
        pr = dev.setdefault("proc", {})
        pr["idle_n"] = idle = self._turn(H, hive, dev, dtc, now)
        dev["st"]["box"] = self._box(hive, dev, now)
        jam = bool(dev["st"]["jam"])
        for job, on in (("unjam", jam), ("restart", idle > 0)):
            if not on:
                pr.pop(job + "_t", None)
                continue
            t0 = pr[job + "_t"] = f_(pr.get(job + "_t"), round(now - dtc, 1))
            if now - t0 >= UNSEEN_H[job] * GH and unseen(H, dev) and has_caste(H, hive, "wright"):
                getattr(self, job)(H, hive, dev, "hive", push=False)
        if ECO.is_v2(hive):
            q = f_(hive["eco"]["line"].get("torque"))
            low = pr.get("low", q < MARK)
            if q < MARK and not low:
                H.devices.log(dev, "cascade", 1, t="%.2f" % q, what="the belts")
            pr["low"] = q < MARK
        return shown(dev, {"w": 0.05, "jam": 0, "stall": 0, "n": 0, "c": 0, "box": 0})

    def _first(self, H, dev, slot):
        occ = dev.get("occ") or ()
        name = H.name_of(occ[slot]) if 0 <= slot < len(occ) and occ[slot] else None
        return str(name or "someone").split()[0]

    def snap(self, H, dev, slot, n, ah):
        """Her own pace: how hard SHE climbs, times how far the drum has taken up its speed."""
        return {"sp": round(RISE_MS * self.climb(dev, slot, ah) * clamp(f_((dev.get("proc") or {}).get("go"))), 2)}

    def vitals(self, H, dev, slot, n, sm):
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        return {"strain": round(clamp(f_(med.get("strain"))), 2)}

    # ================================================================================================ the hive's hand
    def _lever(self, H, hive, dev, by, push, what, fn):
        try:
            if not hive_hand(H, hive, by) or dev.get("broken") or not fn():
                return False
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("the Endless Stair: %s" % what, who=(dev or {}).get("id"))
            return False

    def unjam(self, H, hive, dev, by=None, push=True):
        """The wedge out of the gear box - a Wright's work, never the player's."""
        def fn():
            st = dev.setdefault("st", {})
            if not (st.get("jam") or dev.get("jam")):
                return False
            ECO.resume(dev, by, hive=hive)
            st["jam"] = 0
            return True
        return self._lever(H, hive, dev, by, push, "unjammed", fn)

    def restart(self, H, hive, dev, by=None, push=True):
        """Stalls a hand had stopped, let go again - each once it has stood its half game hour, and under a woman who wears her
        crown.  And a stopped drum, not a jammed one."""
        def fn():
            pr = dev.setdefault("proc", {})
            did = f_(pr.get("idle_n")) > 0                      # (an errand that finds nobody left on a stopped stall is done too)
            if not ECO.running(dev) and not dev.get("jam") and not (dev.get("st") or {}).get("jam"):
                did = bool(ECO.resume(dev, by, hive=hive)) or did
            for i, nid in enumerate(dev.get("occ") or ()):
                p = self.look(dev, i)
                if nid and p["crown"] and p["still"] == "hand" and H.now() - p["still_t"] >= KIND_H * GH:
                    self.place(dev, i)["still"] = None
                    did = True
            pr["idle_n"] = 0
            return did
        return self._lever(H, hive, dev, by, push, "restarted", fn)

    # ================================================================================================ her mind
    def scores(self, c, d, cm, now):
        pulsed = now - cm.get("pulse_t", -1e9) < 30.0
        return {"climb": 0.3 + 0.25 * c["grip"] + 0.4 * c["quell"],
                "count": 0.2 + min(0.4, c["held_d"] / 700.0) + 0.35 * c["disciplined"] + 0.3 * c["intellectual"] + 0.2 * c["calm"] - 0.3 * c["F"],
                "resist": d["resist"] * (1.0 - 0.45 * c["grip"]) + 0.1 * c["stub"] - (0.5 if pulsed else 0.0),
                "whisper": (0.35 + 0.35 * c["outgoing"] + 0.2 * c["kind"] + 0.3 * c["ties"][1]) if cm.get("beside") or any(f[1] <= 2.5 for f in c["fel"]) else -1.0,
                "stumble": 0.5 * c["tired"] - 0.25 + (0.6 if c["new"] else 0.0),       # (she has not learned its step yet)
                "slump": 1.1 * c["tired"] + 0.8 * c["strain"] - 0.55,
                "despair": d["despair"]}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        cm["beside"] = 1 if ah.get("beside") else 0             # (she cannot see past the partition: she hears the feet)
        w = n.d.get("hollow_where")
        if c["strain"] > 0.2:
            n.mind.approach("discomfort", 0.2 + 0.5 * c["strain"], 0.04, None, "my feet are raw and the steps keep coming", w, now)
        if c["held_d"] > 400.0:
            n.mind.approach("boredom", 0.3, 0.01, None, "every step is the same step", w, now)

    def body_text(self, n, now):
        s = f_((n.d.get("med") or {}).get("strain"))
        if s > 0.4:
            return "Your calves cramp at every rise and your feet are raw; you lean on the rail with both hands."
        return "Your legs burn and your feet are sore." if s > 0.15 else "Your legs are warm from climbing."

    # ================================================================================================ the panel's hooks
    def exposure(self, H, hive, dev, slot, n, sm):
        ah = (n.d.get("ahold") or {}) if n is not None else None
        e = f_(n.body.energy) if n is not None else f_(self.look(dev, slot)["e"], UNSEEN_E)
        secs = min(GH, P.horizon_s(H, hive, dev, slot, self, n, sm))
        s, de, _ = self.ahead(dev, slot, ah, e, secs)
        return {"strain": s, "energy": de}

    def emergency(self, H, hive, dev, slot):
        self.place(dev, slot).update(still="hand", still_t=round(H.now(), 2))

    def pins(self, H, hive, dev, lid):
        return CAM

    def lamp(self, H, hive, dev):
        occ = [i for i, o in enumerate(dev.get("occ") or ()) if o]
        return "resting" if occ and ECO.running(dev) and all(self.look(dev, i)["still"] for i in occ) else None

    def _slipped(self, hive, dev):
        return any(isinstance(x, dict) and x.get("dev") == dev.get("id") and x.get("line") == "torque"
                   for x in ((hive.get("eco") or {}).get("hold") or ()))

    def vals(self, H, hive, dev, slot, n, sm):
        st, pr, now = dev.get("st") or {}, dev.get("proc") or {}, H.now()
        occ = dev.get("occ") or []
        jam = bool(st.get("jam") or dev.get("jam"))
        run, w, q = ECO.running(dev), f_(st.get("w")), f_(((hive.get("eco") or {}).get("line") or {}).get("torque"))
        pw = self._power(hive, dev)
        ps = [self.look(dev, i) for i in range(len(occ))]
        cs = []
        for i, nid in enumerate(occ):
            o = H.s.npcs.active.get(nid) if nid else None
            cs.append(self.climb(dev, i, (o.d.get("ahold") or {}) if o is not None else None, pw) if nid else 0.0)
        held = slot is not None and slot < len(occ) and bool(occ[slot])
        p = ps[slot] if held else dict(FRESH)
        c = cs[slot] if held else 0.0
        ah = (n.d.get("ahold") or {}) if n is not None else None
        med = ((n.d.get("med") if n is not None else (sm or {}).get("med")) or {}) if held else {}
        strain, e = f_(med.get("strain")), f_(n.body.energy) if n is not None else f_(p["e"], UNSEEN_E) if held else 0.0
        stopped = bool(p["still"]) or not run
        resist = self._resist(ah) if held else 0.0
        crown = held and bool(p["crown"])
        up = STRAIN_H * c * self._ease_f(dev)
        belts = 0.0 if q < MARK else clamp(0.4 + q)
        eased = held and bool((ah or {}).get("ease"))
        word = ("Nobody climbs here." if not held else "The drum is wedged. Every step stands." if jam else
                "The drum is broken. Every step stands." if dev.get("broken") else "The drum is at rest. Every step stands." if not run else
                "There is no power on this deck. Every step stands." if pw <= 0.0 else
                "The stair is sparing her. Her step stands." if eased else
                "She hangs on the rail. The step has stopped under her." if p["still"] == "slump" else
                "Her step stands still." if p["still"] else
                "She drags her heels, and the whole shaft feels it." if resist > 0.2 else "She climbs. The step comes down to meet her.")
        return {
            "still": stopped, "hand": p["still"] == "hand", "jam": jam, "halt": not run and not jam, "crown": crown,
            "strain": strain, "fit": f_(pr.get("fit")), "cover": bool(pr.get("cover")), "bled": bool(pr.get("cover")) and now - f_(pr.get("cover_t"), now) >= 3.0,
            "slipped": self._slipped(hive, dev), "dark": "cell_t" in pr, "climb": round(c, 2), "will": round(resist, 2),
            "steps": "%d" % p["steps"], "metres": "%d m" % (p["steps"] * RISE_MS / (W_HIVE * STEPS_RAD)),
            "left": T.held_words((0.55 - strain) / up * GH) if up > 0 and strain < 0.55 else "at the mark" if strain >= 0.55 else "at rest",
            "wave": {"hz": round(W_HIVE * c * f_(pr.get("go")) * STEPS_RAD, 2), "amp": round(0.7 * c, 2), "ph0": 0.0},
            "legs": {k: {"knit": round(1.0 - 0.6 * strain, 2)} for k in ("l_foot", "r_foot", "l_shin", "r_shin")},
            "face": {"brow": round(clamp(strain / STRAIN_CAP), 2), "eyes": round(clamp(0.3 + e * 0.6), 2), "mouth": round(0.2 + 0.4 * resist, 2)},
            "word": word, "share": round(100 * 0.15 * c), "power": round(w / W_HIVE, 2),
            "tread": {"pts": [[i, round(min(STRAIN_CAP, strain + up * i), 3)] for i in range(0, 9)], "now": 0},
            "ring": {"angle": round(now * w % math.tau, 2), "cells": [round(x, 2) for x in cs]},
            "segs": [round(x, 2) for x in cs],
            "crowns": [1.0 if nid and ps[i]["crown"] else 0.0 for i, nid in enumerate(occ)],
            "map": {"e": {"drum": round(clamp(w / W_HIVE), 2), "belt": round(belts, 2), "wheel": round(belts, 2), "ring": round(belts, 2),
                          "wash": round(belts, 2), "spark": round(belts, 2)}, "n": {"shaft": 0 if q >= MARK else 2}},
            "cam": CAM, "gear": "wedged" if jam else "slipped" if self._slipped(hive, dev) else "meshed" if w > 0.05 else "still",
            "roll": [{"who": P._txt(H.name_of(nid)), "steps": "%d" % ps[i]["steps"],
                      "at": "climbing" if cs[i] > 0.0 else "stopped"} for i, nid in enumerate(occ) if nid]}

    # ------------------------------------------------------------------------------------------- what the player's hand does
    def do_stopstall(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot).update(still="hand", still_t=round(H.now(), 2))
        self._turn(H, hive, dev, 0.0, H.now())

    def do_crown(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get(dev["occ"][slot])
        p = self.place(dev, slot)
        p["crown"] = False                                      # (a wedged drum's stall has no stop of its own yet: it gets one, so
        if p["still"] is None:                                  # that nothing takes her up again when the wedge is drawn)
            p.update(still="hand", still_t=round(H.now(), 2))
        if n is None:                                           # (out of the world her record keeps it until she is down:
            return P.Done("The crown goes slack. It will come away with her.")     # the framework's release hands it over)
        if n.d.get("crown"):
            from . import holds as HOLDS
            HOLDS.crown_off(H, n, why="released", by=by, conn=conn)

    def do_salve(self, H, hive, dev, slot, arg, by, conn):
        nid = dev["occ"][slot]
        n = H.s.npcs.active.get(nid)
        med = med_of(n) if n is not None else sm_med(H.s.npcs.index.setdefault(nid, {}))
        med["strain"] = max(0.0, f_(med.get("strain")) - 0.03)

    def do_guide(self, H, hive, dev, slot, arg, by, conn):
        pr = dev.setdefault("proc", {})                         # (an align lock is no gate: arg is the quality of the set)
        pr["fit"] = max(f_(pr.get("fit")), clamp(f_(arg)))
        n = sum(1 for o in dev.get("occ") or () if o)
        return P.Done("The rail settles true." + ("" if not n else " Her shoulders come down." if n == 1 else
                                                  " %s pairs of shoulders come down." % ("Two", "Three", "Four", "Five", "Six")[min(n, 6) - 2]))

    def do_cover(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {}).update(cover=True, cover_t=round(H.now(), 2))

    def do_jam(self, H, hive, dev, slot, arg, by, conn):
        a, (ax, az) = dev["a"], DIRS[int(dev.get("f", 0) or 0) % 4]   # (the nip of the wheels: kind_stepmill.js's wedge)
        H.s.app.broadcast({"t": "fx", "kind": "hollow_jam", "pos": [
            round(a[0] + 0.5 + ax * NIP[2] - az * NIP[0], 2), a[1] + NIP[1], round(a[2] + 0.5 + az * NIP[2] + ax * NIP[0], 2)]})

    def do_cell(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["cell_t"] = round(H.now(), 2)

    def do_bolts(self, H, hive, dev, slot, arg, by, conn):
        return P.Done("The stall bolts drop. The stair will take nobody new for two hours.")

    # ================================================================================================ the table
    controls = P.Controls(
        head=[W.gauge("torque", "Torque on the shaft", src="line.torque", lo=0, hi=1, dec=2, marks=[(MARK, "belts stop below", 1)],
                      bands=[(0.0, MARK, 1)], tip="What the climbers give the hive. Every belt hangs on it.")],
        tabs={
            "held": [
                W.section("body", "What the stair takes", [
                    W.meter("strain", "Strain in her legs", src="med.strain", lo=0, hi=1, marks=[(0.55, "the shift should end", 1), (STRAIN_CAP, "she is taken off", 2)]),
                    W.bars("climbing", "The climb", items=[("climb", "Climb", "fn:climb"), ("will", "Drag", "fn:will"),
                                                           ("fit", "Rail", "fn:fit")], scope="slot"),
                    W.bones("legs", "Shins and feet", ["l_shin", "r_shin", "l_foot", "r_foot"], src="fn:legs", scope="slot"),
                    W.face("face", "Her face", src="fn:face", scope="slot")]),
                W.wave("step", "Her step", src="fn:wave", shape="beat", scope="slot"),
                W.readout("count", "Her count", rows=[("steps", "Steps climbed", "fn:steps"), ("metres", "Height climbed", "fn:metres"),
                                                      ("left", "To the mark", "fn:left")], scope="slot"),
                W.curve("tread", "If she climbs on", src="fn:tread", xhi=8, yhi=1, xunit="h", marks=[(0.55, "the mark", 1)], scope="slot"),
                W.note("word", "Now", src="fn:word", scope="slot"),
                W.seq("out"), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.dial("drum"), W.lock("handrail"),
                W.ring("ring", "The drum, end on", n=6, src="fn:ring"),
                W.series("segs", "The six segments", n=6, src="fn:segs"),
                W.strip("crowns", "Crowns lit", n=6, src="fn:crowns"),
                W.flow("map", "Torque map", src="fn:map",
                       nodes=[{"id": "drum", "label": "Drum", "x": 0, "y": 0.5, "kind": "bone"}, {"id": "shaft", "label": "Line shaft", "x": 0.35, "y": 0.5, "kind": "bone"},
                              {"id": "belts", "label": "Belts", "x": 0.95, "y": 0.0, "kind": "bone"}, {"id": "carousel", "label": "Carousel", "x": 0.95, "y": 0.25, "kind": "bone"},
                              {"id": "ring", "label": "Ring", "x": 0.95, "y": 0.5, "kind": "bone"}, {"id": "lavage", "label": "Lavage floor", "x": 0.95, "y": 0.75, "kind": "bone"},
                              {"id": "sparks", "label": "Spark belt", "x": 0.95, "y": 1.0, "kind": "gland"}],
                       edges=[{"id": "drum", "a": "drum", "b": "shaft", "res": "torque"}, {"id": "belt", "a": "shaft", "b": "belts", "res": "torque"},
                              {"id": "wheel", "a": "shaft", "b": "carousel", "res": "torque"}, {"id": "ring", "a": "shaft", "b": "ring", "res": "torque"},
                              {"id": "wash", "a": "shaft", "b": "lavage", "res": "torque"}, {"id": "spark", "a": "shaft", "b": "sparks", "res": "torque"}]),
                W.spark("speed", "The drum, the last minute", src="st.w", n=60, every=1.0),
                W.lamp("gear", "The gear box", {"meshed": ("Meshed", 0), "still": ("Still", 1), "slipped": ("Shaft adrift", 1), "wedged": ("Wedged", 2)}, src="fn:gear"),
                W.list("roll", "On the stair", cols=[("who", "Name"), ("steps", "Steps"), ("at", "Now")], src="fn:roll"),
                W.pins("cam", "The stall cams", rows=3, cols=6, src="fn:cam")]},
        dials=[Dial("drum", "Drag on the drum", unit="x", hive=1.0, lim=0.4, step=0.05, dir=-1,
                    tip="Slower steps for all six, and less torque for the hive. A Wright's service puts it back.")],
        verbs=[
            Verb("stopstall", "care", on="slot", label="Stop her stall", tip="Her segment stands still and she can rest on the rail. The hive will start it again.",
                 when=lambda c: "Her stall is still." if c.v["hand"] else "The drum is jammed." if c.v["jam"] else
                      "The drum is not running." if c.v["halt"] else None),
            Verb("salve", "care", on="slot", label="Salve her feet", cd=60.0, draws={"gel": 0.2}, cap_gh=2,
                 when=lambda c: None if c.v["strain"] > 0.01 else "Her feet are rested."),
            Verb("guide", "care", label="Set the rail true", tip="A rail at the right height spares their legs, all six."),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "look")),
            Verb("tap", "care", on="slot", label="Tap the rail", fx="tap", arg=ArgSpec.keys("hope", "together", "wait")),
            Verb("crown", "release", on="slot", label="Prise the crown off", hold=2.0,
                 when=lambda c: "There is no crown on her." if not c.v["crown"] else None if c.v["still"] else "Stop her stall first."),
            Verb("free", "release", on="slot", label="Help her down", fx="free",
                 when=lambda c: "Stop her stall first." if not c.v["still"] else "Prise the crown off first." if c.v["crown"] else None),
            Verb("jam", "sabotage", label="Wedge the drum", needs="metal_or_plate", effect="jam", alarm=Alarm(now=0.10, found=0.05, noise=("crunch", 0.7)),
                 when=lambda c: "The drum is jammed." if c.v["jam"] else "The drum is not running." if c.v["halt"] else None),
            Verb("cover", "sabotage", label="Lift the gear box cover", hold=1.0, effect="(step)",
                 tip="A ribbed lid over the two wheels. Its own sinew draws it shut again within the hour.",
                 when=lambda c: "It is up already." if c.v["cover"] or c.v["slipped"] else None),
            Verb("slip", "sabotage", label="Unship the line shaft", hold=2.0, noise=("scrape", 0.4), effect="line_zero:torque@dev:3",
                 alarm=Alarm(now=0.05, found=0.05, why="noise", noise=("clang", 0.8)), when=lambda c: "The shaft hangs free." if c.v["slipped"] else None),
            Verb("cams", "sabotage", label="Reset the stall cams", effect="stale:alloc"),
            Verb("bolts", "sabotage", label="Throw the stall bolts", effect="lockout:2"),
            Verb("cell", "loot", label="Take the gear lamp's cell", gives=("lumen_cell", 1), tip="The hive sets a new one within six hours.",
                 when=lambda c: "The lamp is dark: its cell is gone." if c.v["dark"] else None)],
        seqs=[Seq("out", "release", on="slot", label="Take her off the stair", steps=[
                  Step("stopstall", done=lambda v: v["still"]),
                  Step("crown", done=lambda v: not v["crown"], ready=lambda v: v["still"], why="Stop her stall first."),
                  Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["still"] and not v["crown"], why="Prise the crown off first.")]),
              Seq("unship", "sabotage", on="device", label="Unship the shaft", steps=[
                  Step("cover", done=lambda v: v["cover"] or v["slipped"]),
                  Step(None, done=lambda v: v["bled"] or v["slipped"], run=lambda v: v["cover"], prog=lambda v: 0.5, label="The grease runs out"),
                  Step("slip", done=lambda v: v["slipped"], ready=lambda v: v["bled"], why="Let the grease run out first.")])],
        locks=[Lock("handrail", "align", label="The rail under their hands", verb="guide"),
               Lock("cams", "pins", label="The stall cams", verb="cams"),
               Lock("bolts", "match", label="The stall bolts", verb="bolts", ok_text="The bolts drop.", bad_text="They slide back.")],
        toll={"rate": _toll_rate, "still": _toll_still},       # (functions: the slotmap asks for all six places a pass)
        override="Spring her stall", overload=True, hive_verbs=("unjam", "restart"),
        slotmap={"layout": "row6", "fields": [("energy", "Energy", "", "vit.energy"), ("strain", "Strain", "", "med.strain"), ("climb", "Climb", "", "s.c")]},
        vit=("hr", "pain", "stress", "energy", "con"), states={"resting": ("Resting", 1)},
        cos=[Cos("drum", "color", "Drum light", "#a8ffc0"), Cos("rail", "swatch", "Rail inlay", "#d8c8a0", choices=["#d8c8a0", "#8fd0c0", "#c08a6a"]),
             Cos("clunk", "range", "Paddle volume (what you hear)", 0.6, lo=0, hi=1, step=0.1)],
        presets={"Hive": {"drum": "#a8ffc0"}, "Forge": {"drum": "#ffb070", "lk_hue": "#ff8a4a"}, "Deep": {"drum": "#7ab8ff", "lk_hue": "#4a90d0"}},
        logs={"cascade": "Torque {t}: {what} stopped", "slump": "{name} slumped: her stall stopped"},
        exposure=("strain", "energy"))
