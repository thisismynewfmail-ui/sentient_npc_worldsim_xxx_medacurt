"""The Lumen Dynamo (docs/hollow.md "dynamo"; design 7.11): a great wheel of ribs and membrane that crowned walkers turn
step after step, its coil throwing green arcs into the hive's conduits.

Three walkers (slots); the wheel's spin (st.spin, rad/s) eases toward SPIN_PER for every walker on her feet, times the
wheel's setting (the panel's dial).  The hive's power is its turning: a v1 hive counts its walkers in quarters of a radian
(manager._hive_beat), a factory's ledger takes the wheel's own speed (eco_units).  Walking costs her: energy, thirst,
aching feet and med.strain; she stumbles more as she tires and collapses when there is nothing left (ah["spent"]: the
Cantor rotates her out once med.strain reaches its limit - spent, it climbs fast).

The panel (Dynamo.controls, CONTROLS 4.4.8).  Eased, the wheel turns slower: shorter steps, less strain, less power.  Its
brake runs it down smoothly (BRAKE_S) and holds it: nobody walks, nothing strains them, no power is made, until a Wright
of the hive lets it go (restart, its service; unseen, after dev_cradle.WRIGHT_S).  Each walker's way out is brake, crown,
free, and none of its steps leaves her worse; a jammed axle holds the drum as still as the brake does, so the way out
stays open on a jammed drum (audit F6).  Only the hive frees the axle or lets the brake go, and only once every walker
in the wheel wears a crown again: it never turns under a bare head, and no step of the player's ever starts it.

snap adds {"sp": step speed} for the browser's wheel gait: it runs down with the wheel.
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
from .devices import register, KINDS, hive_hand, ache, raise_alarm
from .dev_basic import Dynamo as _Dynamo
from .dev_cradle import f_, fx, stay, unstay, wright_round
from .dev_loom import crown_again, crowned, crowns_worn, halted, prise_crown
from .panel import Wd as W

SPIN_PER = 0.25        # rad/s for every walker on her feet
SPIN_TAU = 8.0         # clock seconds: how fast the wheel takes up a change
RIM = 2.4              # the wheel's radius (m): the rim's speed under her feet is spin * RIM
WALK_MS = 1.2          # a plain walking pace (m/s): sp 1.0
STRAIN_H = 0.07        # med.strain per game hour of walking ...
SPENT_X = 3.0          # ... this many times faster with nothing left (energy below LOW)
DRAIN_H = 0.06         # energy per game hour on top of the body's own exertion
DRAIN_FLOOR = 0.05
THIRST_H = 0.02        # thirst per game hour on top of the body's own
LOW = 0.15
COLLAPSE = 0.08        # energy: she drops (ah["spent"])
RISE = 0.35            # ... and is driven up again once she has this much back
BG_SPENT = 0.9         # out of the world a walker this strained is taken to hang in the wheel
STUMBLE_RT = 6.0       # real seconds at least between two stumbles (whatever the clock's speed)
LOG_RT = 60.0          # ... and between two stumbles of hers the log tells of
BRAKE_S = 3.0          # clock seconds: the brake's smooth stop ...
JAM_S = 2.0            # ... and a jammed axle's
RUNDOWN = 1.2          # a second: how a held wheel runs down (the browser's wheel eases by the same: KIND.dynamo.frame)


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


def held(dev):
    """Is the wheel held - its brake on, its axle jammed, or broken?"""
    return bool(halted(dev) or (dev.get("st") or {}).get("jam") or dev.get("broken") or (dev.get("proc") or {}).get("brake"))


def stopping(dev, now):
    """How far a held wheel's stop is along, 0..1 (1: it stands); None when nothing brought it to a stop."""
    b = (dev.get("proc") or {}).get("brake")
    if not isinstance(b, dict):
        return None
    t, d = f_(now) - f_(b.get("t"), -1e18), max(0.1, f_(b.get("d"), BRAKE_S))
    return t / d if 0.0 <= t < d else 1.0               # (a clock set back, an old record: it stopped long ago)


def spin_now(dev, now):
    """The wheel's turning this moment (rad/s): what st.spin says, or on its way down while it is braked."""
    p = stopping(dev, now)
    if p is not None:
        b = dev["proc"]["brake"]
        return 0.0 if p >= 1.0 else max(0.0, f_(b.get("s"))) * math.exp(-RUNDOWN * p * f_(b.get("d"), BRAKE_S))
    return 0.0 if held(dev) else max(0.0, f_((dev.get("st") or {}).get("spin")))


def stands(dev, now):
    """Does the wheel stand still now (held and run down, or nobody on her feet in it)?"""
    p = stopping(dev, now)
    return p >= 1.0 if p is not None else held(dev) or spin_now(dev, now) < 0.005


def _walking(H, dev, slot, nid):
    """Is the walker in this slot on her feet?"""
    mgr = H.s.npcs
    n = mgr.active.get(nid)
    if n is not None:
        ah = n.d.get("ahold") or {}
        return ah.get("dev") == dev["id"] and bool(ah.get("walking"))
    med = (mgr.index.get(nid) or {}).get("med") or {}
    return f_(med.get("strain")) < BG_SPENT


@register
class Dynamo(_Dynamo):
    describe = ("A great wheel of ribs and membrane; crowned walkers turn it step after step, and its coil powers the "
                "hive. Jam the axle and the wheel stops - and the hive's power with it.")
    harsh = {"on": "up", "jam": "down", "spin": "up"}   # (a player's verb may stop the wheel, never free it or speed it)

    # -- the panel (CONTROLS 4.4.8) -----------------------------------------------------------------------------------
    controls = P.Controls(
        head=[W.gauge("power", "Power", src="fn:power", lo=0, hi=1, dec=2, marks=[(1.0, "all the hive draws", 0)],
                      tip="How much of what the hive draws this one wheel makes.")],
        tabs={
            "held": [W.section("her", "What it takes of her", [
                        W.meter("strain", "Strain", src="med.strain", lo=0, hi=1, dec=2,
                                marks=[(0.6, "a factory hive rotates her", 1), (0.85, "as far as they take it", 2)],
                                tip="Her legs. It eases in days of rest."),
                        W.meter("energy", "Energy", src="fn:energy", lo=0, hi=1, dec=2,
                                marks=[(0.15, "her legs burn", 1), (0.08, "she drops", 2)], scope="slot"),
                        W.meter("grip", "Crown grip", src="fn:grip", lo=0, hi=1, dec=2,
                                tip="It slips as the hive's chord falters or its power fails.", scope="slot"),
                        W.readout("shift", "Her shift", rows=[("feet", "Her feet", "fn:feet"), ("steps", "Her pace", "fn:steps"),
                                                               ("eta", "They move her on", "fn:eta")], scope="slot")]),
                     W.wave("gait", "Her footfalls", src="fn:gait", shape="beat", scope="slot")],
            "machine": [W.readout("wheel", "Wheel", rows=[("turns", "Turns a minute", "fn:turns"),
                                                           ("going", "Walkers on their feet", "fn:going"),
                                                           ("held", "What holds it", "fn:held_by")]),
                        W.spark("spin_s", "Its turning", src="fn:spin", lo=0, hi=0.75, dec=2, every=1.0),
                        W.flow("way", "Where their walking goes",
                               nodes=[{"id": "wheel", "label": "the wheel", "x": 0.1, "y": 0.5},
                                      {"id": "coil", "label": "the coil", "x": 0.4, "y": 0.5},
                                      {"id": "trunk", "label": "the conduits", "x": 0.7, "y": 0.5},
                                      {"id": "hive", "label": "the hive", "x": 0.95, "y": 0.5}],
                               edges=[{"id": "e1", "a": "wheel", "b": "coil", "res": "torque"},
                                      {"id": "e2", "a": "coil", "b": "trunk", "res": "power"},
                                      {"id": "e3", "a": "trunk", "b": "hive", "res": "power"}], src="fn:way")],
            "hive": [W.readout("makers", "The hive's power", rows=[("mine", "This wheel makes", "fn:mine"),
                                                                     ("all", "All its makers together", "fn:all"),
                                                                     ("bank", "Banked", "fn:bank")])]},
        slotmap={"layout": "row3", "names": ["Left tread", "Middle tread", "Right tread"],
                 "fields": [("strain", "Strain", "strain", "med.strain"), ("energy", "Energy", "energy", "fn:energy"),
                            ("feet", "On her feet", "", "fn:afoot")]},
        dials=[P.Dial("pace", "Ease the wheel", unit="x", hive=1.0, lim=0.4, step=0.05,
                      effect="Shorter steps for all of them, less strain, and less power by as much.",
                      tip="The hive drives it at 1. A Wright's service puts it back.")],
        verbs=[
            P.Verb("brake", "release", label="Brake the wheel", effect="stop",
                   when=lambda c: ("It is running down." if c.v["braking"] else "The wheel is still." if c.v["stands"]
                                   else None),
                   tip="It runs down and stands, for all of them, until a Wright lets it go."),
            P.Verb("crown", "release", on="slot", label="Prise the crown off", hold=2.0,
                   when=lambda c: ("Brake the wheel first." if not c.v["stands"] else None if c.v["crowned"]
                                   else "Her head is bare."),
                   tip="With the wheel still it lets go of her without a fight. It is yours then, and dead."),
            P.Verb("free", "release", on="slot", label="Step her off the wheel", fx="free",
                   when=lambda c: ("Brake the wheel first." if not c.v["stands"] else "Prise the crown off first."
                                   if c.v["crowned"] else None)),
            P.Verb("jam", "sabotage", label="Jam the axle", effect="jam",
                   alarm=P.Alarm(now=0.1, why="noise", noise=("bang", 0.85)),
                   when=lambda c: "The axle is already jammed." if c.v["jammed"] else None,
                   tip="The wheel grinds to a stop, and the hive's power with it, until a Wright frees the axle. "
                       "They can still be let out.")],
        seqs=[P.Seq("out", "release", on="slot", label="Free her", steps=[
            P.Step("brake", done=lambda v: bool(v["stands"]), run=lambda v: bool(v["braking"]), prog=lambda v: v["brake_p"]),
            P.Step("crown", done=lambda v: not v["crowned"], ready=lambda v: bool(v["stands"]), why="Brake the wheel first."),
            P.Step("free", done=lambda v: v["occ"] is None, ready=lambda v: bool(v["stands"]) and not v["crowned"],
                   why="Prise the crown off first.")])],
        override="Spring her off", overload=True,
        cos=[P.Cos("coil", "color", "Coil glow", HOLLOW_GREEN)],
        presets={"Hive": {"coil": HOLLOW_GREEN}, "Cold arc": {"coil": "#9fd8ff"}},
        logs={"stumble": "{name} stumbled", "dropped": "{name} dropped on the tread", "rose": "{name} was driven up again",
              "braked": "The wheel was braked", "jam": "The axle jammed", "again": "The wheel was let go",
              "mended": "The axle was freed", "bare": "The crown came off {name}"},
        states={"braking": ("running down", 1), "braked": ("braked", 1)},
        exposure=("strain", "energy"), procedure=("st.spin",), hive_verbs=("restart", "unjam", "retune"))

    def lamp(self, H, hive, dev):
        if dev.get("broken") or dev.get("fault") or dev.get("jam") or (dev.get("st") or {}).get("jam"):
            return None
        p = stopping(dev, H.now())
        return None if p is None else "braking" if p < 1.0 else "braked"

    def _hers(self, n, sm):
        """(strain, energy, can she walk, is there nothing left in her) - her energy is known in the world only."""
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        strain = clamp(f_(med.get("strain")))
        if n is None:
            return strain, None, strain < BG_SPENT, False
        b = n.body
        spent = bool((n.d.get("ahold") or {}).get("spent")) or b.energy < COLLAPSE
        down = bool(b.unconscious or b.collapsed) or spent
        return strain, clamp(f_(b.energy)), not down, down or b.energy < LOW

    def exposure(self, H, hive, dev, slot, n, sm):
        """What the hours ahead (to a game hour, or her shift's end) put on her legs and take of her strength."""
        if held(dev):
            return {"strain": 0.0, "energy": 0.0}
        strain, e, walks, low = self._hers(n, sm)
        pace = P.dial(dev, "pace")
        h = P.span_s(H, hive, dev, slot, self, n, sm) / GAME_HOUR
        if n is None:
            return {"strain": min(1.0 - strain, STRAIN_H * pace * h), "energy": 0.0}
        fresh = 0.0 if low or not walks else min(h, max(0.0, e - LOW) / (DRAIN_H * pace))     # (then she walks on spent)
        return {"strain": min(1.0 - strain, STRAIN_H * pace * (fresh + SPENT_X * (h - fresh))),
                "energy": min(DRAIN_H * pace * h, max(0.0, e - COLLAPSE)) if walks else 0.0}

    def power(self, H, hive, dev):
        """(what this wheel makes now, what all the hive's makers make, what the hive draws), in the ledger's own units."""
        now = H.now()
        made = ((ECO.row("dynamo") or {}).get("makes") or {}).get("power", 0.35)
        if ECO.is_v2(hive):
            pw = hive["eco"]["power"]
            mine = made * ECO.workers(H, hive, dev, ECO.row("dynamo"), "power", ECO.occ_of(H, dev)) * (
                spin_now(dev, now) / max(1e-6, f_((dev.get("st") or {}).get("spin"))) if (dev.get("proc") or {}).get("brake")
                else 1.0)
            return mine, f_(pw.get("gen")), sum(f_(x) for x in pw.get("need") or ())
        mine, gen, need = made * self._steps(dev, now), 0.0, 0.02
        for d in (hive.get("devices") or {}).values():
            k = KINDS.get(d.get("kind")) if isinstance(d, dict) else None
            here = sum(1 for o in d.get("occ") or () if o) if k is not None else 0
            if not here:
                continue
            gen += made * self._steps(d, now) if d["kind"] == "dynamo" else 0.0
            need += f_(getattr(k, "draw", 0.0)) * here
        return mine, gen, need

    def _steps(self, dev, now):
        """The walkers a v1 hive counts in a wheel (manager._hive_beat): its turning in quarters."""
        here = sum(1 for o in dev.get("occ") or () if o)
        return max(0, min(here, int(round(spin_now(dev, now) / SPIN_PER))))

    def eco_units(self, hive, dev, res, occ):
        """What the ledger takes a wheel's turning for: its walkers, each by her tone and the crown's grip on her, at the
        speed the wheel really goes - eased to 0.4 it makes 0.4 of their power, and nothing while it is held.  (A v1
        hive counts them its own way: None.)"""
        if not ECO.is_v2(hive):
            return None
        fit = [o for o in occ or () if not o.get("failing")]
        if not fit or held(dev) or not ECO.running(dev):
            return 0.0
        full = SPIN_PER * len(fit)
        going = clamp(f_((dev.get("st") or {}).get("spin"), full) / full)
        grip = ECO._grip_f(hive, ECO.deck_index(dev))
        return going * grip * sum(ECO._tone_f("dynamo", o.get("med")) for o in fit)

    def vals(self, H, hive, dev, slot, n, sm):
        now = H.now()
        occ = dev.get("occ") or []
        p = stopping(dev, now)
        spin, still, stuck = spin_now(dev, now), stands(dev, now), held(dev)
        jammed = bool((dev.get("st") or {}).get("jam") or dev.get("jam"))
        going = 0 if stuck else sum(1 for i, o in enumerate(occ) if o and _walking(H, dev, i, o))
        mine, gen, need = self.power(H, hive, dev)
        bank = clamp(f_(hive.get("power"), 1.0))
        pct = lambda x: "%d%% of what the hive draws" % round(100 * x / max(0.01, need))      # noqa: E731
        out = {"jammed": jammed, "stands": still, "braking": p is not None and p < 1.0, "brake_p": p or 0.0,
               "spin": round(spin, 3), "turns": "%.1f" % (spin * 60 / math.tau) if spin >= 0.005 else "none: it stands",
               "going": "%d of %d" % (going, sum(1 for o in occ if o)), "power": round(clamp(mine / max(0.01, need)), 3),
               "held_by": ("its axle, jammed" if jammed else "its brake" if stuck else "nothing: it turns" if not still
                           else "nothing: nobody walks"),
               "mine": pct(mine), "all": pct(gen), "bank": "%d%%" % round(100 * bank),
               "way": {"e": {"e1": round(clamp(spin / (SPIN_PER * max(1, len(occ)))), 2), "e2": round(clamp(mine / 1.05), 2),
                             "e3": round(bank, 2)}, "n": {"wheel": 1 if still else 0, "hive": 2 if bank < 0.15 else 1
                                                          if bank < 0.6 else 0}},
               "crowned": False, "energy": None, "grip": None, "feet": None, "afoot": None, "steps": None, "eta": None,
               "rate": 0.0, "gait": {"hz": 0.0, "amp": 0.0, "ph0": 0.0}}
        nid = n.id if n is not None else occ[slot] if isinstance(slot, int) and 0 <= slot < len(occ) else None
        if n is None and not sm:
            return out
        strain, e, walks, low = self._hers(n, sm)
        cr = n.d.get("crown") if n is not None else None
        walks = walks and not stuck
        sp = clamp(spin * RIM / WALK_MS, 0.0, 2.0) if walks or stuck and spin > 0.0 else 0.0
        limit = 0.6 if ECO.is_v2(hive) else 0.85
        out.update({"crowned": crowned(H, dev, nid), "energy": round(e, 3) if e is not None else None,
                    "grip": round(clamp(f_(cr.get("grip"))), 3) if isinstance(cr, dict) else None,
                    "rate": 0.0 if stuck else SPENT_X if low else 1.0,
                    "afoot": "walking" if walks else "standing" if stuck and not low else "down",
                    "feet": ("driven on, spent" if low else "walking") if walks else "still: she stands" if stuck
                    else "gone from under her", "steps": "%.1f m a second" % (sp * WALK_MS) if sp > 0.01 else "none",
                    "gait": {"hz": round(1.7 * min(1.2, sp), 2), "amp": round(0.25 + 0.5 * min(1.0, sp), 2) if sp > 0.01 else 0.0,
                             "ph0": 0.0}})
        if not stuck:
            left = max(0.0, limit - strain) / (STRAIN_H * P.dial(dev, "pace") * (SPENT_X if low else 1.0)) * GAME_HOUR
            end = f_((n.d.get("ahold") if n is not None else sm.get("taken") or {}).get("end_t"), None)
            left = left if end is None else min(left, max(0.0, end - now))
            out["eta"] = "in about %s" % T.held_words(left) if left > 1.0 else "now"
        return out

    # -- the player's hand --------------------------------------------------------------------------------------------
    def _run_down(self, H, dev, secs):
        """The wheel is stopped from its turning now, smoothly, within secs clock seconds."""
        now = H.now()
        p = stopping(dev, now)
        if p is None or p < 1.0:
            dev.setdefault("proc", {})["brake"] = {"t": round(now, 2), "s": round(spin_now(dev, now), 4), "d": secs}
        dev["proc"]["halt_t"] = round(now, 1)
        dev.setdefault("st", {})["spin"] = 0.0          # (the browser runs its own wheel down to it as smoothly)

    def do_brake(self, H, hive, dev, slot, arg, by, conn):
        self._run_down(H, dev, BRAKE_S)
        P.logged(H, dev, "braked", 1)
        return None

    def do_crown(self, H, hive, dev, slot, arg, by, conn):
        nid = dev["occ"][slot]
        if not prise_crown(H, dev, nid, by, conn):
            return False
        if not held(dev):                               # (it stood for want of walkers: now it is held, for a bare head)
            self._run_down(H, dev, BRAKE_S)
            P.apply_effect(H, hive, dev, "stop", by)
        P.logged(H, dev, "bare", 1, name=P.first_name(H.s.npcs.active.get(nid) or H.s.npcs.index.get(nid)))
        return None

    def do_jam(self, H, hive, dev, slot, arg, by, conn):
        """Wedge the axle: the wheel grinds to a stop, and the hive's power with it."""
        self._run_down(H, dev, JAM_S)
        a = dev["a"]
        pos = [a[0] + 0.5, a[1] + 0.5, a[2] + 0.5]
        fx(H, {"t": "fx", "kind": "hollow_crack", "pos": pos}, pos)
        H.log("The Lumen Dynamo of %s was jammed." % hive.get("name", "a hive"), hive.get("id"))
        P.logged(H, dev, "jam", 2)
        return None

    def emergency(self, H, hive, dev, slot):
        """Sprung: the brake on and the crown off her at once - and the framework steps her off."""
        self._run_down(H, dev, BRAKE_S)
        prise_crown(H, dev, dev["occ"][slot], getattr(H.s.player, "id", None), None)

    def jam(self, H, hive, dev, by=None, conn=None):
        """The axle jammed whole, away from any panel (the row's own hook): what the panel's verb does, its lasting effect
        and its noise - through the one alarm door, integration F-5: nothing raised or heard for the player in creative
        mode, F-6."""
        if (dev.get("st") or {}).get("jam") or dev.get("broken"):
            return False
        self.do_jam(H, hive, dev, None, None, by, conn)
        P.apply_effect(H, hive, dev, "jam", by)
        H.devices.touch(dev, now=True)
        a = dev["a"]
        raise_alarm(H, hive, "noise", 0.1, by, pos=(a[0] + 0.5, a[1] + 0.5, a[2] + 0.5), noise=("bang", 0.85))
        return True

    # -- the hive's own hand ------------------------------------------------------------------------------------------
    def restart(self, H, hive, dev, by=None, push=True):
        """A Wright of the hive lets the wheel go - every bare head in it crowned again first, then its axle freed, its
        brake drawn; never the player (devices.hive_hand).  A walker it cannot crown: the wheel stays held under her, and
        the Wright comes back.  True when it was let go."""
        try:
            if (dev or {}).get("kind") != "dynamo" or not hive_hand(H, hive, by) or dev.get("broken") or not held(dev):
                return False
            bare = [o for o in dev.get("occ") or () if o and stay(dev, o).get("bare")]
            if not all([crown_again(H, hive, dev, o, by) for o in bare]):
                dev.setdefault("proc", {})["halt_t"] = round(H.now(), 1)
                return False
            jammed = bool((dev.get("st") or {}).get("jam") or dev.get("jam"))
            ECO.resume(dev, by, hive)
            for k in ("brake", "halt_t"):
                (dev.get("proc") or {}).pop(k, None)
            P.logged(H, dev, "mended" if jammed else "again", 1)
            if push:
                H.devices.touch(dev, now=True)
            return True
        except Exception:
            errors.report("the Lumen Dynamo: let go", who=(dev or {}).get("id"))
            return False

    def unjam(self, H, hive, dev, by=None, push=True):
        """A jammed axle freed by the hive (a Wright: alien_mind, the row's chore) - never by the player: restart()."""
        return bool(((dev or {}).get("st") or {}).get("jam") or (dev or {}).get("jam")) and self.restart(H, hive, dev, by, push)

    def retune(self, H, hive, dev, by):
        """The hive's service: the dial back to its setting, and a wheel somebody braked let go again."""
        did = super().retune(H, hive, dev, by)
        return self.restart(H, hive, dev, by, push=False) or did

    def st0(self, dev):
        return {"spin": 0.0, "n": 0, "jam": False}

    # -- a walker in the world ----------------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        ah["walking"] = not (n.body.unconscious or n.body.collapsed)
        ah.pop("spent", None)
        n.d.setdefault("med", {}).setdefault("strain", 0.0)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        b = n.body
        h = max(0.0, float(dtc)) / GAME_HOUR
        med = n.d.setdefault("med", {})
        pace = P.dial(dev, "pace")
        evs = []
        stuck = held(dev)
        if ah.get("spent") and b.energy >= RISE and not b.collapsed:
            ah.pop("spent", None)                        # (the crown drives her up again)
            P.logged(H, dev, "rose", 1, name=P.first_name(n))
        down = bool(b.unconscious or b.collapsed or ah.get("spent"))
        if not down and b.energy < COLLAPSE:
            ah["spent"] = True
            down = True
            evs.append("collapse")
            P.logged(H, dev, "dropped", 2, name=P.first_name(n))
        walking = not down and not stuck
        ah["walking"] = walking
        strain = clamp(f_(med.get("strain")))
        if not stuck:
            # walking wears her down; hanging spent in a turning wheel is no rest either
            strain = clamp(strain + STRAIN_H * pace * (SPENT_X if b.energy < LOW else 1.0) * h)
            med["strain"] = round(strain, 6)
        if walking:
            if b.energy > DRAIN_FLOOR:
                b.energy = max(DRAIN_FLOOR, b.energy - DRAIN_H * pace * h)
            b.thirst = min(1.0, b.thirst + THIRST_H * pace * h)
            evs.append("walk")
            p_st = (0.006 + 0.03 * strain + (0.05 if b.energy < 0.3 else 0.0)) * pace
            if random.random() < min(1.0, p_st * max(1.0, dtc)) and _ready(H, n, "wheel_stumble", STUMBLE_RT):
                ache(b, random.choice(("l_shin", "r_shin")), 0.25)
                evs.append("stumble")
                if _ready(H, n, "wheel_log", LOG_RT):
                    P.logged(H, dev, "stumble", 1, name=P.first_name(n))
        if not stuck:
            target = 0.1 + 0.4 * strain
            for part in ("l_foot", "r_foot"):
                ache(b, part, target)
        return evs

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """Eased (the vital floor: her body is failing): the crown lets her stand still in the wheel - not a walker (the
        wheel slows without her), no strain."""
        ah["walking"] = False
        return []

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        sm = H.s.npcs.index.get(n.id) or {}
        if isinstance(sm.get("med"), dict) and sm["med"]:
            n.d.setdefault("med", {}).update(sm["med"])
        h = max(0.0, float(dtc)) / GAME_HOUR
        go = 0.0 if held(dev) else P.dial(dev, "pace")
        b = n.body
        b.energy = max(min(b.energy, 0.1), b.energy - (DRAIN_H + 0.065) * go * h)
        b.thirst = max(b.thirst, min(0.8, b.thirst + (0.062 + THIRST_H * go) * h))
        b.hunger = max(b.hunger, min(0.8, b.hunger + 0.043 * h))

    # -- a walker out of the world ------------------------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        if held(dev):
            return
        med = sm.setdefault("med", {})
        med["strain"] = round(clamp(f_(med.get("strain")) + STRAIN_H * P.dial(dev, "pace") * max(0.0, float(dtc)) / GAME_HOUR), 6)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        unstay(dev, nid)

    # -- the wheel ----------------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        occ = dev.get("occ") or []
        dtc = max(0.0, float(dtc))
        if held(dev) and wright_round(H, hive, dev, now):
            self.restart(H, hive, dev, "hive", push=False)          # nobody watching: a Wright comes round and lets it go
        crowns_worn(hive, dev, dtc / GAME_HOUR)
        walkers = sum(1 for o in occ if o)
        jam = bool(st.get("jam") or dev.get("broken"))
        stuck = held(dev)
        going = 0 if stuck else sum(1 for slot, nid in enumerate(occ) if nid and _walking(H, dev, slot, nid))
        spin0 = f_(st.get("spin"))
        want = SPIN_PER * P.dial(dev, "pace") * going
        spin = 0.0 if stuck else spin0 + (want - spin0) * min(1.0, dtc / SPIN_TAU)
        if abs(spin - want) < 0.005:
            spin = want
        # (kept fine, so the easing never sticks; the browsers hear of it when it moves by a hundredth)
        changed = round(spin, 2) != round(spin0, 2) or walkers != st.get("n") or jam != bool(st.get("jam"))
        st.update({"spin": round(spin, 4), "n": walkers, "jam": jam})
        return changed

    def snap(self, H, dev, slot, n, ah):
        """Her step's speed for the browser: the rim's under her feet, down to nothing as a held wheel runs down."""
        now = H.now()
        going = ah.get("walking") or (stopping(dev, now) or 1.0) < 1.0 and not ah.get("spent")
        return {"sp": round(clamp(spin_now(dev, now) * RIM / WALK_MS, 0.0, 2.0), 2) if going else 0.0}


def unjam(H, hive, dev, by):
    """Module-level shorthand for alien_mind: a Wright frees the axle."""
    k = KINDS.get("dynamo")
    return k.unjam(H, hive, dev, by) if isinstance(k, Dynamo) else False
