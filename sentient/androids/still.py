"""The brain of a head with nothing under it: all of it there - habits, everything it has learnt - and nothing it can set going.

Whoever is in the world has a brain in the NPC manager's list (`brains`), so that anything which looks at what the people about
are doing can look at a head on a shelf as well: it is doing nothing.  Nothing can be begun with it (`switch` says no), it is
never stepped (hooks.update keeps a thing from the brain's round), and when somebody puts a body under the head again a waking
one takes its place with the same habits (manager.settle).
"""
from ..ai.brain import Brain


class StillBrain(Brain):
    def switch(self, act, ctx, unpin=False):
        return False

    def decide(self, ctx, force=False):
        return None

    def step(self, ctx, dt):
        return None

    def candidates(self, ctx):
        return []


__all__ = ["StillBrain"]
