"""The Twin Yoke (docs/hollow-kinds/yoke.md; economy_minds.md R1-R8, 5.7; CONTROLS 4.3.4): a beam of black bone rocking on a
pivot like a skull, a bar at each end, a woman under each bar.  Together they lift the hive's water from the rock.

One rule for the beam (`_going`), which her body, the water, the panel and the model all read:

    stroke = (1 - 0.5 (defy a + defy b)) x (1 - 0.5 (rest a + rest b))      one who stops halves it

and it stands level - no stroke, no water, no strain - while an end is empty, a hand has locked it, either woman is worn
(energy under 0.1), out cold, spared by the vital floor or past her session, both rest, both refuse, or the pump is
stopped.  Nobody carries it alone.

Strain a game hour lifting: 0.05 x the bias x (1 + 0.5 her carry) x (1 - 0.5 her partner's carry): a carry moves the load
from one to the other.  Water: 8 a beam x (0.7 + 0.3 bond) x (0.7 + 0.3 their mean tone) x the stroke (eco_units; the
settle puts it, with the rhythm's multiplier).

Out of the world the flags are the row's constants, her energy is what she left with less her hours and her lifting
(`_energy`), and a step is cut where the lock ends, where one of them is worn and where a session is over (`_worked`):
one step of a game day and 1200 steps of a second give the same body and the same beam.  A woman who left the world out
cold stays so till she is back: her body stands still out there.

A pair that refuses together is reported in dev["proc"]["defy"]; the Cantor parts them after a game hour (cantor._plan_pairs)
and never yokes them together again.  Nothing harsher comes of it.
"""
import math

from ..core import errors
from ..core.rng import clamp
from . import kindspec as KS
from . import panel as P
from . import panel_text as T
from .dev_basic import from_spec
from .dev_cradle import f_, has_caste, med_of, shown, sm_med, unseen
from .devices import DIRS, Kind, body_part, hive_hand, register, yaw_of
from .kspec.yoke import ROW
from .panel import Alarm, ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

GH = KS.GAME_HOUR
SR0 = 14.0                 # strokes a minute at the hive's bias and rhythm 1
STRAIN_H = ROW["med"]["strain"]["in"]
STRAIN_CAP = ROW["med"]["strain"]["cap"]
ENERGY_H = -ROW["med"]["body.energy"]["in"]
LIVE_H = 0.045 * (1.0 + 0.8 * ROW["body"]["exertion"])   # Body.tick's own drain, awake at this exertion
END = 6.0                  # metres from the skull to each woman (kind_yoke.js's seats)
WORN = 0.1                 # energy: under it the beam locks level
CARRY_X, CARRY_Y = 0.5, 0.5                               # her own strain up, her partner's down, at a full carry
DRAG = 0.5                 # what one woman's rest, or refusal, takes off the stroke
BOTH = 0.5                 # a flag this high counts as resting, or refusing
TRUE_X = 0.2               # the bars set true: this much less strain
NO_DRINK = "She cannot drink now."
ARMS = ("l_forearm", "r_forearm", "l_hand", "r_hand")
LEVEL_S = GH               # a hand's lock holds a game hour
REST_S, REST_GAP = 0.5 * GH, 2.0 * GH                     # a shared rest, and the least time to the next
BG = ROW["mind"]["bg"]
TIE_KIN = 0.8              # (alloc.PAIR_TIE_KIN)
CHATTY_S, CHATTY_REAL = 100.0, 20.0
UNSEEN_S = {c["job"]: c["unseen_h"] * GH for c in ROW["chores"]}
FRESH = {"nid": None, "en": 0.8, "et": None, "c": 0.0, "r": 0.0, "d": 0.0, "w": 0.0, "wt": None, "end": None, "ch": 0.0,
         "ease": False, "out": False, "far": False}
CLOCKS = ("et", "wt", "end")                              # (these may be None)
# dev id -> the last beat's step: (its start, its end, the device as it stood).  work() comes before the two bg calls of a
# step, and the first of them may end with her let go: the second still lifted with her until then
_STEP = {}
# dev id -> (clock time, the water the ledger counts as used by then, units a game hour since the reading before): a reading
# of the ledger for the panel, taken again after a load
_DRAIN = {}
WHY = {"": "rocking", "one": "an end is empty", "hand": "locked by a hand", "worn": "one of them is worn out", "rest": "both are resting",
       "eased": "it is sparing one of them", "out": "one of them has fainted", "over": "one of them has done her hours",
       "defy": "both have stopped", "foul": "the check valve is fouled", "off": "the pump is stopped"}
LEVEL = ("hand", "worn", "rest", "eased", "out", "over")   # (the beam comes level under them, the machine sound)


def _tie(H, a, b):
    from . import social
    t = social.tie(H, a, b)
    for x, y in ((a, b), (b, a)):
        if y in ((H.s.npcs.index.get(x) or {}).get("kin_held") or ()):
            t = max(t, TIE_KIN)
    return clamp(f_(t))


def _first(H, nid):
    return (str(H.name_of(nid) or "").split() or ["someone"])[0]


def _is(v):
    """A finite number."""
    return type(v) in (int, float) and v == v and abs(v) != math.inf


def _down(b):
    """She cannot work: out cold, or her legs gone."""
    return bool(b.unconscious or b.collapsed)


@register
@from_spec
class Yoke(Kind):
    kind = "yoke"

    def body_at(self, dev, slot, n=None):
        """Each at her own end, facing the other: the hall's own cells, else six metres either side of the skull."""
        if dev.get("sc"):
            return Kind.body_at(self, dev, slot, n)
        a, f = dev["a"], int(dev.get("f", 0)) & 3
        turn = (f + 1) & 3 if slot == 0 else (f + 3) & 3
        dx, dz = DIRS[turn]
        return [a[0] + 0.5 - END * dx, a[1] + 0.0625, a[2] + 0.5 - END * dz], yaw_of(turn)

    def st0(self, dev):
        return {"sr": 0.0, "lock": 1, "car": 0, "cis": 0.0, "vlv": 0, "bias": 1.0, "cell": 0}

    # ------------------------------------------------------------------------------------------------ the beam
    def proc(self, dev):
        """The machine's process record, whole: junk in a save heals here, at every beat, tick and reading of the panel."""
        if not isinstance(dev.get("st"), dict):
            dev["st"] = self.st0(dev)
        pr = dev.get("proc")
        if not isinstance(pr, dict):
            pr = dev["proc"] = {}
        s = pr.get("s")
        if not isinstance(s, list) or len(s) != 2:
            s = pr["s"] = (list(s) if isinstance(s, list) else [])[:2]
            s.extend([None] * (2 - len(s)))
        for i, p in enumerate(s):
            if not isinstance(p, dict):
                p = s[i] = dict(FRESH)
            for k, d in FRESH.items():
                v = p.get(k, p)
                if k == "nid":
                    ok = v is None or isinstance(v, str)
                elif type(d) is bool:
                    ok = type(v) is bool
                else:
                    ok = _is(v) or (v is None and k in CLOCKS)
                if not ok:
                    p[k] = d
        if "defy" in pr and not isinstance(pr["defy"], dict):
            pr.pop("defy")
        return pr

    def look(self, dev, slot):
        """The place's record for reading (a copy: vals, exposure and the panel never write)."""
        try:
            p = dev["proc"]["s"][slot]
            if len(p) >= len(FRESH):
                return dict(p)
        except (KeyError, IndexError, TypeError):
            pass
        return dict(self.proc(dev)["s"][slot])

    def _pr(self, dev):
        pr = dev.get("proc")
        return pr if isinstance(pr, dict) else self.proc(dev)

    def place(self, dev, slot, now):
        """The place's record for writing; somebody new in the place starts it fresh."""
        s = self.proc(dev)["s"]
        nid = (dev.get("occ") or [None, None])[slot]
        if s[slot].get("nid") != nid:
            s[slot] = dict(FRESH, nid=nid, et=now)
        return s[slot]

    def _heed(self, ah):
        """What she is doing with her end: (carry, rest, defy), 0..1 (the mind's flags; ah None: out of the world)."""
        if ah is None:
            return BG["carry"], BG["rest"], BG["defy"]
        return clamp(f_(ah.get("carry"))), clamp(f_(ah.get("rest"))), clamp(f_(ah.get("defy")))

    def _bias(self, dev):
        return clamp(f_(P.dial(dev, "bias"), 1.0))

    def _stroke(self, a, b):
        # (two who rest past their shared rest still hang on a beam its own weight swings: half a stroke, never nothing)
        return clamp(1.0 - DRAG * (a["d"] + b["d"])) * max(DRAG, 1.0 - DRAG * (a["r"] + b["r"]))

    def _energy(self, p, now):
        """Her energy at the clock time now: the body's own in the world; out of it what she left with, less her waking
        hours and her lifting (catch_up gives her body the same)."""
        if not p["far"] or p["et"] is None:
            return p["en"]
        return max(min(p["en"], 0.09), p["en"] - LIVE_H * max(0.0, now - p["et"]) / GH - ENERGY_H * p["w"])

    def _wear_t(self, dev, p, t, e):
        """The clock time a woman out of the world is worn at, if she lifts at the stroke e from t on."""
        if not p["far"]:
            return math.inf
        return t + max(0.0, self._energy(p, t) - WORN) / (LIVE_H + ENERGY_H * self._bias(dev) * e) * GH

    def _going(self, dev, now):
        """(the stroke's share 0..1, why it stands level or "") as things are at the clock time now."""
        occ, pr = dev.get("occ") or [], self._pr(dev)
        a, b = self.look(dev, 0), self.look(dev, 1)
        if not self._runs(dev):
            return 0.0, "foul" if (dev.get("st") or {}).get("vlv") else "off"
        if len(occ) < 2 or not occ[0] or not occ[1]:
            return 0.0, "one"
        if now < f_(pr.get("hand_to"), -1e18):
            return 0.0, "hand"
        for p in (a, b):
            why = ("over" if p["end"] is not None and now >= p["end"] else "out" if p["out"] else "eased" if p["ease"] else
                   "worn" if self._energy(p, now) < WORN + 1e-9 else "")
            if why:
                return 0.0, why
        if a["d"] >= BOTH and b["d"] >= BOTH:
            return 0.0, "defy"
        if a["r"] >= BOTH and b["r"] >= BOTH and now < f_(pr.get("rest_to"), now + 1.0):
            return 0.0, "rest"
        return self._stroke(a, b), ""

    def _runs(self, dev):
        from . import economy as ECO
        return ECO.running(dev) and not (dev.get("st") or {}).get("vlv")

    def _worked(self, dev, t0, t1):
        """Game hours of lifting between two clock times (closed form: the lock's end, a shared rest's, the end of a
        session and the wear are clock times)."""
        pr, a, b = self._pr(dev), self.look(dev, 0), self.look(dev, 1)
        lo = max(t0, f_(pr.get("hand_to"), t0))
        if a["r"] >= BOTH and b["r"] >= BOTH:
            lo = max(lo, f_(pr.get("rest_to"), lo))
        if lo >= t1:
            return 0.0
        e = self._going(dev, lo)[0]
        if e <= 0.0:
            return 0.0
        hi = min([t1] + [p["end"] for p in (a, b) if p["end"] is not None] + [self._wear_t(dev, p, lo, e) for p in (a, b)])
        return e * max(0.0, hi - lo) / GH

    def _strain_x(self, dev, slot):
        a, b = self.look(dev, slot), self.look(dev, 1 - slot)
        return self._bias(dev) * (1.0 + CARRY_X * a["c"]) * (1.0 - CARRY_Y * b["c"]) * (1.0 - TRUE_X * clamp(f_(self._pr(dev).get("fit"))))

    def _strain(self, dev, slot, med, h):
        """h game hours of lifting on her strain (tick, bg and exposure: one rule)."""
        s = f_(med.get("strain"))
        return max(s, min(STRAIN_CAP, s + STRAIN_H * self._strain_x(dev, slot) * h))

    # -------------------------------------------------------------------------------------- a woman in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        p = self.place(dev, slot, now)
        p.update(FRESH, nid=n.id, en=f_(n.body.energy, 0.8), et=now, end=self._end(ah), out=_down(n.body))
        ah.pop("ywhy", None)

    @staticmethod
    def _end(tk):
        """Her session's end (her hold's, or the index mirror's of it), or None."""
        v = tk.get("end_t") if isinstance(tk, dict) else None
        return float(v) if _is(v) else None

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        p = self.place(dev, slot, now)
        out = _down(n.body)                                # (out cold she lifts nothing and wills nothing; it waits for her)
        p["c"], p["r"], p["d"] = (0.0, 0.0, 0.0) if out else self._heed(ah)
        p.update(ease=False, out=out, far=False, en=f_(n.body.energy, 0.8), et=now, end=self._end(ah))
        h = self._worked(dev, now - dtc, now)
        if h > 0.0:
            med = med_of(n)
            med["strain"] = self._strain(dev, slot, med, h)
            n.body.energy = p["en"] = max(min(p["en"], 0.05), p["en"] - ENERGY_H * self._bias(dev) * h)
        return self._words(H, dev, slot, n, ah, p, h, dtc, now)

    def _words(self, H, dev, slot, n, ah, p, h, dtc, now):
        """The event words her mind gets this second: from a change of the beam, or from a clock with a real floor."""
        ev, occ = [], dev["occ"]
        why, was = self._going(dev, now)[1], ah.get("ywhy")
        ah["ywhy"] = why
        if was is not None and why != was:
            if why == "one":
                ev.append("alone")
            elif why == "foul":
                ev.append("dry")
            elif why in LEVEL:
                ev.append("lock")
            elif was == "one":
                ev.append("joined")
        if ah.pop("drink_ev", None):
            ev.append("drink")
        other = occ[1 - slot] if len(occ) > 1 else None
        dfy = self.proc(dev).get("defy") or {}
        if dfy.get("parted") and n.id in (dfy.get("pair") or ()) and ah.get("yparted") != dfy["parted"]:
            ah["yparted"] = dfy["parted"]
            ev.append("parted")
        ah["yreal"] = f_(ah.get("yreal"), CHATTY_REAL) + 1.0
        if other and h > 0.0:
            q = self.look(dev, 1 - slot)
            if q["c"] >= BOTH and q["c"] > p["c"] and ah["yreal"] >= CHATTY_REAL and now - f_(ah.get("ycarry"), -1e18) >= CHATTY_S:
                ah["ycarry"], ah["yreal"] = now, 0.0
                ev.append("carried")
                H.devices.log(dev, "carry", name=_first(H, other))
            was_ch = p["ch"]
            p["ch"] = was_ch + p["c"] * h
            if was_ch < 1.0 <= p["ch"]:                    # a shift she carried for the other: a stand shared
                from . import social
                social.bond(H, n.id, other, social.TIE_SHARED, now)
        return ev

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her body failing, or her session over: the beam stands level until she is moved - for both of them."""
        self.place(dev, slot, now).update(ease=True, out=_down(n.body), far=False, c=0.0, r=0.0, d=0.0, en=f_(n.body.energy, 0.8), et=now,
                                          end=self._end(ah))
        return []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        super().catch_up(H, hive, dev, slot, n, ah, dtc, now)
        p = self.place(dev, slot, now)
        e = f_(n.body.energy, 0.8)
        n.body.energy = max(min(e, 0.09), e - LIVE_H * max(0.0, dtc) / GH - ENERGY_H * p["w"])
        p.update(w=0.0, wt=None, far=False, en=n.body.energy, et=now)

    # -------------------------------------------------------------------------------------- out of the world
    def _far(self, H, dev, t0):
        """Both places brought up to date for a step from t0: a woman out of the world heeds nothing but the row's own
        constants, and is worn from the time her body was last her own.  What stops the beam for her in the world stops
        it here: her session's end, a failing body; one who left it out cold stays so (nothing wakes a body out there)."""
        for i, nid in enumerate((dev.get("occ") or ())[:2]):
            p = self.place(dev, i, t0)
            if nid and nid not in H.s.npcs.active:
                p["c"], p["r"], p["d"] = self._heed(None)
                sm = H.s.npcs.index.get(nid) or {}
                tk = sm.get("taken") if isinstance(sm.get("taken"), dict) else {}
                p["end"] = self._end(tk) if tk.get("dev") in (None, dev.get("id")) else None
                p["ease"] = bool(sm.get("failing"))
                if not p["far"]:
                    p.update(far=True, et=t0 if p["et"] is None else p["et"], w=0.0, wt=t0)

    def _lifted(self, dev, t0, now):
        """The game hours lifted in a step, and every woman out of the world the wearier for them (once a step)."""
        h = self._worked(dev, t0, now)
        for p in self.proc(dev)["s"]:
            if p["nid"] and p["far"]:
                p["w"] += self._bias(dev) * h
                p["wt"] = now
        return h

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        self._far(H, dev, now - dtc)
        p = self.place(dev, slot, now - dtc)
        t0, both = now - dtc, _STEP.get(dev.get("id"))
        src = both[2] if both and both[0] <= t0 + 0.01 and now <= both[1] + 0.01 and nid in both[2]["occ"] else dev
        h = self._worked(src, t0, now)                       # (the step as it was with both of them there)
        med = sm_med(sm)
        med["strain"] = self._strain(src, slot, med, h)
        if p["wt"] is None or p["wt"] < now - 0.01:          # (time no work() has counted: her last moments out of the world)
            t0 = max(t0, f_(p["wt"], t0))
            p["w"] += self._bias(dev) * self._worked(dev, t0, now)
            p["wt"] = now

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        s = self.proc(dev).get("s")
        if isinstance(s, list) and slot < len(s):
            s[slot] = dict(FRESH)
        self._beam(H, hive, dev, H.now())

    # -------------------------------------------------------------------------------------- the device
    def _beam(self, H, hive, dev, now, mean=None):
        """The beam's state published from the one rule (mean: its stroke over the whole step that ends now)."""
        pr = self.proc(dev)
        st = dev["st"]
        e, why = self._going(dev, now)
        was = pr.get("why")
        pr["e"], pr["why"], pr["em"] = e, why, e if mean is None else mean
        a, b = self.look(dev, 0), self.look(dev, 1)
        st["sr"] = round(SR0 * e * clamp(f_(dev.get("mx"), 1.0), 0.6, 1.4), 1)
        st["lock"] = 0 if e > 0.0 else 1
        st["car"] = 0 if e <= 0.0 or max(a["c"], b["c"]) < BOTH else 1 if a["c"] >= b["c"] else 2
        st["vlv"] = 1 if st.get("vlv") else 0
        st["bias"] = round(self._bias(dev), 2)
        st["cell"] = 0 if self._socket(pr, now) else 1
        line = ((hive.get("eco") or {}).get("line") or {}) if isinstance(hive.get("eco"), dict) else {}
        st["cis"] = round(clamp(f_(line.get("water"))), 2)
        if was is not None and why != was:
            if why in LEVEL:
                H.devices.log(dev, "level", why=WHY[why])
            elif why == "defy":
                H.devices.log(dev, "defy")
            elif not why:
                H.devices.log(dev, "rock")
        return e, why

    def work(self, H, hive, dev, dtc, now):
        pr = self.proc(dev)
        occ = dev.get("occ") or [None, None]
        if f_(pr.get("hand_to")) > now + LEVEL_S + 1.0:       # (no hand locks it for longer: junk in a save)
            pr.pop("hand_to")
        self._far(H, dev, now - dtc)
        _STEP[dev.get("id")] = (now - dtc, now, dict(dev, occ=list(occ), proc=dict(pr, s=[dict(p) for p in pr["s"]])))
        a, b = self.look(dev, 0), self.look(dev, 1)
        pair = [occ[0], occ[1]] if occ[0] and occ[1] else None
        pr["bond"] = round(_tie(H, *pair), 4) if pair else 0.0
        # a shared rest holds half a game hour; then the pivot's own weight swings the beam on
        if pair and a["r"] >= BOTH and b["r"] >= BOTH:
            if now >= f_(pr.get("rest_from"), -1e18):
                pr["rest_to"], pr["rest_from"] = round(now + REST_S, 1), round(now + REST_S + REST_GAP, 1)
        h = self._lifted(dev, now - dtc, now)
        self._drain(hive, dev, now)
        why = self._beam(H, hive, dev, now, h * GH / dtc if dtc > 0.0 else None)[1]
        self._defiance(H, dev, pair, why == "defy", dtc, now)
        self._restarted(H, hive, dev, dtc, now)
        return shown(dev, ROW["st"])

    def _drain(self, hive, dev, now):
        """What the hive has really drunk and used of its water, units a game hour, read off the ledger twice an hour."""
        from . import economy as ECO
        eco = hive.get("eco") if isinstance(hive.get("eco"), dict) else {}
        used = f_(((eco.get("stats") or {}).get("used") or {}).get("water"))
        d = _DRAIN.get(dev.get("id"))
        if d is None or used < d[1] or now < d[0]:
            occ = {i: [o for o in (v.get("occ") or ()) if o] for i, v in (hive.get("devices") or {}).items()}
            held, _, loose = ECO.held_counts(hive, occ)
            _DRAIN[dev.get("id")] = (now, used, ECO.DRINK[0] * held + ECO.DRINK[1] * loose)
        elif now - d[0] >= 0.5 * GH:
            _DRAIN[dev.get("id")] = (now, used, (used - d[1]) * GH / (now - d[0]))

    def _dry(self, hive, dev, cis):
        """The cisterns over the next hours with no beam lifting, at the rate the hive uses water today."""
        from . import economy as ECO
        k = _DRAIN.get(dev.get("id"), (0.0, 0.0, 0.0))[2] / max(1.0, f_(ECO.cap_of(hive, "water"), 60.0))
        return [[i, round(max(0.0, cis - k * i), 3)] for i in range(0, 13, 2)]

    def _defiance(self, H, dev, pair, stopped, dtc, now):
        """The pair's refusal together, reported to the Cantor (its _plan_pairs parts them after a game hour of a shift)."""
        from . import alloc
        pr = self.proc(dev)
        d, sh = pr.get("defy"), alloc.shift_n(now)
        if not pair or not stopped:
            if isinstance(d, dict) and not d.get("parted") and (d.get("shift") != sh or (pair and d.get("pair") != pair)):
                pr.pop("defy", None)
            return
        if not isinstance(d, dict) or d.get("shift") != sh or d.get("pair") != pair:
            d = pr["defy"] = {"pair": pair, "s": 0.0, "shift": sh}
        d["s"] = f_(d.get("s")) + dtc
        if d.get("parted") and not d.get("told"):
            d["told"] = True
            H.devices.log(dev, "parted")

    def _restarted(self, H, hive, dev, dtc, now):
        """The restart chore's unseen fallback: the hive's own hand, after unseen_h with nobody near."""
        pr = dev["proc"]
        if self._runs(dev) or dev.get("broken"):
            pr.pop("halt_t", None)
            return
        t0 = pr.setdefault("halt_t", round(now - dtc, 1))
        if now - t0 >= UNSEEN_S["restart"] and unseen(H, dev) and has_caste(H, hive, "wright"):
            self.restart(H, hive, dev, "hive", push=False)

    def eco_units(self, hive, dev, res, occ_list):
        """A beam's working units (its row's rates are a whole beam's): both ends, as it goes now."""
        both = [o for o in occ_list or () if not o.get("failing")]
        if len(both) < 2 or not self._runs(dev):
            return 0.0
        pr = self.proc(dev)
        e = clamp(f_(pr.get("em"), f_(pr.get("e"))))          # (over the whole step: a beat may be longer than her hours)
        if res != "water":
            return e
        tone = sum(clamp(f_((o.get("med") or {}).get("tone"), 0.8)) for o in both) / len(both)
        return e * (0.7 + 0.3 * clamp(f_(pr.get("bond")))) * (0.7 + 0.3 * tone) * (0.5 + 0.5 * self._bias(dev))

    def restart(self, H, hive, dev, by=None, push=True):
        """A Wright clears the valve (the chore's fn; the unseen fallback's): never the player's hand."""
        from . import economy as ECO
        try:
            if not hive_hand(H, hive, by) or dev.get("broken") or self._runs(dev):
                return False
            ECO.resume(dev, by, hive=hive)
            dev["st"]["vlv"] = 0
            self.proc(dev).pop("halt_t", None)
            H.devices.log(dev, "clear")
            self._beam(H, hive, dev, H.now())
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: clearing the yoke's valve", who=(dev or {}).get("id"))
            return False

    # -------------------------------------------------------------------------------------- her mind
    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """What the other end of the beam is like today, for scores(); and what the work does to her heart."""
        _, dev = H.devices.get(ah.get("dev"))
        yk = {"pair": False, "pt": 0.0, "pd": 0.0, "bond": 0.0, "why": "one"}
        occ = (dev or {}).get("occ") or ()
        if dev and len(occ) == 2:
            o = occ[1 - ah.get("slot", 0)]
            if o:
                q = self.look(dev, 1 - ah.get("slot", 0))
                m = H.s.npcs.active.get(o)
                med = (m.d.get("med") if m is not None else (H.s.npcs.index.get(o) or {}).get("med")) or {}
                yk.update(pair=True, pd=q["d"], pt=clamp((1.0 - self._energy(q, now)) * 0.8 + 0.6 * f_(med.get("strain"))),
                          bond=f_(self.proc(dev).get("bond")))
            yk["why"] = self._going(dev, now)[1]
        cm["yk"] = yk
        w = n.d.get("hollow_where")
        if c["strain"] > 0.25:
            n.mind.approach("discomfort", 0.15 + 0.5 * c["strain"], 0.04, None, "the bar has worn a groove across my shoulders", w, now)
        if yk["pair"] and yk["pt"] > 0.6 and yk["bond"] > 0.3:
            n.mind.approach("anxiety", 0.2 + 0.3 * yk["bond"], 0.02, None, "I can see her knees shaking at the far end", w, now)

    def scores(self, c, d, cm, now):
        yk = cm.get("yk") or {}
        pair, bond, pt, level = bool(yk.get("pair")), f_(yk.get("bond")), f_(yk.get("pt")), bool(yk.get("why", "one"))
        me = c["tired"]
        return {
            "lift": -1.0 if level else 0.45 + 0.3 * c["disciplined"] + 0.15 * bond - 0.25 * c["Ag"] - 0.2 * me,
            "carry": 0.4 * c["kind"] + 0.6 * (0.4 + 0.6 * bond) * pt + 0.15 * c["courage"] - 0.45 * me if pair and not level else -1.0,
            "rest": -1.0 if not pair else 1.1 * min(me, pt) + 0.3 * me - 0.27 + (0.35 if level else 0.0),
            "defy": -0.06 + 0.5 * d["resist"] + 0.4 * f_(yk.get("pd")) + 0.1 * c["proud"] if pair and yk.get("why") in ("", "defy", "rest") else -1.0,
            "answer": 0.42 + 0.35 * c["outgoing"] + 0.3 * bond + (0.2 if level else 0.0) - 0.3 * me - 0.3 * c["F"] if pair else -1.0,
            "wait": 0.4 + 0.25 * c["curious"] + 0.2 * c["F"] if level else -1.0,
        }

    def body_text(self, n, now):
        s, e = f_((n.d.get("med") or {}).get("strain")), f_(n.body.energy, 1.0)
        if e < 0.2:
            return "There is nothing left in your legs; the beam moves you more than you move it."
        if s > 0.35:
            return "The bar has worn a groove across your shoulders, and your knees shake on every rise."
        return "The bar lies across your shoulders and your knees have learned the stroke."

    # -------------------------------------------------------------------------------------- what the panel reads
    def _med(self, n, sm):
        m = n.d.get("med") if n is not None else (sm or {}).get("med")
        return m if isinstance(m, dict) else {}

    def exposure(self, H, hive, dev, slot, n, sm):
        now = H.now()
        h = self._worked(dev, now, now + min(GH, P.horizon_s(H, hive, dev, slot, self, n, sm)))
        med = self._med(n, sm)
        return {"strain": self._strain(dev, slot, med, h) - f_(med.get("strain")), "energy": ENERGY_H * self._bias(dev) * h}

    def lamp(self, H, hive, dev):
        if not self._runs(dev) or not any(dev.get("occ") or ()):
            return None
        return "level" if self._going(dev, H.now())[1] else None

    def vitals(self, H, dev, slot, n, sm):
        return {"strain": round(clamp(f_(self._med(n, sm).get("strain"))), 2)}

    def emergency(self, H, hive, dev, slot):
        """The beam caught level at once."""
        self.proc(dev)["hand_to"] = round(H.now() + LEVEL_S, 1)

    def pins(self, H, hive, dev, lid):
        return self._cam(dev)

    def _cam(self, dev):
        k = sum(ord(ch) for ch in str(dev.get("id")))
        return [[((k >> r) + i * (r + 2)) % 3 == 0 for i in range(6)] for r in range(3)]

    def vals(self, H, hive, dev, slot, n, sm):
        now, pr = H.now(), self.proc(dev)
        st = dev["st"]
        occ = (list(dev.get("occ") or ()) + [None, None])[:2]
        e, why = self._going(dev, now)
        k = slot if slot in (0, 1) else 0
        p, q = self.look(dev, k), self.look(dev, 1 - k)
        med, bond = self._med(n, sm), clamp(f_(pr.get("bond")))
        strain = clamp(f_(med.get("strain")))
        ses, npcs = [], H.s.npcs
        for i, o in enumerate(occ):
            m = npcs.active.get(o) if o else None
            mm = self._med(m, npcs.index.get(o) if o else None)
            ses.append({"o": o, "st": clamp(f_(mm.get("strain"))), "tone": clamp(f_(mm.get("tone"), 0.8)), "en": clamp(f_(m.body.energy) if m is not None else self._energy(self.look(dev, i), now)),
                        "out": self.look(dev, i)["out"] if m is None else _down(m.body),
                        "name": P._txt(_first(H, o)) if o else "-"})
        tone = 0.5 * (ses[0]["tone"] + ses[1]["tone"])
        water = 8.0 * e * (0.7 + 0.3 * bond) * (0.7 + 0.3 * tone) * (0.5 + 0.5 * self._bias(dev)) * f_(dev.get("mx"), 1.0)
        cis, sr = clamp(f_(st.get("cis"))), f_(st.get("sr"))
        hz = sr / 60.0
        th = math.sin(2.0 * math.pi * hz * now) if sr > 0 else 0.0
        mode = ("out cold" if ses[k]["out"] else "carrying for both" if p["c"] >= BOTH else "resting" if p["r"] >= BOTH else "refusing" if p["d"] >= BOTH else "lifting" if e > 0 else "standing")
        here = bool(occ[k])
        return {
            "level": bool(why), "fouled": bool(st.get("vlv")), "held": sum(1 for o in occ if o), "rate": round(sr / SR0, 3),
            "stroke": round(sr, 1), "state": WHY[why], "bond": round(bond, 2), "water": round(water, 2),
            "who": mode if here else "-", "slot_en": round(ses[k]["en"], 2) if here else None,
            "load": round(e * self._strain_x(dev, k), 2) if here else 0.0, "other": round(e * self._strain_x(dev, 1 - k), 2) if occ[1 - k] else 0.0,
            "fit": round(clamp(f_(pr.get("fit"))), 2), "carry": round(p["c"], 2), "pcarry": round(q["c"], 2),
            "partner": ses[1 - k]["name"], "ptired": round(clamp(1.0 - ses[1 - k]["en"]), 2) if occ[1 - k] else 0.0,
            "wave": {"hz": round(hz, 3), "amp": 0.7 * e, "ph0": 0.0 if k == 0 else 3.142},
            "bones": {b: {"frac": True} if (body_part(n.body, b) or {}).get("frac") else {"knit": 1.0} for b in ARMS} if here and n is not None else {},
            "awake": here and not (ses[k]["out"] if n is None else n.body.unconscious),
            "face": {"brow": round(clamp(0.2 + strain), 2), "eyes": 0.0 if ses[k]["out"] else round(clamp(0.3 + 0.7 * ses[k]["en"]), 2), "mouth": round(clamp(0.3 + 0.5 * strain), 2)},
            "word": ("The beam stands level: %s." % WHY[why]) if why else "She bends as %s rises." % (ses[1 - k]["name"] if occ[1 - k] else "the other end"),
            "spent": round(p["ch"], 2),
            "train": {"e": {"a": round(e, 2), "b": round(e, 2), "p": round(e, 2), "w": round(clamp(water / 8.0), 2), "c": round(clamp(water / 8.0), 2)},
                      "n": {"valve": 2 if st.get("vlv") else 0, "cis": 1 if cis < 0.4 else 0}},
            "beam": {"angle": round(0.035 * th, 4), "cells": [1 if occ[0] else 0, 1 if occ[1] else 0]},
            "tanks": [round(clamp(cis * 3.0 - i), 2) for i in range(3)],
            "ribs": {"cells": [round(clamp(e * (0.5 + 0.5 * math.sin(now * 0.5 + i))), 2) for i in range(8)]},
            "dry": {"pts": self._dry(hive, dev, cis), "now": 0},
            "hall": {"tok": [{"id": "t%d" % i, "e": "e%d" % i, "t": round((now * 0.06 + 0.5 * i) % 1.0, 2), "tone": 0, "label": "a stroke"}
                             for i in (0, 1) if e > 0], "e": {}},
            "cam": self._cam(dev), "occ": occ[k],
            "pair": [{"who": s["name"], "en": "%d%%" % round(100 * s["en"]), "st": "%d%%" % round(100 * s["st"]), "do": "carries" if st.get("car") == i + 1 else
                      "is out cold" if s["out"] else "stands" if why else "lifts"} for i, s in enumerate(ses) if s["o"]],
            "valve": "fouled" if st.get("vlv") else "sound",
            "piston": "still" if why else "lifting",
            "defied": round(f_((pr.get("defy") or {}).get("s")) / GH, 2),
            "left": T.held_words(max(0.0, f_(pr.get("hand_to")) - now)) if why == "hand" else "-",
            "lampcell": self._socket(pr, now),
        }

    # -------------------------------------------------------------------------------------- the player's verbs
    def do_level(self, H, hive, dev, slot, arg, by, conn):
        self.proc(dev)["hand_to"] = round(H.now() + LEVEL_S, 1)
        self._beam(H, hive, dev, H.now())
        H.devices.touch(dev, now=True)

    def do_drink(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get(dev["occ"][slot])
        if n is None:
            return T.WHY["far"]
        if n.body.unconscious:                             # (nothing is poured into a woman who cannot swallow it)
            return NO_DRINK
        n.body.thirst = max(0.0, f_(n.body.thirst) - 0.4)
        n.d.setdefault("ahold", {})["drink_ev"] = True
        H.devices.log(dev, "drink", slot=slot + 1)

    def do_true(self, H, hive, dev, slot, arg, by, conn):
        pr = self.proc(dev)
        pr["fit"] = max(f_(pr.get("fit")), clamp(f_(arg)))   # (how true the lock judged it; a poor set never undoes a good one)

    def do_foul(self, H, hive, dev, slot, arg, by, conn):
        dev["st"].update(vlv=1, on=False)              # (its effect "stop" is the ledger's part)
        H.devices.log(dev, "foul", 1)
        self._beam(H, hive, dev, H.now())
        H.devices.touch(dev, now=True)

    def do_latch(self, H, hive, dev, slot, arg, by, conn):
        return None                                    # (its effect: lockout)

    do_sigil = do_latch

    def do_miscount(self, H, hive, dev, slot, arg, by, conn):
        return None                                    # (its effect: what the ledger holds of the two is out of date)

    @staticmethod
    def _socket(pr, now):
        """The left socket has its light (a taken cell grows again in a game day)."""
        return pr.get("cell_t") is None or not 0.0 <= now - f_(pr["cell_t"]) < 24 * GH

    def do_lamp(self, H, hive, dev, slot, arg, by, conn):
        self.proc(dev)["cell_t"] = round(H.now(), 1)
        dev["st"]["cell"] = 1              # (this and nothing else: the beam's own state is the beat's to publish)
        H.devices.touch(dev, now=True)

    # ================================================================================================ the table
    controls = P.Controls(
        head=[W.gauge("cistern", "Cisterns", src="line.water", lo=0, hi=1, dec=2, marks=[(0.4, "the drinking reserve", 1)],
                      bands=[(0.0, 0.4, 1)], tip="What the beams have lifted. Drinking is served first and never stops.")],
        tabs={
            "held": [
                W.meter("bond", "Their bond", src="fn:bond", lo=0, hi=1, marks=[(0.5, "enough to be yoked together", 0)],
                        tip="What they are to each other. The water comes easier for it."),
                W.section("her", "Under the bar", [
                    W.meter("strain", "Strain", src="med.strain", lo=0, hi=1, marks=[(STRAIN_CAP, "she is moved on", 2)]),
                    W.bars("loads", "Who bears it", items=[("load", "This end", "fn:load"), ("other", "The far end", "fn:other")], hi=1.5, scope="slot"),
                    W.bones("bones", "Hands and forearms", ["l_forearm", "r_forearm", "l_hand", "r_hand"], src="fn:bones", scope="slot"),
                    W.face("face", "Her face", src="fn:face", scope="slot")]),
                W.wave("knees", "Her stroke", src="fn:wave", shape="sine", scope="slot"),
                W.readout("far", "The far end", rows=[("partner", "Who", "fn:partner"), ("ptired", "How spent", "fn:ptired"),
                                                      ("pcarry", "Carrying for her", "fn:pcarry"), ("spent", "Hours she has carried", "fn:spent")], scope="slot"),
                W.note("word", "The beam now", src="fn:word", scope="slot"),
                W.dial("bias"), W.button("drink"), W.lock("bar"), W.seq("out"), W.phrases("speak"), W.phrases("tap"), W.button("both")],
            "machine": [
                W.flow("train", "From knees to cistern", src="fn:train",
                       nodes=[{"id": "w", "label": "West end", "x": 0, "y": 0.2, "kind": "bone"}, {"id": "o", "label": "East end", "x": 0, "y": 0.8, "kind": "bone"},
                              {"id": "skull", "label": "Pivot", "x": 0.3, "y": 0.5, "kind": "bone"}, {"id": "valve", "label": "Check valve", "x": 0.6, "y": 0.5, "kind": "gland"},
                              {"id": "cis", "label": "Cisterns", "x": 0.95, "y": 0.5, "kind": "gland"}],
                       edges=[{"id": "a", "a": "w", "b": "skull", "res": "torque"}, {"id": "b", "a": "o", "b": "skull", "res": "torque"},
                              {"id": "p", "a": "skull", "b": "valve", "res": "torque"}, {"id": "w", "a": "valve", "b": "cis", "res": "water"}]),
                W.readout("stroke", "Stroke", rows=[("stroke", "Strokes a minute", "fn:stroke"), ("state", "The beam", "fn:state"), ("water", "Water an hour", "fn:water"),
                                                    ("left", "The lock holds", "fn:left"), ("fit", "Bars true", "fn:fit")]),
                W.lamp("check", "Check valve", {"sound": ("Sound", 0), "fouled": ("Fouled", 2)}, src="fn:valve"),
                W.lamp("piston", "Piston", {"lifting": ("Lifting", 0), "still": ("Still", 1)}, src="fn:piston"),
                W.ring("beam", "The beam", n=2, src="fn:beam"), W.strip("tanks", "The three cisterns", n=3, src="fn:tanks"),
                W.series("ribs", "The windpipe", n=8, src="fn:ribs"),
                W.spark("strokes", "Strokes, the last minute", src="st.sr", n=60, hi=20, dec=1, every=1.0),
                W.map("hall", "Along the beam", decks=[3], nodes=[{"id": "n0", "label": "West end", "x": 0, "y": 0}, {"id": "sk", "label": "Skull", "x": 1, "y": 0},
                                                                  {"id": "n1", "label": "East end", "x": 2, "y": 0}, {"id": "well", "label": "Well", "x": 1, "y": 1}],
                      edges=[{"id": "e0", "a": "n0", "b": "sk"}, {"id": "e1", "a": "n1", "b": "sk"}, {"id": "e2", "a": "sk", "b": "well"}], src="fn:hall"),
                W.list("who", "At the bars", cols=[("who", "Name"), ("en", "Energy"), ("st", "Strain"), ("do", "Now")], src="fn:pair")],
            "hive": [
                W.meter("main", "Water in the cisterns", src="line.water", lo=0, hi=1, marks=[(0.15, "the mains stop here; drinking does not", 1)]),
                W.meter("beat", "The lung's rhythm", src="line.rhythm", lo=0, hi=1, tip="A steady rhythm quickens the stroke."),
                W.curve("dry", "If every beam stood still", src="fn:dry", xhi=12, yhi=1, xunit="h", marks=[(0.15, "vines and mist stop", 1)]),
                W.meter("defied", "Hours they have refused together", src="fn:defied", lo=0, hi=2, marks=[(1.0, "the hive parts them", 2)]),
                W.meter("salt", "Salt in the vaults", src="stock.salt", lo=0, hi=40, dec=0)],
            "tamper": [
                W.button("foul"), W.lock("latch"), W.button("sigil"), W.pins("cam", "The stroke counter's cam", rows=3, cols=6, src="fn:cam"), W.lock("counter"),
                W.button("lamp"), W.button("scale")]},
        slotmap={"layout": "pair", "names": ["west end", "east end"],
                 "fields": [("en", "Energy", "energy", "fn:slot_en"), ("strain", "Strain", "strain", "med.strain"), ("who", "Doing", "", "fn:who")]},
        dials=[Dial("bias", "Ease the bias", unit="x", hive=1.0, lim=0.4, step=0.05, dir=-1, tip="A lighter beam for both of them, and less water. A Wright's service puts it back.")],
        verbs=[
            Verb("level", "care", label="Lock the beam level", when=lambda c: "The beam is level." if c.v["level"] else None, tip="Both rest. It holds an hour."),
            Verb("drink", "care", on="slot", label="Draw water for her", cd=0.25 * GH, when=lambda c: "Nobody stands here." if not c.v["occ"] else None if c.v["awake"] else NO_DRINK),
            Verb("true", "care", label="Set the bars true", tip="Seated flat across their shoulders they strain them less."),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "breathe")),
            Verb("tap", "care", on="slot", label="Tap the beam", fx="tap", arg=ArgSpec.keys("hope", "together", "wait")),
            Verb("free", "release", on="slot", label="Unyoke her", fx="free",
                 when=lambda c: None if c.v["level"] else "Lock the beam level first: the other must never carry alone."),
            Verb("both", "release", label="Release both", fx="free_all", hold=3.0,
                 when=lambda c: "It takes two." if c.v["held"] < 2 else None if c.v["level"] else "Lock the beam level first."),
            Verb("sigil", "release", label="Show the latch a sigil", needs="sigil", hold=1.0, opens="latch", effect="lockout:2", tab="tamper"),
            Verb("foul", "sabotage", label="Foul the check valve", effect="stop", alarm=Alarm(found=0.05), when=lambda c: "It is fouled." if c.v["fouled"] else None,
                 tip="The pump lifts nothing until a Wright clears it. The reserve stays."),
            Verb("latch", "sabotage", label="Turn the bar's latch", effect="lockout:2"),
            Verb("miscount", "sabotage", label="Set the counter's cam", effect="stale:ledger"),
            Verb("lamp", "loot", label="Take the light from a socket", gives=("lumen_cell", 1), when=lambda c: None if c.v["lampcell"] else "Nothing more comes loose from that socket yet."),
            Verb("scale", "loot", label="Chip salt from the trough", effect="take:salt:1", cap_gh=1)],
        seqs=[Seq("out", "release", on="slot", label="Unyoke her", steps=[
            Step("level", done=lambda v: v["level"], label="Lock the beam level"),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["level"], why="Lock the beam level first: the other must never carry alone.")])],
        locks=[Lock("latch", "match", label="The bar's latch", verb="latch", sigil="sigil", ok_text="The latch turns over.", bad_text="It slips back."),
               Lock("counter", "pins", label="The counter's cam", verb="miscount"),
               Lock("bar", "align", label="How the bars hang", verb="true")],
        overload=True, hive_verbs=("restart", "retune"), toll={"rate": "fn:rate", "level": "fn:level"}, vit=("hr", "temp", "pain", "stress", "energy", "con"),
        states={"level": ("Level", 1)},
        cos=[Cos("cistern", "color", "Cistern glow", "#80e0c0"), Cos("orbit", "color", "Light in the sockets", "#6fd08a"),
             Cos("sway", "range", "Swing you see", 1.0, lo=0.2, hi=1.0, step=0.1), Cos("creak", "range", "Creak volume (what you hear)", 0.6, lo=0, hi=1, step=0.1)],
        presets={"Hive": {"cistern": "#80e0c0"}, "Deep": {"cistern": "#2456b0"}},
        looks={"lk_hum": 0.4},
        exposure=("strain", "energy"), procedure=("pr.e",))
