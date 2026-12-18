"""Far hives and out-of-world occupants at little cost, by the same rules (economy_minds.md 9): cadence tiers, the
device-work cursor, the I/O queue, pending moves with their ETAs.

A stub until WP-17 (plan.md): beat2.run calls cursor() and moves() at their places in the beat, and WP-17 replaces
them without touching the beat.  The stub's cursor works every device every beat (what manager's v1 beat does), so
the v2 beat is complete before the slices exist.

    tier(H, hive)                    "near" | "far" (stub: by the player's distance, as manager's beat cadence)
    cursor(H, hive, dtc, now)        the devices at work this beat (stub: every device, Devices.work)
    moves(H, hive, now)              pending out-of-world moves whose time came (stub: nothing pending)
"""
import math

NEAR_R = 220.0                  # (manager's near hive: the 1 s beat)


def tier(H, hive):
    """The hive's cadence tier (ECONOMY 9.1): near within NEAR_R of the player, far beyond (remote: WP-17)."""
    try:
        p = H.s.player.pos
        return "near" if math.hypot(float(hive["x"]) - p[0], float(hive["z"]) - p[2]) < NEAR_R else "far"
    except Exception:
        return "far"


def cursor(H, hive, dtc, now):
    """The devices at work over dtc clock seconds (ECONOMY 9.2): each device's work, and its kind's bg for every
    occupant out of the world.  The stub works every device every beat (WP-17 slices them)."""
    H.devices.work(hive, dtc, now)


def moves(H, hive, now):
    """Pending out-of-world moves whose ETA came (ECONOMY 9.4): none are made before WP-17.  Returns how many were
    completed."""
    return 0
