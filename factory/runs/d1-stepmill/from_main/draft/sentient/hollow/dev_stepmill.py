# FIRST DRAFT, NEVER IMPORTED OR RUN (written Dec 23 by the first builder; it only parses).  Shapes copied from the proven
# devkit/demo/panel/dev_demo.py, dev_dynamo.py and dev_loom.py.  Lines marked CHECK rest on my reading, not on a run.
"""The Endless Stair, Voira-Esk (docs/hollow-kinds/stepmill.md): six crowned climbers turn a long drum of paddle-steps, and
its axle is the hive's line shaft: belts, the Carousel, the Ring, the Lavage floor and the Spark belt move at their pace.

Each climber works her own segment of the drum.  The drum's speed (st.w, rad/s) follows what they give together; a stall can
stand still alone (st.stall, a bit a stall): at the player's hand, or by itself when her strength is nearly gone - nobody is
ever dragged.  Climbing costs her strain, strength and sore soles; she is fed and watered at her place.  Resisting (a will
flag of her mind) makes her climb at x 0.4 and draws a pulse of the crown.
"""
import math

from ..core.rng import clamp
from ..life.memory import GAME_HOUR
from . import economy as ECO
from . import holds as HOLDS
from . import kindspec as KS
from . import panel as P
from .devices import register, Kind, hive_hand, HIVE_VERB, ache, sense
from .dev_basic import from_spec
from .panel import Alarm, Cos, Dial, Seq, Step, Verb
from .panel import Wd as W

SLOTS = 6
W_UNIT = 0.2             # rad/s of the drum for one full climber: (4/3) x her 0.15 of torque, so the shaft (1.2 w) keeps the line's 1.6 tq
W_MAX, W_IDLE = 1.2, 0.12          # the drum's top speed; an empty drum turned over by the crown circuit (makes no torque)
W_TAU = 8.0              # clock seconds: how fast the drum takes up a change
STRAIN_H, DRAIN_H, DRAIN_FLOOR = 0.07, 0.06, 0.05
COLLAPSE, RISE = 0.08, 0.35        # strength: her stall stops; it asks again
RESIST_X = 0.6           # her climbing x (1 - 0.6 resist)
RESIST_BG = 0.15
PULSE_GAP, PULSE_RT, PULSE_FADE = 8.0, 4.0, 0.35
STUMBLE_RT = 6.0
SPENT_AT = 0.55          # the panel's mark
FORWARD, UP = 0.29, 0.77           # from her cell's floor centre onto the step (kind_stepmill.js SEATS: the same numbers)
QUIET_OFF = ("floor", "power", "gone", "admin")     # ways out for which the framework leaves the crown on (needs.md)


def num(v, d=0.0):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else d


def _ready(H, n, key, gap):
    """At least `gap` REAL seconds since her last `key` (a floor a fast clock cannot shorten; on the hold's runtime dict)."""
    rt = getattr(n, "ahold_rt", None)
    if not isinstance(rt, dict):
        return True
    t = H.s.tick_n * 0.05
    last = rt.get(key)
    if last is not None and 0.0 <= t - last < gap:
        return False
    rt[key] = t
    return True


@register
@from_spec
class Stepmill(Kind):
    kind = "stepmill"

    # ------------------------------------------------------------------------------------------------ her place
    def body_at(self, dev, slot, n=None):
        p, yaw = Kind.body_at(self, dev, slot, n)
        # onto the step: forward along her facing (yaw 0 faces -z: CHECK against devices.yaw_of) and up the flank
        return [p[0] - math.sin(yaw) * FORWARD, p[1] - 0.0625 + UP, p[2] - math.cos(yaw) * FORWARD], yaw

    def st0(self, dev):
        return {"w": 0.0, "jam": False, "stall": 0, "n": 0}

    # ------------------------------------------------------------------------------------------------ state
    @staticmethod
    def still(dev, slot):
        return slot is not None and bool((int(num((dev.get("st") or {}).get("stall"))) >> int(slot)) & 1)

    @staticmethod
    def _halt(dev, slot, on, why=None):
        st = dev.setdefault("st", {})
        bits = int(num(st.get("stall")))
        st["stall"] = (bits | (1 << slot)) if on else (bits & ~(1 << slot))
        w = dev.setdefault("proc", {}).setdefault("why", {})
        if on:
            w[str(slot)] = why
        else:
            w.pop(str(slot), None)

    @staticmethod
    def stopped(dev):
        st = dev.get("st") or {}
        return bool(st.get("jam") or dev.get("jam") or dev.get("broken") or st.get("on") is False or not dev.get("on", True))

    def pace(self, dev):
        return clamp(num(P.dial(dev, "drum"), 1.0), 0.4, 1.0)

    def _give(self, dev, slot, ah, resist_bg=RESIST_BG):
        """What this climber gives the drum, 0..1, before tone and grip."""
        if self.stopped(dev) or self.still(dev, slot):
            return 0.0
        return self.pace(dev) * (1.0 - RESIST_X * KS.will(ah, "resist", resist_bg))

    def eco_units(self, hive, dev, res, occ_list):
        if res not in ("torque", "heat"):
            return None
        d = ECO.deck_index(dev)
        return sum(self._give(dev, o["slot"], o["ah"]) * ECO._tone_f("stepmill", o["med"]) * ECO._grip_f(hive, d)
                   for o in occ_list if not o["failing"])

    # ------------------------------------------------------------------------------------------------ a climber in the world
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self._halt(dev, slot, False)
        ah.pop("resist", None)
        n.d.setdefault("med", {}).setdefault("strain", 0.0)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        b, med, evs = n.body, n.d.setdefault("med", {}), []
        h = max(0.0, float(dtc)) / GAME_HOUR
        why = ((dev.get("proc") or {}).get("why") or {}).get(str(slot))
        down = bool(b.unconscious or b.collapsed)
        if self.still(dev, slot) and why == "spent" and b.energy >= RISE and not down:
            self._halt(dev, slot, False)
        if not self.still(dev, slot) and (down or b.energy < COLLAPSE):
            self._halt(dev, slot, True, "spent")
            H.devices.touch(dev)
            H.devices.log(dev, "slump", 1, name=str(H.name_of(n.id) or "someone").split()[0])
            evs.append("collapse")
        climbing = not self.stopped(dev) and not self.still(dev, slot) and not down
        ah["walking"] = climbing
        resisting = bool(ah.get("resist")) and climbing
        cr = n.d.get("crown")
        if resisting and now - num(ah.get("pulse_t"), -1e9) >= PULSE_GAP and _ready(H, n, "stair_pulse", PULSE_RT):
            HOLDS.pulse(H, n, why="stair")                        # CHECK: the shared door (holds.py:1300) sets pulse_t, ache, fx
            ah["pulse_t"] = round(now, 1)
            ah.pop("resist", None)
            evs.append("pulse")
        elif isinstance(cr, dict) and cr.get("pulse"):
            cr["pulse"] = round(max(0.0, num(cr.get("pulse")) - PULSE_FADE), 2)
        if climbing:
            k = self.pace(dev) * (1.0 - RESIST_X * (1.0 if resisting else 0.0))
            med["strain"] = round(clamp(num(med.get("strain")) + STRAIN_H * k * h), 4)
            if b.energy > DRAIN_FLOOR:
                b.energy = max(DRAIN_FLOOR, b.energy - DRAIN_H * k * h)
            p_st = 0.004 + 0.03 * num(med["strain"]) + (0.04 if b.energy < 0.3 else 0.0)
            if H.rng.random() < min(1.0, p_st * max(1.0, dtc)) and _ready(H, n, "stair_stumble", STUMBLE_RT):   # CHECK: the stream
                evs.append("stumble")
        for part in ("l_foot", "r_foot"):
            ache(b, part, 0.1 + 0.4 * clamp(num(med.get("strain"))))
        return evs

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """The vital floor: her stall stands still until she is let go; nothing done to her body."""
        if not self.still(dev, slot):
            self._halt(dev, slot, True, "eased")
            H.devices.touch(dev)
        ah["walking"] = False
        return []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        sm = H.s.npcs.index.get(n.id) or {}
        if isinstance(sm.get("med"), dict) and sm["med"]:
            n.d.setdefault("med", {}).update(sm["med"])
        h = max(0.0, float(dtc)) / GAME_HOUR
        if not self.stopped(dev) and not self.still(dev, slot):
            n.body.energy = max(min(n.body.energy, 0.1), n.body.energy - DRAIN_H * self.pace(dev) * (1 - RESIST_X * RESIST_BG) * h)

    # ------------------------------------------------------------------------------------------------ out of the world
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        if self.stopped(dev) or self.still(dev, slot):
            return
        med = sm.setdefault("med", {})
        k = self.pace(dev) * (1.0 - RESIST_X * RESIST_BG)
        med["strain"] = round(clamp(num(med.get("strain")) + STRAIN_H * k * max(0.0, float(dtc)) / GAME_HOUR, 0.0, 0.85), 5)

    # ------------------------------------------------------------------------------------------------ the drum
    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        occ = dev.get("occ") or []
        for i in range(SLOTS):
            if self.still(dev, i) and not (i < len(occ) and occ[i]):
                self._halt(dev, i, False)
        units = num(self.eco_units(hive, dev, "torque", ECO._occ_list(H.s.npcs, dev)))      # CHECK: a public reader (economy.occ_of)
        n = sum(1 for o in occ if o)
        want = 0.0 if self.stopped(dev) else clamp(W_UNIT * units, 0.0, W_MAX) if n else (W_IDLE if num(hive.get("power"), 1.0) > 0.05 else 0.0)
        w0 = num(st.get("w"))
        w = 0.0 if self.stopped(dev) else w0 + (want - w0) * (1.0 - math.exp(-max(0.0, float(dtc)) / W_TAU))      # (exact in any step)
        changed = round(w, 2) != round(w0, 2) or n != st.get("n")
        st.update(w=round(w, 5), n=n)
        return changed

    def snap(self, H, dev, slot, n, ah):
        return {"st": 1 if (self.still(dev, slot) or self.stopped(dev)) else 0}      # (never `u`: the browser's paddles own it)

    # ------------------------------------------------------------------------------------------------ ways out
    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        self._halt(dev, slot, False)
        if how in QUIET_OFF:
            if n is not None and n.d.get("crown"):
                HOLDS.crown_off(H, n, why="released", by=by)
            # CHECK: out of the world the framework hands n=None: crown_off_record needs her record (devices.py:2465)

    def emergency(self, H, hive, dev, slot):
        self._halt(dev, slot, True, "override")
        n = H.s.npcs.active.get((dev.get("occ") or [None] * SLOTS)[slot])
        if n is not None and n.d.get("crown"):
            HOLDS.crown_off(H, n, why="released")

    def give_back(self, H, hive, dev, slot, nid, n):
        return 0.0                                                # (it draws nothing from her)

    # ------------------------------------------------------------------------------------------------ the hive's levers
    def unjam(self, H, hive, dev, by=None):
        if not (dev.get("st") or {}).get("jam") or not hive_hand(H, hive, by):
            return False
        dev["st"]["jam"] = False
        dev.pop("jam", None)
        ECO.resume(dev, by, hive)
        H.devices.touch(dev, now=True)
        return True

    # ------------------------------------------------------------------------------------------------ what the panel reads
    def _med(self, n, sm):
        return (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}

    def exposure(self, H, hive, dev, slot, n, sm):
        secs = min(GAME_HOUR, P.horizon_s(H, hive, dev, slot, self, n, sm))
        k = 0.0 if self.stopped(dev) or self.still(dev, slot) else self.pace(dev)
        return {"strain": STRAIN_H * k * secs / GAME_HOUR, "energy": DRAIN_H * k * secs / GAME_HOUR}

    def vals(self, H, hive, dev, slot, n, sm):
        held = slot is not None and bool((dev.get("occ") or [None] * SLOTS)[slot])
        crown = bool((n.d if n is not None else (sm or {})).get("crown")) if held else False      # CHECK: the mirror's crown key
        still = held and (self.still(dev, slot) or self.stopped(dev))
        return {"still": still, "crowned": crown, "climbing": held and not still, "strain": num(self._med(n, sm).get("strain")) if held else 0.0,
                "share": self._give(dev, slot, (n.d.get("ahold") or {}) if n is not None else None) if held else 0.0,
                "steps": 12.0 * num((dev.get("st") or {}).get("w")) / (2 * math.pi)}

    def lamp(self, H, hive, dev):
        return None

    # ------------------------------------------------------------------------------------------------ the player's verbs
    def do_stopstall(self, H, hive, dev, slot, arg, by, conn):
        self._halt(dev, slot, True, "hand")

    def do_crown(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get(dev["occ"][slot])
        if n is None:
            return "She is too far away."
        HOLDS.crown_off(H, n, why="released", by=by, conn=conn)          # (gives the inert crown to the player: _drop_crown)

    controls = P.Controls(
        head=[W.gauge("torque", "Torque", src="line.torque", lo=0, hi=1, dec=2, marks=[(0.3, "belts stop below", 2)], tip="What the line shaft gives every deck. Six pairs of legs make it.")],
        tabs={
            "held": [W.meter("strain", "Strain", src="med.strain", lo=0, hi=1, marks=[(SPENT_AT, "her shift ends", 2)]),
                     W.wave("tread", "Her tread", src=lambda c: {"hz": min(2.0, c.v["steps"]) if c.v["climbing"] else 0.0, "amp": 0.6 if c.v["climbing"] else 0.0, "ph0": 0.0}, shape="breath", scope="slot"),
                     W.meter("share", "What she gives the drum", src="fn:share", lo=0, hi=1, scope="slot"),
                     W.seq("out")],
            "machine": [W.dial("drum"),
                        W.ring("drumring", "The drum", n=12, src=lambda c: {"angle": (c.now * num(c.v["st.w"]) / 3.0) % (2 * math.pi), "cells": [1] * 12}),
                        W.strip("stalls", "Stalls", n=6, src=lambda c: [0.0 if not o else 0.4 if Stepmill.still(c.dev, i) else 1.0 for i, o in enumerate(c.dev["occ"])]),
                        W.spark("wspark", "Drum speed, the last minute", src="st.w", n=60, lo=0, hi=1.2, every=1.0)],
            "hive": [W.meter("nerve", "Crown grip", src="line.nerve", lo=0, hi=1)]},
        # TO DO: the Torque map (Wd.map: belts, the Carousel, the Ring, the Lavage floor, the Spark belt per deck), tooth-true gear train, knocking log, tamper tab
        dials=[Dial("drum", "Drum speed", unit="x", hive=1.0, lim=0.4, step=0.05, dir=-1, tip="Slower steps for all six, and less torque for the whole hive.")],
        verbs=[Verb("stopstall", "care", on="slot", label="Stop her stall", when=lambda c: None if c.v["climbing"] else "Her stall is still."),
               Verb("crown", "release", on="slot", label="Prise the crown off", hold=2.0,
                    when=lambda c: "Stop her stall first." if not c.v["still"] else None if c.v["crowned"] else "The crown is off."),
               Verb("free", "release", on="slot", label="Open the stall", fx="free", alarm=Alarm(now=0.35, why="freed"),
                    when=lambda c: "Prise the crown off first." if c.v["crowned"] else None),
               Verb("jam", "sabotage", label="Jam the drum", trap=True, effect="jam", alarm=Alarm(now=0.10, why="noise", noise=("crunch", 0.7)),
                    when=lambda c: "The drum is jammed." if c.v["st.jam"] else None if num(c.v["st.w"]) > 0.01 else "The drum is still.")],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
            Step("stopstall", done=lambda v: v["still"]),
            Step("crown", done=lambda v: not v["crowned"], ready=lambda v: v["still"], why="Stop her stall first."),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["crowned"], why="Prise the crown off first.")])],
        override="Spring her stall", overload=True, hive_verbs=("restart", "unjam"),
        slotmap={"layout": "row6", "fields": [("energy", "Energy", "", "vit.energy"), ("strain", "Strain", "", "med.strain")]},      # CHECK: crown grip field
        cos=[Cos("drum", "color", "Drum light", "#a8ffc0")], presets={"Hive": {"drum": "#a8ffc0"}, "Forge": {"drum": "#ffb070"}},
        exposure=("strain", "energy", "held_s"), procedure=("st.on",))
