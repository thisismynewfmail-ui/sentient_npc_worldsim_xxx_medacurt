"""The Choir Organ's alcoves (docs/hollow.md "organ"; design 7.10): a woman stands with her back fused to a ribbed plate
at the organ's foot, a resonator sac at her throat drawing a hum out of her; the pipes sound a low, wrong chord built
from every voice in it, and the chord carries the Cantor's will (the hive's reach - computed by the manager from the
filled alcoves, not here).

Her body: the voice wears out (med.hoarse, an aching throat), thirst, breathless moments.  Her mind may fight the chord
(ah["break"], set by captive_mind): the chord breaks - st.brk rises, a dissonance every hall hears, the hive's alarm.
Freeing an alcove takes a voice out of the chord and the Cantor screeches (alien_mind.on_alarm "chord").

st (the same on every alcove: the chord is one) {"hum": voices / alcove slots 0..1 (eased), "n": voices, "brk": 0..1}
(pushed to the browsers when they move by a twentieth).
The chord itself sounds near the player from the lead alcove (the lowest id): a noise people hear and an effect.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp
from ..life.memory import GAME_HOUR
from .devices import register
from .dev_basic import Organ as _Organ

HOARSE_H = 0.06        # med.hoarse per game hour of humming
THIRST_H = 0.04        # thirst per game hour (the alcove feeds her: the framework keeps it under its cap)
BREATH_GAP = 15.0      # clock seconds at least between two breathless moments
BREAK_GAP = 10.0       # clock seconds at least between two breaks of one voice
BREAK_ALARM = 0.05
HUM_TAU = 6.0          # clock seconds: how fast the chord swells and fades
BRK_FADE = 30.0        # clock seconds for a broken chord to heal
CHORD_EVERY = 20.0     # clock seconds between two soundings of the chord near the player
CHORD_R = 120.0        # ... when the player is this near the hive
BREAK_RT, BREATH_RT, CHORD_RT = 5.0, 8.0, 10.0     # real-second floors for the same (whatever the clock's speed)
_chord_rt = {}         # lead alcove id -> real time of the last chord (not saved)


def _organs(H, hive):
    return [d for d in (hive.get("devices") or {}).values() if d.get("kind") == "organ" and not d.get("broken")]


def chord(H, hive):
    """(voices, alcove slots, the alcoves) of the hive's organ."""
    devs = _organs(H, hive)
    voices = sum(1 for d in devs for o in d.get("occ") or () if o)
    slots = sum(int(d.get("slots", 1) or 1) for d in devs)
    return voices, slots, devs


def _organ_pos(devs):
    """Where the chord sounds from: amid the alcoves, up among the pipes."""
    if not devs:
        return None
    k = float(len(devs))
    return [round(sum(d["a"][0] for d in devs) / k + 0.5, 2), round(sum(d["a"][1] for d in devs) / k + 4.0, 2),
            round(sum(d["a"][2] for d in devs) / k + 0.5, 2)]


def _ready(H, n, key, gap):
    """At least `gap` real seconds since her last `key` (a floor a fast clock cannot shorten; kept on the hold's runtime
    dict, never saved)."""
    rt = getattr(n, "ahold_rt", None)
    if not isinstance(rt, dict):
        return True
    t = H.s.tick_n * 0.05
    last = rt.get(key)
    if last is not None and 0.0 <= t - last < gap:
        return False
    rt[key] = t
    return True


def _q(v, step=0.05):
    return round(round(float(v) / step) * step, 2)


@register
class Organ(_Organ):

    def st0(self, dev):
        return {"hum": 0.0, "n": 0, "brk": 0.0}

    # -- a voice in the world -----------------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        ah.pop("break", None)
        n.d.setdefault("med", {}).setdefault("hoarse", 0.0)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        b = n.body
        h = max(0.0, float(dtc)) / GAME_HOUR
        med = n.d.setdefault("med", {})
        evs = []
        if b.unconscious:
            return evs
        hoarse = clamp(float(med.get("hoarse", 0.0)) + HOARSE_H * h)
        med["hoarse"] = round(hoarse, 4)
        b.thirst = min(1.0, b.thirst + THIRST_H * h)
        p = b.parts.get("neck")
        target = 0.06 + 0.35 * hoarse
        if p is not None and p["pain"] < target:
            p["pain"] = target
        if ah.get("break") and now - float(ah.get("brk_t", -1e9)) >= BREAK_GAP and _ready(H, n, "organ_break", BREAK_RT):
            ah["brk_t"] = round(now, 1)
            ah.pop("break", None)
            self._break(H, hive, dev, n)
            evs.append("break")
        else:
            evs.append("hum")
            chance = min(1.0, (0.02 + 0.08 * hoarse) * max(1.0, dtc))
            if now - float(ah.get("br_t", -1e9)) >= BREATH_GAP and random.random() < chance and _ready(H, n, "organ_breath", BREATH_RT):
                ah["br_t"] = round(now, 1)
                evs.append("breathless")
        return evs

    def _break(self, H, hive, dev, n):
        """She fights the chord: a dissonance through the whole hive, and the hive is uneasy."""
        st = dev.setdefault("st", {})
        st["brk"] = round(min(1.0, float(st.get("brk", 0.0) or 0.0) + 0.6), 4)
        hive["alarm"] = round(clamp(float(hive.get("alarm", 0.0) or 0.0) + BREAK_ALARM), 4)
        voices, slots, devs = chord(H, hive)
        pos = _organ_pos(devs) or [dev["a"][0] + 0.5, dev["a"][1] + 2.0, dev["a"][2] + 0.5]
        H.s.app.broadcast({"t": "fx", "kind": "hollow_chord", "pos": pos, "n": voices, "broken": True})
        try:
            H.s.npcs.hear_noise(pos, 1.0, "chorus", n.id)
        except Exception:
            errors.report("the Choir Organ: a broken chord heard", who=dev.get("id"))
        H.devices.touch(dev, now=True)

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        sm = H.s.npcs.index.get(n.id) or {}
        if isinstance(sm.get("med"), dict) and sm["med"]:
            n.d.setdefault("med", {}).update(sm["med"])

    # -- a voice out of the world -------------------------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med = sm.setdefault("med", {})
        med["hoarse"] = round(clamp(float(med.get("hoarse", 0.0)) + HOARSE_H * max(0.0, float(dtc)) / GAME_HOUR), 4)

    # -- the chord ----------------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        dtc = max(0.0, float(dtc))
        voices, slots, devs = chord(H, hive)
        want = voices / float(slots) if slots else 0.0
        hum0 = float(st.get("hum", 0.0) or 0.0)
        hum = hum0 + (want - hum0) * min(1.0, dtc / HUM_TAU)
        if abs(hum - want) < 0.005:
            hum = want
        brk0 = float(st.get("brk", 0.0) or 0.0)
        brk = max(0.0, brk0 - dtc / BRK_FADE)
        # (kept fine, so the easing never sticks; the browsers hear of it when the shown value moves)
        changed = _q(hum) != _q(hum0) or _q(brk) != _q(brk0) or int(voices) != st.get("n")
        st.update({"hum": round(hum, 4), "n": int(voices), "brk": round(brk, 4)})
        if voices and devs and dev["id"] == min(d["id"] for d in devs):
            self._sound(H, hive, dev, devs, voices, now)
        return changed

    def _sound(self, H, hive, dev, devs, voices, now):
        """The lead alcove sounds the chord now and then while the player is near enough to hear it."""
        p = H.s.player
        if math.hypot(hive["x"] - p.pos[0], hive["z"] - p.pos[2]) > CHORD_R:
            return
        if now - float(dev.get("chord_t", -1e9)) < CHORD_EVERY:
            return
        tt = H.s.tick_n * 0.05
        if 0.0 <= tt - _chord_rt.get(dev["id"], -1e9) < CHORD_RT:
            return
        _chord_rt[dev["id"]] = tt
        dev["chord_t"] = round(now, 1)
        pos = _organ_pos(devs)
        broken = any(float((d.get("st") or {}).get("brk", 0.0) or 0.0) > 0.3 for d in devs)
        try:
            H.s.npcs.hear_noise(pos, 0.9, "chorus", None)
        except Exception:
            errors.report("the Choir Organ: the chord heard", who=dev.get("id"))
        H.s.app.broadcast({"t": "fx", "kind": "hollow_chord", "pos": pos, "n": int(voices), "broken": bool(broken)})

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        if how in ("freed", "rescued"):
            try:
                from . import alien_mind as AM
                AM.on_alarm(H, hive, "chord", nid, by)       # a voice torn out of the chord: the Cantor screeches
            except Exception:
                errors.report("the Choir Organ: a voice taken out", who=nid)

    def vitals(self, H, dev, slot, n, sm):
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        return {"hoarse": round(clamp(float(med.get("hoarse", 0.0))), 2)}
