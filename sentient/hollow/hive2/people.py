"""People's places in a v2 hive (layout.md 12): spawn points per deck, patrols per deck, posts, quarters."""
import math
import random

from ...core.rng import hash64
from . import common as C
from .build import FEET, NORTH, EAST, SOUTH, WEST, AX
from .. import hive_gen as V1

# the surface patrol: v1's, with (42, 1, 14) moved off the Masks' hut
PATROL0 = tuple((43, 1, 14) if p == (42, 1, 14) else p for p in V1.PATROL)
PATROL1 = ((38, -14, 36), (48, -14, 28), (62, -14, 44), (48, -14, 44), (29, -14, 39), (16, -14, 30), (4, -14, 33),
           (16, -14, 30), (29, -14, 21), (28, -14, 18))
NO_SPAWN = ("stair", "shaft", "alcove")


def spawn(h, R, rix, want=12):
    """Where the hive's people stand when it is founded: open floor (all four neighbours walkable, nothing reserved) on
    the surface inside the walls (never on the pad) and on each deck's main floor, spread by Manhattan gaps 6, 4, 3, 2, 1
    per level.  Returns [surface, d1, d2, d3] lists."""
    rng = random.Random(hash64(h.seed, "hollow2:spawn"))
    out = []
    for deck in (0, 1, 2, 3):
        fy = FEET[deck]
        cand = []
        for c in R:
            x, y, z = c
            if y != fy or c in h.reserved or (x, y - 1, z) in h.reserved or c in h.dcell:
                continue
            if deck == 0 and not (3 <= x <= 56 and 3 <= z <= 56 and not (22 <= x <= 34 and 6 <= z <= 18)):
                continue
            if not all((x + dx, y, z + dz) in R and (x + dx, y, z + dz) not in h.dcell
                       for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                continue
            r = rix.room_of(c)
            if r is None or h.rooms[r]["kind"] in NO_SPAWN:
                continue
            cand.append(c)
        cand.sort()
        rng.shuffle(cand)
        picked = []
        for gap in (6, 4, 3, 2, 1):
            for c in cand:
                if len(picked) >= want:
                    break
                if c not in picked and all(abs(c[0] - p[0]) + abs(c[2] - p[2]) >= gap for p in picked):
                    picked.append(c)
            if len(picked) >= want:
                break
        out.append([list(c) for c in picked])
    return out


def patrols(h):
    """[surface, d1, d2, d3]: v1's surface round; deck 1 through its halls; decks 2 and 3 round the ring (bearings
    22.5 + 45k on its centre line), then each spoke's middle."""
    out = [[list(p) for p in PATROL0], [list(p) for p in PATROL1]]
    for deck in (2, 3):
        y = FEET[deck]
        pts = []
        for k in range(8):
            a = math.radians(22.5 + 45 * k)
            r = 28 + C.bend(h, deck, 22.5 + 45 * k)
            pts.append([int(math.floor(AX[0] + r * math.cos(a))), y, int(math.floor(AX[1] + r * math.sin(a)))])
        pts += [[29, y, 12], [46, y, 29], [29, y, 46], [12, y, 29]]
        x0, z0, x1 = h.yard["box"][:3]                  # and a look into the Marshalling Yard, on its own floor of it
        pts.append([(x0 + x1) // 2, y, z0 + (1 if deck == 2 else 0)])
        out.append(pts)
    return out


def _near(h, R, p, radius=6):
    """The reached, unreserved floor cell nearest a nominal point (the same feet level), or None."""
    x0, y0, z0 = p
    best = None
    for dx in range(-radius, radius + 1):
        for dz in range(-radius, radius + 1):
            c = (x0 + dx, y0, z0 + dz)
            if c not in R or c in h.reserved or c in h.dcell:
                continue
            k = (dx * dx + dz * dz, c)
            if best is None or k < best:
                best = k
    return list(best[1]) if best else None


def posts(h, R, rix):
    """Where each caste keeps watch or waits (layout.md 12.3): {"k", "deck", "p", "f", "room"} (the room it stands in)."""
    out = []

    def add(k, deck, p, f, _what, exact=False):
        c = list(p) if exact else _near(h, R, tuple(p))
        if c is not None:
            out.append({"k": k, "deck": deck, "p": c, "f": f, "room": rix.room_of(tuple(c)) or ("courtyard" if deck == 0 else None)})

    add("sentinel", 0, (29, 1, 3), NORTH, "courtyard", exact=True)
    for d in h.doors:
        if d.get("role") in ("tower", "ramp", "stair", "crown", "yard"):
            cells = d["cells"]
            mx, my, mz = cells[len(cells) // 2]
            dx, dz = ((0, -1), (1, 0), (0, 1), (-1, 0))[d["f"]]
            add("sentinel", d["deck"], (mx + dx, my, mz + dz), d["f"], d.get("role"))
    add("sentinel", 1, tuple(h.ramp_ends["bottom"]), WEST, "ramp_foot", exact=True)
    add("sentinel", 1, (6, -14, 33), SOUTH, "bell_well")
    for s in h.devices:
        if s["kind"] == "carousel":
            add("keeper", 1, s["stand"], s["f"], "hub", exact=True)
        elif s["kind"] == "throatway" and s.get("station") in ("fold", "spine_d2", "spine_d3"):
            add("keeper", s["deck"], s["stand"], s["f"], s["room"], exact=True)

    def hall(k, deck, p, f, room):
        """A post in a hall, in the hall's own coordinates (layout.md 10.5)."""
        fr = h.frame(room)
        add(k, deck, fr.cell3(p), fr.face(f), room)

    hall("keeper", 2, (20, -25, 64), SOUTH, "recovery")
    hall("keeper", 3, (16, -36, 63), SOUTH, "night_ward")
    hall("wright", 3, (70, -36, 29), EAST, "coil_hall")
    if "wright_studio" in h.rooms:
        hall("wright", 3, (4, -36, -12), NORTH, "wright_studio")
    hall("wright", 3, (40, -36, 13), SOUTH, "mill_hall")
    hall("wright", 3, (-6, -36, 10), WEST, "galley_hall")
    x0, z0, x1, z1 = h.yard["box"]                      # the Marshalling Yard: those who tend the ways and those who load them
    add("wright", 2, (x1 - 1, -25, (z0 + z1) // 2), WEST, "yard_gallery")
    add("wright", 3, ((x0 + x1) // 2, -36, z0 + 1), SOUTH, "yard")
    add("drone", 3, (x0 + 4, -36, h.yard["bay"] - 2), SOUTH, "yard")
    add("drone", 3, (x1 - 5, -36, h.yard["bay"] - 2), SOUTH, "yard")
    for g in h.gullets:
        add("drone", g["deck"], g["dock"], WEST, g["id"], exact=True)
    return out
