"""The Transport Rack's stasis berth (docs/hollow.md "berth"): a coffin pod of ribbed resin under a fogged green glass
lid, stacked three high in a bone lattice.  A ribbed mask breathes for her.  The hive's store: nothing in it ages, heals
or wears.

* Stasis is the framework's (devices.Devices._body: Kind.stasis, as the Display Stand's field).  Her body is frozen
  while the hive has power above 0.05: no meter moves, wounds are held.  Nothing here ticks the body.  Out of the world
  the blood clock stands still too (dev_cradle: med.bl_t moves on with the clock), and no other med field moves.
* Her mind, in the amber mist.  Consciousness drifts to 0.55, drowsy but awake.  From above it sinks 0.01 a clock
  second, about 45 s from wide awake.  From below (she came in out cold) it rises 0.004 a clock second, unless the pain
  of a wound (body pain >= 0.5) holds her down.  Only a blow puts her out.
* Power.  Below 0.15 hive power the mist thins: st.on goes False and the fog fades with the power.  The tick returns
  "wake" once, and her consciousness climbs 0.03 a clock second toward 0.95: she wakes inside the pod.  The mist
  thickens again from 0.2.  At 0.05 the framework's power_fail lets her go (needs_power True), and her body runs as
  anyone's.
* The panel (Berth.controls, CONTROLS 4.4.1; a care kind: nothing here takes from her, nothing can be overloaded).  "Wake
  her gently" thins the mist of her pod alone: she comes up to wide awake over 20 clock seconds and can step out on her
  own feet; left in it, the mist rises again a game hour later.  The pod opens at any time (she wakes in it, drowsy).
  "Drain the pod's charge" (empty only): no mist can rise in it - the pod is off, and the hive parks nobody there - until a
  Wright recharges it (restart(): the row's chore; unseen, three game hours later).
* The tile.  st {"fog": the lid's fog (cfg "fog", 0.6 by default; thinned with the mist), "on": the stasis field};
  snap {"fog"}.
"""
from ..core.errors import report
from ..core.rng import clamp
from ..life.memory import GAME_HOUR
from . import HOLLOW_GREEN
from . import economy as ECO
from . import panel as P
from . import panel_text as T
from .devices import register, hive_hand
from . import dev_basic
from .panel import Wd as W
from .dev_cradle import (f_, med_of, sm_med, mirror, settle, fresher, since, stamp, shown, tell, dev_on, power_of,
                         wright_round)

DROWSY = 0.55              # consciousness in the amber mist
SINK = 0.01                # a clock second, from above
RISE = 0.004               # a clock second, from below ...
HURT = 0.5                 # ... unless pain this strong holds her down
AWAKE = 0.95               # the mist thinned: she wakes inside the pod ...
WAKE_RISE = 0.03           # ... this fast (a clock second)
THIN = 0.15                # hive power below this thins the mist
THICK = 0.2                # and from this it thickens again
FOG = 0.6                  # the lid's fog (cfg "fog")
WAKE_S = 20.0              # clock seconds: "Wake her gently" thins the mist, and brings her up to AWAKE, over this ...
WAKE_HOLD = GAME_HOUR      # ... and it rises again if she is still in the pod this long after
AWARE = 0.85               # consciousness: awake enough to step out


@register
class Berth(dev_basic.Berth):
    med_drift = True           # (nothing moves in stasis: nobody else should drift her med either)
    needs_power = True

    # -- the panel (CONTROLS 4.4.1) -----------------------------------------------------------------------------------
    controls = P.Controls(
        head=[W.readout("stasis", "Stasis", rows=[("since", "Held still", "fn:since"), ("mist", "Mist", "fn:mist_w")])],
        tabs={
            "held": [W.section("her", "Behind the lid", [
                        W.note("frozen", "Held still", src="fn:frozen"),
                        W.meter("mistm", "The mist round her", src="fn:mist", lo=0, hi=1, dec=2,
                                marks=[(0.5, "thin enough to wake", 0)]),
                        W.meter("fog", "Lid fog", src="st.fog", lo=0, hi=1, dec=2)]),
                     W.wave("mask", "The mask, breathing for her", src="fn:mask", shape="breath"),
                     W.button("free", tip="Now, as she is: she comes round inside it, drowsy, with the lid already open.")],
            "machine": [W.lamp("field", "Mist", {"on": ("thick", 0), "thin": ("thinning", 1), "off": ("none", 2),
                                                 "drained": ("no charge", 2)}, src="fn:field"),
                        W.meter("charge", "The pod's charge", src="fn:charge", lo=0, hi=1, dec=2),
                        W.readout("cell", "This pod", rows=[("draw", "It draws", "fn:draw"), ("air", "Its air", "fn:air")])],
            "hive": [W.readout("store", "The hive's racks", rows=[("kept", "Women held still", "fn:kept"),
                                                                   ("free", "Pods standing empty", "fn:empty_pods")])]},
        verbs=[
            P.Verb("wake", "release", on="slot", label="Wake her gently",
                   when=lambda c: None if c.v["still"] else "She is waking." if c.v["waking"] else "She is awake.",
                   tip="The mist thins over twenty breaths. She comes up to you slowly, and can walk out."),
            P.Verb("free", "release", on="slot", label="Open the pod", fx="free"),
            P.Verb("drain", "sabotage", label="Drain the pod's charge", needs="empty", effect="stop",
                   alarm=P.Alarm(found=0.03, why="noise"),
                   when=lambda c: None if not c.v["drained"] else "It has no charge left.",
                   tip="No mist can rise in it until a Wright recharges it: the hive cannot put anyone here.")],
        seqs=[P.Seq("out", "release", on="slot", label="Let her out", steps=[
            P.Step("wake", done=lambda v: bool(v["awake"]), run=lambda v: bool(v["waking"]),
                   prog=lambda v: clamp(1.0 - (v["mist"] or 0.0))),
            P.Step("free", done=lambda v: v["occ"] is None, ready=lambda v: bool(v["awake"]), why="Wake her first.")])],
        cos=[P.Cos("fog", "range", "Lid fog", FOG, lo=0.0, hi=1.0, step=0.05),
             P.Cos("glow", "color", "Underside glow", HOLLOW_GREEN)],
        presets={"Hive": {"fog": FOG, "glow": HOLLOW_GREEN}, "Clear lid": {"fog": 0.1, "glow": HOLLOW_GREEN},
                 "Frost": {"fog": 0.9, "glow": "#b0e0ff"}},
        logs={"wake": "{name} came up out of the still", "mist": "The mist closed over {name} again",
              "drained": "A pod gave up its charge", "again": "A pod was charged again"},
        states={"waking": ("letting her up", 1), "drained": ("no charge", 2)},
        hive_verbs=("restart",))

    def lamp(self, H, hive, dev):
        if dev.get("broken") or dev.get("fault"):
            return None
        return "drained" if self.drained(dev) else "waking" if self.woken(dev) is not None else None

    def st0(self, dev):
        return {"fog": self.fog(dev), "on": True}

    def fog(self, dev):
        return round(clamp(f_(((dev or {}).get("cfg") or {}).get("fog", FOG), FOG)), 3)

    def drained(self, dev):
        return bool((dev.get("proc") or {}).get("drained"))

    def woken(self, dev):
        """When the woman in it now was woken (the panel's "Wake her gently"), or None."""
        w = (dev.get("proc") or {}).get("wake")
        return f_(w.get("t"), None) if isinstance(w, dict) and w.get("nid") and w["nid"] in (dev.get("occ") or ()) else None

    def mist(self, hive, dev, now):
        """How thick the mist stands in the pod, 0..1: none without charge or power, thinning as she is woken."""
        if not dev_on(dev) or self.drained(dev):
            return 0.0
        pw = power_of(hive)
        m = clamp((pw - 0.05) / (THIN - 0.05)) if pw < THIN else 1.0
        t = self.woken(dev)
        return m if t is None else min(m, clamp(1.0 - (f_(now) - t) / WAKE_S))

    def field(self, hive, dev, now):
        """Is the stasis field's mist thick (with a little hysteresis: off below THIN, on again from THICK; off while she
        is woken, until WAKE_HOLD later)?  Sets st."""
        st = dev.setdefault("st", {})
        pw = power_of(hive)
        t = self.woken(dev)
        if t is not None and f_(now) - t >= WAKE_HOLD:
            dev["proc"].pop("wake", None)
            t = None
        on = bool(st.get("on", True))
        if not dev_on(dev) or self.drained(dev) or pw < THIN or t is not None:
            on = False
        elif pw >= THICK:
            on = True
        st["on"] = on
        st["fog"] = self.fog(dev) if on else round(self.fog(dev) * self.mist(hive, dev, now), 3)
        return on

    def vals(self, H, hive, dev, slot, n, sm):
        now = H.now()
        m = self.mist(hive, dev, now)
        on = bool((dev.get("st") or {}).get("on", True))
        rack = [d for d in (hive.get("devices") or {}).values() if isinstance(d, dict) and d.get("kind") == self.kind]
        kept = sum(1 for d in rack if any(d.get("occ") or ()))
        out = {"mist": round(m, 2), "drained": self.drained(dev), "charge": 0.0 if self.drained(dev) else 1.0,
               "field": "drained" if self.drained(dev) else "on" if on else "thin" if m > 0 else "off",
               "mist_w": "thick" if on else "thinning" if m > 0 else "none", "kept": kept, "empty_pods": len(rack) - kept,
               "draw": "1/%d of the hive's power" % round(1.0 / self.draw) if dev_on(dev) and power_of(hive) > 0.05 else "nothing",
               "air": "the hive's, through the mask" if on else "her own", "still": False, "awake": False, "waking": False,
               "since": None, "frozen": None, "mask": {"hz": 0.0, "amp": 0.0, "ph0": 0.0}}
        if n is None and not sm:
            return out
        t = self.woken(dev)
        c = n.body.consciousness if n is not None else DROWSY if t is None else DROWSY + (AWAKE - DROWSY) * clamp((now - t) / WAKE_S)
        out["still"] = on
        out["awake"] = not on and c >= AWARE
        out["waking"] = not on and t is not None and c < AWARE
        t0 = f_((n.d.get("ahold") or {}).get("t"), now) if n is not None else self._in_since(dev, slot, now)
        out["since"] = T.held_words(max(0.0, now - t0))
        out["frozen"] = ("Nothing in her has moved for %s: no hunger, no healing." % out["since"] if on
                         else "The mist is letting go of her. Her body still keeps the hour she was laid in here.")
        out["mask"] = {"hz": 0.1 if on else 0.25, "amp": 0.45 if on else 0.8, "ph0": 0.0}
        return out

    def _in_since(self, dev, slot, now):
        ht = dev.get("held_t") or []
        e = ht[slot] if isinstance(slot, int) and 0 <= slot < len(ht) else None
        return f_(e[1], now) if isinstance(e, list) and len(e) == 2 and e[0] in (dev.get("occ") or ()) else now

    def do_wake(self, H, hive, dev, slot, arg, by, conn):
        now = H.now()
        dev.setdefault("proc", {})["wake"] = {"nid": dev["occ"][slot], "t": round(now, 1)}
        self.field(hive, dev, now)
        P.logged(H, dev, "wake", 0, name=P.first_name(H.s.npcs.active.get(dev["occ"][slot])
                                                      or H.s.npcs.index.get(dev["occ"][slot])))
        return None

    def do_drain(self, H, hive, dev, slot, arg, by, conn):
        now = H.now()
        dev["on"] = False                                    # (no charge: a pod the hive can put nobody in)
        dev.setdefault("proc", {}).update({"drained": True, "halt_t": round(now, 1)})
        self.field(hive, dev, now)
        P.logged(H, dev, "drained", 1)
        return None

    def restart(self, H, hive, dev, by=None, push=True):
        """A Wright of the hive charges a drained pod again; never the player (devices.hive_hand).  True if it was."""
        try:
            if (dev or {}).get("kind") != "berth" or not hive_hand(H, hive, by) or dev.get("broken"):
                return False
            p = dev.setdefault("proc", {})
            if not (p.get("drained") or p.get("stopped")):
                return False
            for x in ("drained", "halt_t"):
                p.pop(x, None)
            ECO.resume(dev, by, hive)
            self.field(hive, dev, H.now())
            P.logged(H, dev, "again", 1)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            report("a Hollow device: charging a pod", who=(dev or {}).get("id"))
            return False

    # -- an occupant in the world -------------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        since(dev, slot, n.id, f_(ah.get("t", now), now))
        self.field(hive, dev, now)
        mirror(n, med_of(n), now)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if not n.alive or not n.d.get("ahold"):
            return []
        med = med_of(n)
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now), regen=False)
        evs = []
        dtc = max(0.0, f_(dtc))
        b = n.body
        if self.field(hive, dev, now):
            if ah.pop("woke", None):
                P.logged(H, dev, "mist", 0, name=P.first_name(n))
            target, up = DROWSY, RISE
        else:
            if not ah.get("woke"):
                ah["woke"] = True
                evs.append("wake")                   # the mist thins: she wakes in the pod, the lid an inch from her face
            target, up = AWAKE, WAKE_RISE if self.woken(dev) is None else (AWAKE - DROWSY) / WAKE_S
        c = b.consciousness
        if c > target:
            c = max(target, c - SINK * dtc)
        elif c < target and b.pain < HURT:
            c = min(target, c + up * dtc)
        b.consciousness = c
        b.unconscious = c < 0.25
        mirror(n, med, now)                          # (the body is frozen: this only moves the blood clock's time on)
        tell(H, dev, {"on": 0, "fog": 0.05})
        return evs

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        settle(H, n, now, dtc, regen=False)          # (no making of blood in stasis; a draw from before still counts)
        if self.field(hive, dev, now):
            n.body.consciousness = DROWSY
            n.body.unconscious = False

    # -- an occupant out of the world ---------------------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med = sm_med(sm)
        since(dev, slot, nid, now)
        if "bl" in med:
            med["bl_t"] = round(f_(now), 1)          # time stands still for her blood
        stamp(med, now)

    # -- the rack itself ----------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        if self.drained(dev) and wright_round(H, hive, dev, now):
            self.restart(H, hive, dev, "hive", push=False)
        self.field(hive, dev, now)
        return shown(dev, {"on": 0, "fog": 0.05})

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        (dev.get("proc") or {}).pop("wake", None)
        ht = dev.get("held_t")
        if isinstance(ht, list) and 0 <= slot < len(ht):
            ht[slot] = None

    def snap(self, H, dev, slot, n, ah):
        return {"fog": round(clamp(f_((dev.get("st") or {}).get("fog"), FOG)), 2)}
