"""The Transport Rack's stasis berth (docs/hollow.md "berth"): a coffin pod of ribbed resin under a fogged green glass
lid, stacked three high in a bone lattice.  A ribbed mask breathes for her.  The hive's store: nothing in it ages, heals
or wears.

* Stasis is the framework's (devices.Devices._body: Kind.stasis, as the Display Stand's field).  Her body is frozen
  while the hive has power above 0.05: no meter moves, wounds are held, a pregnancy waits.  Nothing here ticks the
  body.  Out of the world the blood clock stands still too (dev_cradle: med.bl_t moves on with the clock), and no other
  med field moves.
* Her mind, in the amber mist.  Consciousness drifts to 0.55, drowsy but awake.  From above it sinks 0.01 a clock
  second, about 45 s from wide awake.  From below (she came in out cold) it rises 0.004 a clock second, unless the pain
  of a wound (body pain >= 0.5) holds her down.  Only a blow puts her out.
* Power.  Below 0.15 hive power the mist thins: st.on goes False and the fog fades with the power.  The tick returns
  "wake" once, and her consciousness climbs 0.03 a clock second toward 0.95: she wakes inside the pod.  The mist
  thickens again from 0.2.  At 0.05 the framework's power_fail lets her go (needs_power True), and her body runs as
  anyone's.
* The tile.  st {"fog": the lid's fog (cfg "fog", 0.6 by default; thinned with the power), "on": the stasis field}.
  fields: fog (range 0..1) and glow (color, #5dff8a).  vitals {"stasis", "since": game hours in the pod}.
  snap {"fog"}.  The free action is "Open the pod" (3 s).
"""
from ..core.rng import clamp
from ..life.memory import GAME_HOUR
from . import HOLLOW_GREEN
from .devices import register
from . import dev_basic
from .dev_cradle import f_, med_of, sm_med, mirror, settle, fresher, since, stamp, shown, tell, dev_on, power_of

DROWSY = 0.55              # consciousness in the amber mist
SINK = 0.01                # a clock second, from above
RISE = 0.004               # a clock second, from below ...
HURT = 0.5                 # ... unless pain this strong holds her down
AWAKE = 0.95               # the mist thinned: she wakes inside the pod ...
WAKE_RISE = 0.03           # ... this fast (a clock second)
THIN = 0.15                # hive power below this thins the mist
THICK = 0.2                # and from this it thickens again
FOG = 0.6                  # the lid's fog (cfg "fog")


@register
class Berth(dev_basic.Berth):
    med_drift = True           # (nothing moves in stasis: nobody else should drift her med either)
    needs_power = True

    def st0(self, dev):
        return {"fog": self.fog(dev), "on": True}

    def fog(self, dev):
        return round(clamp(f_(((dev or {}).get("cfg") or {}).get("fog", FOG), FOG)), 3)

    def field(self, hive, dev):
        """Is the stasis field's mist thick (with a little hysteresis: off below THIN, on again from THICK)?  Sets st."""
        st = dev.setdefault("st", {})
        pw = power_of(hive)
        on = bool(st.get("on", True))
        if not dev_on(dev) or pw < THIN:
            on = False
        elif pw >= THICK:
            on = True
        st["on"] = on
        st["fog"] = self.fog(dev) if on else round(self.fog(dev) * clamp((pw - 0.05) / (THIN - 0.05)), 3)
        return on

    # -- an occupant in the world -------------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        since(dev, slot, n.id, f_(ah.get("t", now), now))
        self.field(hive, dev)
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
        if self.field(hive, dev):
            ah.pop("woke", None)
            target, up = DROWSY, RISE
        else:
            if not ah.get("woke"):
                ah["woke"] = True
                evs.append("wake")                   # the mist thins: she wakes in the pod, the lid an inch from her face
            target, up = AWAKE, WAKE_RISE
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
        if self.field(hive, dev):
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
        self.field(hive, dev)
        return shown(dev, {"on": 0, "fog": 0.05})

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        ht = dev.get("held_t")
        if isinstance(ht, list) and 0 <= slot < len(ht):
            ht[slot] = None

    # -- the panel ----------------------------------------------------------------------------------------------------
    def fields(self, H, hive, dev):
        cfg = (dev or {}).get("cfg") or {}
        return [{"k": "fog", "type": "range", "label": "Lid fog", "value": self.fog(dev), "min": 0.0, "max": 1.0, "step": 0.05},
                {"k": "glow", "type": "color", "label": "Underside glow", "value": cfg.get("glow", HOLLOW_GREEN)}]

    def vitals(self, H, dev, slot, n, sm):
        now = H.now()
        if n is not None:
            t0 = f_((n.d.get("ahold") or {}).get("t"), now)
        else:
            occ = dev.get("occ") or ()
            nid = occ[slot] if 0 <= slot < len(occ) else None
            ht = dev.get("held_t") or []
            e = ht[slot] if 0 <= slot < len(ht) else None
            t0 = f_(e[1], now) if isinstance(e, list) and len(e) == 2 and e[0] == nid else now
        return {"stasis": bool((dev.get("st") or {}).get("on", True)), "since": round(max(0.0, now - t0) / GAME_HOUR, 1)}

    def snap(self, H, dev, slot, n, ah):
        return {"fog": round(clamp(f_((dev.get("st") or {}).get("fog"), FOG)), 2)}
