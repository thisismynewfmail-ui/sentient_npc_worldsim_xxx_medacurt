"""The Ichor Bellows (docs/hollow-kinds/bellows.md).  [DRAFT of the first builder, 09:50 Dec 23: NOT RUN YET]

  * While it runs, a woman gives 35 ml of ichor a game hour (x the ledger's rate, x the wave dial, x 1 - 0.4 tense) out of
    her plasma: med.plasma +0.024 a game hour at that pace, straight up to 0.45; 300 ml and her session is done.
  * What is drawn passes the bladder: up to 120 ml of her blood are out of her at any moment, and all of it goes back -
    by the valve, by the care verb, when she is eased, at her session's end and on every way out but death (RX).
  * Her drip gives back what lying there costs her (thirst +0.04 a game hour) as far as the vats have water.
  * The ichor goes to the bank by its vein at once; the crown's six flasks (dev["proc"]["crown"], ml) say how much of the
    bank stands at this bed: never more than the bank holds, never counted twice.
  * One closed form (`run`) for tick, bg and exposure: a day in one step is a day of steps.
Clock seconds everywhere; h = game hours.
"""
from ..core.rng import clamp
from ..life.memory import GAME_HOUR
from . import cantor as CANTOR
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from .dev_basic import from_spec
from .dev_cradle import (BMAX0, OUT_BODY, REGEN, blood_mark, blood_now, dev_on, drift, every, f_, fresher, fx, med_of,
                         mirror, settle, sm_med, stamp)
from .devices import Kind, hive_hand, lower_end, register, stepped

CAP_ML = 300.0                                # a session's ichor: the crown's six flasks
FLASKS, FLASK_ML = 6, 50.0
LUMEN_ML = 150.0                              # ml of ichor a lumen
BLADDER_ML, BLADDER_H = 120.0, 0.5            # her blood in the bladder at the hive's own pace, and how long it takes to fill
HOME_S = 20.0                                 # clock s the bladder needs to empty back into her
SYS_STOP, THIRST_STOP, PLASMA_STOP = 95.0, 0.7, 0.45
TENSE = 0.4                                   # what tense arms cost the draw
DRIFT = {k: v for k, v in OUT_BODY.items() if k != "plasma"}
EVENT = {"wave": (120.0, 45.0)}               # an event word: least clock s, least REAL s between two
FRESH = {"who": None, "ichor": 0.0, "bladder": 0.0, "valve": 0, "line": 1}


@register
@from_spec
class Bellows(Kind):
    kind = "bellows"

    # ---------------------------------------------------------------- the record
    def st0(self, dev):
        return {"wv": 0.0, "pr": 0.0, "fl": 0.0, "punct": 0, "back": 0}

    def place(self, dev, slot, nid=None):
        """The place's record: who lies there, ml of ichor this session, ml in the bladder, the valve open, the line in."""
        pr = dev.setdefault("proc", {})
        rows = pr.get("s")
        if not isinstance(rows, list) or len(rows) != len(dev["occ"]):
            rows = pr["s"] = [None] * len(dev["occ"])
        nid = nid if nid is not None else dev["occ"][slot]
        if not isinstance(rows[slot], dict) or rows[slot].get("who") != nid:
            rows[slot] = dict(FRESH, who=nid)
        return rows[slot]

    # ---------------------------------------------------------------- the pace (one place for both worlds and the panel)
    def yield_of(self, ah):
        """Tense arms (ah.get("tense"), her mind's) hold back up to two fifths of the draw."""
        return 1.0 - TENSE * KS.will(ah, "tense", self.sp["mind"]["bg"]["tense"])

    def eco_units(self, hive, dev, res, occ):
        """The ledger's question for makes and eats: the women at work, each by the wave and by her arms (the drip: by her presence)."""
        if not ECO.running(dev):
            return 0.0
        live = [o for o in occ if not o["failing"] and self.place(dev, o["slot"], o["nid"])["line"]]
        if res == "water":
            return float(len(live))
        live = [o for o in live if not self.place(dev, o["slot"], o["nid"])["valve"]]
        return f_(P.dial(dev, "wave"), 1.0) * sum(self.yield_of(o["ah"]) for o in live)

    def ml_h(self, H, hive, dev, slot):
        """ml of ichor a game hour she gives now (0: stopped, the valve open, the line out, failing, asleep hive)."""
        row = self.place(dev, slot)
        if not dev_on(dev) or row["valve"] or not row["line"] or row["ichor"] >= CAP_ML:
            return 0.0
        for o in ECO.occ_of(H, dev).get(dev["id"], ()):
            if o["slot"] == slot:
                return ECO.made(H, hive, dev, "ichor", 1.0, {dev["id"]: [o]})
        return 0.0

    def run(self, row, plasma, rate, h):
        """The closed form: what h game hours at `rate` ml of ichor do -> (ml of ichor, plasma taken, hours worked)."""
        if rate <= 0 or h <= 0:
            return 0.0, 0.0, 0.0
        per = self.sp["med"]["plasma"]["in"] / self.sp["makes"]["ichor"]        # plasma a ml of ichor (net of what she makes)
        left = min(CAP_ML - row["ichor"], max(0.0, PLASMA_STOP - plasma) / per)
        ml = min(rate * h, max(0.0, left))
        return ml, ml * per, ml / rate

    def hold_ml(self, dev, rate):
        """Where the bladder stands at this pace: its share of the hive's own 120 ml."""
        return BLADDER_ML * clamp(rate / self.sp["makes"]["ichor"])

    def fill(self, dev, row, rate, dt):
        """ml that leave her for the bladder in dt clock s (negative: come home).  Linear, so one long step is many short ones."""
        want = self.hold_ml(dev, rate)
        have = row["bladder"]
        step = BLADDER_ML * dt / (BLADDER_H * GAME_HOUR) if want > have else BLADDER_ML * dt / HOME_S
        new = min(want, have + step) if want > have else max(want, have - step)
        row["bladder"] = new
        return new - have

    def stopped(self, b_or_med, plasma, sysbp, thirst, row):
        """Why the procedure is over for her, or None."""
        if row["ichor"] >= CAP_ML - 1e-6:
            return "the crown is full"
        if plasma >= PLASMA_STOP - 1e-9:
            return "her plasma is low"
        if thirst >= THIRST_STOP:
            return "she is parched"
        if sysbp is not None and sysbp < SYS_STOP:
            return "her blood pressure is low"
        return None

    def bank(self, H, hive, dev, row, ml):
        """What the filter made goes to the hive by its vein, and stands in this bed's crown."""
        if ml <= 0:
            return 0
        before = int(row["ichor"] / FLASK_ML + 1e-9)
        row["ichor"] = row["ichor"] + ml
        ECO.put(hive, "ichor", ml, dev)
        ECO.put(hive, "lumen", ml / LUMEN_ML, dev)
        pr = dev["proc"]
        pr["crown"] = min(CAP_ML, f_(pr.get("crown")) + ml)
        return int(row["ichor"] / FLASK_ML + 1e-9) - before           # flasks filled in this step

    # ---------------------------------------------------------------- a woman in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self.place(dev, slot, n.id)
        mirror(n, med_of(n), now)

    def fresh(self, H, n, ah, now):
        med = med_of(n)
        return settle(H, n, now, now - f_(ah.get("last"), now)) if fresher(H, n, med) else med

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        med, b, h = self.fresh(H, n, ah, now), n.body, dtc / GAME_HOUR
        row = self.place(dev, slot, n.id)
        why = self.stopped(b, f_(med.get("plasma")), b.sys_bp, b.thirst, row)
        rate = 0.0 if why else self.ml_h(H, hive, dev, slot)
        ml, took, worked = self.run(row, f_(med.get("plasma")), rate, h)
        full = self.bank(H, hive, dev, row, ml)
        ah["ml"] = round(row["ichor"], 2)
        med["plasma"] = f_(med.get("plasma")) + took if rate > 0 else max(0.0, f_(med.get("plasma")) + OUT_BODY["plasma"] * h / 24.0)
        b.blood = clamp(b.blood - self.fill(dev, row, rate, dtc), 0.0, b.blood_max)
        b.thirst = max(0.0, b.thirst - self.sp["med"]["body.thirst"]["in"] * h * f_((dev.get("sat") or {}).get("water"), 1.0))
        drift(med, h, DRIFT)
        mirror(n, med, now)
        if rate <= 0:
            return []
        evs = ["flask"] if full > 0 else []
        if self.word(H, n, ah, "wave", now):
            evs.append("wave")
        return evs

    def word(self, H, n, ah, key, now):
        clock, real = EVENT[key]
        rt, t = n.ahold_rt or {}, H.s.tick_n * 0.05
        if t - rt.get("ev_" + key, -1e9) < real or not every(ah, key, now, clock):
            return False
        rt["ev_" + key] = t
        return True

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        med = self.fresh(H, n, ah, now)
        self.give_back(H, hive, dev, slot, n.id, n)
        drift(med, dtc / GAME_HOUR, OUT_BODY)
        mirror(n, med, now)
        return []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        settle(H, n, now, dtc)
        ah["ml"] = round(self.place(dev, slot, n.id)["ichor"], 2)

    # ---------------------------------------------------------------- a woman out of it
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med, h, row = sm_med(sm), dtc / GAME_HOUR, self.place(dev, slot, nid)
        plasma = f_(med.get("plasma"))
        why = self.stopped(None, plasma, None, 0.0, row)
        rate = 0.0 if why else self.ml_h(H, hive, dev, slot)
        ml, took, worked = self.run(row, plasma, rate, h)
        self.bank(H, hive, dev, row, ml)
        med["plasma"] = max(0.0, plasma + took + OUT_BODY["plasma"] * (h - worked) / 24.0)
        bmax = max(1000.0, f_(med.get("bmax"), BMAX0))
        loss = blood_now(med, now - dtc) or 0.0
        out = self.fill(dev, row, rate if worked >= h - 1e-9 else 0.0, dtc)          # (over before the step's end: all home)
        blood_mark(med, max(0.0, loss + out / bmax - REGEN * h), now)
        drift(med, h, DRIFT)
        stamp(med, now)

    # ---------------------------------------------------------------- the ways out
    def give_back(self, H, hive, dev, slot, nid, n):
        """RX: the bladder home, on every way out but death."""
        row = self.place(dev, slot, nid)
        ml, row["bladder"] = f_(row["bladder"]), 0.0
        if ml > 0 and n is not None:
            n.body.blood = min(n.body.blood_max, n.body.blood + ml)
        elif ml > 0:
            med, now = sm_med(H.s.npcs.index.get(nid) or {}), H.now()
            loss = blood_now(med, now)
            if loss is not None:
                blood_mark(med, max(0.0, loss - ml / max(1000.0, f_(med.get("bmax"), BMAX0))), now)
                stamp(med, now)
        return ml

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        self.give_back(H, hive, dev, slot, nid, n)
        CANTOR.note(hive, nid, "best", kind=self.kind, now=now)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        dev.setdefault("proc", {})["s"] = [None] * len(dev["occ"])

    # ---------------------------------------------------------------- the session (a goal: 300 ml)
    def exit_t(self, H, hive, dev, slot, n, sm):
        rate = self.ml_h(H, hive, dev, slot)
        return H.now() + (CAP_ML - self.place(dev, slot)["ichor"]) / rate * GAME_HOUR if rate > 0 else None

    def keep_ends(self, H, hive, dev):
        """BEFORE anything that slows or stops the draw: her end is where the hive's own pace would have ended it."""
        for i, nid in enumerate(dev["occ"]):
            if nid:
                rate = max(1e-6, self.sp["makes"]["ichor"] * ECO.power_factor(hive, dev))
                lower_end(H, nid, H.now() + (CAP_ML - self.place(dev, i, nid)["ichor"]) / rate * GAME_HOUR)

    def scale_session(self, H, hive, dev, slot, p, old, new):
        self.keep_ends(H, hive, dev)

    def emergency(self, H, hive, dev, slot):
        self.keep_ends(H, hive, dev)
        self.place(dev, slot).update(valve=1, line=0)
        H.devices.give_back(hive, dev, slot, "override")

    # ---------------------------------------------------------------- the device's own work
    def work(self, H, hive, dev, dtc, now):
        st, pr = dev["st"], dev.setdefault("proc", {})
        rate = max([self.ml_h(H, hive, dev, i) for i, w in enumerate(dev["occ"]) if w] or [0.0])
        on = rate > 0
        st["wv"] = round(f_(P.dial(dev, "wave"), 1.0) * ECO.power_factor(hive, dev), 2) if on else 0.0
        st["pr"] = round(f_(P.dial(dev, "press"), 1.0) * st["wv"], 2)
        pr["crown"] = clamp(f_(pr.get("crown")), 0.0, min(CAP_ML, f_((hive.get("stock") or {}).get("ichor"))))    # (not checked: the bank's path)
        st["fl"] = round(pr["crown"] / CAP_ML, 3)
        return stepped(dev)

    # ---------------------------------------------------------------- the hive's hand
    def restart(self, H, hive, dev, by=None, push=True):
        if not hive_hand(H, hive, by) or ECO.running(dev) or not dev_on(dev):
            return False
        ECO.resume(dev, by, hive)
        if push:
            H.devices.touch(dev, now=True)
        return ECO.running(dev)

    def collect(self, H, hive, dev, by=None, push=True):
        """A unit lifts the full flasks off the crown for the rest niches (the bank does not change: they are its own)."""
        pr = dev.setdefault("proc", {})
        n = int(f_(pr.get("crown")) / FLASK_ML + 1e-9)
        if n <= 0:
            return False
        pr["crown"] = f_(pr["crown"]) - n * FLASK_ML
        dev["st"]["fl"] = round(pr["crown"] / CAP_ML, 3)
        fx(H, {"t": "hollow_flask", "pos": [dev["a"][0] + 0.5, dev["a"][1] + 1.3, dev["a"][2] + 0.5], "k": "ichor"}, dev["a"])
        if push:
            H.devices.touch(dev, now=True)
        return True

    # ---------------------------------------------------------------- her mind, the snapshot, the panel
    def scores(self, c, d, cm, now):
        dry = f_(cm.get("bellows_thirst"))
        return {"drift": 1.2 * max(0.0, 0.6 - c.get("energy", 1.0)) * (1.0 - c.get("Ag", 0.0)),
                "watch": 0.5 + 0.5 * c.get("intellectual", 0.0), "plead": 2.0 * max(0.0, dry - 0.35)}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        cm["bellows_thirst"] = f_(n.body.thirst)              # (scores reads it in the same tick)

    def body_text(self, n, now):
        return "Sleeves press your arms and shins in slow waves; a thin line draws at your left elbow."

    def snap(self, H, dev, slot, n, ah):
        row = self.place(dev, slot, n.id)
        return {"bl": round(row["bladder"] / BLADDER_ML, 2), "ln": row["line"]}

    def vitals(self, H, dev, slot, n, sm):
        row = self.place(dev, slot)
        return {"ichor_ml": round(row["ichor"], 1), "bladder_ml": round(row["bladder"], 1)}

    def vals(self, H, hive, dev, slot, n, sm):
        row = self.place(dev, slot) if slot is not None and dev["occ"][slot] else FRESH
        rate = self.ml_h(H, hive, dev, slot) if row is not FRESH else 0.0
        crown = f_((dev.get("proc") or {}).get("crown"))
        return {"ichor_ml": round(row["ichor"], 1), "bladder_ml": round(row["bladder"], 1), "stopped": rate <= 0.0, "rate": round(rate, 1),
                "valve": row["valve"], "line": row["line"], "f": [round(clamp((crown - i * FLASK_ML) / FLASK_ML), 2) for i in range(FLASKS)]}

    def exposure(self, H, hive, dev, slot, n, sm):
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        h, row = min(1.0, P.horizon_s(H, hive, dev, slot, self, n, sm) / GAME_HOUR), self.place(dev, slot)
        rate = self.ml_h(H, hive, dev, slot)
        ml, took, worked = self.run(row, f_(med.get("plasma")), rate, h)
        press = f_(P.dial(dev, "press"), 1.0) * f_(P.dial(dev, "wave"), 1.0) if rate > 0 else 0.0
        return {"plasma_ml": ml, "pressure": press, "thirst": 0.0}     # (not checked: name draw_ml for the bladder too - U-EXP measures b.blood)

    # -- the player's hands (class rules: decisions.md 6).  A string = the reason it cannot be done.
    def do_retlast(self, H, hive, dev, slot, arg, by, conn):
        if self.place(dev, slot)["bladder"] <= 1.0:
            return "The bladder is empty."
        n = H.s.npcs.active.get(dev["occ"][slot])
        self.give_back(H, hive, dev, slot, dev["occ"][slot], n)

    def do_valve(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev)
        self.place(dev, slot)["valve"] = 1

    def do_withdraw(self, H, hive, dev, slot, arg, by, conn):
        if self.place(dev, slot)["bladder"] > 1.0:
            return "Wait for the bladder to empty."
        self.place(dev, slot)["line"] = 0

    def do_puncture(self, H, hive, dev, slot, arg, by, conn):
        pr = dev.setdefault("proc", {})
        pr["crown"] = max(0.0, f_(pr.get("crown")) - 150.0)
        dev["st"].update(punct=1, fl=round(pr["crown"] / CAP_ML, 3))

    def do_backflush(self, H, hive, dev, slot, arg, by, conn):
        pr = dev.setdefault("proc", {})
        lost = f_(pr.get("crown"))                             # (the crown's ml leave the bank too: needs.md)
        if lost > 0:
            ECO.sabotage(H, hive, dev, "stock_spoil:ichor:%d" % int(lost), by=by)
        pr["crown"] = 0.0
        dev["st"].update(back=1, fl=0.0)

    controls = P.Controls(                                     # (CONTROLS 4.2.4; looks, presets, logs still to add; not compiled yet)
        head=[P.Wd.gauge("ichor", "Ichor", src="fn:ichor_ml", lo=0, hi=300, unit="ml", dec=0)],
        tabs={"held": [P.Wd.meter("thirst", "Thirst", src="med.thirst", lo=0, hi=1, dec=2, marks=[(0.7, "the stop", 1)]),
                       P.Wd.meter("bladder", "The bladder", src="fn:bladder_ml", lo=0, hi=120, unit="ml", dec=0)],
              "machine": [P.Wd.readout("rate", "Draw", src="fn:rate", unit="ml/h"),
                          P.Wd.bars("flasks", "Flasks", src="fn:f", names=["1", "2", "3", "4", "5", "6"])]},
        dials=[P.Dial("press", "Pressure governor", hive=1.0, lim=0.3, step=0.05, dir=-1),
               P.Dial("wave", "Sleeve wave rate", hive=1.0, lim=0.3, step=0.05, dir=-1)],
        exposure=("plasma_ml", "pressure", "thirst"), overload=True, hive_verbs=("restart",), logs={"stop": "The sleeves stopped: {why}"})
