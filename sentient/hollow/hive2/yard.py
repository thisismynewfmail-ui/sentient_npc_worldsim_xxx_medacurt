"""The Marshalling Yard (transport.md 5): the hall two decks tall where every way of the factory meets.

    build(h)     after deck3.build(h): the hall, its gallery, bridges, stair and passages; nothing of the older factory is
                 changed but the wall cells its two passages (and the door to the next hall) open
    door(h)      with the other seal-doors (spots.place), last

It stands in the free rock of the south-east, behind the South-East Tower, clear of every hall of every size, doctrine and
layout variant: the floor on deck 3 (feet -36), a grated gallery on deck 2 (feet -25) round all its walls with two bridges
across, the vault's crown at -18.  A passage on each deck leads to it from the tower's corridor, under the tower's own
flights and landings, so both lie behind the tower's seal-doors; a third way out, on the floor, through a seal-door of its
own, into the hall that stands west of it, where one does.  Between the gallery's south side and the south wall a bay
stays open to the crown: the Ossuary Stacks stand there, and the racks go along over their heads, face to face with
whoever stands on the gallery.
"""
import math

from .build import B, AIR, BONE, CARAPACE, RESIN, DECK, GRATE, LAMP, CONDUIT, PIPE_Y, NORTH, EAST, SOUTH, WEST, AX
from .grid import box

F2, F3 = -25, -36
TOP = -18                                     # the crown's last open cell
RIM = 68.75                                   # no floor further than this from the column's axis (plan["radius"])
# the hall per size: x0, z0, x1, z1; the gallery's width; the first z of the stacks' bay; the stair's two rows; the bridges
SHAPE = {
    "small": {"box": (60, 62, 77, 73), "g": 2, "bay": 71, "stair": (67, 68), "bridges": ((66, 67), (71, 72))},
    "medium": {"box": (62, 62, 81, 80), "g": 3, "bay": 78, "stair": (72, 73), "bridges": ((69, 70), (74, 75))},
}
SHAPE["large"] = SHAPE["medium"]
STEPS = F2 - F3


def _rows(b, c):
    return range(b, c + 1)


def build(h):
    s = SHAPE[h.size]
    x0, z0, x1, z1 = s["box"]
    g, bay = s["g"], s["bay"]
    inside = {}
    for x in _rows(x0, x1):
        for z in _rows(z0, z1):
            if math.hypot(x + 0.5 - AX[0], z + 0.5 - AX[1]) > RIM or (z >= bay - 1 and x > x1 - (5 if z >= bay else 4) and h.size != "small"):
                continue
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            # (level over the west end of the bay: the Marrow Hoist goes up through a slot there)
            inside[(x, z)] = (F3, TOP - (2 if x <= x0 + 2 and z >= bay - 1 else max(0, 2 - d)))
    h.carve_spans("yard", inside, deck=3, wall=CARAPACE, rib=3, flesh=0)
    h.room("yard", 3, "hall", bx=[x0, F3, z0, x1, F2 - 2, z1])                    # (the deck 3 half; the rest is the gallery's)
    h.room("yard_gallery", 2, "mezzanine", bx=[x0, F2, z0, x1, TOP, z1])
    # the passages under the tower: deck 3 beneath its first flight, deck 2 beside it and beneath its landing
    h.carve_spans("yard_passage_d3", box(58, 49, 60, 61, F3, F3 + 2), deck=3, rib=0, kind="corridor")
    h.carve_spans("yard_mouth_d3", box(61, 60, 64, 61, F3, F3 + 2), deck=3, rib=0, kind="corridor")
    h.carve_spans("yard_passage_d2", box(54, 49, 56, 59, F2, F2 + 2), deck=2, rib=0, kind="corridor")
    h.carve_spans("yard_turn_d2", box(57, 57, 64, 59, F2, F2 + 2), deck=2, rib=0, kind="corridor")
    h.carve_spans("yard_mouth_d2", box(62, 60, 64, 61, F2, F2 + 2), deck=2, rib=0, kind="corridor")
    # the gallery: a grated slab along the walls, let in with deck plates (the lumen nodes sit in them), and its bridges
    slab = set()
    for (x, z) in inside:
        if z < bay and (x < x0 + g or x > x1 - g or z < z0 + g or z >= bay - g):
            slab.add((x, z))
    lo, hi = z0 + g, bay - g - 1              # the open middle's rows
    for pair in s["bridges"]:
        slab |= {(x, z) for x in pair for z in _rows(lo, hi)}
    for (x, z) in slab:
        h.set(x, F2 - 1, z, DECK if (x + 2 * z) % 5 == 0 else GRATE)
    for x in (s["bridges"][0][1], s["bridges"][1][0]):       # (a lamp in each bridge over the stair that runs under it)
        h.set(x, F2 - 1, s["stair"][0], LAMP)
    # the stair: eleven steps down eastward from the west side, beside the south one
    sx = x0 + g
    rows = s["stair"]
    h.run([[(sx + i, z) for z in rows] for i in range(STEPS)], F2, WEST, carve=False)
    for y in range(F2 - 4, F2 - 1):           # a lamp on a stalk under the gallery's edge, beside the stair's lower half
        h.set(sx + 7, y, rows[-1] + 1, LAMP if y == F2 - 4 else CONDUIT, PIPE_Y if y != F2 - 4 else 0)
    # rails: two high round every edge of the slab but the stair's head, one high beside the stair all the way down
    for (x, z) in sorted(slab):
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, z + dz)
            if q in inside and q not in slab and not (q[0] == sx and q[1] in rows):
                h.rail(q[0], F2, q[1], high=2)
    for i in range(STEPS):
        for z in (rows[0] - 1, rows[-1] + 1):
            h.rail(sx + i, F2 - i, z, high=1)
    # what carries it: four pillars at the slab's inner corners, bone under the walls' edge
    for x in (x0 + g - 1, x1 - g + 1):
        for z in (z0 + g - 1, bay - g)[h.size == "small":]:       # (a small hall's north ones would bar the racks' way)
            for y in range(F3, F2 - 1):
                if h.is_air(x, y, z):
                    h.set(x, y, z, BONE)
    # the floor: grooves the Packers' feet have worn, black with resin
    for (x, z) in inside:
        if (x - x0) % 6 == 4 and z0 + 1 < z < bay - 1 or z == z0 + g + 1 and x0 + 1 < x < x1 - 1:
            if h.g.get(x, F3 - 1, z) == DECK:
                h.set(x, F3 - 1, z, RESIN)
    h.yard = {"box": list(s["box"]), "g": g, "bay": bay, "stair": [sx, rows[0], sx + STEPS - 1, rows[-1]],
              "bridges": [list(p) for p in s["bridges"]], "door": None}


def door(h):
    """The third way out: a walled corridor west, on deck 3, into the hall that stands there (the Deep Rock, in the first
    plan), under a seal-door - so a walker without the key stays on her side of the tower.  None where no hall does, or
    where it is one that is kept quiet."""
    from .ways import QUIET
    y = getattr(h, "yard", None)
    if y is None:
        return
    x0, z0 = y["box"][0], y["box"][1]
    for z in range(z0 + 2, y["bay"] - 4):
        zs = range(z, z + 3)
        for n in range(2, 9):                 # (n: the walls and the rock between the two halls)
            x = x0 - 1 - n
            if all(h.is_air(x, F3 + k, q) and (x, F3 + k, q) not in h.reserved for q in zs for k in range(3)):
                break
            if any(h.g.get(x, F3 + k, q) in (AIR,) for q in range(z - 1, z + 4) for k in range(-1, 4)):
                n = 9
                break
        else:
            continue
        if n == 9 or not all(h.g.get(x, F3 - 1, q) == DECK for q in zs):
            continue
        room = next((k for k, r in h.rooms.items() if r["deck"] == 3 and r["kind"] == "hall" and r["box"][0] <= x <= r["box"][3]
                     and r["box"][2] <= z and z + 2 <= r["box"][5]), None)
        if room is None or room in QUIET:
            continue
        h.carve_spans("yard_door_d3", box(x + 1, z, x0 - 1, z + 2, F3, F3 + 2), deck=3, rib=0, kind="corridor")
        dx = x + 1 + (n - 1) // 2
        cells = [(dx, q) for q in zs]
        for (a, b) in cells:
            h.door(a, F3, b, WEST)
        h.doors.append({"id": "door:%d" % (len(h.doors) + 1), "deck": 3, "cells": [[a, F3, b] for (a, b) in cells], "f": WEST,
                        "sap": True, "role": "yard"})
        y["door"] = room
        return
