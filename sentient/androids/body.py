"""The body of an android (used where a person's Body is: life/body.py).

Nothing in it bleeds, eats, sleeps or ages.  What it has instead:

  charge     the cell, 0..1.  About two and a half game days of walking about on a full one, weeks for a head on its own.  Low, it
             slows; empty, it goes dark where it stands and lies there, somebody, until it is charged.
  coolant    what runs in the lines.  A hole costs some at once and drips; run dry, the core heats, and heat clouds the mind.
  glitch     what a current leaves in the lattice: a stutter, limbs that lock, words that come out twice; past a point it falls and
             reboots.  A labor robot shakes a prod off; a nandroid does not - its porcelain rings, its ball joints let go.
  parts      harm belongs to the part it lands on (parts.py): it uses up that part's quality, and a limb that is used up comes off.
             A head used up goes dark and stays dark until a factory mends it; only the press at a recycler's ends one for good.

The interface is the human body's (parts, health, mobility, dexterity, hit, tick, sense, vitals...), so everything that looks at
a body - the brain, a fight, the snapshots, the inspector - works on this one.  Hunger, thirst, tiredness and the rest are always
satisfied; nobody comes to bandage it (bleeding() is nothing: a leak is a factory's business).
"""
import random

from ..core.rng import clamp
from ..life.body import Body, PARTS as HUMAN_PARTS, HIT_WEIGHTS
from . import SLOTS, LIMBS
from . import catalog as K
from . import parts as P

SLOT_OF = {"head": "head", "neck": "head", "chest": "torso", "abdomen": "torso", "pelvis": "torso", "back": "torso", "buttocks": "torso",
           "l_upper_arm": "l_arm", "l_forearm": "l_arm", "l_hand": "l_arm", "r_upper_arm": "r_arm", "r_forearm": "r_arm", "r_hand": "r_arm",
           "l_thigh": "l_leg", "l_shin": "l_leg", "l_foot": "l_leg", "r_thigh": "r_leg", "r_shin": "r_leg", "r_foot": "r_leg"}
# how much of a blow of each kind the shell takes (before the class's own brittleness), and how much coolant a hole of it costs
KIND = {"blunt": (0.9, 0.0), "fist": (0.5, 0.0), "fall": (1.0, 0.0), "cut": (0.4, 0.15), "chop": (0.95, 0.3), "pierce": (0.7, 0.5),
        "whip": (0.18, 0.0), "bite": (0.35, 0.05), "firearm": (1.0, 0.9), "bullet_lo": (1.0, 0.8), "bullet_hi": (1.25, 1.1),
        "pellet": (1.0, 0.7), "kinetic": (1.7, 1.4), "plasma": (1.2, 0.6), "burn": (0.6, 0.1), "shock": (0.12, 0.0), "cryo": (0.5, 0.2),
        "toxin": (0.7, 0.3), "neural": (0.05, 0.0)}
HARD = ("blunt", "fall", "fist", "chop", "kinetic")       # what breaks porcelain
_WEIGHT = tuple((s, {"head": 0.35, "torso": 0.3}.get(s, 0.0875)) for s in SLOTS)       # what each part counts for in health()


class AndroidBody(Body):
    def __init__(self, ad=None, **kw):
        super().__init__(mass=kw.get("mass", 60.0), height=kw.get("height", 1.7), fitness=0.6, sex=kw.get("sex", "f"), age=30.0, species="android")
        self.ad = ad or {}
        self.charge = 0.9
        self.coolant = 1.0
        self.leak = 0.0                # coolant a game hour, until it is seen to
        self.glitch = 0.0
        self.heat = 0.0                # 0 cool .. 1 the lattice shuts itself down
        self.reboot = 0.0              # seconds until it is back
        self.moved = 0.0
        self._mirror()

    # ------------------------------------------------------------------ parts
    def part(self, slot):
        ps = self.ad.get("parts")
        if not ps:
            return None
        if slot == "head" or slot == "torso":
            return ps.get(slot)
        t = ps.get("torso")
        on = t.get("on") if t else None
        return on.get(slot) if on else None

    def _mirror(self):
        """The nineteen places a blow can land on, as full as the part each belongs to (nothing there: 0)."""
        for k, v in HUMAN_PARTS.items():
            p = self.part(SLOT_OF[k])
            q = self.parts.setdefault(k, {"hp": v[0], "max": v[0], "bleed": 0.0, "frac": False, "pain": 0.0, "dressed": False, "infect": 0.0, "burn": 0.0})
            f = 0.0 if p is None or p["q"] <= 0 else (p["q"] - 1 + p.get("hp", 1.0)) / 5.0
            q["hp"] = q["max"] * f
            q["frac"] = bool(p is not None and p["q"] <= 1)
            q["bleed"] = 0.0

    def health(self):
        if not self.alive:
            return 0.0
        tot = w = 0.0
        ps = self.ad.get("parts") or {}
        torso = ps.get("torso")
        on = (torso.get("on") or {}) if torso else {}
        for s, k in _WEIGHT:
            p = on.get(s) if k == 0.0875 else ps.get(s)
            if p is None:
                if k == 0.0875 and torso is not None and P.takes(torso, s):
                    w += k                                         # (a limb that should be there and isn't)
                continue
            w += k
            tot += k * (0.0 if p["q"] <= 0 else (p["q"] - 1 + p.get("hp", 1.0)) / 5.0)
        return max(0.0, min(1.0, tot / max(0.01, w)))

    def bleeding(self):
        return 0.0

    def total_bleed(self):
        return 0.0

    def mobility(self):
        """What the legs (or the tracks) still give: 0 when it cannot shift itself at all."""
        if self.unconscious or not self.alive:
            return 0.0
        t = self.part("torso")
        if t is None:
            return 0.0
        lock = 1.0 - min(0.85, self.glitch * 0.9)
        low = 1.0 if self.charge > 0.18 else 0.45 + self.charge * 3.0
        if not P.has_legs(t):
            ch = K.chassis(t["c"], t["m"])
            return max(0.0, K.CLASS[t["c"]]["speed"] * (ch[1] if ch else 1.0) * P.factor(t) * lock * low)
        legs = [self.part("l_leg"), self.part("r_leg")]
        on = [p for p in legs if p is not None and p["q"] > 0]
        if len(on) == 2:
            a, b = on
            v = (K.CLASS[a["c"]]["speed"] * P.factor(a) + K.CLASS[b["c"]]["speed"] * P.factor(b)) / 2.0
            v *= 1.0 - 0.25 * abs(P.factor(a) - P.factor(b)) - (0.12 if a["c"] != b["c"] else 0.0)      # (a leg from somebody else)
        elif len(on) == 1:
            v = 0.42 * P.factor(on[0])                             # hopping
        else:
            arms = [p for p in (self.part("l_arm"), self.part("r_arm")) if p is not None and p["q"] > 0]
            v = 0.13 * len(arms)                                   # dragging itself along on its hands
        # a small frame under a heavy load, or a big one on thin legs
        load = P.mass(t) / max(20.0, 90.0 * sum(P.power(p) for p in on) + 26.0) if on else 1.0
        if load > 1.0:
            v /= min(2.2, load ** 0.7)
        return max(0.0, min(1.25, v * lock * low))

    def gait(self):
        """How it gets about: walk, hop, crawl, track - or None (it can't)."""
        t = self.part("torso")
        if t is None:
            return None
        if not P.has_legs(t):
            return "track" if t["q"] > 0 else None
        on = t.get("on") or {}
        l, r = on.get("l_leg"), on.get("r_leg")
        l, r = bool(l) and l.get("q", 0) > 0, bool(r) and r.get("q", 0) > 0
        if l and r:
            return "walk"
        if l or r:
            return "hop"
        l, r = on.get("l_arm"), on.get("r_arm")
        return "crawl" if (l and l.get("q", 0) > 0) or (r and r.get("q", 0) > 0) else None

    def dexterity(self):
        d = max([P.dex(self.part(s)) for s in ("l_arm", "r_arm") if self.part(s)] or [0.0])
        return max(0.05, d * (1.0 - self.glitch * 0.6) * 1.25)

    def strength(self):
        a = [P.power(self.part(s)) for s in ("l_arm", "r_arm")]
        return max(a) * 0.7 + min(a) * 0.3

    def hands(self):
        return sum(1 for s in ("l_arm", "r_arm") if (self.part(s) or {}).get("q", 0) > 0)

    # ------------------------------------------------------------------ harm
    def hit(self, part=None, dmg=10.0, dtype="blunt", source=None, rng=None, armor=0.0, now=None, face=0, u=None, v=None, ang=None,
            shk=None, bleed_k=1.0, stun=0.0, pen=0.0):
        """A blow.  The events are the ones the rest of the game knows (drop, knockdown, knockout, cry, death) and two of its
        own: "sever:<slot>" - that limb is off (hooks.after_hit lets it fall) - and "spark"."""
        rng = rng or random
        if not self.alive:
            return []
        if self.god:
            return super().hit(part, dmg, dtype, source, rng)
        if part not in SLOT_OF:
            r = rng.random() * sum(HIT_WEIGHTS.values())
            part = "chest"
            for k, w in HIT_WEIGHTS.items():
                r -= w
                if r <= 0:
                    part = k
                    break
        slot = SLOT_OF[part]
        if self.part(slot) is None:                                  # nothing there: it lands on what there is
            slot = "torso" if self.part("torso") is not None else "head"
            part = "chest" if slot == "torso" else "head"
        p = self.part(slot)
        stuff = K.CLASS[p["c"]]["stuff"]
        k, hole = KIND.get(dtype, (0.8, 0.2))
        harm = max(0.0, dmg * k * (stuff["brittle"] if dtype in HARD else 1.0) * (1.0 - armor * 0.7))
        ev = []
        lost = P.hurt(p, harm)
        if lost:
            ev.append("spark")
        if hole > 0 and slot != "head" and rng.random() < hole * min(1.0, dmg / 14.0):
            self.leak = min(2.5, self.leak + 0.12 * hole * stuff["leak"] * min(2.0, dmg / 10.0))
            self.coolant = max(0.0, self.coolant - 0.03 * stuff["leak"] * hole)
            ev.append("leak")
        react = "head_snap" if slot == "head" else "arm_hit" if "arm" in slot else "leg_hit" if "leg" in slot else "double" if part in ("abdomen", "pelvis") \
            else "flinch"
        sev = clamp(max(harm / max(6.0, P.hp_max(p) * 0.3), 0.08 + harm / 45.0))
        # ---- the current
        if dtype == "shock" or (shk or 0) > 0:
            jolt = clamp(float(shk if shk is not None else 0.45)) * K.CLASS[p["c"]]["stuff"]["shock"]
            head = K.CLASS[self.part("head")["c"]]["stuff"]["shock"] if self.part("head") else 1.0
            jolt = jolt * 0.6 + jolt * 0.4 * head
            self.glitch = clamp(self.glitch + jolt * 0.75)
            self.charge = max(0.0, self.charge - 0.03 * jolt)
            react, sev = "convulse", clamp(0.35 + jolt * 0.6)
            ev += ["spark", "cry"]
            if self.glitch > 0.45 and self.hands():
                ev.append("drop")
            if self.glitch > 0.62:
                ev.append("knockdown")
            if self.glitch > 0.92 and not self.immortal:
                self.reboot = max(self.reboot, rng.uniform(7.0, 16.0) * (0.6 + 0.4 * head))
                self.unconscious, self.consciousness = True, 0.0
                ev.append("knockout")
            # the ball joints of a refined unit let go under a hard current: a limb drops out of its socket (a fine piece of
            # engineering, the brochure says, that protects the shoulder)
            if p["c"] == "nandroid" and slot in LIMBS and jolt > 0.7 and rng.random() < 0.22 * jolt and not self.immortal:
                ev.append("sever:" + slot)
        elif dtype == "cryo":
            self.glitch = clamp(self.glitch + 0.12)
            react = "stiffen"
        elif dtype in ("burn", "plasma"):
            self.heat = clamp(self.heat + dmg / 90.0)
            react = "recoil"
        elif dtype in HARD and slot == "head" and harm > 9.0:
            self.glitch = clamp(self.glitch + min(0.5, harm / 45.0))
            if harm > 22.0 and rng.random() < 0.4 and not self.immortal:
                self.reboot = max(self.reboot, rng.uniform(4.0, 9.0))
                self.unconscious, self.consciousness = True, 0.0
                ev.append("knockout")
        if slot in ("l_leg", "r_leg") and (lost or harm > P.hp_max(p) * 0.22):
            ev.append("knockdown")
        if slot in ("l_arm", "r_arm") and (lost or part.endswith("hand") and harm > 3.0):
            ev.append("drop")
        # used up: a limb comes away with whatever still held it; a torso that is done lies where it is; a head...
        if p["q"] <= 0 and not self.immortal:
            if slot in LIMBS and "sever:" + slot not in ev:
                ev.append("sever:" + slot)
            elif slot == "head":
                self.unconscious, self.consciousness = True, 0.0         # (broken, not gone: dark until a factory opens it up)
                ev += ["knockout", "dark"]
        elif slot in LIMBS and p["q"] <= 1 and harm > P.hp_max(p) * 0.3 and rng.random() < 0.35 and not self.immortal and "sever:" + slot not in ev:
            ev.append("sever:" + slot)                               # (barely on as it was)
        if self.immortal:
            for s in SLOTS:
                if self.part(s) is not None and self.part(s)["q"] < 1:
                    self.part(s)["q"], self.part(s)["hp"] = 1, 0.5
            self.reboot, self.alive = 0.0, True
        if harm > 5.0 and "cry" not in ev and rng.random() < 0.5:
            ev.append("cry")
        self.pain = clamp(self.pain + sev * 0.5)
        self._mirror()
        self.sense(part, "pain", min(1.0, 0.15 + sev * 0.8), source, {"dtype": dtype, "slot": slot})
        self.last_react = {"r": react, "sev": round(sev, 3), "dt": dtype, "dmg": round(harm, 2), "arm": round(armor, 2)}
        return ev

    # ------------------------------------------------------------------ time
    def drain(self):
        """Charge a game hour: a head alone sips, a labor frame drinks."""
        t = self.part("torso")
        if t is None:
            return 0.0022
        return 0.0105 + 0.0055 * K.CLASS[t["c"]]["mass"] / 90.0 + 0.004 * (5 - min(5, max(0, t["q"])))

    def tick(self, dt, env=None, game_hours=None):
        if not self.alive:
            return []
        env = env or {}
        gh = game_hours if game_hours is not None else dt / 50.0
        ex = float(env.get("exertion", 0.0) or 0.0)
        ev = []
        was = self.unconscious
        off = bool(self.ad.get("off"))
        # everything a person has to see to is always seen to
        self.hunger = self.thirst = self.bladder = 0.0
        self.energy, self.stamina, self.breath, self.spo2 = 1.0, 1.0, 1.0, 98.0
        self.blood, self.nausea, self.bac, self.toxin, self.dehyd, self.starve = self.blood_max, 0.0, 0.0, 0.0, 0.0, 0.0
        self.cold_stress = self.shiver = self.heat_stress = self.adrenaline = 0.0
        self.collapsed = False
        if self.ad.get("wired"):
            self.charge = min(1.0, self.charge + 0.6 * gh)          # (in a machine with a line of its own, on a dock)
        elif not off:
            self.charge = max(0.0, self.charge - self.drain() * gh * (1.0 + ex * 2.2))
        # coolant and heat
        if self.leak > 0:
            self.coolant = max(0.0, self.coolant - self.leak * 0.05 * gh)
            self.leak = max(0.0, self.leak - 0.02 * gh)             # (lines crimp themselves, slowly)
        amb = float(env.get("temp_c", 18.0) or 18.0)
        want = clamp((ex * 0.35 + max(0.0, amb - 30.0) * 0.02 + 0.05) * (1.6 - self.coolant) + max(0.0, 0.25 - self.coolant) * 1.6)
        if self.ad.get("work_heat"):
            want = clamp(want + float(self.ad["work_heat"]))         # (thinking for a living: machines.py)
        self.heat += (want - self.heat) * min(1.0, gh * 1.5 + dt * 0.002)
        self.temp = 37.0 + self.heat * 45.0
        wet = float(env.get("wet", 0.0) or 0.0)
        ps = self.ad.get("parts") or {}
        t, head = ps.get("torso"), ps.get("head")
        if wet > 0.4 and t is not None and t["q"] <= 2:
            self.glitch = clamp(self.glitch + 0.02 * gh * wet * (3 - t["q"]) * 10.0 * 0.1)   # rain through the seams
        self.glitch = max(0.08 if head and head.get("q", 5) <= 1 else 0.0, self.glitch - dt * 0.03)
        self.pain = max(0.0, self.pain - dt * 0.03)
        floor = 0.0
        if t is not None:
            if t["q"] <= 1:
                floor += 0.06                                      # (what is left of a wrecked limb still reports in)
            on = t.get("on")
            if on:
                for s in LIMBS:
                    p = on.get(s)
                    if p is not None and p["q"] <= 1:
                        floor += 0.06
        self.pain = max(self.pain, min(0.3, floor))
        self.hygiene = max(0.0, self.hygiene - 0.004 * gh * (1.0 + ex))
        if self.effects:
            self.effects = [e for e in self.effects if self._run(e, dt)]
        # awake?
        if self.reboot > 0:
            self.reboot = max(0.0, self.reboot - dt)
        broken = not head or head.get("q", 0) <= 0                    # (nobody home until it is mended - but not nobody)
        dark = off or broken or self.charge <= 0.004 or self.reboot > 0 or self.heat > 0.97
        if self.immortal:
            dark, self.charge = off or broken, max(self.charge, 0.3)
        self.unconscious = dark
        self.consciousness = 0.0 if dark else clamp(1.0 - self.glitch * 0.45 - max(0.0, self.heat - 0.7) - (0.25 if self.charge < 0.06 else 0.0), 0.3, 1.0)
        if dark and not was:
            ev.append("faint")
        elif was and not dark:
            ev.append("wake")
        return ev

    @staticmethod
    def _run(e, dt):
        e[2] -= dt
        return e[2] > 0

    def full_heal(self):
        for s in SLOTS:
            p = self.part(s)
            if p is not None:
                p["q"], p["hp"] = 5, 1.0
        self.coolant, self.leak, self.glitch, self.heat, self.reboot, self.charge = 1.0, 0.0, 0.0, 0.0, 0.0, 1.0
        self.alive, self.cause_of_death, self.unconscious, self.consciousness = True, None, False, 1.0
        self.marks, self.pain = [], 0.0
        self._mirror()

    def heal(self, amount):
        pass

    def consume(self, food=None, potion=None, rng=None):
        return []

    def _check_death(self):
        """Nothing kills one but the press (works.py): a head at nothing is broken, dark until it is mended, and still somebody."""

    # ------------------------------------------------------------------
    def vitals(self):
        v = super().vitals()
        v.update({"android": True, "charge": round(self.charge, 3), "coolant": round(self.coolant, 2), "leak": round(self.leak, 2),
                  "glitch": round(self.glitch, 2), "heat": round(self.heat, 2), "reboot": round(self.reboot, 1), "gait": self.gait(),
                  "wounds": {}, "organs": {}})
        return v

    def to_json(self):
        d = super().to_json()
        d.pop("parts", None)                     # (they are the android's own: d["android"]["parts"])
        d.pop("organs", None)
        d.update({k: round(float(getattr(self, k)), 4) for k in ("charge", "coolant", "leak", "glitch", "heat", "reboot")})
        d["species"] = "android"
        return d

    @classmethod
    def load(cls, d, ad, **kw):
        b = cls(ad, **kw)
        for k, v in (d or {}).items():
            if k in ("parts", "organs", "ad", "species"):
                continue
            if v is not None or k in ("cause_of_death", "pregnant", "toxin_kind"):
                setattr(b, k, v)
        b.pregnant = None
        b._mirror()
        return b
