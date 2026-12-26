"""The small machines of a town - the ones on tracks - and the rounds they work.

A street sweeper goes along the streets, a mower round the green, a plough down the middle of the road when it has snowed, a scrubber
up and down a hall at night, a courier from door to door, a luggage cart between the desk and the lift, a barrow between the quay and
the scales, a vending cart from one end of the square to the other.  None of them is scenery: each has a place that wants one
(`PLACES`), a round of its own through it (`ad["beat"]`, kept with it: the same streets every day), and something it really does there -
litter goes into the hopper and is tipped out at the end of the round, blood is washed off the paving, snow is pushed off the road,
letters are put through doors.

What is dropped in a town like this is not always litter.  A sweeper takes that as well.

  town(T)             a town gets the ones it has a use for (populate.py)
  where(rec, now)     where on its round one is that nobody is looking at (manager.py wakes it there)
  next_stop(n, ctx)   the next place on its round, snapped to the road, the grass or the floor it belongs on (acts.py Sweep, Round)
  work(n, ctx, dt)    what it does as it goes along
"""
import math
import random

from ..core import errors
from ..core.rng import hash64
from ..world import blocks as B
from ..ai import nav
from . import PART
from . import catalog as K

LEG = 38.0                           # seconds from one stop of a round to the next, for one that nobody is looking at
HOPPER = 9                           # so many things and the hopper is full
PAVED = ("meridian", "neo", "iron", "aurelian")
_ROAD = [("road" in b["tags"]) or b["name"].startswith(("step_asphalt", "step_cobble", "step_path", "step_gravel", "step_stone_bricks", "step_brick")) for b in B.BLOCKS]
_GREEN = [b["name"] in ("grass", "moss_block", "dry_grass", "podzol", "step_grass", "step_moss_block") for b in B.BLOCKS]
_TUFT = [b["shape"] in ("cross",) and "plant" in b["tags"] or b["name"] in ("tall_grass", "fern", "dead_bush") for b in B.BLOCKS]
SNOW = B.bid("snow_layer")

# what each kind of round is: what it is called, why it goes, what ground it keeps to, how long it stays at a stop
WORKS = {
    "sweep": ("sweeping the streets", "The street isn't going to sweep itself", "road", (1.5, 5.0)),
    "road": ("clearing the road", "It has settled on the road again", "road", (0.5, 2.0)),
    "park": ("mowing the grass", "It has grown a millimetre since this morning", "green", (0.5, 3.0)),
    "clean": ("scrubbing the floors", "They have walked on it again", "floor", (1.0, 4.0)),
    "post": ("on the post round", "There are doors with nothing through them yet", "door", (3.0, 6.0)),
    "carry": ("fetching and carrying", "One end of the place has something the other end wants", "floor", (3.0, 7.0)),
    "shop": ("selling from the cart", "Somebody might want something hot", "road", (28.0, 60.0)),
    "beat": ("on the beat", "Same streets, same time, so that everybody knows", "road", (2.0, 7.0)),
    "scrap": ("going through the rubbish", "People throw away the most extraordinary things", "road", (4.0, 10.0)),
}
CLEANS = ("sweep", "road", "clean", "scrap", "park")

# which of the tracked ones a town keeps and where: the model, its trade, its round, the places that want one (stores, kinds or
# archetypes), how many of those have one, how many at most by the size of the town, and what the town must be
PLACES = [
    ("washer", "sweep", "sweep", None, 0.0, (0, 0, 0, 1, 2), None),
    ("plough", "road", "road", None, 0.0, (0, 0, 1, 1, 2), "cold"),
    ("mower", "park", "park", ("garden", "plaza", "manor", "palace", "biodome"), 0.8, (0, 1, 1, 2, 4), "rich"),
    ("mulcher", "park", "park", ("garden", "graveyard", "biodome"), 0.3, (0, 0, 1, 1, 1), None),
    ("scrubber", "clean", "clean", ("hospital", "hotel", "mall", "museum", "capitol", "great_station", "rail_station", "department_store", "great_tower", "great_twins", "office", "library"), 0.6, (0, 0, 1, 2, 4), None),
    ("bellhop", "hotel", "carry", ("hotel", "great_tower", "great_twins", "embassy"), 0.9, (0, 0, 1, 2, 2), None),
    ("barrow", "porter", "carry", ("fish_market", "market_hall", "general_store", "seed_store", "great_station"), 0.45, (0, 1, 1, 2, 3), None),
    ("forkling", "porter", "carry", ("warehouse", "factory", "great_works", "power_station"), 0.7, (0, 0, 1, 2, 3), None),
    ("gantry", "builder", "carry", ("builders_guild", "masonry", "great_works"), 0.6, (0, 0, 1, 1, 2), None),
    ("treadle", "workshop", "carry", ("machine_shop", "clothier", "print_shop"), 0.35, (0, 0, 1, 1, 2), None),
    ("courier", "post", "post", None, 0.0, (0, 0, 1, 1, 2), None),
    ("vendor", "shop", "shop", None, 0.0, (0, 0, 1, 1, 2), None),
    ("patrol", "guard", "beat", None, 0.0, (0, 0, 0, 1, 3), "rich"),
    ("kennel", "guard", "beat", ("prison", "bank", "android_recycler", "great_works"), 0.5, (0, 0, 1, 1, 2), None),
    ("scout", "guard", "beat", ("barracks", "guardhouse"), 0.25, (0, 0, 1, 1, 1), None),
    ("ragpicker", "scrap", "scrap", None, 0.0, (0, 0, 1, 1, 2), "poor"),
    ("mole", "miner", "carry", ("mine", "deep_hall"), 0.8, (0, 1, 1, 1, 1), None),
    ("crawler", "museum", "carry", ("academy", "observatory", "museum"), 0.3, (0, 0, 0, 1, 1), None),
]
SWEEPERS = (0, 0, 2, 4, 7)            # the ordinary ones: by the size of the town, where there is paving to sweep


# ====================================================================== the rounds
def _ring(pts, rng):
    """The stops in the order one would go round them and come back: the nearest next, and no crossing over one's own way."""
    left = [list(p) for p in pts]
    if len(left) < 4:
        return left
    out = [left.pop(rng.randrange(len(left)))]
    d = lambda a, b: math.hypot(a[0] - b[0], a[2] - b[2]) + abs(a[1] - b[1]) * 2.0                    # noqa: E731
    while left:
        out.append(left.pop(min(range(len(left)), key=lambda i: d(left[i], out[-1]))))
    n = len(out)
    for _ in range(4):
        for i in range(n - 1):
            for k in range(i + 2, n if i else n - 1):
                a, b_, c, e = out[i], out[i + 1], out[k], out[(k + 1) % n]
                if d(a, c) + d(b_, e) + 0.01 < d(a, b_) + d(c, e):
                    out[i + 1:k + 1] = out[i + 1:k + 1][::-1]
    return out


def road_beat(T, rng, n=12, part=0, parts=1):
    """A round of the streets: a pace out from the doors of its own part of town."""
    t = T.t
    out = []
    for e in T.es:
        o, d = e.get("outside"), e.get("door")
        if not o or not d or e.get("kind") in ("field",):
            continue
        a = (math.atan2(o[2] - t["z"], o[0] - t["x"]) + math.pi) / math.tau * parts
        if parts > 1 and int(a) % parts != part:
            continue
        out.append([o[0] + (o[0] - d[0]) * 3, o[1], o[2] + (o[2] - d[2]) * 3])
    rng.shuffle(out)
    keep = []
    for p in out:
        if all(abs(p[0] - q[0]) + abs(p[2] - q[2]) > 13 for q in keep):
            keep.append(p)
        if len(keep) >= n:
            break
    return _ring(keep, rng)


def lawn_beat(e, rng):
    x0, z0, x1, z1 = e["x0"], e["z0"], e["x1"], e["z1"]
    out = []
    for i, z in enumerate(range(z0 + 1, z1, 3)):
        xs = list(range(x0 + 1, x1, 6))
        out += [[x, e["y"] + 1, z] for x in (xs if i % 2 == 0 else xs[::-1])]
    return out[:40]


def floor_beat(e, rng, n=10):
    """Up and down the rooms anybody may go into."""
    out = []
    for r in e.get("rooms", ()):
        if (r.get("priv") or "public") in ("private", "home") or (r["x1"] - r["x0"]) * (r["z1"] - r["z0"]) < 12 or r["y"] > e["y"] + 6:
            continue
        for (x, z) in ((r["x0"] + 1, r["z0"] + 1), (r["x1"] - 1, r["z0"] + 1), (r["x1"] - 1, r["z1"] - 1), (r["x0"] + 1, r["z1"] - 1), ((r["x0"] + r["x1"]) // 2, (r["z0"] + r["z1"]) // 2)):
            out.append([x, r["y"], z])
    if len(out) < 2:
        out += [list(a["s"]) for a in e.get("anchors", ()) if a.get("s") and a["k"] in ("counter", "storage", "station", "decor", "table")]
    return out[:n]


def carry_beat(e, rng):
    """Between the two ends of a place."""
    st = [list(a["s"]) for a in e.get("anchors", ()) if a.get("s") and a["k"] in ("storage", "counter", "station", "workbench", "amount", "desk") and a["s"][1] <= e["y"] + 3]
    if len(st) < 2:
        return floor_beat(e, rng, 4)
    a = rng.choice(st)
    b = max(st, key=lambda q: math.dist(q, a) + rng.random() * 3)
    out = [a, b]
    if e.get("outside") and e.get("kind") in ("warehouse", "market_hall", "factory") or e.get("store") in ("fish_market", "general_store"):
        out.append(list(e["outside"])) if e.get("outside") else None
    return out if math.dist(a, b) > 2.5 else floor_beat(e, rng, 4)


def post_beat(T, rng, n=16):
    es = [e for e in T.es if e.get("outside") and (e.get("residents") or e.get("store"))]
    rng.shuffle(es)
    return _ring([list(e["outside"]) for e in es[:n]], rng)


def square_beat(T, rng):
    e = next((q for q in T.es if q.get("kind") == "plaza"), None)
    if e is None:
        return road_beat(T, rng, 3)
    x0, z0, x1, z1 = e["x0"], e["z0"], e["x1"], e["z1"]
    return [[x, e["y"] + 1, z] for x, z in ((x0 + 2, z0 + 2), (x1 - 2, z0 + 3), (x1 - 3, z1 - 2), (x0 + 3, z1 - 3))]


def _is(e, names):
    return e.get("store") in names or e.get("arch") in names or e.get("kind") in names


def town(T):
    """A town gets its machines on tracks.  T: populate.Town."""
    rng, t = random.Random(hash64(T.s.seed, "rounds", t_id(T.t))), T.t
    if T.lvl <= 0.0 or not T.es or T.size < 1:
        return
    tech = float(t.get("tech", 0.5) or 0.0)
    paved = t.get("culture") in PAVED or tech >= 0.6
    cold = t.get("biome") in ("tundra", "snowy_taiga", "snowy_peaks", "taiga", "alpine_meadow", "giant_taiga", "mountains", "highlands") or t.get("culture") == "frost"
    own = "town:%s" % t["id"]
    # the sweepers, each with its own part of the town
    n = SWEEPERS[min(4, T.size)] if paved else (1 if T.size >= 3 else 0)
    n = max(1 if n else 0, int(round(n * min(1.15, 0.45 + 0.7 * T.lvl))))
    for i in range(n):
        beat = road_beat(T, rng, 14, i, n)
        if len(beat) < 3:
            beat = road_beat(T, rng, 10)
        if len(beat) >= 2:
            T.sweeper(beat)
    for mdl, role, kind, places, chance, most, needs in PLACES:
        top = most[min(4, T.size)]
        if not top or needs == "cold" and not cold or needs == "rich" and T.wealth < 0.5 or needs == "poor" and T.wealth > 0.5:
            continue
        if not paved and mdl in ("vendor", "patrol", "courier", "plough"):
            continue
        spots = [e for e in T.es if _is(e, places)] if places else [None] * top
        rng.shuffle(spots)
        got = 0
        for e in spots:
            if got >= top:
                break
            if places and rng.random() > chance * min(1.0, 0.35 + 0.8 * T.lvl) or not places and rng.random() > min(1.0, 0.4 + 0.7 * T.lvl):
                continue
            beat = {"sweep": lambda: road_beat(T, rng, 12), "road": lambda: road_beat(T, rng, 16), "park": lambda: lawn_beat(e, rng), "clean": lambda: floor_beat(e, rng), "carry": lambda: carry_beat(e, rng),
                    "post": lambda: post_beat(T, rng), "shop": lambda: square_beat(T, rng), "beat": lambda: road_beat(T, rng, 9) if e is None else _round_about(e, T, rng),
                    "scrap": lambda: road_beat(T, rng, 10)}[kind]()
            if len(beat) < 2:
                continue
            d = T.unit("tracked", role, (e or {}).get("owner") or own, mdl=K.INDEX["tracked"][mdl])
            _give(d, kind, beat, rng)
            if e is not None:
                d["job"] = {"key": e["key"], "store": e.get("store")}
            p = beat[0]
            T.put(d, [p[0] + 0.5, p[1] + 0.02, p[2] + 0.5])
            got += 1


def t_id(t):
    return str(t["id"])


def _round_about(e, T, rng):
    """Round the outside of one building, and the street before it."""
    m = 2
    x0, z0, x1, z1, y = e["x0"] - m, e["z0"] - m, e["x1"] + m, e["z1"] + m, e["y"] + 1
    out = [[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]]
    if e.get("outside"):
        o = e["outside"]
        out.insert(rng.randrange(5), [o[0], o[1], o[2]])
    return out


def _give(d, kind, beat, rng):
    ad = d["android"]
    ad["beat"] = [[int(v) for v in p] for p in beat]
    ad["round"] = kind
    ad["beat_i"] = rng.randrange(len(beat))


def where(rec, now):
    """Where on its round it is, nobody having looked for a while: [x, y, z] or None."""
    ad = (rec or {}).get("android") or {}
    beat = ad.get("beat")
    if not beat or ad.get("at") or ad.get("carried") or (rec.get("party")):
        return None
    k = (int(now / LEG) + hash64(rec.get("id", ""), "leg") % len(beat)) % len(beat)
    ad["beat_i"] = k
    p = beat[k]
    return [p[0] + 0.5, p[1] + 0.02, p[2] + 0.5]


# ====================================================================== at work
def _under(w, x, y, z):
    """The block a body on column (x, z) stands on near height y, and the cell it stands in: (block, y) or None."""
    for yy in (y, y + 1, y - 1, y + 2, y - 2, y - 3):
        ok = nav.node_ok(w, x, yy, z)
        if ok and ok[1] >= 1.2:
            g = w.get(x, yy - 1, z)
            f = w.get(x, yy, z)
            if f and B.SHAPE[f] == "slab":
                g = f
            return g or 0, yy
    return None


def on_its_ground(w, p, ground, reach=7):
    """The nearest cell to p of the ground a round keeps to."""
    want = _ROAD if ground == "road" else _GREEN if ground == "green" else None
    x0, y0, z0 = int(math.floor(p[0])), int(math.floor(p[1])), int(math.floor(p[2]))
    if want is None:
        return nav.nearest_standable(w, x0, y0, z0, 2)
    best = None
    for r in range(reach + 1):
        for dx in range(-r, r + 1):
            for dz in (range(-r, r + 1) if abs(dx) == r else (-r, r)):
                u = _under(w, x0 + dx, y0, z0 + dz)
                if u is None or not want[u[0]]:
                    continue
                # (the middle of the road rather than its edge)
                mid = sum(1 for ax, az in ((2, 0), (-2, 0), (0, 2), (0, -2)) if (lambda q: q is not None and want[q[0]])(_under(w, x0 + dx + ax, u[1], z0 + dz + az)))
                sc = math.hypot(dx, dz) - mid * 0.9
                if best is None or sc < best[0]:
                    best = (sc, (x0 + dx, u[1], z0 + dz))
        if best is not None and r >= best[0] + 3:
            break
    return best[1] if best else None                              # (no road within reach of there: it is not a stop for this one)


def next_stop(n, ctx):
    """The next stop of its round, or None (it has none, or the way there is not in the world)."""
    beat = n.ad.get("beat")
    if not beat:
        return None
    i = (int(n.ad.get("beat_i", 0)) + 1) % len(beat)
    n.ad["beat_i"] = i
    p = beat[i]
    if (int(p[0]) >> 4, int(p[2]) >> 4) not in ctx.world.chunks:
        return None
    return on_its_ground(ctx.world, p, WORKS[n.ad.get("round", "sweep")][2])


def stay(n):
    a, b = WORKS[n.ad.get("round", "sweep")][3]
    return random.uniform(a, b)


def work(n, ctx, dt, moving):
    """What it does as it goes along: whatever lies in its way, on it, or under it."""
    kind = n.ad.get("round", "sweep")
    if kind not in CLEANS:
        return
    n.__dict__["_wk"] = k = n.__dict__.get("_wk", 0.0) + dt
    if k < 0.5:
        return
    n.__dict__["_wk"] = 0.0
    s, w = ctx.s, ctx.world
    try:
        st = getattr(s, "stains", None)
        if st is not None and kind != "park":
            for o in list(st.near(n.pos, 1.5))[:4]:
                st.wash(o.id, 0.5)
        x, y, z = int(math.floor(n.pos[0])), int(math.floor(n.pos[1] + 0.05)), int(math.floor(n.pos[2]))
        if kind in ("sweep", "road") and moving:
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for yy in (y, y + 1, y - 1):
                        if w.get(x + dx, yy, z + dz) == SNOW:
                            g = w.get(x + dx, yy - 1, z + dz)
                            if g and _ROAD[g]:
                                w.set(x + dx, yy, z + dz, 0, 0, ("android", n.id))
                            break
        if kind == "park" and moving:
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    v = w.get(x + dx, y, z + dz)
                    if v and _TUFT[v]:
                        w.set(x + dx, y, z + dz, 0, 0, ("android", n.id))
                        s.app.broadcast({"t": "fx", "kind": "andr", "a": "dust", "id": n.id, "pos": [x + dx + 0.5, y + 0.2, z + dz + 0.5]})
        pick_up(n, ctx)
    except Exception:
        errors.report("a machine at its round", who=n.id)


def _litter(en, now_age=45.0):
    it = en.item
    return en.owner is None and en.age > now_age and not it.get("fav") and not it.get("aid") and it.get("k") not in ("android_head",)


def pick_up(n, ctx):
    """Into the hopper with it.  (An arm is swept up like anything else.)"""
    from . import persona as AP
    hop = n.ad.setdefault("hopper", [])
    if len(hop) >= HOPPER:
        return False
    for en in ctx.s.entities.near(n.pos, 1.7):
        if not _litter(en):
            continue
        ctx.s.entities.remove(en.id)
        hop.append(dict(en.item))
        ctx.s.app.broadcast({"t": "pickup", "id": en.id, "by": n.id, "k": en.item["k"], "n": 1})
        if en.item.get("k") == PART:
            AP.say(ctx, n, "swept_limb", 0.8)
            n.mind.feel("sadness" if K.CLASS[n.ad["cls"]]["feel"] > 0.3 else "disgust", 0.12, None, "there was an arm in the gutter. I have it now", None, ctx.now())
        return True
    return False


def tip(n, ctx):
    """The end of the round: the hopper emptied - what was part of somebody into the breaker's bins, the rest gone for good."""
    hop = n.ad.get("hopper") or []
    if not hop:
        return 0
    m = ctx.s.androids
    e = next((q for q in ctx.s.townreg.buildings.get(n.town, ()) if q.get("store") == "android_recycler" and q.get("status") == "built"), None)
    k = 0
    for it in hop:
        if it.get("k") == PART and e is not None:
            m.works.stash(e, {a: v for a, v in it.items() if a not in ("pl", "fr")})
        k += 1
    n.ad["hopper"] = []
    n.ad["swept"] = int(n.ad.get("swept", 0)) + k
    return k


def in_the_way(n, ctx):
    """Whoever is standing right in front of it."""
    fx, fz = -math.sin(n.yaw), -math.cos(n.yaw)
    p, (x, y, z) = ctx.s.player, n.pos
    for o in (p, *ctx.active.values()):
        pos = o.pos
        dx = pos[0] - x
        if not -1.35 < dx < 1.35:                          # (a hundred people about, and one of them near, if any)
            continue
        dz = pos[2] - z
        d = math.hypot(dx, dz)
        if d < 1.35 and abs(pos[1] - y) < 1.2 and d > 0.05 and (dx * fx + dz * fz) / d > 0.55 and o is not n and (o is p or o.alive):
            return o
    return None
