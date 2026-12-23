"""The Metronome Stall: the handbook's made-up kind `demo` - only what her mind needs of a device module.  Four women press two
plates in turn; the hall's belts run to their beat (dev["st"]["sy"]).  It costs their hands strain, and they can spoil it:
letting the plates wait (falter), or pressing false beats on purpose (skew)."""
from ..core.rng import clamp
from . import kindspec as KS
from .dev_basic import from_spec
from .devices import Kind, register

BEATS_H = 600.0                         # beats a woman gives a game hour
STRAIN_H = 0.03                         # med.strain a game hour
FALTER_K, SKEW_K = 0.5, 0.8             # what a full flag takes (the row's `reads` names the same numbers)
FALTER_BG, SKEW_BG = 0.15, 0.05         # her share out of the world (the row's `bg`)
CHIME_S = 100.0                         # clock seconds between two chimes ...
CHIME_RT = 20.0                         # ... and real seconds: the clock may run 60 times as fast


def _ready(H, n, key, gap):
    """At least `gap` real seconds since her last `key` (the server ticks 20 times a second; kept on the hold's runtime dict,
    never saved)."""
    rt = getattr(n, "ahold_rt", None)
    if not isinstance(rt, dict):
        return True
    t = H.s.tick_n * 0.05
    if rt.get(key) is not None and 0.0 <= t - rt[key] < gap:
        return False
    rt[key] = t
    return True


@register
@from_spec                                                        # (label, noun, slots, pose, touches ...: from the row, never twice)
class Demo(Kind):
    kind = "demo"

    def st0(self, dev):
        return {"sy": 1.0, "err": 0.0}

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        ah.update(beats=0.0, chime_t=round(now, 1), ache=0.0)     # (her own numbers live in the hold record: saved with her)

    # ------------------------------------------------------------------ the procedure: reads her will, returns event words
    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        """About once a real second, dtc clock seconds.  What it returns reaches her mind in the same second."""
        falter = KS.will(ah, "falter", FALTER_BG)                 # one call site a flag, always through kindspec.will
        skew = KS.will(ah, "skew", SKEW_BG)
        h = dtc / KS.GAME_HOUR
        ah["beats"] = round(ah.get("beats", 0.0) + BEATS_H * h * (1.0 - FALTER_K * falter), 3)
        med = n.d.setdefault("med", {})
        med["strain"] = round(clamp(med.get("strain", 0.0) + STRAIN_H * h * (1.0 - FALTER_K * falter)), 5)
        st = dev["st"]
        st["sy"] = round(st.get("sy", 1.0) + (1.0 - SKEW_K * skew - st.get("sy", 1.0)) * min(1.0, 0.25 * dtc), 4)
        err = st.get("err", 0.0)
        st["err"] = round(clamp(err + (0.02 * skew - 0.005) * dtc), 4)
        # a word comes from a crossing or a clock - never on every tick, and never faster than her mind can take it in
        ev = []
        if now - ah.get("chime_t", now) >= CHIME_S and _ready(H, n, "chime_r", CHIME_RT):
            ah["chime_t"] = round(now, 1)
            ev.append("chime")
            if self._in_step(dev, slot, H):
                ev.append("step")
        if err < 0.5 <= st["err"] and _ready(H, n, "catch_r", 30.0):
            self._all(H, dev, "catch")                            # (the DEVICE's number: it crosses in whichever woman's second it is)
        a0 = ah.get("ache", 0.0)
        ah["ache"] = round(a0 + med["strain"] * h, 5)
        if int(ah["ache"] * 4.0) > int(a0 * 4.0) and _ready(H, n, "cramp_r", 25.0):
            ev.append("cramp")
        if falter > 0.5 and _ready(H, n, "lull_r", 40.0):
            ev.append("lull")
        return ev

    def _all(self, H, dev, word):
        """A word for every seat, her own too: her mind reads rt["ev"] right after this tick, the others' in their next second."""
        for nid in dev.get("occ") or ():
            rt = getattr(H.s.npcs.active.get(nid) if nid else None, "ahold_rt", None)
            if isinstance(rt, dict):
                rt.setdefault("ev", []).append(word)

    def _in_step(self, dev, slot, H):
        """Is the woman on the next seat giving the true beat too (neither of them spoils it)?"""
        occ = dev.get("occ") or []
        for i in (slot - 1, slot + 1):
            o = H.s.npcs.active.get(occ[i]) if 0 <= i < len(occ) and occ[i] else None
            if o is not None and (o.d.get("ahold") or {}).get("m") in ("press", "endure"):
                return True
        return False

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        """Out of the world no mind runs: each flag is its constant (ah None), and the step is in closed form."""
        falter = KS.will(None, "falter", FALTER_BG)
        med = sm.setdefault("med", {})
        med["strain"] = round(clamp(med.get("strain", 0.0) + STRAIN_H * dtc / KS.GAME_HOUR * (1.0 - FALTER_K * falter)), 5)

    # ------------------------------------------------------------------ the hooks of her mind
    def scores(self, c, d, cm, now):
        """{mode: score} for the modes the drives alone would not order well; the rest keep their generic score.  About 0..1.2;
        -1 rules a mode out.  c: captive_mind._context, d: ._drives, cm: her passing state.  It reads and never writes."""
        worn = c["strain"]
        beside = [f for f in c["fel"] if f[1] <= 1.6]             # (fellow captives near: (id, metres, kin or loved, of her town))
        return {"press": 0.35 + 0.3 * c["disciplined"] + 0.2 * worn - 0.2 * c["Ag"],
                "falter": 0.8 * d["resist"] + 0.3 * worn,
                "skew": 0.6 * d["resist"] + 0.4 * c["will"] + 0.3 * c["intellectual"] - 0.5 * c["F"],
                "whisper": 0.3 + 0.35 * c["outgoing"] + 0.2 * c["kind"] + 0.3 * c["ties"][1] if beside else -1.0}

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """Each real second, before the events: what the procedure does to her feelings.  approach() moves one toward a level, by
        at most rate x the step; the string says WHY, in her voice: the persona and the panel quote it."""
        w = n.d.get("hollow_where")
        if c["strain"] > 0.2:
            n.mind.approach("discomfort", 0.2 + 0.4 * c["strain"], 0.04, None, "my hands ache and there is no putting them down", w, now)
        if c["held_d"] > 12.0 * KS.GAME_HOUR:
            n.mind.approach("boredom", 0.35, 0.01, None, "the same two beats, over and over", w, now)
        if rt.get("cm") == "skew":
            cm["hope"] = clamp((cm.get("hope") or 0.0) + 0.002 * dt)      # (HER hope; an event row's ("hope", x) moves the emotion alone)

    def body_text(self, n, now):
        """One or two sentences for the persona, in the second person: what it is doing to her body NOW."""
        s = (n.d.get("med") or {}).get("strain", 0.0)
        if s > 0.5:
            return "Your fingers lock and cramp; you press with the heels of your hands now."
        return "Your hands ache to the wrists." if s > 0.2 else "Your hands have learned the beat and go on without you."
