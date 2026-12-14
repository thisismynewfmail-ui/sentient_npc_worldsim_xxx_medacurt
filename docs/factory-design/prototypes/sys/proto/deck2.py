"""Deck 2 (feet -25): The Sanguine Works - blood, recovery, the Cantor, the heart.  Prototype builders."""
import math

from gen2 import (B, AIR, DECK, GRATE, GLASS, LAMP, CONDUIT, BARS, STAIRS, BONE, CARAPACE, FLESH, RESIN, BELT, GULLET, NORTH, EAST,
                  SOUTH, WEST, PIPE_X, PIPE_Y, PIPE_Z, AX, box, dome, vault, union, disc_cells, _dev, socket, foot_pipe)
import common as C
import table as T

F2 = -25


def counts(h):
    ks = ("frame", "orrery", "spinneret", "thorn", "bellows", "bloom", "orchard", "arbour", "cradle", "organ", "murmur", "lattice",
          "consoler", "ganglion")
    c = {k: T.count(k, h.size, h.doctrine) for k in ks}
    c.update({"cap_" + k: T.cap(k, h.size) for k in ks})
    return c


def build(h):
    c = counts(h)
    C.throat_ring(h, "d2", F2)
    C.spokes(h, "d2", F2)
    pass
    heart(h)
    towers(h)
    sanguine(h, c)
    recovery(h, c)
    warm(h, c)
    crown(h, c)
    pass


def heart(h):
    """The Inmost Heart hangs in the core between decks 2 and 3; its console at the deck-2 landing's rail (east)."""
    x, z = 35, 29
    _dev(h, "inmost", (x, F2, z), WEST, (36, F2, z), "landing_d2", "d2", fp=[26, -31, 26, 33, -22, 33], hub=[30, -27, 30])


def towers(h):
    """The second flights of both stair towers (deck 2 -> deck 3), stacked under the first; doorways join each tower's two
    landings on deck 2 and run to the spokes / the ring."""
    h.col_tower_2 = h.switchback("stair_d2d3_col", 13, 37, F2, 6, 5, along="z", sign=1, deck_from="d2", deck_to="d3")
    h.carve_spans(None, box(16, 35, 16, 36, F2, F2 + 2), deck="d2", rib=0)            # the two landings joined
    h.carve_spans("tower_w_d2", box(13, 31, 19, 34, F2, F2 + 3), deck="d2", rib=0, kind="corridor")
    h.far_tower_2 = h.switchback("stair_d2d3_far", 58, 51, F2, 6, 5, along="z", sign=1, deck_from="d2", deck_to="d3")
    h.carve_spans(None, box(61, 49, 61, 50, F2, F2 + 2), deck="d2", rib=0)
    h.carve_spans("tower_se_d2", box(56, 44, 64, 48, F2, F2 + 3), deck="d2", rib=0, kind="corridor")
    # the tower's corridor to the ring (south-east)
    h.carve_spans(None, box(50, 44, 56, 47, F2, F2 + 3), deck="d2", rib=0, kind="corridor")


def sanguine(h, c):
    """The Sanguine Hall (east): Harvest Frames over the belt (x 74) facing west, the Keepers' lane behind them, Haem
    Orreries in a row under a catwalk (feet -20) along the west wall; the Mill Gallery and the Lower Ward behind the
    lane; the aliens' Mending Hall to the north."""
    nslot = max(c["cap_frame"], (c["cap_orrery"] * 4 + 2) // 3)
    x0, x1, z0, z1 = 62, 77, 8, 11 + 3 * nslot + 3
    h.carve_spans("sanguine", vault(x0, z0, x1, z1, F2, 9, 10, axis="z"), deck="d2", rib=3, flesh=90)
    h.carve_spans(None, box(57, 28, 62, 31, F2, F2 + 4), deck="d2", rib=0)                 # spoke -> hall
    # the belt along x 74 flowing south into the gullet at (74, 46); frames at x 75 facing west; the lane x 76..77
    h.belts2 = getattr(h, "belts2", [])
    line = []
    for z in range(10, z1 - 1):
        h.g.set(74, F2, z, BELT, SOUTH)
        line.append([74, F2, z, SOUTH])
    gz = z1 - 1
    h.g.set(74, F2, gz, GULLET)
    h.tiles[(74, F2, gz)] = {"type": "chest", "inv": [None] * 9, "owner": None, "plot": "hive"}
    h.belts2.append({"id": "belt_d2", "deck": "d2", "cells": line, "gullet": [74, F2, gz]})
    h.gullets = getattr(h, "gullets", [])
    h.gullets.append({"id": "gullet_d2", "deck": "d2", "a": [74, F2, gz], "s": [73, F2, gz], "dock": [74, F2, gz + 1]})
    fz = list(range(11, z1 - 2, 3))[:c["cap_frame"]]
    nf = c["frame"]
    for i, z in enumerate(fz):
        if i < nf:
            _dev(h, "frame", (75, F2, z), WEST, (76, F2, z), "sanguine", "d2", fp=[75, F2 + 1, z, 75, F2 + 3, z])
        for zz in (z + 1, z + 2):
            if zz <= z1 - 2:
                for y in range(F2, F2 + 3):
                    h.g.set(75, y, zz, CONDUIT, PIPE_Y)
    # the orrery catwalk: slab at -21 over x 62..66, z 8..47, a rail along x 66; runs up at both ends (x 67..69)
    for x in range(62, 67):
        for z in range(z0, z1 + 1):
            h.g.set(x, -21, z, DECK)
    for z in range(z0 + 2, z1 - 1):
        h.rail(66, -20, z, high=2)
    for x in range(67, 71):
        for z in (z0, z0 + 1, z1 - 1, z1):
            h.g.set(x, -21, z, DECK)
    for x in range(71, 72):
        for z in (z0, z0 + 1, z1 - 1, z1):
            h.rail(x, -20, z, high=2)
    h.run([[(x, z0 + 2 + i) for x in range(67, 70)] for i in range(5)], -20, NORTH, carve=False)
    h.run([[(x, z1 - 2 - i) for x in range(67, 70)] for i in range(5)], -20, SOUTH, carve=False)
    for i in range(5):
        h.rail(70, -20 - i, z0 + 2 + i, high=1)
        h.rail(70, -20 - i, z1 - 2 - i, high=1)
    # under the catwalk slab the west side opens only beside the step 2 above the floor: rail it
    h.rail(66, -23, z0 + 5, high=1)
    h.rail(66, -23, z1 - 5, high=1)
    oz = list(range(12, z1 - 2, 4))[:c["cap_orrery"]]
    for i, z in enumerate(oz):
        if i < c["orrery"]:
            socket(h, 63, F2, z, EAST)
            _dev(h, "orrery", (64, F2, z), EAST, (65, F2, z), "sanguine", "d2", fp=[62, F2 + 1, z - 1, 65, F2 + 3, z + 1])
    if h.size == "small":
        # spinnerets against the north end wall, bellows beds along the south end (no annexes behind the lane)
        for i, x in enumerate((64, 67)[: c["cap_spinneret"]]):
            if i < c["spinneret"]:
                _dev(h, "spinneret", (x, F2, z0 + 3), SOUTH, (x, F2, z0 + 4), "sanguine", "d2", fp=[x - 1, F2 + 1, z0 + 3, x + 1, F2 + 3, z0 + 3])
        for i, x in enumerate((63, 65, 67, 69)[: c["cap_bellows"]]):
            if i < c["bellows"]:
                foot_pipe(h, x, F2, z1, PIPE_Z)
                _dev(h, "bellows", (x, F2, z1 - 1), SOUTH, (x + 1, F2, z1 - 1), "sanguine", "d2", fp=[x, F2, z1 - 1, x, F2 + 2, z1])
    else:
        # the Mill Gallery behind the lane (x 79..86, z 12..25): spinnerets in two facing rows (x 80 facing E? -> along z)
        h.carve_spans("mill_gallery", vault(79, 12, 86, 25, F2, 5, 6, axis="z"), deck="d2", rib=2, flesh=60)
        h.carve_spans(None, box(77, 17, 79, 19, F2, F2 + 3), deck="d2", rib=0)
        for i, z in enumerate((13, 16, 19, 22, 14, 17)):
            side = i < 4
            x = 80 if side else 85
            f = EAST if side else WEST
            if i < c["spinneret"]:
                _dev(h, "spinneret", (x, F2, z), f, (x + (1 if side else -1), F2, z), "mill_gallery", "d2",
                     fp=[x, F2 + 1, z - 1, x, F2 + 3, z + 1])
        # the Lower Ward behind the lane (x 79..86, z 28..44): bellows beds head to head (heads at x 82 / 83)
        h.carve_spans("lower_ward", vault(79, 28, 86, 44, F2, 5, 6, axis="z"), deck="d2", rib=2, flesh=60)
        h.carve_spans(None, box(77, 33, 79, 35, F2, F2 + 3), deck="d2", rib=0)
        beds = [(81, z, WEST) for z in range(29, 44, 2)] + [(84, z, EAST) for z in range(29, 44, 2)]
        for i, (x, z, f) in enumerate(beds):
            if i < c["bellows"]:
                dx = B.DIRS[f][0]
                foot_pipe(h, x + dx, F2, z, PIPE_X)
                _dev(h, "bellows", (x, F2, z), f, (x, F2, z + 1), "lower_ward", "d2", fp=[min(x, x + dx), F2, z, max(x, x + dx), F2 + 2, z])
    # the Mending Hall (aliens' rest niches drinking ichor) north of the hall
    h.carve_spans("mending_hall", box(64, -4, 77, 5, F2, F2 + 4), deck="d2", rib=3, flesh=200)
    h.carve_spans(None, box(68, 5, 71, 8, F2, F2 + 3), deck="d2", rib=0)
    for i in range(10):
        x = 65 + (i % 5) * 3
        z = -3 if i < 5 else 4
        _dev(h, "rest", (x, F2, z), SOUTH if z < 0 else NORTH, (x, F2, z + (1 if z < 0 else -1)), "mending_hall", "d2")
    pass


def recovery(h, c):
    """The Recovery Wing (south): Replenishment Orchards (rings of six couches round a tree), the Mending Row of arbours
    in alcoves along the south wall, Hush Cradles hanging along the north wall, a Throatway wing station."""
    no = max(1, c["cap_orchard"])
    x0, x1, z0, z1 = 6, 10 + 14 * no + (0 if no == 3 else 6), 62, (72 if h.size == "small" else 76)
    h.carve_spans("recovery", vault(x0, z0, x1, z1, F2, 7, 8, axis="x"), deck="d2", rib=4, flesh=70)
    h.carve_spans(None, box(28, 57, 31, 62, F2, F2 + 4), deck="d2", rib=0)
    for i, cx in enumerate((16, 30, 44)[: max(1, min(no, c["orchard"]))]):
        cc = (cx + 0.5, 67.5 if h.size == "small" else 69.5)
        socket(h, cx, F2, int(cc[1]))                          # the tree's trunk
        sc = []
        for k in range(6):
            a = math.radians(60 * k + 30)
            x = int(math.floor(cc[0] + 2.6 * math.cos(a)))
            z = int(math.floor(cc[1] + 2.6 * math.sin(a)))
            ddx, ddz = cc[0] - (x + 0.5), cc[1] - (z + 0.5)
            f = (EAST if ddx > 0 else WEST) if abs(ddx) > abs(ddz) else (SOUTH if ddz > 0 else NORTH)
            sc.append([x, F2, z, f])
        for s in sc[1:]:
            socket(h, s[0], F2, s[2], s[3])
        a0 = sc[0]
        _dev(h, "orchard", a0[:3], a0[3], (cx + 4, F2, int(cc[1])), "recovery", "d2", sc=sc,
             fp=[cx - 3, F2, int(cc[1]) - 3, cx + 3, F2 + 4, int(cc[1]) + 3])
    # the Mending Row: arbour alcoves (4 wide, 3 deep) cut into the south wall
    for i, ax_ in enumerate([a_ for a_ in (10, 22, 36, 48) if a_ + 2 < x1][: c["cap_arbour"]]):
        if h.size == "small":
            if i < c["arbour"]:
                foot_pipe(h, ax_, F2, 71, PIPE_Z)
                _dev(h, "arbour", (ax_, F2, 72), NORTH, (ax_ + 1, F2, 71), "recovery", "d2",
                     sc=[[ax_, F2, 72, NORTH], [ax_ + 1, F2, 71, WEST]], fp=[ax_ - 1, F2, 70, ax_ + 1, F2 + 3, 72])
            continue
        h.carve_spans(None, box(ax_ - 1, 77, ax_ + 2, 79, F2, F2 + 3), deck="d2", rib=0, flesh=200)
        if i < c["arbour"]:
            foot_pipe(h, ax_, F2, 78, PIPE_Z)
            _dev(h, "arbour", (ax_, F2, 79), NORTH, (ax_ + 1, F2, 77), "recovery", "d2", sc=[[ax_, F2, 79, NORTH], [ax_ + 1, F2, 78, WEST]],
                 fp=[ax_ - 1, F2, 77, ax_ + 1, F2 + 3, 79])
    # Hush Cradles hanging along the north wall from bone stalks (anchor five over the floor)
    for i, x in enumerate([x_ for x_ in (9, 13, 40, 44, 48) if x_ < x1 - 1][: c["cradle"]]):
        for y in (F2 + 6,):
            h.g.set(x, y, 63, BONE)
        _dev(h, "cradle", (x, F2 + 5, 63), SOUTH, (x, F2, 63), "recovery", "d2")
        for y in range(F2, F2 + 5):
            h.reserve((x, y, 63))
    # the wing station: a dock in the north wall east of the spoke
    pass


def warm(h, c):
    """The Warm Gallery (west): a grove of Fever Thorns on an ember-veined resin floor; the Root Hall at its far end with
    the Root Bloom's trough-beds and the growth alcoves branching from it."""
    h.carve_spans("warm_gallery", vault(-16, 21, -2, 38, F2, 7, 8, axis="x"), deck="d2", rib=3, flesh=110)
    h.carve_spans(None, box(-2, 28, 2, 31, F2, F2 + 4), deck="d2", rib=0)
    for x in range(-15, -2):
        for z in range(22, 38):
            if (x + z) % 5 == 0:
                h.g.set(x, F2 - 1, z, RESIN)
                if not h.g.defined(x, F2 - 2, z):
                    h.g.set(x, F2 - 2, z, DECK)
    trees = [(-12, 24), (-6, 24), (-12, 35), (-6, 35), (-9, 29), (-15, 29)][: c["cap_thorn"]]
    for i, (x, z) in enumerate(trees[: c["thorn"]]):
        trunk_z = z - 1 if z < 30 else z + 1
        if z == 29:
            trunk_z = z - 1
        socket(h, x, F2, trunk_z)
        _dev(h, "thorn", (x, F2, z), SOUTH if trunk_z < z else NORTH, (x + 1, F2, z), "warm_gallery", "d2",
             fp=[x - 2, F2 + 3, min(z, trunk_z) - 1, x + 2, F2 + 6, max(z, trunk_z) + 1])
    # the Root Hall: a dome west of the gallery (large), a smaller one (medium), the beds at the gallery's far end (small)
    if h.size == "small":
        for i, (x, z, f) in enumerate(((-14, 24, EAST), (-14, 35, EAST))):
            if i < c["bloom"]:
                foot_pipe(h, x - 1, F2, z, PIPE_X)
                _dev(h, "bloom", (x, F2, z), f, (x + 1, F2, z), "warm_gallery", "d2", fp=[x - 1, F2, z, x, F2 + 3, z])
        rc = None
    else:
        rc, rr = ((-24.5, 29.5), 7.0) if h.size == "large" else ((-21.0, 29.5), 5.5)
        h.carve_spans("root_hall", dome(rc[0], rc[1], rr, F2, 6, 2), deck="d2", rib=4, flesh=160, centre=rc)
        h.carve_spans(None, box(-18, 27, -16, 32, F2, F2 + 3), deck="d2", rib=0)
        bx = int(rc[0]) - 3
        for i, (x, z, f) in enumerate(((bx, 26, EAST), (bx, 33, EAST), (bx + 3, 25, NORTH), (bx + 3, 34, SOUTH))[: c["cap_bloom"]]):
            if i < c["bloom"]:
                if f == EAST:
                    foot_pipe(h, x - 1, F2, z, PIPE_X)
                    _dev(h, "bloom", (x, F2, z), f, (x + 1, F2, z), "root_hall", "d2", fp=[x - 1, F2, z, x, F2 + 3, z])
                else:
                    dz = -B.DIRS[f][1]
                    foot_pipe(h, x, F2, z + dz, PIPE_Z)
                    _dev(h, "bloom", (x, F2, z), f, (x + 1, F2, z), "root_hall", "d2", fp=[x, F2, min(z, z + dz), x, F2 + 3, max(z, z + dz)])
    h.growth = getattr(h, "growth", [])
    if rc is not None:
        gx = int(rc[0])
        for gz in (int(rc[1] - rr) - 2, int(rc[1] + rr) + 2):
            h.carve_spans(None, box(gx - 1, min(gz, int(rc[1])), gx + 1, max(gz, int(rc[1])), F2, F2 + 3), deck="d2", rib=0)
            h.growth.append({"id": "grow_d2_%d" % len(h.growth), "deck": "d2", "a": [gx, F2, gz], "room": "root_hall"})


def crown(h, c):
    """The Choir Crown (north): a dome - the organ's bone facade with its pipes along the north wall, the Cantor's dais
    under a ring of pillars, the Cognition Vault (the Reckoning Lattice) off its west end, Murmur alcoves off its east."""
    small = h.size == "small"
    cc = (30.0, -5.0) if small else (30.0, -8.5)
    cb = (21, -12, 38, -2) if small else (18, -16, 41, -5)
    h.crown_box = cb
    h.carve_spans("choir_crown", union(dome(cc[0], cc[1], 8.0 if small else 11.0, F2, 7, 3), box(cb[0], cb[1], cb[2], cb[3], F2, F2 + 6)),
                  deck="d2", rib=5, flesh=90, centre=cc)
    h.carve_spans(None, box(28, -4, 31, 3, F2, F2 + 4), deck="d2", rib=0)
    ox = [x for x in range(21, 40, 3) if cb[0] <= x <= cb[2]][: T.cap("organ", h.size)]
    za, zp = cb[1] - 1, cb[1] - 2                  # the alcoves in the north wall, the pipes behind them
    for i, x in enumerate(ox):
        h.carve_spans(None, box(x, za, x, za, F2, F2 + 2), deck="d2", rib=0, wall=BONE)
        for y in range(F2, -16):
            h.g.set(x, y, zp, CONDUIT, PIPE_Y)
            for (qx, qz) in ((x - 1, zp), (x + 1, zp), (x, zp - 1)):
                if not h.g.defined(qx, y, qz):
                    h.g.set(qx, y, qz, BONE)
        if not h.g.defined(x, -16, zp):
            h.g.set(x, -16, zp, BONE)
        for y in range(F2 + 3, -15):
            if not h.g.defined(x, y, za):
                h.g.set(x, y, za, BONE)
        if not h.g.defined(x, F2 - 1, zp):
            h.g.set(x, F2 - 1, zp, BONE)
        if i < c["organ"]:
            _dev(h, "organ", (x, F2, za), SOUTH, (x, F2, za + 1), "choir_crown", "d2")
    nz_ = -5 if small else -8
    _dev(h, "nexus", (30, F2, nz_), NORTH, (30, F2, nz_ + 1), "choir_crown", "d2")
    for (x, z) in ((27, nz_ - 3), (33, nz_ - 3), (27, nz_ + 3), (33, nz_ + 3)):
        for y in range(F2, -16):
            h.g.set(x, y, z, BONE)
    if not c["lattice"]:
        vc = None
    # the Cognition Vault (west): a round room 11 across, six thrones facing in
    vc = (11.0, -9.0)
    if not c["lattice"]:
        return murmurs(h, c)
    h.carve_spans("cognition_vault", dome(vc[0], vc[1], 5.5, F2, 5, 2), deck="d2", rib=3, flesh=60, centre=vc)
    h.carve_spans(None, box(15, -10, h.crown_box[0], -8, F2, F2 + 3), deck="d2", rib=0)
    sc = []
    for k in range(6):
        a = math.radians(60 * k)
        x = int(math.floor(vc[0] + 3.1 * math.cos(a)))
        z = int(math.floor(vc[1] + 3.1 * math.sin(a)))
        ddx, ddz = vc[0] - (x + 0.5), vc[1] - (z + 0.5)
        f = (EAST if ddx > 0 else WEST) if abs(ddx) > abs(ddz) else (SOUTH if ddz > 0 else NORTH)
        sc.append([x, F2, z, f])
    socket(h, 10, F2, -10)
    for s in sc[1:]:
        socket(h, s[0], F2, s[2], s[3])
    _dev(h, "lattice", sc[3][:3], sc[3][3], (6, F2, -9), "cognition_vault", "d2", sc=sc, fp=[8, F2 + 2, -12, 13, F2 + 4, -7])
    murmurs(h, c)


def murmurs(h, c):
    # Murmur alcoves off the Crown's east end
    cb = h.crown_box
    mx = cb[2] + 1
    for i, z in enumerate([cb[1] + 4, cb[1] + 9, cb[1]][: c["murmur"]]):
        h.carve_spans(None, box(mx, z, mx + 2, z + 1, F2, F2 + 2), deck="d2", rib=0)
        _dev(h, "murmur", (mx + 2, F2, z), WEST, (mx, F2, z), "choir_crown", "d2", fp=[mx + 1, F2, z, mx + 2, F2 + 2, z + 1])


def vigils(h):
    """Vigil pairs along the spokes and the ring's junctions (deck 2)."""
    pairs = [(27, 12, EAST), (32, 12, WEST), (27, 48, EAST), (32, 48, WEST), (12, 27, SOUTH), (12, 32, NORTH),
             (48, 27, SOUTH), (48, 32, NORTH)]
    n = {"small": 4, "medium": 6, "large": 8}[h.size]
    for (x, z, f) in pairs[:n]:
        dx, dz = B.DIRS[f]
        h.carve_spans(None, box(min(x, x - dx), min(z, z - dz), max(x, x - dx), max(z, z - dz), F2, F2 + 2), deck="d2", rib=0)
        _dev(h, "vigil", (x - dx, F2, z - dz), f, (x, F2, z), "throat_d2", "d2", fp=[x - dx, F2, z - dz, x - dx, F2 + 2, z - dz])
