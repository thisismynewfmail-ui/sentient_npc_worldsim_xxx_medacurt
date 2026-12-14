"""Deck 1 (feet -14): The Fold - receiving, grading, holding, the Masks' craft, flight.  Prototype builders."""
import math

import table as T
import common as C

from gen2 import (B, AIR, DECK, GRATE, GLASS, LAMP, VEIN, CONDUIT, BARS, SEAL, STAIRS, SLAB, BONE, CARAPACE, FLESH, RESIN, PAD,
                  BELT, GULLET, VAULT, NORTH, EAST, SOUTH, WEST, PIPE_X, PIPE_Z, PIPE_Y, AX, box, dome, vault, union, disc_cells,
                  _dev, socket, foot_pipe, SOCKET)
from sentient.hollow import hive_gen as V1

F1 = -14


def counts(h):
    """per-size counts used on this deck (the doctrine x size table lives in table.py; prototype values)."""
    s = h.size
    big = s == "large"
    t = {k: T.count(k, s, h.doctrine) for k in ("lavage", "drover", "carillon", "ganglion", "consoler", "mimic", "lexicon",
                                                   "memory", "stand", "censer", "lung", "ignition", "throatway", "vine")}
    return dict(t, **{"tiers_per_wall": 3 if big else 2, "shelf": T.count("shelfward", s, h.doctrine),
            "vault": {"small": 8, "medium": 12, "large": 16}[s],
            "shelf_galleries": 1 if s == "small" else 2})


def build(h):
    c = counts(h)
    h._c = c
    breath_hall(h, c)
    flight_works(h)
    atelier(h, c)
    intake(h)
    hub_and_paddock(h, c)
    catacomb(h, c)
    west_wing(h)
    stairs_down(h)
    balcony_rails(h)
    stands(h, c)


def balcony_rails(h):
    """After every deck-1 carve (the west wing's corridor opens under the Bell-Well's rim): wherever a balcony meets
    open air with no floor under it (the galleries' aisles, the dome's rim, the corridor's and the spoke's mouths) a rail
    on the air side, 2 high from tier 3."""
    for cells, fy, lev in getattr(h, "_balconies", ()):
        for (x, z) in sorted(cells):
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, z + dz)
                if q in cells:
                    continue
                if h.g.get(q[0], fy, q[1]) == AIR and h.g.get(q[0], fy + 1, q[1]) == AIR \
                        and h.g.get(q[0], fy - 1, q[1]) == AIR:
                    h.rail(q[0], fy, q[1], high=2 if lev == 2 else 1)


# --------------------------------------------------------------------------------------------------------- the column
def breath_hall(h, c):
    """Deck 1's landing is the Breath Hall: the Choir Lung hangs in the core; six thrones against the ring's outer wall;
    two vine bays off the ring; the Ganglion relay niche."""
    cx, cz = AX
    # doors (spokes) out of the ring: N to the Flight Works, E to the Intake Hall, S to the Paddock, W to the Bell-Well
    h.carve_spans("spoke1_n", box(28, 17, 31, 23, F1, -9), deck="d1", rib=0, kind="corridor")
    h.carve_spans("spoke1_e", box(36, 28, 41, 31, F1, -9), deck="d1", rib=0, kind="corridor")
    h.carve_spans("spoke1_s", box(28, 36, 31, 43, F1, -9), deck="d1", rib=0, kind="corridor")
    h.carve_spans("spoke1_w", box(9, 28, 23, 31, F1, -9), deck="d1", rib=0, kind="corridor")
    # the Lung: anchor = throne 0; six thrones at bearings 30 + 60k (between the doors), against the outer wall
    sc = []
    for k in range(6):
        a = math.radians(30 + 60 * k)
        r = h.rland - 0.6
        x = int(math.floor(cx + r * math.cos(a)))
        z = int(math.floor(cz + r * math.sin(a)))
        # face the core
        dx, dz = cx - (x + 0.5), cz - (z + 0.5)
        f = (EAST if dx > 0 else WEST) if abs(dx) > abs(dz) else (SOUTH if dz > 0 else NORTH)
        sc.append([x, F1, z, f])
    a0 = sc[0]
    for s in sc[1:]:
        socket(h, s[0], F1, s[2], s[3])
    stand = [a0[0] + B.DIRS[a0[3]][0], F1, a0[2] + B.DIRS[a0[3]][1]]
    _dev(h, "lung", a0[:3], a0[3], stand, "landing_d1", "d1", sc=sc, hub=[30, -9, 30],
         fp=[25, -12, 25, 34, -5, 34])
    # vine bays against the ring's NW and SE diagonals (3x3), a flesh knot over the middle
    for bearing in (225, 45):
        a = math.radians(bearing)
        bx = int(math.floor(cx + (h.rland + 0.8) * math.cos(a)))
        bz = int(math.floor(cz + (h.rland + 0.8) * math.sin(a)))
        h.carve_spans(None, box(bx - 1, bz - 1, bx + 1, bz + 1, F1, -9), deck="d1", rib=0, ceil=FLESH)
        _dev(h, "vine", (bx, -9, bz), SOUTH, (bx, F1, bz), "landing_d1", "d1")
        for y in range(F1, -9):
            h.reserve((bx, y, bz))
    pass


def flight_works(h):
    """The Flight Works under the pad: a dome, the Spark Gallery's four pedestals round the spire's foot, the spire's
    lined shaft up into the pad's underside."""
    h.carve_spans("flight_works", dome(28.5, 12.5, 8.0, F1, 6, 3), deck="d1", rib=6, flesh=40, centre=(28.5, 12.5))
    h.carve_spans("spire_shaft", box(27, 11, 29, 13, -5, -1), deck="d1", rib=0, kind="shaft")
    socket(h, 28, F1, 12)                         # the spire's foot
    sc = [[26, F1, 10, EAST], [30, F1, 10, WEST], [26, F1, 14, EAST], [30, F1, 14, WEST]]
    for s in sc[1:]:
        socket(h, s[0], F1, s[2], s[3])
    _dev(h, "ignition", sc[0][:3], EAST, (28, F1, 17), "flight_works", "d1", sc=sc, fp=[25, F1, 9, 31, -1, 15],
         spire=[28, F1, 12])


def atelier(h, c):
    """The Atelier of Faces under the quarters, the Vault Hall a mezzanine over its east side (feet -8), the Lexicon
    Well under the vaults' chute, the Masks' Stair's foot at its west door."""
    h.carve_spans("atelier", vault(46, 2, 58, 20, F1, 8, 9, axis="z"), deck="d1", rib=4, flesh=120)
    h.carve_spans(None, box(45, 5, 46, 7, F1, -11), deck="d1", rib=0)          # the Masks' Stair's foot -> atelier
    # the mezzanine: slab at -9 over x 54..58, z 2..12, a rail along x 54; its stair a walled run down the east wall
    # (x 56..58, z 13..18, solid underneath), a bone wall at x 55 beside it
    for x in range(54, 59):
        for z in range(2, 13):
            h.g.set(x, -9, z, DECK)
    for z in range(2, 13):
        h.rail(54, -8, z, high=2)
    h.run([[(x, 13 + i) for x in range(56, 59)] for i in range(6)], -8, NORTH, carve=False)
    for i in range(6):
        z = 13 + i
        for x in range(56, 59):
            for y in range(F1, -10 - i):
                h.g.set(x, y, z, BONE)
        for y in range(F1, -5):
            h.g.set(55, y, z, BONE)
    h.rooms["vault_hall"] = {"deck": "d1", "box": [55, -8, 2, 58, -6, 12], "kind": "mezzanine"}
    # vaults on the mezzanine's east wall, the gullet at its north end (goods capsules from every deck)
    nv = c["vault"]
    h.vaults = getattr(h, "vaults", [])
    zs = [z for z in range(3, 13)][: min(nv, 10)]
    for z in zs:
        h.g.set(58, -8, z, VAULT, WEST)
        h.tiles[(58, -8, z)] = {"type": "chest", "inv": [None] * 27, "owner": None, "plot": "hive"}
        h.vaults.append([58, -8, z])
        h.anchors.append({"k": "vault", "p": [58, -8, z], "s": [57, -8, z], "f": WEST, "deck": "d1"})
    h.g.set(58, -8, 2, GULLET)
    h.tiles[(58, -8, 2)] = {"type": "chest", "inv": [None] * 9, "owner": None, "plot": "hive"}
    h.gullets = getattr(h, "gullets", [])
    h.gullets.append({"id": "gullet_d1", "deck": "d1", "a": [58, -8, 2], "s": [57, -8, 3], "dock": [57, -8, 2]})
    # the Lexicon Well under the chute; the mimic booths under the mezzanine (glass between her and the Mask)
    if c["lexicon"]:
      _dev(h, "lexicon", (56, F1, 10), WEST, (54, F1, 10), "atelier", "d1", fp=[55, F1, 10, 57, -10, 10], chute=[56, -9, 10])
    for i in range(c["mimic"]):
        z = 3 + 2 * i
        _dev(h, "mimic", (55, F1, z), EAST, (54, F1, z), "atelier", "d1", fp=[55, F1, z, 57, -12, z], mask_seat=[57, F1, z])
        for y in range(F1, -11):
            h.g.set(56, y, z, GLASS)
    # the Memory Loom, the Echo Cistern, the Skin Vat along the west wall
    for i in range(c["memory"]):
        _dev(h, "memory", (47, F1, 5 + 3 * i), EAST, (48, F1, 5 + 3 * i), "atelier", "d1")
    _dev(h, "echo", (47, F1, 12), EAST, (48, F1, 12), "atelier", "d1")
    _dev(h, "skinvat", (47, F1, 16), EAST, (49, F1, 16), "atelier", "d1", fp=[46, F1, 15, 48, -11, 17])
    # display stands (a small study gallery): v1's room rule (3x3 clear, three over)
    h.stand_spots = [(51, 4, "atelier"), (51, 8, "atelier"), (51, 12, "atelier"), (51, 16, "atelier"), (42, 24, "intake"),
                     (42, 28, "intake")]


def stands(h, c):
    """The study gallery's display stands (v1's room rule: 3x3 clear at body height, three clear over the plate)."""
    for (x, z, room) in h.stand_spots[: c["stand"]]:
        did = h._next("stand")
        h.g.set(x, F1, z, B.DISPLAY_STAND, 0)
        h.tiles[(x, F1, z)] = {"type": "display", "v": 1, "by": None, "t": 0.0, "occ": None, "name": None, "since": None,
                               "cool": 0.0, "cfg": dict(V1.gallery_cfg(h.seed))}
        h.devices.append({"id": did, "kind": "stand", "a": [x, F1, z], "f": SOUTH, "slots": 1, "stand": [x, F1, z + 1],
                          "room": room, "deck": "d1", "ch": "&"})
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for yy in range(F1, F1 + 4):
                    h.reserve((x + dx, yy, z + dz))


def intake(h):
    """The Intake Hall (the Fold station under the Surface Lock's shaft), the Lavage lane south along the east edge,
    the vestibule at the ramp's foot."""
    h.carve_spans("intake", vault(40, 22, 56, 33, F1, 9, 10, axis="x"), deck="d1", rib=4, flesh=60)
    # the Fold station: the capsule docks under the shaft, its iris facing west
    pass
    # the Lavage Colonnade: a lane x 58..62, z 24..45; the moving floor x 60; rib pillars x 59/61 every 2 (z 28..42)
    h.carve_spans("lavage_lane", vault(58, 24, 62, 45, F1, 6, 7, axis="z"), deck="d1", rib=3)
    h.carve_spans(None, box(57, 24, 58, 26, F1, -10), deck="d1", rib=0)          # intake -> lane
    for z in range(28, 43, 2):
        for x in (59, 61):
            for y in range(F1, -8):
                h.g.set(x, y, z, BONE)
    if h._c["lavage"]:
      _dev(h, "lavage", (60, F1, 25), SOUTH, (58, F1, 25), "lavage_lane", "d1", path=[[60, F1, z] for z in range(25, 45)],
         fp=[59, F1, 26, 61, -9, 44])
    # the vestibule at the ramp's foot (x 43): north into the intake, west to the column's east spoke, south to the hub
    h.carve_spans("vestibule", box(36, 32, 41, 41, F1, -8), deck="d1", rib=4, flesh=40)
    h.carve_spans("ramp_foot", box(42, 36, 43, 38, F1, -11), deck="d1", rib=0, kind="landing")


def hub_and_paddock(h, c):
    """The Intake Hub (a dome: the Grading Carousel, six out-gates, the Tally's count-room off it) and the Paddock (a
    dome under a 2x2 light-shaft to the courtyard: the Drover's Ring), a window between them."""
    hc = (48.5, 50.5)
    h.carve_spans("hub", dome(hc[0], hc[1], 8.0, F1, 6, 4), deck="d1", rib=6, flesh=60, centre=hc)
    h.carve_spans(None, box(46, 40, 50, 44, F1, -9), deck="d1", rib=0)           # vestibule -> hub
    h.carve_spans(None, box(56, 45, 60, 47, F1, -10), deck="d1", rib=0)          # lane -> hub
    # the Carousel: the wheel's plinth (sockets) r <= 3.5, the hub axle (anchor) in the middle; plates on the rim
    wheel = [(x, z) for (x, z) in disc_cells(hc[0], hc[1], 3.5)]
    for (x, z) in wheel:
        socket(h, x, F1, z)
    rim = []
    for k in range(6):
        a = math.radians(60 * k)
        rim.append([round(hc[0] + 2.6 * math.cos(a) - 0.5, 1), F1, round(hc[1] + 2.6 * math.sin(a) - 0.5, 1)])
    gates = {}
    for name, ang in (("ward", 180), ("quiet", 225), ("atelier", 270), ("rest", 315), ("works", 45), ("blood", 135)):
        a = math.radians(ang)
        gates[name] = [int(math.floor(hc[0] + 6.2 * math.cos(a))), F1, int(math.floor(hc[1] + 6.2 * math.sin(a)))]
    _dev(h, "carousel", (48, F1, 50), NORTH, (48, F1, 45), "hub", "d1", sc=[r + [0] for r in rim], gates=gates,
         fp=[44, F1, 46, 52, -6, 54], wheel=[hc[0], F1, hc[1], 3.5])
    # the Tally's count-room: a high niche south of the hub (x 46..50, z 58..62)
    h.carve_spans("tally_room", box(46, 58, 50, 62, F1, -6), deck="d1", rib=0, flesh=200)
    _dev(h, "tally", (48, F1, 61), NORTH, (48, F1, 59), "tally_room", "d1", fp=[47, F1, 60, 49, -7, 62])

    pass
    # the Paddock: a dome, the light-shaft (x 29..30, z 49..50) to a grate in the courtyard
    pc = (30.0, 50.0)
    h.carve_spans("paddock", dome(pc[0], pc[1], 8.0, F1, 6, 4), deck="d1", rib=6, flesh=40, centre=pc)
    h.carve_spans("light_shaft", box(29, 49, 30, 50, -5, -1), deck="d1", rib=0, kind="shaft")
    for x in (29, 30):
        for z in (49, 50):
            h.g.set(x, 0, z, GRATE)
    # the window: glass through the walls between the paddock and the hub (x 38..40)
    for x in range(38, 41):
        for z in range(48, 53):
            for y in range(-12, -9):
                h.g.set(x, y, z, GLASS)
    for x in range(38, 41):
        for z in range(47, 54):
            for y in range(-13, -8):
                if not h.g.defined(x, y, z):
                    h.g.set(x, y, z, BONE)
    # the Drover's Ring: the track r 3.5..4.5 round the shaft's foot, a rail of bars at r 6 with two gates (N, S)
    track = [c_ for c_ in disc_cells(pc[0], pc[1], 4.5) if math.hypot(c_[0] + 0.5 - pc[0], c_[1] + 0.5 - pc[1]) >= 3.5]
    for (x, z) in disc_cells(pc[0], pc[1], 6.5):
        d = math.hypot(x + 0.5 - pc[0], z + 0.5 - pc[1])
        if 5.5 <= d <= 6.5 and not (29 <= x <= 30):
            h.rail(x, F1, z, high=1)
    if c["drover"]:
      _dev(h, "drover", (30, F1, 43), SOUTH, (30, F1, 42), "paddock", "d1", path=[[x, F1, z] for (x, z) in track],
         hub=[30, -7, 50], fp=[26, -9, 46, 33, -6, 53])


def catacomb(h, c):
    """The Shelf Wards: the north gallery (z 0..24) and the south gallery (z 36..60), a vaulted aisle x -1..9 each, joined at
    their heads by the Bell-Well (a round well, z 24..36).  Tiers of ten niches cut two deep into both walls (two levels;
    three in large hives) open onto fixed catwalks (2 wide + a rail cell, slabs over the floor's edge strips), a
    cross-bridge at each far end reached by a run up the aisle, a run from tier 2 to tier 3 on the west strip, and two
    balconies round the well (tiers 2 and 3) joining every strip."""
    levels = 3 if c["tiers_per_wall"] == 3 else 2
    if c["shelf_galleries"] == 2:
        h.carve_spans("shelf_n", vault(-1, 0, 9, 24, F1, 8, 9, axis="z"), deck="d1", rib=2, flesh=80)
    h.carve_spans("shelf_s", vault(-1, 36, 9, 60, F1, 8, 9, axis="z"), deck="d1", rib=2, flesh=80)
    wc = (4.5, 30.0)
    h.carve_spans("bell_well", union(dome(wc[0], wc[1], 6.0, F1, 9, 0), box(-1, 24, 9, 36, F1, -6)), deck="d1", rib=3, flesh=80,
                  centre=wc)
    built = 0
    want = c["shelf"]
    gals = (("shelf_n", list(range(6, 25, 2)), (0, 1), "n"), ("shelf_s", list(range(36, 55, 2)), (59, 60), "s"))
    if c["shelf_galleries"] == 1:
        gals = gals[1:]
    for gname, nz, bridge, end in gals:
        runz = (2, 3, 4) if end == "n" else (58, 57, 56)
        for lev in range(levels):
            fy = F1 + 3 * lev
            for side, xn, f_in, xin in (("w", -3, EAST, -2), ("e", 10, WEST, 10)):
                cells = [(xn, z) for z in nz] + [(xn + 1, z) for z in nz]
                h.carve_spans(None, {(x, z): (fy, fy + 1) for (x, z) in cells}, deck="d1", rib=0, wall=BONE)
                if built < want:
                    sc = [[xin, fy, z, f_in] for z in nz]
                    a = sc[4][:3]
                    stand = [(-1 if side == "w" else 9), fy, sc[4][2]]
                    _dev(h, "shelfward", a, f_in, stand, gname, "d1", sc=sc,
                         fp=[min(xn, xn + 1), fy, nz[0], max(xn, xn + 1), fy + 1, nz[-1]], tier=lev, wall=side)
                    built += 1
            if lev == 0:
                continue
            ys = fy - 1
            zs_all = [z for z in range(min(nz[0], bridge[0]), max(nz[-1], bridge[1]) + 1)]
            for z in zs_all:
                for x in (-1, 0, 1, 7, 8, 9):
                    if lev == 2 and x in (-1, 0, 1) and z in runz:
                        continue                                   # (the tier-2 -> 3 run rises here)
                    if lev == 2 and x in (-1, 0, 1) and z == (runz[-1] + (1 if end == "n" else -1)):
                        continue                                   # (headroom over the run's foot)
                    h.g.set(x, ys, z, DECK)
                for x in (1, 7):
                    if z in bridge:
                        continue                                   # (the bridge joins the strips across the aisle)
                    if not (lev == 2 and x == 1 and (z in runz)):
                        h.rail(x, fy, z, high=2 if lev == 2 else 1)
            for z in bridge:
                for x in range(-1, 10):
                    h.g.set(x, ys, z, DECK)
            zr = bridge[1] + 1 if end == "n" else bridge[0] - 1
            for x in range(2, 7):
                if lev == 1 and x in (3, 4, 5):
                    continue                                       # (the aisle run arrives here)
                h.rail(x, fy, zr, high=2 if lev == 2 else 1)
        # floor -> tier 2: a run up the aisle onto the bridge; its middle step (2 above the aisle) railed on both sides
        h.run([[(x, z) for x in range(3, 6)] for z in runz], F1 + 3, NORTH if end == "n" else SOUTH, carve=False)
        for x in (2, 6):
            h.rail(x, F1 + 2, runz[1], high=1)
        if levels == 3:
            # tier 2 -> tier 3: a run up the west strip onto the upper bridge, a rail along its open side
            h.run([[(x, z) for x in (-1, 0)] for z in runz], F1 + 6, NORTH if end == "n" else SOUTH, carve=False)
            for i, z in enumerate(runz):
                h.rail(1, F1 + 6 - i, z, high=2)
            # tier 3's edge over the run's foot (3 above tier 2)
            zf = runz[-1] + (1 if end == "n" else -1)
            for x in (-1, 0):
                h.rail(x, F1 + 6, zf, high=1)
    # the well: balconies at tier 2 (and 3) round an open middle (r < 2.6), every strip joined to them
    for lev in range(1, levels):
        fy = F1 + 3 * lev
        cells = set(disc_cells(wc[0], wc[1], 6.0)) | {(x, z) for x in range(-1, 10) for z in range(24, 37)}
        for (x, z) in cells:
            d = math.hypot(x + 0.5 - wc[0], z + 0.5 - wc[1])
            if d > 2.6:
                h.g.set(x, fy - 1, z, DECK)
            elif d > 1.6:
                h.rail(x, fy, z, high=2)
        h._balconies = getattr(h, "_balconies", []) + [(cells, fy, lev)]
    if c["carillon"]:
      _dev(h, "carillon", (4, F1, 30), NORTH, (4, F1, 32), "bell_well", "d1", fp=[3, -10, 29, 5, -7, 31],
         peal=[4.5, -8, 30.0])
    # censers over each gallery: the chain-pull console on the floor near the head, the censer hanging over the aisle
    pass
    # consolers at the gallery heads (alcoves in the west spoke's walls)
    pass


def west_wing(h):
    """Beyond the Catacomb (low: 6 high): the Transport Racks (v1's racks moved by (dx, -33)) and the deep pens (v1's
    under-pens moved by (pdx, -16)), joined to the Bell-Well by a corridor.  Small hives (one rack, two pens) sit closer."""
    small = h.size == "small"
    wx = -8 if small else -14
    h.carve_spans("corr1_racks", box(wx, 27, -2, 31, F1, -10), deck="d1", rib=0)
    h.carve_spans("racks", box(-18, 8, -5, 23, F1, -9) if small else box(-26, 8, -9, 23, F1, -9), deck="d1", rib=6)
    h.carve_spans(None, box(wx, 24, wx + 2, 28, F1, -10), deck="d1", rib=0)
    h.carve_spans("pens_d1", box(-16, 33, -5, 39, F1, -11) if small else box(-23, 33, -10, 39, F1, -11), deck="d1", rib=0, flesh=120)
    h.carve_spans(None, box(wx, 30, wx + 2, 34, F1, -10), deck="d1", rib=0)
    dx, dz = (-22 if small else -30), -33
    cols = (V1.RACKS_TRANSPORT if h.doctrine == "transport" else V1.RACKS)[h.size]
    rows = ((42, SOUTH, 43, 41, 44), (55, NORTH, 54, 56, 53), (49, NORTH, 48, 50, 47))
    for (n, (za, f, zf, zb, zs)) in zip(cols, rows):
        if not n:
            continue
        xs = V1.RACK_X[:n]
        x0, x1 = xs[0] - 1, xs[-1] + 1
        for x in range(x0, x1 + 1):
            lattice = x not in xs
            for yy in range(-14, -10):
                for z in (za, zf):
                    if lattice or yy == -11:
                        h.g.set(x + dx, yy, z + dz, BONE)
            if not (za == 42 and x >= 12) and not (za == 55 and wx <= x + dx <= wx + 2):
                for yy in range(-14, -10):
                    h.g.set(x + dx, yy, zb + dz, BONE if x % 2 else CARAPACE)
            h.g.set(x + dx, -15, zf + dz, CONDUIT, PIPE_X)
            if not h.g.defined(x + dx, -16, zf + dz):
                h.g.set(x + dx, -16, zf + dz, DECK)
        for x in xs:
            for t in V1.TIERS:
                _dev(h, "berth", (x + dx, t, za + dz), f, (x + dx, -14, zs + dz), "racks", "d1")
            for c_ in ((x, -14, zs), (x, -14, zf), (x, -13, zf), (x, -12, zf)):
                h.reserve((c_[0] + dx, c_[1], c_[2] + dz))
    # deep pens
    pdx, pdz = (-38 if small else -46), -16
    n = {"small": 2, "medium": 3, "large": 3}[h.size]
    for (x0, door_x) in ((24, 25), (29, 30), (33, 34))[:n]:
        h.pen(x0 + pdx, 52 + pdz, x0 + 2 + pdx, 54 + pdz, -14, (door_x + pdx, -14, 51 + pdz), NORTH, False, "pens_d1")
    pass


def stairs_down(h):
    """Two stairwells to deck 2: the Column Stair (west of the column, from the west spoke) and the Far Stair (south-east,
    off the hub and the Lavage lane)."""
    h.carve_spans("w_strip", box(13, 32, 19, 35, F1, -10), deck="d1", rib=0)      # spoke -> the column stair's top
    h.column_stair_1 = h.switchback("stair_d1d2_col", 13, 37, F1, 6, 5, along="z", sign=1, deck_from="d1", deck_to="d2")
    h.carve_spans(None, box(57, 44, 60, 47, F1, -10), deck="d1", rib=0)
    h.far_stair_1 = h.switchback("stair_d1d2_far", 58, 51, F1, 6, 5, along="z", sign=1, deck_from="d1", deck_to="d2")
    h.carve_spans(None, box(58, 47, 60, 48, F1, -10), deck="d1", rib=0)
