"""The Lumen Dynamo (docs/hollow.md "dynamo"; design 7.11): a great wheel of ribs and membrane that crowned walkers turn
step after step, its coil throwing green arcs into the hive's conduits.

Three walkers (slots); the wheel's spin (st.spin, rad/s) eases toward SPIN_PER for every walker on her feet.  The manager
makes the hive's power from the walkers while the axle is not jammed (st.jam).  Walking costs her: energy, thirst, aching
feet and med.strain; she stumbles more as she tires and collapses when there is nothing left (ah["spent"]: the Cantor
rotates her out once med.strain reaches its limit - spent, it climbs fast).

The player may jam the axle ("Jam the axle": the wheel stops, the hive's power with it); only the hive restarts it (unjam,
for a Wright: alien_mind).  snap adds {"sp": step speed} for the browser's wheel gait.
"""
import random

from ..core import errors
from ..core.rng import clamp
from ..life.memory import GAME_HOUR
from .devices import register, KINDS, hive_hand, HIVE_VERB, ache
from .dev_basic import Dynamo as _Dynamo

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


def _walking(H, dev, slot, nid):
    """Is the walker in this slot on her feet?"""
    mgr = H.s.npcs
    n = mgr.active.get(nid)
    if n is not None:
        ah = n.d.get("ahold") or {}
        return ah.get("dev") == dev["id"] and bool(ah.get("walking"))
    med = (mgr.index.get(nid) or {}).get("med") or {}
    return float(med.get("strain", 0.0) or 0.0) < BG_SPENT


@register
class Dynamo(_Dynamo):
    describe = ("A great wheel of ribs and membrane; crowned walkers turn it step after step, and its coil powers the "
                "hive. Jam the axle and the wheel stops - and the hive's power with it.")
    verbs = {"free": "release", "jam": "sabotage", "unjam": HIVE_VERB}   # (unjam: the hive's own, never passed on from a panel)
    harsh = {"on": "up", "jam": "down", "spin": "up"}   # (a player's verb may jam the wheel, never free it or speed it)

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
        st = dev.get("st") or {}
        evs = []
        jam = bool(st.get("jam")) or dev.get("broken")
        if ah.get("spent") and b.energy >= RISE and not b.collapsed:
            ah.pop("spent", None)                        # (the crown drives her up again)
        down = bool(b.unconscious or b.collapsed or ah.get("spent"))
        if not down and b.energy < COLLAPSE:
            ah["spent"] = True
            down = True
            evs.append("collapse")
        walking = not down and not jam
        ah["walking"] = walking
        strain = clamp(float(med.get("strain", 0.0) or 0.0))
        if walking or (down and not jam):
            # walking wears her down; hanging spent in a turning wheel is no rest either
            rate = STRAIN_H * (SPENT_X if b.energy < LOW else 1.0)
            strain = clamp(strain + rate * h)
            med["strain"] = round(strain, 4)
        if walking:
            if b.energy > DRAIN_FLOOR:
                b.energy = max(DRAIN_FLOOR, b.energy - DRAIN_H * h)
            b.thirst = min(1.0, b.thirst + THIRST_H * h)
            evs.append("walk")
            p_st = 0.006 + 0.03 * strain + (0.05 if b.energy < 0.3 else 0.0)
            if random.random() < min(1.0, p_st * max(1.0, dtc)) and _ready(H, n, "wheel_stumble", STUMBLE_RT):
                ache(b, random.choice(("l_shin", "r_shin")), 0.25)
                evs.append("stumble")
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
        b = n.body
        b.energy = max(min(b.energy, 0.1), b.energy - (DRAIN_H + 0.065) * h)
        b.thirst = max(b.thirst, min(0.8, b.thirst + 0.082 * h))
        b.hunger = max(b.hunger, min(0.8, b.hunger + 0.043 * h))

    # -- a walker out of the world ------------------------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        if (dev.get("st") or {}).get("jam"):
            return
        med = sm.setdefault("med", {})
        med["strain"] = round(clamp(float(med.get("strain", 0.0) or 0.0) + STRAIN_H * max(0.0, float(dtc)) / GAME_HOUR), 4)

    # -- the wheel ----------------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        st = dev.setdefault("st", {})
        occ = dev.get("occ") or []
        walkers = sum(1 for o in occ if o)
        jam = bool(st.get("jam")) or bool(dev.get("broken"))
        going = 0 if jam else sum(1 for slot, nid in enumerate(occ) if nid and _walking(H, dev, slot, nid))
        spin0 = float(st.get("spin", 0.0) or 0.0)
        want = SPIN_PER * going
        spin = 0.0 if jam else spin0 + (want - spin0) * min(1.0, max(0.0, float(dtc)) / SPIN_TAU)
        if abs(spin - want) < 0.005:
            spin = want
        # (kept fine, so the easing never sticks; the browsers hear of it when it moves by a hundredth)
        changed = round(spin, 2) != round(spin0, 2) or walkers != st.get("n") or jam != bool(st.get("jam"))
        st.update({"spin": round(spin, 4), "n": walkers, "jam": jam})
        return changed

    def snap(self, H, dev, slot, n, ah):
        st = dev.get("st") or {}
        spin = float(st.get("spin", 0.0) or 0.0)
        sp = spin * RIM / WALK_MS if ah.get("walking") and not st.get("jam") else 0.0
        return {"sp": round(clamp(sp, 0.0, 2.0), 2)}

    # -- the panel: the player may jam it, only the hive restarts it --------------------------------------------------
    def actions(self, H, hive, dev, viewer):
        jam = bool((dev.get("st") or {}).get("jam"))
        return [{"a": "jam", "label": "Jam the axle", "slot": 0, "enabled": not jam,
                 "why": "The axle is already jammed." if jam else None}]

    def act(self, H, hive, dev, a, slot, by, conn):
        if a == "jam":
            return self.jam(H, hive, dev, by, conn)
        if a == "unjam":
            return self.unjam(H, hive, dev, by)
        return False

    def jam(self, H, hive, dev, by=None, conn=None):
        """Wedge the axle: the wheel stops dead (and the hive's power with it - the manager reads st.jam)."""
        st = dev.setdefault("st", {})
        if st.get("jam"):
            return False
        st["jam"] = True
        st["spin"] = 0.0
        a = dev["a"]
        pos = [a[0] + 0.5, a[1] + 0.5, a[2] + 0.5]
        H.s.app.broadcast({"t": "fx", "kind": "hollow_crack", "pos": pos})
        H.devices.touch(dev, now=True)
        hive["alarm"] = round(clamp(float(hive.get("alarm", 0.0) or 0.0) + 0.1), 4)
        H.log("The Lumen Dynamo of %s was jammed." % hive.get("name", "a hive"), hive.get("id"))
        try:
            H.s.npcs.hear_noise(pos, 0.85, "bang", by)
        except Exception:
            errors.report("the Lumen Dynamo: the jam heard", who=dev.get("id"))
        try:
            from . import alien_mind as AM
            AM.on_alarm(H, hive, "noise", None, by, pos=tuple(a))
        except Exception:
            errors.report("the Lumen Dynamo: the alarm", who=dev.get("id"))
        if conn is not None:
            H.s.send(conn, {"t": "notify", "kind": "info", "text": "The axle jams with a crack of bone; the great wheel shudders "
                                                                   "to a stop."})
        return True

    def unjam(self, H, hive, dev, by=None):
        """The hive frees its axle (a Wright, alien_mind) - never the player."""
        try:
            return self._unjam(H, hive, dev, by)
        except Exception:
            errors.report("the Lumen Dynamo: unjammed", who=(dev or {}).get("id"))
            return False

    def _unjam(self, H, hive, dev, by):
        st = dev.setdefault("st", {})
        if not st.get("jam"):
            return False
        if not hive_hand(H, hive, by):
            return False                            # (never the player: only the hive's own hand frees its axle)
        st["jam"] = False
        H.devices.touch(dev, now=True)
        return True

    def vitals(self, H, dev, slot, n, sm):
        med = (n.d.get("med") if n is not None else (sm or {}).get("med")) or {}
        return {"strain": round(clamp(float(med.get("strain", 0.0) or 0.0)), 2)}


def unjam(H, hive, dev, by):
    """Module-level shorthand for alien_mind: a Wright frees the axle."""
    k = KINDS.get("dynamo")
    return k.unjam(H, hive, dev, by) if isinstance(k, Dynamo) else False
