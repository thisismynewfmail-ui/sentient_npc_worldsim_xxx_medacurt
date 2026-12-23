"""The Drover's Ring (`drover`; economy_minds.md R1-R8, CONTROLS 4.1.7, integration.md 2.1-2.4, audit F3 and F4).

A bone hub hangs at the foot of the hive's one light shaft and swings six chitin arms; a cord runs from each to the cuff on a
walking woman's sleeve.  It walks them so that their strength lasts.  One chain of causes, each visible:

    the line shaft's torque turns the hub -> the boom goes round at the pace of its slowest walker, never over the lever's ->
    her steps give her tone (med.tone) and cost her a little energy -> near her own limit she gathers a stumble -> the pull
    on her cord passes 15 kg: the clutch slips and the boom stops (nobody is ever dragged) -> the second stumble brings the
    padded bar down for her -> daylight down the shaft lifts hope -> hope makes her look up, talk, and sit down.

A woman who sits - eased down by a hand, failing, or refusing - sits on the inner kerb where she was, facing the light: her
arm lets go of the hub and lifts, the others walk on behind her, and she gains nothing.  To get up she waits until her own
place in the round comes by.  With three down the hub hangs out of balance, its pawl drops and the round stops.  The session is a goal (tone 0.9, or 4 game hours): whatever slows the round lowers each end to the finish she
had at the hive's pace, never raises it (F4).

dev["st"]    a the boom's angle (rad), w its speed (rad/s), sup / sat the arms with the bar down / their women seated (bits),
             jam, slip (a counter), rest: a place's angle on the kerb while she sits, null while she walks (without it the
             browser would slide a sitting woman along with the boom)
dev["proc"]  s: a record a place (rest: "care" eased down, "will" refusing, "body" failing, "rise" up and waiting for her arm); locked, pin (out), louvre, halt_t, slip_t, vmax (a care act never speeds the others)
"""
import math

from ..core import errors
from ..core.rng import clamp
from . import cantor as CANTOR
from . import devices as DV
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from . import panel_text as T
from .dev_basic import from_spec
from .dev_cradle import f_, fx, has_caste, med_of, sm_med, unseen
from .panel import Alarm, ArgSpec, Cos, Dial, Lock, Seq, Step, Verb
from .panel import Wd as W

GH = KS.GAME_HOUR
TAU = math.tau
R_WALK = 4.0                # m: the track's middle (LAYOUT 4.7: cells r 3.5..4.5; w x 4.0 = m/s)
R_SIT = 3.2                 # m: the inner kerb's middle, where she sits facing the light
CAP = 1.1                   # m/s: no walker's pace is over this
PACE = 0.9                  # m/s: the hive's lever
TONE_H = 0.08               # med.tone a game hour at PACE ...
BAR_H = 0.10                # ... and with her weight on the padded bar, up to BAR_TO
BAR_TO = 0.7
GOAL = 0.9
ENERGY_H = 0.03             # body.energy a game hour at PACE (half of it at the bar)
HOPE_H = 0.02               # hope a game hour of full daylight
SESSION_GH = 4.0
STALL = 3                   # women sitting that stop the round
SLIP_KG = 15.0              # the clutch slips past this pull
HALT_S = 3.0                # clock s the boom stands after a stumble
TRIP_S = 0.03               # how fast a stumble gathers over 0.85 of her own pace (a clock second)
EASE_S = 1.5                # clock s: the boom comes up to speed and down again
SIT_ON, SIT_OFF = 0.4, 0.2  # the will flag that sits her down, and lets her stand
UNSEEN_H = {"unjam": 2.0, "restart": 3.0}
REST_E, RISE_E = 0.2, 0.35  # her energy: under the first she sits, over the second she can go on (the row's stop)
FRESH = {"rest": None, "bar": False, "trips": 0, "lap": 0.0, "trip": 0.0, "fit": 0.0, "e": 0.8, "owe": 0.0, "will": 0.0}


def own_pace(energy):
    """m/s she can keep up by herself."""
    return CAP * (0.35 + 0.65 * clamp(f_(energy, 0.8)))


def walk_tone(tone, rate, bar, h):
    """med.tone after h game hours at `rate` of the full step, on the padded bar or not: closed form."""
    if rate <= 0.0 or h <= 0.0 or tone >= 1.0:
        return tone
    if bar and tone < BAR_TO:
        t = (BAR_TO - tone) / (BAR_H * rate)
        if t >= h:
            return tone + BAR_H * rate * h
        tone, h = BAR_TO, h - t
    return min(1.0, tone + TONE_H * rate * h)


class Vals(dict):
    """What the panel may ask of one place (Kind.vals): each value is worked out when it is first read, by its row of VALUES -
    the panel asks the slot map's few for six places, five times a second, and a tab's worth for one."""

    def __init__(self, k, H, hive, dev, slot, n, sm):
        occ = dev.get("occ") or ()
        self.k, self.H, self.hive, self.dev, self.slot, self.occ = k, H, hive, dev, slot, occ
        self.here = slot is not None and slot < len(occ) and bool(occ[slot])
        self.p = k.look(dev, slot if self.here else None)
        self.st, self.pr = dev.get("st") or {}, dev.get("proc") or {}
        self.steps = self.here and not self.p["rest"]                 # (she walks when the boom goes)
        m = n.d.get("med") if n is not None else (sm or {}).get("med")
        self.tone = f_(m.get("tone"), 0.8) if isinstance(m, dict) else 0.8

    def get(self, key, d=None):
        f = VALUES.get(key)
        if f is None:
            return d
        if key not in self:
            self[key] = f(self)
        return self[key]

    def __missing__(self, key):
        v = self[key] = VALUES[key](self)
        return v


@DV.register
@from_spec
class Drover(DV.Kind):
    """The Drover's Ring: six walked round a hub under the light shaft."""
    kind = "drover"

    # ------------------------------------------------------------------------------------------- where each woman is
    def centre(self, dev):
        """The ring's middle on the floor: the middle of the track's cells (the hub's own cell is half a metre off it: the
        dome is centred on a corner), else the anchor's own cell."""
        a, path = dev["a"], dev.get("path")
        if isinstance(path, (list, tuple)) and path:
            return sum(c[0] for c in path) / len(path) + 0.5, a[1], sum(c[2] for c in path) / len(path) + 0.5
        return a[0] + 0.5, a[1], a[2] + 0.5

    def body_at(self, dev, slot, n=None):
        cx, cy, cz = self.centre(dev)
        st = dev.get("st") or {}
        rest = st.get("rest") or ()
        sat = slot < len(rest) and rest[slot] is not None
        f = f_(rest[slot]) if sat else self.arm(st, slot)
        r, y = (R_SIT if sat else R_WALK), 0.03                       # (her own floor: the pose sits her on the kerb)
        x, z = r * math.sin(f), -r * math.cos(f)                       # (the model's frame; the device's facing turns it)
        dy = -(int(dev.get("f", 0)) & 3) * math.pi / 2.0
        yaw = dy - f + (math.pi if sat else -math.pi / 2.0)            # (seated she faces the light, walking along the track)
        yaw = (yaw + math.pi) % TAU - math.pi
        return [cx + x * math.cos(dy) + z * math.sin(dy), cy + y, cz - x * math.sin(dy) + z * math.cos(dy)], yaw

    @staticmethod
    def arm(st, slot):
        """The angle of a place's arm now (rad)."""
        return (f_(st.get("a")) + slot * TAU / 6.0) % TAU

    # ------------------------------------------------------------------------------------------------------- its state
    def st0(self, dev):
        return {"a": 0.0, "w": 0.0, "sup": 0, "sat": 0, "jam": False, "slip": 0, "rest": [None] * 6}

    def look(self, dev, slot):
        """The place's record, to read only (never made, never written through)."""
        s = (dev.get("proc") or {}).get("s") or ()
        return s[slot] if slot is not None and 0 <= slot < len(s) else FRESH

    def place(self, dev, slot):
        """The place's record for writing."""
        s = dev.setdefault("proc", {}).setdefault("s", [])
        while len(s) <= slot:
            s.append(dict(FRESH))
        return s[slot]

    def held(self, dev):
        return [i for i, o in enumerate(dev.get("occ") or ()) if o]

    def sitting(self, dev):
        """The places whose women sit (one who waits to walk on is up)."""
        return [i for i in self.held(dev) if self.look(dev, i)["rest"] not in (None, "rise")]

    def speed(self, hive, dev, now=None):
        """m/s along the track now: the lever's, the slowest walker's own, all of it as far as the shaft turns the hub."""
        pr, weak, ride = dev.get("proc") or {}, 9.0, 0
        for i, o in enumerate(dev.get("occ") or ()):
            if o:
                p = self.look(dev, i)
                if p["rest"] and p["rest"] != "rise":
                    ride += 1
                elif p["e"] < weak:
                    weak = p["e"]
        if weak > 1.0 or ride >= STALL or pr.get("locked") or not ECO.running(dev):
            return 0.0
        if now is not None and now < f_(pr.get("slip_t"), -1e9) + HALT_S:
            return 0.0
        return min(f_(P.dial(dev, "pace"), PACE), CAP, f_(pr.get("vmax"), CAP), own_pace(weak)) * min(1.0, ECO.rate(hive, dev))

    def hold_pace(self, H, hive, dev):
        """Before a hand eases one of them: the others never go faster for it than they did (their load is no higher)."""
        pr = dev.setdefault("proc", {})
        v = self.speed(hive, dev)
        if v > 0:
            pr["vmax"] = min(f_(pr.get("vmax"), CAP), v)

    # --------------------------------------------------------------------------------- her body: one rule, near and far
    def step(self, dev, slot, med, v, h, sit):
        """h game hours of walking at v m/s for the woman at slot: her tone, the laps; returns the energy it cost."""
        p = self.place(dev, slot)
        if p["rest"] or v <= 0.0 or h <= 0.0:
            return 0.0
        k = v / PACE * (1.0 - sit)
        med["tone"] = walk_tone(clamp(f_(med.get("tone"), 0.8)), k, p["bar"], h)
        p["lap"] += v * h * GH / (TAU * R_WALK)
        return ENERGY_H * k * (0.5 if p["bar"] else 1.0) * h

    def refusal(self, ah):
        """How far she refuses the walk, 0..1 (ah.get("sit"), her will flag); out of the world the row's constant."""
        return KS.will(ah, "sit", 0.15)

    def on_enter(self, H, hive, dev, slot, n, ah, now):
        self.place(dev, slot).clear()
        self.place(dev, slot).update(FRESH)
        if n is not None:
            self.place(dev, slot)["e"] = f_(n.body.energy, 0.8)
        dev["proc"].pop("vmax", None)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        w = f_((dev.get("st") or {}).get("w"))
        if w > 0.0:                                                   # (the slowest gone: the others go no faster for it)
            dev["proc"]["vmax"] = min(f_(dev["proc"].get("vmax"), CAP), w * R_WALK)
        self.place(dev, slot).clear()
        self.place(dev, slot).update(FRESH)
        self.bits(dev)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        ev, p, pr, e = [], self.place(dev, slot), dev["proc"], f_(n.body.energy, 0.8)
        sit = self.refusal(ah)
        p["will"] = sit
        if p["rest"] in (None, "rise") and (e < REST_E or sit >= SIT_ON):
            p["rest"] = "body" if e < REST_E else "will"
            self.bits(dev)
            H.devices.log(dev, "tired" if p["rest"] == "body" else "down", name=self.first(H, n.id))
            if len(self.sitting(dev)) == STALL:                       # (she is the third: the pawl drops, and they all know it)
                ev.append("stall")
                H.devices.log(dev, "sit")
                for i in self.sitting(dev):
                    if self.look(dev, i)["rest"] == "will":
                        CANTOR.note(hive, dev["occ"][i], "strike", now=now)
                    if i != slot:
                        self.place(dev, i)["say"] = True
        elif (p["rest"] == "will" and sit < SIT_OFF) or (p["rest"] == "body" and e >= RISE_E):
            p["rest"] = "rise"
        if p.pop("say", None):
            ev.append("stall")
        v = self.speed(hive, dev, now)
        if p["rest"] == "rise":                                       # (up, and on when her own arm comes by)
            past = (self.arm(dev["st"], slot) - f_((dev["st"].get("rest") or [0.0] * 6)[slot])) % TAU
            if past <= max(0.05, f_(dev["st"].get("w")) * dtc * 1.5):
                p["rest"] = None
                self.bits(dev)
        lap = int(p["lap"])
        n.body.energy = clamp(n.body.energy - self.step(dev, slot, med_of(n), v, dtc / GH, sit))
        p["e"] = round(f_(n.body.energy, 0.8), 4)
        if int(p["lap"]) > lap and int(p["lap"]) % 10 == 0:
            H.devices.log(dev, "lap", int(p["lap"]), name=self.first(H, n.id))
        if v > 0 and not p["rest"] and self.gather(p, med_of(n), v, dtc):
            pr["slip_t"] = round(now, 2)
            pr["slipper"] = slot
            dev["st"]["slip"] = int(f_(dev["st"].get("slip"))) + 1
            H.devices.log(dev, "stumble", name=self.first(H, n.id))
            ev.append("stumble")
            p["trips"] += 1
            if p["trips"] >= 2 and not p["bar"]:                      # (the hive wants tone, not falls)
                p["bar"] = True
                H.devices.log(dev, "bar", name=self.first(H, n.id))
            H.devices.touch(dev, now=True)
        if self.sky(H, dev) > 0.3 and not ah.get("sky_seen"):
            ah["sky_seen"] = True                                     # (once a stay: the first of the light on her)
            ev.append("daylight")
        self.bits(dev)
        ah["at"], ah["yaw"] = self.body_at(dev, slot, n)              # (she is where the round has brought her)
        return ev

    def gather(self, p, med, v, dtc):
        """A stumble gathering: only near her own pace, faster the weaker her legs, slower at the bar or on a true pad."""
        over = v / own_pace(p["e"]) - 0.85
        if over <= 0.0:
            return False
        p["trip"] += over * TRIP_S * dtc * (1.6 - f_(med.get("tone"), 0.8)) * (0.4 if p["bar"] else 1.0) * (1.0 - 0.4 * p["fit"])
        if p["trip"] < 1.0:
            return False
        p["trip"] = 0.0
        return True

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Failing: she sits, nothing asked of her."""
        p = self.place(dev, slot)
        if p["rest"] in (None, "rise"):
            p["rest"] = "body"
            self.bits(dev)
        ah["at"], ah["yaw"] = self.body_at(dev, slot, n)
        return []

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        p = self.place(dev, slot)
        if p["rest"] in ("will", "rise"):                             # (nobody near: the constant of the row speaks for her)
            p["rest"] = None
        if p["e"] < REST_E:
            p["rest"] = "body"
        p["owe"] += self.step(dev, slot, sm_med(sm), self.speed(hive, dev), dtc / GH, self.refusal(None))
        p["owe"] = min(p["owe"], max(0.0, p["e"] - REST_E))           # (a session far away never walks her under the row's stop)

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        super().catch_up(H, hive, dev, slot, n, ah, dtc, now)
        p = self.place(dev, slot)
        n.body.energy = max(min(n.body.energy, 0.2), n.body.energy - p["owe"])
        p["owe"], p["e"] = 0.0, f_(n.body.energy, 0.8)

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        """What the round does to her feelings: the light on her face, the sameness, the tired legs."""
        find = getattr(H.devices, "get", None)
        hive, dev = (find(ah.get("dev")) if find is not None else None) or (None, None)
        w, sky = (hive or {}).get("name"), self.sky(H, dev or {})
        hope = f_(cm.get("hope"), 0.5) + HOPE_H * sky * dt / GH
        if ah.get("sky_seen") and not ah.get("sky_hope"):
            ah["sky_hope"], hope = True, hope + 0.1
        cm["hope"] = clamp(hope)
        if c["tired"] > 0.4:
            n.mind.approach("discomfort", 0.15 + 0.3 * c["tired"], 0.03, None, "my legs, round and round on the same worn stones", w, now)
        if c["held_d"] > 100.0:
            n.mind.approach("boredom", 0.3, 0.01, None, "the same six yards of floor, over and over", w, now)

    def scores(self, c, d, cm, now):
        near = [f for f in c["fel"] if f[1] <= 6.0]
        return {"walk": 0.4 + 0.25 * c["disciplined"] + 0.15 * c["calm"],
                "sit": 0.6 * d["resist"] + 0.3 * c["ties"][1] + 0.25 * c["nres"] + 0.1 * c["tired"],
                "whisper": (0.25 + 0.3 * c["outgoing"] + 0.2 * c["kind"] + 0.2 * c["ties"][1] - 0.3 * c["quell"]) if near else -1.0,
                "look": 0.15 + 0.35 * c["hope"] + 0.3 * c["curious"] + 0.2 * c["Cu"] - 0.3 * c["quell"],
                "slump": 0.9 * c["tired"] + 0.3 * d["weak"] - 0.15}

    def body_text(self, n, now):
        e, tone = f_(n.body.energy, 0.8), f_((n.d.get("med") or {}).get("tone"), 0.8)
        if e < 0.35:
            return "Your legs shake at every step; the arm above you waits when you slow."
        if tone < 0.6:
            return "Your legs are weak from weeks of lying still, and each round is a little easier than the last."
        return "Your legs are warm and strong from walking; you could walk a long way, if there were anywhere to walk to."

    # -------------------------------------------------------------------------------------------------- the machine
    def sky(self, H, dev):
        """0..1: how much daylight falls down the shaft now (thick weather halves it, the open shutters add a third)."""
        try:
            v = f_(H.s.clock.daylight())
        except Exception:
            return 0.0
        if self.weather(H, dev) != "clear":
            v *= 0.5
        return clamp(v * (1.0 if (dev.get("proc") or {}).get("louvre") else 0.75))

    def weather(self, H, dev):
        """"clear", "rain" or "snow" over the grate."""
        try:
            k = str(H.s.weather.sample(dev["a"][0], dev["a"][2]).get("kind"))
        except Exception:
            return "clear"
        return "snow" if k in ("snow", "sleet") else "rain" if k == "rain" else "clear"

    def bits(self, dev):
        st, sup, sat = dev["st"], 0, 0
        was, rest = st.get("rest") or [None] * 6, [None] * 6
        for i in self.held(dev):
            p = self.look(dev, i)
            sup |= (1 << i) if p["bar"] and not p["rest"] else 0
            sat |= (1 << i) if p["rest"] not in (None, "rise") else 0
            if p["rest"]:                                             # (where her arm was when it let go of her: there she sits)
                rest[i] = was[i] if was[i] is not None else round(self.arm(st, i), 2)
        st["sup"], st["sat"], st["rest"] = sup, sat, rest

    def work(self, H, hive, dev, dtc, now):
        st, pr = dev["st"], dev.setdefault("proc", {})
        want, dtc = self.speed(hive, dev, now) / R_WALK, max(0.0, f_(dtc))
        walk = min(dtc, max(0.0, self.last_end(H, dev) - (now - dtc)))
        self.turn(st, want, walk)                                     # (a long step far away is cut where the last of them goes)
        self.turn(st, 0.0, dtc - walk)
        self.bits(dev)
        if ECO.running(dev) or dev.get("broken"):
            pr.pop("halt_t", None)
        else:
            job = "unjam" if dev.get("jam") else "restart"
            t0 = pr.setdefault("halt_t", round(now - dtc, 1))
            if now - t0 >= UNSEEN_H[job] * GH and unseen(H, dev) and has_caste(H, hive, "wright"):
                getattr(self, job)(H, hive, dev, "hive", push=False)
        last = dev.get("shown") if isinstance(dev.get("shown"), dict) else {}
        # (the angle runs on in the browser from the last push: only what changes its running is told)
        if any(st.get(key) != last.get(key) for key in ("sup", "sat", "jam", "slip", "rest")) or abs(st["w"] - f_(last.get("w"), -1.0)) >= 0.01 \
                or (st["w"] == 0.0) != (f_(last.get("w"), -1.0) == 0.0):
            dev["shown"] = dict(st, rest=list(st["rest"]))
            return True
        return False

    @staticmethod
    def turn(st, want, dt):
        """The boom for dt clock seconds toward `want` rad/s: closed form."""
        if dt <= 0.0:
            return
        w0, k = f_(st.get("w")), math.exp(-dt / EASE_S)
        st["a"] = (f_(st.get("a")) + want * dt + (w0 - want) * EASE_S * (1.0 - k)) % TAU
        w = want + (w0 - want) * k
        st["w"] = w if w > 1e-4 else 0.0

    def last_end(self, H, dev):
        """When the last of them leaves the round (inf: one is here in the world, or has no session's end)."""
        t = -math.inf
        for i in self.held(dev):
            nid = dev["occ"][i]
            end = None if nid in H.s.npcs.active else ((H.s.npcs.index.get(nid) or {}).get("taken") or {}).get("end_t")
            if end is None:
                return math.inf
            t = max(t, f_(end))
        return t

    def unjam(self, H, hive, dev, by=None, push=True):
        return self._start(H, hive, dev, by, push, True)

    def restart(self, H, hive, dev, by=None, push=True):
        return self._start(H, hive, dev, by, push, False)

    def _start(self, H, hive, dev, by, push, jam):
        """A Wright's hand (never the player's): the hub freed or its ratchet lifted, the pin back in, the arms on."""
        try:
            if not DV.hive_hand(H, hive, by) or dev.get("broken") or ECO.running(dev) or bool(dev.get("jam")) != jam:
                return False
            ECO.resume(dev, by, hive=hive)
            for key in ("locked", "pin", "halt_t", "vmax", "louvre"):
                dev.setdefault("proc", {}).pop(key, None)
            dev["st"]["jam"] = False
            for lid in ("shutter", "cuff"):                           # (what a hand forced since the last round is keyed afresh)
                P.rekey(H, hive, dev, lid)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: starting the round", who=(dev or {}).get("id"))
            return False

    # ------------------------------------------------------------------------------------- the hooks the panel reads
    def session_s(self, H, hive, dev, slot, med):
        return SESSION_GH * GH

    def med(self, n, sm):
        m = n.d.get("med") if n is not None else (sm or {}).get("med")
        return m if isinstance(m, dict) else {}

    def left_h(self, tone, rate, bar):
        """Game hours of walking to GOAL at `rate` of the full step (inf: she does not walk)."""
        if tone >= GOAL:
            return 0.0
        if rate <= 0.0:
            return math.inf
        h = 0.0
        if bar and tone < BAR_TO:
            h, tone = (BAR_TO - tone) / BAR_H, BAR_TO
        return (h + (GOAL - tone) / TONE_H) / rate

    def rate_of(self, H, hive, dev, slot):
        p = self.look(dev, slot)
        return 0.0 if p["rest"] else self.speed(hive, dev) / PACE * (1.0 - p["will"])

    def exit_t(self, H, hive, dev, slot, n, sm):
        h = self.left_h(clamp(f_(self.med(n, sm).get("tone"), 0.8)), self.rate_of(H, hive, dev, slot), self.look(dev, slot)["bar"])
        return H.now() + h * GH if h < math.inf else None

    def exposure(self, H, hive, dev, slot, n, sm):
        h = min(GH, P.horizon_s(H, hive, dev, slot, self, n, sm)) / GH
        return {"energy": ENERGY_H * self.rate_of(H, hive, dev, slot) * (0.5 if self.look(dev, slot)["bar"] else 1.0) * h}

    def keep_ends(self, H, hive, dev, only=None):
        """Before anything that slows the round: each end lowered to the finish she had at the hive's pace (F4)."""
        for i in self.held(dev):
            if only is None or i == only:
                nid = dev["occ"][i]
                n, sm = H.s.npcs.active.get(nid), H.s.npcs.index.get(nid)
                t = H.now() + GH * self.left_h(clamp(f_(self.med(n, sm).get("tone"), 0.8)), 1.0, self.look(dev, i)["bar"])
                DV.lower_end(H, nid, math.floor(t * 10.0) / 10.0)     # (lower_end rounds to 0.1 s: never up)

    def scale_session(self, H, hive, dev, slot, p, old, new):
        self.keep_ends(H, hive, dev)

    def emergency(self, H, hive, dev, slot):
        self.keep_ends(H, hive, dev)
        dev["st"].update(on=False, w=0.0)                             # (the ratchet: the arms stand at once)

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        CANTOR.note(hive, nid, "best", kind=self.kind, now=now)

    def lamp(self, H, hive, dev):
        if (dev.get("proc") or {}).get("locked"):
            return "ratchet"
        if len(self.sitting(dev)) >= STALL:
            return "seated"
        return None

    def first(self, H, nid):
        return str(H.name_of(nid) or "someone").split()[0]

    def pull(self, H, dev, slot, v):
        """kg on her cord: the cuff's own weight, then more the nearer the round is to her limit."""
        p, pr = self.look(dev, slot), dev.get("proc") or {}
        if p["rest"]:
            return 0.0                                                # (her arm has let go)
        if pr.get("slipper") == slot and 0.0 <= H.now() - f_(pr.get("slip_t"), -1e9) < HALT_S:
            return SLIP_KG + 2.0
        return round(1.5 + (9.0 * v / own_pace(p["e"]) + 3.0 * p["trip"]) * (0.5 if p["bar"] else 1.0), 1)

    def vals(self, H, hive, dev, slot, n, sm):
        return Vals(self, H, hive, dev, slot, n, sm)

    def slowest(self, H, dev):
        """Who sets the pace of the round."""
        walk = [i for i in self.held(dev) if not self.look(dev, i)["rest"]]
        return P._txt(self.first(H, dev["occ"][min(walk, key=lambda i: self.look(dev, i)["e"])])) if walk else "nobody"

    def said(self, H, dev):
        """The walkers' talk as the panel lists it: who, and what it was about."""
        say = (getattr(H.devices, "say", None) or {}).get(dev["id"]) or ()
        return [{"who": P._txt(e.get("name")), "said": SAID.get(str(e.get("key")).split(".")[-1], "something low")} for e in list(say)[-8:]]

    def tokens(self, H, dev, a, ride):
        """The map of the track: where each of them is on it now."""
        out = []
        for i in self.held(dev):
            u = a / TAU * 6.0 + i
            out.append({"id": "t%d" % i, "e": "e%d" % (int(u) % 6), "t": round(u % 1.0, 2), "tone": 1 if i in ride else 0,
                        "label": P._txt(self.first(H, dev["occ"][i]))})
        return {"tok": out, "e": {}}

    # ------------------------------------------------------------------------------------------------ the verbs' effects
    def do_ease(self, H, hive, dev, slot, arg, by, conn):
        self.hold_pace(H, hive, dev)
        self.keep_ends(H, hive, dev)                                  # (a third rider stops the round for all of them)
        self.place(dev, slot)["rest"] = "care"
        self.bits(dev)
        H.devices.log(dev, "eased", name=self.first(H, dev["occ"][slot]))

    def do_bar(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev, slot)
        self.place(dev, slot)["bar"] = True
        self.bits(dev)

    def do_pad(self, H, hive, dev, slot, arg, by, conn):
        p = self.place(dev, slot)
        p["fit"] = max(p["fit"], clamp(f_(arg)))

    def do_salve(self, H, hive, dev, slot, arg, by, conn):
        self.place(dev, slot)["trip"] = 0.0

    def do_louvre(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["louvre"] = True
        H.devices.log(dev, "louvre")

    def do_lock(self, H, hive, dev, slot, arg, by, conn):
        self.keep_ends(H, hive, dev)
        dev["st"].update(on=False, w=0.0)
        dev.setdefault("proc", {})["locked"] = True

    def do_pin(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["pin"] = True

    def do_jam(self, H, hive, dev, slot, arg, by, conn):
        cx, cy, cz = self.centre(dev)
        fx(H, {"t": "fx", "kind": "hollow_jam", "pos": [round(cx, 2), cy + 4.0, round(cz, 2)]}, [cx, cy, cz])

    def do_miscount(self, H, hive, dev, slot, arg, by, conn):
        for i in self.held(dev):
            self.place(dev, i)["lap"] += 200.0                        # (five kilometres each: the count on the panel, and in the ledger's eyes)
        return P.Done("The lap wheel clicks round. By the hive's own count, they have all walked to the sea.")

    # ================================================================================================= the table
    controls = P.Controls(
        head=[W.gauge("pace", "The round", src="fn:v", lo=0, hi=1.1, unit="m/s", dec=2, marks=[(1.1, "no faster", 2)],
                      tip="How fast they walk. The slowest of them sets it, under the lever's mark.")],
        tabs={
            "held": [
                W.section("walk", "Her walk", [
                    W.meter("tone", "Her tone", src="fn:tone", lo=0, hi=1, marks=[(0.7, "steady without the bar", 0), (0.9, "it lets her go", 0)],
                            tip="What walking gives her legs. At 0.9 the hive takes her off the round."),
                    W.bars("paces", "Pace, of 1.1 m/s", items=[("own", "Her own", "fn:own"), ("hers", "Now", "fn:hers")], hi=1.1, scope="slot"),
                    W.meter("pull", "Pull on her cord", src="fn:pull", lo=0, hi=20, unit="kg", dec=1, marks=[(15, "the clutch slips", 2)], scope="slot"),
                    W.face("face", "Her face", src="fn:face", scope="slot"),
                    W.bones("legs", "Shins and feet", ["l_shin", "r_shin", "l_foot", "r_foot"], src="fn:legs", scope="slot")]),
                W.wave("gait", "Her steps", src="fn:gait", shape="breath", scope="slot"),
                W.curve("ahead", "Her tone, if she walks on", src="fn:tone_curve", xhi=4, yhi=1, xunit="h", marks=[(0.9, "enough", 0)], scope="slot"),
                W.readout("count", "Her count", rows=[("laps", "Laps", "fn:laps"), ("metres", "Metres", "fn:metres"), ("left", "Still to walk", "fn:left")], scope="slot"),
                W.note("word", "At this arm", src="fn:word", scope="slot"),
                W.lock("cuff"), W.seq("out"), W.phrases("speak"), W.phrases("tap"),
                W.list("talk", "The walkers' talk", cols=[("who", "Who"), ("said", "Said")], src="fn:said")],
            "machine": [
                W.flow("drive", "From shaft to step", src="fn:drive",
                       nodes=[{"id": "line", "label": "Line shaft", "x": 0, "y": 0.5, "kind": "bone"}, {"id": "clutch", "label": "Clutch", "x": 0.35, "y": 0.5, "kind": "bone"},
                              {"id": "arms", "label": "Arms", "x": 0.7, "y": 0.2, "kind": "bone"}, {"id": "cords", "label": "Cords", "x": 1.0, "y": 0.2, "kind": "gland"},
                              {"id": "kerb", "label": "Kerb", "x": 0.7, "y": 0.8, "kind": "bone"}],
                       edges=[{"id": "shaft", "a": "line", "b": "clutch", "res": "torque"}, {"id": "turn", "a": "clutch", "b": "arms", "res": "torque"},
                              {"id": "pull", "a": "arms", "b": "cords", "res": "torque"}, {"id": "ride", "a": "kerb", "b": "clutch", "res": "torque"}]),
                W.ring("ring", "The hub", n=6, src="fn:hub", tip="The six arms as they stand now. A pale one has let go: she sits."),
                W.lamp("clutch", "The clutch", {"engaged": ("Engaged", 0), "idle": ("Idle", 0), "slipped": ("Slipped", 1), "stalled": ("Stalled", 1),
                                                "ratcheted": ("Ratcheted", 1), "pinned out": ("Pin out", 2)}, src="fn:clutch"),
                W.meter("torque", "Line shaft", src="line.torque", lo=0, hi=1, marks=[(0.3, "the hub stops", 2)], tip="The Endless Stair turns this. Stop the stair and this stops."),
                W.strip("down", "Sitting down", n=3, src="fn:down", tip="With three of them down the hub is out of balance and its pawl drops."),
                W.series("pulls", "Pull, arm by arm", n=6, src="fn:pulls"), W.series("paces6", "Own pace, arm by arm", n=6, src="fn:paces"),
                W.spark("speed", "The round, the last minute", src="fn:v", n=60, hi=1.1),
                W.map("track", "Along the track", decks=[1], nodes=[{"id": "n%d" % i, "label": lab, "x": x, "y": y} for i, (lab, x, y) in enumerate(
                    (("Gate", 1, 0), ("Window", 2, 0.5), ("East", 2, 1.5), ("Far gate", 1, 2), ("West", 0, 1.5), ("Wall", 0, 0.5)))],
                    edges=[{"id": "e%d" % i, "a": "n%d" % i, "b": "n%d" % ((i + 1) % 6)} for i in range(6)], src="fn:round"),
                W.readout("who", "The round's keeping", rows=[("sets", "Who sets the pace", "fn:sets"), ("slips", "Times it slipped", "fn:slips")]),
                W.dial("pace"),
                W.lamp("sky", "The shaft", {"day": ("Daylight", 0), "night": ("Night", 0), "rain": ("Rain on the grate", 0), "snow": ("Snow on the grate", 0)}, src="fn:light"),
                W.meter("light", "Light on the track", src="fn:sky", lo=0, hi=1), W.lock("shutter")]},
        dials=[Dial("pace", "Pace lever", unit="m/s", hive=PACE, lim=0.3, step=0.05, dir=-1, apply="scale_session",
                    tip="The most the round will ask. A Wright's service puts it back; nobody is held longer for it.")],
        verbs=[
            Verb("ease", "care", on="slot", label="Ease her down", when=lambda c: "She is resting." if c.v["resting"] else None,
                 tip="Her arm lets go and she sits on the kerb. With three down, the round stops."),
            Verb("bar", "care", on="slot", label="Rest her at the bar",
                 when=lambda c: "She is resting." if c.v["resting"] else "The bar is down." if c.v["bar"] else None),
            Verb("pad", "care", on="slot", label="Set her cuff's pad true"),
            Verb("salve", "care", on="slot", label="Cool her feet", draws={"gel": 0.2}, cap_gh=2),
            Verb("louvre", "care", label="Open the shaft's shutters", when=lambda c: "They stand open." if c.v["louvre"] else None),
            Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", arg=ArgSpec.keys("help", "hold", "name", "look", "breathe")),
            Verb("tap", "care", on="slot", label="Tap on the kerb", fx="tap", arg=ArgSpec.keys("hope", "together", "wait")),
            Verb("lock", "release", label="Lock the hub's ratchet", when=lambda c: "It is locked." if c.v["locked"] else None),
            Verb("pin", "release", label="Pull the clutch pin", hold=1.0,
                 when=lambda c: "Lock the ratchet first." if not c.v["locked"] else "The pin is out." if c.v["pin"] else None),
            Verb("free", "release", on="slot", label="Open her cuff", fx="free", when=lambda c: None if c.v["pin"] else "Pull the clutch pin first."),
            Verb("all", "release", label="Open every cuff with the sigil", needs="sigil", hold=2.0, fx="free_all",
                 when=lambda c: "Nobody is cuffed here." if c.empty else None if c.v["pin"] else "Pull the clutch pin first."),
            Verb("jam", "sabotage", label="Jam the hub", trap=True, effect="jam", alarm=Alarm(now=0.10, found=0.05, noise=("bang", 0.8)),
                 when=lambda c: "It stands already." if c.v["halted"] else None),
            Verb("miscount", "sabotage", label="Turn on the lap wheel", hold=2.0, effect="stale:ledger", alarm=Alarm(found=0.05), cd=100.0,
                 when=lambda c: "Nobody's walk is on the wheel." if c.empty else None),
            Verb("cell", "loot", label="Prise a lumen cell from the kerb", gives=("lumen_cell", 1), hold=1.5)],
        seqs=[Seq("out", "release", on="slot", label="Free her", steps=[
            Step("lock", done=lambda v: v["locked"]),
            Step("pin", done=lambda v: v["pin"], ready=lambda v: v["locked"], why="Lock the ratchet first."),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["pin"], why="Pull the clutch pin first.")])],
        locks=[Lock("shutter", "timing", label="The shutters' catch", verb="louvre", found=0.0),
               Lock("cuff", "align", on="slot", label="The pad under her cuff", verb="pad", found=0.0)],
        override="Spring every cuff", overload=True, hive_verbs=("unjam", "restart", "retune"),
        slotmap={"layout": "ring6", "fields": [("tone", "Tone", "", "fn:tone"), ("energy", "Energy", "", "fn:energy")], "names": None},
        vit=("hr", "pain", "stress", "energy", "con"), states={"seated": ("they sit", 1), "ratchet": ("ratcheted", 1)},
        cos=[Cos("arms", "color", "Arm glow", "#9fe8b0"), Cos("haze", "range", "Shaft haze", 0.4, lo=0, hi=1, step=0.05)],
        presets={"Hive": {"arms": "#9fe8b0", "haze": 0.4}, "Dawn": {"arms": "#ffd8a0", "haze": 0.6}, "Clear": {"arms": "#c8f0ff", "haze": 0.1}},
        toll={"pace": "p.pace", "own": "fn:own", "tone": "fn:tone", "resting": "fn:resting"},
        logs={"stumble": "{name} stumbled: the boom stopped", "sit": "They sat down on the track together", "lap": "{name}: {n} laps",
              "down": "{name} sat down", "tired": "{name} can walk no more: her arm let go", "bar": "The bar came down for {name}", "eased": "{name} was eased down", "louvre": "The shaft's shutters stand open"},
        exposure=("energy",), procedure=("st.w",))


# what a line of the walkers' talk was about, for the panel's list (social.py's rumour keys)
SAID = {"door": "a door that stands open", "route": "a way out", "help": "that help is coming", "kin": "someone of hers held here",
        "strike": "when to sit down", "count": "the watchers' rounds"}


def _word(c):
    if not c.here:
        return "Nobody is at this arm."
    if c.p["rest"]:
        return "She sits on the kerb; her arm has let go and lifted."
    if c["pace"] <= 0:
        return "The boom stands."
    return "She walks at the bar, half her weight on it." if c.p["bar"] else "She walks; the cord hangs slack."


def _clutch(c):
    if c.pr.get("pin"):
        return "pinned out"
    if c.pr.get("locked"):
        return "ratcheted"
    if len(c["ride"]) >= STALL:
        return "stalled"
    if 0.0 <= c.H.now() - f_(c.pr.get("slip_t"), -1e9) < HALT_S:
        return "slipped"
    return "engaged" if c["pace"] > 0 else "idle"


def _light(c):
    w = c.k.weather(c.H, c.dev)
    return "night" if c["sky"] <= 0.05 else "day" if w == "clear" else w


def _drive(c):
    turn, n = round(c["pace"] / CAP, 2), len(c["ride"])
    return {"e": {"shaft": round(clamp(f_(ECO.level(c.hive, "torque", c.dev))), 2), "turn": turn, "pull": turn, "ride": round(n / float(STALL), 2)},
            "n": {"clutch": 2 if n >= STALL else 0}}


# name -> how it is read off the ring (c: Vals)
VALUES = {
    "pace": lambda c: c.k.speed(c.hive, c.dev, c.H.now()),            # (m/s along the track now, whole)
    "ride": lambda c: c.k.sitting(c.dev),
    "rate": lambda c: c["pace"] / PACE * (1.0 - c.p["will"]) if c.steps else 0.0,
    "locked": lambda c: bool(c.pr.get("locked")), "pin": lambda c: bool(c.pr.get("pin")), "louvre": lambda c: bool(c.pr.get("louvre")),
    "halted": lambda c: not ECO.running(c.dev), "resting": lambda c: bool(c.p["rest"]), "bar": lambda c: bool(c.p["bar"]),
    "tone": lambda c: round(clamp(c.tone), 3) if c.here else 0.0, "energy": lambda c: round(c.p["e"], 2),
    "own": lambda c: round(own_pace(c.p["e"]), 2) if c.here else 0.0, "v": lambda c: round(c["pace"], 2),
    "hers": lambda c: round(c["pace"], 2) if c.steps else 0.0, "laps": lambda c: round(c.p["lap"], 1),
    "pull": lambda c: c.k.pull(c.H, c.dev, c.slot, c["pace"]) if c.here else 0.0,
    "metres": lambda c: str(int(c.p["lap"] * TAU * R_WALK)), "slips": lambda c: str(int(f_(c.st.get("slip")))),
    "left": lambda c: T.held_words(c.k.left_h(c["tone"], c["rate"], c.p["bar"]) * GH) if c["rate"] > 0 else "she is not walking",
    "word": _word, "clutch": _clutch, "light": _light, "drive": _drive,
    "gait": lambda c: {"hz": round(c["pace"] * 0.75, 3) if c.steps else 0.0, "amp": 0.6 if c.steps and c["pace"] > 0 else 0.0, "ph0": 0.0},
    "tone_curve": lambda c: {"pts": [[i, round(walk_tone(c["tone"], c["rate"], c.p["bar"], i), 3)] for i in range(5)], "now": 0},
    "face": lambda c: {"brow": round(clamp(1.0 - c.p["e"]), 2), "eyes": 0.3 if c["pace"] > 0 else 0.6, "mouth": 0.4},
    "legs": lambda c: {k: {"knit": 1.0} for k in ("l_shin", "r_shin", "l_foot", "r_foot")},
    "said": lambda c: c.k.said(c.H, c.dev), "sets": lambda c: c.k.slowest(c.H, c.dev), "sky": lambda c: round(c.k.sky(c.H, c.dev), 2),
    "hub": lambda c: {"angle": round(f_(c.st.get("a")), 2), "cells": [0 if not o else 0.4 if i in c["ride"] else 1 for i, o in enumerate(c.occ)]},
    "down": lambda c: [1.0 if i < len(c["ride"]) else 0.0 for i in range(STALL)],
    "round": lambda c: c.k.tokens(c.H, c.dev, f_(c.st.get("a")), c["ride"]),
    "pulls": lambda c: {"cells": [round(clamp(c.k.pull(c.H, c.dev, i, c["pace"]) / 20.0), 2) if o else 0.0 for i, o in enumerate(c.occ)]},
    "paces": lambda c: {"cells": [round(own_pace(c.k.look(c.dev, i)["e"]) / CAP, 2) if o else 0.0 for i, o in enumerate(c.occ)]},
}
