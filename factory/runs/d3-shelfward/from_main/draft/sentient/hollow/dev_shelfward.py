"""The Shelf Ward Tier (docs/hollow-kinds/shelfward.md).  DRAFT of the first builder: written against the read APIs and the handbook's
proven demo (devkit/demo/server/dev_demo.py, demo/panel/dev_demo.py); compiled, never registered, never run in a hive.

  * Nothing holds her but a grille.  Every hour a woman spends moving winds the tier's mainspring by 0.004; an hour of a tier that keeps
    still lets it slip.  When the hive's power fails the springs hold the grilles, 0.1 of wind an hour; at nought every pawl lets go.
  * The spouts feed her from the hive's stock; dry spouts make her hungry and the tier loud.  Disquiet, foul air and warmth all ease
    toward what the tier is doing: closed forms, so one step of a day is a day of steps.
Every rate is the row's own.  Clock seconds everywhere; h = dtc / GAME_HOUR game hours.
"""
import math

from ..core.rng import clamp
from ..life.memory import GAME_HOUR
from . import economy as ECO
from . import kindspec as KS
from . import panel as P
from .dev_basic import from_spec
from .dev_cradle import f_, med_of, mirror, settle, fresher, sm_med, stamp
from .devices import Kind, register

ALL = 0x3FF                                        # ten grilles
WIND, SLIP, HOLD = 0.004, 0.02, 0.1                # a moving woman winds; a still tier slips; the wind a dark hour costs
FED, THIRSTY = 0.45, 0.05                          # fed kinds: hunger and thirst never past 0.45 here; dry: + this an hour
CARE_FED = 0.3
TAU_DQ, TAU_MIA, TAU_T = 0.5, 6.0, 0.35            # hours: how fast disquiet, the air and the floor's warmth follow
MOVING = ("pace", "knock", "whisper", "sing", "comfort")          # on her feet, or shifting on hers: the treadle takes it


def ease_to(v, want, h, tau):
    """v after h hours of easing toward want: exact for any step."""
    return want + (v - want) * math.exp(-h / tau)


@register
@from_spec
class ShelfWard(Kind):
    kind = "shelfward"

    # ---------------------------------------------------------------- the record
    def st0(self, dev):
        return {"g": 0, "w": 0.1, "sp": 0, "lamp": 0.25, "dq": 0.1, "bled": 0, "jam": 0, "clue": 0}

    def pr(self, dev):
        """What the tile does not say: the true numbers the rounded st values are drawn from."""
        p = dev.setdefault("proc", {})
        for k, v in (("w", 0.1), ("dq", 0.1), ("mia", 0.05), ("temp", 18.0), ("hung", {}), ("tum", {}), ("up", {})):
            p.setdefault(k, v)
        return p

    def body_at(self, dev, slot):
        """TODO check the signature and the frame against devices.Kind.body_at: half a metre inward of the niche's front cell,
        0.06 up on its ribbed floor, looking out (notes.md section 1)."""
        return super().body_at(dev, slot)

    # ---------------------------------------------------------------- the tier's hour, one place for both worlds
    def movers(self, H, hive, dev):
        """(women here, how many of them wind the spring): each mover less her `still`."""
        n = m = 0.0
        for slot, nid in enumerate(dev["occ"]):
            if nid is None:
                continue
            n += 1
            live = H.s.npcs.live.get(nid) if hasattr(H.s.npcs, "live") else None      # TODO the live-npc lookup other kinds use
            ah = getattr(live, "ahold", None) if live is not None else None
            still = KS.will(ah, "still", self.sp["mind"]["bg"]["still"])
            moving = 1.0 if ah is None else (1.0 if (ah.get("m") in MOVING) else 0.0)
            m += moving * (1.0 - still)
        return n, m

    def _wind(self, H, hive, dev, w, h):
        """The spring's wind after h hours of band as it is now, and the hour it ran out (None: it did not)."""
        if dev["st"].get("bled"):
            return 0.0, (0.0 if ECO.band(hive, dev) == "failed" else None)
        n, m = self.movers(H, hive, dev)
        if ECO.band(hive, dev) == "failed":
            rate = -HOLD                               # dark: nobody's steps keep up with ten grilles hanging on it
        elif n:
            rate = WIND * m - SLIP * (1.0 - m / n)
        else:
            return ease_to(w, 0.1, h, 24.0), None
        t = (w / -rate) if rate < 0 else None
        return clamp(w + rate * h, 0.0, 1.0), (t if t is not None and t <= h and rate == -HOLD else None)

    def _disquiet(self, H, hive, dev):
        """What the tier's noise is drawn toward: knocking, hunger, cold and foul air up; song, comfort and warmth down."""
        occ = [x for x in dev["occ"] if x is not None]
        if not occ:
            return 0.0
        pr, want = self.pr(dev), 0.1
        for slot, nid in enumerate(dev["occ"]):
            if nid is None:
                continue
            live = H.s.npcs.live.get(nid) if hasattr(H.s.npcs, "live") else None      # TODO as above
            ah = getattr(live, "ahold", None) if live is not None else None
            want += 0.1 * KS.will(ah, "knock", self.sp["mind"]["bg"]["knock"]) + 0.4 * max(0.0, self.hunger(H, dev, slot) - 0.45)
            want -= 0.04 if ah is not None and ah.get("m") in ("sing", "comfort", "rest") else 0.0
        return clamp(want + 0.25 * f_(pr["mia"]) + 0.05 * max(0.0, 18.0 - f_(pr["temp"], 18.0)), 0.0, 1.0)

    def work(self, H, hive, dev, dtc, now):
        """The tier itself, once a beat (or once for a whole absence): spring, spouts, warmth, air, noise.  True: the tile changed."""
        h, st, pr = dtc / GAME_HOUR, dev["st"], self.pr(dev)
        band = ECO.band(hive, dev)
        lit = band in ("full", "dim", "shed")
        w, ran = self._wind(H, hive, dev, f_(pr["w"]), h)
        pr["w"] = w
        if ran is not None:
            self.let_go(H, hive, dev, now - dtc + ran * GAME_HOUR)
        gel_ok = ECO.stock_of(hive, "gel") > 0.0 and ECO.level(hive, "water", dev) > 0.05
        st["sp"] = 1 if (lit and gel_ok) else 0
        warm = P.dial(dev, "lamp") or 18.0
        pr["temp"] = ease_to(f_(pr["temp"], 18.0), f_(warm, 18.0) if lit else 14.0, h, TAU_T)
        occ = sum(1 for x in dev["occ"] if x is not None)
        pr["mia"] = ease_to(f_(pr["mia"]), clamp(occ / 10.0 * (1.0 - self.hygiene(H, dev)), 0.0, 1.0), h, TAU_MIA)
        pr["dq"] = ease_to(f_(pr["dq"]), self._disquiet(H, hive, dev), h, TAU_DQ)
        return self.draw_tile(dev)

    def draw_tile(self, dev):
        st, pr = dev["st"], self.pr(dev)
        new = {"w": round(math.floor(f_(pr["w"]) * 10 + 1e-6) / 10.0, 1), "dq": round(f_(pr["dq"]), 1),
               "lamp": round(clamp((f_(pr["temp"], 18.0) - 14.0) / 8.0, 0.0, 1.0) * 4) / 4.0}
        changed = any(st.get(k) != v for k, v in new.items())
        st.update(new)
        return changed

    def let_go(self, H, hive, dev, when):
        """The spring is out and the power is gone: the pawls let go, all ten at once.  Nobody is put anywhere: the way is open."""
        dev["st"]["g"] = ALL
        self.log(dev, "open", "good")                   # TODO signature: devices.log(dev, key, tone, **params); fx at the anchor
        for slot, nid in enumerate(list(dev["occ"])):
            if nid is None:
                continue
            live = H.s.npcs.live.get(nid) if hasattr(H.s.npcs, "live") else None      # TODO
            if live is not None:
                H.devices.release(live, "power")
            else:
                H.devices.release_record(nid, "power")

    # ---------------------------------------------------------------- one woman
    def hunger(self, H, dev, slot):
        return f_(self.pr(dev)["hung"].get(str(slot)), 0.2)

    def hygiene(self, H, dev):
        """TODO the mean of her body's hygiene over the tier (live body, or the index mirror); 0.7 until it is wired."""
        return 0.7

    def _feed(self, dev, slot, h):
        row = self.pr(dev)["hung"]
        v = f_(row.get(str(slot)), 0.2)
        row[str(slot)] = min(FED, max(0.2, v - 0.1 * h)) if dev["st"].get("sp") else min(1.0, v + THIRSTY * h)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        med = med_of(n)
        if fresher(H, n, med):
            med = settle(H, n, now, now - f_(ah.get("last"), now))
        h = dtc / GAME_HOUR
        self._feed(dev, slot, h)
        if ah.get("m") not in ("pace", "knock"):        # keeping still she slackens; walking holds what she has
            med["tone"] = max(0.0, f_(med.get("tone"), 0.5) + self.sp["med"]["tone"]["in"] * h)
        mirror(n, med, now)
        return []

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med, h = sm_med(sm), dtc / GAME_HOUR
        self._feed(dev, slot, h)
        med["tone"] = max(0.0, f_(med.get("tone"), 0.5) + self.sp["med"]["tone"]["in"] * h * self.sp["mind"]["bg"]["still"])
        stamp(med, now)

    def exposure(self, H, hive, dev, slot, n, sm):
        pr, hun = self.pr(dev), self.hunger(H, dev, slot)
        out = {"cold": max(0.0, 18.0 - f_(pr["temp"], 18.0)) / 2.0, "hunger": max(0.0, hun - FED), "thirst": 0.0 if dev["st"].get("sp") else max(0.0, hun - FED)}
        return {k: round(v, 3) for k, v in out.items() if v > 0}

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        pr = self.pr(dev)
        pr["tum"].pop(str(slot), None)
        dev["st"]["g"] = int(dev["st"].get("g") or 0) | (1 << slot)

    # ---------------------------------------------------------------- her mind (c: her context, d: her drives)
    def scores(self, c, d, cm, now):
        near = 1.0 if c.fel else 0.0                    # TODO attribute names: captive_mind's context (notes of the summary)
        return {"rest": 0.35 + 0.5 * c.tired + 0.4 * c.night, "pace": 0.3 + 0.4 * c.will * (1 - c.tired),
                "knock": (0.25 + 0.5 * d.get("call", 0)) * near, "whisper": 0.3 * near + 0.2 * c.outgoing, "sing": 0.15 + 0.3 * c.night + 0.2 * c.cheerful,
                "comfort": 0.8 * near * c.kind * max([0.0] + [f[1] for f in ()]), "still": 0.6 * d.get("resist", 0) + 0.4 * c.boost, "despair": d.get("despair", 0)}

    # ---------------------------------------------------------------- the chores' hands (truthy, or a changed device: done)
    def chore_water(self, H, hive, dev, by=None):
        dev["st"]["sp"] = 1
        self.pr(dev)["hung"] = {k: min(0.3, f_(v)) for k, v in self.pr(dev)["hung"].items()}
        return True

    def chore_bowl(self, H, hive, dev, by=None, slot=None):
        self.pr(dev)["hung"][str(slot)] = 0.2
        return True

    def chore_crank(self, H, hive, dev, by=None):
        self.pr(dev)["crank"] = now = H.now()
        return bool(now)

    # ---------------------------------------------------------------- the visitor's hand (every one of these leaves her better off)
    def do_spouts(self, c):
        row = self.pr(c.dev)["hung"]
        for slot, nid in enumerate(c.dev["occ"]):
            if nid is not None:
                row[str(slot)] = min(CARE_FED, f_(row.get(str(slot)), CARE_FED))
        c.dev["st"]["sp"] = 1

    def do_jam_open(self, c):
        c.dev["st"]["jam"] = int(c.dev["st"].get("jam") or 0) | (1 << c.slot)
        c.dev["st"]["g"] = int(c.dev["st"].get("g") or 0) | (1 << c.slot)

    def do_bl_open(self, c):
        self.pr(c.dev)["housing"] = 1

    def do_bl_pawl(self, c):
        self.pr(c.dev)["w"] = 0.0
        c.dev["st"]["bled"] = 1

    def do_tumble(self, c):
        self.pr(c.dev)["tum"][str(c.slot)] = c.H.now()     # (per niche: panel.py's own lock state is per device, needs.md 1)

    controls = P.Controls(                              # CONTROLS 4.1.3
        head=[P.Wd.gauge("spring", "Mainspring", "pr.w", lo=0, hi=1, marks=[i / 10 for i in range(1, 10)])],
        tabs=[P.Tab("machine", [P.Wd.lamp("spouts", "Spouts", "st.sp"), P.Wd.gauge("lamp", "Floor lamps", "pr.temp", unit="C", lo=16, hi=24, marks=[18]),
                                P.Wd.meter("sap", "Grille lifts", "line.sap", marks=[0.25]), P.Wd.meter("disq", "Disquiet", "pr.dq"), P.Wd.meter("miasma", "Miasma", "pr.mia")]),
              P.Tab("held", [P.Wd.list("whisper", "Along the tier", "fn:whispers", cols=[("who", "Who"), ("what", "What")], max=8)])],
        dials=[P.Dial("lamp", "Floor lamps", unit="C", hive=18.0, lim=22.0, step=0.5, dir=1)],
        verbs=[
            P.Verb("spouts", "care", label="Open the spouts", draws={"gel": 0.4, "water": 0.4}, cap_gh=1, when=lambda c: None if not c.empty else "Nobody is here to drink."),
            P.Verb("jam_open", "sabotage", on="slot", label="Jam the grille open", alarm=P.Alarm(found=0.03),
                   when=lambda c: "Someone is in it: use the tumblers." if c.v["occ"] else ("It stands open already." if int(c.v["st.jam"] or 0) >> c.slot & 1 else None)),
            P.Verb("bl_open", "sabotage", label="Open the spring housing", hold=1.0, effect="(step)", when=lambda c: "It is open." if c.v["pr.housing"] else None),
            P.Verb("bl_pawl", "sabotage", label="Pull the pawl", hold=2.0, effect="line_zero:mainspring@dev:0", alarm=P.Alarm(found=0.05),
                   when=lambda c: "Open the housing first." if not c.v["pr.housing"] else ("The spring hangs loose already." if c.v["st.bled"] else None)),
            P.Verb("tumble", "release", on="slot", label="Turn the tumblers", arg=P.ArgSpec.glyphs(3, 6)),
            P.Verb("free", "release", on="slot", label="Raise the grille", fx="free", alarm=P.Alarm(now=0.35),
                   when=lambda c: None if (c.v["pr.tum"] or {}).get(str(c.slot)) else "Set the tumblers first."),
            P.Verb("sigil", "release", on="slot", label="Use the sigil", needs="sigil", hold=1.0, opens="grille"),
            P.Verb("open_tier", "release", label="Open the tier", needs="sigil", hold=3.0, fx="free_all", when=lambda c: "Nobody is held on this tier." if c.empty else None)],
        seqs=[P.Seq("out", "release", on="slot", label="Raise her grille", steps=[
                  P.Step("tumble", done=lambda v: bool((v["pr.tum"] or {}).get(str(v["slot"])))), P.Step("free", done=lambda v: v["occ"] is None)]),
              P.Seq("bleed", "sabotage", on="device", label="Bleed the springs", steps=[
                  P.Step("bl_open", done=lambda v: bool(v["pr.housing"])), P.Step("bl_pawl", done=lambda v: bool(v["st.bled"]))])],
        locks=[P.Lock("grille", "match", on="slot", label="Niche tumblers", n=3, k=6, verb="tumble", ok_text="Three clacks. The tumblers stand open.",
                      bad_text="A dry clack.", tries=3, lock_s=30.0, sigil="sigil")],
        slotmap={"layout": "tier10", "fields": [("hunger", "Hunger", "", "s.hung"), ("tone", "Limbs", "", "med.tone")]},
        cos=[P.Cos("hue", "color", "Floor-lamp hue", "#ffb36b")],
        presets={"Hive": {}, "Embers": {"lk_hue": "#ff7a3a"}, "Pale": {"lk_hue": "#e8e0c8"}},
        exposure=("cold", "hunger", "thirst"),
    )
