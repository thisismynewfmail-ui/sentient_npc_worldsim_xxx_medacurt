"""The Hollow's mobile holds: the Tow Tether (its collar: led, or slung limp behind) and the Thrall Crown (its
mind-control helmet: walked to forced work) - docs/hollow.md 7.1, 7.6.

Interface (manager.py and devices.py call these; every call is guarded):
    tether_on(H, n, holder, sling=None)   a captive on a tether held by an alien (or the player)
    tether_off(H, n, why)
    crown_on(H, n, hive, by)              a crown clamped on
    crown_off(H, n, why)                  prised off, failed, or taken off for a device
    on_activate(H, n)                     she came into the world: her hold's action resumed
    step(H, dt)                           every tick: tethers clamped to their holders, slings carried, crowns pulsing
Baseline: records and the simplest behaviour; the full holds replace it.
"""
from ..core import errors

TETHER_LEN = 4.2


def tether_on(H, n, holder, sling=None):
    n.d["tether"] = {"by": holder, "t": round(H.now(), 1), "len": TETHER_LEN,
                     "sling": bool(n.body.unconscious) if sling is None else bool(sling)}


def tether_off(H, n, why="freed"):
    n.d.pop("tether", None)


def crown_on(H, n, hive, by):
    n.d["crown"] = {"hive": hive["id"], "by": by, "t": round(H.now(), 1), "grip": 0.85, "task": {"k": "idle"}, "will": 0.0}


def crown_off(H, n, why="prised"):
    n.d.pop("crown", None)


def on_activate(H, n):
    pass


def step(H, dt):
    pass
