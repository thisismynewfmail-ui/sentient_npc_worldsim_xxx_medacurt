"""Trees, bushes, fallen logs, bamboo and boulders of generation 2.

Every generator returns a list of (dx, dy, dz, block, meta) relative to its base: (0, 0, 0) is the first cell
above the ground (dy < 0 reaches into the ground: roots, half-buried boulders).  Shapes are built from logs
(meta 0 upright, 1 along x, 2 along z) and leaf clusters with ragged edges, so no two trees are alike:

  oak, oak_big     round crowns; big oaks spread three to five branches, each ending in its own cluster
  birch            tall and slender with a narrow crown
  spruce, pine     layered cones, alternating wide and narrow tiers, a spire on top
  redwood          giant: a 2x2 trunk 22-30 high with buttress roots and a crown only near the top
  maple_red/gold   dense round autumn crowns
  cherry           a trunk that forks into leaning boughs under wide flat blossom canopies
  willow           a soft crown with curtains of leaves hanging to the ground
  palm             a curved trunk with drooping fronds
  jungle(_big)     tall trunks hung with vines; big ones on 2x2 trunks
  acacia, dark, swamp, dead
  bush, fallen_log, bamboo, boulder
"""
import math

from . import blocks as B

LOG = B.LOG
LEAF = B.LEAVES
VINE = B.bid("vine")
BAMBOO = B.bid("bamboo")
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _blob(out, cx, cy, cz, r, leaf, rng, squash=1.0, fuzz=0.45):
    """A ragged ball of leaves (squash < 1 flattens it, > 1 stretches it upward)."""
    ri = int(math.ceil(r))
    ry = int(math.ceil(r * squash))
    r2 = r * r
    inner = (r - fuzz) ** 2
    for dy in range(-ry, ry + 1):
        yy = dy / squash
        for dx in range(-ri, ri + 1):
            for dz in range(-ri, ri + 1):
                d2 = dx * dx + dz * dz + yy * yy
                if d2 <= inner or (d2 <= r2 and rng.random() < 0.45):
                    out.append((cx + dx, cy + dy, cz + dz, leaf, 0))


def _disc(out, cx, y, cz, r, leaf, rng, ragged=0.35, skip_center=False):
    ri = int(math.ceil(r))
    for dx in range(-ri, ri + 1):
        for dz in range(-ri, ri + 1):
            d2 = dx * dx + dz * dz
            if skip_center and dx == 0 and dz == 0:
                continue
            if d2 <= (r - ragged) ** 2 or (d2 <= r * r and rng.random() < 0.5):
                out.append((cx + dx, y, cz + dz, leaf, 0))


def _branch(out, x, y, z, ang, length, log, rise=0.5):
    """A sloping branch of horizontal logs; returns its tip."""
    dx, dz = math.cos(ang), math.sin(ang)
    axis = 1 if abs(dx) >= abs(dz) else 2
    fx, fy, fz = float(x), float(y), float(z)
    tip = (x, y, z)
    for s in range(length):
        fx += dx
        fz += dz
        fy += rise
        tip = (int(round(fx)), int(round(fy)), int(round(fz)))
        out.append((tip[0], tip[1], tip[2], log, axis))
    return tip


def oak(rng, big=False, leaf=None, log=None):
    leaf = leaf or LEAF["oak"]
    log = log or LOG["oak"]
    out = []
    if not big:
        t = rng.randint(4, 6)
        for y in range(t):
            out.append((0, y, 0, log, 0))
        _blob(out, 0, t - 1, 0, rng.uniform(2.2, 2.7), leaf, rng, squash=0.75)
        _blob(out, 0, t + 1, 0, 1.4, leaf, rng)
        return out
    t = rng.randint(7, 10)
    for y in range(t):
        out.append((0, y, 0, log, 0))
    for k in range(rng.randint(3, 5)):
        ang = k * (math.tau / 4.5) + rng.uniform(-0.5, 0.5)
        by = rng.randint(max(3, t // 2), t - 2)
        tip = _branch(out, 0, by, 0, ang, rng.randint(2, 4), log, rise=0.45)
        _blob(out, tip[0], tip[1] + 1, tip[2], rng.uniform(2.1, 2.8), leaf, rng, squash=0.8)
    _blob(out, 0, t, 0, rng.uniform(2.6, 3.2), leaf, rng, squash=0.8)
    for dx, dz in N4:                                    # roots spread at the foot
        if rng.random() < 0.55:
            out.append((dx, 0, dz, log, 1 if dx else 2))
    return out


def birch(rng):
    out = []
    t = rng.randint(6, 9)
    for y in range(t):
        out.append((0, y, 0, LOG["birch"], 0))
    _blob(out, 0, t - 1, 0, rng.uniform(1.7, 2.1), LEAF["birch"], rng, squash=1.5)
    out.append((0, t + 1, 0, LEAF["birch"], 0))
    return out


def spruce(rng, tall=False, leaf=None, log=None):
    leaf = leaf or LEAF["spruce"]
    log = log or LOG["pine"]
    out = []
    t = rng.randint(15, 21) if tall else rng.randint(9, 14)
    for y in range(t):
        out.append((0, y, 0, log, 0))
    base = 2 if not tall else 4
    for y in range(base, t + 1):
        rel = (y - base) / float(max(1, t - base))
        r = (1.0 - rel) * (3.4 if not tall else 4.2) + 0.5
        if (t - y) % 2 == 1:
            r *= 0.6                                       # tiers: wide, narrow, wide ...
        _disc(out, 0, y, 0, r, leaf, rng, ragged=0.3, skip_center=y < t)
    out.append((0, t + 1, 0, leaf, 0))
    out.append((0, t + 2, 0, leaf, 0))
    return out


def redwood(rng, max_t=30):
    out = []
    t = min(max_t, rng.randint(22, 30))
    log = LOG["redwood"]
    leaf = LEAF["redwood"]
    for y in range(t):
        for dx in (0, 1):
            for dz in (0, 1):
                out.append((dx, y, dz, log, 0))
    # buttress roots flaring out at the foot
    for dx, dz in ((-1, 0), (-1, 1), (2, 0), (2, 1), (0, -1), (1, -1), (0, 2), (1, 2)):
        h = rng.randint(1, 3)
        for y in range(h):
            out.append((dx, y, dz, log, 0))
    y0 = int(t * 0.55)
    for y in range(y0, t + 3):
        rel = (y - y0) / float(t + 3 - y0)
        r = (1.0 - rel) * 4.2 + 1.2
        if (t - y) % 3 == 0:
            r *= 0.7
        ri = int(math.ceil(r))
        for dx in range(-ri, ri + 2):
            for dz in range(-ri, ri + 2):
                ex, ez = dx - 0.5, dz - 0.5
                d2 = ex * ex + ez * ez
                if d2 <= (r - 0.3) ** 2 or (d2 <= r * r and rng.random() < 0.5):
                    out.append((dx, y, dz, leaf, 0))
    for k in range(rng.randint(2, 4)):                    # a few bare branch stubs below the crown
        ang = rng.random() * math.tau
        by = rng.randint(int(t * 0.3), y0)
        tip = _branch(out, 0, by, 0, ang, 2, log, rise=0.0)
        _blob(out, tip[0], tip[1], tip[2], 1.2, leaf, rng)
    return out


def maple(rng, gold=False):
    out = []
    leaf = LEAF["golden"] if gold else LEAF["maple"]
    log = LOG["maple"]
    t = rng.randint(5, 7)
    for y in range(t):
        out.append((0, y, 0, log, 0))
    for k in range(rng.randint(1, 3)):
        tip = _branch(out, 0, t - 2, 0, rng.random() * math.tau, 2, log, rise=0.5)
        _blob(out, tip[0], tip[1] + 1, tip[2], 1.8, leaf, rng)
    _blob(out, 0, t, 0, rng.uniform(2.7, 3.2), leaf, rng, squash=0.85)
    return out


def cherry(rng):
    out = []
    log = LOG["cherry"]
    leaf = LEAF["blossom"]
    t = rng.randint(3, 4)
    for y in range(t):
        out.append((0, y, 0, log, 0))
    n = rng.randint(2, 3)
    a0 = rng.random() * math.tau
    for k in range(n):
        ang = a0 + k * math.tau / n + rng.uniform(-0.4, 0.4)
        tip = _branch(out, 0, t - 1, 0, ang, rng.randint(2, 4), log, rise=0.7)
        _blob(out, tip[0], tip[1] + 1, tip[2], rng.uniform(2.9, 3.6), leaf, rng, squash=0.5)
    return out


def willow(rng):
    out = []
    log = LOG["oak"]
    leaf = LEAF["willow"]
    t = rng.randint(5, 7)
    for y in range(t):
        out.append((0, y, 0, log, 0))
    crown = []
    _blob(crown, 0, t, 0, rng.uniform(3.0, 3.6), leaf, rng, squash=0.6)
    out += crown
    # curtains of leaves hang from the rim of the crown
    rim = {}
    for (x, y, z, b, m) in crown:
        if x * x + z * z >= 5:
            if (x, z) not in rim or y < rim[(x, z)]:
                rim[(x, z)] = y
    for (x, z), y in rim.items():
        if rng.random() < 0.7:
            for k in range(1, rng.randint(2, 5)):
                if y - k >= 1:
                    out.append((x, y - k, z, leaf, 0))
    return out


def palm(rng):
    out = []
    log = LOG["palm"]
    leaf = LEAF["palm"]
    t = rng.randint(6, 9)
    ldx, ldz = rng.choice(N4)
    x = z = 0
    for y in range(t):
        out.append((x, y, z, log, 0))
        if y in (t // 3, (2 * t) // 3) and rng.random() < 0.85:
            x += ldx
            z += ldz
    top = t
    out.append((x, top, z, leaf, 0))
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        L = rng.randint(3, 4) if (dx == 0 or dz == 0) else rng.randint(2, 3)
        for s in range(1, L + 1):
            dy = 0 if s < L - 1 else -1
            out.append((x + dx * s, top + dy, z + dz * s, leaf, 0))
    for dx, dz in N4:
        out.append((x + dx, top, z + dz, leaf, 0))
    return out


def jungle(rng, big=False, max_t=28):
    out = []
    log = LOG["jungle"]
    leaf = LEAF["jungle"]
    if not big:
        t = rng.randint(9, 15)
        for y in range(t):
            out.append((0, y, 0, log, 0))
        _blob(out, 0, t, 0, 3.0, leaf, rng, squash=0.6)
        for (dx, dz) in N4:
            for k in range(rng.randint(2, 6)):
                out.append((dx * 2, t - 2 - k, dz * 2, VINE, 0))
        return out
    t = min(max_t, rng.randint(16, 24))
    for y in range(t):
        for dx in (0, 1):
            for dz in (0, 1):
                out.append((dx, y, dz, log, 0))
    for k in range(rng.randint(2, 4)):
        tip = _branch(out, 0, rng.randint(t // 2, t - 4), 0, rng.random() * math.tau, 3, log, rise=0.4)
        _blob(out, tip[0], tip[1] + 1, tip[2], 2.4, leaf, rng, squash=0.7)
    _blob(out, 0, t, 0, 4.2, leaf, rng, squash=0.55)
    for (dx, dz) in ((-1, 0), (2, 0), (0, -1), (0, 2), (-1, 1), (2, 1)):
        for k in range(rng.randint(3, 9)):
            out.append((dx, t - 3 - k, dz, VINE, 0))
    return out


def acacia(rng):
    out = []
    t = rng.randint(4, 6)
    bx, bz = rng.choice(N4)
    for y in range(t):
        sx = bx if y >= t - 2 else 0
        sz = bz if y >= t - 2 else 0
        out.append((sx, y, sz, LOG["acacia"], 0))
    _disc(out, bx, t, bz, 3.4, LEAF["acacia"], rng, ragged=0.5)
    _disc(out, bx, t + 1, bz, 1.6, LEAF["acacia"], rng)
    return out


def dark(rng):
    out = []
    t = rng.randint(6, 8)
    for y in range(t):
        for dx in (0, 1):
            for dz in (0, 1):
                out.append((dx, y, dz, LOG["dark"], 0))
    _blob(out, 0, t, 0, rng.uniform(3.4, 4.0), LEAF["dark"], rng, squash=0.6)
    _blob(out, 1, t, 1, 2.6, LEAF["dark"], rng, squash=0.6)
    return out


def swamp_oak(rng):
    out = oak(rng, leaf=LEAF["oak"], log=LOG["dark"])
    for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        for k in range(rng.randint(1, 3)):
            out.append((dx, 2 - k, dz, VINE, 0))
    return out


def dead(rng):
    out = []
    t = rng.randint(3, 6)
    for y in range(t):
        out.append((0, y, 0, LOG["dead"], 0))
    dx, dz = rng.choice(N4)
    out.append((dx, t - 2, dz, LOG["dead"], 1 if dx else 2))
    if rng.random() < 0.5:
        ex, ez = rng.choice(N4)
        out.append((ex, t - 3, ez, LOG["dead"], 1 if ex else 2))
    return out


def bush(rng, leaf, log=None):
    out = []
    if log is not None and rng.random() < 0.5:
        out.append((0, 0, 0, log, 0))
    _blob(out, 0, 0, 0, rng.uniform(1.1, 1.7), leaf, rng, squash=0.7)
    return out


def fallen_log(rng, log, moss=None):
    out = []
    L = rng.randint(3, 6)
    along_x = rng.random() < 0.5
    for s in range(L):
        x, z = (s, 0) if along_x else (0, s)
        out.append((x, 0, z, log, 1 if along_x else 2))
        if moss is not None and rng.random() < 0.45:
            out.append((x, 1, z, moss, 0))
    return out


def bamboo(rng, n=None):
    out = []
    for k in range(n or rng.randint(3, 7)):
        x, z = rng.randint(-1, 1), rng.randint(-1, 1)
        for y in range(rng.randint(5, 13)):
            out.append((x, y, z, BAMBOO, 0))
    return out


def boulder(rng, rocks):
    """One to three lumps of rock, half sunk into the ground."""
    out = []
    for k in range(rng.randint(1, 3)):
        r = rng.uniform(1.2, 2.3)
        cx, cz = rng.randint(-1, 1) * k, rng.randint(-1, 1) * k
        cy = rng.uniform(-0.6, 0.3)
        ri = int(math.ceil(r))
        rock = rocks[rng.randrange(len(rocks))]
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                for dz in range(-ri, ri + 1):
                    yy = (dy - cy) * 1.25
                    d2 = dx * dx + dz * dz + yy * yy
                    if d2 <= r * r - (0.6 if rng.random() < 0.3 else 0):
                        out.append((cx + dx, dy, cz + dz, rock, 0))
    return out


def tree(kind, rng, max_t=30):
    """A tree by kind name (unknown names give a small oak)."""
    if kind == "oak":
        return oak(rng)
    if kind == "oak_big":
        return oak(rng, big=True)
    if kind == "birch":
        return birch(rng)
    if kind == "spruce":
        return spruce(rng)
    if kind == "spruce_tall":
        return spruce(rng, tall=True)
    if kind == "pine":
        return spruce(rng, leaf=LEAF["pine"])
    if kind == "redwood":
        return redwood(rng, max_t)
    if kind == "maple_red":
        return maple(rng)
    if kind == "maple_gold":
        return maple(rng, gold=True)
    if kind == "cherry":
        return cherry(rng)
    if kind == "willow":
        return willow(rng)
    if kind == "palm":
        return palm(rng)
    if kind == "jungle":
        return jungle(rng)
    if kind == "jungle_big":
        return jungle(rng, big=True, max_t=max_t)
    if kind == "acacia":
        return acacia(rng)
    if kind == "dark":
        return dark(rng)
    if kind == "swamp":
        return swamp_oak(rng)
    if kind == "dead":
        return dead(rng)
    return oak(rng)


# the reach of the widest crowns and roots from the trunk: chunks generate trees rooted this far outside them
REACH = 6
TALLEST = {"redwood": 34, "jungle_big": 30, "spruce_tall": 25}


# ======================================================================================================== generation 3
# The trees and ground features of generation-3 worlds (sentient/world/terrain2.py, only where ctx.g3).  Nothing above
# changes, and worlds made before generation 3 never call anything below.
#
# Every block of a generation-3 tree is joined face to face to its trunk, and the trunk to the ground, so nothing
# floats: limbs and fronds are paths of single face steps (_path), leaf clusters grow outward from their middle cell (a
# cell at the ragged edge is taken only where the cell inward of it was: _ball, _tier) and every cluster's middle sits on
# a limb's tip or another cluster's middle; curtains, blossom drips and vines hang from the leaf above them.  Wide trunks,
# buttresses, roots and stems reach three blocks below their base ("feet", placed only into air and plants), so a 2x2
# trunk on uneven ground stands on the ground on every side.  `s` scales a tree: wetter land grows bigger trees, high
# land smaller ones (terrain2._vigor3).
#
#   oak3, oak_wide3        round oaks; broad field oaks with long low limbs
#   giant_oak              old growth: a 2x2 trunk with buttresses and roots, five to seven thick limbs (most forked)
#                          and a broad crown in layers
#   giant_dark             an ancient of the dark forest: a 2x2 trunk under a wide, flat canopy in two tiers
#   dark3                  dark oaks on 2x2 trunks
#   birch3, aspen          slender birches (a quarter of them twin-stemmed); golden aspens
#   spruce3, spruce_snow3  layered spruces whose wide tiers droop at the tips (cold ones narrow and dense, to carry snow)
#   pine3                  tall pines, bare below a high crown
#   krummholz              a spruce stunted and bent by the wind at the tree line
#   giant_spruce, redwood3 the giants of the giant taiga on 2x2 trunks
#   maple3, maple_red3, maple_gold3   autumn maples, every cluster of the crown red, orange or gold, speckled
#   cherry3                blossom trees: boughs spreading under flat clouds of blossom that drip toward the ground
#   willow3                weeping willows: arching limbs, a dome and curtains hanging to head height (or the water)
#   palm3                  palms with curving trunks and arching fronds (lean: the way a cluster leans out)
#   acacia3, baobab        flat-topped acacias on forked trunks; baobabs with bottle trunks and stubby limbs
#   jungle3, jungle_giant  jungle trees with buttress roots and hanging vines; emergent giants above the canopy
#   swamp3                 swamp oaks with knees and hanging vines
#   snag, snag_big         dead trees, broken
#   bush3, bamboo3 (a grove of stems with leaf tufts), boulder3 (lumps sunk into the ground, mossy in wet lands),
#   fallen_log3 (a stump, then the trunk along the ground with moss on it and mushrooms beside it), stump3,
#   termite_mound, rock_columns (basalt columns, outcrops of rock)
_BALLS = {}
_TIERS = {}


def _ball_cells(ri, ry, sq):
    """The cells of a cluster's box, nearest the middle first, each with its parent: the cell one face step inward along
    the axis it is farthest out on (always nearer the middle, so it comes earlier)."""
    key = (ri, ry, sq)
    t = _BALLS.get(key)
    if t is None:
        cells = []
        for dy in range(-ry, ry + 1):
            yy = dy / sq
            for dx in range(-ri, ri + 1):
                for dz in range(-ri, ri + 1):
                    d2 = dx * dx + dz * dz + yy * yy
                    if dx == 0 and dy == 0 and dz == 0:
                        par = None
                    else:
                        ax, ay, az = abs(dx), abs(yy), abs(dz)
                        if ax >= ay and ax >= az:
                            par = (dx - (1 if dx > 0 else -1), dy, dz)
                        elif az >= ay:
                            par = (dx, dy, dz - (1 if dz > 0 else -1))
                        else:
                            par = (dx, dy - (1 if dy > 0 else -1), dz)
                    cells.append((d2, dx, dy, dz, par))
        cells.sort(key=lambda c: (c[0], c[2], c[1], c[3]))
        t = _BALLS[key] = cells
    return t


def _ball(out, cx, cy, cz, r, blk, rng, sq=1.0, fill=0.45, fuzz=0.5):
    """A ragged cluster (an ellipsoid, squashed by sq) grown out from its middle cell: solid within r - fuzz, and at the
    edge a cell is taken (fill of them) only where its parent was - every cell is joined to the middle.  Returns the
    offsets taken."""
    sq = round(min(1.6, max(0.35, sq)), 2)
    ri = int(math.ceil(r))
    ry = int(math.ceil(r * sq))
    r2 = r * r
    inner = (r - fuzz) * (r - fuzz) if r > fuzz else 0.0
    got = set()
    for (d2, dx, dy, dz, par) in _ball_cells(ri, ry, sq):
        if d2 > r2:
            break
        if d2 <= inner or (par in got and rng.random() < fill):
            got.add((dx, dy, dz))
            out.append((cx + dx, cy + dy, cz + dz, blk, 0))
    return got


def _tier_cells(ri, even):
    key = (ri, even)
    t = _TIERS.get(key)
    if t is None:
        c = 0.5 if even else 0.0
        cells = []
        for dx in range(-ri, ri + 1 + (1 if even else 0)):
            for dz in range(-ri, ri + 1 + (1 if even else 0)):
                ex, ez = dx - c, dz - c
                if abs(ex) <= c and abs(ez) <= c:
                    par = None                                    # the middle: the trunk (or the leaves over it)
                elif abs(ex) >= abs(ez):
                    par = (dx - (1 if ex > 0 else -1), dz)
                else:
                    par = (dx, dz - (1 if ez > 0 else -1))
                cells.append((ex * ex + ez * ez, dx, dz, par))
        cells.sort(key=lambda q: (q[0], q[1], q[2]))
        t = _TIERS[key] = cells
    return t


def _tier(out, cx, y, cz, r, blk, rng, fill=0.5, ragged=0.35, even=False, middle=False):
    """A flat layer of leaves round a trunk (a 2x2 one when even), every cell joined to the middle through the layer; the
    middle itself gets leaves only when `middle` (a layer above the trunk).  Returns the (dx, dz) taken."""
    ri = int(math.ceil(r))
    r2 = r * r
    inner = (r - ragged) * (r - ragged) if r > ragged else 0.0
    got = set()
    for (d2, dx, dz, par) in _tier_cells(ri, even):
        if par is None:
            got.add((dx, dz))
            if middle:
                out.append((cx + dx, y, cz + dz, blk, 0))
            continue
        if d2 > r2:
            break
        if d2 <= inner or (par in got and rng.random() < fill):
            got.add((dx, dz))
            out.append((cx + dx, y, cz + dz, blk, 0))
    return got


def _path(out, a, b, blk, axis=True):
    """Blocks from a (not included) to b, one face step at a time, the way with most still to go first: a limb or a frond
    joined face to face all along.  Logs lie along their step (meta 1 along x, 2 along z, 0 upright).  Returns b."""
    x, y, z = a
    bx, by, bz = b
    n = 0
    while (x != bx or y != by or z != bz) and n < 80:
        n += 1
        dx, dy, dz = bx - x, by - y, bz - z
        adx, ady, adz = abs(dx), abs(dy), abs(dz)
        if adx >= adz and adx >= ady:
            x += 1 if dx > 0 else -1
            m = 1
        elif adz >= ady:
            z += 1 if dz > 0 else -1
            m = 2
        else:
            y += 1 if dy > 0 else -1
            m = 0
        out.append((x, y, z, blk, m if axis else 0))
    return (x, y, z)


def _limb(out, base, ang, length, rise, log):
    """A limb from a trunk cell `base` out along `ang` and up by `rise`; returns its tip (base itself if it has none)."""
    return _path(out, base, (base[0] + int(round(math.cos(ang) * length)), base[1] + rise,
                             base[2] + int(round(math.sin(ang) * length))), log)


def _hang(out, cells, blk, rng, p, lo, hi, floor=1, meta=None, away=None):
    """Hang columns of blk (p of them, lo..hi long) under the lowest cell of every column of `cells` (absolute), never
    below `floor` above the ground and never nearer the trunk than `away` = (x, z, squared distance): each hanging block
    is joined to the one above it, up to the cluster."""
    low = {}
    for (x, y, z) in cells:
        if (x, z) not in low or y < low[(x, z)]:
            low[(x, z)] = y
    for (x, z) in sorted(low):
        if away is not None and (x - away[0]) ** 2 + (z - away[1]) ** 2 < away[2]:
            continue
        if rng.random() >= p:
            continue
        y = low[(x, z)]
        for k in range(1, rng.randint(lo, hi) + 1):
            if y - k < floor:
                break
            out.append((x, y - k, z, blk, rng.randint(0, 3) if meta is None else meta))


def _cells(blocks):
    return [(x, y, z) for (x, y, z, _b, _m) in blocks]


def _trunk2(out, t, log, feet=3):
    """A 2x2 trunk (cells (0..1, 0..1)) t high, with feet."""
    for y in range(-feet, t):
        for dx in (0, 1):
            for dz in (0, 1):
                out.append((dx, y, dz, log, 0))


_FLARE = ((-1, 0, -1, 0), (-1, 1, -1, 0), (2, 0, 1, 0), (2, 1, 1, 0), (0, -1, 0, -1), (1, -1, 0, -1), (0, 2, 0, 1), (1, 2, 0, 1))


def _flare(out, rng, log, tall=3):
    """Buttresses against the sides of a 2x2 trunk, some with a root running out along the ground (all with feet)."""
    for (bx, bz, ox, oz) in _FLARE:
        hb = rng.randint(0, tall)
        for y in range(-3, hb):
            out.append((bx, y, bz, log, 0))
        if hb >= 1 and rng.random() < 0.45:
            for k in range(1, rng.randint(1, 3) + 1):
                x, z = bx + ox * k, bz + oz * k
                out.append((x, 0, z, log, 1 if ox else 2))
                out.append((x, -1, z, log, 0))
                out.append((x, -2, z, log, 0))


def _side(ang):
    """The cell of a 2x2 trunk on the side a limb at `ang` leaves from."""
    return (1 if math.cos(ang) > 0 else 0, 1 if math.sin(ang) > 0 else 0)


def _pick(rng, table):
    tot = sum(w for _, w in table)
    r = rng.random() * tot
    for k, w in table:
        r -= w
        if r <= 0:
            return k
    return table[-1][0]


def oak3(rng, s=1.0, leaf=None, log=None, fill=0.45):
    leaf = leaf or LEAF["oak"]
    log = log or LOG["oak"]
    out, lv = [], []
    t = max(4, int(round(rng.randint(5, 7) * s)))
    for y in range(t):
        out.append((0, y, 0, log, 0))
    for k in range(rng.randint(2, 3)):
        tip = _limb(out, (0, rng.randint(max(2, t // 2), t - 1), 0), rng.random() * math.tau, rng.uniform(1.0, 2.6) * s,
                    rng.randint(1, 2), log)
        _ball(lv, tip[0], tip[1] + 1, tip[2], rng.uniform(1.7, 2.3) * s, leaf, rng, sq=0.8, fill=fill)
    _ball(lv, 0, t, 0, rng.uniform(2.3, 2.9) * s, leaf, rng, sq=0.8, fill=fill)
    return out + lv


def oak_wide3(rng, s=1.0):
    leaf, log = LEAF["oak"], LOG["oak"]
    out, lv = [], []
    t = max(4, int(round(rng.randint(4, 6) * s)))
    for y in range(t):
        out.append((0, y, 0, log, 0))
    n = rng.randint(4, 6)
    a0 = rng.random() * math.tau
    for k in range(n):
        ang = a0 + k * math.tau / n + rng.uniform(-0.4, 0.4)
        tip = _limb(out, (0, rng.randint(max(2, t - 3), t - 1), 0), ang, rng.uniform(2.4, 3.8) * s, rng.randint(1, 2), log)
        _ball(lv, tip[0], tip[1] + 1, tip[2], rng.uniform(1.9, 2.5) * s, leaf, rng, sq=0.65, fill=0.45)
    _ball(lv, 0, t, 0, rng.uniform(2.6, 3.1) * s, leaf, rng, sq=0.6, fill=0.45)
    return out + lv


def giant_oak(rng, s=1.0, leaf=None, log=None, max_t=30):
    leaf = leaf or LEAF["oak"]
    log = log or LOG["oak"]
    out, lv = [], []
    t = max(9, min(max_t - 8, int(round(rng.randint(10, 14) * s))))
    _trunk2(out, t, log)
    _flare(out, rng, log, 3)
    nl = rng.randint(6, 8)
    a0 = rng.random() * math.tau
    for k in range(nl):
        ang = a0 + k * math.tau / nl + rng.uniform(-0.35, 0.35)
        sx, sz = _side(ang)
        n0 = len(out)
        tip = _limb(out, (sx, rng.randint(int(t * 0.4), t - 2), sz), ang, rng.uniform(3.8, 5.4) * s, rng.randint(2, 3), log)
        if len(out) - n0 >= 4:
            mx, my, mz = out[n0 + (len(out) - n0) // 2][:3]            # leaves along the limb too: a full, layered crown
            _ball(lv, mx, my + 1, mz, rng.uniform(1.8, 2.4) * s, leaf, rng, sq=0.6, fill=0.5)
        if rng.random() < 0.65:
            tip2 = _limb(out, tip, ang + rng.uniform(-0.9, 0.9), rng.uniform(1.5, 2.5), rng.randint(1, 2), log)
            _ball(lv, tip2[0], tip2[1] + 1, tip2[2], rng.uniform(2.3, 3.0) * s, leaf, rng, sq=0.55, fill=0.5)
        _ball(lv, tip[0], tip[1] + 1, tip[2], rng.uniform(2.6, 3.4) * s, leaf, rng, sq=0.55, fill=0.5)
    _ball(lv, 0, t, 0, rng.uniform(3.2, 4.0) * s, leaf, rng, sq=0.6, fill=0.5)
    _ball(lv, 1, t, 1, rng.uniform(2.6, 3.2) * s, leaf, rng, sq=0.6, fill=0.5)
    return out + lv


def giant_dark(rng, s=1.0, max_t=30):
    leaf, log = LEAF["dark"], LOG["dark"]
    out, lv = [], []
    t = max(7, min(max_t - 6, int(round(rng.randint(8, 11) * s))))
    _trunk2(out, t, log)
    _flare(out, rng, log, 2)
    nl = rng.randint(5, 6)
    a0 = rng.random() * math.tau
    for k in range(nl):
        ang = a0 + k * math.tau / nl + rng.uniform(-0.3, 0.3)
        sx, sz = _side(ang)
        tip = _limb(out, (sx, rng.randint(t - 4, t - 1), sz), ang, rng.uniform(3.0, 4.5) * s, rng.randint(1, 2), log)
        _ball(lv, tip[0], tip[1] + 1, tip[2], rng.uniform(3.0, 3.8) * s, leaf, rng, sq=0.45, fill=0.55)
    _ball(lv, 0, t, 0, rng.uniform(3.6, 4.4) * s, leaf, rng, sq=0.45, fill=0.55)
    _ball(lv, 1, t + 1, 1, rng.uniform(2.4, 3.0) * s, leaf, rng, sq=0.5, fill=0.55)    # (over the trunk's top cell)
    return out + lv


def dark3(rng, s=1.0):
    leaf, log = LEAF["dark"], LOG["dark"]
    out, lv = [], []
    t = max(5, int(round(rng.randint(6, 8) * s)))
    _trunk2(out, t, log)
    for k in range(rng.randint(1, 3)):
        ang = rng.random() * math.tau
        sx, sz = _side(ang)
        tip = _limb(out, (sx, rng.randint(t - 3, t - 1), sz), ang, rng.uniform(1.5, 2.6) * s, 1, log)
        _ball(lv, tip[0], tip[1] + 1, tip[2], rng.uniform(2.0, 2.6) * s, leaf, rng, sq=0.6, fill=0.55)
    _ball(lv, 0, t, 0, rng.uniform(3.2, 3.8) * s, leaf, rng, sq=0.6, fill=0.55)
    _ball(lv, 1, t, 1, rng.uniform(2.4, 2.8) * s, leaf, rng, sq=0.6, fill=0.55)
    return out + lv


def birch3(rng, s=1.0, leaf=None):
    leaf = leaf or LEAF["birch"]
    log = LOG["birch"]
    out, lv = [], []
    t = max(5, int(round(rng.randint(7, 11) * s)))
    for y in range(t):
        out.append((0, y, 0, log, 0))
    twin = None
    if rng.random() < 0.25:
        ox, oz = N4[rng.randrange(4)]
        t2 = t - rng.randint(1, 3)
        for y in range(-3, t2):
            out.append((ox, y, oz, log, 0))
        twin = (ox, t2, oz)
    for y in range(t - 1, max(1, int(t * 0.5)), -2):
        _ball(lv, 0, y, 0, rng.uniform(1.3, 1.8) * s, leaf, rng, sq=1.2, fill=0.45)
    lv.append((0, t, 0, leaf, 0))
    lv.append((0, t + 1, 0, leaf, 0))
    if twin:
        _ball(lv, twin[0], twin[1] - 1, twin[2], rng.uniform(1.2, 1.6) * s, leaf, rng, sq=1.2, fill=0.45)
        lv.append((twin[0], twin[1], twin[2], leaf, 0))
    return out + lv


def spruce3(rng, s=1.0, cold=False, leaf=None, log=None, max_t=30):
    leaf = leaf or LEAF["spruce"]
    log = log or LOG["pine"]
    out, lv = [], []
    if cold:
        t, w = rng.randint(8, 12), rng.uniform(2.5, 3.1) * s
    else:
        t, w = rng.randint(10, 15), rng.uniform(2.9, 3.7) * s
    t = max(6, min(max_t - 4, int(round(t * s))))
    for y in range(t):
        out.append((0, y, 0, log, 0))
    base = 1 if cold else rng.randint(2, 3)
    top = t + 1                                                       # the leaves close over the trunk, then the spire
    for y in range(base, top + 1):
        rel = (y - base) / float(max(1, top - base))
        r = (1.0 - rel) ** 0.85 * w + 1.0
        wide = (top - y) % 2 == 0
        if not wide:
            r = max(1.0, r - 1.5)                                     # tiers: wide, narrow, wide ... (never a bare trunk)
        got = _tier(lv, 0, y, 0, r, leaf, rng, fill=0.55 if cold else 0.5, middle=True)
        if wide and r > 1.6:
            lim = (r - 1.0) * (r - 1.0)
            for (dx, dz) in sorted(got):
                if dx * dx + dz * dz >= lim and rng.random() < (0.45 if cold else 0.25):
                    lv.append((dx, y - 1, dz, leaf, 0))               # the tips of a wide tier droop
    lv.append((0, top + 1, 0, leaf, 0))
    lv.append((0, top + 2, 0, leaf, 0))
    return out + lv


def pine3(rng, s=1.0, max_t=30):
    leaf, log = LEAF["pine"], LOG["pine"]
    out, lv = [], []
    t = max(8, min(max_t - 3, int(round(rng.randint(11, 16) * s))))
    for y in range(t):
        out.append((0, y, 0, log, 0))
    for k in range(rng.randint(3, 5)):
        tip = _limb(out, (0, rng.randint(int(t * 0.62), t - 1), 0), rng.random() * math.tau, rng.uniform(1.2, 2.8), rng.randint(0, 1), log)
        _ball(lv, tip[0], tip[1] + 1, tip[2], rng.uniform(1.6, 2.3) * s, leaf, rng, sq=0.55, fill=0.5)
    _ball(lv, 0, t, 0, rng.uniform(2.0, 2.7) * s, leaf, rng, sq=0.6, fill=0.5)
    return out + lv


def krummholz(rng, s=1.0):
    leaf, log = LEAF["spruce"], LOG["pine"]
    out, lv = [], []
    t = rng.randint(2, 4)
    ox, oz = N4[rng.randrange(4)]
    for y in range(t):
        out.append((0, y, 0, log, 0))
    out.append((ox, t - 1, oz, log, 1 if ox else 2))                 # bent over by the wind
    _ball(lv, ox, t - 1, oz, rng.uniform(1.4, 1.9), leaf, rng, sq=0.6, fill=0.55)
    _ball(lv, 0, t - 1, 0, rng.uniform(1.0, 1.5), leaf, rng, sq=0.7, fill=0.5)
    _ball(lv, ox, t - 2, oz, rng.uniform(1.0, 1.4), leaf, rng, sq=0.7, fill=0.5)
    return out + lv


def giant_spruce(rng, s=1.0, leaf=None, log=None, max_t=34):
    leaf = leaf or LEAF["spruce"]
    log = log or LOG["pine"]
    out, lv = [], []
    t = max(16, min(max_t - 4, int(round(rng.randint(24, 30) * s))))
    _trunk2(out, t, log)
    _flare(out, rng, log, 2)
    base = int(t * 0.3)
    top = t + 1
    w = rng.uniform(4.2, 5.2) * s
    for y in range(base, top + 1):
        rel = (y - base) / float(max(1, top - base))
        r = (1.0 - rel) ** 0.85 * w + 1.2
        wide = (top - y) % 3 != 1
        if not wide:
            r = max(1.2, r - 1.6)
        got = _tier(lv, 0, y, 0, r, leaf, rng, fill=0.5, even=True, middle=True)
        if wide and r > 2.2:
            lim = (r - 1.0) * (r - 1.0)
            for (dx, dz) in sorted(got):
                if (dx - 0.5) ** 2 + (dz - 0.5) ** 2 >= lim and rng.random() < 0.3:
                    lv.append((dx, y - 1, dz, leaf, 0))
    for y in range(top + 1, top + 3):
        lv.append((0, y, 0, leaf, 0))
    return out + lv


def redwood3(rng, s=1.0, max_t=34):
    log, leaf = LOG["redwood"], LEAF["redwood"]
    out, lv = [], []
    t = max(18, min(max_t - 3, int(round(rng.randint(24, 31) * s))))
    _trunk2(out, t, log)
    _flare(out, rng, log, 4)
    y0 = int(t * 0.55)
    for k in range(rng.randint(2, 4)):                              # a few short limbs below the crown
        ang = rng.random() * math.tau
        sx, sz = _side(ang)
        tip = _limb(out, (sx, rng.randint(int(t * 0.3), y0), sz), ang, rng.uniform(1.5, 2.5), 1, log)
        _ball(lv, tip[0], tip[1] + 1, tip[2], rng.uniform(1.3, 1.8), leaf, rng, sq=0.7, fill=0.5)
    for y in range(y0, t + 2):
        rel = (y - y0) / float(t + 2 - y0)
        r = (1.0 - rel) * rng.uniform(3.6, 4.2) * s + 1.2
        if (t - y) % 3 == 0:
            r = max(1.2, r * 0.7)
        _tier(lv, 0, y, 0, r, leaf, rng, fill=0.5, even=True, middle=True)
    lv.append((0, t + 2, 0, leaf, 0))
    return out + lv


MAPLE_MIX = {"maple3": ((LEAF["maple"], 5), (LEAF["autumn"], 2), (LEAF["golden"], 2)),
             "maple_red3": ((LEAF["maple"], 6), (LEAF["autumn"], 1)),
             "maple_gold3": ((LEAF["golden"], 6), (LEAF["autumn"], 1))}


def maple3(rng, s=1.0, mix=None):
    """An autumn maple: every cluster of the crown has a colour of its own (red, orange or gold), speckled with the others."""
    mix = mix or MAPLE_MIX["maple3"]
    log = LOG["maple"]
    out, lv = [], []
    t = max(4, int(round(rng.randint(5, 7) * s)))
    for y in range(t):
        out.append((0, y, 0, log, 0))
    clusters = []
    for k in range(rng.randint(2, 4)):
        tip = _limb(out, (0, rng.randint(max(2, t - 3), t - 1), 0), rng.random() * math.tau, rng.uniform(1.5, 2.8) * s, rng.randint(1, 2), log)
        clusters.append((tip[0], tip[1] + 1, tip[2], rng.uniform(2.0, 2.6) * s))
    clusters.append((0, t, 0, rng.uniform(2.6, 3.2) * s))
    for (cx, cy, cz, r) in clusters:
        n0 = len(lv)
        _ball(lv, cx, cy, cz, r, _pick(rng, mix), rng, sq=0.85, fill=0.5)
        for i in range(n0, len(lv)):
            if rng.random() < 0.14:
                x, y, z, _b, m = lv[i]
                lv[i] = (x, y, z, _pick(rng, mix), m)
    return out + lv


def cherry3(rng, s=1.0):
    log, leaf = LOG["cherry"], LEAF["blossom"]
    out, lv = [], []
    t = rng.randint(3, 5)
    for y in range(t):
        out.append((0, y, 0, log, 0))
    n = rng.randint(3, 4)
    a0 = rng.random() * math.tau
    for k in range(n):
        ang = a0 + k * math.tau / n + rng.uniform(-0.4, 0.4)
        tip = _limb(out, (0, t - 1, 0), ang, rng.uniform(2.6, 4.0) * s, rng.randint(2, 3), log)
        got = _ball(lv, tip[0], tip[1] + 1, tip[2], rng.uniform(2.6, 3.3) * s, leaf, rng, sq=0.5, fill=0.5)
        _hang(lv, [(tip[0] + dx, tip[1] + 1 + dy, tip[2] + dz) for (dx, dy, dz) in sorted(got)], leaf, rng, 0.14, 1, 2, floor=2, meta=0)
    _ball(lv, 0, t, 0, rng.uniform(1.8, 2.4) * s, leaf, rng, sq=0.6, fill=0.5)
    return out + lv


def willow3(rng, s=1.0):
    log, leaf = LOG["oak"], LEAF["willow"]
    out, lv = [], []
    t = max(4, int(round(rng.randint(5, 7) * s)))
    x = z = 0
    bend = rng.randint(2, max(2, t - 2)) if rng.random() < 0.6 else None
    ox, oz = N4[rng.randrange(4)]
    for y in range(t):
        out.append((x, y, z, log, 0))
        if bend is not None and y == bend:
            x += ox
            z += oz
            out.append((x, y, z, log, 1 if ox else 2))
    top = (x, t - 1, z)
    n = rng.randint(4, 6)
    a0 = rng.random() * math.tau
    for k in range(n):
        ang = a0 + k * math.tau / n + rng.uniform(-0.4, 0.4)
        tip = _limb(out, top, ang, rng.uniform(2.0, 3.4) * s, rng.randint(0, 1), log)
        _ball(lv, tip[0], tip[1] + 1, tip[2], rng.uniform(2.0, 2.6) * s, leaf, rng, sq=0.6, fill=0.5)
    _ball(lv, x, t, z, rng.uniform(2.6, 3.2) * s, leaf, rng, sq=0.6, fill=0.5)
    # curtains to head height (now and then nearly to the ground)
    _hang(lv, _cells(lv), leaf, rng, 0.8, 2, 7, floor=2 if rng.random() < 0.7 else 1, meta=0, away=(x, z, 3.0))
    return out + lv


def palm3(rng, s=1.0, lean=None):
    log, leaf = LOG["palm"], LEAF["palm"]
    out, lv = [], []
    t = rng.randint(8, 12) + (1 if s > 1.1 else 0) - (1 if s < 0.8 else 0)       # palms stay tall: a slim trunk, a small crown
    ox, oz = lean if lean else N4[rng.randrange(4)]
    x = z = 0
    steps = {y for y in (int(t * 0.35), int(t * 0.6), int(t * 0.8), t - 2) if 1 <= y < t - 1 and rng.random() < 0.7}
    for y in range(t):
        out.append((x, y, z, log, 0))
        if y in steps:
            x += ox
            z += oz
            out.append((x, y, z, log, 1 if ox else 2))            # the trunk curves out, face to face
    lv.append((x, t, z, leaf, 0))
    lv.append((x, t + 1, z, leaf, 0))
    a0 = rng.random() * math.tau
    n = rng.randint(6, 8)
    for k in range(n):
        ang = a0 + k * math.tau / n + rng.uniform(-0.15, 0.15)
        L = rng.uniform(3.2, 4.6) * min(1.1, max(0.9, s))
        ca, sa = math.cos(ang), math.sin(ang)
        # a frond: out from the crown just over the top of the trunk, then hanging at its tip
        reach = (x + int(round(ca * (L - 1))), t + 1, z + int(round(sa * (L - 1))))
        tip = _path(lv, (x, t + 1, z), reach, leaf, axis=False)
        end = (x + int(round(ca * L)), t + 1, z + int(round(sa * L)))
        tip = _path(lv, tip, end, leaf, axis=False)
        for k2 in range(1, rng.randint(2, 3) + 1):
            lv.append((tip[0], tip[1] - k2, tip[2], leaf, 0))
    return out + lv


def acacia3(rng, s=1.0):
    log, leaf = LOG["acacia"], LEAF["acacia"]
    out, lv = [], []
    t = rng.randint(3, 5)
    for y in range(t):
        out.append((0, y, 0, log, 0))
    n = 2 if rng.random() < 0.7 else 3
    a0 = rng.random() * math.tau
    for k in range(n):
        ang = a0 + k * math.tau / n + rng.uniform(-0.5, 0.5)
        tip = _limb(out, (0, t - 1, 0), ang, rng.uniform(2.0, 3.4) * s, rng.randint(2, 3), log)
        _tier(lv, tip[0], tip[1] + 1, tip[2], rng.uniform(2.6, 3.5) * s, leaf, rng, fill=0.45, ragged=0.5, middle=True)
        _tier(lv, tip[0], tip[1] + 2, tip[2], rng.uniform(1.4, 2.0) * s, leaf, rng, fill=0.5, middle=True)
    return out + lv


def baobab(rng, s=1.0, max_t=30):
    log, leaf = LOG["dead"], LEAF["acacia"]
    out, lv = [], []
    t = max(8, min(max_t - 4, int(round(rng.randint(9, 12) * s))))
    _trunk2(out, t, log)
    swell = int(t * 0.7)
    for (bx, bz, _ox, _oz) in _FLARE:                                 # the bottle: a fat trunk, narrowing above
        for y in range(-3, swell - (1 if rng.random() < 0.5 else 0)):
            out.append((bx, y, bz, log, 0))
    for k in range(rng.randint(5, 7)):
        ang = rng.random() * math.tau
        sx, sz = _side(ang)
        tip = _limb(out, (sx, t - 1, sz), ang, rng.uniform(2.0, 3.6), rng.randint(1, 2), log)
        _ball(lv, tip[0], tip[1] + 1, tip[2], rng.uniform(1.4, 2.0) * s, leaf, rng, sq=0.6, fill=0.45)
    return out + lv


def jungle3(rng, s=1.0, max_t=30):
    log, leaf = LOG["jungle"], LEAF["jungle"]
    out, lv, vn = [], [], []
    t = max(8, min(max_t - 4, int(round(rng.randint(10, 15) * s))))
    for y in range(t):
        out.append((0, y, 0, log, 0))
    for dx, dz in N4:                                                 # buttress roots
        for y in range(-2, rng.randint(0, 2)):
            out.append((dx, y, dz, log, 0))
    for k in range(rng.randint(2, 3)):
        tip = _limb(out, (0, rng.randint(int(t * 0.6), t - 2), 0), rng.random() * math.tau, rng.uniform(2.0, 3.2) * s, rng.randint(1, 2), log)
        _ball(lv, tip[0], tip[1] + 1, tip[2], rng.uniform(2.2, 2.8) * s, leaf, rng, sq=0.6, fill=0.5)
    _ball(lv, 0, t, 0, rng.uniform(2.8, 3.4) * s, leaf, rng, sq=0.6, fill=0.5)
    _hang(vn, _cells(lv), VINE, rng, 0.25, 2, 6, floor=1, away=(0, 0, 4.0))
    return out + lv + vn


def jungle_giant(rng, s=1.0, max_t=34):
    log, leaf = LOG["jungle"], LEAF["jungle"]
    out, lv, vn = [], [], []
    t = max(14, min(max_t - 6, int(round(rng.randint(20, 27) * s))))
    _trunk2(out, t, log)
    _flare(out, rng, log, 4)
    for k in range(rng.randint(4, 5)):
        ang = rng.random() * math.tau
        sx, sz = _side(ang)
        tip = _limb(out, (sx, rng.randint(int(t * 0.6), t - 3), sz), ang, rng.uniform(3.4, 5.0) * s, rng.randint(2, 3), log)
        _ball(lv, tip[0], tip[1] + 1, tip[2], rng.uniform(2.8, 3.5) * s, leaf, rng, sq=0.55, fill=0.5)
    _ball(lv, 0, t, 0, rng.uniform(3.8, 4.5) * s, leaf, rng, sq=0.55, fill=0.5)
    _hang(vn, _cells(lv), VINE, rng, 0.3, 3, 10, floor=1, away=(0.5, 0.5, 6.0))
    return out + lv + vn


def swamp3(rng, s=1.0):
    log, leaf = LOG["dark"], LEAF["oak"]
    out, lv, vn = [], [], []
    t = max(4, int(round(rng.randint(5, 7) * s)))
    for y in range(t):
        out.append((0, y, 0, log, 0))
    for dx, dz in N4:                                                 # knees
        if rng.random() < 0.7:
            for y in range(-2, rng.randint(1, 2)):
                out.append((dx, y, dz, log, 0))
    for k in range(rng.randint(3, 4)):
        tip = _limb(out, (0, rng.randint(max(2, t - 3), t - 1), 0), rng.random() * math.tau, rng.uniform(1.8, 3.0) * s, rng.randint(0, 1), log)
        _ball(lv, tip[0], tip[1] + 1, tip[2], rng.uniform(1.9, 2.5) * s, leaf, rng, sq=0.6, fill=0.5)
    _ball(lv, 0, t, 0, rng.uniform(2.3, 2.9) * s, leaf, rng, sq=0.6, fill=0.5)
    _hang(vn, _cells(lv), VINE, rng, 0.35, 1, 4, floor=1, away=(0, 0, 2.0))
    return out + lv + vn


def snag(rng, s=1.0, big=False):
    log = LOG["dead"]
    out = []
    t = rng.randint(8, 12) if big else rng.randint(4, 8)
    for y in range(t):
        out.append((0, y, 0, log, 0))
    if rng.random() < 0.5:                                            # the broken top leans over
        ox, oz = N4[rng.randrange(4)]
        out.append((ox, t - 1, oz, log, 1 if ox else 2))
    for k in range(rng.randint(1, 3 if big else 2)):
        _limb(out, (0, rng.randint(max(1, t // 3), t - 1), 0), rng.random() * math.tau, rng.uniform(1.0, 2.8 if big else 2.0),
              rng.randint(0, 2), log)
    return out


def bush3(rng, leaf, log=None, r=None):
    out = []
    if log is not None and rng.random() < 0.5:
        out.append((0, 0, 0, log, 0))
    _ball(out, 0, 0, 0, r or rng.uniform(1.1, 1.8), leaf, rng, sq=0.7, fill=0.5)
    return out


def bamboo3(rng, leaf=None):
    """A grove of bamboo: stems of every height, the tall ones with tufts of leaves."""
    leaf = leaf or LEAF["jungle"]
    out, lv = [], []
    spots = set()
    for k in range(rng.randint(5, 11)):
        dx, dz = rng.randint(-2, 2), rng.randint(-2, 2)
        if (dx, dz) in spots:
            continue
        spots.add((dx, dz))
        hgt = rng.randint(6, 15)
        for y in range(-2, hgt):
            out.append((dx, y, dz, BAMBOO, 0))
        if hgt >= 9 and rng.random() < 0.7:
            for (ex, ez) in N4:
                if rng.random() < 0.7:
                    lv.append((dx + ex, hgt - 1, dz + ez, leaf, 0))
            lv.append((dx, hgt, dz, leaf, 0))
    return out + lv


def boulder3(rng, rocks, mossy=None, moss=None, size=1.0):
    """One to three lumps of rock sunk into the ground (each lump's middle joined to the first's); in wet land some of the
    rock is mossy and moss lies on top.  Returns (rock, carpets)."""
    out, top = [], []
    cy = -1 if rng.random() < 0.4 else 0                             # half sunk, or a little deeper
    for k in range(rng.randint(1, 3)):
        r = rng.uniform(1.2, 2.1) * size
        cx, cz = N4[rng.randrange(4)] if k else (0, 0)               # (each lump's middle beside the first's)
        rock = rocks[rng.randrange(len(rocks))]
        _ball(out, cx, cy, cz, r, rock, rng, sq=0.8, fill=0.6, fuzz=0.6)
    if mossy is not None:
        for i, (x, y, z, b, m) in enumerate(out):
            if rng.random() < 0.3:
                out[i] = (x, y, z, mossy, m)
    if moss is not None:
        cells = set(_cells(out))
        best = {}
        for (x, y, z) in cells:
            if (x, y + 1, z) not in cells and ((x, z) not in best or y > best[(x, z)]):
                best[(x, z)] = y
        for (x, z) in sorted(best):
            if best[(x, z)] >= 0 and rng.random() < 0.55:
                top.append((x, best[(x, z)] + 1, z, moss, 0))
    return out, top


def fallen_log3(rng, log, length, along_x, stump=True, moss=None, mush=()):
    """A tree lying where it fell: its stump, a gap, then the trunk along the ground (now and then a branch standing up
    from it), moss on it and mushrooms beside it.  Returns (logs, carpets and plants, footprint columns)."""
    out, soft, foot = [], [], []
    ax, az = (1, 0) if along_x else (0, 1)
    k0 = 0
    if stump:
        sh = rng.randint(1, 2)
        for y in range(sh):
            out.append((0, y, 0, log, 0))
        foot.append((0, 0))
        if moss is not None and rng.random() < 0.4:
            soft.append((0, sh, 0, moss, 0))
        k0 = 2
    cells = []
    for k in range(k0, k0 + length):
        cells.append((ax * k, az * k))
        out.append((ax * k, 0, az * k, log, 1 if along_x else 2))
    foot += cells
    up = None
    if length >= 4 and rng.random() < 0.5:
        up = cells[rng.randint(1, length - 2)]
        out.append((up[0], 1, up[1], log, 0))
    for (x, z) in cells:
        if moss is not None and (x, z) != up and rng.random() < 0.45:
            soft.append((x, 1, z, moss, 0))
        if mush:
            for (px, pz) in ((az, ax), (-az, -ax)):                  # beside it, on the ground
                if rng.random() < 0.13:
                    soft.append((x + px, 0, z + pz, mush[rng.randrange(len(mush))], 0))
                    foot.append((x + px, z + pz))
    return out, soft, foot


def stump3(rng, log, moss=None, mush=()):
    """An old stump, moss on it, a mushroom or two at its foot.  Returns (logs, carpets and plants, footprint columns)."""
    out, soft, foot = [], [], [(0, 0)]
    sh = rng.randint(1, 2)
    for y in range(sh):
        out.append((0, y, 0, log, 0))
    if moss is not None and rng.random() < 0.6:
        soft.append((0, sh, 0, moss, 0))
    if mush:
        for (dx, dz) in N4:
            if rng.random() < 0.3:
                soft.append((dx, 0, dz, mush[rng.randrange(len(mush))], 0))
                foot.append((dx, dz))
    return out, soft, foot


def termite_mound(rng, earth, cap):
    out = []
    hgt = rng.randint(2, 4)
    for y in range(-2, hgt):
        out.append((0, y, 0, earth, 0))
    if rng.random() < 0.5:
        out.append((0, hgt, 0, cap, 0))
    if rng.random() < 0.6:
        ox, oz = N4[rng.randrange(4)]
        for y in range(-2, rng.randint(1, hgt - 1)):
            out.append((ox, y, oz, earth, 0))
    return out


def rock_columns(rng, rocks, n=None, lo=2, hi=8, taper=False):
    """A cluster of rock columns standing side by side (each column joined to the cluster by a face, all sunk into the
    ground): basalt columns, or with taper an outcrop of rock, highest in the middle."""
    n = n or rng.randint(4, 9)
    cells = [(0, 0)]
    taken = {(0, 0)}
    for k in range(n * 4):
        if len(cells) >= n:
            break
        bx, bz = cells[rng.randrange(len(cells))]
        dx, dz = N4[rng.randrange(4)]
        c = (bx + dx, bz + dz)
        if c not in taken:
            taken.add(c)
            cells.append(c)
    out = []
    for (dx, dz) in cells:
        hgt = rng.randint(lo, hi)
        if taper:
            hgt = max(lo, hgt - int(1.5 * (abs(dx) + abs(dz))))
        rock = rocks[rng.randrange(len(rocks))]
        for y in range(-3, hgt):
            out.append((dx, y, dz, rock, 0))
    return out


def tree3(kind, rng, s=1.0, max_t=30, lean=None):
    """A generation-3 tree by kind name (unknown names give an oak3)."""
    s = max(0.55, min(1.3, s))
    if kind == "oak3":
        return oak3(rng, s)
    if kind == "oak_wide3":
        return oak_wide3(rng, s)
    if kind == "giant_oak":
        return giant_oak(rng, min(s, 1.15), max_t=max_t)
    if kind == "giant_dark":
        return giant_dark(rng, min(s, 1.15), max_t=max_t)
    if kind == "dark3":
        return dark3(rng, s)
    if kind == "birch3":
        return birch3(rng, s)
    if kind == "aspen":
        return birch3(rng, s * 1.08, leaf=LEAF["golden"])
    if kind == "spruce3":
        return spruce3(rng, s, max_t=max_t)
    if kind == "spruce_snow3":
        return spruce3(rng, s, cold=True, max_t=max_t)
    if kind == "pine3":
        return pine3(rng, s, max_t=max_t)
    if kind == "krummholz":
        return krummholz(rng, s)
    if kind == "giant_spruce":
        return giant_spruce(rng, min(s, 1.15), max_t=max_t)
    if kind == "redwood3":
        return redwood3(rng, min(s, 1.15), max_t=max_t)
    if kind in MAPLE_MIX:
        return maple3(rng, s, MAPLE_MIX[kind])
    if kind == "cherry3":
        return cherry3(rng, s)
    if kind == "willow3":
        return willow3(rng, s)
    if kind == "palm3":
        return palm3(rng, s, lean)
    if kind == "acacia3":
        return acacia3(rng, s)
    if kind == "baobab":
        return baobab(rng, min(s, 1.15), max_t=max_t)
    if kind == "jungle3":
        return jungle3(rng, s, max_t=max_t)
    if kind == "jungle_giant":
        return jungle_giant(rng, min(s, 1.15), max_t=max_t)
    if kind == "swamp3":
        return swamp3(rng, s)
    if kind == "snag":
        return snag(rng, s)
    if kind == "snag_big":
        return snag(rng, s, big=True)
    return oak3(rng, s)


# how far a generation-3 tree reaches from its root column (measured over thousands of trees at the largest size, with a
# block to spare): (all of it, what hangs lower than two blocks over the ground), and how high it grows at most
REACH3 = {"oak3": (6, 1), "oak_wide3": (9, 1), "giant_oak": (13, 6), "giant_dark": (11, 6), "dark3": (8, 2), "birch3": (4, 2),
          "aspen": (4, 2), "spruce3": (6, 6), "spruce_snow3": (6, 6), "pine3": (6, 1), "krummholz": (3, 3),
          "giant_spruce": (8, 6), "redwood3": (7, 6), "maple3": (8, 1), "maple_red3": (8, 1), "maple_gold3": (8, 1),
          "cherry3": (10, 1), "willow3": (9, 8), "palm3": (10, 1), "acacia3": (9, 1), "baobab": (8, 3), "jungle3": (8, 5),
          "jungle_giant": (12, 6), "swamp3": (8, 7), "snag": (3, 3), "snag_big": (4, 1)}
TALLEST3 = {"giant_spruce": 34, "redwood3": 34, "jungle_giant": 34, "giant_oak": 30, "giant_dark": 24, "baobab": 22,
            "spruce3": 24, "pine3": 24, "jungle3": 24}
