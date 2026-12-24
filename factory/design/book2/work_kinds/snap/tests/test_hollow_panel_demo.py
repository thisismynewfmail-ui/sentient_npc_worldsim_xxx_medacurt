"""The Slow Bench (key `demo`): the worked example of a device's panel, every widget type the engine knows in one table - never
part of the game, only judged: `python tests/test_hollow_panel_kind.py --kind demo`.
Three sit along a low bench of dark bone under one slow pendulum, a hand of each on a warm grip: each time it passes, a squeeze.
The squeezes wind the bench's spring, the spring drives a press, the press makes the hive's salt cakes.  What it takes: the
strength of a hand.  Her session is a GOAL (120 squeezes) under a clock (4 game hours): the harder of the two session forms.

In your own dev_<key>.py the imports are relative (`from . import panel as P`, `from .devices import register`), the identity
fields come from your KindSpec row, the last line is `register(YourKind)`, and DONE and LOG live in klines/<key>.py.
"""
import math
import os
import subprocess
import sys

sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]     # (the game, when this file is run or imported alone)

from sentient.core.rng import clamp
from sentient.hollow import devices as DV
from sentient.hollow import economy as ECO
from sentient.hollow import panel as P
from sentient.hollow import panel_math as PM
from sentient.hollow import panel_text as T
from sentient.hollow.panel import Alarm, ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from sentient.hollow.panel import Wd as W

GH = PM.GAME_HOUR                                      # 50 clock seconds
TURNS_GH, QUOTA, SESSION_GH = 40.0, 120.0, 4.0         # squeezes a game hour at the hive's pace; a session's; the clock's cap
STRAIN_TURN, ENERGY_TURN, STRAIN_STOP = 0.0025, 0.001, 0.6   # what a squeeze costs her; past this strain it asks no more
WIND_TURN, LETDOWN_GH, CAKE_W = 0.003, 0.12, 0.10      # what a squeeze winds (st.w, 0..1); the press lets down; a cake's worth
SOFT_S = 4.0                                           # clock seconds a stilled grip takes to soften
CAM = [[True, False, True, False, False, True], [False, True, True, False, True, False], [True, True, False, False, True, False]]
FRESH = {"turns": 0.0, "still": False, "soft_t": None, "band": True, "fit": 0.0}


def num(v, d=0.0):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else d


class Demo(DV.Kind):
    kind, label, noun, slots, pose = "demo", "Slow Bench", "the slow bench", 3, "demo"
    describe = "Three sit under one slow pendulum and wind the same spring, a hand each on a warm grip."
    alien = ("Ohm-Tesh", "the slow counting")
    free_label = "Let her up"
    harsh = {"on": "up"}

    # ------------------------------------------------------------------------------------------------ its state
    # dev["st"] what the tile publishes (only the keys of the row's `st`); dev["proc"] the kind's private process, its places in
    # dev["proc"]["s"][slot] (the `s.` sources); dev["p"] the dials, the framework's: read them with P.dial(dev, name, slot).
    def st0(self, dev):
        return {"on": True, "w": 0.35, "cover": 0, "slipped": 0, "damp": 0}

    def look(self, dev, slot):                         # for READING: vals, exposure, exit_t, when, lamp must never write
        return dict(FRESH, **P._place(dev, slot))

    def place(self, dev, slot):                        # for WRITING (made on the first write)
        s = dev.setdefault("proc", {}).setdefault("s", [])
        while len(s) <= slot:
            s.append(dict(FRESH))
        return s[slot]

    def med(self, n, sm):                              # her med record: the NPC's in the world, the index mirror's out of it
        m = n.d.setdefault("med", {}) if n is not None else (sm or {}).get("med")
        return m if isinstance(m, dict) else {}

    # ------------------------------------------- the one formula: tick, bg AND exposure use it, so the panel cannot lie (U-EXP)
    def rate(self, dev, slot, strain):                 # squeezes a clock second asked of her now
        p = self.look(dev, slot)                       # (a stop or a jam sets proc["stopped"] on every kind; st["on"] only this row has)
        if (dev.get("proc") or {}).get("stopped") or dev.get("broken") or p["still"] or p["turns"] >= QUOTA or strain >= STRAIN_STOP:
            return 0.0
        return TURNS_GH / GH * num(P.dial(dev, "pace"), 1.0)

    def ahead(self, dev, slot, strain, secs):          # (squeezes, strain, energy) over the next secs clock seconds
        p = self.look(dev, slot)
        turn = STRAIN_TURN * num(P.dial(dev, "grip", slot), 1.0) * (1.0 - 0.3 * p["fit"])
        k = max(0.0, min(self.rate(dev, slot, strain) * secs, QUOTA - p["turns"], (STRAIN_STOP - strain) / turn))
        return k, k * turn, k * ENERGY_TURN

    def _turn(self, dev, slot, med, secs, body=None):
        k, strain, energy = self.ahead(dev, slot, num(med.get("strain")), secs)
        if k > 0:
            self.place(dev, slot)["turns"] += k
            med["strain"] = num(med.get("strain")) + strain
            dev["st"]["w"] = clamp(num(dev["st"].get("w")) + k * WIND_TURN)
            if body is not None:
                body.energy = max(0.0, body.energy - energy)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        self._turn(dev, slot, self.med(n, None), dtc, n.body)
        return []

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        self._turn(dev, slot, self.med(None, sm), dtc)

    def work(self, H, hive, dev, dtc, now):
        st, tray = dev["st"], dev.setdefault("tray", {})
        if (dev.get("proc") or {}).get("stopped") or dev.get("broken"):
            return False
        down = min(num(st.get("w")), LETDOWN_GH * dtc / GH)
        st["w"] = num(st.get("w")) - down
        tray["salt"] = min(6.0, num(tray.get("salt")) + down / CAKE_W)
        return down > 0

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self.place(dev, slot).update(FRESH)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        self.place(dev, slot).update(FRESH)

    # ----------------------------------------------------------------------------------------- the hooks the panel reads
    def session_s(self, H, hive, dev, slot, med):
        return SESSION_GH * GH

    def exit_t(self, H, hive, dev, slot, n, sm):       # a goal session's projected finish; None: her clock's end alone holds
        r = self.rate(dev, slot, num(self.med(n, sm).get("strain")))
        return H.now() + (QUOTA - self.look(dev, slot)["turns"]) / r if r > 0 else None

    def exposure(self, H, hive, dev, slot, n, sm):     # what it still takes of her in the NEXT GAME HOUR, or to her exit if sooner
        secs = min(GH, P.horizon_s(H, hive, dev, slot, self, n, sm))
        _, strain, energy = self.ahead(dev, slot, num(self.med(n, sm).get("strain")), secs)
        return {"strain": strain, "energy": energy}

    def keep_ends(self, H, hive, dev, only=None):
        """BEFORE anything that slows or stops a goal session: her end lowered to the finish she had, at the hive's own pace.
        Without it the goal moves away, her projected exit falls back to the clock's end, held_s rises and the monitor undoes
        the verb.  A device-wide stop (a jam, the override of ONE place) stops the others too: lower all of them.  Floored to
        a tenth: lower_end rounds to 0.1 s, and 0.05 s rounded UP is already a rise."""
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid and (only is None or i == only):
                end = H.now() + max(0.0, QUOTA - self.look(dev, i)["turns"]) / (TURNS_GH / GH)
                DV.lower_end(H, nid, math.floor(end * 10.0) / 10.0)

    def scale_session(self, H, hive, dev, slot, p, old, new):      # called after a dial of apply="scale_session" has turned
        self.keep_ends(H, hive, dev)

    def emergency(self, H, hive, dev, slot):
        """The override's half: every step of her release at once; the framework frees her next, then STOPS THE DEVICE.  (Does
        it hold something of her body?  H.devices.give_back(hive, dev, slot, "override") here, as the default does.)"""
        self.keep_ends(H, hive, dev)
        self.place(dev, slot).update(still=True, band=False)

    def restart(self, H, hive, dev, by=None, push=True):
        """A Wright's hand after a stop or a jam.  The framework's default does NOTHING: without this one the bench stays still
        for good.  Never the player: hive_hand."""
        if not DV.hive_hand(H, hive, by) or dev.get("broken") or dev["st"].get("on", True):
            return False
        ECO.resume(dev, by, hive)                      # (st.on, the jam, its holds)
        if push:
            H.devices.touch(dev, now=True)
        return True

    def pins(self, H, hive, dev, lid):
        return CAM

    def lamp(self, H, hive, dev):
        occ = [i for i, o in enumerate(dev.get("occ") or ()) if o]
        return "resting" if occ and all(self.look(dev, i)["still"] for i in occ) else None

    def vals(self, H, hive, dev, slot, n, sm):
        """What the predicates and more than one widget read: v["..."] and "fn:...".  Small, no writes, no record loads, the
        same keys every time.  (One widget's drawing belongs in a callable src= in the table: computed only in view.)"""
        held = slot is not None and bool((dev.get("occ") or ())[slot:slot + 1] and dev["occ"][slot])
        p = self.look(dev, slot) if held else FRESH
        strain = num(self.med(n, sm).get("strain")) if held else 0.0
        r = self.rate(dev, slot, strain) if held else 0.0
        return {"turns": p["turns"], "still": p["still"], "band": p["band"], "fit": p["fit"], "strain": strain, "rate": r * GH,
                "soft": 0.0 if p["soft_t"] is None else clamp((H.now() - p["soft_t"]) / SOFT_S),
                "left": T.held_words((QUOTA - p["turns"]) / r) if r > 0 else "none asked of her now"}

    # --------------------------------------------------- the verbs' effects: do_<verb>(self, H, hive, dev, slot, arg, by, conn)
    # None / True / P.Done(...): done.  A non-empty string: not now, and why (everything put back).  False: nothing happened.
    def do_rest(self, H, hive, dev, slot, arg, by, conn):
        nid = dev["occ"][slot]
        med = self.med(H.s.npcs.active.get(nid), H.s.npcs.index.get(nid))
        med["strain"] = max(0.0, num(med.get("strain")) - 0.03)
        # your own log line (the framework logs only its own verbs): given names, numbers, places - nothing else
        H.devices.log(dev, "rest", name=str(H.name_of(nid) or "someone").split()[0])

    do_salve = do_rest

    def do_guide(self, H, hive, dev, slot, arg, by, conn):
        p = self.place(dev, slot)                      # an align lock is no gate: arg is the quality 0..1 of the player's set
        p["fit"] = max(p["fit"], num(arg))             # (monotone: a poor set never undoes a good one)

    def do_damp(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["damp"] = 1

    def do_fill(self, H, hive, dev, slot, arg, by, conn):
        for nid in dev["occ"]:
            n = H.s.npcs.active.get(nid) if nid else None
            if n is not None:
                n.body.hunger = max(0.0, n.body.hunger - 0.1)
        # (arg is the food's key; needs="food" takes one of it out of the pack once the act stands)

    def do_mark(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["mark"] = arg

    def do_still(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev, slot)             # first her end, then the stop
        self.place(dev, slot).update(still=True, soft_t=round(H.now(), 2))

    def do_lift(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot)["band"] = False

    def do_cover(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["cover"] = 1
        dev.setdefault("proc", {})["cover_t"] = round(H.now(), 2)

    def do_slip(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["slipped"] = 1                       # (its effect= empties the spring, through the economy)

    def do_wedge(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev)                   # (its effect= is "jam": the work stops for all three)
        H.devices.log(dev, "wedged", 1)

    def do_turn(self, H, hive, dev, slot, arg, by, conn):
        return P.Done("The tumblers drop: the bench will take nobody for two hours.")

    do_sigil = do_turn                                 # a sigil opens the lock; the lock's OWN verb does not run: do it here

    def do_dimband(self, H, hive, dev, slot, arg, by, conn):
        rec = (hive.get("census") or {}).get(arg)      # a row verb: slot None, arg the row's band
        if not isinstance(rec, dict) or rec.get("dim"):
            return "Her band is dark already."
        rec["dim"] = True

    def do_take(self, H, hive, dev, slot, arg, by, conn):
        tray = dev.setdefault("tray", {})              # a tray verb: arg is the row's i
        if num(tray.get("salt")) < 1:
            return "The rack is empty."
        tray["salt"] = num(tray["salt"]) - 1
        return P.Done(items=[{"k": "salt", "n": 1}])   # handed over only after the monitor has passed the act

    # ======================================================================================================== the table
    controls = P.Controls(
        head=[W.gauge("spring", "The spring", src="st.w", lo=0, hi=1, dec=2, marks=[(0.2, "the press slows", 1)], bands=[(0.0, 0.2, 1)],
                      tip="Every squeeze winds it a little; the press lets it down.")],
        tabs={
            "held": [
                W.section("hand", "Her hand", [
                    W.meter("tired", "How tired it is", src="med.strain", lo=0, hi=1, marks=[(STRAIN_STOP, "the grip lets her be", 2)]),
                    W.bars("grips", "The grip", items=[("ask", "Asks of her", "p.grip"), ("fit", "Fits her palm", "fn:fit")], scope="slot"),
                    W.bones("bones", "Hand and forearm", ["r_hand", "r_forearm"], src=lambda c: {"r_hand": {"knit": 1.0}, "r_forearm": {"knit": 1.0}}, scope="slot"),
                    W.face("face", "Her face", src=lambda c: {"brow": clamp(c.v["strain"] / STRAIN_STOP), "eyes": 0.5, "mouth": 0.3}, scope="slot")]),
                W.wave("squeeze", "Her squeeze", src=lambda c: {"hz": c.v["rate"] / GH, "amp": 0.6 if c.v["rate"] > 0 else 0.0, "ph0": 0.0}, shape="breath", scope="slot"),
                W.readout("count", "Her count", rows=[("turns", "Turns given", "fn:turns"), ("left", "Still to give", "fn:left")], scope="slot"),
                W.note("word", "What it asks", src=lambda c: "She squeezes when it passes, about %d times an hour." % round(c.v["rate"]) if c.v["rate"] > 0 else "The grip asks nothing of her.", scope="slot"),
                W.dial("grip"), W.lock("pad"), W.seq("out"), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.flow("train", "From hand to press", src=lambda c: {"e": {"hand": num(c.v["st.w"]), "drive": num(c.v["st.w"]), "press": 0.5}, "n": {"spring": 1 if num(c.v["st.w"]) < 0.2 else 0}},
                       nodes=[{"id": i, "label": lab, "x": x, "y": y, "kind": "bone"} for i, lab, x, y in (("grips", "Grips", 0, .5), ("spring", "Spring", .4, .5), ("press", "Press", .8, .2), ("rack", "Rack", .8, .8))],
                       edges=[{"id": "hand", "a": "grips", "b": "spring", "res": "torque"}, {"id": "drive", "a": "spring", "b": "press", "res": "torque"}, {"id": "press", "a": "press", "b": "rack", "res": "heat"}]),
                W.ring("pend", "The pendulum", n=3, src=lambda c: {"angle": 0.35 * math.sin(c.now * 0.8), "cells": [1 if o else 0 for o in c.dev["occ"]]}),
                W.series("leaves", "Leaves of the spring", n=4, src=lambda c: {"cells": [clamp(num(c.v["st.w"]) * 4 - i) for i in range(4)]}),
                W.spark("wind", "Wind, the last minute", src="st.w", n=60, every=1.0),
                W.curve("down", "If they all stopped", src=lambda c: {"pts": [[i, max(0.0, num(c.v["st.w"]) - LETDOWN_GH * i)] for i in range(0, 13, 2)], "now": 0}, xhi=12, yhi=1, xunit="h", marks=[(0.2, "the press slows", 1)]),
                W.map("hall", "Along the bench", decks=[1], nodes=[{"id": "n%d" % i, "label": "Seat %d" % (i + 1), "x": i, "y": 0} for i in range(3)] + [{"id": "sp", "label": "Spring", "x": 1, "y": 1}],
                      edges=[{"id": "e%d" % i, "a": "n%d" % i, "b": "sp"} for i in range(3)],
                      src=lambda c: {"tok": [{"id": "t%d" % i, "e": "e%d" % i, "t": (c.now * 0.05 + i / 3.0) % 1.0, "tone": 0, "label": "a turn"} for i, o in enumerate(c.dev["occ"]) if o], "e": {}}),
                W.pins("cam", "The press's cam", rows=3, cols=6, src=lambda c: CAM),
                W.list("sat", "Who sits here", cols=[("who", "Name"), ("turns", "Turns")], src=lambda c: [{"who": c.H.name_of(o), "turns": int(c.k.look(c.dev, i)["turns"])} for i, o in enumerate(c.dev["occ"]) if o]),
                W.lamp("press", "The press", {"turning": ("Turning", 0), "slack": ("Slack", 1), "still": ("Still", 2)}, src=lambda c: "still" if c.v["st.on"] is False else "slack" if num(c.v["st.w"]) <= 0.02 else "turning"),
                W.strip("cakes", "On the rack", n=6, src=lambda c: [1.0 if i < num(c.v["tray.salt"]) - 0.999 else 0.0 for i in range(6)]),
                W.tray("take", "The rack", src=lambda c: [{"i": 0, "k": "salt", "label": "Cakes of salt", "n": int(num(c.v["tray.salt"]))}] if num(c.v["tray.salt"]) >= 1 else []),
                W.toggle("damp", "Felt on the tick", on="Hushed", off="Ticking", src="st.damp")],
            "hive": [W.meter("salt_bank", "Salt in the vaults", src="stock.salt", lo=0, hi=40, dec=0)]},
        dials=[Dial("grip", "Ease her grip", unit="x", hive=1.0, lim=0.3, step=0.05, dir=-1, on="slot", tip="How hard it asks her to squeeze. A Wright's service puts it back."),
               Dial("pace", "Slow the pendulum", unit="x", hive=1.0, lim=0.5, step=0.05, dir=-1, apply="scale_session"),
               Dial("warm", "Warm the grips", unit="C", hive=34.0, lim=36.0, step=0.5, dir=1)],
        verbs=[
            # care.  (`when` answers None: offered, or the words that say why not.  A device's verb reads "st.x", never plain "x": trap 4.7)
            Verb("rest", "care", on="slot", label="Rest her hand", cd=60.0, when=lambda c: None if c.v["strain"] > 0.01 else "Her hand is rested."),
            Verb("salve", "care", on="slot", label="Salve her palm", draws={"gel": 0.2}, cap_gh=2, tip="A little of the hive's gel: never offered at its care reserve."),
            Verb("guide", "care", on="slot", label="Set the pad true"),                          # the align lock's input
            Verb("damp", "care", label="Lay felt on the tick", when=lambda c: T.WHY["latched"] if c.v["st.damp"] else None),
            Verb("fill", "care", label="Fill the trough", needs="food"),                         # (chips: one a food she carries)
            Verb("mark", "care", label="Call the time from", arg=ArgSpec.pick(lambda c: [[i, "Seat %d" % (i + 1), c.v["st.mark"] == i] for i, o in enumerate(c.dev["occ"]) if o]),
                 when=lambda c: "Nobody sits here." if c.empty else None),                       # (chips: the choices as they are now)
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name")),
            Verb("tap", "care", on="slot", label="Tap the bench", fx="tap", arg=ArgSpec.keys("hope", "wait")),
            # her way out
            Verb("still", "release", on="slot", label="Still her grip", when=lambda c: "Her grip is still." if c.v["still"] else None),
            Verb("lift", "release", on="slot", label="Lift the wrist band", hold=1.0, when=lambda c: None if c.v["band"] else "The band is up."),
            Verb("free", "release", on="slot", label="Let her up", fx="free", when=lambda c: "Lift the wrist band first." if c.v["band"] else None),
            Verb("sigil", "release", label="Show it a sigil", needs="sigil", hold=1.0, opens="tumblers", effect="lockout:2"),
            Verb("rise", "release", label="Let all of them up", needs="sigil", hold=3.0, fx="free_all", when=lambda c: "Nobody sits here." if c.empty else None),
            # sabotage
            Verb("cover", "sabotage", label="Lift the spring's cover", hold=1.0, effect="(step)", when=lambda c: "It is off already." if c.v["st.cover"] else None),
            Verb("slip", "sabotage", label="Slip the spring", hold=2.0, needs="metal", noise=("scrape", 0.4), effect="line_zero:mainspring@dev:0",
                 alarm=Alarm(now=0.05, found=0.05, why="noise", noise=("clang", 0.8)), when=lambda c: "The spring has slipped." if c.v["st.slipped"] else None),
            Verb("wedge", "sabotage", label="Wedge the pendulum", needs="metal_or_plate", effect="jam", alarm=Alarm(now=0.10, found=0.05, noise=("crunch", 0.7)),
                 when=lambda c: "It hangs still already." if c.v["st.on"] is False else None),
            Verb("haul", "sabotage", label="Tip the empty bench", trap=True, effect="stop", when=lambda c: "It hangs still already." if c.v["st.on"] is False else None),
            Verb("turn", "sabotage", label="Turn the tumblers", effect="lockout:2"),             # the four gates' inputs
            Verb("order", "sabotage", label="Press the toggles", effect="stock_spoil:salt:tray"),
            Verb("catch", "sabotage", label="Catch the pendulum", effect="false_sum"),
            Verb("cams", "sabotage", label="Set the cam's pins", effect="stale:ledger"),
            Verb("dimband", "sabotage", on="row", label="Dim her band", alarm=Alarm(found=0.05), when=lambda c: "Dark already." if ((c.row or {}).get("_rec") or {}).get("dim") else None),
            # loot
            Verb("take", "loot", label="Take a cake of salt"),
            Verb("cell", "loot", label="Take a lumen cell", gives=("lumen_cell", 1)),
            Verb("scoop", "loot", label="Scoop the loose salt", effect="take:salt:1")],
        seqs=[Seq("out", "release", on="slot", label="Let her up", steps=[
                  Step("still", done=lambda v: v["still"]),
                  Step(None, done=lambda v: v["soft"] >= 1.0, run=lambda v: v["still"] and v["soft"] < 1.0, prog=lambda v: v["soft"], label="The grip softens"),
                  Step("lift", done=lambda v: not v["band"], ready=lambda v: v["soft"] >= 1.0, why="Wait for the grip to soften."),
                  Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["band"], why="Lift the wrist band first.")]),
              Seq("unwind", "sabotage", on="device", label="Unwind the bench", steps=[
                  Step("cover", done=lambda v: v["st.cover"]),
                  Step(None, done=lambda v: v["st.slipped"] or (v["st.cover"] and v["now"] - num(v["pr.cover_t"]) >= 3.0), run=lambda v: v["st.cover"], prog=lambda v: (v["now"] - num(v["pr.cover_t"])) / 3.0, label="The leaves settle"),
                  Step("slip", done=lambda v: v["st.slipped"], why="Let the leaves settle first.")])],
        locks=[Lock("tumblers", "match", label="The housing's tumblers", verb="turn", sigil="sigil", ok_text="The tumblers drop.", bad_text="They slip back."),
               Lock("toggles", "order", label="The rack's toggles", verb="order", n=3), Lock("beat", "timing", label="The pendulum's catch", verb="catch"),
               Lock("cams", "pins", label="The cam's pins", verb="cams"), Lock("pad", "align", on="slot", label="The pad under her palm", verb="guide", found=0.0)],
        override="Trip the bench", overload=True, hive_verbs=("restart", "retune", "rekey"), find={"modes": ("name", "town", "kin"), "acts": ("dimband",)},
        slotmap={"layout": "row3", "fields": [("turns", "Turns", "", "s.turns"), ("strain", "Hand", "", "med.strain")], "names": ["left", "middle", "right"]},
        vit=("hr", "pain", "stress", "energy", "con"), states={"resting": ("Resting", 1)},
        cos=[Cos("grain", "color", "Grain of the bone", "#4a5a50"), Cos("lamp", "swatch", "Lamp", "#ffb36b", choices=["#ffb36b", "#8fd0c0"]),
             Cos("sway", "range", "Sway of the lamp's light", 0.4, lo=0, hi=1, step=0.05), Cos("felt", "check", "Felt cover", True),
             Cos("mark", "enum", "Seat marks", "rings", choices=["rings", "waves"]), Cos("tock", "range", "Tick volume (what you hear)", 0.5, lo=0, hi=1, step=0.1)],
        presets={"Hive": {}, "Embers": {"lk_hue": "#ff7a3a", "lamp": "#ffb36b"}, "Tide": {"lk_hue": "#3a8aa0", "mark": "waves"}},
        looks={"lk_hue": "#8fd0c0", "lk_hum": 0.4}, logs={"wedged": "The pendulum hangs crooked"},
        exposure=("strain", "energy"), procedure=("st.on",))


# ================================================================================================= klines/<key>.py, the panel's half
DONE = {
    ("demo", "still"): "The grip lets go of its count. Her fingers open.",
    ("demo", "lift"): "The band swings up off her wrist.",
    ("demo", "free"): "She stands, a little unsteady, and flexes her hand.",
    ("demo", "rest"): "You hold her hand still a moment. The ache goes out of it.",
    ("demo", "salve"): "Cool gel, worked into the palm.",
    ("demo", "damp"): "The tick sinks to a soft pat.",
    ("demo", "cover"): "Bone creaks. The leaves of the spring lie open.",
    ("demo", "slip"): "The spring lets go all at once, with a long falling note.",
    ("demo", "wedge"): "The pendulum stops against the wedge and hangs there.",
    ("demo", "take"): "It is warm from the press, and smells of the sea.",
}
LOG = {("demo", "rest"): "{name} let her hand lie still"}

# the row's verbs and effects: exactly the compiled table's, the framework's own among them (test_hollow_panel_kind.py says what is missing)
VERBS = {"rest": "care", "salve": "care", "guide": "care", "damp": "care", "fill": "care", "mark": "care", "speak": "care",
         "tap": "care", "dial": "care", "take": "loot", "cell": "loot", "scoop": "loot", "cover": "sabotage", "slip": "sabotage",
         "wedge": "sabotage", "haul": "sabotage", "turn": "sabotage", "order": "sabotage", "catch": "sabotage",
         "cams": "sabotage", "dimband": "sabotage", "ov_open": "sabotage", "ov_push": "sabotage", "still": "release",
         "lift": "release", "free": "release", "sigil": "release", "rise": "release", "override": "release", "rekey": "hive",
         "retune": "hive", "restart": "hive"}
EFFECTS = {"sigil": "lockout:2", "cover": "(step)", "slip": "line_zero:mainspring@dev:0", "wedge": "jam", "haul": "stop",
           "turn": "lockout:2", "order": "stock_spoil:salt:tray", "catch": "false_sum", "cams": "stale:ledger",
           "cell": "take:lumen_cell:1", "scoop": "take:salt:1", "override": "stop", "ov_open": "(step)", "ov_push": "break"}


def install():
    """The demo registered for this process, its words loaded as a kind's own are (panel_text.load_klines checks them)."""
    import types
    import hollowstand as HS
    HS.standin_kind("demo", cls=Demo, label="Slow Bench", name="Slow Bench", noun="the slow bench", slots=3, deck=(1,), pose="demo",
                    describe=Demo.describe, alien=Demo.alien, makes={"salt": 1.0}, st={"on": 0, "w": 0.05, "cover": 0, "slipped": 0, "damp": 0},
                    verbs=VERBS, effects=EFFECTS)
    pkg, mod = types.ModuleType("demo_klines"), types.ModuleType("demo_klines.demo")
    pkg.__path__, pkg.KINDS, mod.DONE, mod.LOG = [], ("demo",), DONE, LOG
    sys.modules.update({"demo_klines": pkg, "demo_klines.demo": mod})
    T.load_klines("demo_klines", ["demo"])
    return DV.KINDS["demo"]


if __name__ == "__main__":                 # (run alone: judged as every kind is)
    sys.exit(subprocess.call([sys.executable, "-B", os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_hollow_panel_kind.py"),
                              "--kind", "demo"] + sys.argv[1:]))
