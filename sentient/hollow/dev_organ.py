"""The Choir Organ's alcoves (docs/hollow.md "organ"; design 7.10): a woman stands with her back fused to a ribbed plate
at the organ's foot, a resonator sac at her throat drawing a hum out of her; the pipes sound a low, wrong chord built
from every voice in it, and the chord carries the Cantor's will (the hive's reach - computed by the manager from the
filled alcoves, not here).

Her body: the voice wears out (med.hoarse, an aching throat), thirst, breathless moments.  Her mind may fight the chord
(ah["break"], set by captive_mind): the chord breaks - st.brk rises, a dissonance every hall hears, the hive's alarm.
Freeing an alcove takes a voice out of the chord: it breaks, and the Cantor screeches (the alarm door's word "chord").

st (the same on every alcove: the chord is one) {"hum": voices / alcove slots 0..1 (eased), "n": voices, "brk": 0..1}
(pushed to the browsers when they move by a twentieth).
The chord itself sounds near the player from the lead alcove (the lowest id): a noise people hear and an effect.

The panel (Organ.controls, CONTROLS 4.4.7).  A voice let rest is silent for a game hour, then the plate takes it up again:
nothing wears it and the chord thins by one (st.n, st.hum; dev["proc"]["sang"]: the share of the last beat each alcove
sang, for the hive's reckoning - voices_of, eco_units).  A cracked pipe takes its alcove out of the chord, whoever is put
in it, until a Wright of the hive has mended it (unjam; unseen, after dev_cradle.WRIGHT_S).
"""
import math
import random

from ..core import errors
from ..core.rng import clamp
from ..life.memory import GAME_HOUR
from . import HOLLOW_GREEN
from . import economy as ECO
from . import panel as P
from . import panel_text as T
from .devices import register, ache, hive_hand, raise_alarm
from .dev_basic import Organ as _Organ
from .dev_cocoon import DRINK, DRINK_CD
from .dev_cradle import f_, fx, stay, unstay, wright_round
from .dev_loom import halted, hours_here
from .panel import Wd as W

HOARSE_H = 0.06        # med.hoarse per game hour of humming
THIRST_H = 0.04        # thirst per game hour (the alcove feeds her: the framework keeps it under its cap)
BREATH_GAP = 15.0      # clock seconds at least between two breathless moments
BREAK_GAP = 10.0       # clock seconds at least between two breaks of one voice
BREAK_ALARM = 0.05
HUM_TAU = 6.0          # clock seconds: how fast the chord swells and fades
BRK_FADE = 30.0        # clock seconds for a broken chord to heal
CHORD_EVERY = 20.0     # clock seconds between two soundings of the chord near the player
CHORD_R = 120.0        # ... when the player is this near the hive
REST_S = GAME_HOUR     # a voice let rest is silent this long
OUT_BRK = 0.6          # what a voice breaking off - by her own will, or torn out of the chord - does to the chord
WORD = 1e-5            # a word to the hive's minds with no alarm of its own (the release has raised the level already)
BREAK_RT, BREATH_RT, CHORD_RT = 5.0, 8.0, 10.0     # real-second floors for the same (whatever the clock's speed)
_chord_rt = {}         # lead alcove id -> real time of the last chord (not saved)


def _organs(H, hive):
    return [d for d in (hive.get("devices") or {}).values() if d.get("kind") == "organ" and not d.get("broken")]


def sings(H, dev, nid, now):
    """Does the woman nid of this alcove sing now: its pipe whole, her voice not at rest, herself awake and well?"""
    if not nid or dev.get("broken") or halted(dev) or f_(now) < f_(stay(dev, nid).get("rest_t"), -1e18):
        return False
    n = H.s.npcs.active.get(nid)
    return n is None or not (n.body.unconscious or (n.d.get("ahold") or {}).get("ease"))


def chord(H, hive, now=None):
    """(voices singing, alcove slots, the alcoves) of the hive's organ."""
    now = H.now() if now is None else now
    devs = _organs(H, hive)
    voices = sum(1 for d in devs for o in d.get("occ") or () if sings(H, d, o, now))
    slots = sum(int(d.get("slots", 1) or 1) for d in devs)
    return voices, slots, devs


def voices_of(dev):
    """How many voices this alcove gave the chord over its last beat (a part of one for part of the beat) - what the hive
    reckons its reach by: everybody in it, less what a rested voice or a cracked pipe kept back."""
    occ = dev.get("occ") or ()
    sang = (dev.get("proc") or {}).get("sang")
    if not isinstance(sang, list) or len(sang) != len(occ):
        return float(sum(1 for o in occ if o))
    return sum(clamp(f_(s)) for s, o in zip(sang, occ) if o)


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

    # -- the panel (CONTROLS 4.4.7) -----------------------------------------------------------------------------------
    controls = P.Controls(
        head=[W.gauge("chord", "Chord", src="fn:chord", lo=0, hi=1, dec=2, needles=2,
                      marks=[(0.5, "half its alcoves sing", 0)],
                      tip="How full the chord is; the second needle: how broken.")],
        tabs={
            "held": [W.section("her", "What it takes of her", [
                        W.meter("hoarse", "Hoarseness", src="med.hoarse", lo=0, hi=1, dec=2,
                                marks=[(0.2, "too worn to be put back in", 1), (0.85, "no voice left: rotated", 2)],
                                tip="It eases in days of rest."),
                        W.meter("thirst", "Thirst", src="fn:thirst", lo=0, hi=1, dec=2, marks=[(0.45, "the plate feeds her", 1)],
                                scope="slot"),
                        W.readout("voice", "Her voice", rows=[("now", "It is", "fn:voice"), ("hours", "Hours in the chord", "fn:hours"),
                                                               ("eta", "They move her on", "fn:eta")], scope="slot")]),
                     W.wave("note", "Her note", src="fn:note", shape="sine", scope="slot",
                            tip="It trembles as her voice wears.")],
            "machine": [W.readout("voices", "Voices", rows=[("n", "In the chord", "fn:n_of"), ("pipe", "This alcove's pipe", "fn:pipe"),
                                                             ("brk", "The chord", "fn:brk")]),
                        W.spark("hum_s", "The chord", src="st.hum", lo=0, hi=1, every=1.0),
                        W.list("alcoves", "The alcoves", cols=[("who", "Voice"), ("hoarse", "Hoarse"), ("now", "Now")],
                               src="fn:alcoves")],
            "hive": [W.readout("will", "What the chord carries", rows=[("reach", "The Cantor's reach", "fn:reach"),
                                                                         ("full", "With every alcove singing", "fn:full")],
                               tip="Its minds hear one another by it, and a crown grips by it.")]},
        verbs=[
            P.Verb("rest", "care", on="slot", label="Rest her voice",
                   when=lambda c: None if c.v["humming"] else "She is silent.",
                   tip="An hour without the hum; the chord thins by a voice. Then the plate takes it up again."),
            P.Verb("water", "care", on="slot", label="Give her water", cd=DRINK_CD,
                   when=lambda c: None if (c.v["thirst"] or 0.0) > 0.02 else "She is not thirsty.",
                   tip="The humming dries her out."),
            P.Verb("free", "release", on="slot", label="Unfasten her", fx="free",
                   tip="The chord breaks as her voice leaves it, and the hive hears."),
            P.Verb("crack", "sabotage", label="Crack a pipe", effect="jam",
                   alarm=P.Alarm(why="noise", noise=("crack", 0.6)),
                   when=lambda c: ("It is cracked already." if c.v["cracked"] else None if c.v["empty"]
                                   else "Someone sings in it."),
                   tip="No voice of this alcove reaches the chord until a Wright has mended it.")],
        overload=True,
        cos=[P.Cos("pipe", "color", "Pipe glow", HOLLOW_GREEN)],
        presets={"Hive": {"pipe": HOLLOW_GREEN}, "Bone flute": {"pipe": "#d8e8c8"}},
        logs={"broke": "The chord broke", "torn": "{name}'s voice left the chord", "fought": "{name} broke the chord",
              "rested": "{name}'s voice was let rest an hour", "water": "{name} was given water",
              "cracked": "A pipe cracked", "mended": "The pipe was mended"},
        states={"singing": ("singing", 0), "resting": ("her voice at rest", 0), "breaking": ("the chord breaks", 1)},
        exposure=("hoarse", "thirst"), procedure=("st.hum",), hive_verbs=("restart", "unjam"))

    def lamp(self, H, hive, dev):
        nid = next((o for o in dev.get("occ") or () if o), None)
        if dev.get("broken") or dev.get("fault") or halted(dev) or nid is None:
            return None
        if f_(H.now()) < f_(stay(dev, nid).get("rest_t"), -1e18):
            return "resting"
        return "breaking" if f_((dev.get("st") or {}).get("brk")) > 0.3 else "singing" if sings(H, dev, nid, H.now()) else None

    def exposure(self, H, hive, dev, slot, n, sm):
        """What the hours ahead (to a game hour, or her session's end) take of her voice, and how far they dry her out."""
        nid = n.id if n is not None else dev["occ"][slot]
        now = H.now()
        rest = max(0.0, f_(stay(dev, nid).get("rest_t"), -1e18) - now)
        if not sings(H, dev, nid, now + rest):
            return {"hoarse": 0.0, "thirst": 0.0}
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        h = max(0.0, P.span_s(H, hive, dev, slot, self, n, sm) - rest) / GAME_HOUR
        return {"hoarse": min(HOARSE_H * h, max(0.0, 1.0 - f_(med.get("hoarse")))),
                "thirst": min(THIRST_H * h, max(0.0, 1.0 - n.body.thirst)) if n is not None else 0.0}

    def eco_units(self, hive, dev, res, occ):
        """The ledger's count of an alcove's voices: hers while she sings, none at rest or in a cracked alcove."""
        if not ECO.is_v2(hive):
            return None
        sang = (dev.get("proc") or {}).get("sang")
        lst = sang if isinstance(sang, list) else ()
        return 0.0 if not ECO.running(dev) else sum(
            clamp(f_(lst[o["slot"]], 1.0)) if o["slot"] < len(lst) else 1.0 for o in occ or () if not o.get("failing"))

    def vals(self, H, hive, dev, slot, n, sm):
        now = H.now()
        occ, st = dev.get("occ") or [], dev.get("st") or {}
        voices, slots, devs = chord(H, hive, now)
        brk = clamp(f_(st.get("brk")))
        cracked = halted(dev)
        out = {"chord": [round(clamp(f_(st.get("hum"))), 2), round(brk, 2)], "cracked": cracked, "empty": not any(occ),
               "n_of": "%d of %d alcoves" % (voices, slots), "pipe": "cracked: no voice reaches the chord" if cracked else "whole",
               "brk": "whole, and wrong" if brk < 0.05 else "broken: each pipe for itself" if brk > 0.3 else "healing",
               "reach": "%d%%" % round(100 * clamp(f_(hive.get("reach"), 0.5))), "alcoves": self._roll(H, devs, now),
               "full": "%d%%" % round(100 * clamp(0.25 + 0.15 * slots)) if hive.get("cantor") else "nothing: no Cantor leads it",
               "humming": False, "resting": True, "hoarse_rate": 0.0, "thirst": None, "voice": None, "eta": None, "hours": None,
               "note": {"hz": 0.0, "amp": 0.0, "ph0": 0.0}}
        nid = n.id if n is not None else occ[slot] if isinstance(slot, int) and 0 <= slot < len(occ) else None
        if n is None and not sm:
            return out
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        rec = (n.d.get("ahold") if n is not None else (sm or {}).get("taken")) or {}
        hoarse = clamp(f_(med.get("hoarse")))
        rest = f_(stay(dev, nid).get("rest_t"), -1e18) - now
        hum = sings(H, dev, nid, now)
        out.update({"humming": hum, "resting": not hum, "hoarse_rate": HOARSE_H if hum else 0.0,
                    "thirst": round(clamp(n.body.thirst), 3) if n is not None else None,
                    "voice": ("silent: the pipe is cracked" if cracked else "at rest %s more" % T.held_words(rest) if rest > 0
                              else "silent: she has fainted" if not hum and n is not None and n.body.unconscious
                              else "let be: her body is failing" if not hum else "a thread of sound" if hoarse > 0.7
                              else "cracking" if hoarse > 0.4 else "rough at the edges" if hoarse > 0.15 else "clear")})
        if f_(rec.get("t"), None) is not None:
            out["hours"] = T.held_words(max(0.0, now - f_(rec.get("t"))))
        if hum:
            out["note"] = {"hz": round(0.9 + 0.6 * hoarse, 2), "amp": round(0.8 - 0.5 * hoarse, 2), "ph0": 0.0}
            left = max(0.0, 0.85 - hoarse) / HOARSE_H * GAME_HOUR
            end = f_(rec.get("end_t"), None)
            left = left if end is None else min(left, max(0.0, end - now))
            out["eta"] = "in about %s" % T.held_words(left) if left > 1.0 else "now"
        return out

    def _roll(self, H, devs, now):
        """The alcoves of the hive, one row a place: whose voice, how worn, what it does."""
        out = []
        mgr = H.s.npcs
        for d in sorted(devs, key=lambda d_: str(d_.get("id"))):
            for nid in d.get("occ") or ():
                n = mgr.active.get(nid) if nid else None
                sm = (mgr.index.get(nid) or {}) if nid else {}
                med = (n.d.get("med") if n is not None else sm.get("med")) or {}
                out.append({"who": P.first_name(n or sm or nid) if nid else "-",
                            "hoarse": "%.2f" % clamp(f_(med.get("hoarse"))) if nid else "-",
                            "now": "cracked" if halted(d) else "empty" if not nid else "singing" if sings(H, d, nid, now)
                            else "at rest" if now < f_(stay(d, nid).get("rest_t"), -1e18) else "silent"})
        return out[:24]

    # -- the player's hand --------------------------------------------------------------------------------------------
    def do_rest(self, H, hive, dev, slot, arg, by, conn):
        nid = dev["occ"][slot]
        stay(dev, nid, True)["rest_t"] = round(H.now() + REST_S, 1)
        n = H.s.npcs.active.get(nid)
        if n is not None and isinstance(n.d.get("ahold"), dict):
            n.d["ahold"].pop("break", None)             # (no chord in her to fight for now)
        P.logged(H, dev, "rested", 0, name=P.first_name(n or H.s.npcs.index.get(nid)))
        return None

    def do_water(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get(dev["occ"][slot])
        if n is None:
            return False
        n.body.thirst = max(0.0, n.body.thirst - DRINK)
        P.logged(H, dev, "water", 0, name=P.first_name(n))
        return None

    def do_crack(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["halt_t"] = round(H.now(), 1)
        a = dev["a"]
        pos = [a[0] + 0.5, a[1] + 2.4, a[2] + 0.5]
        fx(H, {"t": "fx", "kind": "hollow_crack", "pos": pos}, pos)
        P.logged(H, dev, "cracked", 2)
        return None

    # -- the hive's own hand ------------------------------------------------------------------------------------------
    def restart(self, H, hive, dev, by=None, push=True):
        """A cracked alcove mended by a Wright of the hive - never by the player (devices.hive_hand).  True when it was."""
        try:
            if (dev or {}).get("kind") != "organ" or not hive_hand(H, hive, by) or dev.get("broken") or not halted(dev):
                return False
            ECO.resume(dev, by, hive)
            (dev.get("proc") or {}).pop("halt_t", None)
            P.logged(H, dev, "mended", 1)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("the Choir Organ: mended", who=(dev or {}).get("id"))
            return False

    def unjam(self, H, hive, dev, by=None, push=True):
        """The row's chore for a cracked pipe: restart()."""
        return self.restart(H, hive, dev, by, push)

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
        if not sings(H, dev, n.id, now):
            ah.pop("break", None)                       # (at rest, or her pipe cracked: no chord in her to fight)
            return evs
        hoarse = clamp(f_(med.get("hoarse")) + HOARSE_H * h)
        med["hoarse"] = round(hoarse, 6)
        b.thirst = min(1.0, b.thirst + THIRST_H * h)
        ache(b, "neck", 0.06 + 0.35 * hoarse)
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
        hive["alarm"] = round(clamp(f_(hive.get("alarm")) + BREAK_ALARM), 4)
        P.logged(H, dev, "fought", 2, name=P.first_name(n))
        pos = self._falter(H, hive, [dev], dev)
        try:
            H.s.npcs.hear_noise(pos, 1.0, "chorus", n.id)
        except Exception:
            errors.report("the Choir Organ: a broken chord heard", who=dev.get("id"))

    def _falter(self, H, hive, devs, dev):
        """The chord breaks at these alcoves: st.brk up (it heals in work()), a dissonance from amid the pipes.  Where."""
        for d in devs:
            st = d.setdefault("st", {})
            st["brk"] = round(min(1.0, f_(st.get("brk")) + OUT_BRK), 4)
            H.devices.touch(d, now=True)
        voices, _slots, every = chord(H, hive)
        pos = _organ_pos(every) or [dev["a"][0] + 0.5, dev["a"][1] + 2.0, dev["a"][2] + 0.5]
        H.s.app.broadcast({"t": "fx", "kind": "hollow_chord", "pos": pos, "n": voices, "broken": True})
        return pos

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        sm = H.s.npcs.index.get(n.id) or {}
        if isinstance(sm.get("med"), dict) and sm["med"]:
            n.d.setdefault("med", {}).update(sm["med"])

    # -- a voice out of the world -------------------------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        if halted(dev):
            return
        med = sm.setdefault("med", {})
        h = min(max(0.0, float(dtc)), max(0.0, now - f_(stay(dev, nid).get("rest_t"), -1e18))) / GAME_HOUR
        med["hoarse"] = round(clamp(f_(med.get("hoarse")) + HOARSE_H * h), 6)

    # -- the chord ----------------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        dtc = max(0.0, float(dtc))
        if halted(dev) and wright_round(H, hive, dev, now):
            self.restart(H, hive, dev, "hive", push=False)          # nobody watching: a Wright comes round and mends it
        voices, slots, devs = chord(H, hive, now)
        self._reckon(H, dev, dtc, now)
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

    def _reckon(self, H, dev, dtc, now):
        """The share of this beat each place of the alcove gave the chord (dev["proc"]["sang"], voices_of) - kept only
        while something kept a voice back."""
        occ = dev.get("occ") or ()
        out = []
        for slot, nid in enumerate(occ):
            if not nid:
                out.append(1.0)
                continue
            full = 1.0 if dtc <= 0 else clamp(hours_here(H, dev, slot, nid, dtc, now) * GAME_HOUR / dtc)
            out.append(round(full, 4) if sings(H, dev, nid, now) else 0.0)
        p = dev.get("proc") if isinstance(dev.get("proc"), dict) else None
        if all(x >= 1.0 for x in out):
            if p is not None:
                p.pop("sang", None)
        else:
            dev.setdefault("proc", {})["sang"] = out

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
        sang = not halted(dev) and H.now() >= f_(stay(dev, nid).get("rest_t"), -1e18)
        unstay(dev, nid)
        if how not in ("freed", "rescued"):
            return
        try:
            if sang:                                    # (her voice torn out of the chord: what is left of it breaks)
                self._falter(H, hive, _organs(H, hive), dev)
                P.logged(H, dev, "torn", 1, name=P.first_name(n or H.s.npcs.index.get(nid) or nid))
                P.logged(H, dev, "broke", 2)
            # ... and the Cantor screeches: the hive's minds told where she stands, through the one alarm door (integration
            # F-5), which tells them nothing of a player in creative mode (F-6); the release raises its own level
            raise_alarm(H, hive, "chord", WORD, by, nid=nid)
        except Exception:
            errors.report("the Choir Organ: a voice taken out", who=nid)
