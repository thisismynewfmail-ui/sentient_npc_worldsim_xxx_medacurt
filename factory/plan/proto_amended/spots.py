"""Kinds spread through the factory, placed from global priority lists so every size and doctrine builds exactly the table's
count (Vigil Lanterns, Throatway stations, Ganglion relays and knots, Consolers, Lull Censers, the second Lavage, the
second Spark Gallery).  Prototype."""
import math

from gen2 import (B, AIR, DECK, BONE, NORTH, EAST, SOUTH, WEST, AX, box, _dev, socket)
import common as C
import table as T

F = {"surface": 1, "d1": -14, "d2": -25, "d3": -36}
OPP = {NORTH: SOUTH, SOUTH: NORTH, EAST: WEST, WEST: EAST}


def niche(h, deck, ax, az, f, room, kind, w=1, hgt=3, **extra):
    """A device in a niche cut into a wall: the anchor (ax, az) one step behind the stand, facing f toward it."""
    y = F[deck]
    dx, dz = B.DIRS[f]
    sx, sz = ax + dx, az + dz
    if deck != "surface":
        cells = [(ax, az)]
        if w == 2:
            px, pz = B.DIRS[(f + 1) & 3]
            cells.append((ax + px, az + pz))
        h.carve_spans(None, {c: (y, y + hgt - 1) for c in cells}, deck=deck, rib=0, wall=BONE)
    return _dev(h, kind, (ax, y, az), f, (sx, y, sz), room, deck, fp=[ax, y, az, ax, y + hgt - 1, az], **extra)


VIGILS = [
    ("surface", 27, 3, EAST, "courtyard"), ("d1", 35, 39, EAST, "vestibule"),
    ("d2", 27, 12, EAST, "spoke_d2_n"), ("d2", 32, 12, WEST, "spoke_d2_n"),
    ("d3", 27, 12, EAST, "spoke_d3_n"), ("d3", 32, 12, WEST, "spoke_d3_n"),
    ("d1", 20, 27, SOUTH, "spoke1_w"), ("d1", 20, 32, NORTH, "spoke1_w"),
    ("d2", 27, 48, EAST, "spoke_d2_s"), ("d2", 32, 48, WEST, "spoke_d2_s"),
    ("d3", 27, 48, EAST, "spoke_d3_s"), ("d3", 32, 48, WEST, "spoke_d3_s"),
    ("d1", 27, 40, EAST, "spoke1_s"), ("d1", 32, 40, WEST, "spoke1_s"),
    ("d2", 48, 27, SOUTH, "spoke_d2_e"), ("d2", 48, 32, NORTH, "spoke_d2_e"),
    ("d3", 48, 27, SOUTH, "spoke_d3_e"), ("d3", 48, 32, NORTH, "spoke_d3_e"),
    ("surface", 35, 12, WEST, "courtyard"),
    ("d2", 12, 27, SOUTH, "spoke_d2_w"), ("d2", 12, 32, NORTH, "spoke_d2_w"),
    ("d3", 12, 27, SOUTH, "spoke_d3_w"), ("d3", 12, 32, NORTH, "spoke_d3_w"),
]


def place(h):
    n = lambda k: T.count(k, h.size, h.doctrine)   # noqa: E731
    keepers_hall(h)
    # --- Vigil Lanterns (pairs; the counts 6/10/14/18 fall on pair boundaries)
    for (deck, x, z, f, room) in VIGILS[: n("vigil")]:
        niche(h, deck, x, z, f, room, "vigil")
    # --- Throatway stations
    st = []
    st.append(lambda: _dev(h, "throatway", (54, 1, 24), SOUTH, (53, 1, 24), "courtyard", "surface", station="surface_lock",
                           fp=[54, 1, 23, 55, 3, 24]))
    st.append(lambda: _dev(h, "throatway", (54, -14, 24), WEST, (53, -14, 24), "intake", "d1", station="fold",
                           fp=[54, -14, 23, 55, -11, 24]))
    st.append(lambda: C.column_station(h, "d2", -25, 315))
    st.append(lambda: C.column_station(h, "d3", -36, 315))
    st.append(lambda: niche(h, "d2", 24, 61, SOUTH, "recovery", "throatway", w=2, station="recovery"))
    hc = (48.5, 50.5)

    def hub_dock(bearing, name):
        a = math.radians(bearing)
        ax = int(math.floor(hc[0] + 8.4 * math.cos(a)))
        az = int(math.floor(hc[1] + 8.4 * math.sin(a)))
        sx = int(math.floor(hc[0] + 6.6 * math.cos(a)))
        sz = int(math.floor(hc[1] + 6.6 * math.sin(a)))
        h.carve_spans(None, box(min(ax, sx), min(az, sz), max(ax, sx), max(az, sz), -14, -12), deck="d1", rib=0, wall=BONE)
        ddx, ddz = sx - ax, sz - az
        f = (EAST if ddx > 0 else WEST) if abs(ddx) >= abs(ddz) else (SOUTH if ddz > 0 else NORTH)
        _dev(h, "throatway", (ax, -14, az), f, (sx, -14, sz), "hub", "d1", station=name, fp=[ax, -14, az, ax, -12, az])
    st.append(lambda: hub_dock(135, "hub_blood"))
    st.append(lambda: hub_dock(45, "hub_works"))
    st.append(lambda: niche(h, "d3", 61, 34, EAST, "coil_hall", "throatway", w=2, station="coil"))
    st.append(lambda: niche(h, "d2", 61, 36, EAST, "sanguine", "throatway", w=2, station="sanguine"))
    st.append(lambda: niche(h, "d1", -2, 33, EAST, "bell_well", "throatway", w=2, station="catacomb"))
    for fn in st[: n("throatway")]:
        fn()
    # --- the Ganglion: a relay on every landing, knots in the big halls
    gl = [lambda: C.ganglion_niche(h, "d1", -14, 315), lambda: C.ganglion_niche(h, "d2", -25, 225),
          lambda: C.ganglion_niche(h, "d3", -36, 135),
          lambda: niche(h, "d2", 61, 18, EAST, "sanguine", "ganglion", w=2),
          lambda: niche(h, "d3", -10, 5, SOUTH, "galley_hall", "ganglion", w=2),
          lambda: niche(h, "d1", 10, 57, WEST, "shelf_s", "ganglion", w=2),
          lambda: coil_knot(h)]
    for fn in gl[: n("ganglion")]:
        fn()
    # --- Consolers: alcoves (2x2) with the bench inside
    cs = [lambda: alcove(h, "d1", (54, 43, 55, 44), (55, 43), WEST, (54, 44), "hub"),
          lambda: lung_alcove(h),
          lambda: alcove(h, "d1", (14, 26, 15, 27), (14, 26), SOUTH, (14, 28), "spoke1_w"),
          lambda: alcove(h, "d1", (21, 32, 22, 33), (21, 33), NORTH, (21, 31), "spoke1_w"),
          lambda: alcove(h, "d2", (8, 60, 9, 61), (8, 60), SOUTH, (8, 62), "recovery"),
          lambda: alcove(h, "d1", (41, 20, 42, 21), (41, 20), SOUTH, (41, 22), "intake")]
    for fn in cs[: n("consoler")]:
        fn()
    # --- Lull Censers: the console on the floor, the censer hanging over the aisle
    ce = [("shelf_s", (2, -14, 46), (3, -14, 46), [4, -8, 50]), ("shelf_n", (2, -14, 22), (3, -14, 22), [4, -8, 14]),
          ("pens_d1", (-11, -14, 37), (-12, -14, 37), [-16, -11, 34])]
    ce = [c_ for c_ in ce if c_[0] in h.rooms]
    for (room, a, s_, hang) in ce[: n("censer")]:
        _dev(h, "censer", a, EAST if room != "pens_d1" else WEST, s_, room, "d1", hang=hang,
             fp=[hang[0] - 1, hang[1] - 1, hang[2] - 1, hang[0] + 1, hang[1] + 1, hang[2] + 1])
    # --- the second Lavage Colonnade (large): a short colonnade at the south gallery's head
    if n("lavage") >= 2:
        for z in range(38, 45, 2):
            for x in (3, 5):
                for y in range(-14, -10):
                    h.g.set(x, y, z, BONE)
        _dev(h, "lavage", (4, -14, 37), SOUTH, (2, -14, 37), "shelf_s", "d1", path=[[4, -14, z] for z in range(37, 46)],
             fp=[3, -14, 38, 5, -11, 44])
    seal_doors(h)
    ring_alcoves(h, "d2")
    ring_alcoves(h, "d3")
    tanks(h)
    # --- the second Spark Gallery (large transport): an outer square of pedestals round the spire
    if n("ignition") >= 2:
        sc = [[24, -14, 12, EAST], [32, -14, 12, WEST], [28, -14, 8, SOUTH], [28, -14, 16, NORTH]]
        for s_ in sc[1:]:
            socket(h, s_[0], -14, s_[2], s_[3])
        _dev(h, "ignition", sc[0][:3], EAST, (25, -14, 15), "flight_works", "d1", sc=sc, fp=[23, -14, 7, 33, -1, 17],
             spire=[28, -14, 12])


def alcove(h, deck, bx, a, f, stand, room):
    y = F[deck]
    h.carve_spans(None, box(bx[0], bx[1], bx[2], bx[3], y, y + 2), deck=deck, rib=0, wall=BONE)
    return _dev(h, "consoler", (a[0], y, a[1]), f, (stand[0], y, stand[1]), room, deck, fp=[bx[0], y, bx[1], bx[2], y + 2, bx[3]])


def lung_alcove(h):
    """A Consoler beside the Choir Lung's ring: an alcove off the deck-1 landing at the south-west diagonal."""
    a = math.radians(135)
    ax = int(math.floor(AX[0] + (h.rland + 1.0) * math.cos(a)))
    az = int(math.floor(AX[1] + (h.rland + 1.0) * math.sin(a)))
    sx = int(math.floor(AX[0] + (h.rland - 0.8) * math.cos(a)))
    sz = int(math.floor(AX[1] + (h.rland - 0.8) * math.sin(a)))
    h.carve_spans(None, box(min(ax, sx), min(az, sz), max(ax, sx), max(az, sz), -14, -12), deck="d1", rib=0, wall=BONE)
    dx, dz = sx - ax, sz - az
    f = (EAST if dx > 0 else WEST) if abs(dx) >= abs(dz) else (SOUTH if dz > 0 else NORTH)
    return _dev(h, "consoler", (ax, -14, az), f, (sx, -14, sz), "landing_d1", "d1", fp=[ax, -14, az, ax, -12, az])


def coil_knot(h):
    b = h.rooms["coil_hall"]["box"]
    z0 = b[2]
    return niche(h, "d3", 73, z0 - 1, SOUTH, "coil_hall", "ganglion", w=2)


SEAL_DOORS = [
    # (deck, the door's lower-half cells, facing) - level floor only; together they cut every stair (the ramp, the Masks'
    # Stair, both towers on every deck) from the decks: a keyless walker stays on her deck until a door goes slack
    ("d1", [(42, 36), (42, 37), (42, 38)], WEST),                      # the ramp's foot (a walled landing, x 42..43)
    ("d1", [(45, 5), (45, 6), (45, 7)], EAST),                         # the Masks' Stair's foot (the atelier door)
    ("d1", [(13, 33), (14, 33), (15, 33)], NORTH),                     # the west tower's top (deck 1)
    ("d1", [(58, 48), (59, 48), (60, 48)], NORTH),                     # the south-east tower's top (deck 1)
    ("d2", [(13, 32), (14, 32), (15, 32)], NORTH),                     # the west tower on deck 2 (down)
    ("d2", [(17, 32), (18, 32), (19, 32)], NORTH),                     # the west tower on deck 2 (up)
    ("d2", [(55, 44), (55, 45), (55, 46), (55, 47)], WEST),            # the south-east tower on deck 2
    ("d3", [(17, 32), (18, 32), (19, 32)], NORTH),                     # the west tower's foot (deck 3)
    ("d3", [(55, 44), (55, 45), (55, 46), (55, 47), (55, 48)], WEST),  # the south-east tower's foot (deck 3)
    ("d2", [(28, -3), (29, -3), (30, -3), (31, -3)], SOUTH),           # the Choir Crown's door (the Cantor's sanctum)
]


def seal_doors(h):
    """Sap-forceable seal-doors (both halves locked) across the corridor at chokepoints; the plan lists them for the sap
    main (doors.sap True) - the gate and the pens' doors are never slack (sap False)."""
    h.doors = getattr(h, "doors", [])
    for (deck, cells, f) in SEAL_DOORS:
        y = F[deck]
        if deck == "d2" and cells[0][1] == -3 and h.size == "small":
            cells = [(x, h.crown_box[3] + 1) for (x, _) in cells]
        ok = all(h.g.get(x, y, z) == AIR and h.g.get(x, y + 1, z) == AIR and h.g.get(x, y - 1, z) not in (None, AIR)
                 for (x, z) in cells)
        if not ok:
            print("SEAL DOOR NOT PLACED", deck, cells)
            continue
        for (x, z) in cells:
            h.door(x, y, z, f)
        h.doors.append({"id": "door:%d" % (len(h.doors) + 1), "deck": deck, "cells": [[x, y, z] for (x, z) in cells], "f": f,
                        "sap": True})


def keepers_hall(h):
    """Deck 1's quarters (Keepers, Sentinels): rest niches in the west strip between the Catacomb and the column."""
    h.carve_spans("keepers_hall", box(13, 3, 20, 21, -14, -10), deck="d1", rib=3, flesh=140, kind="quarters")
    h.carve_spans("keepers_link", box(15, 21, 18, 28, -14, -11), deck="d1", rib=0, kind="corridor")
    for i in range(12):
        x = 13 if i < 6 else 20
        z = 4 + 3 * (i % 6)
        f = EAST if x == 13 else WEST
        _dev(h, "rest", (x, -14, z), f, (x + (1 if x == 13 else -1), -14, z), "keepers_hall", "d1")


def ring_alcoves(h, deck):
    """Four growth alcoves (3x3x4 shells) off the Long Throat ring's outer wall, between the spokes and clear of the towers
    and the sector halls; each joined to the ring by its own overlap."""
    y = F[deck]
    h.growth = getattr(h, "growth", [])
    for bearing in (67.5, 157.5, 247.5, 337.5):
        a = math.radians(bearing)
        cx = int(math.floor(AX[0] + 31.5 * math.cos(a)))
        cz = int(math.floor(AX[1] + 31.5 * math.sin(a)))
        cells = [(x, z) for x in range(cx - 1, cx + 2) for z in range(cz - 1, cz + 2)]
        # skip if any cell is already open (another room) at this deck's feet level
        if any(h.g.get(x, y, z) == AIR for (x, z) in cells):
            continue
        # the link: cells stepping from the alcove toward the ring's interior (r 30) along the bearing
        link = []
        for t in range(0, 4):
            r = 31.5 - t
            lx = int(math.floor(AX[0] + r * math.cos(a)))
            lz = int(math.floor(AX[1] + r * math.sin(a)))
            link.append((lx, lz))
        spans = {c: (y, y + 3) for c in cells}
        for c in link:
            spans.setdefault(c, (y, y + 2))
        h.carve_spans("grow_%s_%d" % (deck, int(bearing)), spans, deck=deck, rib=0, flesh=300, kind="alcove")
        h.growth.append({"id": "grow:alcove:%s:%d" % (deck, len(h.growth)), "deck": deck, "room": "grow_%s_%d" % (deck, int(bearing)),
                         "a": [cx, y, cz], "stand": [link[-1][0], y, link[-1][1]]})


TANKS = [
    # (kind, deck, room, box of cells (x0, z0, x1, z1) inside the room against its wall)
    ("cistern", "d3", "well_hall", None), ("sap", "d3", "galley_hall", None), ("haem", "d2", "sanguine", (62, None, 63, None)),
    ("gel", "d3", "gut_annex", (45, 37, 46, 38)), ("serum", "d2", "warm_gallery", (-15, 22, -14, 23)),
    ("resin", "d2", "recovery", (7, 63, 8, 64)),
]


def tanks(h):
    """Tanks: 2x2 socket plinths against hall walls (the client draws the bladders, flasks and racks on them)."""
    h.tanks = []
    for kind, deck, room, bx in TANKS:
        if room not in h.rooms:
            continue
        y = F[deck]
        b = h.rooms[room]["box"]
        if kind == "cistern":
            bx = (b[0], b[2] + 1, b[0] + 1, b[2] + 2)
        elif kind == "sap":
            bx = (b[0], b[2] + 1, b[0] + 1, b[2] + 2)
        elif kind == "haem":
            bx = (62, b[5] - 3, 63, b[5] - 2)
        cells = [(x, z) for x in range(bx[0], bx[2] + 1) for z in range(bx[1], bx[3] + 1)]
        if not all(h.g.get(x, y, z) == AIR and (x, y, z) not in h.reserved for (x, z) in cells):
            print("TANK NOT PLACED", kind, cells)
            continue
        for (x, z) in cells:
            socket(h, x, y, z)
            for yy in range(y, y + 3):
                h.reserve((x, yy, z))
        h.tanks.append({"id": "tank:%s" % kind, "kind": kind, "deck": deck, "box": [bx[0], y, bx[1], bx[2], y + 2, bx[3]]})
