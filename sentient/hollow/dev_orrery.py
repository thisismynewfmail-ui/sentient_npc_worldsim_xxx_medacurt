"""The Haem Orrery (docs/hollow-kinds/orrery.md): three crossing rings of dark glass turn over a reclined woman.  Two
lines from her inner elbows fill a closed bowl over her; in the rings her blood parts; the dense red cells are kept, the
rest and a little brine go back into her.

The numbers (rates a game hour, 50 clock seconds)
* The draw: panel_math.orrery_rate(governor, power) = 58 ml at the hive's setting and full power, x the brine's (salt's)
  satisfaction, x (1 - 0.3 tense) while she fights the lines.  100 ml of it is one unit; a unit costs her 0.069 of
  med.hb.  The panel's gauge, its projection, the exposure, tick and bg all read rate(): one formula.
* What the bank gets is ml / 100 x the device's multiplier (rhythm, perfusion, calm, anatomy: how cleanly the rings part
  it).  A well-kept hive wastes less of her; it never takes more.
* The bowl holds up to 250 ml of her blood while the rings run (her blood loss counts it and what is parted; her body
  makes 0.02 of her blood back an hour, more than the rings take).  It fills over 20 clock seconds and runs back over 20:
  the panel's `ret`, a stop, her session's end, a dark deck.  A clamp alone leaves it where it is, for `ret`, and only as
  long as she is well: every stop below holds for a clamped draw too and sends the bowl home.  give_back
  returns what is left at once on every way out but death.
* The draw ends for good, the bowl running home, at Hb 11.0 (med.hb 0.25), at 290 ml (less, when the governor was turned
  down: what is left of the session shrinks with it), at 0.12 blood loss, under 0.6 consciousness, or after 60 s over
  130 beats a minute (before that it only waits for her heart).  Her session's end then moves up, never back.
* Each draw stamps med.draw_t (the hive's daily limit on every kind of draw).
* The rack: finished units stand in up to three sealed flasks for a Drone; with the rack full they go to the bank by vein.
  (haem is one of logistics' FLUIDS: logistics.put never fills a tray with it, so the rack is filled and emptied here.)

dev["proc"]: "s" [the place's record, FRESH below], "pend" ml parted since the last work, "sp" the rings' unrounded
speed, "halt_t", "rack_t" the clock times the unseen fallbacks count from.  The tile's st: sp the rings' speed 0..1, bowl
0..1, tilt the couch's 0..1, cw the counterweight shifted, fl flasks standing in the rack 0..3, ln her two lines
(0 out of her, 1 in and still, 2 drawing, 3 running home).
"""
import math

from ..core import errors
from ..core.rng import clamp
from . import alarm as AL
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_math as PM
from . import panel_text as T
from .dev_basic import _c, from_spec
from .dev_cradle import (BMAX0, REGEN, blood_mark, blood_now, every, f_, fresher, fx, has_caste, med_of, mirror, settle,
                         shown, sm_med, stamp, tell, unseen)
from .devices import DIRS, Kind, hive_hand, lower_end, register, yaw_of
from .panel import Alarm, ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

GH = PM.GAME_HOUR
CAP_ML = PM.ORRERY_CAP_ML            # 290 ml a session
HB_STOP = PM.ORRERY_HB_STOP          # med.hb 0.25: Hb 11.0
UNIT_ML = PM.HAEM_UNIT_ML            # 100 ml a unit of haem
HB_ML = PM.HB_PER_UNIT / UNIT_ML     # med.hb a ml
BOWL_ML = 250.0                      # her blood in the bowl and the rings while they run ...
BOWL_S = 20.0                        # ... filled, and returned, over this many clock seconds
TAIL_S = BOWL_S + 5.0                # from the draw's end to her session's: the bowl home, and a breath
FLOW = BOWL_ML / BOWL_S              # ml a clock second
LOSS_STOP, CON_STOP, HR_STOP, HR_BACK, HR_S = 0.12, 0.6, 130.0, 122.0, 60.0
EMPTY_ML = 1.0                       # the bowl counts as empty at this
TENSE_K, TENSE_BG = 0.3, 0.1         # her fight: up to 30 % off the draw; its share out of the world
SPIN_S = 9.0                         # clock seconds of the rings' lag behind what drives them
RACK = 3                             # sealed flasks the rack holds
UNSEEN = {"restart": 3.0, "unjam": 2.0, "collect": 2.0}      # game hours to the hive's unseen hand (the row's chores)
RACK_AT = (0.84, 1.2, -0.14)         # where a flask leaves the chute (kind_orrery.js's RACK, in the model's frame)
STEPS = {"sp": 0.05, "bowl": 0.05, "tilt": 0.1, "cw": 0, "fl": 1, "ln": 0}
OUT, STILL, DRAW, HOME = 0, 1, 2, 3  # st.ln, her circuit: out of her, in and still, drawing, running home
EVENT = {"bowl": (40.0, 25.0), "flask": (40.0, 25.0), "home": (20.0, 20.0), "brake": (20.0, 20.0)}  # at most once in (clock s, real s)
FRESH = {"who": None, "ml": 0.0, "cap": CAP_ML, "bowl": 0.0, "clamp": False, "lines": True, "stop": None,
         "warm": False, "back": False, "hr_s": 0.0, "wait": False, "tense": 0.0}
STOP_WORDS = {"hb": "Her haemoglobin is at the floor.", "ml": "The session's measure is drawn.",
              "loss": "Too much of her blood is out of her.", "con": "She is too faint for it.",
              "hr": "Her heart ran too fast for too long.", "end": "Her session is over."}


@register
@from_spec
class Orrery(Kind):
    kind = "orrery"

    def body_at(self, dev, slot, n=None):
        """On the couch: its seat 0.55 up and 0.15 behind the cell's middle (kind_orrery.js's SEAT is the same number)."""
        cx, ay, cz = _c(dev)
        dx, dz = DIRS[int(dev.get("f", 0)) & 3]
        return [cx - 0.15 * dx, ay + 0.55, cz - 0.15 * dz], yaw_of(dev.get("f", 0))

    # ------------------------------------------------------------------------------------------------ its records
    def st0(self, dev):
        return {"sp": 0.0, "bowl": 0.0, "tilt": 0.0, "cw": 0, "fl": 0, "ln": 0}

    def look(self, dev, slot=0):
        """The place's record for reading (a copy with defaults: vals and exposure never write)."""
        occ, rec = dev.get("occ") or (), P._place(dev, slot)
        nid = occ[slot] if 0 <= slot < len(occ) else None
        return self.sound(dict(dict(FRESH, who=nid, flow=bool(nid)), **(rec if rec.get("who") == nid else {})))

    @staticmethod
    def sound(s):
        """Its numbers inside what the machine can hold (a save may carry anything)."""
        for k, hi in (("ml", CAP_ML), ("cap", CAP_ML), ("bowl", BOWL_ML), ("hr_s", 1e6), ("tense", 1.0)):
            v = s.get(k)
            if type(v) is not float or not 0.0 <= v <= hi:
                s[k] = clamp(f_(v, FRESH[k]), 0.0, hi)
        return s

    @staticmethod
    def notes(dev):
        """dev["proc"], the machine's own notes (a save may carry anything there)."""
        if not isinstance(dev.get("proc"), dict):
            dev["proc"] = {}
        return dev["proc"]

    def place(self, dev, slot, nid=None, run=False):
        """The place's record for writing; someone new in the place (nid, or who the device says) starts a fresh one.
        Only the machine's own steps (run) ever write that the draw runs: a player's verb can end it, never begin it."""
        occ = dev.get("occ") or ()
        nid = nid or (occ[slot] if 0 <= slot < len(occ) else None)
        pr = self.notes(dev)
        rows = pr.get("s")
        if not isinstance(rows, list):
            rows = pr["s"] = []
        while len(rows) <= slot:
            rows.append(dict(FRESH))
        s = rows[slot]
        if not isinstance(s, dict):
            s = rows[slot] = dict(FRESH)
        for k, v in FRESH.items():
            s.setdefault(k, v)
        self.sound(s)
        if nid is not None and s["who"] != nid:
            s.clear()
            s.update(FRESH, who=nid)
        if run:
            s.setdefault("flow", True)
        return s

    @staticmethod
    def home(s):
        """What was hers is back in her: the bowl empty and the lines rinsed (by `ret`, or by the machine's own stop)."""
        return f_(s["bowl"]) <= EMPTY_ML and not s["flow"] and bool(s["back"] or s["stop"])

    @staticmethod
    def safe(s):
        """Nothing of her circuit is running: the bowl empty and the draw ended."""
        return f_(s["bowl"]) <= EMPTY_ML and not s["flow"]

    def safe_circuit(self, H, hive, dev):
        return all(not nid or self.safe(self.look(dev, i)) for i, nid in enumerate(dev.get("occ") or ()))

    # ------------------------------------------------------------------------------------------- the one formula
    def rate(self, hive, dev, tense=0.0):
        """ml a game hour the rings would part now, before her own limits."""
        if not ECO.running(dev) or not ECO.rate(hive, dev) > 0.0:
            return 0.0
        sat = min([clamp(f_(v, 1.0)) for v in (dev.get("sat") or {}).values()] or [1.0])
        return PM.orrery_rate(P.dial(dev, "gov"), P.power_at(hive, dev)) * sat * (1.0 - TENSE_K * clamp(tense))

    def eco_units(self, hive, dev, res, occ):
        """The ledger's question: how many women the machine works on now.  Nobody whose draw is over, clamped, eased or
        waiting for her heart: then it makes nothing of her, eats no salt for her and asks no heat."""
        if not ECO.running(dev):
            return 0.0
        n = 0.0
        for i, nid in enumerate(dev.get("occ") or ()):
            s = self.look(dev, i) if nid else None
            if s and s["flow"] and not s["wait"] and any(o.get("nid") == nid and not o["failing"] for o in occ):
                n += 1.0
        return n

    def drawing(self, hive, dev, s):
        """ml a game hour the rings part at this moment, as she lies there: slower while she fights the lines, nothing while
        the draw waits for her heart or is over.  The gauge, the rings' speed and with it their hum all read this one."""
        return self.rate(hive, dev, s["tense"]) if s["flow"] and not s["wait"] else 0.0

    @staticmethod
    def recall(dev, s, sm, ah=None):
        """What is with her says too how much was drawn this session: a record a save has lost never starts her measure
        over.  In the world her hold's own `drawn` (units), out of it the index's note [this machine's id, units]; the note
        is written anew when she is laid in and goes when she leaves (on_enter, on_free), so no session reads another's."""
        note = ((sm or {}).get("taken") or {}).get("drawn") if isinstance((sm or {}).get("taken"), dict) else None
        far = f_(note[1]) if isinstance(note, (list, tuple)) and len(note) == 2 and note[0] == dev.get("id") else 0.0
        s["ml"] = clamp(max(f_(s["ml"]), max(far, f_((ah or {}).get("drawn"))) * UNIT_ML), 0.0, CAP_ML)

    @staticmethod
    def remember(dev, s, sm, ah=None):
        """The measure so far, written where recall() reads it: in both worlds, so that whichever comes next knows it."""
        units = f_(s["ml"]) / UNIT_ML
        if ah is not None:
            ah["drawn"] = units
        if isinstance((sm or {}).get("taken"), dict):
            sm["taken"]["drawn"] = [dev.get("id"), units]

    @staticmethod
    def room(s, hb):
        """ml still to come before the session's measure or her Hb floor."""
        return max(0.0, min(f_(s["cap"], CAP_ML) - f_(s["ml"]), (HB_STOP - f_(hb)) / HB_ML)) if s["flow"] else 0.0

    @staticmethod
    def blood(H, nid, n, now):
        """(her blood loss, her full volume in ml), in the world or by the blood clock."""
        if n is not None:
            return n.body.blood_loss, max(1000.0, n.body.blood_max)
        med = Orrery.med_at(H, nid)
        return f_(blood_now(med, now)), max(1000.0, f_(med.get("bmax"), BMAX0))

    @staticmethod
    def bowl_room(s, loss, bmax):
        """ml the bowl still takes: up to 250, and never so much that the hour's draw would bring her to the loss stop."""
        return max(0.0, min(BOWL_ML - f_(s["bowl"]), (LOSS_STOP - 0.005 - loss) * bmax - PM.ORRERY_ML))

    def take(self, r, s, hb, loss, bmax, secs, regen=0.0):
        """(ml parted, ml into the bowl, did her blood end it) over the next secs clock seconds of a draw at r ml an hour.  However
        long the step, the two together never bring her past the loss stop; regen: the share of her blood her body makes
        back meanwhile, where the caller reckons it (out of the world)."""
        want, room = self.ahead(r, s, hb, secs), max(0.0, LOSS_STOP - loss + regen) * bmax
        ml = min(want, room)
        ran = ml / r * GH if r > 0.0 else 0.0
        fill = min(FLOW * (ran if ml < want else secs), self.bowl_room(s, loss, bmax), room - ml)
        return ml, max(0.0, fill), want - ml > 1e-6

    def ahead(self, r, s, hb, secs):
        """ml it parts over the next secs clock seconds at r ml an hour."""
        return min(r * max(0.0, secs) / GH, self.room(s, hb))

    @staticmethod
    def homing(s, live):
        """Is the bowl running back?  When the draw ended itself, by the panel's `ret`, or on a dead machine; a clamped
        draw alone keeps it where it is."""
        return not live or not s["flow"] and bool(s["back"] or s["stop"])

    def step(self, r, dev, s, med, dtc, loss, bmax, now, regen=0.0):
        """The procedure over dtc clock seconds at r ml an hour (rate()): (ml of her blood gone out of her, ml come back out of the bowl, the
        clock seconds of the step after the draw's end).  A closed form: one step of 1200 s is 1200 steps of one."""
        live, ml, fill, spare = r > 0.0, 0.0, 0.0, dtc
        if live and loss >= LOSS_STOP - 1e-6:
            self.halt(s, "loss")
        if live and s["flow"]:
            spare = 0.0
            if not s["wait"]:
                ml, fill, bled = self.take(r, s, med.get("hb"), loss, bmax, dtc, regen)
                s["ml"] = f_(s["ml"]) + ml
                s["bowl"] = f_(s["bowl"]) + fill
                med["hb"] = min(HB_STOP, f_(med.get("hb")) + ml * HB_ML)
                if ml > 0.0:
                    med["draw_t"] = round(now, 1)
                    pr = dev["proc"]
                    pr["pend"] = f_(pr.get("pend")) + ml
                if f_(med.get("hb")) >= HB_STOP - 1e-9:
                    self.halt(s, "hb")
                elif f_(s["ml"]) >= f_(s["cap"], CAP_ML) - 1e-6:
                    self.halt(s, "ml")
                elif bled:
                    self.halt(s, "loss")
                if not s["flow"]:
                    spare = max(0.0, dtc - ml / r * GH)      # (the bowl runs home in what is left of the step)
        home = min(FLOW * spare, f_(s["bowl"])) if self.homing(s, live) else 0.0
        s["bowl"] = max(0.0, f_(s["bowl"]) - home)
        return ml + fill, home, spare

    @staticmethod
    def halt(s, why):
        """The draw ends for good.  A draw the panel clamped gets its reason too: whatever would have sent the bowl home
        sends it home then (a player's clamp never leaves her worse than the machine alone would)."""
        if s["flow"] or not s["stop"]:
            s["flow"], s["stop"] = False, why

    def last_call(self, s, hold, now):
        """A clamped draw whose bowl still stands out of her: when her session has only the bowl's way home left, it is over,
        as it would be by itself.  So she has it back before the bands open, near and far."""
        end = f_((hold or {}).get("end_t"), None) if isinstance(hold, dict) else None
        if end is not None and not s["flow"] and f_(s["bowl"]) > EMPTY_ML and now >= end - TAIL_S:
            self.halt(s, "end")

    def left_s(self, hive, dev, s, hb, end, now):
        """Clock seconds the draw still runs as things stand: to her session's end, its measure or her floor."""
        r = self.rate(hive, dev)
        left = max(0.0, end - now)
        if not s["flow"] or r <= 0.0:
            return left
        return min(left, self.room(s, hb) / r * GH)

    def shorten(self, H, hive, dev, slot, r):
        """Before the draw slows or ends by a player's hand: her end lowered to the one she had coming at r ml an hour, so
        nothing done for her ever keeps her longer."""
        nid = (dev.get("occ") or [None])[slot]
        if not nid or r <= 0.0:
            return
        s = self.look(dev, slot)
        if s["flow"]:
            t = H.now() + self.room(s, self.med_at(H, nid).get("hb")) / r * GH + TAIL_S
            lower_end(H, nid, math.floor(t * 10.0) / 10.0)       # (it is kept in tenths: never a hair later)

    @staticmethod
    def med_at(H, nid):
        n = H.s.npcs.active.get(nid)
        m = n.d.get("med") if n is not None else (H.s.npcs.index.get(nid) or {}).get("med")
        return m if isinstance(m, dict) else {}

    def session_s(self, H, hive, dev, slot, med):
        """The lesser of the row's 5 game hours and what her own floor allows at the hive's full rate."""
        room = min(CAP_ML, max(0.0, (HB_STOP - f_((med or {}).get("hb"))) / HB_ML))
        return max(0.5, min(5.0, room / PM.ORRERY_ML)) * GH

    # -------------------------------------------------------------------------------------- a woman in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        s = self.place(dev, slot, n.id)
        s.clear()
        s.update(FRESH, who=n.id, flow=True)
        ah["hr130_s"] = 0.0
        self.remember(dev, s, H.s.npcs.index.get(n.id), ah)
        mirror(n, med_of(n), now)
        P.ensure_clues(H, hive, dev)                     # (the petals light their catches while she lies there, panel or no panel)

    @staticmethod
    def word(H, n, ah, key, now):
        """An event word, at most once in its clock seconds and in its real ones (at 60x a clock minute is a second)."""
        clock, real = EVENT[key]
        rt, t = getattr(n, "ahold_rt", None), H.s.tick_n * 0.05
        rt = rt if isinstance(rt, dict) else {}
        if t - rt.get("ev_" + key, -1e9) < real or not every(ah, key, now, clock):
            return False
        rt["ev_" + key] = t                              # (n.ahold_rt: this hold's own notes, never saved)
        return True

    def tense(self, ah):
        return KS.will(ah, "tense", TENSE_BG)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if not n.alive or not n.d.get("ahold"):
            return []
        med, b, evs = med_of(n), n.body, []
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        s = self.place(dev, slot, n.id, run=True)
        dtc = max(0.0, f_(dtc))
        bmax = max(1.0, b.blood_max)
        s["tense"] = tense = self.tense(ah)
        sm = H.s.npcs.index.get(n.id)
        self.recall(dev, s, sm, ah)
        # her heart: over 130 the draw waits; a minute of it and it is over.  (The count itself holds the latch down to 122,
        # not the waiting: a clamped draw has nothing to wait with, and its bowl must come home by the same minute)
        hot = b.hr > (HR_BACK if s["hr_s"] > 0.0 else HR_STOP)
        s["hr_s"] = f_(s["hr_s"]) + dtc if hot else 0.0
        s["wait"] = bool(hot and s["flow"])
        if s["hr_s"] >= HR_S:
            self.halt(s, "hr")
        if b.consciousness < CON_STOP:
            self.halt(s, "con")
        self.last_call(s, ah, now)
        bowl0, ml0, flow0 = f_(s["bowl"]), f_(s["ml"]), s["flow"]
        r = self.rate(hive, dev, tense)
        out, home, _ = self.step(r, dev, s, med, dtc, b.blood_loss, bmax, now)
        b.blood = min(b.blood_max, b.blood - out + home)
        self.remember(dev, s, sm, ah)
        ah["hr130_s"], ah["warm"] = round(f_(s["hr_s"]), 1), bool(s["warm"])
        mirror(n, med, now)
        # what she notices
        if bowl0 < BOWL_ML - 1e-6 <= f_(s["bowl"]) or int(ml0 / 50.0) < int(f_(s["ml"]) / 50.0):
            if self.word(H, n, ah, "bowl", now):
                evs.append("bowl")
        if bowl0 > EMPTY_ML >= f_(s["bowl"]) and self.word(H, n, ah, "home", now):
            evs.append("home")
        for k in ("flask", "brake"):
            if ah.pop(k + "_ev", None) and self.word(H, n, ah, k, now):
                evs.append(k)
        if s["stop"] and (flow0 or not s.get("told")):
            self.stopped(H, hive, dev, slot, n.id, s, med, now)
        self.show(hive, dev, now, dtc, r=r)
        tell(H, dev, STEPS)
        return evs

    def stopped(self, H, hive, dev, slot, nid, s, med, now):
        """The draw ended itself: written once, and her session's end drawn up to the bowl's return."""
        s["told"] = True
        lower_end(H, nid, now + max(BOWL_S, f_(s["bowl"]) / FLOW) + 5.0)
        if s["stop"] == "hb":
            try:
                H.devices.log(dev, "floor", hb="%.1f" % PM.hb_gdl(med.get("hb")))
            except Exception:
                errors.report("a Hollow device: the orrery's log", who=dev.get("id"))

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Her body failing, or her session over: nothing drawn, the bowl runs home."""
        if not n.alive or not n.d.get("ahold"):
            return []
        med, b = med_of(n), n.body
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        s = self.place(dev, slot, n.id, run=True)
        self.halt(s, "end")
        bowl0 = f_(s["bowl"])
        dtc = max(0.0, f_(dtc))
        r = self.rate(hive, dev)
        out, home, _ = self.step(r, dev, s, med, dtc, b.blood_loss, max(1.0, b.blood_max), now)
        b.blood = min(b.blood_max, b.blood - out + home)
        mirror(n, med, now)
        self.show(hive, dev, now, dtc, r=r)
        tell(H, dev, STEPS)
        return ["home"] if bowl0 > EMPTY_ML >= f_(s["bowl"]) and self.word(H, n, ah, "home", now) else []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        settle(H, n, now, dtc, regen=True)
        s = self.place(dev, slot, n.id, run=True)
        sm = H.s.npcs.index.get(n.id)
        self.recall(dev, s, sm, ah)
        self.remember(dev, s, sm, ah)

    # ----------------------------------------------------------------------------------- a woman out of the world
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med, dtc = sm_med(sm), max(0.0, f_(dtc))
        s = self.place(dev, slot, nid, run=True)
        s["tense"] = tense = self.tense(None)
        self.recall(dev, s, sm)
        self.last_call(s, sm.get("taken"), now)
        bmax = max(1000.0, f_(med.get("bmax"), BMAX0))
        loss = f_(blood_now(med, now - dtc))
        r = self.rate(hive, dev, tense)
        out, home, spare = self.step(r, dev, s, med, dtc, loss, bmax, now, REGEN * dtc / GH)
        loss = max(0.0, loss + out / bmax - REGEN * dtc / GH)     # (what her body makes back meanwhile)
        blood_mark(med, clamp(loss - home / bmax), now)
        stamp(med, now)
        self.remember(dev, s, sm)
        if s["stop"] and not s.get("told"):
            self.stopped(H, hive, dev, slot, nid, s, med, now)
        self.bank(H, hive, dev)
        self.show(hive, dev, now, dtc, spare, r)

    # ------------------------------------------------------------------------------------------------ the machine
    def show(self, hive, dev, now, step=0.0, spare=None, r=None):
        """The tile follows the machine: the rings' speed with their lag, the bowl, the couch, her lines, up to `now`
        (from its own clock, proc.t; a machine that never showed itself: over this step's clock seconds).  spare: the
        draw ended this many clock seconds before now; r: what rate() said of her in this step, where the caller has it."""
        st, pr = dev.setdefault("st", {}), self.notes(dev)
        s = self.look(dev, 0)
        held = bool((dev.get("occ") or [None])[0])
        r = self.rate(hive, dev, s["tense"]) if r is None else r
        up = r > 0.0
        idle = 0.1 if up else 0.0
        # (the draw's own share of the hive's rate: her fight, the governor, short power, all are seen and heard in the rings;
        # `flow` may have ended within this step: what ran before that ran at her last rate)
        run = max(idle, clamp(r / PM.ORRERY_ML)) if up and held and not s["wait"] else idle
        dtc = max(0.0, now - f_(pr.get("t"), now - step))
        pr["t"] = round(now, 3)
        after = 0.0 if s["flow"] else dtc if spare is None else min(dtc, spare)
        v, lag = f_(pr.get("sp")), 2.0 if st.get("cw") else SPIN_S
        for want, secs in ((run, dtc - after), (idle, after)):
            v += (want - v) * (1.0 - math.exp(-secs / lag))
        pr["sp"] = v
        st["sp"] = round(clamp(v), 2)
        st["bowl"] = round(clamp(f_(s["bowl"]) / BOWL_ML), 2) if held else 0.0
        st["tilt"] = 1.0 if held and s["flow"] and up else 0.4 if held and f_(s["bowl"]) > EMPTY_ML else 0.0
        st["ln"] = self.circuit(s, up) if held else OUT
        st["fl"] = int(f_((dev.get("tray") or {}).get("haem")) + 1e-9)

    def circuit(self, s, live):
        """st.ln: what her two lines do, as the panel says it."""
        if not s["lines"]:
            return OUT
        if f_(s["bowl"]) > EMPTY_ML and self.homing(s, live):
            return HOME
        return DRAW if live and s["flow"] and not s["wait"] else STILL

    def bank(self, H, hive, dev):
        """What was parted since the last beat: onto the rack while it has room, the rest by vein into the haem bank."""
        pr = self.notes(dev)
        pend, pr["pend"] = f_(pr.get("pend")), 0.0
        if pend <= 0.0 or not ECO.is_v2(hive):
            return
        q = pend / UNIT_ML * clamp(f_(dev.get("mx"), 1.0), 0.0, 1.4)
        tray = dev["tray"] if isinstance(dev.get("tray"), dict) else dev.setdefault("tray", {})
        have = f_(tray.get("haem"))
        add = min(q, max(0.0, RACK - have))
        tray["haem"] = have + add
        if q - add > 0.0:
            ECO.put(hive, "haem", q - add, dev)
        new = int(tray["haem"] + 1e-9) - int(have + 1e-9)
        if new > 0:
            self.flasked(H, dev, new)

    def work(self, H, hive, dev, dtc, now):
        self.bank(H, hive, dev)
        self.hands(H, hive, dev, dtc, now)
        if not any(dev.get("occ") or ()):
            self.show(hive, dev, now, dtc)                       # (nobody's tick or bg moves it: it shows itself)
        dev["st"]["fl"] = int(f_((dev.get("tray") or {}).get("haem")) + 1e-9)
        return shown(dev, STEPS)

    def flasked(self, H, dev, n):
        """A sealed flask let go down the chute."""
        (cx, ay, cz), (dx, dz), (x, y, z) = _c(dev), DIRS[int(dev.get("f", 0)) & 3], RACK_AT
        pos = [round(v, 3) for v in (cx - dz * x - dx * z, ay + y, cz + dx * x - dz * z)]
        fx(H, {"t": "fx", "kind": "hollow_flask", "pos": pos, "k": "haem"}, pos)
        H.devices.log(dev, "unit")
        self.stir(H, dev, "flask")

    def stir(self, H, dev, word):
        """Something the machine did, for the mind of whoever lies in it (her next tick)."""
        for nid in dev.get("occ") or ():
            n = H.s.npcs.active.get(nid) if nid else None
            ah = n.d.get("ahold") if n is not None else None
            if isinstance(ah, dict) and ah.get("dev") == dev.get("id"):
                ah[word + "_ev"] = True

    # ------------------------------------------------------------------------------------------- the hive's hands
    def hands(self, H, hive, dev, dtc, now):
        """Where nobody sees, the hive's own come round: a halted or jammed machine, a full rack."""
        pr = self.notes(dev)
        if ECO.running(dev) or dev.get("broken"):
            pr.pop("halt_t", None)
        else:
            t0 = pr.setdefault("halt_t", round(now - dtc, 1))
            job = "unjam" if dev.get("jam") else "restart"
            if now - t0 >= UNSEEN[job] * GH and unseen(H, dev) and has_caste(H, hive, "wright"):
                getattr(self, job)(H, hive, dev, "hive", push=False)
        if f_((dev.get("tray") or {}).get("haem")) < RACK - 1e-6:
            pr.pop("rack_t", None)
        else:
            t0 = pr.setdefault("rack_t", round(now, 1))
            if now - t0 >= UNSEEN["collect"] * GH and unseen(H, dev) and has_caste(H, hive, "drone"):
                self.collect(H, hive, dev, "hive")

    def _mend(self, H, hive, dev, by, push, jam):
        try:
            if not hive_hand(H, hive, by) or dev.get("broken") or ECO.running(dev) or bool(dev.get("jam")) != jam:
                return False
            ECO.resume(dev, by, hive=hive)
            dev["st"].pop("on", None)                            # (the tile has no such key: running() reads it as on)
            dev["st"]["cw"] = 0
            self.notes(dev).pop("halt_t", None)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: starting the orrery", who=(dev or {}).get("id"))
            return False

    def restart(self, H, hive, dev, by=None, push=True):
        """The restart chore: a stopped machine turns again."""
        return self._mend(H, hive, dev, by, push, False)

    def unjam(self, H, hive, dev, by=None, push=True):
        """The unjam chore: the counterweight brought back to its place, the rings hung level."""
        return self._mend(H, hive, dev, by, push, True)

    def collect(self, H, hive, dev, by=None):
        """The collect chore: the rack's whole flasks to the haem bank."""
        if by is not None and not hive_hand(H, hive, by):
            return False
        tray = dev.get("tray") if isinstance(dev.get("tray"), dict) else {}
        k = int(f_(tray.get("haem")) + 1e-9)
        if k <= 0 or not ECO.is_v2(hive):
            return False
        tray["haem"] = f_(tray["haem"]) - k
        ECO.put(hive, "haem", float(k), dev)
        self.notes(dev).pop("rack_t", None)
        dev["st"]["fl"] = int(tray["haem"] + 1e-9)
        return True

    # --------------------------------------------------------------------------------------------- every way out
    def give_back(self, H, hive, dev, slot, nid, n):
        s = P._place(dev, slot)
        ml = f_(s.get("bowl"))
        if ml <= 0.0 or s.get("who") != nid:
            return 0.0
        s["bowl"] = 0.0
        if n is not None:
            n.body.blood = min(n.body.blood_max, n.body.blood + ml)
            mirror(n, med_of(n), H.now())
        else:
            sm = H.s.npcs.index.get(nid)
            if isinstance(sm, dict):
                med, now = sm_med(sm), H.now()
                bmax = max(1000.0, f_(med.get("bmax"), BMAX0))
                blood_mark(med, max(0.0, f_(blood_now(med, now)) - ml / bmax), now)
                stamp(med, now)
        try:
            H.devices.log(dev, "ret")
        except Exception:
            errors.report("a Hollow device: the orrery's log", who=dev.get("id"))
        return ml

    def emergency(self, H, hive, dev, slot):
        s = self.place(dev, slot)
        self.shorten(H, hive, dev, slot, self.rate(hive, dev))
        s.update(clamp=True, flow=False)
        H.devices.give_back(hive, dev, slot, "override")
        s["lines"] = False

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        rows = self.notes(dev).get("s")
        if isinstance(rows, list) and slot < len(rows):
            rows[slot] = dict(FRESH)
        tk = (H.s.npcs.index.get(nid) or {}).get("taken")
        if isinstance(tk, dict):
            tk.pop("drawn", None)                        # (this session's measure ends with it: recall)
        self.show(hive, dev, H.now())

    # --------------------------------------------------------------------------------------------- the panel reads
    def exit_t(self, H, hive, dev, slot, n, sm):
        s, nid = self.look(dev, slot), (dev.get("occ") or [None])[slot]
        end = f_(((n.d.get("ahold") if n is not None else (sm or {}).get("taken")) or {}).get("end_t"), None)
        if not nid or end is None or not s["flow"]:
            return None
        now = H.now()
        left = self.left_s(hive, dev, s, self.med_at(H, nid).get("hb"), end, now)
        return min(end, now + left + TAIL_S)

    def exposure(self, H, hive, dev, slot, n, sm):
        nid = (dev.get("occ") or [None])[slot]
        if not nid:
            return {"draw_ml": 0.0}
        s, med, now = self.look(dev, slot), self.med_at(H, nid), H.now()
        r = self.rate(hive, dev)
        if not s["flow"] or r <= 0.0:
            return {"draw_ml": 0.0}
        loss, bmax = self.blood(H, nid, n, now)
        if loss >= LOSS_STOP or s["wait"]:
            return {"draw_ml": 0.0}
        # the next game hour (or what is left): what is parted, and what the bowl takes and has not given back by then
        secs = min(GH, P.horizon_s(H, hive, dev, slot, self, n, sm))
        ml, fill, _ = self.take(r, s, med.get("hb"), loss, bmax, secs)
        ran = ml / r * GH
        fill = min(fill, FLOW * ran)
        home = min(f_(s["bowl"]) + fill, FLOW * (secs - ran)) if ran < secs - 1e-6 else 0.0
        return {"draw_ml": max(0.0, ml + fill - home)}

    def scale_session(self, H, hive, dev, slot, p, old, new):
        """The governor turned down: what is left of her session's measure shrinks with it, and her end stays where the
        old speed had it."""
        r0 = PM.orrery_rate(old, P.power_at(hive, dev))
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                self.shorten(H, hive, dev, i, r0)
                s = self.look(dev, i)
                if s["flow"]:
                    loss, bmax = self.blood(H, nid, H.s.npcs.active.get(nid), H.now())
                    room = min(self.room(s, self.med_at(H, nid).get("hb")), max(0.0, LOSS_STOP - loss) * bmax)
                    self.place(dev, i)["cap"] = f_(s["ml"]) + room * clamp(f_(new) / max(1e-6, f_(old, 1.0)))

    def vals(self, H, hive, dev, slot, n, sm):
        s = self.look(dev, slot if slot is not None else 0)
        nid = (dev.get("occ") or [None])[slot] if slot is not None else None
        st, now = dev.get("st") or {}, H.now()
        med = self.med_at(H, nid) if nid else {}
        hb = f_(med.get("hb"))
        r = self.rate(hive, dev) if nid and s["flow"] else 0.0       # (at most, for what is still to come)
        rn = self.drawing(hive, dev, s) if nid else 0.0              # (now)
        end = f_(((n.d.get("ahold") if n is not None else (sm or {}).get("taken")) or {}).get("end_t"), now) if nid else now
        left = self.left_s(hive, dev, s, hb, end, now) if nid else 0.0
        ahead = self.ahead(r, s, hb, left) if nid else 0.0
        sp, sep = f_(st.get("sp")), clamp((f_(st.get("sp")) - 0.2) / 0.6)
        empty = f_(s["bowl"]) <= EMPTY_ML
        proj = ("Nobody lies here." if not nid else STOP_WORDS.get(s["stop"], "The draw is clamped.") if not s["flow"]
                else "The rings stand. Nothing is drawn." if r <= 0.0
                else "Hb %.1f at the end, %s left" % (PM.hb_gdl(hb + ahead * HB_ML), T.held_words(left)))
        flesh = self.warmed(hive)
        perf = f_(ECO.level(hive, "perfusion"), 0.5) if flesh and ECO.is_v2(hive) else 0.0
        bank = f_(P._stock(hive, "haem"))
        tray = f_((dev.get("tray") or {}).get("haem"))
        rack = int(tray + 1e-9)
        return {
            "ml_h": round(rn, 1), "halted": not ECO.running(dev), "bowl_ml": round(f_(s["bowl"]), 1), "home": bool(nid) and self.home(s), "clamp": bool(s["clamp"] or not s["flow"]),
            "flow": bool(s["flow"]), "back": bool(nid) and not empty and not s["flow"] and self.homing(s, ECO.running(dev) and ECO.rate(hive, dev) > 0.0), "lines": bool(s["lines"]), "warm": bool(s["warm"]),
            "safe": self.safe_circuit(H, hive, dev), "cw": int(f_(st.get("cw"))), "rack": rack,
            "hbg": PM.hb_gdl(hb) if nid else None, "proj": proj, "drawn": "%d ml" % round(f_(s["ml"])),
            "will": "%d ml" % round(ahead), "left": T.held_words(left) if nid else "-",
            "wait": "waiting" if s["wait"] else "stopped" if not s["flow"] else "running" if rn > 0 else "still",
            "r1": "%d turns an hour" % round(140 * sp), "r2": "%d, the other way" % round(260 * sp), "r3": "%d turns an hour" % round(420 * sp),
            "sep": "%d %%" % round(100 * sep),
            "cells": round(0.45 * (1.0 - clamp(hb)) * sep, 3), "pale": round(0.02 * sep, 3), "clear": round(0.55 * sep, 3),
            "arcs": {"angle": round((now * 0.2) % (2.0 * math.pi), 2) if sp > 0.02 else 0.0,
                     "cells": [round(sp * k, 2) for k in (0.5, 0.75, 1.0)]},
            "line": {"hz": round(0.4 + 0.8 * sp, 2) if rn > 0 else 0.0, "amp": 0.7 if rn > 0 else 0.0, "ph0": 0.0},
            "fall": {"pts": [[i, PM.hb_gdl(min(HB_STOP, hb + min(ahead, r * i) * HB_ML))] for i in range(6)], "now": 0},
            "flasks": [round(clamp(tray - i + 1e-9), 2) for i in range(RACK)],
            "feeds": {"e": {"drip": round(clamp(rn / PM.ORRERY_ML), 2), "vein": round(clamp(bank / 12.0), 2), "warm": round(clamp(perf), 2)},
                      "n": {"bank": 1 if bank < 1.0 else 0}},
            "fedby": [{"what": k, "n": str(c)} for k, c in sorted(flesh.items())][:8],
            "cells_ago": P._txt(T.held_words(max(0.0, now - f_(med.get("draw_t"), now)))) if nid and med.get("draw_t") else "never"}

    @staticmethod
    def warmed(hive):
        """The devices of flesh and the vines the haem bank keeps warm: {name: how many} (the ledger's own perfusion)."""
        out = {}
        for d in list((hive.get("devices") or {}).values()):
            sp = ECO.row((d or {}).get("kind"))
            if sp and d.get("kind") in KS.SPECS and d["kind"] != "orrery" and ("perfusion" in sp["mult"] or d.get("kind") == "vine"):
                name = KS.SPECS[d["kind"]]["name"]
                out[name] = out.get(name, 0) + 1
        return out

    def lamp(self, H, hive, dev):
        s = self.look(dev, 0)
        if (dev.get("occ") or [None])[0] and not s["flow"] and ECO.running(dev):
            return "homing" if f_(s["bowl"]) > EMPTY_ML and self.homing(s, True) else "resting"
        return None

    # ----------------------------------------------------------------------------------------------- her mind
    def scores(self, c, d, cm, now):
        """How her body and the machine move her between the modes (the rest keep the drives' own scores)."""
        hb, sp, loss, con = c.get("hb", 0.0), f_((c.get("st") or {}).get("sp")), c["loss"], c["con"]
        gone = con < 0.5                                 # (barely there: past being dizzy or cold)
        out = {"count": 0.25 + 0.35 * c["intellectual"] + 0.3 * c["disciplined"] + 0.2 * c["Cu"] + 0.15 * sp - 0.6 * hb,
               "dizzy": -1.0, "cold": -1.0, "struggle": d["resist"] - 1.2 * hb}
        if gone:
            out["faint"] = 0.6 + d["weak"]
        elif hb > 0.08 or loss > 0.1:
            out["dizzy"] = 0.1 + 3.2 * hb + 2.5 * loss + 0.5 * (1.0 - con)
        if not gone and (hb > 0.05 or loss > 0.1 or c["cold"] > 0.4):
            out["cold"] = 0.1 + 2.2 * hb + 1.2 * c["cold"] + 0.2 * c["S"] - (0.3 if cm.get("warm_line") else 0.0)
        return out

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        get = getattr(H.devices, "get", None)            # (a bench without devices: her feelings then rest on an idle machine)
        hive, dev = get(ah.get("dev")) if get else (None, None)
        w, dev = (hive or {}).get("name"), dev or {}
        s = self.look(dev, ah.get("slot", 0))
        cm["warm_line"] = bool(s["warm"])
        hb = c.get("hb", 0.0)
        if s["flow"] and f_(s["bowl"]) > EMPTY_ML:
            n.mind.approach("disgust", 0.25, 0.01, None, "my blood goes round over my head where I can see it", w, now)
        if hb > 0.1:
            n.mind.approach("anxiety", 0.2 + 1.2 * hb, 0.02, None, "I am weaker every hour and I can watch it happen", w, now)
        if s["warm"]:
            n.mind.approach("gratitude", 0.3, 0.06, None, "somebody warmed the line that comes back", w, now)
        if c["held_d"] > 700.0 and not s["flow"]:
            n.mind.approach("hope", 0.4, 0.01, None, "the rings have let go of me", w, now)

    def body_text(self, n, now):
        med = n.d.get("med") or {}
        hb = f_(med.get("hb"))
        if hb >= 0.2:
            return "You are light and slow; when you lift your head the rings slide sideways, and your fingers will not close."
        if hb >= 0.1:
            return "Your arms are heavy, your lips tingle, and there is a coldness that starts at the elbows."
        if (n.d.get("ahold") or {}).get("warm"):
            return "There is a pull at both elbows. The line that comes back lies warm against your arm: somebody saw to that."
        return "There is a pull at both elbows, and what comes back into the left one is cooler than you are."

    # --------------------------------------------- the verbs (None / True: done; words: why not)
    def end_draw(self, H, hive, dev, slot):
        self.shorten(H, hive, dev, slot, self.rate(hive, dev))
        self.place(dev, slot).update(clamp=True, flow=False)

    def do_clamp(self, H, hive, dev, slot, arg, by, conn):
        self.end_draw(H, hive, dev, slot)

    def do_ret(self, H, hive, dev, slot, arg, by, conn):
        self.end_draw(H, hive, dev, slot)
        self.place(dev, slot)["back"] = True
        H.devices.log(dev, "ret")

    def do_warm(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot)["warm"] = True

    def do_withdraw(self, H, hive, dev, slot, arg, by, conn):
        if not self.home(self.look(dev, slot)):
            return "Return the bowl first."
        self.place(dev, slot)["lines"] = False

    def do_weight(self, H, hive, dev, slot, arg, by, conn):
        if not self.safe_circuit(H, hive, dev):
            return "Only with the bowl empty and the draw clamped."
        dev["st"]["cw"] = 1                              # (its effect= is the jam: dead until a Wright levels it)
        self.stir(H, dev, "brake")
        H.devices.log(dev, "weight")

    def do_flask(self, H, hive, dev, slot, arg, by, conn):
        """One whole flask off the rack.  (economy.LOOT knows a haem flask only from the bank: the rack is ours.)"""
        tray = dev.get("tray") or {}
        if f_(tray.get("haem")) < 1.0 - 1e-9:
            return "The rack is empty."
        tray["haem"] = f_(tray["haem"]) - 1.0
        dev["st"]["fl"] = int(tray["haem"] + 1e-9)
        if ECO.is_v2(hive):
            ECO._stat(hive["eco"], "looted", "haem", 1.0)    # (as economy.take_loot counts every other loot)
        if ECO.is_v2(hive) and not AL.hidden(H, by):         # (a hidden player's deed is nobody's, then or later)
            ECO.tag(hive, "stock:haem", ECO.SPOIL_H, by, dev.get("id"), "take:haem_flask:1", H.now())
        return P.Done(items=[{"k": "haem_flask", "n": 1}])

    def do_unseat(self, H, hive, dev, slot, arg, by, conn):
        """The catches forced: its effect= spoils what stands behind them (an empty rack only clicks)."""
        if f_((dev.get("tray") or {}).get("haem")) < 0.05:
            return P.Done("The catches give. The rack behind them is empty.")
        H.devices.log(dev, "unseat")
        return P.Done("The seals let go, one, two, three. What is in the flasks clouds over.")

    controls = P.Controls(
        head=[W.gauge("draw", "Draw", src="fn:ml_h", lo=0, hi=60, unit="ml/h", dec=0, marks=[(58, "the hive's rate", 1)], proj="orrery",
                      scope="device", tip="What the rings part from her in a game hour.")],
        tabs={
            "held": [
                W.section("blood", "Her blood", [
                    W.gauge("hb", "Haemoglobin", src="fn:hbg", lo=9, hi=15, unit="g/dL", dec=1, marks=[(11.0, "the draw stops here", 2)],
                            bands=[(9, 11, 2), (11, 12, 1)], scope="slot", tip="A healthy woman reads thirteen or more."),
                    W.meter("bowl", "The bowl", src="fn:bowl_ml", lo=0, hi=250, unit="ml", dec=0, scope="slot",
                            tip="Her own blood, outside her. It must be back in her before the lines come out."),
                    W.meter("session", "Session", src="s.ml", lo=0, hi=290, unit="ml", dec=0, marks=[(290, "the measure", 1)])]),
                W.note("proj", "At this setting", src="fn:proj", scope="slot"),
                W.curve("fall", "Her haemoglobin, the hours ahead", src="fn:fall", xhi=5, ylo=9, yhi=15, xunit="h", yunit="g/dL",
                        marks=[(11.0, "the floor", 2)], scope="slot"),
                W.wave("line", "The outgoing line", src="fn:line", shape="breath", scope="slot"),
                W.readout("count", "What it has taken", rows=[("drawn", "This session", "fn:drawn"), ("will", "Still to come", "fn:will"),
                                                                ("left", "Time left", "fn:left"), ("ago", "Last drawn", "fn:cells_ago")], scope="slot"),
                W.seq("out"), W.phrases("speak")],
            "machine": [
                W.dial("gov"),
                W.ring("arcs", "The three rings", n=3, labels=["inner", "middle", "outer"], src="fn:arcs"),
                W.readout("rings", "Rings", rows=[("r1", "Inner ring", "fn:r1"), ("r2", "Middle ring", "fn:r2"), ("r3", "Outer ring", "fn:r3"),
                                                   ("sep", "Separation", "fn:sep")]),
                W.bars("bands", "What parts in the glass", items=[("cells", "Dense cells", "fn:cells"), ("pale", "The pale line", "fn:pale"),
                                                                   ("clear", "Clear part", "fn:clear")]),
                W.lamp("run", "The draw", {"running": ("Running", 0), "waiting": ("Waiting for her heart", 1), "stopped": ("Ended", 0), "still": ("No drive", 2)},
                       src="fn:wait"),
                W.strip("flasks", "On the rack", n=RACK, src="fn:flasks"),
                W.spark("speed", "Ring speed, the last minute", src="st.sp", n=60, every=1.0),
                W.meter("bank", "Haem bank", src="stock.haem", lo=0, hi=24, unit="units", dec=1)],
            "hive": [
                W.flow("perf", "Perfusion", src="fn:feeds",
                       nodes=[{"id": "her", "label": "Her", "x": 0, "y": 0.5, "kind": "bone"}, {"id": "rings", "label": "Rings", "x": 0.3, "y": 0.5, "kind": "gland"},
                              {"id": "bank", "label": "Bank", "x": 0.6, "y": 0.5, "kind": "gland"}, {"id": "flesh", "label": "Machines of flesh", "x": 0.95, "y": 0.5, "kind": "gland"}],
                       edges=[{"id": "drip", "a": "her", "b": "rings", "res": "haem"}, {"id": "vein", "a": "rings", "b": "bank", "res": "haem"},
                              {"id": "warm", "a": "bank", "b": "flesh", "res": "haem"}],
                       tip="What is kept of her keeps the hive's living machines warm. With the bank empty they slacken."),
                W.list("fedby", "What it keeps alive", cols=[("what", "Machine"), ("n", "How many")], src="fn:fedby")],
            "tamper": [W.lock("catches")]},
        dials=[Dial("gov", "Ring governor", unit="x", hive=1.0, lim=0.3, step=0.05, dir=-1, apply="scale_session",
                    tip="Slower rings part less of her. It turns down only; a Wright's service sets it back.")],
        verbs=[
            Verb("ret", "care", on="slot", label="Return the bowl",
                 when=lambda c: "The bowl is empty." if c.v["home"] else "It is running back." if c.v["back"] else None),
            Verb("warm", "care", on="slot", label="Warm the return line", when=lambda c: "It runs warm already." if c.v["warm"] else None,
                 tip="Fold the line under her sleeve. What comes back is no colder than she is."),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "breathe")),
            Verb("clamp", "release", on="slot", label="Clamp the draw", when=lambda c: "The draw is clamped." if c.v["clamp"] else None),
            Verb("withdraw", "release", on="slot", label="Withdraw the lines", hold=1.0,
                 when=lambda c: "The lines are out." if not c.v["lines"] else None if c.v["home"] else "Return the bowl first."),
            Verb("free", "release", on="slot", label="Open the bands", fx="free", when=lambda c: "Withdraw the lines first." if c.v["lines"] else None),
            Verb("weight", "sabotage", label="Shift the counterweight", effect="jam", alarm=Alarm(now=0.10, noise=("shriek", 0.9)),
                 when=lambda c: "It hangs crooked already." if c.v["cw"] else "The rings stand already." if c.v["halted"]
                 else None if c.v["safe"] else "Only with the bowl empty and the draw clamped."),
            Verb("unseat", "sabotage", label="Press the petal catches", effect="stock_spoil:haem:tray", alarm=Alarm(found=0.05)),
            Verb("flask", "loot", label="Take a Haem Flask", effect="take:haem_flask:1", when=lambda c: None if c.v["rack"] >= 1 else "The rack is empty.")],
        seqs=[Seq("out", "release", on="slot", label="Let her up", steps=[
            Step("clamp", done=lambda v: v["clamp"]),
            Step("ret", done=lambda v: v["home"], ready=lambda v: v["clamp"], run=lambda v: v["back"],
                 prog=lambda v: clamp(1.0 - v["bowl_ml"] / BOWL_ML), why="Clamp the draw first."),
            Step("withdraw", done=lambda v: not v["lines"], ready=lambda v: v["home"], why="Return the bowl first."),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["lines"], why="Withdraw the lines first.")])],
        locks=[Lock("catches", "order", label="The petals' three catches", verb="unseat", n=3, ok_text="The catches give.",
                    bad_text="The catches spring back.")],
        override="Trip the bands", overload=True, hive_verbs=("restart", "unjam", "rebalance", "retune", "rekey"),
        toll={"hb": "med.hb", "ml": "s.ml", "cap": "s.cap", "clamped": "fn:clamp"},
        vit=("hr", "bp", "spo2", "con", "stress"), states={"homing": ("The bowl runs home", 0), "resting": ("Drawing nothing", 0)},
        cos=[Cos("ring", "color", "Ring tint", "#2f7a52"), Cos("spoke", "range", "Spoke glow", 0.6, lo=0, hi=1, step=0.05)],
        presets={"Hive": {"ring": "#2f7a52", "spoke": 0.6}, "Garnet": {"ring": "#6a2030", "spoke": 0.5}, "Smoked": {"ring": "#303830", "spoke": 0.3}},
        logs={"floor": "The draw stopped at her floor (Hb {hb})", "unit": "A unit of haem to the rack", "ret": "The bowl returned",
              "weight": "The counterweight is off its mark. The rings stand.", "unseat": "Seals failed on the rack. The flasks are spoiled."},
        exposure=("draw_ml",), procedure=("s.flow",))
