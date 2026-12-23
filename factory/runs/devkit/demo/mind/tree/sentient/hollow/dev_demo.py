"""The Metronome Stall: the handbook's made-up kind `demo` - only what her mind needs of a device module.  Four women press two
plates in turn; the hall's belts run to their beat (dev["st"]["sy"]).  It costs their hands strain, and they can spoil it:
letting the plates wait (falter), or pressing false beats on purpose (skew)."""
from . import devices as D
from . import kindspec as KS
from ..util import clamp

KIND = "demo"
BEATS_H = 600.0             # beats a woman gives a game hour
STRAIN_H = 0.03             # med.strain a game hour
FALTER_K, SKEW_K = 0.5, 0.8                              # what a full flag takes (the row's `reads` says the same numbers)
FALTER_BG, SKEW_BG = 0.15, 0.05                          # the row's `bg`: her share out of the world
CHIME_S = 100.0             # clock seconds between chimes ...
CHATTY_REAL_S = 20.0        # ... and at least this long in real seconds (at 60x the clock runs a minute a second)


@D.register
class Demo(D.Kind):
    kind = KIND
    label, noun = "Metronome Stall", "the metronome stall"
    slots, pose, holds, capacity = 4, "demo", True, True
    touches = (("lHand", "pressure", 0.15), ("rHand", "pressure", 0.15))
    exertion = 0.12
    verbs = {"free": "release"}

    # ------------------------------------------------------------------ the procedure, as far as her mind is concerned
    def st0(self, dev):
        return {"sy": 1.0, "err": 0.0}

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        ah.update(beats=0.0, chime_t=now, chime_r=0.0, cramp=0.0)         # (her own numbers live in the hold record)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        """Once a real second (dtc clock seconds).  Returns the event words her mind gets this second."""
        ev = []
        falter = KS.will(ah, "falter", FALTER_BG)                         # one call site a flag, through kindspec.will
        skew = KS.will(ah, "skew", SKEW_BG)
        h = dtc / KS.GAME_HOUR
        ah["beats"] = round(ah.get("beats", 0.0) + BEATS_H * h * (1.0 - FALTER_K * falter), 3)
        st = dev["st"]
        true = 1.0 - SKEW_K * skew
        st["sy"] = round(st.get("sy", 1.0) + (true - st.get("sy", 1.0)) * min(1.0, 0.25 * dtc), 4)
        err0 = st.get("err", 0.0)
        st["err"] = round(clamp(err0 + (0.02 * skew - 0.005) * dtc), 4)
        med = n.d.setdefault("med", {})
        med["strain"] = round(clamp(med.get("strain", 0.0) + STRAIN_H * h * (1.0 - FALTER_K * falter)), 5)
        # event words: from a crossing or a clock, never every tick, with a floor in real seconds
        ah["chime_r"] = ah.get("chime_r", 0.0) + 1.0
        if now - ah.get("chime_t", now) >= CHIME_S and ah["chime_r"] >= CHATTY_REAL_S:
            ah["chime_t"], ah["chime_r"] = now, 0.0
            ev.append("chime")
            if falter < 0.05 and skew < 0.05 and self._beside(H, dev, slot):
                ev.append("step")
        c0, ah["cramp"] = ah.get("cramp", 0.0), round(ah.get("cramp", 0.0) + med["strain"] * dtc / 60.0, 4)
        if int(ah["cramp"]) > int(c0):
            ev.append("cramp")
        if err0 < 0.5 <= st["err"]:
            ev.append("catch")
        if falter > 0.4 and int(ah["beats"]) % 50 == 0 and ah.get("lull") != int(ah["beats"]):
            ah["lull"] = int(ah["beats"])
            ev.append("lull")
        return ev

    def _beside(self, H, dev, slot):
        occ = dev.get("occ") or []
        return [i for i in (slot - 1, slot + 1) if 0 <= i < len(occ) and occ[i]]

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        """Out of the world there is no mind: the flags read as their constants (ah None), in closed form."""
        falter = KS.will(None, "falter", FALTER_BG)
        med = sm.setdefault("med", {})
        med["strain"] = round(clamp(med.get("strain", 0.0) + STRAIN_H * dtc / KS.GAME_HOUR * (1.0 - FALTER_K * falter)), 5)

    # ------------------------------------------------------------------ the three hooks of her mind
    def scores(self, c, d, cm, now):
        """{mode: score} for the modes the drives alone would not order well; the rest keep the generic score.  About 0..1.2;
        <= -1 rules a mode out.  c: captive_mind._context, d: _drives, cm: her own passing state.  Reads only, never writes."""
        worn = c["strain"]
        beside = [f for f in c["fel"] if f[1] < 2.5]
        return {"press": 0.35 + 0.3 * c["disciplined"] + 0.2 * worn - 0.2 * c["Ag"],
                "falter": 0.8 * d["resist"] + 0.3 * worn,
                "skew": 0.6 * d["resist"] + 0.4 * c["will"] + 0.3 * c["intellectual"] - 0.5 * c["F"],
                "whisper": (0.3 + 0.35 * c["outgoing"] + 0.2 * c["kind"] + 0.3 * c["ties"][1]) if beside else -1.0}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """Each real second, before the events: what the procedure does to her feelings.  approach() raises one toward a level and
        never past it; the string is WHY - the persona and the R card quote it, so it is in her voice."""
        w = n.d.get("hollow_where")
        if c["strain"] > 0.2:
            n.mind.approach("discomfort", 0.2 + 0.4 * c["strain"], 0.04, None, "my hands ache and there is no putting them down", w, now)
        if c["held_d"] > 600.0:
            n.mind.approach("boredom", 0.35, 0.01, None, "the same two beats, over and over", w, now)
        if rt.get("cm") == "skew":
            cm["hope"] = clamp((cm.get("hope") or 0.0) + 0.002 * dt)      # (an event row moves the emotion only: this is her hope)

    def body_text(self, n, now):
        """One or two sentences for the persona: what it is doing to her body NOW, in the second person."""
        s = (n.d.get("med") or {}).get("strain", 0.0)
        if s > 0.5:
            return "Your fingers lock and cramp; you press with the heels of your hands now."
        return "Your hands ache to the wrists." if s > 0.2 else "Your hands have learned the beat and go on without you."
