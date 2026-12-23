"""The Lithic Cocoon (docs/hollow.md "cocoon"): an upright back-shell of ribbed amber resin and chitin rooted to the
floor by tendrils, rising into two shoulder towers and a spine crowned with chitin spurs.  She stands against it in the
open, clothed, her face and her front free, held by bands of its resin grown out of the tracks on its flanks - low round
her hips, round her shins and round each upper arm.  The resin leaches calcium and minerals out of her bones, and over
the days crystal clusters bud from the shell's flanks, towers and crown and grow into geodes that a Wright cracks off:
large gems.

Rates are per game hour (GAME_HOUR = 50 clock seconds), applied in closed form over dtc / GAME_HOUR, so one
background step of a game day lands where a day of seconds does.

* Her bone.  med.bone falls 0.03 an hour while she is held, down to a floor of 0.6.  From sound bone it reaches the
  Cantor's 0.72 (rotation to a cradle) in about 9 hours and the floor in about 13.  n.body.bone follows med.bone
  (Body.hit: below 1 a blow or a fall breaks a bone more easily; Body.tick: it comes back by itself at about 0.05 a
  game day, faster in a Hush Cradle).
* Hypercalcaemia: the leached calcium in her blood, h = (1 - bone) / 0.25, capped at 1.
  - Nausea is held at least at 0.35 * h.
  - Thirst rises 0.03 * h an hour (the cocoon feeds her: it stays below FED_MAX).
  - Energy drains 0.012 * h an hour.
* The geodes.  st.grow rises from 0 to 1 over 48 game hours of a held woman: a third as fast once her bone is at the
  floor (little left to take), and not at all while it stands empty.  The growth is the shell's, so it carries over
  from one woman to the next.  st.cr, the crystal count 0..9, grows with it.
* crack(H, hive, dev, by=None) -> list of item dicts.  A Wright cracks ripe geodes (grow >= 0.5) off the shell: 1 + 3
  * (grow - 0.5) / 0.5 gems and a little luck (1 at 0.5, 4 at full growth), drawn from emerald, sapphire, ruby and
  diamond (existing item keys only).  Diamond's share grows with the growth, from 4 % to about 17 %.  The gems go to
  the hive's vaults (logistics.store), with fx hollow_crack {pos}; st.grow and st.cr go back to 0, hive stats geodes
  rise by the number of gems, and the woman held to the shell hears it: the "crack" event at her next tick.  Far
  from the player's sight a hive with a Wright cracks a fully grown cocoon by itself.
* ripe(dev) (a method, and a module-level shorthand for alien_mind): the shell's geodes are fully grown (grow >= 0.95) -
  what a Wright of the hive waits for before it cracks them (the background cracks a full shell, grow 1.0, by itself).
* Cut out (on_free, any way but the hive's own transfer): her bands are cut and the ripe geodes (grow >= 0.5) fall as
  item entities at the device's stand, free for whoever cut her out.
* needs_power False: the resin bands hold without power, and a power failure frees nobody from them.
* The panel (Cocoon.controls, CONTROLS 4.4.3).  Its way out has two steps: score the bands at her shins, hips and arms, then
  cut them through; the resin runs back into the cuts after SCORE_S.  "Slow the leach" (down to 0.3) slows what it takes
  of her bones and what it grows of them alike.  "Give her water" eases the thirst the leach gives her.  "Break off a
  ripe geode": one stone, a quarter of the growth.  "Sour the resin" (empty): the shell draws nothing and grows nothing
  until a Wright pours it again (restart(): the row's chore; unseen, three game hours later).
* The tile.  st {"grow", "cr"} (and "on" False while soured), snap {"grow", "cr"}.
"""
import random

from ..core import errors
from ..core.rng import clamp, hash64
from ..items import items as I
from ..life.memory import GAME_HOUR, GAME_DAY
from . import economy as ECO
from . import logistics as LG
from . import panel as P
from . import panel_text as T
from .devices import register, hive_hand, KINDS
from . import dev_basic
from .panel import Wd as W
from .dev_cradle import (OUT, OUT_BODY, BONE_FLOOR, f_, med_of, sm_med, drift, mirror, settle, fresher, since, stamp, unseen,
                         has_caste, wright_round, fx, shown, occupied)

LEACH = 0.03               # med.bone an hour while held ...
FLOOR = BONE_FLOOR         # ... down to this
HYPER_SPAN = 0.25          # bone lost by which the leached calcium is at its worst
NAUSEA = 0.35              # nausea held at least this at the worst
THIRST = 0.03              # thirst an hour at the worst
TIRE = 0.012               # energy an hour at the worst
GROW_H = 48.0              # game hours of a held woman: the geodes from nothing to full
STARVED = 1.0 / 3.0        # the pace once her bone is at the floor
RIPE = 0.5                 # a Wright cracks them from here
FULL = 0.95                # ... and waits for them to be grown this far (ripe)
MOVE_ON = 0.72             # med.bone the hive moves her on at (the row's exit)
SCORE_S = GAME_HOUR        # the resin runs back into scored bands after this
PRISED = 0.25              # the growth one geode broken off takes with it
DRINK = 0.3                # thirst a drink of water takes away ...
DRINK_CD = GAME_DAY        # ... once in this long (CONTROLS: twenty clock minutes)
CRACK_GEMS = (("gem_emerald", 4.0, 0.0), ("gem_sapphire", 4.0, 0.0), ("gem_ruby", 4.0, 0.0), ("gem_diamond", 0.5, 2.0))


def hyper(bone):
    """How much leached calcium she carries (0..1): the hypercalcaemia."""
    return clamp((1.0 - f_(bone, 1.0)) / HYPER_SPAN)


def geodes(dev, grow, rng=None):
    """The gems ripe geodes of this growth break into (a list of item dicts, one per gem kind, n gems)."""
    grow = clamp(f_(grow))
    if grow < RIPE:
        return []
    rng = rng or random.Random(hash64(dev.get("id"), "geode", int(dev.get("out", 0) or 0)))
    k = (grow - RIPE) / (1.0 - RIPE)
    count = 1 + int(3.0 * k + rng.random() * 0.999)
    count = min(4, count)
    pool = [(key, w + dw * k) for key, w, dw in CRACK_GEMS if key in I.ITEMS]
    if not pool:
        return []
    got = {}
    for _ in range(count):
        r = rng.random() * sum(w for _, w in pool)
        for key, w in pool:
            r -= w
            if r <= 0:
                break
        got[key] = got.get(key, 0) + 1
    return [I.make(key, n) for key, n in sorted(got.items())]


def stones(hive, items):
    """A cocoon's stones as a factory hive knows them (large: flagged geode - logistics.product); v1's as they were."""
    return [dict(it, geode=1) for it in items] if ECO.is_v2(hive) else items


def _lay_up(H, hive, dev, items):
    """The hive's own cracking puts its stones away: into the deck's gullet, for the goods post to carry up (a factory
    hive), or straight to the vaults (v1)."""
    try:
        if ECO.is_v2(hive):
            LG.gullet_put(hive, int(f_(dev.get("deck"), 1.0)), {"n": {}, "q": stones(hive, items)})
        elif getattr(H, "logi", None) is not None:
            H.logi.store(hive, items)
        else:
            H.deposit(hive, items, 0.0, why="geodes")
        return True
    except Exception:
        errors.report("a Hollow device: geodes to the vault", who=dev.get("id"))
        return False


@register
class Cocoon(dev_basic.Cocoon):
    med_drift = True
    needs_power = False        # the resin holds

    # -- the panel (CONTROLS 4.4.3) -----------------------------------------------------------------------------------
    controls = P.Controls(
        head=[W.gauge("grow", "Geodes", src="st.grow", lo=0, hi=1, dec=2,
                      marks=[(0.5, "worth cracking", 1), (0.95, "ripe", 1)], tip="Grown of what it takes from her bones.")],
        tabs={
            "held": [W.section("her", "What it takes of her", [
                        W.gauge("bone", "Bone", src="fn:bone", lo=0.6, hi=1.0, dec=2,
                                marks=[(0.72, "the hive moves her on", 1), (0.6, "as thin as it takes them", 2)], scope="slot"),
                        W.meter("nausea", "Nausea", src="fn:nausea", lo=0, hi=1, dec=2, scope="slot"),
                        W.meter("thirst", "Thirst", src="fn:thirst", lo=0, hi=1, dec=2, marks=[(0.6, "parched", 1)], scope="slot"),
                        W.readout("leach_r", "The leach", rows=[("lost", "Taken of her bone here", "fn:lost"),
                                                                 ("rate", "At this pace", "fn:per_day"),
                                                                 ("eta", "The hive moves her on", "fn:eta")], scope="slot")]),
                     W.lamp("bands", "The bands", {"whole": ("whole: hips, shins, upper arms", 1),
                                                   "scored": ("scored through", 0)}, src="fn:bands", scope="slot")],
            "machine": [W.lamp("resin", "Resin", {"whole": ("amber, and drawing", 1), "idle": ("amber, still", 0),
                                                  "soured": ("soured: grey", 0)}, src="fn:resin"),
                        W.readout("shell", "The shell", rows=[("cr", "Clusters on it", "st.cr"),
                                                               ("yield", "Cracked now", "fn:yield"),
                                                               ("ripe", "Ripe", "fn:ripe_in")]),
                        W.spark("grow_s", "Growth", src="st.grow", lo=0, hi=1, every=10)],
            "hive": [W.readout("rock", "Deep Rock's stones", rows=[("laid", "Laid up", "stock.geodes"),
                                                                     ("made", "Cracked so far", "fn:made")])]},
        dials=[P.Dial("leach", "Slow the leach", unit="x", hive=1.0, lim=0.3, step=0.05,
                      effect="Less of her bone, day by day; the geodes grow slower by as much.")],
        verbs=[
            P.Verb("water", "care", on="slot", label="Give her water", cd=DRINK_CD,
                   when=lambda c: None if (c.v["thirst"] or 0.0) > 0.02 else "She is not thirsty.",
                   tip="The calcium in her blood parches her."),
            P.Verb("score", "release", on="slot", label="Score the bands", hold=2.0,
                   when=lambda c: None if c.v["bands"] != "scored" else "They are scored through.",
                   tip="A deep cut in each of them: her shins, her hips, her arms. The resin runs back in an hour."),
            P.Verb("free", "release", on="slot", label="Cut the bands through", fx="free", hold=3.0,
                   when=lambda c: None if c.v["bands"] == "scored" else "Score the bands first."),
            P.Verb("geode", "loot", label="Break off a ripe geode", effect="take:gem:1", alarm=P.Alarm(found=0.03, why="noise"),
                   when=lambda c: None if c.v["ripe"] else "Nothing is ripe."),
            P.Verb("sour", "sabotage", label="Sour the resin", needs="empty", effect="stop",
                   alarm=P.Alarm(found=0.03, why="noise"),
                   when=lambda c: None if not c.v["soured"] else "It is sour already.",
                   tip="It goes grey and takes nothing of anyone, until a Wright pours it again.")],
        seqs=[P.Seq("out", "release", on="slot", label="Cut her out", steps=[
            P.Step("score", done=lambda v: v["bands"] == "scored"),
            P.Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["bands"] == "scored",
                   why="Score the bands first.")])],
        cos=[P.Cos("amber", "color", "Resin hue", "#e8a040")],
        presets={"Hive": {"amber": "#e8a040"}, "Honey": {"amber": "#f0c060"}},
        logs={"crack": "Geodes cracked off the shell: {n}", "scored": "The bands round {name} were cut half through",
              "water": "{name} was given water", "prised": "A ripe stone was broken off a shell",
              "soured": "A shell's resin went sour", "poured": "A shell was poured again"},
        states={"soured": ("soured", 2), "scored": ("bands scored", 1), "ripe": ("ripe", 0)},
        exposure=("bone", "nausea"), procedure=("st.on",), hive_verbs=("restart",))

    def lamp(self, H, hive, dev):
        if dev.get("broken") or dev.get("fault"):
            return None
        return "soured" if self.soured(dev) else "scored" if self.scored(dev, H.now()) else "ripe" if self.ripe(dev) else None

    def soured(self, dev):
        return (dev.get("st") or {}).get("on") is False

    def pace(self, dev):
        """What the resin draws of her now, of the hive's own rate: the dial's, and nothing once it is soured."""
        return 0.0 if self.soured(dev) or dev.get("broken") else P.dial(dev, "leach")

    def scored(self, dev, now):
        """Are the bands round the woman in it scored through (the resin runs back after SCORE_S)?"""
        p = (dev.get("proc") or {}).get("scored")
        return isinstance(p, dict) and p.get("nid") in (dev.get("occ") or ()) and bool(p.get("nid")) \
            and 0.0 <= f_(now) - f_(p.get("t")) < SCORE_S

    def _bone(self, n, sm):
        return n.body.bone_density() if n is not None else clamp(f_(((sm or {}).get("med") or {}).get("bone"), 1.0), FLOOR, 1.0)

    def exposure(self, H, hive, dev, slot, n, sm):
        """What the leach takes of her bones over her horizon, and the sickness it brings her to by its end."""
        bone = self._bone(n, sm)
        left = max(FLOOR, bone - LEACH * self.pace(dev) * P.span_s(H, hive, dev, slot, self, n, sm) / GAME_HOUR)
        return {"bone": max(0.0, bone - left), "nausea": NAUSEA * hyper(left) if self.pace(dev) > 0 else 0.0}

    def vals(self, H, hive, dev, slot, n, sm):
        now = H.now()
        st = dev.get("st") or {}
        grow = clamp(f_(st.get("grow")))
        k = self.pace(dev)
        held = n is not None or bool(sm)
        few = 0 if grow < RIPE else 1 + int(3.0 * (grow - RIPE) / (1.0 - RIPE))
        out = {"soured": self.soured(dev), "ripe": grow >= FULL, "leach": P.dial(dev, "leach"), "bone": None, "bone_rate": 0.0,
               "nausea": None, "thirst": None, "lost": None, "per_day": None, "eta": None, "bands": None, "now": now,
               "resin": "soured" if self.soured(dev) else "whole" if any(dev.get("occ") or ()) else "idle",
               "yield": "nothing worth a chisel" if not few else "%d or %d large stones" % (few, few + 1) if few < 4 else
               "4 large stones", "made": int(f_((hive.get("stats") or {}).get("geodes")))}
        out["ripe_in"] = "now" if grow >= FULL else "when someone stands in it"
        if held:
            bone = self._bone(n, sm)
            rate = LEACH * k
            out.update({"bone": round(bone, 3), "bone_rate": LEACH if k > 0 else 0.0,
                        "bands": "scored" if self.scored(dev, now) else "whole",
                        "per_day": "%.0f %% of it a day" % (100.0 * rate * 24.0) if rate > 0 and bone > FLOOR + 1e-6 else "nothing",
                        "nausea": round(clamp(n.body.nausea), 3) if n is not None else round(NAUSEA * hyper(bone), 3),
                        "thirst": round(clamp(n.body.thirst), 3) if n is not None else None})
            b0 = self._came_with(dev, n, sm)
            out["lost"] = "%.1f %%" % (100.0 * max(0.0, b0 - bone)) if b0 is not None else None
            if bone <= MOVE_ON:
                out["eta"] = "now"
            elif rate > 0:
                out["eta"] = "in about %s" % T.held_words((bone - MOVE_ON) / rate * GAME_HOUR)
            else:
                out["eta"] = "when it is poured again"
            if grow < FULL and k > 0:
                full = clamp((bone - FLOOR) / rate, 0.0, 1e6)
                need = (FULL - grow) * GROW_H / k
                out["ripe_in"] = "in about %s" % T.held_words((need if need <= full else full + (need - full) / STARVED) * GAME_HOUR)
            elif k <= 0:
                out["ripe_in"] = "never, soured"
        return out

    def _came_with(self, dev, n, sm):
        """Her bone as she was put in this shell (dev.proc.bone0), or None."""
        p = (dev.get("proc") or {}).get("bone0")
        nid = n.id if n is not None else next((o for o in dev.get("occ") or () if o), None)
        return f_(p.get("v"), None) if isinstance(p, dict) and p.get("nid") == nid else None

    def _mark0(self, dev, nid, bone):
        p = dev.setdefault("proc", {})
        if not isinstance(p.get("bone0"), dict) or p["bone0"].get("nid") != nid:
            p["bone0"] = {"nid": nid, "v": round(f_(bone, 1.0), 4)}

    def do_water(self, H, hive, dev, slot, arg, by, conn):
        n = H.s.npcs.active.get(dev["occ"][slot])
        if n is None:
            return False
        n.body.thirst = max(0.0, n.body.thirst - DRINK)
        P.logged(H, dev, "water", 0, name=P.first_name(n))
        return None

    def do_score(self, H, hive, dev, slot, arg, by, conn):
        nid = dev["occ"][slot]
        dev.setdefault("proc", {})["scored"] = {"nid": nid, "t": round(H.now(), 1)}
        P.logged(H, dev, "scored", 1, name=P.first_name(H.s.npcs.active.get(nid) or H.s.npcs.index.get(nid)))
        return None

    def do_geode(self, H, hive, dev, slot, arg, by, conn):
        st = dev.setdefault("st", {})
        got = geodes(dev, st.get("grow"))
        if not got or clamp(f_(st.get("grow"))) < FULL:
            return False
        dev["out"] = int(dev.get("out", 0) or 0) + 1
        st["grow"] = round(max(0.0, clamp(f_(st.get("grow"))) - PRISED), 6)
        st["cr"] = min(9, int(st["grow"] * 10))
        self._heard(H, dev)
        P.logged(H, dev, "prised", 1)
        return P.Done(items=stones(hive, [dict(got[0], n=1)]))

    def do_sour(self, H, hive, dev, slot, arg, by, conn):
        dev.setdefault("proc", {})["halt_t"] = round(H.now(), 1)
        dev.setdefault("st", {})["on"] = False
        P.logged(H, dev, "soured", 1)
        return None

    def restart(self, H, hive, dev, by=None, push=True):
        """A Wright of the hive pours a soured shell again; never the player (devices.hive_hand).  True if it was."""
        try:
            if (dev or {}).get("kind") != "cocoon" or not hive_hand(H, hive, by) or dev.get("broken") or not self.soured(dev):
                return False
            dev.setdefault("proc", {}).pop("halt_t", None)
            ECO.resume(dev, by, hive)
            P.logged(H, dev, "poured", 1)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("a Hollow device: pouring a shell", who=(dev or {}).get("id"))
            return False

    def st0(self, dev):
        return {"grow": 0.0, "cr": 0}

    # -- an occupant in the world -------------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        since(dev, slot, n.id, f_(ah.get("t", now), now))
        mirror(n, med_of(n), now)
        self._mark0(dev, n.id, n.body.bone_density())

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        if not n.alive or not n.d.get("ahold"):
            return []
        med = med_of(n)
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        b = n.body
        h = max(0.0, f_(dtc)) / GAME_HOUR
        self._mark0(dev, n.id, b.bone_density())
        k = self.pace(dev)
        if k > 0:
            b.bone = max(FLOOR, b.bone_density() - LEACH * k * h)     # (the body's own slow mending is outrun by the resin)
        x = hyper(b.bone_density()) if k > 0 else 0.0
        if x > 0:
            b.nausea = max(b.nausea, NAUSEA * x)
            b.thirst = min(1.0, b.thirst + THIRST * x * h)
            b.energy = max(0.0, b.energy - TIRE * x * h)
        drift(med, h, OUT_BODY)
        mirror(n, med, now)
        evs = []
        if ah.pop("crack_ev", None):
            evs.append("crack")
        return evs

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Eased (the vital floor: her body is failing): the resin draws nothing from her bones (the body mends them at its
        own pace); her med drifts back as anywhere."""
        if not n.alive or not n.d.get("ahold"):
            return []
        med = med_of(n)
        if fresher(H, n, med):
            settle(H, n, now, now - f_(ah.get("last", now), now))
        drift(med, max(0.0, f_(dtc)) / GAME_HOUR, OUT_BODY)
        mirror(n, med, now)
        return []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        med = settle(H, n, now, dtc, regen=True)
        b = n.body
        x = hyper(med.get("bone", 1.0)) if self.pace(dev) > 0 else 0.0
        if x > 0:
            b.nausea = max(b.nausea, NAUSEA * x)
            b.energy = max(0.0, b.energy - TIRE * x * max(0.0, f_(dtc)) / GAME_HOUR)

    # -- an occupant out of the world ---------------------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        med = sm_med(sm)
        since(dev, slot, nid, now)
        h = max(0.0, f_(dtc)) / GAME_HOUR
        k = self.pace(dev)
        self._mark0(dev, nid, med.get("bone"))
        if k > 0:
            med["bone"] = round(max(FLOOR, min(1.0, f_(med.get("bone"), 1.0)) - LEACH * k * h), 6)
        drift(med, h, OUT_BODY if k > 0 else OUT)  # (no mending of the bone in the resin while it draws)
        stamp(med, now)

    # -- the shell ----------------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        occ = occupied(dev)
        grow = clamp(f_(st.get("grow")))
        if self.soured(dev) and wright_round(H, hive, dev, now):
            self.restart(H, hive, dev, "hive", push=False)
        k = self.pace(dev)
        if occ and grow < 1.0 and k > 0:
            bones = []
            for _, nid in occ:
                n = H.s.npcs.active.get(nid)
                if n is not None:
                    bones.append(n.body.bone_density())
                else:
                    bones.append(f_(((H.s.npcs.index.get(nid) or {}).get("med") or {}).get("bone"), 1.0))
            h = max(0.0, f_(dtc)) / GAME_HOUR
            # full pace while there is bone to take (it reaches the floor partway through a long step), a third after
            full = clamp((max(bones) - FLOOR - 0.01) / (LEACH * k), 0.0, h)
            grow = min(1.0, grow + (full + (h - full) * STARVED) * k / GROW_H)
        st["grow"] = round(grow, 6)
        st["cr"] = min(9, int(grow * 10))
        if grow >= 1.0 and unseen(H, dev) and has_caste(H, hive, "wright"):
            self.crack(H, hive, dev, None, push=False)        # nobody watching: a Wright comes round with its tools
        return shown(dev, {"grow": 0.02, "cr": 0})

    def ripe(self, dev):
        """Are the shell's geodes fully grown - what a Wright of the hive waits for before it cracks them?"""
        try:
            return clamp(f_(((dev or {}).get("st") or {}).get("grow"))) >= FULL
        except Exception:
            return False

    def crack(self, H, hive, dev, by=None, push=True):
        """A Wright cracks the ripe geodes off the shell (grow >= 0.5): the gems to the hive's vaults.  Returns them
        (a list of item dicts; [] when nothing is ripe)."""
        try:
            st = dev.setdefault("st", {})
            items = geodes(dev, st.get("grow"))
            if not items:
                return []
            dev["out"] = int(dev.get("out", 0) or 0) + 1
            _lay_up(H, hive, dev, items)
            n_gems = sum(int(it.get("n", 1)) for it in items)
            st["grow"] = 0.0
            st["cr"] = 0
            stats = hive.setdefault("stats", {})
            stats["geodes"] = int(stats.get("geodes", 0) or 0) + n_gems
            a = dev["a"]
            pos = [a[0] + 0.5, a[1] + 1.2, a[2] + 0.5]
            fx(H, {"t": "fx", "kind": "hollow_crack", "pos": pos}, pos)
            self._heard(H, dev)
            P.logged(H, dev, "crack", 1, n=n_gems)
            try:
                H.log("A Wright cracked %d geode%s off a cocoon in %s." % (n_gems, "" if n_gems == 1 else "s", hive.get("name", "a hive")),
                      hive.get("id"))
            except Exception:
                pass
            shown(dev, {"grow": 0.02, "cr": 0})
            if push:
                try:
                    H.devices.touch(dev, now=True)
                except Exception:
                    errors.report("a Hollow device: telling the browsers", who=dev.get("id"))
            return items
        except Exception:
            errors.report("a Hollow device: cracking geodes", who=dev.get("id"))
            return []

    def _heard(self, H, dev):
        """A crack in the shell at her back: she hears it at her next tick."""
        for _, nid in occupied(dev):
            n = H.s.npcs.active.get(nid)
            if n is not None and (n.d.get("ahold") or {}).get("dev") == dev.get("id"):
                n.d["ahold"]["crack_ev"] = True

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        for x in ("scored", "bone0"):
            (dev.get("proc") or {}).pop(x, None)
        ht = dev.get("held_t")
        if isinstance(ht, list) and 0 <= slot < len(ht):
            ht[slot] = None
        if how == "transfer":
            return                                    # (the hive eases her out: the bands draw back, the crystals stay whole)
        st = dev.setdefault("st", {})
        items = geodes(dev, st.get("grow"))
        if not items:
            return
        # cut free: the ripe geodes break away and fall at the foot of the shell
        dev["out"] = int(dev.get("out", 0) or 0) + 1
        st["grow"] = 0.0
        st["cr"] = 0
        if n is None and unseen(H, dev) and getattr(H, "logi", None) is not None and _lay_up(H, hive, dev, items):
            return                                   # (cut out far from anyone's sight: the hive gathers them up)
        s = dev.get("stand") or dev["a"]
        for it in stones(hive, items):
            for _ in range(int(it.get("n", 1))):
                try:
                    H.s.entities.drop(dict(it, n=1), (s[0] + 0.5, s[1] + 0.6, s[2] + 0.5),
                                      (random.uniform(-0.6, 0.6), 1.5, random.uniform(-0.6, 0.6)))
                except Exception:
                    errors.report("a Hollow device: geodes falling", who=dev.get("id"))
        a = dev["a"]
        pos = [a[0] + 0.5, a[1] + 1.2, a[2] + 0.5]
        fx(H, {"t": "fx", "kind": "hollow_crack", "pos": pos}, pos)

    def snap(self, H, dev, slot, n, ah):
        st = dev.get("st") or {}
        return {"grow": round(clamp(f_(st.get("grow"))), 2), "cr": int(f_(st.get("cr")))}


def ripe(dev):
    """Module-level shorthand for alien_mind: a Wright's look at a shell (Cocoon.ripe)."""
    k = KINDS.get("cocoon")
    return k.ripe(dev) if isinstance(k, Cocoon) else False
