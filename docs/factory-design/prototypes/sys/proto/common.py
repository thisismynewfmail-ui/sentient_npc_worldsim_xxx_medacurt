"""Shared deck skeleton builders for decks 2 and 3 (scratch prototype)."""
import math

from gen2 import (B, AIR, DECK, GRATE, BARS, BONE, CARAPACE, FLESH, NORTH, EAST, SOUTH, WEST, AX, box, annulus, disc_cells, _dev,
                  socket, union)

RING = (26.0, 30.0)          # the Long Throat ring (decks 2 and 3), radii of its interior


def throat_ring(h, deck, feet, top_side=5, top_mid=7):
    """The Long Throat: a ribbed ring gallery round the column (a barrel vault), r 26..30."""
    sp = annulus(AX[0], AX[1], RING[0], RING[1], feet, top_side, top_mid)
    h.carve_spans("throat_" + deck, sp, deck=deck, rib=4, flesh=50, centre=AX, kind="throat")
    return sp


def spokes(h, deck, feet, top=-1, which="NESW"):
    """Four spokes from the column's landing to the ring (4 wide, 5 high), the column's doors."""
    hgt = 5
    out = {}
    if "N" in which:
        h.carve_spans("spoke_%s_n" % deck, box(28, 2, 31, 23, feet, feet + hgt - 1), deck=deck, rib=3, kind="spoke")
    if "S" in which:
        h.carve_spans("spoke_%s_s" % deck, box(28, 36, 31, 57, feet, feet + hgt - 1), deck=deck, rib=3, kind="spoke")
    if "E" in which:
        h.carve_spans("spoke_%s_e" % deck, box(36, 28, 57, 31, feet, feet + hgt - 1), deck=deck, rib=3, kind="spoke")
    if "W" in which:
        h.carve_spans("spoke_%s_w" % deck, box(2, 28, 23, 31, feet, feet + hgt - 1), deck=deck, rib=3, kind="spoke")
    return out


def vigil_niche(h, deck, x, z, f, feet, room):
    """A Vigil Lantern in a 1x1 niche in a corridor wall (the glass cylinder stands in the niche, she faces the corridor)."""
    dx, dz = B.DIRS[f]
    nx, nz = x - dx, z - dz                       # the niche is behind the anchor, in the wall
    for y in range(feet, feet + 3):
        h.g.set(x, y, z, AIR)
    _dev(h, "vigil", (x, feet, z), f, (x + dx, feet, z + dz), room, deck, fp=[x, feet, z, x, feet + 2, z])


def ganglion_niche(h, deck, feet, bearing_deg):
    """The deck's Ganglion relay: a 2x2 niche against the landing's outer wall at a bearing; seat faces the landing."""
    rl = h.rland
    a = math.radians(bearing_deg)
    x = int(math.floor(AX[0] + (rl + 0.9) * math.cos(a)))
    z = int(math.floor(AX[1] + (rl + 0.9) * math.sin(a)))
    sx = int(math.floor(AX[0] + (rl - 0.8) * math.cos(a)))
    sz = int(math.floor(AX[1] + (rl - 0.8) * math.sin(a)))
    h.carve_spans(None, box(min(x, sx), min(z, sz), max(x, sx), max(z, sz), feet, feet + 2), deck=deck, rib=0)
    dx, dz = sx - x, sz - z
    f = (EAST if dx > 0 else WEST) if abs(dx) >= abs(dz) else (SOUTH if dz > 0 else NORTH)
    _dev(h, "ganglion", (x, feet, z), f, (sx, feet, sz), "landing_" + deck, deck, fp=[x, feet, z, x, feet + 2, z])


def column_station(h, deck, feet, bearing_deg=315):
    """The Spine's station on a landing: the dock is the core-edge cell nearest the Spine's bearing (its rail taken out, a
    floor under it); the stand is the landing cell face-adjacent to it."""
    a = math.radians(bearing_deg)
    core = set(h.core_cells)
    ring = set(h.ring_cells)
    edge = [c for c in core if any((c[0] + dx, c[1] + dz) in ring for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    tx, tz = AX[0] + h.rcore * math.cos(a), AX[1] + h.rcore * math.sin(a)
    cx, cz = min(edge, key=lambda c: ((c[0] + 0.5 - tx) ** 2 + (c[1] + 0.5 - tz) ** 2, c))
    nb = [(cx + dx, cz + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (cx + dx, cz + dz) in ring]
    sx, sz = min(nb, key=lambda c: ((c[0] + 0.5 - tx) ** 2 + (c[1] + 0.5 - tz) ** 2, c))
    for y in (feet, feet + 1):
        if h.g.get(cx, y, cz) == BARS:
            h.g.set(cx, y, cz, AIR)
    if not h.g.defined(cx, feet - 1, cz) or h.g.get(cx, feet - 1, cz) == AIR:
        h.g.set(cx, feet - 1, cz, DECK)
    dx, dz = sx - cx, sz - cz
    f = (EAST if dx > 0 else WEST) if abs(dx) >= abs(dz) else (SOUTH if dz > 0 else NORTH)
    _dev(h, "throatway", (cx, feet, cz), f, (sx, feet, sz), "landing_" + deck, deck, station="spine_" + deck,
         fp=[cx, feet, cz, cx, feet + 2, cz])
    for ddx, ddz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        q = (cx + ddx, cz + ddz)
        if q in core and h.g.get(q[0], feet, q[1]) != BARS:
            for y in (feet, feet + 1):
                h.g.set(q[0], y, q[1], BARS)
