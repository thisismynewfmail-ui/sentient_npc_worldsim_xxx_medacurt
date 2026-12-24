"""Runtime routing in a v2 hive (layout.md 19): the plan's portal graph, routes planned over it as legs, each leg a small
path search with its own budget, and the walkers that follow them.

A v2 hive's halls lie too far apart, on too many decks, for one path search: a search straight from the gate to a deck-3
stand expands thousands of nodes and the world spends 500 a tick on everyone's (npcs.PATH_BUDGET).  The plan cuts its
walked cells into segments - rooms and their pieces, arcs of the rings and landings, levels, stair flights, doors - joined
by portals (hive2/graph.py).  plan_route runs Dijkstra over the portals' cells and returns the legs: walk to the next
portal's cell, a few hundred nodes at most each; the walker chains them (HollowAction.route for the hive's own people,
LegWalk for captives, crowned workers and rescuers), so thirty legs read as one walk.

v1 hives keep their own routing (alien_actions._ramp_legs, plain go): nothing here is used for a hive without gen 2.

    deck_of(hive, pos) -> 0..3                                (0 the surface)
    seg_at(H, hive, pos) -> segment id | None
    plan_route(H, hive, frm, to, who=None, near=1.2, first_nodes=None) -> [Leg] | None
    legs(H, hive, frm, to, who=None) -> [{"kind", "from", "to", "deck", "est_s"}]      (ECONOMY's adapter)
    route_time(H, hive, frm, to, who=None) -> seconds | None
    nearest_door(H, hive, frm, who=None) -> (cell before it, door id) | None           (nowhere further to go)
    door_open(H, hive, door) -> bool                (broken, or standing unlocked: no door to anyone; read from the world)
    inside(H, hive, pos, pad) -> bool | None                   (None: no plan meta yet - the caller keeps its own rule)
    minor_hive(H, pos, pad) -> hive | None              (the hive whose inside - MINOR_PAD round it - holds pos)
    gate_spot(H, hive) -> [x, y, z]             (where someone under ADULT waits for a player inside: before the gate)
    follow_hold(H, n, pos) -> [x, y, z] | None          (audit C1(c): a follower under ADULT stops short of a hive)
    near_segs(H, hive, a, b) -> bool | None                  (one segment, or two a portal joins)
    LegWalk: go_route(npc, ctx, goal, near, run, who, fallback_nodes), go_short(...) and move() - the walkers' mixin

The graph of a hive is made from its plan meta (H.plans[hid], kept for the session once the hive is compiled) the first
time it is asked for; with no meta yet (a hive still being founded or restored) every function answers None and the
walker falls back to its plain search, as before.

The doors are the plan's, their state the world's: a walker without the key never uses a *locked* door (19.2) - one
that has gone slack she may force (slack_ok) - but a door the player has broken (its blocks gone: v1's rule for the gate,
"broken, or never there: the way out is open", moved inward) or one standing unlocked is no door to anyone.  A keyless
walker's plan reads the doors' cells from the world each time, and the set of doors open to her is part of the cache's
key: a door broken, unlocked, locked again or gone slack changes her routes at once.
"""
import collections
import heapq
import math

from ..ai import nav
from ..world import blocks as B
from . import ADULT
from .hive2.graph import RoomIndex, seg_rule, is_door, is_flight, DOOR_SEG

DOOR_LOCKED = B.DOOR_LOCKED

LEG_MIN, LEG_MAX = 400, 3000     # per-leg node budget: clamp(60 * (|dx| + |dz| + 2|dy|) + 200)
NEAR_LEG = 1.5                   # intermediate legs end this close to their portal's cell
CACHE_N = 512                    # routes kept per hive (segment pair and walker's means)
FAILS_BAD = 3                    # a leg failing this often in a row between two segments ...
BAD_S = 90.0                     # ... marks the pair impassable this many clock seconds
WALK_MPS, RUN_MPS = 1.35, 2.3    # route_time's paces (led, running)
CAPSULE_MPS, CAPSULE_WAIT = 6.0, 4.0
KEEPER = {"key": True, "slack_ok": False, "capsule": False}         # the hive's own people
CAPTIVE = {"key": False, "slack_ok": True, "capsule": False}        # a captive making for the way out
CALLED = {"key": False, "slack_ok": False, "capsule": False}        # a captive walked by a call: never through a shut door
SURFACE_ROOMS = ("courtyard", "outside")
MINOR_PAD = 8.0                  # (audit C1(b)) a walker under ADULT is never routed within this of a hive: its compound,
                                 # its rooms on every deck (who["age"])
WAIT_R = 48.0                    # (audit C1(c)) a follower under ADULT this near the hive's gate spot stops where she
                                 # stands when the one she follows goes in; farther, she is brought to the gate spot


class Leg(tuple):
    """(cell, near, max_nodes, kind, pair): walk to `cell` (world) within `near` searching at most `max_nodes`; kind
    "walk", "door" (the door ahead is shut to this walker but slack: she must force it) or "capsule" (a Throatway trip
    from the stand reached by the leg before); `pair` (segment, segment) for the failure count."""
    __slots__ = ()

    def __new__(cls, cell, near, max_nodes, kind="walk", pair=None):
        return tuple.__new__(cls, (tuple(cell), float(near), int(max_nodes), kind, pair))

    cell = property(lambda s: s[0])
    near = property(lambda s: s[1])
    max_nodes = property(lambda s: s[2])
    kind = property(lambda s: s[3])
    pair = property(lambda s: s[4])


def leg_budget(a, b, k=1.0):
    """The nodes one leg may expand: 60 a block of its Manhattan length (a rise counted twice) + 200, kept in 400..3000
    (k: the last leg, inside its goal's segment - round a row of machines to a stand between them - gets twice that)."""
    n = (60 * (abs(a[0] - b[0]) + abs(a[2] - b[2]) + 2 * abs(a[1] - b[1])) + 200) * k
    return int(max(LEG_MIN, min(LEG_MAX, n)))


def deck_of(hive, pos):
    """The deck a position is on by its height alone (0 the surface, 1-3 the decks below; layout.md 20.1)."""
    yl = float(pos[1]) - float(hive["y"])
    if yl >= -3:
        return 0
    if yl >= -15:
        return 1
    if yl >= -26:
        return 2
    return 3


def _who(who):
    w = dict(KEEPER)
    if who:
        w.update(who)
    return (bool(w["key"]), bool(w["slack_ok"]), bool(w["capsule"]))


def minor(who):
    """Is the walker under ADULT (who["age"]; a walker without an age is one of the hive's own, or grown)?"""
    try:
        a = (who or {}).get("age")
        return a is not None and float(a) < ADULT
    except (TypeError, ValueError, AttributeError):
        return False


def _d3(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


class HiveGraph:
    """One v2 hive's portal graph in world terms (made from its plan meta, never saved)."""

    def __init__(self, hive, plan):
        self.plan = plan
        self.hid = hive["id"]
        w, d = int(plan.get("w", 60)), int(plan.get("d", 60))
        self.w, self.d = w, d
        self.rot = int(hive.get("rot", 0)) & 3
        self.ox, self.oz, self.oy = int(hive["x"]) - w // 2, int(hive["z"]) - d // 2, int(hive["y"])
        self.rooms = plan.get("rooms") or {}
        self.rix = RoomIndex(self.rooms)
        self.segs = plan.get("segments") or {}
        self.extra = {}
        for s, cells in (plan.get("seg_extra") or {}).items():
            for c in cells:
                self.extra[(int(c[0]), int(c[1]), int(c[2]))] = s
        stand = {st["dev"]: tuple(st["stand"]) for st in plan.get("stations") or ()}
        self.pa, self.pb, self.kind, self.door, self.cell, self.wcell, self.steps, self.fstand, self.trip = \
            [], [], [], [], [], [], [], [], []
        self.outs = collections.defaultdict(list)
        for p in plan.get("portals") or ():
            i = len(self.pa)
            self.pa.append(p["a"])
            self.pb.append(p["b"])
            self.kind.append(p["kind"])
            self.door.append(p.get("door"))
            c = tuple(int(v) for v in p["cell"])
            self.cell.append(c)
            self.wcell.append(self.world(c))
            self.steps.append(int(p.get("steps") or 0))
            fs = stand.get(p.get("from")) if p["kind"] == "capsule" else None
            self.fstand.append(fs)
            self.trip.append(float(p.get("len") or 0.0) / CAPSULE_MPS + CAPSULE_WAIT if p["kind"] == "capsule" else 0.0)
            self.outs[p["a"]].append(i)
        self.sap = {d_["id"]: bool(d_.get("sap")) for d_ in plan.get("doors") or ()}
        # (each door's lower-half cells in the world: its state is read there at run time - door_open)
        self.dcells = {d_["id"]: tuple(self.world((int(c[0]), int(c[1]), int(c[2]))) for c in d_.get("cells") or () if c)
                       for d_ in plan.get("doors") or ()}
        self.gate_out = tuple(int(v) for v in ((plan.get("gate") or {}).get("outside") or (29, 1, -1)))
        ex = plan.get("extent") or [-6, -6, 65, 65]
        self.ext = (ex[0], ex[1], ex[2], ex[3])
        self.cache = collections.OrderedDict()
        self.fails = {}
        self.bad = {}

    # -- frames --------------------------------------------------------------------------------------------------------
    def world(self, c):
        """A local cell's world cell."""
        x, y, z = c
        r, w, d = self.rot, self.w, self.d
        if r == 1:
            x, z = d - 1 - z, x
        elif r == 2:
            x, z = w - 1 - x, d - 1 - z
        elif r == 3:
            x, z = z, w - 1 - x
        return (self.ox + x, self.oy + y, self.oz + z)

    def local(self, pos):
        """A world position's local cell (feet: as nav's feet cell)."""
        X = int(math.floor(pos[0]))
        Y = int(math.floor(float(pos[1]) + 0.05))
        Z = int(math.floor(pos[2]))
        rx, rz = X - self.ox, Z - self.oz
        r, w, d = self.rot, self.w, self.d
        if r == 1:
            x, z = rz, d - 1 - rx
        elif r == 2:
            x, z = w - 1 - rx, d - 1 - rz
        elif r == 3:
            x, z = w - 1 - rz, rx
        else:
            x, z = rx, rz
        return (x, Y - self.oy, z)

    # -- segments ------------------------------------------------------------------------------------------------------
    def seg_local(self, c):
        s = self.extra.get(c)
        if s is not None:
            return s
        _r, s = seg_rule(self.rix, self.rooms, c)
        return s if s in self.segs else None

    def seg_near(self, c, reach=2):
        """The segment of a local cell, or of the nearest walked-looking cell round it (someone mid-step, in a device's
        slot beside its stand, on a block's edge): (segment, cell) or (None, None)."""
        s = self.seg_local(c)
        if s is not None:
            return s, c
        x, y, z = c
        for dy in (-1, 1, -2, 2):
            q = (x, y + dy, z)
            s = self.seg_local(q)
            if s is not None:
                return s, q
        best = None
        for r in range(1, reach + 1):
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if max(abs(dx), abs(dz)) != r:
                        continue
                    for dy in (0, -1, 1):
                        q = (x + dx, y + dy, z + dz)
                        s = self.seg_local(q)
                        if s is not None:
                            k = (dx * dx + dz * dz + 2 * dy * dy, q)
                            if best is None or k < best[0]:
                                best = (k, s, q)
            if best is not None:
                return best[1], best[2]
        return None, None

    def under(self, s):
        """Is a segment below the surface (a deck's)?"""
        e = self.segs.get(s)
        return e is not None and int(e.get("deck", 0)) >= 1

    def outside(self, s):
        """A segment of the land round the walls (the plan's flat stand-in for whatever the land is): not the hive's."""
        return s is None or s.startswith("outside#")

    # -- doors ---------------------------------------------------------------------------------------------------------
    def slack(self, hive, door):
        """A sap door gone slack (ECONOMY's sap low): a walker without the key may force it."""
        if not self.sap.get(door):
            return False
        st = (hive.get("doors") or {}).get(door)
        return bool(isinstance(st, dict) and st.get("slack"))

    def door_open(self, H, door, queued=None):
        """Does the door stand open to everyone now?  In one of its cells nothing holds a body back: its blocks broken (the
        player's pickaxe) and nothing built in their place, or the seal-door there standing unlocked (shut or open:
        whoever comes opens it - until the hive locks it again).  nav's own rule (a cell a body stands in, doors counted
        open; a locked door only with the key).  A cell not in the world - its chunk not loaded, or still to be stamped
        (`queued`: the stamp queue's chunks) - counts as the plan has it: shut."""
        cells = self.dcells.get(door)
        w = getattr(getattr(H, "s", None), "world", None)
        if not cells or w is None:
            return False
        through = False
        for (x, y, z) in cells:
            if queued and (x >> 4, z >> 4) in queued:
                return False
            ok = True
            for yy in (y, y + 1):
                b = w.get(x, yy, z)
                if b is None:
                    return False
                if b and B.SHAPE[b] == "door" and w.get_meta(x, yy, z) & DOOR_LOCKED:
                    ok = False
            if ok and not through:
                through = nav.node_ok(w, x, y, z) is not None
        return through

    def open_to(self, H, hive, who):
        """The doors a walker without the key may pass now (a frozenset of door ids; part of her routes' cache key):
        every door standing open to everyone, and - for one who forces them (slack_ok) - those gone slack.  None for a
        walker with the key: every door is hers."""
        key, slack_ok, _cap = who
        if key:
            return None
        q = getattr(getattr(H, "stamper", None), "queue", None)
        q = set(q) if q else None
        return frozenset(d for d in self.dcells if (slack_ok and self.slack(hive, d)) or self.door_open(H, d, q))

    def _edge(self, hive, j, p, who, now, opn=None):
        """The cost from a local point p (in portal j's first segment) through portal j, or None if this walker may not
        (opn: the doors open to a walker without the key - open_to)."""
        key, slack_ok, capsule = who
        until = self.bad.get((self.pa[j], self.pb[j]))
        if until is not None and until > now:
            return None
        k = self.kind[j]
        if k == "capsule":
            if not capsule or self.fstand[j] is None:
                return None
            return _d3(p, self.fstand[j]) * 1.1 + self.trip[j]
        c = _d3(p, self.cell[j]) * 1.1
        b = self.pb[j]
        if is_door(b):
            if not key and (opn is None or b[len(DOOR_SEG):] not in opn):
                return None
            c += 1.5
        elif is_flight(b):
            c += 1.4 * self.steps[j]
        return c

    # -- planning ------------------------------------------------------------------------------------------------------
    def search(self, hive, sa, pa, sb, pb, who, now, opn=None):
        """Dijkstra over the portals from point pa in segment sa to point pb in segment sb: the portals' indices in
        order, or None.  Cached per (sa, sb, means, the doors open to a walker without the key)."""
        ck = (sa, sb) + who + (opn,)
        if ck in self.cache:
            self.cache.move_to_end(ck)
            return self.cache[ck]
        GOAL = -1
        dist = {}
        prev = {}
        pq = []
        for j in self.outs.get(sa, ()):
            c = self._edge(hive, j, pa, who, now, opn)
            if c is not None and c < dist.get(j, 1e18):
                dist[j] = c
                prev[j] = None
                heapq.heappush(pq, (c, j))
        found = None
        while pq:
            dd, i = heapq.heappop(pq)
            if dd > dist.get(i, 1e18) + 1e-9:
                continue
            if i == GOAL:
                found = dd
                break
            b = self.pb[i]
            if b == sb:
                g = dd + _d3(self.cell[i], pb) * 1.1
                if g < dist.get(GOAL, 1e18):
                    dist[GOAL] = g
                    prev[GOAL] = i
                    heapq.heappush(pq, (g, GOAL))
            for j in self.outs.get(b, ()):
                c = self._edge(hive, j, self.cell[i], who, now, opn)
                if c is None:
                    continue
                nd = dd + c
                if nd < dist.get(j, 1e18):
                    dist[j] = nd
                    prev[j] = i
                    heapq.heappush(pq, (nd, j))
        out = None
        if found is not None:
            seq = []
            i = prev[GOAL]
            while i is not None:
                seq.append(i)
                i = prev[i]
            out = tuple(reversed(seq))
        self.cache[ck] = out
        while len(self.cache) > CACHE_N:
            self.cache.popitem(last=False)
        return out

    def legs_of(self, seq, pa, near, goal_w, who, sb):
        key = who[0]
        out = []
        prev = pa
        for j in seq:
            if self.kind[j] == "capsule":
                st = self.fstand[j]
                out.append(Leg(self.world(st), 1.0, leg_budget(prev, st), "walk", (self.pa[j], self.pa[j])))
                out.append(Leg(self.wcell[j], 1.0, 0, "capsule", (self.pa[j], self.pb[j])))
                prev = self.cell[j]
                continue
            kind = "door" if (is_door(self.pb[j]) and not key) else "walk"
            out.append(Leg(self.wcell[j], NEAR_LEG, leg_budget(prev, self.cell[j]), kind, (self.pa[j], self.pb[j])))
            prev = self.cell[j]
        lg = self.local(goal_w)
        out.append(Leg(goal_w, near, leg_budget(prev, lg, 2.0), "walk", (sb, sb)))
        return out

    def clear(self):
        self.cache.clear()

    # -- inside ----------------------------------------------------------------------------------------------------------
    def inside(self, pos, pad=0.0):
        """Within the compound's surface zone (the core's box, the surface band) or inside a room's box (its floor - 1 to
        its top + 1; horizontally +- pad) - so the land over the deep wings is not inside (layout.md 20.2)."""
        x, y, z = self.local(pos)
        p = float(pad or 0.0)
        ex = self.ext
        if not (ex[0] - p - 1 <= x <= ex[2] + p + 1 and ex[1] - p - 1 <= z <= ex[3] + p + 1):
            return False
        if -3 <= y <= 20 and -p <= x <= 59 + p and -p <= z <= 59 + p:
            return True
        rix = self.rix
        rooms = self.rooms
        pi = int(math.ceil(p))
        seen = set()
        for bx in range((x - pi) >> 3, ((x + pi) >> 3) + 1):
            for bz in range((z - pi) >> 3, ((z + pi) >> 3) + 1):
                for k in rix.buckets.get((bx, bz), ()):
                    if k in seen:
                        continue
                    seen.add(k)
                    b = rooms[k]["box"]
                    if b[1] - 1 <= y <= b[4] + 1 and b[0] - p <= x <= b[3] + p and b[2] - p <= z <= b[5] + p:
                        return True
        return False

    def room_at(self, pos):
        return self.rix.room_of(self.local(pos))


# ====================================================================== the graphs of the session's hives
def graph(H, hive):
    """The hive's graph (made once from its plan meta), or None: a v1 hive, or no meta yet."""
    if hive is None or int(hive.get("gen", 1) or 1) < 2:
        return None
    plan = (getattr(H, "plans", None) or {}).get(hive["id"])
    if not plan or not plan.get("portals"):
        return None
    gs = getattr(H, "_graphs", None)
    if gs is None:
        gs = H._graphs = {}
    g = gs.get(hive["id"])
    if g is None or g.plan is not plan:
        g = gs[hive["id"]] = HiveGraph(hive, plan)
    return g


def _now(H):
    try:
        return float(H.now())
    except Exception:
        return 0.0


def seg_at(H, hive, pos):
    g = graph(H, hive)
    if g is None:
        return None
    return g.seg_near(g.local(pos))[0]


def inside(H, hive, pos, pad=0.0):
    g = graph(H, hive)
    return None if g is None else g.inside(pos, pad)


def plan_route(H, hive, frm, to, who=None, near=1.2, first_nodes=None):
    """The legs of a walk from frm (a position) to `to` (a cell) in a v2 hive, at least one end below the surface, or
    None: no graph (a v1 hive, no meta yet), both ends on the surface or outside (the caller's own search does), or no way
    for this walker (a locked door between, the pair of segments marked bad).  An end outside the hive's walls goes by
    the gate's outside: a first leg there (first_nodes, the caller's budget) or a last leg from it.

    A walker under ADULT (who["age"]; audit C1(b)) is never routed into a hive: None for a goal inside it (its compound,
    a hall on any deck, MINOR_PAD round them) and for any leg inside it - unless the walker already stands inside, when
    the one route it gets is the way out (a goal outside)."""
    g = graph(H, hive)
    if g is None or to is None:
        return None
    lg = _plan(g, H, hive, frm, to, who, near, first_nodes)
    if lg and minor(who):
        goal_w = (float(to[0]), float(to[1]), float(to[2]))
        if g.inside(goal_w, MINOR_PAD) or (not g.inside(frm, MINOR_PAD) and
                                           any(g.inside(leg.cell, MINOR_PAD) for leg in lg)):
            return None
    return lg


def minor_refused(H, goal, who):
    """C1(b) for a walk that would fall back to a plain search: is this walker under ADULT and its goal inside a hive (v1
    or v2, one fallen silent too: its machines still stand there; MINOR_PAD round it)?  Then there is no walk at all."""
    if not minor(who) or H is None or goal is None:
        return False
    try:
        gw = (float(goal[0]), float(goal[1]), float(goal[2]))
        for h in (getattr(H, "hives", None) or {}).values():
            if H.inside(h, gw, MINOR_PAD):
                return True
    except Exception:
        return True                                 # (in doubt, never)
    return False


def _young(n):
    """Is this person (an NPC, or a record with "age") under ADULT?  Without an age: no (one of the hive's own)."""
    try:
        a = n.get("age") if isinstance(n, dict) else getattr(n, "age", None)
        return a is not None and float(a) < ADULT
    except (TypeError, ValueError):
        return False


def minor_hive(H, pos, pad=MINOR_PAD):
    """The hive (v1 or v2; one fallen silent too: nobody under ADULT ever near its machines) whose inside - MINOR_PAD
    round it - holds pos, or None.  In doubt: the first hive."""
    if H is None or pos is None:
        return None
    try:
        pw = (float(pos[0]), float(pos[1]), float(pos[2]))
    except (TypeError, ValueError, IndexError):
        return None
    for h in list((getattr(H, "hives", None) or {}).values()):
        try:
            # (cheap first: everything inside() counts lies within the hive's reach - its farthest walked cell + 4 -
            # and the compound's corners; a walker far off never builds a hive's graph for this)
            if math.hypot(pw[0] - float(h["x"]), pw[2] - float(h["z"])) > float(h.get("r") or 44.0) + pad + 30.0:
                continue
            if H.inside(h, pw, pad):
                return h
        except Exception:
            return h
    return None


def gate_spot(H, hive):
    """Where someone under ADULT waits for one she follows who went into the hive (audit C1(c): "stop at the gate and
    wait"): before the gate - its outside drawn out from the hive's centre until it is clear of the hive and MINOR_PAD
    round it - on the land's surface where its chunk is loaded (kept per hive once found), else that point."""
    cache = H.__dict__.setdefault("_gate_spots", {}) if hasattr(H, "__dict__") else {}
    got = cache.get(hive["id"])
    if got is not None:
        return list(got)
    a = hive.get("a") or {}
    go = a.get("gate_out") or [hive["x"], hive["y"] + 1, hive["z"] - int(hive.get("half", 34)) - 4]
    cx, cz = float(hive["x"]) + 0.5, float(hive["z"]) + 0.5
    dx, dz = float(go[0]) + 0.5 - cx, float(go[2]) + 0.5 - cz
    d = math.hypot(dx, dz) or 1.0
    ux, uz = dx / d, dz / d
    q = [float(go[0]) + 0.5, float(go[1]) + 0.02, float(go[2]) + 0.5]
    for k in range(0, 61):
        q = [float(go[0]) + 0.5 + ux * k, float(go[1]) + 0.02, float(go[2]) + 0.5 + uz * k]
        if not H.inside(hive, q, MINOR_PAD + 1.5):
            break
    w = getattr(getattr(H, "s", None), "world", None)
    if w is not None and isinstance(getattr(w, "chunks", None), dict):
        # the land there may lie well over the gate or under it (a hive let into a hillside): at the gate's own level
        # first, then the open ground nearest it, then farther out and to either side
        for (out, side) in ((0, 0), (4, 0), (8, 0), (4, 8), (4, -8), (14, 0), (10, 16), (10, -16), (22, 0), (32, 0), (22, 24), (22, -24)):
            x, z = q[0] + ux * out - uz * side, q[2] + uz * out + ux * side
            if (int(math.floor(x)) >> 4, int(math.floor(z)) >> 4) not in w.chunks:
                continue
            try:
                cell = nav.nearest_standable(w, int(math.floor(x)), int(math.floor(q[1])), int(math.floor(z)), 4) if out < 9 else None
                if not cell or H.inside(hive, (cell[0] + 0.5, cell[1] + 0.02, cell[2] + 0.5), MINOR_PAD):
                    cell = nav.nearest_ground(w, x, z, y_ref=q[1], radius=6)
            except Exception:
                cell = None
            if cell and not H.inside(hive, (cell[0] + 0.5, cell[1] + 0.02, cell[2] + 0.5), MINOR_PAD):
                spot = [cell[0] + 0.5, cell[1] + 0.02, cell[2] + 0.5]
                cache[hive["id"]] = spot
                return list(spot)
    return q


def follow_hold(H, n, pos):
    """Audit C1(c): the player's followers under ADULT stop at the gate and wait.  For a follower `n` and the place `pos`
    she would follow to: None - she follows (grown, or pos is clear of every hive and MINOR_PAD round it); else where she
    waits: where she stands, when that is clear of every hive and within WAIT_R of the hive's gate spot (she stopped
    behind the one she follows), otherwise the gate spot (gate_spot: she walks there, or is brought there out of sight)."""
    if not _young(n):
        return None
    h = minor_hive(H, pos)
    if h is None:
        return None
    spot = gate_spot(H, h)
    me = getattr(n, "pos", None) if not isinstance(n, dict) else n.get("pos")
    if me is not None and minor_hive(H, me) is None and math.dist(
            (float(me[0]), float(me[2])), (spot[0], spot[2])) <= WAIT_R:
        return [float(me[0]), float(me[1]), float(me[2])]
    return spot


def _plan(g, H, hive, frm, to, who, near, first_nodes):
    w = _who(who)
    la = g.local(frm)
    goal_w = (int(math.floor(to[0])), int(math.floor(to[1] + (0.05 if isinstance(to[1], float) else 0))), int(math.floor(to[2])))
    lb = g.local(goal_w)
    sa, ca = g.seg_near(la)
    sb, cb = g.seg_near(lb)
    if not (g.under(sa) or g.under(sb)):
        return None
    pre, post = [], []
    if g.outside(sa):
        go_w = g.world(g.gate_out)
        pre = [Leg(go_w, 1.5, int(first_nodes or LEG_MAX), "walk", None)]
        ca = g.gate_out
        sa = g.seg_local(ca)
    if g.outside(sb):
        go_w = g.world(g.gate_out)
        post = [Leg(goal_w, near, int(first_nodes or LEG_MAX), "walk", None)]
        cb = g.gate_out
        sb = g.seg_local(cb)
        goal_in, near_in = go_w, 1.5
    else:
        goal_in, near_in = goal_w, near
    if sa is None or sb is None:
        return None
    if sa == sb:
        return pre + [Leg(goal_in, near_in, leg_budget(ca, cb, 2.0), "walk", (sa, sb))] + post
    seq = g.search(hive, sa, ca, sb, cb, w, _now(H), g.open_to(H, hive, w))
    if seq is None:
        return None
    return pre + g.legs_of(seq, ca, near_in, goal_in, w, sb) + post


def note_leg(H, hive, pair, ok):
    """A leg walked (ok) or failed: three failures in a row between two segments mark the pair bad for 90 s."""
    g = graph(H, hive)
    if g is None or not pair or pair[0] == pair[1]:
        return
    if ok:
        g.fails.pop(pair, None)
        return
    n = g.fails.get(pair, 0) + 1
    g.fails[pair] = n
    if n >= FAILS_BAD:
        g.fails.pop(pair, None)
        g.bad[pair] = _now(H) + BAD_S
        g.clear()


def doors_changed(H, hive):
    """A door's state changed (or a portal's cell was broken): the routes are planned afresh.  (A keyless walker's routes
    are keyed on the doors open to her - open_to - so they follow the world by themselves; this only empties the cache.)"""
    g = graph(H, hive)
    if g is not None:
        g.clear()


def door_open(H, hive, door):
    """Does a v2 hive's door stand open to everyone now - broken, or unlocked (HiveGraph.door_open)?  False with no graph."""
    g = graph(H, hive)
    return bool(g is not None and g.door_open(H, door))


def _leg_len(a, b):
    return math.dist(a, b) * 1.1


RIDER = {"key": True, "slack_ok": False, "capsule": True}           # ECONOMY's Keeper: walks, and rides the Throatway


def route_time(H, hive, frm, to, who=None, run=False):
    """How long the walk takes (s): the legs' lengths at a led pace (running: 2.3 m/s) and the capsule trips.  who: a
    Keeper's who rides (RIDER) by default."""
    lg = plan_route(H, hive, frm, to, who if who is not None else RIDER)
    if lg is None:
        return None
    t = 0.0
    prev = tuple(frm)
    for leg in lg:
        if leg.kind == "capsule":
            g = graph(H, hive)
            t += (math.dist(prev, leg.cell) / CAPSULE_MPS + CAPSULE_WAIT) if g is not None else 0.0
        else:
            t += _leg_len(prev, leg.cell) / (RUN_MPS if run else WALK_MPS)
        prev = leg.cell
    return t


def legs(H, hive, frm, to, who=None):
    """ECONOMY's view of a route (layout.md 1.1): consecutive walk legs on one deck merged into one entry, stair flights
    as "stair", capsule trips as they are; each with its time.  None: no route."""
    lg = plan_route(H, hive, frm, to, who if who is not None else RIDER)
    if lg is None:
        return None
    out = []
    prev = tuple(frm)
    for leg in lg:
        pair = leg.pair or (None, None)
        if leg.kind == "capsule":
            kind = "capsule"
            est = math.dist(prev, leg.cell) / CAPSULE_MPS + CAPSULE_WAIT
        else:
            kind = "stair" if (is_flight(pair[1]) or is_flight(pair[0])) else "walk"
            est = _leg_len(prev, leg.cell) / WALK_MPS
        deck = deck_of(hive, leg.cell)
        if out and kind == "walk" and out[-1]["kind"] == "walk" and out[-1]["deck"] == deck:
            out[-1]["to"] = list(leg.cell)
            out[-1]["est_s"] = round(out[-1]["est_s"] + est, 2)
        elif out and kind == "stair" and out[-1]["kind"] == "stair":
            out[-1]["to"] = list(leg.cell)
            out[-1]["est_s"] = round(out[-1]["est_s"] + est, 2)
        else:
            out.append({"kind": kind, "from": [round(v, 2) for v in prev], "to": list(leg.cell), "deck": deck,
                        "est_s": round(est, 2)})
        prev = leg.cell
    return out


def near_segs(H, hive, a, b):
    """Are positions a and b in one segment of the hive's graph, or in two that a portal joins?  (A captive's short walks
    - to a bowl, to someone, away from one of them - stay plain searches there: layout.md 19.4.)  None: no graph."""
    g = graph(H, hive)
    if g is None:
        return None
    sa = g.seg_near(g.local(a))[0]
    sb = g.seg_near(g.local(b))[0]
    if sa is None or sb is None:
        return True                                 # (off the graph: her own plain search, as ever)
    return sa == sb or any(g.pb[j] == sb for j in g.outs.get(sa, ()))


def nearest_door(H, hive, frm, who=None, to=None):
    """With no way out for her: the first door on the way out (to the gate's inside, or `to`) that she cannot pass - the
    cell before it on her side, and the door's id - or None (no graph, or nothing shut between: a door broken, unlocked
    or - for one who forces them - slack is no door).  A captive with the seal-doors shut pounds on that one: the gate's
    behaviour, moved inward."""
    g = graph(H, hive)
    if g is None:
        return None
    w = _who(who or CAPTIVE)
    sa, ca = g.seg_near(g.local(frm))
    if sa is None:
        return None
    if to is None:
        gi = (g.plan.get("gate") or {}).get("inside") or (29, 1, 3)
        cb = tuple(int(v) for v in gi)
    else:
        cb = g.local(to)
    sb, cb = g.seg_near(cb)
    if sb is None or sb == sa or w[0]:
        return None
    opn = g.open_to(H, hive, w)
    if g.search(hive, sa, ca, sb, cb, w, _now(H), opn) is not None:
        return None                                 # (a way through for her: nothing shut between)
    seq = g.search(hive, sa, ca, sb, cb, (True, False, False), _now(H))
    if not seq:
        return None
    for j in seq:
        b = g.pb[j]
        if not is_door(b):
            continue
        door = b[len(DOOR_SEG):]
        if door in opn:
            continue
        back = next((k for k in g.outs.get(b, ()) if g.pb[k] == g.pa[j]), None)
        return (g.wcell[back] if back is not None else g.wcell[j]), door
    return None


# ====================================================================== the walkers' mixin
class LegWalk:
    """For actions outside HollowAction (captives', crowned workers', rescuers'): put before the Action base.

    go_route(npc, ctx, goal, near, run, who, fallback_nodes) plans a route in the hive the walker stands in (or the goal
    lies in) and goes to its first leg, keeping the rest; with no route (a v1 hive, no meta, both ends on the surface,
    no way for her) it is go() with the old budget.  move() chains the legs: on arriving at one it goes on to the next
    in the same tick ("stuck" if that fails at once); a "door" leg's end returns "door" (the caller forces it or pounds
    on it), a capsule leg returns "capsule" (the caller hands over)."""

    def go(self, npc, ctx, goal, near=0.0, run=False, max_nodes=5000):
        leg = getattr(self, "leg_cur", None)
        if leg is not None and (goal is None or tuple(int(math.floor(v)) for v in goal[:3]) != leg.cell):
            self.leg_cur = None                     # (a walk of its own: the route it was on is given up)
            self.legs = []
        self._doors_keep()
        return super().go(npc, ctx, goal, near=near, run=run, max_nodes=max_nodes)

    def _doors_keep(self):
        """The doors the walk so far opened (and which it unlocked), kept for the next leg's mover: a new leg's search
        drops the old mover, and with it which doors stood open behind - nobody would shut them."""
        mv = getattr(self, "mover", None)
        op = getattr(mv, "opened", None)
        if mv is None or not op:
            return
        keep = getattr(self, "doors_kept", None)
        if keep is None:
            keep = self.doors_kept = ([], set())
        for d in op:
            if d not in keep[0]:
                keep[0].append(d)
        keep[1].update(getattr(mv, "relock", None) or ())

    def stop(self, npc, ctx):
        keep = getattr(self, "doors_kept", None)
        if keep and getattr(npc, "closes_doors", True):
            if getattr(getattr(self, "mover", None), "opened", None) is not None:
                self._doors_give()                  # (the mover's own release_doors shuts them with its own)
            else:
                w = ctx.world
                occ = getattr(ctx, "door_occupied", None)
                for d in keep[0]:
                    try:
                        if occ is not None and occ(d[0], d[1], d[2], npc):
                            continue
                        bid = w.get(*d)
                        if bid and B.SHAPE[bid] == "door":
                            m = w.get_meta(*d)
                            if m & 4:
                                w.set(d[0], d[1], d[2], bid, (m & ~4) | (DOOR_LOCKED if d in keep[1] else 0),
                                      ("npc", getattr(npc, "id", None)))
                    except Exception:
                        continue
                self.doors_kept = None
        super().stop(npc, ctx)

    def _doors_give(self):
        keep = getattr(self, "doors_kept", None)
        mv = getattr(self, "mover", None)
        if not keep or mv is None or not hasattr(mv, "opened"):
            return
        for d in keep[0]:
            if d not in mv.opened:
                mv.opened.append(d)
        if hasattr(mv, "relock"):
            mv.relock.update(keep[1])
        self.doors_kept = None

    def _leg_hive(self, ctx, npc, goal):
        H = getattr(ctx.s, "hollow", None)
        if H is None or not getattr(H, "hives", None):
            return H, None
        hive = None
        try:
            hive = H.hive_of(npc)
        except Exception:
            hive = None
        if hive is None or int(hive.get("gen", 1) or 1) < 2:
            hive = None
            for h in H.hives.values():
                # (one fallen silent keeps its ways: whoever walks into its halls finds the way out of them again)
                if int(h.get("gen", 1) or 1) >= 2 and \
                        (math.hypot(npc.pos[0] - h["x"], npc.pos[2] - h["z"]) <= float(h.get("r", 44.0)) + 8.0 or
                         math.hypot(goal[0] - h["x"], goal[2] - h["z"]) <= float(h.get("r", 44.0)) + 8.0):
                    hive = h
                    break
        return H, hive

    def go_route(self, npc, ctx, goal, near=1.2, run=False, who=None, fallback_nodes=6000):
        self.legs = []
        self.leg_cur = None
        self.leg_hive = None
        if goal is None:
            return False
        who = dict(who or {})
        if who.get("age") is None and getattr(npc, "age", None) is not None:
            who["age"] = npc.age                    # (audit C1(b): a walker under ADULT is never routed into a hive)
        H, hive = self._leg_hive(ctx, npc, goal)
        if minor_refused(H if H is not None else getattr(ctx.s, "hollow", None), goal, who):
            return False                            # (no route, and no plain search in its place either)
        lg = None
        if hive is not None:
            try:
                lg = plan_route(H, hive, npc.pos, goal, who=who, near=near, first_nodes=fallback_nodes)
            except Exception:
                from ..core import errors
                errors.report("the Hollow: planning a route", who=getattr(npc, "id", None))
                lg = None
        if not lg:
            return self.go(npc, ctx, goal, near=near, run=run, max_nodes=fallback_nodes)
        self.leg_hive = (H, hive)
        self.leg_run = run
        return self._leg_go(npc, ctx, list(lg))

    def go_short(self, npc, ctx, goal, near=1.2, run=False, max_nodes=900, who=None):
        """A captive's short walk (to a bowl, to someone, away from one of them; layout.md 19.4): inside her segment of a
        v2 hive or the next one, the plain search with its own small budget, as ever; farther, leg by leg over the
        portal graph (who: CALLED by default - never through a door).  A v1 hive, or no meta yet: the plain search."""
        if goal is not None:
            H, hive = self._leg_hive(ctx, npc, goal)
            close = True
            if hive is not None:
                try:
                    close = near_segs(H, hive, npc.pos, goal)
                except Exception:
                    close = True
            if close is False:
                return self.go_route(npc, ctx, goal, near=near, run=run, who=who or CALLED, fallback_nodes=max_nodes)
        self.legs = []
        self.leg_cur = None
        return self.go(npc, ctx, goal, near=near, run=run, max_nodes=max_nodes)

    def _leg_go(self, npc, ctx, lg):
        while lg:
            leg = lg.pop(0)
            self.leg_cur = leg
            self.legs = lg
            if leg.kind == "capsule":
                return True
            if self.go(npc, ctx, leg.cell, near=leg.near, run=getattr(self, "leg_run", False), max_nodes=leg.max_nodes):
                return True
            self._leg_note(False)
            return False
        return True

    def _leg_note(self, ok):
        lh = getattr(self, "leg_hive", None)
        leg = getattr(self, "leg_cur", None)
        if lh and leg is not None and leg.pair:
            try:
                note_leg(lh[0], lh[1], leg.pair, ok)
            except Exception:
                pass

    def _door_shut(self, ctx, leg):
        """Does the door this leg ends at still stand shut to her - no cell of it broken or unlocked (door_open)?"""
        lh = getattr(self, "leg_hive", None)
        pair = leg.pair or (None, None)
        did = pair[1][len(DOOR_SEG):] if is_door(pair[1]) else None
        if not lh or did is None:
            return True
        g = graph(lh[0], lh[1])
        return g is None or not g.door_open(lh[0], did)

    def next_leg(self, npc, ctx):
        """On to the leg after the current one (a caller that forced a door, or rode a capsule)."""
        lg = list(getattr(self, "legs", None) or ())
        if not lg:
            self.leg_cur = None
            return False
        return self._leg_go(npc, ctx, lg)

    def move(self, npc, ctx, dt):
        if getattr(self, "doors_kept", None):
            self._doors_give()                      # (the new leg's mover shuts them as it walks on, or at the end)
        r = super().move(npc, ctx, dt)
        leg = getattr(self, "leg_cur", None)
        if leg is None:
            return r
        if r == "stuck":
            self._leg_note(False)
            self.legs = []
            self.leg_cur = None
            return r
        if r != "arrived":
            return r
        self._leg_note(True)
        if leg.kind == "door" and self._door_shut(ctx, leg):
            return "door"                           # (shut to her, though slack: hers to force - the caller's)
        lg = list(getattr(self, "legs", None) or ())
        if not lg:
            self.leg_cur = None
            return "arrived"
        if lg[0].kind == "capsule":
            self.leg_cur = lg.pop(0)
            self.legs = lg
            return "capsule"
        if not self._leg_go(npc, ctx, lg):
            self.legs = []
            self.leg_cur = None
            return "stuck"
        return "moving"
