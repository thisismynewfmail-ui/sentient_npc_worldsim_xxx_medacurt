"""Whose turn it is.

A step of the game is a twentieth of a second, and most of what goes on in the world is seen to less often than that: who has come near
enough to be there every second, what everybody can see three times a second, the weather every two, the towns every five.  All of it was
counted from the moment the world was opened, so all of it fell due in the same step, again and again: nineteen light steps and a heavy
one.  And whoever came into the world together looked about them, felt the cold and minded their manners together for ever after.

Nothing here is done more or less often than before - only not all at once.  (SPREAD off: everything in the old step again.  The test that
holds this build's every message against an older one's needs that.)
"""
SPREAD = True


def start(t):
    """Where a clock that runs from 0 to its hour begins: so far on already."""
    return t if SPREAD else 0.0


def few(dt):
    """Is this one of the game's own small steps, among which work can be shared out?  (Not where hours pass in one go.)"""
    return SPREAD and dt < 0.2


def inside(n, dt, tick, calm):
    """How much time there is to make up for, in this step, of what goes on inside somebody - hunger, warmth, a feeling fading.  0.0: not now.
    It goes on slowly, and by itself it was the fifth part of all the work there was.  So whoever is well and at peace has one step in four
    for it, each their own, and the time of all four in it; anybody else (calm false) has every step, as ever."""
    if not few(dt):
        return dt
    owed = getattr(n, "owed", 0.0) + dt
    if calm:
        turn = getattr(n, "turn", None)
        if turn is None:
            turn = n.turn = sum(map(ord, str(n.id))) & 3
        if (tick + turn) & 3:
            n.owed = owed
            return 0.0
    n.owed = 0.0
    return owed
