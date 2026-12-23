"""The Slow Bench (key `demo`): the handbook's worked example of a panel (runs/devkit/02_panel.md) - never part of the game.

Three sit along a low bench of dark bone under one slow pendulum, a hand of each on a warm grip: each time it passes, a squeeze.
The squeezes wind the bench's spring, the spring drives the press, the press makes the hive's salt cakes.  What it takes: the
strength of a hand.  Her session is a GOAL (120 squeezes) under a clock (4 game hours), the harder of the two session forms.

In your own file the imports are relative (`from . import panel as P`, `from .devices import register, Kind`), the identity
fields (label, describe, slots, pose, ...) come from your KindSpec row, and the last line is `register(YourKind)`.
"""
import math

from sentient.core.rng import clamp
from sentient.hollow import devices as DV
from sentient.hollow import panel as P
from sentient.hollow import panel_math as PM
from sentient.hollow import panel_text as T
from sentient.hollow.panel import Alarm, ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from sentient.hollow.panel import Wd as W

GH = PM.GAME_HOUR                 # 50 clock seconds
TURNS_GH = 40.0                   # squeezes a game hour at the hive's pace
QUOTA = 120.0                     # ... and a session's worth of them (3 game hours at that pace)
SESSION_GH = 4.0                  # the clock's own cap on a session
STRAIN_TURN = 0.0025              # what one squeeze at the hive's grip costs her hand (med.strain: 0.10 a game hour)
ENERGY_TURN = 0.0010              # ... and her body's energy
STRAIN_STOP = 0.6                 # past this strain the grip asks nothing more of her
WIND_TURN = 0.003                 # what a squeeze winds the spring (st.w, 0..1)
LETDOWN_GH = 0.12                 # what the press takes off the spring in a game hour, at work
CAKE_W = 0.10                     # spring to a cake of salt
SOFT_S = 4.0                      # clock seconds a stilled grip takes to soften
CAM = [[True, False, True, False, False, True], [False, True, True, False, True, False], [True, True, False, False, True, False]]
FRESH = {"turns": 0.0, "still": False, "soft_t": None, "band": True, "fit": 0.0}


def num(v, d=0.0):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else d


class Demo(DV.Kind):
    kind = "demo"
    label = "Slow Bench"
    noun = "the slow bench"
    describe = "Three sit under one slow pendulum and wind the same spring, a hand each on a warm grip."
    alien = ("Ohm-Tesh", "the slow counting")
    slots = 3
    pose = "demo"
    free_label = "Let her up"
    harsh = {"on": "up"}

    # ------------------------------------------------------------------------------------------------ its state
    # dev["st"]           what the TILE publishes and the model shows: only the keys of the row's `st`
    # dev["proc"]         the kind's private process; dev["proc"]["s"][slot] is the place's own record (the `s.` sources)
    # dev["p"]            the dials: the framework's; read them with P.dial(dev, name, slot), never write them
    def st0(self, dev):
        return {"on": True, "w": 0.35, "cover": 0, "slipped": 0, "damp": 0}

    def look(self, dev, slot):
        """The place's record for READING: a copy with defaults.  vals, exposure, exit_t, when and lamp must never write."""
        return dict(FRESH, **P._place(dev, slot))

    def place(self, dev, slot):
        """The place's record for WRITING (made on the first write)."""
        s = dev.setdefault("proc", {}).setdefault("s", [])
        while len(s) <= slot:
            s.append(dict(FRESH))
        return s[slot]

    def med(self, n, sm):
        m = n.d.setdefault("med", {}) if n is not None else (sm or {}).get("med")
        return m if isinstance(m, dict) else {}

    # ------------------------------------------------------------------------------------------- the one formula
    def rate(self, dev, slot, strain):
        """Squeezes a clock second the pendulum asks of her now."""
        st, p = dev.get("st") or {}, self.look(dev, slot)
        if not st.get("on", True) or dev.get("broken") or p["still"] or p["turns"] >= QUOTA or strain >= STRAIN_STOP:
            return 0.0
        return TURNS_GH / GH * num(P.dial(dev, "pace"), 1.0)

    def ahead(self, dev, slot, strain, secs):
        """(squeezes, strain, energy) over the next secs clock seconds: tick, bg AND exposure all use it, so the panel can
        never promise something else than what happens (U-EXP)."""
        turn = STRAIN_TURN * num(P.dial(dev, "grip", slot), 1.0) * (1.0 - 0.3 * self.look(dev, slot)["fit"])
        k = self.rate(dev, slot, strain) * max(0.0, secs)
        k = min(k, QUOTA - self.look(dev, slot)["turns"], (STRAIN_STOP - strain) / turn if turn > 0 else k)
        k = max(0.0, k)
        return k, k * turn, k * ENERGY_TURN

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        med = self.med(n, None)
        k, strain, energy = self.ahead(dev, slot, num(med.get("strain")), dtc)
        if k > 0:
            self.place(dev, slot)["turns"] += k
            med["strain"] = num(med.get("strain")) + strain
            n.body.energy = max(0.0, n.body.energy - energy)
            dev["st"]["w"] = clamp(num(dev["st"].get("w")) + k * WIND_TURN)
        return []

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med = self.med(None, sm)
        k, strain, _ = self.ahead(dev, slot, num(med.get("strain")), dtc)
        if k > 0:
            self.place(dev, slot)["turns"] += k
            med["strain"] = num(med.get("strain")) + strain
            dev["st"]["w"] = clamp(num(dev["st"].get("w")) + k * WIND_TURN)

    def work(self, H, hive, dev, dtc, now):
        st = dev["st"]
        if not st.get("on", True) or dev.get("broken"):
            return False
        down = min(num(st.get("w")), LETDOWN_GH * dtc / GH)
        st["w"] = num(st.get("w")) - down
        tray = dev.setdefault("tray", {})
        tray["salt"] = min(6.0, num(tray.get("salt")) + down / CAKE_W)
        return down > 0

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self.place(dev, slot).update(FRESH)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        self.place(dev, slot).update(FRESH)

    # ----------------------------------------------------------------------------- the hooks the panel reads
    def session_s(self, H, hive, dev, slot, med):
        return SESSION_GH * GH

    def exit_t(self, H, hive, dev, slot, n, sm):
        """A goal session's projected finish; None: her clock's end alone holds."""
        r = self.rate(dev, slot, num(self.med(n, sm).get("strain")))
        return H.now() + (QUOTA - self.look(dev, slot)["turns"]) / r if r > 0 else None

    def exposure(self, H, hive, dev, slot, n, sm):
        """What it will still take of her in the NEXT GAME HOUR, or up to her exit if that is sooner."""
        secs = min(GH, P.horizon_s(H, hive, dev, slot, self, n, sm))
        _, strain, energy = self.ahead(dev, slot, num(self.med(n, sm).get("strain")), secs)
        return {"strain": strain, "energy": energy}

    def keep_ends(self, H, hive, dev, only=None):
        """BEFORE anything that slows or stops a goal session: her end lowered to the finish she had, at the hive's own
        pace.  Without it the goal moves out of reach, her projected exit falls back to the clock's end, held_s rises and
        the monitor undoes the verb (counted in panel.MONOTONE: a red test)."""
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid and (only is None or i == only):
                left = (QUOTA - self.look(dev, i)["turns"]) / (TURNS_GH / GH)
                DV.lower_end(H, nid, H.now() + max(0.0, left))

    def scale_session(self, H, hive, dev, slot, p, old, new):
        """The dial `pace` (apply="scale_session") calls this after it has turned."""
        self.keep_ends(H, hive, dev)

    def emergency(self, H, hive, dev, slot):
        """The override: every step of her release at once, in a safe order.  (Hold something of her body - a flask, a
        circuit?  Give it back here through H.devices.give_back(hive, dev, slot, "override"), as the default does.)"""
        self.keep_ends(H, hive, dev, slot)
        self.place(dev, slot).update(still=True, band=False)

    def pins(self, H, hive, dev, lid):
        return CAM

    def lamp(self, H, hive, dev):
        occ = [i for i, o in enumerate(dev.get("occ") or ()) if o]
        return "resting" if occ and all(self.look(dev, i)["still"] for i in occ) else None

    def vals(self, H, hive, dev, slot, n, sm):
        """The `fn:` sources, and what `when`, `done`, `ready`, `run` read as c.v["..."] / v["..."].  Called for every live
        message (every 0.5 s a viewer) and for every act: cheap, no record loads, no writes; the same keys every time."""
        st, now = dev.get("st") or {}, H.now()
        p = self.look(dev, slot) if slot is not None else dict(FRESH)
        strain = num(self.med(n, sm).get("strain")) if (n is not None or sm) else 0.0
        r = self.rate(dev, slot, strain) if slot is not None and (dev.get("occ") or [None])[slot] else 0.0
        occ = [i for i, o in enumerate(dev.get("occ") or ()) if o]
        w, salt = num(st.get("w")), int(num((dev.get("tray") or {}).get("salt")))
        soft = 0.0 if p["soft_t"] is None else clamp((now - num(p["soft_t"])) / SOFT_S)
        return {
            "halted": not st.get("on", True), "damp": st.get("damp"), "cover": st.get("cover"), "slipped": st.get("slipped"),
            "turns": round(p["turns"], 1), "still": p["still"], "soft": soft, "band": p["band"], "fit": p["fit"], "strain": strain,
            "ask": num(P.dial(dev, "grip", slot), 1.0) if r > 0 else 0.0,
            "left": T.held_words((QUOTA - p["turns"]) / r) if r > 0 else "none asked of her now",
            "wave": {"hz": round(r, 3), "amp": 0.6 if r > 0 else 0.0, "ph0": 0.0},                # (drawn by the browser)
            "bones": {"r_hand": {"knit": 1.0}, "r_forearm": {"knit": 1.0}},                       # knit 1: whole
            "face": {"brow": round(clamp(strain / STRAIN_STOP), 2), "eyes": 0.5, "mouth": 0.3},
            "word": "The grip asks nothing of her." if r <= 0 else "She squeezes when it passes, about %d times an hour." % round(r * GH),
            "train": {"e": {"hand": round(clamp(r * GH / TURNS_GH), 2), "drive": round(w, 2), "press": 1.0 if w > 0.02 else 0.0},
                      "n": {"spring": 1 if w < 0.2 else 0}},
            "pend": {"angle": round(0.35 * math.sin(now * 0.8), 2), "cells": [1 if i in occ else 0 for i in range(3)]},
            "leaves": {"cells": [round(clamp(w * 4 - i), 2) for i in range(4)]},
            "cakes": [1.0 if i < salt else 0.0 for i in range(6)],
            "down": {"pts": [[i, round(max(0.0, w - LETDOWN_GH * i), 3)] for i in range(0, 13, 2)], "now": 0},
            "hall": {"tok": [{"id": "t%d" % i, "e": "e%d" % i, "t": round((now * 0.05 + i / 3.0) % 1.0, 2), "tone": 0, "label": "a turn"}
                             for i in occ], "e": {}},
            "cam": CAM,
            "sat": [{"who": P._txt(H.name_of(dev["occ"][i])), "turns": str(int(self.look(dev, i)["turns"]))} for i in occ],
            "press": "still" if not st.get("on", True) else "slack" if w <= 0.02 else "turning",
            "tray": [{"i": 0, "k": "salt", "label": "Cakes of salt", "n": salt}] if salt >= 1 else [],
            "settled": num(st.get("cover")) >= 1 and now - num((dev.get("proc") or {}).get("cover_t"), now) >= 3.0}

    # --------------------------------------------------- the verbs' effects: do_<verb>(self, H, hive, dev, slot, arg, by, conn)
    # None / True / P.Done(...): done.  A non-empty string: not now, and why (everything put back).  False: nothing happened.
    def do_rest(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get(dev["occ"][slot])
        med = self.med(n, H.s.npcs.index.get(dev["occ"][slot]))
        med["strain"] = max(0.0, num(med.get("strain")) - 0.03)
        # your own log line (the framework logs only its own verbs): given names, numbers, places - nothing else
        H.devices.log(dev, "rest", name=str(H.name_of(dev["occ"][slot]) or "someone").split()[0])

    def do_salve(self, H, hive, dev, slot, arg, by, conn):
        self.do_rest(H, hive, dev, slot, arg, by, conn)

    def do_guide(self, H, hive, dev, slot, arg, by, conn):
        p = self.place(dev, slot)                     # an align lock is no gate: arg is the quality 0..1 of her set
        p["fit"] = max(p["fit"], num(arg))            # (monotone: a poor set never undoes a good one)

    def do_damp(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["damp"] = 1

    def do_fill(self, H, hive, dev, slot, arg, by, conn):
        inv = H.s.player.inv                          # (not needs="food": no control in the browser can choose the food)
        key = next(iter(sorted(P._food_keys(H.s.player))), None)
        if key is None:
            return "You carry no food."
        for nid in dev["occ"]:
            n = H.s.npcs.active.get(nid) if nid else None
            if n is not None:
                n.body.hunger = max(0.0, n.body.hunger - 0.1)
        inv.remove(key, 1)
        H.s.push_inventory(conn)

    def do_still(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev, slot)            # first her end, then the stop
        self.place(dev, slot).update(still=True, soft_t=round(H.now(), 2))

    def do_lift(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot)["band"] = False

    def do_cover(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["cover"] = 1
        dev.setdefault("proc", {})["cover_t"] = round(H.now(), 2)

    def do_slip(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["slipped"] = 1                      # (its effect= empties the spring, through the economy)

    def do_wedge(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev)                  # (its effect= is "jam": the work stops, so first their ends)
        H.devices.log(dev, "wedged", 1)

    def do_turn(self, H, hive, dev, slot, arg, by, conn):
        return P.Done("The tumblers drop: the bench will take nobody for two hours.")

    do_sigil = do_turn                                # a sigil opens the lock; the lock's OWN effect does not run: give it here

    def do_dimband(self, H, hive, dev, slot, arg, by, conn):
        rec = (hive.get("census") or {}).get(arg)     # a row verb: slot None, arg the row's band
        if not isinstance(rec, dict) or rec.get("dim"):
            return "Her band is dark already."
        rec["dim"] = True

    def do_take(self, H, hive, dev, slot, arg, by, conn):
        tray = dev.setdefault("tray", {})             # a tray verb: arg is the row's i
        if num(tray.get("salt")) < 1:
            return "The rack is empty."
        tray["salt"] = num(tray["salt"]) - 1
        return P.Done(items=[{"k": "salt", "n": 1}])  # items are handed over only after the monitor has passed the act

    # ================================================================================================= the table
    controls = P.Controls(
        head=[W.gauge("spring", "The spring", src="st.w", lo=0, hi=1, dec=2, marks=[(0.2, "the press slows", 1)],
                      bands=[(0.0, 0.2, 1)], tip="Every squeeze winds it a little; the press lets it down.")],
        tabs={
            "held": [
                W.section("hand", "Her hand", [
                    W.meter("tired", "How tired it is", src="med.strain", lo=0, hi=1, marks=[(STRAIN_STOP, "the grip lets her be", 2)]),
                    W.bars("grips", "The grip", items=[("ask", "Asks of her", "fn:ask"), ("fit", "Fits her palm", "fn:fit")], scope="slot"),
                    W.bones("bones", "Hand and forearm", ["r_hand", "r_forearm"], src="fn:bones", scope="slot"),
                    W.face("face", "Her face", src="fn:face", scope="slot")]),
                W.wave("squeeze", "Her squeeze", src="fn:wave", shape="breath", scope="slot"),
                W.readout("count", "Her count", rows=[("turns", "Turns given", "fn:turns"), ("left", "Still to give", "fn:left")], scope="slot"),
                W.note("word", "What it asks", src="fn:word", scope="slot"),
                W.dial("grip"), W.lock("pad"), W.seq("out"), W.phrases("speak"), W.phrases("tap")],
            "machine": [
                W.flow("train", "From hand to press", src="fn:train",
                       nodes=[{"id": "grips", "label": "Grips", "x": 0, "y": 0.5, "kind": "bone"}, {"id": "spring", "label": "Spring", "x": 0.4, "y": 0.5, "kind": "gland"},
                              {"id": "press", "label": "Press", "x": 0.8, "y": 0.2, "kind": "bone"}, {"id": "rack", "label": "Rack", "x": 0.8, "y": 0.8, "kind": "bone"}],
                       edges=[{"id": "hand", "a": "grips", "b": "spring", "res": "torque"}, {"id": "drive", "a": "spring", "b": "press", "res": "torque"},
                              {"id": "press", "a": "press", "b": "rack", "res": "heat"}]),
                W.ring("pend", "The pendulum", n=3, src="fn:pend"), W.series("leaves", "Leaves of the spring", n=4, src="fn:leaves"),
                W.spark("wind", "Wind, the last minute", src="st.w", n=60, every=1.0),
                W.curve("down", "If they all stopped", src="fn:down", xhi=12, yhi=1, xunit="h", marks=[(0.2, "the press slows", 1)]),
                W.map("hall", "Along the bench", decks=[1], nodes=[{"id": "n%d" % i, "label": "Seat %d" % (i + 1), "x": i, "y": 0} for i in range(3)] + [{"id": "sp", "label": "Spring", "x": 1, "y": 1}],
                      edges=[{"id": "e%d" % i, "a": "n%d" % i, "b": "sp"} for i in range(3)], src="fn:hall"),
                W.pins("cam", "The press's cam", rows=3, cols=6, src="fn:cam"), W.list("sat", "Who sits here", cols=[("who", "Name"), ("turns", "Turns")], src="fn:sat"),
                W.lamp("press", "The press", {"turning": ("Turning", 0), "slack": ("Slack", 1), "still": ("Still", 2)}, src="fn:press"),
                W.strip("cakes", "On the rack", n=6, src="fn:cakes"), W.tray("take", "The rack", src="fn:tray"),
                W.toggle("damp", "Felt on the tick", on="Hushed", off="Ticking", src="st.damp")],
            "hive": [W.meter("salt_bank", "Salt in the vaults", src="stock.salt", lo=0, hi=40, dec=0)]},
        dials=[Dial("grip", "Ease her grip", unit="x", hive=1.0, lim=0.3, step=0.05, dir=-1, on="slot",
                    tip="How hard the grip asks her to squeeze. A Wright's service puts it back."),
               Dial("pace", "Slow the pendulum", unit="x", hive=1.0, lim=0.5, step=0.05, dir=-1, apply="scale_session"),
               Dial("warm", "Warm the grips", unit="C", hive=34.0, lim=36.0, step=0.5, dir=1)],
        verbs=[
            # care -------------------------------------------------------------------------------------------------------
            Verb("rest", "care", on="slot", label="Rest her hand", cd=60.0, when=lambda c: None if c.v["strain"] > 0.01 else "Her hand is rested."),
            Verb("salve", "care", on="slot", label="Salve her palm", draws={"gel": 0.2}, cap_gh=2, tip="A little of the hive's gel: never offered at its care reserve."),
            Verb("guide", "care", on="slot", label="Set the pad true"),                              # the align lock's input
            Verb("damp", "care", label="Lay felt on the tick", when=lambda c: T.WHY["latched"] if c.v["damp"] else None),
            Verb("fill", "care", label="Fill the trough", when=lambda c: None if P._food_keys(c.player) else "You carry no food."),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name")),
            Verb("tap", "care", on="slot", label="Tap the bench", fx="tap", arg=ArgSpec.keys("hope", "wait")),
            # her way out --------------------------------------------------------------------------------------------------
            Verb("still", "release", on="slot", label="Still her grip", when=lambda c: "Her grip is still." if c.v["still"] else None),
            Verb("lift", "release", on="slot", label="Lift the wrist band", hold=1.0, when=lambda c: None if c.v["band"] else "The band is up."),
            Verb("free", "release", on="slot", label="Let her up", fx="free", when=lambda c: None if not c.v["band"] else "Lift the wrist band first."),
            Verb("sigil", "release", label="Show it a sigil", needs="sigil", hold=1.0, opens="tumblers", effect="lockout:2", tab="tamper"),
            Verb("rise", "release", label="Let all of them up", needs="sigil", hold=3.0, fx="free_all", when=lambda c: None if not c.empty else "Nobody sits here."),
            # sabotage -----------------------------------------------------------------------------------------------------
            Verb("cover", "sabotage", label="Lift the spring's cover", hold=1.0, effect="(step)", when=lambda c: "It is off already." if c.v["cover"] else None),
            Verb("slip", "sabotage", label="Slip the spring", hold=2.0, needs="metal", noise=("scrape", 0.4), effect="line_zero:mainspring@dev:0",
                 alarm=Alarm(now=0.05, found=0.05, why="noise", noise=("clang", 0.8)), when=lambda c: "The spring has slipped." if c.v["slipped"] else None),
            Verb("wedge", "sabotage", label="Wedge the pendulum", needs="metal_or_plate", effect="jam", alarm=Alarm(now=0.10, found=0.05, noise=("crunch", 0.7)),
                 when=lambda c: "It hangs still already." if c.v["halted"] else None),
            Verb("haul", "sabotage", label="Tip the empty bench", trap=True, effect="stop", when=lambda c: "It hangs still already." if c.v["halted"] else None),
            Verb("turn", "sabotage", label="Turn the tumblers", effect="lockout:2"),                 # the four gates' inputs
            Verb("order", "sabotage", label="Press the toggles", effect="stock_spoil:salt:tray"),
            Verb("catch", "sabotage", label="Catch the pendulum", effect="false_sum"),
            Verb("cams", "sabotage", label="Set the cam's pins", effect="stale:ledger"),
            Verb("dimband", "sabotage", on="row", label="Dim her band", alarm=Alarm(found=0.05), when=lambda c: None if c.row is None or not (c.row.get("_rec") or {}).get("dim") else "Dark already."),
            # loot ---------------------------------------------------------------------------------------------------------
            Verb("take", "loot", label="Take a cake of salt"),
            Verb("cell", "loot", label="Take a lumen cell", gives=("lumen_cell", 1)),
            Verb("scoop", "loot", label="Scoop the loose salt", effect="take:salt:1")],
        seqs=[Seq("out", "release", on="slot", label="Let her up", steps=[
                  Step("still", done=lambda v: v["still"]),
                  Step(None, done=lambda v: v["soft"] >= 1.0, run=lambda v: v["still"] and v["soft"] < 1.0, prog=lambda v: v["soft"], label="The grip softens"),
                  Step("lift", done=lambda v: not v["band"], ready=lambda v: v["soft"] >= 1.0, why="Wait for the grip to soften."),
                  Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["band"], why="Lift the wrist band first.")]),
              Seq("unwind", "sabotage", on="device", label="Unwind the bench", steps=[
                  Step("cover", done=lambda v: bool(v["cover"])),
                  Step(None, done=lambda v: v["settled"] or bool(v["slipped"]), run=lambda v: bool(v["cover"]), prog=lambda v: 0.5, label="The leaves settle"),
                  Step("slip", done=lambda v: bool(v["slipped"]), why="Let the leaves settle first.")])],
        locks=[Lock("tumblers", "match", label="The housing's tumblers", verb="turn", sigil="sigil", ok_text="The tumblers drop.", bad_text="They slip back."),
               Lock("toggles", "order", label="The rack's toggles", verb="order", n=3),
               Lock("beat", "timing", label="The pendulum's catch", verb="catch"),
               Lock("cams", "pins", label="The cam's pins", verb="cams"),
               Lock("pad", "align", on="slot", label="The pad under her palm", verb="guide")],
        override="Trip the bench", overload=True, hive_verbs=("restart", "retune", "rekey"),
        find={"modes": ("name", "town", "kin"), "acts": ("dimband",)},
        slotmap={"layout": "row3", "fields": [("turns", "Turns", "", "fn:turns"), ("strain", "Hand", "", "med.strain")], "names": ["left", "middle", "right"]},
        vit=("hr", "pain", "stress", "energy", "con"), states={"resting": ("Resting", 1)},
        cos=[Cos("grain", "color", "Grain of the bone", "#4a5a50"), Cos("lamp", "swatch", "Lamp", "#ffb36b", choices=["#ffb36b", "#8fd0c0"]),
             Cos("sway", "range", "Sway of the lamp's light", 0.4, lo=0, hi=1, step=0.05), Cos("felt", "check", "Felt cover", True),
             Cos("mark", "enum", "Seat marks", "rings", choices=["rings", "waves"]), Cos("tock", "range", "Tick volume (what you hear)", 0.5, lo=0, hi=1, step=0.1)],
        presets={"Hive": {}, "Embers": {"lk_hue": "#ff7a3a", "lamp": "#ffb36b"}, "Tide": {"lk_hue": "#3a8aa0", "mark": "waves"}},
        looks={"lk_hue": "#8fd0c0", "lk_hum": 0.4},
        logs={"rest": "{name} let her hand lie still", "wedged": "The pendulum hangs crooked", "cakes": "{n} cakes to the vaults"},
        exposure=("strain", "energy"), procedure=("st.on",))
