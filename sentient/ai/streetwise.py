"""How people find their way across a town: along its streets, from corner to corner.

Nobody works out every step to a house at the other end of town before setting off.  They know which way the streets go, walk to
the next corner on the way, and see from there.  The planner of single steps (ai/nav.PathSearch) is made for what one can see; asked
for a flat on the fourth floor two hundred paces off it goes through thousands of places to stand and may find nothing (the other end
may not even be loaded).  So a walk of more than FAR blocks inside a town of generation 4 is taken in legs: `Streets` keeps the town's
streets (sim/roadworks.net, and the lanes laid since) as a net of knots a few paces apart, finds the way over them once per place one
goes to - every later walk there joins the way already known where it meets it, as trodden paths do - and `corner` answers with the
farthest place on it that is in reach.  Actions ask through the manager (sim/npcs.NPCManager.corner); without an answer they plan the
whole way as ever.
"""
import heapq
import math

KNOT = 4                  # blocks to a knot of the net
FAR = 46.0                # from here on a walk is taken in legs
LEG = 42.0                # a leg: about as far as one sees along a street
CLIMB = 7                 # half blocks up or down between two knots: more is no street
KEPT = 220                # places whose ways are remembered

_AROUND = ((1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.42), (1, -1, 1.42), (-1, 1, 1.42), (-1, -1, 1.42))


class Streets:
    """The streets of one town as knots: {(x, z) of the knot: (x, h, z) of a cell of street in it}, h in half blocks."""

    def __init__(self, cells):
        best = {}
        half = (KNOT - 1) / 2.0
        for (x, z), h in cells.items():
            k = (x // KNOT, z // KNOT)
            d = abs(x - k[0] * KNOT - half) + abs(z - k[1] * KNOT - half)
            b = best.get(k)
            if b is None or d < b[0]:
                best[k] = (d, x, h, z)
        self.at = {k: (v[1], v[2], v[3]) for k, v in best.items()}
        self.to = {}                                       # the place one goes to (a knot): {knot: the next one on the way there}
        self.far = {}                                      # ... and how far it is from there, in blocks
        self.near_ = {}

    def nearest(self, x, z, reach=7, y=None):
        """The knot nearest to a place, or None if no street comes within `reach` knots of it (y: not one far over or under it)."""
        kx, kz = int(x) // KNOT, int(z) // KNOT
        for r in range(reach + 1):
            hit = None
            for dx in range(-r, r + 1):
                for dz in (range(-r, r + 1) if abs(dx) == r else (-r, r)):
                    a = self.at.get((kx + dx, kz + dz))
                    if a is None or y is not None and abs(a[1] * 0.5 + 1.0 - y) > 9.0:
                        continue
                    d = (a[0] - x) ** 2 + (a[2] - z) ** 2
                    if hit is None or d < hit[0]:
                        hit = (d, (kx + dx, kz + dz))
            if hit is not None:
                return hit[1]
        return None

    def _goal(self, x, z):
        """The knot a walk to a place ends at: the nearest there is (the last corner of the town, for somewhere outside it)."""
        k = self.nearest(x, z)
        if k is not None or not self.at:
            return k
        c = (int(x) >> 4, int(z) >> 4)
        v = self.near_.get(c)
        if v is None:
            v = self.near_[c] = min(self.at, key=lambda q: (self.at[q][0] - x) ** 2 + (self.at[q][2] - z) ** 2)
        return v

    def way(self, a, b):
        """The knots from a to b, b included; [] where a is b; None: the streets do not go there."""
        if a == b:
            return []
        to = self.to.get(b)
        if to is None:
            if len(self.to) >= KEPT:
                k = next(iter(self.to))
                del self.to[k], self.far[k]
            to, self.far[b] = self.to.setdefault(b, {b: None}), {b: 0.0}
        elif to:
            self.to[b] = self.to.pop(b)                    # (asked for again: the last to be forgotten)
        far = self.far[b]
        if a not in to and not self._find(a, b, to, far):
            return None
        out, k = [], to.get(a)
        while k is not None:
            out.append(k)
            k = to[k]
        return out

    def _find(self, a, b, to, far):
        """The way from a over the net to wherever it meets one that is known to lead to b."""
        at, (bx, _, bz) = self.at, self.at[b]
        came, cost, heap = {a: None}, {a: 0.0}, [(0.0, 0.0, a)]
        while heap:
            _f, g, k = heapq.heappop(heap)
            if g > cost[k] + 1e-9:
                continue
            if k in to:
                n, d = k, far[k]
                while came[k] is not None:                 # (and now it is known from here as well)
                    q = came[k]
                    d += (cost[k] - cost[q]) * KNOT
                    to[q], far[q] = k, d
                    k = q
                return n is not None
            h = at[k][1]
            for dx, dz, w in _AROUND:
                n = (k[0] + dx, k[1] + dz)
                c = at.get(n)
                if c is None or abs(c[1] - h) > CLIMB:
                    continue
                if dx and dz and (k[0] + dx, k[1]) not in at and (k[0], k[1] + dz) not in at:
                    continue                               # (not across a corner nobody has paved)
                v = g + w + abs(c[1] - h) * 0.12
                if v < cost.get(n, 1e18):
                    cost[n], came[n] = v, k
                    heapq.heappush(heap, (v + math.hypot(c[0] - bx, c[2] - bz) / KNOT, v, n))
        return False

    def corner(self, start, goal, ok=None):
        """The next corner for somebody at `start` on the way to `goal` (feet cells): the farthest place on the way over the streets
        that is a leg off at most, and that `ok(x, y, z)` allows (the land there is loaded).  None: it is best to see one's way
        from here (near enough, or no street that helps)."""
        a, b = self.nearest(start[0], start[2], y=start[1]), self._goal(goal[0], goal[2])
        if a is None or b is None:
            return None
        w = self.way(a, b)
        if not w:
            return None
        x, z = self.at[a][0], self.at[a][2]
        went, best = math.hypot(x - start[0], z - start[2]), None
        for k in w:
            c = self.at[k]
            went += math.hypot(c[0] - x, c[2] - z)
            x, z = c[0], c[2]
            if went > LEG:
                break
            q = (x, (c[1] >> 1) + 1, z)
            if ok is not None and not ok(*q):
                break
            best = q
        if best is None or math.hypot(best[0] - start[0], best[2] - start[2]) < 9.0:
            return None
        return best
