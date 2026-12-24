"""Senses: sight (vision cone + voxel raycasts), hearing (directional, attenuated) and awareness.

Sight
  * field of view ~120 degrees (central 60 degrees sharp, periphery slower to notice)
  * range scales with light: full daylight ~40 blocks, moonlit night ~12, plus light
    from nearby lamps/torches/fires at the target
  * a 3D DDA raycast from the eyes to the target's head and chest: opaque blocks
    block sight, leaves / tall grass / crops reduce visibility (vegetation density),
    glass and fences let sight through
  * crouching, stillness, darkness and the target's stealth skill slow detection;
    awareness builds up over time and decays when the target is out of view
Hearing
  * every noise has a loudness and a kind (footsteps, voice, gunshot, scream, a
    call for help, thunder, door, breaking block); perceived loudness falls with distance and
    with walls in between; anxious or stressed listeners (and anyone at night)
    are more sensitive; the brain learns the direction to the source
"""
import math

from ..world import blocks as B
from ..world.chunk import H

FOLIAGE = {B.bid(n): d for n, d in (("tall_grass", 0.25), ("fern", 0.25), ("leaves_oak", 0.45), ("leaves_birch", 0.45),
                                      ("leaves_pine", 0.5), ("leaves_jungle", 0.55), ("leaves_acacia", 0.4), ("leaves_dark", 0.55),
                                      ("leaves_blossom", 0.4), ("leaves_autumn", 0.45), ("sugarcane", 0.3), ("reeds", 0.25),
                                      ("crop_wheat", 0.2), ("crop_hops", 0.3), ("crop_grape", 0.25), ("berry_bush", 0.35),
                                      ("vine", 0.2), ("hay_bale", 1.0))}
SEE_THROUGH = set(b["id"] for b in B.BLOCKS if not b["opaque"]) | {0}
LIGHT_BLOCKS = set(b["id"] for b in B.BLOCKS if b["light"] > 0)


# what a line of sight meets in a block, by its id: 0 nothing that stops it, 1 a wall, 2 leaves and the like (FOLIAGE), 3 water, 4 a door
_MEETS = bytearray(1 if b["id"] not in SEE_THROUGH else 4 if B.SHAPE[b["id"]] == "door" else 3 if B.IS_LIQUID[b["id"]] else 0 for b in B.BLOCKS)
for _bid in FOLIAGE:
    _MEETS[_bid] = 2


def raycast_visibility(world, a, b, max_steps=None):
    """1.0 = clear line of sight, 0 = blocked.  Foliage attenuates multiplicatively.  The whole way is traced:
    (a fixed step budget used to stop short on long rays and report them clear - sight through walls at range)."""
    x0, y0, z0 = a
    x1, y1, z1 = b
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    dist = math.sqrt(dx * dx + dy * dy + dz * dz)
    if dist < 1e-6:
        return 1.0
    dx /= dist
    dy /= dist
    dz /= dist
    floor = math.floor
    ix, iy, iz = floor(x0), floor(y0), floor(z0)
    ex, ey, ez = floor(x1), floor(y1), floor(z1)
    # every step goes into a neighbouring cell, one nearer along its axis: the last cell is reached in exactly this many or never
    steps = abs(ex - ix) + abs(ey - iy) + abs(ez - iz)
    if steps == 0:
        return 1.0
    if steps > 1200 or (max_steps is not None and steps > max_steps):
        return 0.0                # never got there: no line of sight
    sx = 1 if dx > 0 else -1
    sy = 1 if dy > 0 else -1
    sz = 1 if dz > 0 else -1
    tdx = abs(1.0 / dx) if dx else 1e30
    tdy = abs(1.0 / dy) if dy else 1e30
    tdz = abs(1.0 / dz) if dz else 1e30
    tx = ((ix + (1 if dx > 0 else 0)) - x0) / dx if dx else 1e30
    ty = ((iy + (1 if dy > 0 else 0)) - y0) / dy if dy else 1e30
    tz = ((iz + (1 if dz > 0 else 0)) - z0) / dz if dz else 1e30
    vis = 1.0
    meets = _MEETS
    if getattr(world, "is_grid", False):
        # (the running world: along the column's own ids, from chunk to chunk - most of what a town's hundred pairs of eyes ask for)
        chunks = world.chunks
        cx, cz = ix >> 4, iz >> 4
        c = chunks.get((cx, cz))
        ids = c.ids if c is not None else None
        col = (((ix & 15) << 4) | (iz & 15)) * H
        nx, nz = sx * 16 * H, sz * H                     # from one column to the next within a chunk
        inx, inz = (0 if sx > 0 else 15), (0 if sz > 0 else 15)
        for _ in range(steps - 1):
            if tx < ty and tx < tz:
                ix += sx
                tx += tdx
                if ix & 15 == inx:
                    cx = ix >> 4
                    c = chunks.get((cx, cz))
                    ids = c.ids if c is not None else None
                    col = (((ix & 15) << 4) | (iz & 15)) * H
                else:
                    col += nx
            elif ty < tz:
                iy += sy
                ty += tdy
            else:
                iz += sz
                tz += tdz
                if iz & 15 == inz:
                    cz = iz >> 4
                    c = chunks.get((cx, cz))
                    ids = c.ids if c is not None else None
                    col = (((ix & 15) << 4) | (iz & 15)) * H
                else:
                    col += nz
            if iy < 0 or iy >= H:
                continue
            if ids is None:
                return 0.0
            bid = ids[col + iy]
            if bid:
                k = meets[bid]
                if k == 0:
                    continue
                if k == 1:
                    return 0.0
                if k == 2:
                    vis *= 1.0 - FOLIAGE[bid]
                    if vis < 0.05:
                        return 0.0
                elif k == 3:
                    vis *= 0.75
                elif not (c.meta[col + iy] & 4):
                    return 0.0
                elif B.IS_LIQUID[bid]:
                    vis *= 0.75
    else:
        get = world.get
        for _ in range(steps - 1):
            if tx < ty and tx < tz:
                ix += sx
                tx += tdx
            elif ty < tz:
                iy += sy
                ty += tdy
            else:
                iz += sz
                tz += tdz
            bid = get(ix, iy, iz)
            if bid is None:
                return 0.0
            if bid:
                k = meets[bid]
                if k == 0:
                    continue
                if k == 1:
                    return 0.0
                if k == 2:
                    vis *= 1.0 - FOLIAGE[bid]
                    if vis < 0.05:
                        return 0.0
                elif k == 3:
                    vis *= 0.75
                elif not (world.get_meta(ix, iy, iz) & 4):
                    return 0.0
                elif B.IS_LIQUID[bid]:
                    vis *= 0.75
    # the last step: into the cell they look at (whatever is in it) - or past it, along another edge of the grid
    if tx < ty and tx < tz:
        ix += sx
    elif ty < tz:
        iy += sy
    else:
        iz += sz
    return vis if ix == ex and iy == ey and iz == ez else 0.0


_NEAR_LAMPS = tuple((dx, dz) for dx in range(-6, 7, 2) for dz in range(-6, 7, 2))


def light_at(world, pos, daylight, cache=None):
    """0..1 light level at a position: sky light (if open sky) or nearby emitters."""
    floor = math.floor
    x, y, z = floor(pos[0]), floor(pos[1] + 1), floor(pos[2])
    if cache is None:
        return _light(world, x, y, z, daylight)
    key = (x >> 1, y >> 1, z >> 1)
    lvl = cache.get(key)
    if lvl is None:
        lvl = cache[key] = _light(world, x, y, z, daylight)
    elif lvl.__class__ is tuple:                         # (asked for before, but nobody needed to know: light_later)
        lvl = cache[key] = _light(world, *lvl)
    return lvl


def light_later(pos, daylight, cache):
    """What light_at(world, pos, daylight, cache) would keep, but only a note of what was asked: worked out once somebody needs it."""
    floor = math.floor
    x, y, z = floor(pos[0]), floor(pos[1] + 1), floor(pos[2])
    key = (x >> 1, y >> 1, z >> 1)
    if key not in cache:
        cache[key] = (x, y, z, daylight)


def _light(world, x, y, z, daylight):
    sky, best = 1.0, 0.0
    if getattr(world, "is_grid", False) and 1 <= y < H - 3:
        chunks, opaque, dark = world.chunks, B.OPAQUE, LIGHT_BLOCKS.isdisjoint
        c = chunks.get((x >> 4, z >> 4))
        if c is not None:
            base = (((x & 15) << 4) | (z & 15)) * H
            over = c.ids[base + y + 1:base + min(H - 1, y + 30)]
            if any(over):
                for v in over:
                    if v and opaque[v]:
                        sky = 0.25  # indoors / under cover: indirect light only
                        break
        for dx, dz in _NEAR_LAMPS:
            xx, zz = x + dx, z + dz
            c = chunks.get((xx >> 4, zz >> 4))
            if c is None:
                continue
            base = (((xx & 15) << 4) | (zz & 15)) * H + y - 1
            four = c.ids[base:base + 4]
            if dark(four):
                continue
            for k in range(4):
                v = four[k]
                if v and v in LIGHT_BLOCKS:
                    dy = k - 1
                    d = math.sqrt(dx * dx + dz * dz + dy * dy)
                    best = max(best, B.LIGHT[v] / 15.0 * max(0.0, 1.0 - d / 9.0))
        return max(sky * daylight, best)
    for yy in range(y + 1, min(H - 1, y + 30)):
        v = world.get(x, yy, z)
        if v and B.OPAQUE[v]:
            sky = 0.25
            break
    for dx, dz in _NEAR_LAMPS:
        for dy in (-1, 0, 1, 2):
            v = world.get(x + dx, y + dy, z + dz)
            if v and v in LIGHT_BLOCKS:
                d = math.sqrt(dx * dx + dz * dz + dy * dy)
                best = max(best, B.LIGHT[v] / 15.0 * max(0.0, 1.0 - d / 9.0))
    return max(sky * daylight, best)


_LINES = {}                      # (from, to) -> (how clear it is, the chunks it goes through, how often each of them had been changed)


def _clear(world, a, b):
    """raycast_visibility, remembered: half of the people about sit, sleep or stand at a counter, and look at each other from the same
    places again and again.  What was found holds until a block changes in a chunk the line goes through."""
    if not getattr(world, "is_grid", False):
        return raycast_visibility(world, a, b)
    key = (a, b)
    try:
        got = _LINES.get(key)
    except TypeError:                                    # (places given as lists)
        return raycast_visibility(world, a, b)
    if got is not None:
        for c, v in got[1]:
            if c.version != v:
                break
        else:
            if got[2] is world:
                return got[0]
    vis = raycast_visibility(world, a, b)
    x0, z0, x1, z1 = math.floor(a[0]) >> 4, math.floor(a[2]) >> 4, math.floor(b[0]) >> 4, math.floor(b[2]) >> 4
    if abs(x1 - x0) + abs(z1 - z0) <= 1:                 # (one chunk, or two side by side: most of them)
        c0 = world.chunks.get((x0, z0))
        c1 = c0 if (x1, z1) == (x0, z0) else world.chunks.get((x1, z1))
        if c0 is not None and c1 is not None:
            if len(_LINES) > 12000:
                _LINES.clear()
            _LINES[key] = (vis, ((c0, c0.version),) if c1 is c0 else ((c0, c0.version), (c1, c1.version)), world)
    return vis


def view_check(world, eye, yaw, target_head, target_chest, fov_deg=120.0, rng_light=40.0, light=1.0):
    """How well an observer at `eye` facing `yaw` sees a target.  Returns (visibility 0..1, distance, angle_deg)."""
    dx = target_chest[0] - eye[0]
    dz = target_chest[2] - eye[2]
    dy = target_chest[1] - eye[1]
    dist = math.sqrt(dx * dx + dy * dy + dz * dz)
    fwd = (-math.sin(yaw), -math.cos(yaw))
    hd = math.hypot(dx, dz)
    if hd < 1e-6:
        return 1.0, dist, 0.0
    cosang = (dx * fwd[0] + dz * fwd[1]) / hd
    ang = math.degrees(math.acos(max(-1.0, min(1.0, cosang))))
    if ang > fov_deg / 2:
        return 0.0, dist, ang
    max_range = 8.0 + (rng_light - 8.0) * light
    if dist > max_range:
        return 0.0, dist, ang
    v = _clear(world, eye, target_head)
    if v < 1.0:
        v = max(v, _clear(world, eye, target_chest))
    if v <= 0:
        return 0.0, dist, ang
    falloff = 1.0 - (dist / max_range) ** 2
    periph = 1.0 if ang < 30 else 1.0 - (ang - 30) / (fov_deg / 2 - 30 + 1e-6) * 0.6
    return max(0.0, v * falloff * periph), dist, ang


class Noise:
    __slots__ = ("pos", "loud", "kind", "src", "t", "data")

    def __init__(self, pos, loud, kind, src, t, data=None):
        self.pos, self.loud, self.kind, self.src, self.t, self.data = pos, loud, kind, src, t, data


# how far each kind of noise carries, in blocks.  A call for help ("help": someone shut in or held, shouting for anyone to come) is a
# voice at its loudest - as far as a scream; it used to fall through to the default and carried no further than talking
LOUD = {"footsteps": 10.0, "voice": 22.0, "shout": 45.0, "scream": 60.0, "help": 60.0, "gunshot": 140.0, "thunder": 220.0,
        "door": 14.0, "break": 18.0, "fight": 30.0, "music": 30.0, "explosion": 160.0, "animal": 26.0, "bell": 120.0,
        "callout": 55.0, "alarm": 60.0, "zap": 26.0,        # (a current: a Shock Stick's, a Display Stand's)
        # the Hollow (sentient/hollow/): a harrow-ship's warbling hum, its beam, the Choir Organ's chord, an alien's screech
        "ufo": 110.0, "beam": 50.0, "chorus": 70.0, "screech": 90.0}   # (alarm: a scream's reach)


def faint(ear, noise, sensitivity=1.0):
    """Is a noise so far off that hear() could not make it louder than a breath (0.08) with nothing in between?"""
    rng = LOUD.get(noise.kind, 20.0) * noise.loud * sensitivity
    p = noise.pos
    dx, dy, dz = p[0] - ear[0], p[1] - ear[1], p[2] - ear[2]
    d = math.sqrt(dx * dx + dy * dy + dz * dz)
    return d > rng or 1.0 - d / rng <= 0.08


def hear(world, ear, noise, sensitivity=1.0):
    """Perceived loudness 0..1 and direction (yaw) of a noise."""
    dx = noise.pos[0] - ear[0]
    dy = noise.pos[1] - ear[1]
    dz = noise.pos[2] - ear[2]
    d = math.sqrt(dx * dx + dy * dy + dz * dz)
    base = LOUD.get(noise.kind, 20.0)
    rng = base * noise.loud * sensitivity
    if d > rng:
        return 0.0, None, d
    # walls muffle: a cheap occlusion test
    occl = raycast_visibility(world, ear, noise.pos, max_steps=48) if d < 48 else 0.5
    muff = 0.55 + 0.45 * occl
    level = (1.0 - d / rng) * muff
    yaw = math.atan2(-dx, -dz)
    return max(0.0, level), yaw, d
