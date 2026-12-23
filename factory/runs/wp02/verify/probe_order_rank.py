"""Verifier probe (WP-02, be19104): does a free Keeper in a v2 hive take the vital floor's order ("failing") first, as the
code's comment and docs/hollow.md say, when other orders have waited a while?

cantor.ask() renews a failing order's "t" every time the floor asks again (every 30 clock s), so its age stays under
30 s, while every other order ages until cantor._orders drops it after GAME_DAY (1200 clock s).  alien_mind._keeper
subtracts ORDER_AGE (1 m) a second waited and adds ORDER_CLASS["failing"] = -600 m: an order waiting more than about
600 s outranks a fresh failing one at the same distance.

    hrun wp02-v light 60 <this file>      (from the verifier's worktree root)
"""
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)

from sentient.hollow import alien_mind as AM, alien_actions as AA   # noqa: E402


class Stop(Exception):
    pass


class Body:
    unconscious = False


class P:
    def __init__(self, nid, pos):
        self.id = nid
        self.pos = list(pos)
        self.alive = True
        self.d = {}
        self.body = Body()


class Ctx:
    def __init__(self, people):
        self.active = {p.id: p for p in people}


class H:
    def deck_of(self, hive, pos):
        yl = pos[1] - hive["y"]
        return 0 if yl >= -3 else 1 if yl >= -15 else 2 if yl >= -26 else 3

    def inside(self, hive, pos, pad=0.0):
        return True


def pick(orders, people, keeper, now):
    hive = {"id": "h1", "gen": 2, "x": 0, "z": 0, "y": 64, "orders": orders}
    got = []

    def add(score, cls, text, **kw):
        if cls is AA.HollowOrder:
            got.append(kw.get("target"))
            raise Stop()
    try:
        AM._keeper(H(), Ctx(people + [keeper]), keeper, hive, {}, {"obey": 0.5, "tend": 0.5}, None, {"loose": []}, True,
                   now, add, None, None)
    except Stop:
        pass
    return got[0] if got else None


def main():
    now = 2000.0
    keeper = P("k1", (0.0, 51.0, 0.0))                  # deck 1
    fail = P("fail", (20.0, 51.0, 0.0))                 # deck 1, 20 m away: her body failing (the floor's order)
    rest = P("rest", (60.0, 51.0, 0.0))                 # deck 1, 60 m away: a rested captive's routine move
    rows = []
    for age in (0, 300, 500, 600, 700, 900, 1100):
        orders = [{"id": "rest", "to": "h1:loom:1", "why": "rested", "t": now - age},
                  {"id": "fail", "to": "h1:cradle:1", "why": "failing", "t": now - 10.0}]   # (renewed by ask() 10 s ago)
        took = pick(orders, [fail, rest], keeper, now)
        rows.append((age, took))
        print("a routine order waited %4d s (60 m off), a failing one renewed 10 s ago (20 m off): the Keeper takes %s"
              % (age, took))
    bad = [a for a, t in rows if t != "fail"]
    print("RESULT:", "the failing order is NOT first once the other has waited >= %d s" % min(bad) if bad
          else "the failing order is always first")
    return 0


if __name__ == "__main__":
    sys.exit(main())
