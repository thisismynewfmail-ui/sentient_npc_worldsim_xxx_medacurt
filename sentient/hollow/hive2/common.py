"""The skeleton decks 2 and 3 share (layout.md 3.1, 3.3): the Long Throat ring, the spokes, niches off the landings, the
Spine's stations at the column's edge."""
import math

from .build import AX, BARS, DIRS4, face_to
from .grid import box, annulus

RING = (26.0, 30.0)          # the Long Throat ring's interior radii (decks 2 and 3)


def throat_ring(h, deck, feet, top_side=5, top_mid=7):
    """The Long Throat: a ribbed ring gallery round the column under a barrel vault, r 26..30 - the deck's patrol loop,
    crossing every spoke (no dead ends on the trunk)."""
    sp = annulus(AX[0], AX[1], RING[0], RING[1], feet, top_side, top_mid)
    h.carve_spans("throat_d%d" % deck, sp, deck=deck, rib=4, flesh=50, centre=AX, kind="throat")
    return sp


def spokes(h, deck, feet):
    """Four spokes from the column's landing to the ring (4 wide, 5 high): the column's doors, the Long Throats proper."""
    hgt = 5
    for tag, bx in (("n", (28, 2, 31, 23)), ("s", (28, 36, 31, 57)), ("e", (36, 28, 57, 31)), ("w", (2, 28, 23, 31))):
        h.carve_spans("spoke_d%d_%s" % (deck, tag), box(bx[0], bx[1], bx[2], bx[3], feet, feet + hgt - 1), deck=deck, rib=3,
                      kind="spoke")


def ganglion_niche(h, deck, feet, bearing_deg, built):
    """The deck's Ganglion relay: a 2-cell niche in the landing's outer wall at a bearing; the seat faces the landing."""
    rl = h.rland
    a = math.radians(bearing_deg)
    x = int(math.floor(AX[0] + (rl + 0.9) * math.cos(a)))
    z = int(math.floor(AX[1] + (rl + 0.9) * math.sin(a)))
    sx = int(math.floor(AX[0] + (rl - 0.8) * math.cos(a)))
    sz = int(math.floor(AX[1] + (rl - 0.8) * math.sin(a)))
    h.carve_spans("relay_d%d" % deck, box(min(x, sx), min(z, sz), max(x, sx), max(z, sz), feet, feet + 2), deck=deck, rib=0,
                  kind="alcove")
    f = face_to(sx - x, sz - z)
    return h.dev("ganglion", (x, feet, z), f, (sx, feet, sz), "landing_d%d" % deck, deck, fp=[x, feet, z, x, feet + 2, z],
                 built=built, var="relay")


def column_station(h, deck, feet, bearing_deg, built, name):
    """The Spine's station on a landing: the dock is the core-edge cell nearest the Spine's bearing, the stand the landing
    cell face-adjacent to it.  The dock's own blocks (its rail taken out, a floor under it, rails on its core-side
    neighbours) are the device's parts: without the device the landing keeps its rail."""
    a = math.radians(bearing_deg)
    core = set(h.core_cells)
    ring = set(h.ring_cells)
    edge = sorted(c for c in core if any((c[0] + dx, c[1] + dz) in ring for dx, dz in DIRS4))
    tx, tz = AX[0] + h.rcore * math.cos(a), AX[1] + h.rcore * math.sin(a)
    cx, cz = min(edge, key=lambda c: ((c[0] + 0.5 - tx) ** 2 + (c[1] + 0.5 - tz) ** 2, c))
    nb = [(cx + dx, cz + dz) for dx, dz in DIRS4 if (cx + dx, cz + dz) in ring]
    sx, sz = min(nb, key=lambda c: ((c[0] + 0.5 - tx) ** 2 + (c[1] + 0.5 - tz) ** 2, c))
    parts = [(cx, feet + 1, cz, "air", 0), (cx, feet - 1, cz, "hollow_deck", 0)]
    for ddx, ddz in DIRS4:
        q = (cx + ddx, cz + ddz)
        if q in core and h.g.get(q[0], feet, q[1]) != BARS:
            parts += [(q[0], feet, q[1], "hollow_bars", 0), (q[0], feet + 1, q[1], "hollow_bars", 0)]
    f = face_to(sx - cx, sz - cz)
    return h.dev("throatway", (cx, feet, cz), f, (sx, feet, sz), "landing_d%d" % deck, deck, fp=[cx, feet, cz, cx, feet + 2, cz],
                 parts=parts, built=built, station=name, var=name)


def ring_cell_near(h, bearing_deg, taken=()):
    """The landing cell nearest a bearing at mid-ring that is not one of `taken` (consoles on a landing)."""
    rm = (h.rcore + h.rland) / 2.0
    a = math.radians(bearing_deg)
    tx, tz = AX[0] + rm * math.cos(a), AX[1] + rm * math.sin(a)
    cand = [c for c in h.ring_cells if c not in taken]
    return min(cand, key=lambda c: ((c[0] + 0.5 - tx) ** 2 + (c[1] + 0.5 - tz) ** 2, c))

