"""The mind of someone held by the Hollow - in any device, on a tether, under a crown (docs/hollow.md).

This is the interface devices.py, holds.py and manager.py call (every call is guarded by its caller).  `H` is the
HollowManager, `n` the NPC (in the world), `ah` her hold record (n.d["ahold"]), `rt` the hold's runtime dict (never
saved: devices.Devices._rt - "mode", "mode_t", "sg" struggle 0..1, "sa" sag 0..1, "ey" eyes open 0..1, "next_line",
"look_t", "ev"...).  The browser reads rt["mode"] (hold.m), rt["sg"], rt["sa"], rt["ey"].

Baseline: a working, plain mind (fear and resistance, a few lines); the full mind - modes per device kind, mood
scoring, lines from captive_lines.py, memories, the persona clause - replaces it.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp
from ..life.memory import GAME_HOUR, GAME_DAY

MODES = ("struggle", "panic", "plead", "call", "defiant", "endure", "watch", "despair", "doze", "limp")


def _say(H, n, text):
    try:
        H.s.npcs.say(n, text)
    except Exception:
        pass


def mode_words(n, mode):
    return {"struggle": "fighting the restraints", "panic": "panicking", "plead": "pleading", "call": "calling for help",
            "defiant": "defiant", "endure": "enduring it", "watch": "watching", "despair": "in despair", "doze": "drifting",
            "limp": "limp", "enter": "just put in", "far": "beyond your sight"}.get(mode, mode)


def on_enter(H, n, hive, dev, kind, by, how):
    """Just put into a device: fear, a memory, the first line."""
    now = H.now()
    n.mind.feel("fear", 0.6, src=by, why="held in %s" % kind.noun, t=now)
    n.mind.remember(now, "hollow", "They put me in %s." % kind.noun, who=by, valence=-0.9, importance=0.9, tags=["hollow", "captive"])
    n.d["captive"] = {"b": 1.0, "by": by, "how": "hollow", "t": round(now, 1)}


def on_transfer(H, n, old_ah, dev, by):
    pass


def on_return(H, n, hive, dev, kind, ah, away):
    pass


def on_release(H, n, ah, why, by):
    now = H.now()
    n.mind.feel("relief", 0.5, src=by, why="out of the machine", t=now)
    n.d.pop("captive", None)


def on_release_record(H, rec, ah, why, by):
    pass


def on_stripped(H, n, by, k, money):
    if k or money:
        n.mind.feel("fear", 0.3, src=by, why="everything I carried, gone", t=H.now())


def on_touch(H, n, ev, ah, rt):
    pass


def tick(H, n, hive, dev, kind, ah, rt, dtc, now, events):
    """Once a real second: choose the mode, feelings, a line now and then."""
    fear = n.mind.emotions.get("fear", 0.0)
    if n.body.unconscious:
        rt["mode"] = "limp"
        return
    if now - rt.get("mode_t", 0.0) > random.uniform(6.0, 12.0):
        rt["mode_t"] = now
        rt["mode"] = "panic" if fear > 0.7 else ("struggle" if fear > 0.4 else random.choice(("endure", "watch", "despair", "plead")))
    rt["sg"] = 0.8 if rt["mode"] in ("struggle", "panic") else 0.1
    ah["m"] = rt["mode"]


def step(H, n, ah, rt, dt):
    n.anim = "idle"


def face(H, n, ah, rt):
    pass


def persona_clause(n, ctx):
    return ""


def reply(rng, n, text, ctx, player):
    return None
