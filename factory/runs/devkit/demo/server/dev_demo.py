"""The Pulse Bench (docs/hollow-kinds/demo.md).  -> sentient/hollow/dev_<key>.py

  * While it runs (on, unjammed, powered) and she is awake: strain +0.04 a game hour, straight to the cap 0.5; energy
    -0.03 a game hour beside her own waking rate.  40 ml of her blood stand in the wrist loops: out of her in the first
    quarter hour, back on every way out, when she is eased and at her session's end.
  * It makes salt (into its tray) and anatomy for every hour a woman works, up to her session's end; a woman who
    fidgets costs the count a third.
  * Out of the world the same numbers run on the index mirror in closed form: one step of a day is a day of steps.
Every rate is the row's own (kspec/demo.py): written once.  Clock seconds everywhere; h = dtc / GAME_HOUR game hours.
"""
from ..core.rng import clamp
from ..life.memory import GAME_HOUR
from . import economy as ECO
from . import kindspec as KS
from . import logistics as LOGI
from . import panel as P
from .dev_basic import from_spec
from .dev_cradle import (BMAX0, OUT_BODY, REGEN, blood_mark, blood_now, dev_on, drift, every, f_, fresher, med_of, mirror,
                         settle, since, sm_med, stamp)
from .devices import Kind, hive_hand, register, stepped

SEAT_H = 0.63                                 # the seat over the cell's floor, m: kind_<key>.js `seats` and the pose the same
LOOP_ML, LOOP_S = 40.0, 0.25 * GAME_HOUR      # her blood in the two loops, and how long they take to fill
LOSS_MAX = 0.2                                # nothing more leaves her past this blood loss
TIRED = 0.1                                   # the bench tires her no further than this energy ...
WAKING = 0.045                                # ... beside what waking hours cost anyone (life/body.py:529), a game hour
DRIFT = {k: v for k, v in OUT_BODY.items() if k != "strain"}     # med_drift True: every field the bench does not move itself
FIDGET = 0.35                                 # what fidgeting costs the count
EVENT = {"tally": (60.0, 20.0), "stiff": (90.0, 30.0)}           # an event word: least clock s, least REAL s between two


@register                                     # (outermost: it compiles the controls against the row from_spec has copied)
@from_spec
class Demo(Kind):
    kind = "demo"

    # ---------------------------------------------------------------- the record
    def st0(self, dev):
        """The tile's keys, exactly the row's (called before dev has `body`, `g`; again when a broken one is regrown)."""
        return {"on": True, "beat": 0.0, "loop": 0.0}

    def body_at(self, dev, slot, n=None):
        """Where she sits: her own cell's centre (the spec's `sc`), on the seat (the default is the floor + 0.0625)."""
        at, yaw = super().body_at(dev, slot, n)
        return [at[0], at[1] - 0.0625 + SEAT_H, at[2]], yaw

    def loop(self, dev, slot, nid):
        """The place's loop: whose blood stands in it, how many ml.  Made when first asked for: a woman put in out of the
        world, by the prefill or by a load never passed on_enter."""
        pr = dev.setdefault("proc", {})
        rows = pr.get("loop")
        if not isinstance(rows, list) or len(rows) != len(dev["occ"]):
            rows = pr["loop"] = [None] * len(dev["occ"])
        if not isinstance(rows[slot], dict) or rows[slot].get("who") != nid:
            rows[slot] = {"who": nid, "ml": 0.0}
        return rows[slot]

    # ---------------------------------------------------------------- the numbers, one place for both worlds
    def pace(self, hive, dev):
        """0 halted, jammed, broken or dark; else its power factor times the dial the player left (1.0 the hive's)."""
        if not ECO.running(dev) or not dev_on(dev):
            return 0.0
        return ECO.power_factor(hive, dev) * f_(P.dial(dev, "pace"), 1.0)

    def strain(self, med, h):
        r = self.sp["med"]["strain"]
        v = f_(med.get("strain"))
        med["strain"] = max(v, min(r["cap"], v + r["in"] * h))           # (a sum is never rounded; never lowered either)

    def fill(self, row, loss, bmax, dt):
        """ml that leave her for the loop in dt clock s at this blood loss."""
        ml = min(LOOP_ML - f_(row["ml"]), LOOP_ML * dt / LOOP_S, (LOSS_MAX - loss) * bmax)
        row["ml"] = f_(row["ml"]) + max(0.0, ml)
        return max(0.0, ml)

    # ---------------------------------------------------------------- a woman in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        mirror(n, med_of(n), now)                     # (her blood, bone and the stamp med["mt"] on record from the start)

    def fresh(self, H, n, ah, now):
        """Her med; what the background did in an absence too short for catch_up (25 clock s or less) taken over first."""
        med = med_of(n)
        return settle(H, n, now, now - f_(ah.get("last"), now)) if fresher(H, n, med) else med

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        med, b = self.fresh(H, n, ah, now), n.body
        h = dtc / GAME_HOUR
        pace = 0.0 if b.unconscious else self.pace(hive, dev)
        self.strain(med, pace * h)
        b.energy = min(b.energy, max(TIRED, b.energy + self.sp["med"]["body.energy"]["in"] * pace * h))
        if pace > 0:
            b.blood -= self.fill(self.loop(dev, slot, n.id), b.blood_loss, b.blood_max, dtc)
        drift(med, h, DRIFT)
        mirror(n, med, now)
        if pace <= 0:
            return []
        evs = [w for w in ("tally",) if self.word(H, n, ah, w, now)]
        if med["strain"] > 0.35 and self.word(H, n, ah, "stiff", now):
            evs.append("stiff")
        return evs

    def word(self, H, n, ah, key, now):
        """An event word, at most once in its clock seconds AND its real seconds (at 60x a clock minute is one second)."""
        clock, real = EVENT[key]
        rt, t = n.ahold_rt or {}, H.s.tick_n * 0.05
        if t - rt.get("ev_" + key, -1e9) < real or not every(ah, key, now, clock):
            return False
        rt["ev_" + key] = t                           # (n.ahold_rt: this hold's own notes, never saved)
        return True

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        med = self.fresh(H, n, ah, now)
        self.give_back(H, hive, dev, slot, n.id, n)
        drift(med, dtc / GAME_HOUR, DRIFT)
        mirror(n, med, now)
        return []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        """Back after dtc clock s of work out of the world: her med and blood are the background's, her body is told now."""
        settle(H, n, now, dtc)
        b, h = n.body, dtc / GAME_HOUR
        tire = WAKING * (1 + 0.8 * self.exertion) - self.sp["med"]["body.energy"]["in"] * self.pace(hive, dev)
        b.energy = min(b.energy, max(TIRED, b.energy - tire * h))

    # ---------------------------------------------------------------- a woman out of it (sm: her index mirror)
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med, h, pace = sm_med(sm), dtc / GAME_HOUR, self.pace(hive, dev)
        self.strain(med, pace * h)
        bmax = max(1000.0, f_(med.get("bmax"), BMAX0))
        loss = blood_now(med, now - dtc) or 0.0
        out = self.fill(self.loop(dev, slot, nid), loss, bmax, dtc) if pace > 0 else 0.0
        blood_mark(med, max(0.0, loss + out / bmax - REGEN * h), now)     # (what left her, and what she made since)
        drift(med, h, DRIFT)
        stamp(med, now)

    # ---------------------------------------------------------------- the ways out
    def give_back(self, H, hive, dev, slot, nid, n):
        """Her blood back out of the loop: onto her body, or out of the world onto her blood clock."""
        row = self.loop(dev, slot, nid)
        ml, row["ml"] = f_(row["ml"]), 0.0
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
        self.give_back(H, hive, dev, slot, nid, n)     # (both worlds: from here on she only waits to be moved)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        self.loop(dev, slot, None)                     # (the place forgets her; her hold record is gone already)

    # ---------------------------------------------------------------- the bench's own work, every slot in either world
    def yield_of(self, ah):
        """What a woman's hour is worth to the count: her fidgeting (ah.get("fidget"), her mind's) costs it a third."""
        return 1.0 - FIDGET * KS.will(ah, "fidget", self.sp["mind"]["bg"]["fidget"])

    def eco_units(self, hive, dev, res, occ):
        """The ledger's question: how many women's work goes into `res` now (this answer replaces the ledger's own)."""
        if not ECO.running(dev):
            return 0.0
        return f_(P.dial(dev, "pace"), 1.0) * sum(self.yield_of(o["ah"]) for o in occ if not o["failing"])

    def hours(self, H, dev, o, dtc, now):
        """The game hours of the last dtc clock s this woman worked: since she came, up to her session's end."""
        sm = H.s.npcs.index.get(o["nid"]) or {}
        hold = o["ah"] or sm.get("taken") or {}
        t0 = max(now - dtc, since(dev, o["slot"], o["nid"], now - dtc))
        n = H.s.npcs.active.get(o["nid"])
        if n is not None and (n.body.unconscious or o["ah"].get("ease")):
            return 0.0
        return max(0.0, min(now, f_(hold.get("end_t"), now)) - t0) / GAME_HOUR

    def work(self, H, hive, dev, dtc, now):
        st = dev["st"]
        for o in ECO.occ_of(H, dev).get(dev["id"], ()):
            h = self.hours(H, dev, o, dtc, now)
            for res, put in (("salt", LOGI.put), ("anatomy", ECO.put)):     # (goods to the tray, the rest to the bank)
                put(hive, res, ECO.made(H, hive, dev, res, h, {dev["id"]: [o]}), dev)
        full = [self.loop(dev, i, w)["ml"] / LOOP_ML for i, w in enumerate(dev["occ"]) if w]
        st["loop"] = round(sum(full) / len(full), 2) if full else 0.0
        st["beat"] = round(clamp(self.pace(hive, dev)), 2) if full else 0.0
        return stepped(dev)                            # True: the browsers are told (the row's `st` steps)

    # ---------------------------------------------------------------- the hive's hand
    def restart(self, H, hive, dev, by=None, push=True):
        if not hive_hand(H, hive, by) or ECO.running(dev) or not dev_on(dev):
            return False
        ECO.resume(dev, by, hive)                      # (st.on, proc.stopped, jam, st.jam: every mark a stop left)
        if push:
            H.devices.touch(dev, now=True)
        return ECO.running(dev)

    # ---------------------------------------------------------------- her mind, the snapshot, the panel
    def scores(self, c, d, cm, now):
        return {"slump": 1.4 if c.get("energy", 1.0) < 0.25 else 0.0}

    def body_text(self, n, now):
        return "Your wrists lie in two warm loops that count for something you cannot see."

    def snap(self, H, dev, slot, n, ah):
        return {"lp": round(self.loop(dev, slot, n.id)["ml"] / LOOP_ML, 2)}

    def vals(self, H, hive, dev, slot, n, sm):
        nid = dev["occ"][slot] if slot is not None else None
        return {"loop_ml": round(self.loop(dev, slot, nid)["ml"], 1) if nid else 0.0, "pace": round(self.pace(hive, dev), 2)}

    def vitals(self, H, dev, slot, n, sm):
        return {"loop_ml": round(self.loop(dev, slot, dev["occ"][slot])["ml"], 1)}

    def exposure(self, H, hive, dev, slot, n, sm):
        """What it will still do to her up to her projected exit: the arithmetic of tick, integrated."""
        nid = dev["occ"][slot]
        med = (n.d.get("med") if n is not None else sm.get("med")) or {}
        h, pace, r = P.horizon_s(H, hive, dev, slot, self, n, sm) / GAME_HOUR, self.pace(hive, dev), self.sp["med"]
        left = LOOP_ML - self.loop(dev, slot, nid)["ml"]
        return {"strain": min(r["strain"]["in"] * pace * h, max(0.0, r["strain"]["cap"] - f_(med.get("strain")))),
                "energy": -r["body.energy"]["in"] * pace * h,
                "draw_ml": min(left, LOOP_ML * h * GAME_HOUR / LOOP_S) if pace > 0 else 0.0}

    controls = P.Controls(
        head=[P.Wd.gauge("beat", "Pace", src="st.beat", lo=0, hi=1, dec=2)],
        tabs={"held": [P.Wd.meter("loop", "In the loops", src="fn:loop_ml", lo=0, hi=40, unit="ml", dec=0),
                       P.Wd.meter("strain", "Strain", src="med.strain", lo=0, hi=1, dec=2, marks=[(0.5, "the bench stops", 1)])],
              "machine": [P.Wd.meter("tray", "Salt in the tray", src="tray.salt", lo=0, hi=2, dec=1)]},
        dials=[P.Dial("pace", "Pace", hive=1.0, lim=0.4, step=0.1, dir=-1)],
        verbs=[P.Verb("halt", "sabotage", label="Stop the count", effect="stop", alarm=P.Alarm(now=0.05, why="noise"),
                      when=lambda c: None if ECO.running(c.dev) else "The bench is still.")],
        exposure=("strain", "energy", "draw_ml"), procedure=("st.on",), logs={"halt": "The count stopped"},
        hive_verbs=("restart", "retune"))
