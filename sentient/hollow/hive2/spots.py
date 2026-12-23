"""The kinds spread through the factory (layout.md 8.4), placed from global priority lists so every size and doctrine
builds exactly the table's count and lays out its cap (the rest are empty bays): Vigil Lanterns, Throatway stations,
Ganglion relays and knots, Consolers, Lull Censers, the second Lavage and the second Spark Gallery.  Also the Keepers'
Hall (deck 1's quarters), the seal-doors, the growth alcoves off the Long Throat rings, the tanks and the Inmost Heart's
deck-3 console."""
import math

from . import common as C
from . import yard
from .build import (B, AIR, BONE, NORTH, EAST, SOUTH, WEST, AX, DIRS4, FEET, face_to)
from .grid import box


def niche(h, deck, ax, az, f, room, kind, built, w=1, hgt=3, **extra):
    """A device in a niche cut into a wall (carved for every slot of the cap: an unbuilt one is an empty niche): the anchor
    (ax, az) one step behind the stand, facing f toward it.  On the surface it stands free.  `h`: the frame of the hall whose
    wall it is (its own coordinates).  Returns the placement and the niche's cells in the plan."""
    y = FEET[deck]
    dx, dz = B.DIRS[f]
    cells = [(ax, az)]
    if w == 2:
        px, pz = B.DIRS[(f + 1) & 3]
        cells.append((ax + px, az + pz))
    if deck:
        h.carve_spans(None, {c: (y, y + hgt - 1) for c in cells}, deck=deck, rib=0, wall=BONE, kind="alcove")
    d = h.dev(kind, (ax, y, az), f, (ax + dx, y, az + dz), room, deck, fp=[ax, y, az, ax, y + hgt - 1, az], built=built, **extra)
    return d, h.cells(*cells)


VIGILS = [
    (0, 27, 3, EAST, "courtyard"), (1, 35, 39, EAST, "vestibule"),
    (2, 27, 12, EAST, "spoke_d2_n"), (2, 32, 12, WEST, "spoke_d2_n"),
    (3, 27, 12, EAST, "spoke_d3_n"), (3, 32, 12, WEST, "spoke_d3_n"),
    (1, 20, 27, SOUTH, "spoke1_w"), (1, 20, 32, NORTH, "spoke1_w"),
    (2, 27, 48, EAST, "spoke_d2_s"), (2, 32, 48, WEST, "spoke_d2_s"),
    (3, 27, 48, EAST, "spoke_d3_s"), (3, 32, 48, WEST, "spoke_d3_s"),
    (1, 27, 40, EAST, "spoke1_s"), (1, 32, 40, WEST, "spoke1_s"),
    (2, 48, 27, SOUTH, "spoke_d2_e"), (2, 48, 32, NORTH, "spoke_d2_e"),
    (3, 48, 27, SOUTH, "spoke_d3_e"), (3, 48, 32, NORTH, "spoke_d3_e"),
    (0, 35, 12, WEST, "courtyard"),
    (2, 12, 27, SOUTH, "spoke_d2_w"), (2, 12, 32, NORTH, "spoke_d2_w"),
    (3, 12, 27, SOUTH, "spoke_d3_w"), (3, 12, 32, NORTH, "spoke_d3_w"),
]

# (deck, the door's lower-half cells, facing, role): level floor only; together they cut every stair (the ramp, the
# Masks' Stair, both towers on every deck) from the decks - a keyless walker stays on her deck (the column joins them)
# until a door goes slack
SEAL_DOORS = [
    (1, [(42, 36), (42, 37), (42, 38)], WEST, "ramp"),                       # the ramp's foot (a walled landing)
    (1, [(45, 5), (45, 6), (45, 7)], EAST, "stair"),                         # the Masks' Stair's foot (the Atelier's door)
    (1, [(13, 33), (14, 33), (15, 33)], NORTH, "tower"),                     # the West Tower's head (deck 1)
    (1, [(58, 48), (59, 48), (60, 48)], NORTH, "tower"),                     # the South-East Tower's head (deck 1)
    (2, [(13, 32), (14, 32), (15, 32)], NORTH, "tower"),                     # the West Tower on deck 2 (down)
    (2, [(17, 32), (18, 32), (19, 32)], NORTH, "tower"),                     # the West Tower on deck 2 (up)
    (2, [(55, 44), (55, 45), (55, 46), (55, 47)], WEST, "tower"),            # the South-East Tower on deck 2
    (3, [(17, 32), (18, 32), (19, 32)], NORTH, "tower"),                     # the West Tower's foot (deck 3)
    (3, [(55, 44), (55, 45), (55, 46), (55, 47), (55, 48)], WEST, "tower"),  # the South-East Tower's foot (deck 3)
    (2, None, None, "crown"),                                                # the Choir Crown's door (deck2.crown: h.crown_door)
]

# (kind, deck, room, cells (x0, z0, x1, z1) against the room's wall in the room's own coordinates; None: from its box)
TANKS = [("cistern", 3, "well_hall", None), ("sap", 3, "galley_hall", None), ("haem", 2, "sanguine", None),
         ("gel", 3, "gut_annex", (45, 37, 46, 38)), ("serum", 2, "warm_gallery", (-15, 22, -14, 23)),
         ("resin", 2, "recovery", (7, 63, 8, 64))]


def place(h):
    keepers_hall(h)
    vigils(h)
    stations(h)
    ganglia(h)
    consolers(h)
    censers(h)
    second_lavage(h)
    seal_doors(h)
    yard.door(h)
    for deck in (2, 3):
        ring_alcoves(h, deck)
    tanks(h)
    second_spark(h)
    inmost_console(h)


def slots(h, kind, entries):
    """The first cap(kind) entries of a priority list, each with whether it is built (the first count)."""
    n, cap = h.n(kind), h.capn(kind)
    return [(e, i < n) for i, e in enumerate(entries[:cap])]


def vigils(h):
    """Vigil Lanterns in pairs (6/10/14/18 fall on pair boundaries): a 1 x 1 niche, 3 high, in a corridor's wall; the stand
    is the corridor cell in front."""
    for (deck, x, z, f, room), built in slots(h, "vigil", VIGILS):
        niche(h, deck, x, z, f, room, "vigil", built)


def stations(h):
    """The Throatway stations: the Surface Lock, the Fold station and the Spine's docks at the column (small hives: these
    four), the Recovery Wing, the Hub's blood and works gates, the Coil Hall, the Sanguine Hall, the Catacomb."""
    hc = (48.5, 50.5)

    def lock(built):
        d = h.dev("throatway", (54, 1, 24), SOUTH, (53, 1, 24), "courtyard", 0, station="surface_lock", var="surface_lock",
                  fp=[54, 1, 23, 55, 3, 24], built=built)
        return d, None

    def fold(built):
        d = h.dev("throatway", (54, -14, 24), WEST, (53, -14, 24), "intake", 1, station="fold", var="fold",
                  fp=[54, -14, 23, 55, -11, 24], built=built)
        return d, None

    def spine(deck):
        def f(built):
            return C.column_station(h, deck, FEET[deck], 315, built, "spine_d%d" % deck), None
        return f

    def wall(deck, x, z, face, room, name):
        def f(built):
            d, cells = niche(h.frame(room), deck, x, z, face, room, "throatway", built, w=2, station=name, var=name)
            return d, cells
        return f

    def hub_dock(bearing, name):
        def f(built):
            a = math.radians(bearing)
            ax = int(math.floor(hc[0] + 8.4 * math.cos(a)))
            az = int(math.floor(hc[1] + 8.4 * math.sin(a)))
            sx = int(math.floor(hc[0] + 6.6 * math.cos(a)))
            sz = int(math.floor(hc[1] + 6.6 * math.sin(a)))
            h.carve_spans(None, box(min(ax, sx), min(az, sz), max(ax, sx), max(az, sz), -14, -12), deck=1, rib=0, wall=BONE,
                          kind="alcove")
            d = h.dev("throatway", (ax, -14, az), face_to(sx - ax, sz - az), (sx, -14, sz), "hub", 1, station=name, var=name,
                      fp=[ax, -14, az, ax, -12, az], built=built)
            return d, None
        return f

    # (the Sanguine Hall's station in the wall beside its spoke's mouth, wherever a variant's shift lets the spoke open)
    dz = h.frame("sanguine").shift()[1]
    st = [lock, fold, spine(2), spine(3), wall(2, 24, 61, SOUTH, "recovery", "recovery"), hub_dock(135, "hub_blood"),
          hub_dock(45, "hub_works"), wall(3, 61, 34, EAST, "coil_hall", "coil"),
          wall(2, 61, 34 - dz if dz else 36, EAST, "sanguine", "sanguine"),
          wall(1, -2, 33, EAST, "bell_well", "catacomb")]
    for fn, built in slots(h, "throatway", st):
        d, cells = fn(built)
        if cells and len(cells) == 2:
            # the station's switchboard: a socket in the niche's second cell, beside the dock (its stand the station's)
            h.add_part(d, (cells[1][0], d["a"][1], cells[1][1], "hollow_socket", d["f"]))
            h.consoles.append({"cell": [cells[1][0], d["a"][1], cells[1][1]], "dev": d["id"], "stand": list(d["stand"])})
        else:
            h.consoles.append({"cell": list(d["a"]), "dev": d["id"], "stand": list(d["stand"])})
        if built:
            h.stations.append({"dev": d["id"], "deck": d["deck"], "name": d["station"], "dock": list(d["a"]),
                               "stand": list(d["stand"]), "run": "spine" if d["station"] in ("surface_lock", "fold") or
                               d["station"].startswith("spine") else "branch_" + d["station"]})


def ganglia(h):
    """The Ganglion: a relay niche on every landing (bearings 315, 225, 135), knots in the big halls' walls."""
    def knot(deck, x, z, f, room):
        return lambda built: niche(h.frame(room), deck, x, z, f, room, "ganglion", built, w=2, var="knot")

    gl = [lambda b: C.ganglion_niche(h, 1, FEET[1], 315, b), lambda b: C.ganglion_niche(h, 2, FEET[2], 225, b),
          lambda b: C.ganglion_niche(h, 3, FEET[3], 135, b),
          knot(2, 61, 18, EAST, "sanguine"), knot(3, -10, 5, SOUTH, "galley_hall"), knot(1, 10, 57, WEST, "shelf_s"),
          knot(3, 73, h.frame("coil_hall").room_box("coil_hall")[2] - 1, SOUTH, "coil_hall")]
    for fn, built in slots(h, "ganglion", gl):
        fn(built)


def consolers(h):
    """Consolers: a bench in a 2 x 2 alcove (the effigy beside her is the browser's)."""
    def alcove(deck, bx, a, f, stand, room):
        def fn(built):
            y, v = FEET[deck], h.frame(room)
            v.carve_spans(None, box(bx[0], bx[1], bx[2], bx[3], y, y + 2), deck=deck, rib=0, wall=BONE, kind="alcove")
            return v.dev("consoler", (a[0], y, a[1]), f, (stand[0], y, stand[1]), room, deck,
                         fp=[bx[0], y, bx[1], bx[2], y + 2, bx[3]], built=built)
        return fn

    def lung_side(built):
        a = math.radians(135)
        ax = int(math.floor(AX[0] + (h.rland + 1.0) * math.cos(a)))
        az = int(math.floor(AX[1] + (h.rland + 1.0) * math.sin(a)))
        sx = int(math.floor(AX[0] + (h.rland - 0.8) * math.cos(a)))
        sz = int(math.floor(AX[1] + (h.rland - 0.8) * math.sin(a)))
        h.carve_spans(None, box(min(ax, sx), min(az, sz), max(ax, sx), max(az, sz), -14, -12), deck=1, rib=0, wall=BONE,
                      kind="alcove")
        return h.dev("consoler", (ax, -14, az), face_to(sx - ax, sz - az), (sx, -14, sz), "landing_d1", 1,
                     fp=[ax, -14, az, ax, -12, az], built=built)

    cs = [alcove(1, (54, 43, 55, 44), (55, 43), WEST, (54, 44), "hub"), lung_side,
          alcove(1, (14, 26, 15, 27), (14, 26), SOUTH, (14, 28), "spoke1_w"),
          alcove(1, (21, 32, 22, 33), (21, 33), NORTH, (21, 31), "spoke1_w"),
          alcove(2, (8, 60, 9, 61), (8, 60), SOUTH, (8, 62), "recovery"),
          alcove(1, (41, 20, 42, 21), (41, 20), SOUTH, (41, 22), "intake")]
    for fn, built in slots(h, "consoler", cs):
        fn(built)


def censers(h):
    """Lull Censers: the chain-pull console on the floor, the censer hanging over the aisle (or the deep pens)."""
    ce = [("shelf_s", (2, -14, 46), (3, -14, 46), [4, -8, 50]), ("shelf_n", (2, -14, 22), (3, -14, 22), [4, -8, 14]),
          ("pens_d1", (-11, -14, 33), (-12, -14, 33), [-16, -11, 34])]          # (in the walk before the pens' doors)
    ce = [c for c in ce if c[0] in h.rooms]
    for (room, a, s, hang), built in slots(h, "censer", ce):
        v = h.frame(room)
        d = v.dev("censer", a, EAST if room != "pens_d1" else WEST, s, room, 1, hang=hang,
                  fp=[hang[0] - 1, hang[1] - 1, hang[2] - 1, hang[0] + 1, hang[1] + 1, hang[2] + 1], built=built)
        v.console(a, d["id"], s)


def second_lavage(h):
    """The second Lavage Colonnade (large): a short colonnade at the south gallery's head."""
    if h.capn("lavage") < 2:
        return
    for z in range(38, 45, 2):
        for x in (3, 5):
            for y in range(-14, -10):
                h.set(x, y, z, BONE)
    h.dev("lavage", (4, -14, 37), SOUTH, (2, -14, 37), "shelf_s", 1, path=[[4, -14, z] for z in range(37, 46)],
          fp=[3, -14, 38, 5, -11, 44], built=h.n("lavage") >= 2, var="short")


def second_spark(h):
    """The second Spark Gallery (large; built in a transport hive): an outer square of pedestals round the spire."""
    if h.capn("ignition") < 2:
        return
    sc = [[24, -14, 12, EAST], [32, -14, 12, WEST], [28, -14, 8, SOUTH], [28, -14, 16, NORTH]]
    h.dev("ignition", sc[0][:3], EAST, (25, -14, 15), "flight_works", 1, sc=sc, fp=[23, -14, 7, 33, -6, 17], spire=[28, -14, 12], sp=13,
          parts=[(s[0], -14, s[2], "hollow_socket", s[3]) for s in sc[1:]], built=h.n("ignition") >= 2, var="outer")


def seal_doors(h):
    """Sap-forceable seal-doors (both halves locked) across the corridors at the chokepoints (plan["doors"], sap True); the
    gate's and the pens' doors are never slack (sap False)."""
    for (deck, cells, f, role) in SEAL_DOORS:
        y = FEET[deck]
        if role == "crown":
            cells, f = h.crown_door
        ok = all(h.is_air(x, y, z) and h.is_air(x, y + 1, z) and h.g.get(x, y - 1, z) not in (None, AIR) for (x, z) in cells)
        if not ok:
            if h.strict:
                raise AssertionError("a seal-door could not be placed: deck %d %s" % (deck, cells))
            continue
        for (x, z) in cells:
            h.door(x, y, z, f)
        h.doors.append({"id": "door:%d" % (len(h.doors) + 1), "deck": deck, "cells": [[x, y, z] for (x, z) in cells], "f": f,
                        "sap": True, "role": role})


def keepers_hall(h):
    """Deck 1's quarters (Keepers, Sentinels): twelve rest niches, each a cell past a rib - in the west strip between the
    Catacomb and the column, two facing rows; or, in a variant, the same hall behind the Paddock's west wall, by the
    Drover's Ring they keep: six in the west wall, four beside the way to the Paddock, two at the hall's head."""
    if h.form("keepers") == "paddock":
        h.carve_spans("keepers_hall", box(13, 45, 20, 63, -14, -10), deck=1, rib=3, flesh=140, kind="quarters")
        h.carve_spans("keepers_link", box(20, 48, 22, 51, -14, -11), deck=1, rib=0, kind="corridor")
        spots = [(13, z, EAST) for z in range(46, 62, 3)] + [(20, z, WEST) for z in (46, 55, 58, 61)] + \
                [(x, 63, NORTH) for x in (15, 18)]
    else:
        h.carve_spans("keepers_hall", box(13, 3, 20, 21, -14, -10), deck=1, rib=3, flesh=140, kind="quarters")
        h.carve_spans("keepers_link", box(15, 21, 18, 28, -14, -11), deck=1, rib=0, kind="corridor")
        spots = [(13, z, EAST) for z in range(4, 20, 3)] + [(20, z, WEST) for z in range(4, 20, 3)]
    for (x, z, f) in spots:
        dx, dz = B.DIRS[f]
        h.dev("rest", (x, -14, z), f, (x + dx, -14, z + dz), "keepers_hall", 1)


def ring_alcoves(h, deck):
    """Growth alcoves (3 x 3 x 4 shells) off the Long Throat ring's outer wall on the diagonals, each joined to the ring by
    a 1-wide link stepping inward along its bearing (longer where a variant's ring swings in); a bearing whose shell would
    open into another room - or, in a variant, stand wall to wall with one: a niche cut into that wall would join them - is
    skipped."""
    y = FEET[deck]
    for bearing in (67.5, 157.5, 247.5, 337.5):
        a = math.radians(bearing)
        cx = int(math.floor(AX[0] + 31.5 * math.cos(a)))
        cz = int(math.floor(AX[1] + 31.5 * math.sin(a)))
        cells = [(x, z) for x in range(cx - 1, cx + 2) for z in range(cz - 1, cz + 2)]
        beside = [] if h.var.plain else [c for (x, z) in cells for c in ((x + dx, z + dz) for dx, dz in DIRS4)
                                         if c not in h.throats[deck]]
        if any(h.g.get(x, y, z) == AIR for (x, z) in cells + beside):
            continue
        link = []
        longer = int(math.ceil(max(0.0, -C.bend(h, deck, bearing))))
        for t in range(0, 4 + longer):
            r = 31.5 - t
            c = (int(math.floor(AX[0] + r * math.cos(a))), int(math.floor(AX[1] + r * math.sin(a))))
            if longer and link and c[0] != link[-1][0] and c[1] != link[-1][1]:
                link.append((c[0], link[-1][1]))        # (a way of its own: nobody steps across a corner)
            link.append(c)
        spans = {c: (y, y + 3) for c in cells}
        for c in link:
            spans.setdefault(c, (y, y + 2))
        name = h.carve_spans("ring_alcove_d%d_%d" % (deck, int(bearing)), spans, deck=deck, rib=0, flesh=300, kind="alcove")
        stand = next(c for c in link if c not in cells)
        h.shell(deck, name, (cx, y, cz), face_to(stand[0] - cx, stand[1] - cz), (stand[0], y, stand[1]),
                [[x, y, z] for (x, z) in cells])


def tanks(h):
    """The tanks: 2 x 2 plinths of sockets against hall walls with three cells reserved over them (the browser fills them:
    the Well Hall's cistern, the Galley Hall's sap, the haem bank, the gel crop, the serum rack, the resin store).  The
    plinths are the tank's own parts (stamped only for a tank the hive's record has: until then an empty, walkable bay)."""
    for kind, deck, room, bx in TANKS:
        if room not in h.rooms:
            continue
        y, v = FEET[deck], h.frame(room)
        b = v.room_box(room)
        if kind in ("cistern", "sap"):
            bx = (b[0], b[2] + 1, b[0] + 1, b[2] + 2)
        elif kind == "haem":
            bx = (62, b[5] - 3, 63, b[5] - 2)
        cells = v.cells(*[(x, z) for x in range(bx[0], bx[2] + 1) for z in range(bx[1], bx[3] + 1)])
        if not all(h.is_air(x, y, z) and (x, y, z) not in h.reserved for (x, z) in cells):
            if h.strict:
                raise AssertionError("a tank could not be placed: %s %s" % (kind, cells))
            continue
        tid = "tank:%s" % kind
        parts = []
        for (x, z) in cells:
            parts.append([x, y, z, "hollow_socket", 0])
            h.dcell[(x, y, z)] = tid
            for yy in range(y, y + 3):
                h.reserve((x, yy, z))
        h.tanks.append({"id": tid, "kind": kind, "deck": deck, "room": room,
                        "box": v.box6([bx[0], y, bx[1], bx[2], y + 2, bx[3]]), "parts": parts})


def inmost_console(h):
    """The Inmost Heart's second console: a socket on deck 3's landing, the free landing cell nearest bearing 330 (by
    the Spine station's rule), its stand a landing cell beside it."""
    d = getattr(h, "inmost", None)
    if d is None:
        return
    y = FEET[3]
    taken = set()
    for s in h.specs:
        for c in [s["a"], s["stand"]] + [p[:3] for p in s["parts"]]:
            if c[1] == y:
                taken.add((c[0], c[2]))
    cell = C.ring_cell_near(h, 330, taken)
    ring = set(h.ring_cells)
    nb = [(cell[0] + dx, cell[1] + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))
          if (cell[0] + dx, cell[1] + dz) in ring and (cell[0] + dx, cell[1] + dz) not in taken]
    stand = max(nb, key=lambda c: (math.hypot(c[0] + 0.5 - AX[0], c[1] + 0.5 - AX[1]), c))
    f = face_to(stand[0] - cell[0], stand[1] - cell[1])
    h.add_part(d, (cell[0], y, cell[1], "hollow_socket", f))
    h.reserve((cell[0], y, cell[1]), (stand[0], y, stand[1]))
    h.consoles.append({"cell": [cell[0], y, cell[1]], "dev": d["id"], "stand": [stand[0], y, stand[1]]})
    d["console3"] = [cell[0], y, cell[1]]
