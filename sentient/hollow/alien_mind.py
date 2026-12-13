"""The minds of the Hollow's castes (docs/hollow.md "Castes, drives and the alien mind").

Interface (every call guarded by its caller):
    candidates(brain, ctx, n, out, add, sch)   the brain's candidates for an alien in the world (ai/brain.py hands aliens
                                                here, before the human emergencies); returns `out`
    on_activate(H, n)                           an alien came into the world: resume its task
    bg_hive(H, hive, dtc, now, near)            the hive's people out of the world over dtc clock seconds (missions, rounds)
    on_alarm(H, hive, why, nid, by, pos=None)   something is wrong in the hive (a captive freed, a door broken)
    percept(mgr, n, o, pc)                      what a person sees of an alien (fields on the percept)
Baseline: aliens stand at their posts and wander their halls; the full castes replace it.
"""
import math
import random

from ..core import errors
from ..ai import actions as A


def candidates(brain, ctx, n, out, add, sch):
    add(0.3, A.Wander, "the hive's halls")
    add(0.2, A.Idle, "waiting for the chord")
    return out


def on_activate(H, n):
    pass


def bg_hive(H, hive, dtc, now, near):
    pass


def on_alarm(H, hive, why, nid, by, pos=None):
    pass


def percept(mgr, n, o, pc):
    pass
