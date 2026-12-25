"""The Ichor Bellows (Uloura-Seth, "the breathing sleeves"; docs/hollow-kinds/bellows.md): block 578, deck 2.

An open ribbed bed.  Four sleeves of dark membrane on bone hoops, one round each arm and two round both her lower
legs together (at the ankles, below the knees), press in slow waves over her clothes; where long cloth lies over her calves
the leg sleeves hang slack over the rails.  One fine line in the inner elbow draws her blood through a membrane; the clear
fraction it keeps is the hive's ichor, and the rest goes back.

One rule moves her body, the ledger and the panel: Bellows.ahead(), in closed form, so a second, a background beat and the
panel's own promise (exposure) agree.  Rates are a game hour's (GH = 50 clock seconds).

* The draw: ML_GH = 35 ml of ichor, x the ledger's rate (power, the drip's water, rhythm, perfusion, anatomy: ECO.rate),
  x the wave dial, x (1 - 0.4 tense) - a woman who fights the sleeves gives less.  Plasma deficit PLASMA_ML a ml.  lumen
  +1 a LUMEN_ML ml.  It ends for good, whichever comes first, at: CAP_ML in the session, plasma 0.45, thirst 0.7, a
  systolic pressure under 95 (in the world).  Then her session is over and the hive is asked to move her on.
* The drip: the draw makes her thirsty (THIRST_GH at full pace); the drip gives back as much as the cisterns can
  (sat.water).  Dry cisterns slow the draw too.  The bed feeds her (the row's fed: the framework holds her thirst at
  FED_MAX), so what low cisterns do to her is told by her mouth, not by a rising thirst: mouth() - how thirsty she is, and
  how much of the drip is missing - is the one number her words, her pleading, her face and the panel read.
* The bladder: up to BLADDER_ML of her blood is out of her while the pump runs, less with the pressure dial.  It is
  counted in her blood loss (under 0.03 of it) and is hers: whenever the pump stops - the valve, a jam, no power, the
  end of a session - it runs back into her (DRAIN_S for a full one), and on every way out whatever is left is given
  back at once (give_back).  "Return the last draw" also sets the pump on its short loop: the bladder stays empty for
  the rest of her session.
* The crown: five flasks of FLASK_ML at the head of the bed.  Ichor goes by vein straight into the hive's bank; the crown
  shows the last of it that a Drone has not carried to the rest niches yet (proc.crown).  Back-flushing the pump
  bursts it: what stood in it is spoiled out of the bank.
* The valve: open, the pump stands and the sleeves go slack until a Wright closes it (restart) or a Keeper puts
  someone in.  A stop never moves the end of her session later: her end is first lowered to the finish she had.
* A holed tank (st.punct) and a burst crown (st.back) stay until a Wright's service or restart.
"""
import math

from ..core import errors
from ..core.rng import clamp
from . import cantor as CANTOR
from . import devices as DV
from . import economy as ECO
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from .dev_basic import _c, _h, from_spec
from .dev_cradle import (BMAX0, blood_mark, blood_now, every, f_, fresher, fx, has_caste, med_of, mirror, settle, shown,
                         sm_med, stamp, tell, unseen)
from .devices import DIRS, Kind, hive_hand, register
from .panel import Alarm, ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

GH = PM.GAME_HOUR                  # 50 clock seconds
ML_GH = PM.BELLOWS_ML              # 35 ml of ichor a game hour at the hive's pace ...
CAP_ML = PM.BELLOWS_CAP_ML         # ... and 300 ml a session
PLASMA_ML = 0.024 / 35.0           # her plasma deficit for each ml
PLASMA_STOP = 0.45
THIRST_GH = 0.04                   # her thirst a game hour of the full draw
THIRST_STOP = 0.7
SYS_STOP = 95.0                    # mm Hg
TENSE = 0.4                        # fighting the sleeves costs the hive up to this share
LUMEN_ML = 150.0                   # ml to a cell of lumen
BLADDER_ML = 100.0                 # ml of her blood in the bladder at the hive's pressure ...
FILL_S = 2.0                       # ... filling at 2 ml a clock second ...
DRAIN_S = 20.0                     # ... and a full one running back in 20 clock seconds
DRAIN = BLADDER_ML / DRAIN_S
FLASKS, FLASK_ML = 5, 60.0
CROWN_ML = FLASKS * FLASK_ML
VIAL_ML = 50.0
VIALS = 2                          # a player's hands are quick, not that quick
MEND_H = 6.0                       # an unseen Wright patches a holed tank and a burst crown by then
FRESH = {"who": None, "ichor_ml": 0.0, "bladder_ml": 0.0, "valve": False, "out": False, "short": False, "why": None,
         "snug": 0.0, "bare": None}          # bare: no cloth over her calves (None: nobody has looked yet)
LIMBS = (("l_arm", "Left arm"), ("r_arm", "Right arm"), ("l_leg", "Both ankles"), ("r_leg", "Below both knees"))
WHY_WORDS = {"full": "the session's three hundred is drawn", "thirst": "she is too dry", "plasma": "her plasma is low",
             "pressure": "her blood pressure is low"}
# an event word: at most once in so many clock seconds AND so many real ones (at 60x a clock minute is one second: a word
# without a real floor would hold her in its mode for ever, and nothing of her own mood would show)
EVENT = {"wave": (45.0, 30.0), "flask": (0.0, 30.0), "dry": (120.0, 40.0), "still": (0.0, 10.0), "warm": (0.0, 10.0)}
DRY = 0.5                          # a mouth this dry is felt, said and pleaded about
ST = {"wv": 0.1, "pr": 0.1, "fl": 0.05, "punct": 0, "back": 0}


def toward(v, to, up, down, secs):
    """v moved toward `to` in secs, at `up` or `down` a clock second."""
    return min(to, v + up * secs) if v < to else max(to, v - down * secs)


SENSELESS = "She is unconscious. Water would go down the wrong way."


def out_cold(n):
    """Nobody can drink like this: unconscious, or so nearly that her body's next tick will say so."""
    return bool(n.body.unconscious) or n.body.consciousness < 0.25


def bare_calves(n):
    """No long cloth over her lower legs, so the leg sleeves can go round them (kind_bellows.js clothed() reads the same off her
    model: more than 0.3 of the calf hidden and they hang over the rails)."""
    for inst in (getattr(n, "outfit", None) or {}).values():
        sh = DV._shape(inst)
        if sh.get("kind") in ("dress", "robe", "gown", "skirt", "coat") or sh.get("skirt"):
            if sh.get("length") in DV._LONG or sh.get("length") == "capri":
                return False
        elif sh.get("kind") == "apron" and sh.get("waist"):
            return False
    return True


@register
@from_spec
class Bellows(Kind):
    """The Ichor Bellows."""
    kind = "bellows"
    harsh = {"on": "up", "wv": "up", "pr": "up"}

    def st0(self, dev):
        return {"wv": 0.0, "pr": 0.0, "fl": 0.0, "punct": 0, "back": 0}

    def body_at(self, dev, slot, n=None):
        """On her back, her feet over the next cell.  A tall woman's hips lie further toward the foot, so that her head is under
        the crown and clear of the crest whatever her height (tests/kinds/bellows.py measures it on the people drawn)."""
        cx, ay, cz = _c(dev)
        dx, dz = DIRS[int(dev.get("f", 0)) & 3]
        k = 0.7425 * _h(n) - 0.45
        return [cx + dx * k, ay + 0.62, cz + dz * k], math.atan2(dx, dz)

    # ---------------------------------------------------------------------------------------------- the place's record
    def look(self, dev, slot):
        """The place's record for reading: a copy with defaults."""
        return dict(FRESH, **P._place(dev, slot))

    def place(self, dev, slot, who=None):
        """The place's record for writing; someone new starts a new session (what the last one left was given back on her
        way out)."""
        s = dev.setdefault("proc", {}).setdefault("s", [])
        while len(s) <= slot:
            s.append(dict(FRESH))
        if who is not None and s[slot].get("who") != who:
            s[slot] = dict(FRESH, who=who)
        return s[slot]

    def med(self, n, sm):
        m = (n.d.get("med") if n is not None else (sm or {}).get("med"))
        return m if isinstance(m, dict) else {}

    # ----------------------------------------------------------------------------------------------------- the one rule
    def pace(self, hive, dev):
        """The pump's pace as the ledger has it (0: stopped, jammed, broken, dark; 1: the hive's; at most 1.4)."""
        return ECO.rate(hive, dev) if ECO.running(dev) else 0.0

    def tense(self, ah):
        """How far she fights the sleeves, 0..1: her will in the world, the row's constant out of it."""
        return clamp(f_(ah.get("tense"))) if isinstance(ah, dict) else 0.1

    def short(self, dev):
        """How much of the drip is missing, 0..1: what the cisterns could not give of the water it asked for."""
        return 1.0 - clamp(f_((dev.get("sat") or {}).get("water"), 1.0))

    def mouth(self, dev, thirst):
        """How dry her mouth is, 0..1: her thirst as far as the bed lets it rise, felt a third while the drip runs full and
        wholly when no drop comes."""
        return clamp(clamp(f_(thirst) / DV.FED_MAX) * (0.35 + 0.65 * self.short(dev)))

    def parch(self, dev, n):
        """mouth() of her now, kept with this hold's own notes for what is asked without the machine (body_text)."""
        dry = round(self.mouth(dev, n.body.thirst), 3)
        rt = getattr(n, "ahold_rt", None)
        if isinstance(rt, dict):
            rt["parch"] = dry
        return dry

    def word(self, H, n, ah, key, now):
        """May this event word reach her now?  Its floors (EVENT) in clock seconds and in real ones."""
        clock, real = EVENT[key]
        rt = getattr(n, "ahold_rt", None)
        rt, t = rt if isinstance(rt, dict) else {}, H.s.tick_n * 0.05
        if 0.0 <= t - f_(rt.get("ev_" + key), -1e9) < real or not every(ah, key, now, clock):
            return False
        rt["ev_" + key] = t                              # (this hold's own notes, never saved)
        return True

    def ahead(self, hive, dev, s, plasma, thirst, tense, secs, wave=None):
        """What the next secs clock seconds do, in closed form: {"q" ichor ml, "on_s" seconds the draw runs, "rate" ml a
        clock second, "plasma", "thirst" (what is added), "bladder" (its ml at the end), "end" (why it is over, or None)}."""
        secs = max(0.0, secs)
        wave = f_(P.dial(dev, "wave"), 1.0) if wave is None else wave
        rate, end = 0.0, s.get("why")
        if not (s.get("valve") or s.get("out") or end):
            rate = ML_GH / GH * self.pace(hive, dev) * wave * (1.0 - TENSE * clamp(tense))
        dry = THIRST_GH / ML_GH * self.short(dev)          # her thirst for each ml the drip does not make good
        q = on_s = 0.0
        if rate > 0.0:
            room, end = CAP_ML - f_(s.get("ichor_ml")), "full"
            if (PLASMA_STOP - plasma) / PLASMA_ML < room:
                room, end = (PLASMA_STOP - plasma) / PLASMA_ML, "plasma"
            if thirst >= THIRST_STOP:
                room, end = 0.0, "thirst"
            elif dry > 0.0 and (THIRST_STOP - thirst) / dry < room:
                room, end = (THIRST_STOP - thirst) / dry, "thirst"
            room = max(0.0, room)
            if rate * secs >= room - 1e-9:
                q, on_s = room, min(secs, room / rate)
            else:
                q, on_s, end = rate * secs, secs, None
        full = 0.0 if s.get("short") or rate <= 0.0 else BLADDER_ML * f_(P.dial(dev, "press"), 1.0)
        b = f_(s.get("bladder_ml"))
        if on_s > 0.0:
            b = toward(b, full, FILL_S, DRAIN, on_s)
        b = toward(b, full if rate > 0.0 and end is None else 0.0, FILL_S, DRAIN, secs - on_s)
        return {"q": q, "on_s": on_s, "rate": rate if end is None else 0.0, "plasma": q * PLASMA_ML, "thirst": q * dry,
                "bladder": b, "end": end}

    def turn(self, H, hive, dev, slot, s, med, thirst, tense, secs, now):
        """One turn of the procedure on her place: the record moved, the ichor banked.  Returns (what ahead()
        said, ml of blood that left her - negative: came back)."""
        a = self.ahead(hive, dev, s, f_(med.get("plasma")), thirst, tense, secs)
        out = a["bladder"] - f_(s.get("bladder_ml"))
        s["bladder_ml"] = a["bladder"]
        if a["q"] > 0.0:
            was = f_(s.get("ichor_ml"))
            s["ichor_ml"] = CAP_ML if a["end"] == "full" else was + a["q"]
            med["plasma"] = f_(med.get("plasma")) + a["plasma"]
            med["draw_t"] = round(now - secs + a["on_s"], 1)      # (the daily draw budget: audit D6)
            self.bank(hive, dev, a["q"])
            pr = dev["proc"]
            if int(s["ichor_ml"] / FLASK_ML + 1e-9) > int(was / FLASK_ML + 1e-9):
                pr["rang"] = True
                H.devices.log(dev, "flask")
        if a["end"] and not s.get("why"):
            s["why"] = a["end"]
            self.over(H, dev, slot, a["end"], now)
        return a, out

    def bank(self, hive, dev, q):
        """q ml by vein into the hive's tanks, as they are drawn (a fluid is never a tray's), their trace of lumen into
        the battery; the crown shows them."""
        if ECO.is_v2(hive):
            ECO.put(hive, "ichor", q, dev)
            ECO.put(hive, "lumen", q / LUMEN_ML, dev)
        if not (dev.get("st") or {}).get("back"):
            pr = dev["proc"]
            pr["crown"] = min(CROWN_ML, f_(pr.get("crown")) + q)

    def over(self, H, dev, slot, why, now):
        """The draw has ended for good: said in the log, and her session is over (the framework asks the hive to move
        her on; her end is only ever lowered)."""
        H.devices.log(dev, "stop", why=WHY_WORDS.get(why, why))
        occ = dev.get("occ") or ()
        if slot < len(occ) and occ[slot]:
            DV.lower_end(H, occ[slot], now)

    # ------------------------------------------------------------------------------------------------ her, in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        s = self.place(dev, slot, n.id)
        s.update(FRESH, who=n.id, bare=bare_calves(n))
        ah["ichor_ml"] = 0.0
        st = dev.setdefault("st", {})
        if (dev.get("proc") or {}).get("valve") and not st.get("back"):
            self.close_valve(dev)                       # (the Keeper who latches her in closes it)
        mirror(n, med_of(n), now)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if not n.alive or not n.d.get("ahold"):
            return []
        med, b = med_of(n), n.body
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        s = self.place(dev, slot, n.id)
        s["ichor_ml"] = max(f_(s["ichor_ml"]), f_(ah.get("ichor_ml")))     # (one count, kept in two places)
        if s.get("bare") is None:                         # (put in out of the world: read when she is first seen)
            s["bare"] = bare_calves(n)
        ran = bool(s.get("ran"))
        held = f_(s.get("bladder_ml"))
        if not s.get("why") and s.get("ran") and b.sys_bp < SYS_STOP:
            s["why"] = "pressure"
            self.over(H, dev, slot, "pressure", now)
        a, out = self.turn(H, hive, dev, slot, s, med, b.thirst, self.tense(ah), f_(dtc), now)
        b.blood = min(b.blood_max, b.blood - out)
        if a["thirst"] > 0.0:
            b.thirst = min(1.0, b.thirst + a["thirst"])
        s["ran"] = a["rate"] > 0.0
        ah["ichor_ml"] = round(s["ichor_ml"], 2)
        mirror(n, med, now)
        self.show(hive, dev)
        tell(H, dev, ST)
        evs = []
        if (dev["proc"] or {}).pop("rang", None):
            evs.append("flask")
        if ran and not s["ran"]:
            evs.append("still")
        if held > 1.0 >= s["bladder_ml"]:
            evs.append("warm")
        evs = [w for w in evs if self.word(H, n, ah, w, now)]
        if self.parch(dev, n) > DRY and self.word(H, n, ah, "dry", now):
            evs.append("dry")
        elif s["ran"] and self.word(H, n, ah, "wave", now):
            evs.append("wave")
        return evs

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Eased (the vital floor, or her session is over): nothing drawn, the sleeves slack, the bladder running back."""
        if not n.alive or not n.d.get("ahold"):
            return []
        med, b = med_of(n), n.body
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        s = self.place(dev, slot, n.id)
        held = f_(s.get("bladder_ml"))
        s["bladder_ml"] = toward(held, 0.0, FILL_S, DRAIN, max(0.0, f_(dtc)))
        b.blood = min(b.blood_max, b.blood + held - s["bladder_ml"])
        was, s["ran"], s["eased"] = bool(s.get("ran")), False, True
        mirror(n, med, now)
        self.show(hive, dev)
        s.pop("eased", None)
        tell(H, dev, ST)
        evs = (["still"] if was else []) + (["warm"] if held > 1.0 >= s["bladder_ml"] else [])
        return [w for w in evs if self.word(H, n, ah, w, now)]

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        settle(H, n, now, dtc, regen=True)
        dry = f_(self.place(dev, slot, n.id).pop("dry", 0.0))
        n.body.thirst = max(n.body.thirst, min(THIRST_STOP, n.body.thirst + dry))
        ah["ichor_ml"] = round(self.look(dev, slot)["ichor_ml"], 2)

    # -------------------------------------------------------------------------------------------- her, out of the world
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med = sm_med(sm)
        dtc = max(0.0, f_(dtc))
        s = self.place(dev, slot, nid)
        bmax = max(1000.0, f_(med.get("bmax"), BMAX0))
        a, out = self.turn(H, hive, dev, slot, s, med, 0.15 + f_(s.get("dry")), self.tense(None), dtc, now)
        if a["thirst"] > 0.0:
            s["dry"] = f_(s.get("dry")) + a["thirst"]              # (hers when she comes back: catch_up)
        dev["proc"].pop("rang", None)
        loss = blood_now(med, now)
        if out or loss is not None:
            blood_mark(med, max(0.0, f_(loss) + out / bmax), now)
        stamp(med, now)
        s["ran"] = False

    # ------------------------------------------------------------------------------------------------------- the machine
    def show(self, hive, dev):
        """The tile: how fast the sleeves' waves climb, how hard they press, how the crown stands."""
        st = dev.setdefault("st", {})
        run = 0.0
        for i, nid in enumerate(dev.get("occ") or ()):
            s = self.look(dev, i)
            if nid and not (s["valve"] or s["out"] or s["why"] or s.get("eased")):
                run = max(run, clamp(self.pace(hive, dev)))
        st["wv"] = round(run * f_(P.dial(dev, "wave"), 1.0), 2)
        st["pr"] = round(f_(P.dial(dev, "press"), 1.0), 2) if run > 0.0 else 0.0
        self.level(dev)

    def slack(self, dev):
        """The sleeves go slack and the crown is as it stands (what a player's act shows: never a wave started)."""
        st = dev.setdefault("st", {})
        st["wv"] = st["pr"] = 0.0
        self.level(dev)

    def level(self, dev):
        dev.setdefault("st", {})["fl"] = round(clamp(f_((dev.get("proc") or {}).get("crown")) / CROWN_ML), 3)

    def work(self, H, hive, dev, dtc, now):
        pr = dev.setdefault("proc", {})
        st = dev.setdefault("st", {})
        if (st.get("punct") or st.get("back")) and not dev.get("broken"):
            t0 = pr.setdefault("hurt_t", round(now - f_(dtc), 1))
            if now - t0 >= MEND_H * GH and unseen(H, dev) and has_caste(H, hive, "wright"):
                self.patch(dev)
        else:
            pr.pop("hurt_t", None)
        if ECO.is_v2(hive) and f_(pr.get("crown")) > ECO.stock_of(hive, "ichor"):
            pr["crown"] = max(0.0, f_(ECO.stock_of(hive, "ichor")))     # (the flasks empty as the wounded bathe)
        self.show(hive, dev)
        return shown(dev, ST)

    def patch(self, dev):
        """The tank's hole closed, new flasks blown."""
        dev.setdefault("st", {}).update(punct=0, back=0)
        dev.setdefault("proc", {}).pop("hurt_t", None)

    def halt(self, dev):
        """The valve: the pump stands until a Wright closes it."""
        dev.setdefault("st", {})["on"] = False
        dev.setdefault("proc", {}).update(stopped=True, valve=True)

    def close_valve(self, dev, by=None, hive=None):
        ECO.resume(dev, by, hive=hive)
        dev["proc"].pop("valve", None)
        for s in dev["proc"].get("s") or ():
            s.update(valve=False, out=False)

    def restart(self, H, hive, dev, by=None, push=True):
        """A Wright's hand: the valve shut, the cam freed, the line laid again, new flasks on the crown.  Never the
        player's hand."""
        try:
            if not hive_hand(H, hive, by) or dev.get("broken"):
                return False
            hurt = bool((dev.get("st") or {}).get("back"))
            if ECO.running(dev) and not hurt:
                return False
            dev.setdefault("proc", {})
            self.close_valve(dev, by, hive)
            dev["st"]["back"] = 0
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: restarting the Ichor Bellows", who=(dev or {}).get("id"))
            return False

    def retune(self, H, hive, dev, by):
        """A Wright's service: the dials back, and the tank and crown whole."""
        if not hive_hand(H, hive, by):
            return False
        moved = bool(super().retune(H, hive, dev, by))
        st = dev.get("st") or {}
        hurt = bool(st.get("punct") or st.get("back"))
        if hurt:
            self.patch(dev)
        return moved or hurt

    def crown_at(self, dev):
        cx, ay, cz = _c(dev)
        dx, dz = DIRS[int(dev.get("f", 0)) & 3]
        return [round(cx - dx * 0.3, 2), ay + 1.3, round(cz - dz * 0.3, 2)]

    def take_flasks(self, H, dev, n):
        """n whole flasks lifted off the crown, heard and seen."""
        pr = dev.setdefault("proc", {})
        n = min(int(n), int(f_(pr.get("crown")) / FLASK_ML + 1e-9))
        if n <= 0:
            return 0
        pr["crown"] = f_(pr.get("crown")) - n * FLASK_ML
        at = self.crown_at(dev)
        fx(H, {"t": "fx", "kind": "hollow_flask", "pos": at, "k": "ichor"}, at)
        return n

    def collect(self, H, hive, dev, by=None):
        """The collect chore: a Drone carries the full flasks to the Mending Hall's niches.  (Their ichor is in the
        hive's bank already: the bank counts it wherever it stands.)"""
        if by is not None and not hive_hand(H, hive, by):
            return False
        n = self.take_flasks(H, dev, FLASKS)
        if n:
            self.show(hive, dev)
            H.devices.touch(dev, now=True)
            return {"n": {"ichor": 0.0}, "q": []}       # (what she carries is counted already: nothing more to bank)
        return False

    # ------------------------------------------------------------------------------------------------- her way out
    def give_back(self, H, hive, dev, slot, nid, n):
        """The bladder's blood is hers: back into her body, or onto her blood clock out of the world."""
        s = self.place(dev, slot)
        ml = f_(s.get("bladder_ml"))
        s["bladder_ml"] = 0.0
        if ml <= 0.0:
            return 0.0
        if n is not None:
            n.body.blood = min(n.body.blood_max, n.body.blood + ml)
        else:
            sm = H.s.npcs.index.get(nid)
            if isinstance(sm, dict):
                med, now = sm_med(sm), H.now()
                loss = blood_now(med, now)
                if loss is not None:
                    blood_mark(med, max(0.0, loss - ml / max(1000.0, f_(med.get("bmax"), BMAX0))), now)
                    stamp(med, now)
        return ml

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        s = self.place(dev, slot)
        s.clear()
        s.update(FRESH)
        self.show(hive, dev)

    def emergency(self, H, hive, dev, slot):
        """The override: the pump stopped, the bladder back in her, the line out, all at once."""
        self.keep_end(H, hive, dev, slot)
        super().emergency(H, hive, dev, slot)
        self.halt(dev)
        self.place(dev, slot).update(valve=True, out=True)

    # ------------------------------------------------------------------------------------------------- her session's clock
    def session_s(self, H, hive, dev, slot, med):
        """300 ml at the hive's pace now (integration F-1): 8.6 game hours at 1.0."""
        return CAP_ML / (ML_GH * clamp(ECO.rate(hive, dev), 0.6, 1.4)) * GH

    def finish(self, H, hive, dev, slot, n, sm, wave=None):
        """The clock time her draw will be done at today's pace, or None."""
        s = self.look(dev, slot)
        ah = n.d.get("ahold") if n is not None else None
        plasma = f_(self.med(n, sm).get("plasma"))
        a = self.ahead(hive, dev, s, plasma, f_(getattr(getattr(n, "body", None), "thirst", None), 0.15), self.tense(ah), 0.0, wave)
        if a["rate"] <= 0.0:
            return None
        room = min(CAP_ML - f_(s.get("ichor_ml")), (PLASMA_STOP - plasma) / PLASMA_ML)
        return H.now() + max(0.0, room) / a["rate"]

    def exit_t(self, H, hive, dev, slot, n, sm):
        return self.finish(H, hive, dev, slot, n, sm)

    def keep_end(self, H, hive, dev, slot, wave=None):
        """Before anything that slows or stops the draw: her end lowered to the finish she had."""
        occ = dev.get("occ") or ()
        nid = occ[slot] if slot is not None and slot < len(occ) else None
        if nid:
            t = self.finish(H, hive, dev, slot, H.s.npcs.active.get(nid), H.s.npcs.index.get(nid) or {}, wave)
            if t is not None:
                DV.lower_end(H, nid, math.floor(t * 10.0) / 10.0)

    def scale_session(self, H, hive, dev, slot, p, old, new):
        for i in range(len(dev.get("occ") or ())):
            self.keep_end(H, hive, dev, i, wave=old)

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        if f_(self.look(dev, slot)["ichor_ml"]) >= 0.9 * CAP_ML:
            CANTOR.note(hive, nid, "best", kind=self.kind, now=now)

    def exposure(self, H, hive, dev, slot, n, sm):
        """What it will still take of her up to her projected exit: the tick's own rule over that time."""
        secs = P.horizon_s(H, hive, dev, slot, self, n, sm)
        s = self.look(dev, slot)
        ah = n.d.get("ahold") if n is not None else None
        thirst = f_(getattr(getattr(n, "body", None), "thirst", None), 0.15)
        a = self.ahead(hive, dev, s, f_(self.med(n, sm).get("plasma")), thirst, self.tense(ah), secs)
        push = f_(P.dial(dev, "press"), 1.0) * f_(P.dial(dev, "wave"), 1.0)
        return {"plasma_ml": a["q"], "pressure": push * a["on_s"] / GH, "thirst": a["thirst"]}

    def safe_circuit(self, H, hive, dev):
        """Nobody's line is in: the bed empty, or the line withdrawn and the bladder with it."""
        for i, nid in enumerate(dev.get("occ") or ()):
            s = self.look(dev, i)
            if nid and not (s["out"] and s["bladder_ml"] <= 1.0):
                return False
        return True

    def lamp(self, H, hive, dev):
        for i, nid in enumerate(dev.get("occ") or ()):
            s = self.look(dev, i)
            if nid and ECO.running(dev) and s["why"]:
                return "spent"
        return "valve" if (dev.get("proc") or {}).get("valve") and not dev.get("jam") else None

    # ------------------------------------------------------------------------------------------------- her mind
    def scores(self, c, d, cm, now):
        """Her modes: the sleeves' slow waves lull (drift), a dry mouth pleads, a calm eye follows the drops up into the
        flasks (watch), a frightened or angry one pulls against the hoops (struggle)."""
        wv = f_((c.get("st") or {}).get("wv"))
        dry = f_(cm.get("bel_dry"))
        lull = min(0.35, c["held_d"] / 1200.0) * wv
        return {
            "struggle": d["resist"] + (0.0 if wv > 0.0 else -0.15),
            "drift": d["numb"] + lull + 0.3 * c["tired"] + (0.15 if c.get("night") else 0.0) - 0.3 * c["F"],
            "plead": max(d["plead"], -0.4 + 1.3 * dry),
            "watch": d["watch"] + 0.15 + (0.15 if wv <= 0.0 else 0.0),
            "endure": d["endure"],
            "despair": d["despair"],
        }

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """What it does to her, second by second."""
        w = n.d.get("hollow_where")
        b, m = n.body, n.mind
        dev = H.devices.get(ah.get("dev"))[1] or {}
        dry = cm["bel_dry"] = self.parch(dev, n)
        st, s = dev.get("st") or {}, self.look(dev, int(ah.get("slot", 0) or 0))
        wv, pr = f_(st.get("wv")), f_(st.get("pr"))
        if wv > 0.0:
            m.approach("discomfort", (0.12 + 0.2 * pr) * (1.0 - 0.4 * f_(s.get("snug"))), 0.04, None,
                       "the sleeves climb my arms, over and over", w, now)
            if c["held_d"] > 120.0:                      # (a slow wave a body cannot help but breathe with)
                m.approach("anxiety", max(0.0, 0.25 - 0.1 * wv), 0.01, None, "my breath keeps falling in with it", w, now)
        if dry > DRY:
            m.approach("discomfort", 0.2 + 0.4 * (dry - DRY), 0.04, None, "my mouth is dry", w, now)
        if f_(self.med(n, None).get("plasma")) > 0.2:
            m.approach("fear", 0.2, 0.02, None, "there is less of me than there was", w, now)

    def body_text(self, n, now):
        med = self.med(n, None)
        out = []
        if f_(med.get("plasma")) > 0.25:
            out.append("A good part of your plasma has been drawn: you are light-headed and slow, and your rings turn loose on your"
                       " fingers.")
        else:
            out.append("The draw is slow and does not hurt much; what frightens you is how gentle it is.")
        rt = getattr(n, "ahold_rt", None)
        if isinstance(rt, dict) and f_(rt.get("parch")) > DRY:
            out.append("Your mouth is dry: the drip is not keeping up.")
        return " ".join(out)

    # ------------------------------------------------------------------------------------------------- the panel's readings
    def vitals(self, H, dev, slot, n, sm):
        s = self.look(dev, slot)
        return {"ichor_ml": int(round(s["ichor_ml"])), "bladder_ml": int(round(s["bladder_ml"])),
                "deficit": round(clamp(f_(self.med(n, sm).get("plasma"))), 2)}

    def snap(self, H, dev, slot, n, ah):
        """What her sleeves do now, for the browser's pose and model."""
        st, s = dev.get("st") or {}, self.look(dev, slot)
        return {"wv": round(clamp(f_(st.get("wv"))), 2), "pr": round(clamp(f_(st.get("pr"))), 2),
                "bl": round(clamp(s["bladder_ml"] / BLADDER_ML), 2), "ln": 0 if s["out"] else 1}

    def vals(self, H, hive, dev, slot, n, sm):
        st, pr, now = dev.get("st") or {}, dev.get("proc") or {}, H.now()
        occ = dev.get("occ") or ()
        nid = occ[slot] if slot is not None and slot < len(occ) else None
        s = self.look(dev, slot if slot is not None else 0)
        ah = n.d.get("ahold") if n is not None else None
        med = self.med(n, sm)
        plasma = f_(med.get("plasma"))
        thirst = f_(getattr(getattr(n, "body", None), "thirst", None), 0.15)
        tense = self.tense(ah) if nid else 0.0
        a = self.ahead(hive, dev, s, plasma, thirst, tense, 0.0)
        eased = (ah or {}).get("ease")                           # (her body failing: Bellows.ease draws nothing)
        rate = a["rate"] * GH if nid and not eased else 0.0
        wave, press = f_(P.dial(dev, "wave"), 1.0), f_(P.dial(dev, "press"), 1.0)
        on = rate > 0.0
        pace = clamp(self.pace(hive, dev))
        hz = 0.25 * (0.4 + 0.6 * pace * wave) if on else 0.0
        bl = s["bladder_ml"]
        crown = f_(pr.get("crown"))
        sat = clamp(f_((dev.get("sat") or {}).get("water"), 1.0))
        room = CAP_ML - s["ichor_ml"]
        limb = {}
        for i, (k, _) in enumerate(LIMBS):                       # (the four sleeves run a quarter wave apart)
            slack = i > 1 and s.get("bare") is False         # (cloth over her calves: that sleeve hangs over the rail)
            limb[k] = round(clamp(press * (0.55 + 0.45 * math.sin(math.tau * (hz * now + i * 0.25)))), 2) if on and not slack else 0.0
        if not nid:
            keeps = "Nobody lies here."
        elif s["why"]:
            keeps = "The draw is over: %s." % WHY_WORDS.get(s["why"], s["why"])
        elif s["out"]:
            keeps = "The line is out of her arm. Only the latches hold her."
        elif s["valve"]:
            keeps = "The valve is open. Her blood is running back." if bl > 1.0 else "The valve is open and the bladder empty."
        elif eased:
            keeps = "Her body is failing. The sleeves have gone slack until she is steadier, and her blood runs back."
        elif not on and ECO.running(dev) and sat <= 0.02:
            keeps = "The cisterns are dry. The pump stands, and no drop comes to her lips."
        elif not on:
            keeps = "The pump stands still." if not ECO.running(dev) else "The deck gives it no power."
        elif tense > 0.3:
            keeps = "She pulls against the hoops: the waves break on her arms and the flasks fill slower."
        elif sat < 0.9:
            keeps = "The cisterns are low. The drip gives back only part of what the draw takes."
        elif s.get("bare") is False:
            keeps = "Slow waves up her arms. The two leg sleeves hang slack over the rails: there is cloth in their way. A drop goes up the line about every breath."
        else:
            keeps = "Slow waves, wrist to shoulder and ankle to knee. A drop goes up the line about every breath."
        slow = [{"what": "Power on this deck", "share": self.pct(ECO.power_factor(hive, dev) if ECO.is_v2(hive) else 1.0)},
                {"what": "Water in the cisterns", "share": self.pct(sat)},
                {"what": "The hall's beat, its blood, its skill", "share": self.pct(f_(dev.get("mx"), 1.0))},
                {"what": "The wave dial", "share": self.pct(wave)},
                {"what": "Her will", "share": self.pct(1.0 - TENSE * tense)}]
        left = min(12.0, room / rate) if on else 0.0
        pts = [[0.0, round(s["ichor_ml"], 1)]]
        if on:
            pts += [[round(left * i / 4.0, 2), round(min(CAP_ML, s["ichor_ml"] + rate * left * i / 4.0), 1)] for i in range(1, 5)]
        pts.append([12.0, pts[-1][1]] if pts[-1][0] < 12.0 else [12.01, pts[-1][1]])
        return {
            "occ": nid, "valve": s["valve"], "out": s["out"], "bladder": round(bl, 1), "short": s["short"], "why": s["why"],
            "senseless": n is not None and out_cold(n),
            "on": on, "ml": s["ichor_ml"], "stopped": not on, "snug": round(f_(s.get("snug")), 2), "thirst": thirst,
            "limbs": limb, "l_arm": limb["l_arm"], "r_arm": limb["r_arm"], "l_leg": limb["l_leg"], "r_leg": limb["r_leg"],
            "keeps": keeps,
            "rate": "%.0f ml an hour" % rate if on else "nothing",
            "left": T.held_words(room / rate * GH) if on else "-",
            "drip": "%d of 100 drops" % round(100 * sat) if on or (nid and sat < 1.0 and ECO.running(dev)) else "closed",
            "pace": "%.1f a minute" % (hz * 60.0) if on else "still",
            "loop": "short: the bladder stays empty" if s["short"] else "long: %d ml of her blood out" % round(bl),
            "tense": round(tense, 2),
            "wave": {"hz": round(hz, 3), "amp": round(0.9 * press, 2) if on else 0.0, "ph0": 0.0},
            "face": {"brow": round(clamp(0.2 + 0.8 * tense), 2), "eyes": 0.3 if tense < 0.3 else 0.9, "mouth": round(self.mouth(dev, thirst), 2)},
            "crown": [round(clamp(crown / FLASK_ML - i), 2) for i in range(FLASKS)],
            "full": int(crown / FLASK_ML + 1e-9), "crown_ml": crown,
            "sleeve": {"cells": [round(clamp(0.5 + 0.5 * math.sin(math.tau * (hz * now - i / 6.0))) * press, 2) if on else 0.0
                                 for i in range(6)]},
            "train": {"e": {"draw": 1.0 if on else 0.0, "back": round(clamp(bl / BLADDER_ML), 2) if nid else 0.0,
                            "clear": round(clamp(rate / ML_GH), 2), "vein": round(clamp(rate / ML_GH), 2),
                            "drip": round(sat, 2) if on else 0.0},
                      "n": {"bladder": 1 if bl > 1.0 else 0, "crown": 2 if st.get("back") else 0,
                            "tank": 2 if st.get("punct") else 0}},
            "stay": {"pts": pts, "now": 0},
            "slow": slow, "row": self.row_of(H, hive, dev),
            "drinks": self.drinkers(hive),
            "tank": "holed" if st.get("punct") else "whole",
            "glass": "burst" if st.get("back") else "whole",
            "stock": ECO.stock_of(hive, "ichor") if ECO.is_v2(hive) else 0.0,
            "halted": not ECO.running(dev), "safe": self.safe_circuit(H, hive, dev),
            "sys": round(n.body.sys_bp, 1) if n is not None else None,
        }

    @staticmethod
    def pct(v):
        return "%d%%" % round(100.0 * f_(v))

    def row_of(self, H, hive, dev):
        """The other beds of her hall: who lies in them and how far on she is."""
        out = []
        for d in (hive.get("devices") or {}).values():
            if d.get("kind") != self.kind or len(out) >= 8:
                continue
            nid = (d.get("occ") or [None])[0]
            who = P._txt(H.name_of(nid)) if nid else "empty"
            out.append({"bed": "this bed" if d is dev else P._txt(str(d.get("id", "")).split(":")[-1]), "who": who,
                        "ml": "%d ml" % round(self.look(d, 0)["ichor_ml"]) if nid else "-"})
        return out

    def drinkers(self, hive):
        """Who lives on the ichor of these beds: the hive's own kinds that are built."""
        kinds = [d.get("kind") for d in (hive.get("devices") or {}).values() if not d.get("broken")]
        rows = [("Rest niches", "rest", "their wounded mend faster"), ("Clot Spinnerets", "spinneret", "20 ml a bobbin"),
                ("Root Blooms", "bloom", "60 ml a cycle"), ("Mending Arbours", "arbour", "10 ml a splint")]
        return [{"what": lab, "n": str(kinds.count(k)), "use": use} for lab, k, use in rows]

    # ------------------------------------------------------------------------------------------------- the player's hand
    def do_retlast(self, H, hive, dev, slot, arg, by, conn):
        s = self.place(dev, slot)
        s["short"] = True
        H.devices.log(dev, "short")
        return P.Done("The bladder gives its blood back. The pump runs on its short loop now.")

    def do_valve(self, H, hive, dev, slot, arg, by, conn):
        self.keep_end(H, hive, dev, slot)
        self.halt(dev)
        self.place(dev, slot)["valve"] = True
        self.slack(dev)
        H.devices.log(dev, "stop", why="somebody opened the bleed valve")
        return P.Done("The sleeves go slack. The bladder starts to run back into her.")

    def do_withdraw(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot)["out"] = True

    def do_drip(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get(dev["occ"][slot])
        if n is None:
            return T.WHY["far"]
        if out_cold(n):                                  # (LESSONS 120: no water for a woman who cannot swallow it)
            return SENSELESS
        n.body.thirst = max(0.0, n.body.thirst - 0.12)

    def do_seat(self, H, hive, dev, slot, arg, by, conn):
        s = self.place(dev, slot)
        s["snug"] = max(f_(s.get("snug")), clamp(f_(arg)))

    def do_puncture(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("st", {})["punct"] = 1           # (its effect spoils the bank)

    def do_backflush(self, H, hive, dev, slot, arg, by, conn):
        """The crown's ichor is the bank's: named as this session's yield, which its effect takes out of the bank and books
        as spoiled."""
        pr = dev.setdefault("proc", {})
        ml = min(f_(pr.get("crown")), ECO.stock_of(hive, "ichor")) if ECO.is_v2(hive) else 0.0
        pr.setdefault("yield", {})["ichor"] = ml
        pr["crown"] = 0.0
        self.halt(dev)
        dev["st"]["back"] = 1
        self.slack(dev)
        at = self.crown_at(dev)
        fx(H, {"t": "fx", "kind": "hollow_flask", "pos": at, "k": "ichor"}, at)
        H.devices.log(dev, "burst", n=int(round(ml)))

    def do_cam(self, H, hive, dev, slot, arg, by, conn):
        for i in range(len(dev.get("occ") or ())):
            self.keep_end(H, hive, dev, i)               # (its effect is "jam": first her end, then the stop)
        H.devices.log(dev, "stop", why="the cam is caught")

    def do_rings(self, H, hive, dev, slot, arg, by, conn):
        return P.Done("The foot plate goes dark: this bed takes nobody for three hours.")

    do_sigil = do_rings

    def do_vials(self, H, hive, dev, slot, arg, by, conn):
        """As many vials as flasks lifted, their ichor out of the bank."""
        full = min(VIALS, int(f_((dev.get("proc") or {}).get("crown")) / FLASK_ML + 1e-9))
        if full <= 0:
            return "No flask is full."
        got = ECO.take_loot(H, hive, dev, "take:ichor_vial:%d" % VIALS, by, n=full)
        if not got.get("ok"):
            return T.WHY["nothing_left"]
        self.take_flasks(H, dev, got["n"])
        self.level(dev)
        return P.Done(items=got["items"])

    # ================================================================================================= the table
    controls = P.Controls(
        head=[W.gauge("ichor", "Ichor", src="s.ichor_ml", lo=0, hi=CAP_ML, unit="ml", dec=0, marks=[(CAP_ML, "the session's end", 1)],
                      scope="slot", tip="What this session has filtered from her plasma so far. At 300 the draw ends by itself.")],
        tabs={
            "held": [
                W.section("sleeves", "The four sleeves", [
                    W.bars("limbs", "Sleeve pressure", items=[(k, lab, "fn:" + k) for k, lab in LIMBS], scope="slot",
                           tip="They press through her clothes, never harder than this scale. A sleeve with cloth in its way hangs slack over the rail."),
                    W.wave("breath", "One wave, wrist to shoulder", src="fn:wave", shape="breath", scope="slot"),
                    W.dial("press"), W.dial("wave")]),
                W.section("body", "Her blood", [
                    W.gauge("bp", "Blood pressure", src="fn:sys", lo=70, hi=160, unit="mmHg", dec=0, marks=[(SYS_STOP, "the draw stops", 2)],
                            scope="slot"),
                    W.meter("plasma", "Plasma given", src="med.plasma", lo=0, hi=1, marks=[(PLASMA_STOP, "the draw stops", 2)]),
                    W.meter("thirst", "Thirst", src="vit.thirst", lo=0, hi=1, marks=[(THIRST_STOP, "the draw stops", 2)]),
                    W.meter("bladder", "The bladder", src="s.bladder_ml", lo=0, hi=120, unit="ml", dec=0,
                            tip="Her own blood, out of her and on its way back. It goes back when the pump stops.")]),
                W.readout("count", "This session", rows=[("rate", "Drawn", "fn:rate"), ("left", "Until it is done", "fn:left"),
                                                         ("drip", "Drip at her lips", "fn:drip"), ("loop", "The pump's loop", "fn:loop")],
                          scope="slot"),
                W.note("keeps", "What the bed is doing", src="fn:keeps", scope="slot"),
                W.face("face", "Her face", src="fn:face", scope="slot"),
                W.curve("stay", "If nobody comes", src="fn:stay", xhi=12, yhi=CAP_ML, xunit="h", yunit="ml", scope="slot"),
                W.seq("out"), W.lock("line"), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.flow("train", "From her arm to the hive", src="fn:train",
                       nodes=[{"id": "arm", "label": "Her arm", "x": 0, "y": 0.5, "kind": "bone"},
                              {"id": "bladder", "label": "Bladder", "x": 0.3, "y": 0.8, "kind": "gland"},
                              {"id": "comb", "label": "Membrane", "x": 0.55, "y": 0.5, "kind": "gland"},
                              {"id": "crown", "label": "Crown", "x": 0.8, "y": 0.2, "kind": "gland"},
                              {"id": "tank", "label": "Tank", "x": 1.0, "y": 0.6, "kind": "gland"},
                              {"id": "drip", "label": "Drip", "x": 0.2, "y": 0.1, "kind": "gland"}],
                       edges=[{"id": "draw", "a": "arm", "b": "bladder", "res": "haem"}, {"id": "back", "a": "bladder", "b": "arm", "res": "haem"},
                              {"id": "clear", "a": "bladder", "b": "comb", "res": "ichor"}, {"id": "vein", "a": "comb", "b": "crown", "res": "ichor"},
                              {"id": "store", "a": "crown", "b": "tank", "res": "ichor"}, {"id": "drip", "a": "drip", "b": "arm", "res": "water"}]),
                W.readout("wave_r", "Wave", rows=[("pace", "The sleeves' waves", "fn:pace")]),
                W.series("sleeve", "Six hoops of one sleeve", n=6, src="fn:sleeve"),
                W.strip("flasks", "The crown of flasks", n=FLASKS, src="fn:crown", labels=["1", "2", "3", "4", "5"],
                        tip="Sixty ml to a flask. A Drone carries the full ones to the hall where the hive's wounded lie."),
                W.spark("beat", "The waves, this last minute", src="st.wv", n=60, every=1.0),
                W.list("slow", "What sets the pace", cols=[("what", "What"), ("share", "Share")], src="fn:slow"),
                W.lamp("glass", "The crown", {"whole": ("Whole", 0), "burst": ("Burst", 2)}, src="fn:glass"),
                W.lamp("tank", "The tank", {"whole": ("Whole", 0), "holed": ("Holed", 2)}, src="fn:tank")],
            "hive": [
                W.meter("bank", "Ichor in the hive's tanks", src="stock.ichor", lo=0, hi=2400, unit="ml", dec=0),
                W.list("drinks", "Who lives on it", cols=[("what", "What"), ("n", "Built"), ("use", "What it takes")], src="fn:drinks"),
                W.list("row", "The beds of this hive", cols=[("bed", "Bed"), ("who", "Who lies there"), ("ml", "Drawn")], src="fn:row")]},
        dials=[
            Dial("press", "Pressure governor", unit="x", hive=1.0, lim=0.3, step=0.05, dir=-1,
                 tip="The sleeves press lighter, and less of her blood stands in the bladder."),
            Dial("wave", "Sleeve wave rate", unit="x", hive=1.0, lim=0.3, step=0.05, dir=-1, apply="scale_session",
                 tip="Slower waves draw less. Her session still ends when it would have.")],
        verbs=[
            Verb("retlast", "care", on="slot", label="Return the last draw", tip="Her blood runs back, and the bladder stays empty after.",
                 when=lambda c: None if c.v["bladder"] > 1.0 and not c.v["short"] else "The bladder is empty." if c.v["bladder"] <= 1.0 else "It is running back."),
            Verb("drip", "care", on="slot", label="Open the drip a little", cd=100.0, draws={"water": 0.03},
                 when=lambda c: SENSELESS if c.v["senseless"] else None if c.v["thirst"] > 0.05 else "She is not thirsty."),
            Verb("seat", "care", on="slot", label="Settle the line in her elbow", when=lambda c: "The line is out." if c.v["out"] else None),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "look")),
            Verb("tap", "care", on="slot", label="Tap the bed's rib", fx="tap", arg=ArgSpec.keys("hope", "together", "wait")),
            Verb("valve", "release", on="slot", label="Open the bleed valve", when=lambda c: "The valve is open." if c.v["valve"] else None),
            Verb("withdraw", "release", on="slot", label="Withdraw the line", hold=1.0,
                 when=lambda c: "The line is out." if c.v["out"] else "Open the bleed valve first." if not c.v["valve"]
                 else None if c.v["bladder"] <= 1.0 else "Wait for the bladder to empty."),
            Verb("free", "release", on="slot", label="Open the four limb latches", hold=2.0, fx="free",
                 when=lambda c: None if c.v["out"] else "Withdraw the line first."),
            Verb("sigil", "release", label="Show the foot plate a sigil", needs="sigil", hold=1.0, opens="plate", effect="lockout:3", tab="tamper"),
            Verb("puncture", "sabotage", label="Puncture the ichor tank", hold=1.0, noise=("hiss", 0.3), effect="stock_spoil:ichor:150",
                 alarm=Alarm(found=0.05, noise=("hiss", 0.3)),
                 when=lambda c: "It is holed already." if c.v["tank"] == "holed" else None if c.v["stock"] > 0 else "The tank is dry."),
            Verb("backflush", "sabotage", label="Back-flush the pump", hold=1.0, needs="safe_circuit", effect="stock_spoil:ichor:session",
                 alarm=Alarm(now=0.05, found=0.05, noise=("shatter", 0.7)),
                 when=lambda c: "The crown is burst already." if c.v["glass"] == "burst" else None if c.v["safe"] else "Only with the line withdrawn."),
            Verb("cam", "sabotage", label="Catch the sleeve cam", effect="jam", alarm=Alarm(now=0.05, found=0.05, noise=("clank", 0.5)),
                 when=lambda c: "The pump stands still already." if c.v["halted"] else None),
            Verb("rings", "sabotage", label="Turn the foot plate's rings", effect="lockout:3"),
            Verb("vials", "loot", label="Take ichor vials", effect="take:ichor_vial:%d" % VIALS,
                 when=lambda c: None if c.v["full"] >= 1 else "No flask is full.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
            Step("valve", done=lambda v: v["valve"]),
            Step(None, done=lambda v: v["valve"] and v["bladder"] <= 1.0, run=lambda v: v["valve"] and v["bladder"] > 1.0,
                 prog=lambda v: clamp(1.0 - v["bladder"] / BLADDER_ML), label="The bladder empties"),
            Step("withdraw", done=lambda v: v["out"], ready=lambda v: v["valve"] and v["bladder"] <= 1.0, why="Wait for the bladder to empty."),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["out"], why="Withdraw the line first.")])],
        locks=[Lock("line", "align", on="slot", label="The line in her elbow", verb="seat"),
               Lock("cam", "timing", label="The cam at slack water", verb="cam", ok_text="It catches between two waves.", bad_text="The hoops shrug it off."),
               Lock("plate", "match", label="The foot plate's rings", verb="rings", sigil="sigil", ok_text="The plate goes dark.", bad_text="A ring slips back.")],
        override="Spring the latches", overload=True, hive_verbs=("restart", "retune", "rekey"),
        toll={"ml": "s.ichor_ml", "stopped": "fn:stopped"}, states={"valve": ("Valve open", 1), "spent": ("Session done", 1)},
        cos=[Cos("glow", "color", "Sleeve and flask glow", "#7affb0"),
             Cos("sleeve", "swatch", "Sleeve membrane", "#2a2430", choices=["#2a2430", "#3a2426", "#1e2c2a", "#38323a"]),
             Cos("bone", "swatch", "Bone of the hoops", "#c9bfa4", choices=["#c9bfa4", "#a89a80", "#d8d2c4", "#8c8472"]),
             Cos("bead", "range", "Light of the drops", 0.7, lo=0, hi=1, step=0.05),
             Cos("wheeze", "range", "Wheeze (what you hear)", 0.6, lo=0, hi=1, step=0.1)],
        presets={"Hive": {"glow": "#7affb0"}, "Bile": {"glow": "#c8e070", "sleeve": "#3a2426"}, "Glass": {"glow": "#a8f0e8", "sleeve": "#1e2c2a", "bone": "#d8d2c4"}},
        looks={"lk_hue": "#7affb0"},
        logs={"stop": "The sleeves stopped: {why}", "flask": "A flask filled", "short": "The bladder ran back; the pump keeps its short loop",
              "burst": "The crown burst: {n} ml on the floor"},
        exposure=("plasma_ml", "pressure", "thirst"), procedure=("st.wv",))
