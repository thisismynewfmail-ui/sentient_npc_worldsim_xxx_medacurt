"""Deck 3 (feet -36): The Engine Deck - power, motion, pressure, water, the gut, works, sleep.  Prototype builders."""
import math

from gen2 import (B, AIR, DECK, GRATE, GLASS, LAMP, CONDUIT, BARS, STAIRS, BONE, CARAPACE, FLESH, RESIN, BELT, GULLET, NORTH, EAST,
                  SOUTH, WEST, PIPE_X, PIPE_Y, PIPE_Z, AX, box, dome, vault, union, disc_cells, _dev, socket, foot_pipe)
from sentient.hollow import hive_gen as V1
import common as C
import table as T

F3 = -36


def counts(h):
    ks = ("galvanic", "stepmill", "galley", "yoke", "palate", "somnarium", "loom", "dynamo", "cocoon", "mindseye", "mirrorhands")
    c = {k: T.count(k, h.size, h.doctrine) for k in ks}
    c.update({"cap_" + k: T.cap(k, h.size) for k in ks})
    return c


def build(h):
    c = counts(h)
    C.throat_ring(h, "d3", F3)
    C.spokes(h, "d3", F3)
    pass
    gut(h, c)
    towers(h)
    coil(h, c)
    looms(h, c)
    galley_well(h, c)
    sleep_rock(h, c)
    mill(h, c)
    quarters3(h)
    pass


def gut(h, c):
    """The Palate's folds against the core's rail at the column's foot (the gut coils in the core's bottom); vines on the
    gel line in the south-east annex under the food chute."""
    for i, bearing in enumerate((90, 180, 0)[: c["palate"]]):
        a = math.radians(bearing)
        x = int(math.floor(AX[0] + (h.rcore + 0.6) * math.cos(a)))
        z = int(math.floor(AX[1] + (h.rcore + 0.6) * math.sin(a)))
        sx = int(math.floor(AX[0] + (h.rcore + 1.7) * math.cos(a)))
        sz = int(math.floor(AX[1] + (h.rcore + 1.7) * math.sin(a)))
        dx, dz = sx - x, sz - z
        f = (EAST if dx > 0 else WEST) if abs(dx) >= abs(dz) else (SOUTH if dz > 0 else NORTH)
        _dev(h, "palate", (x, F3, z), f, (sx, F3, sz), "landing_d3", "d3", fp=[x, F3, z, x, F3 + 2, z], gut=[30, F3, 30])
    h.carve_spans("gut_annex", box(37, 37, 46, 46, F3, F3 + 6), deck="d3", rib=3, flesh=260)
    h.carve_spans(None, box(33, 33, 38, 38, F3, F3 + 4), deck="d3", rib=0)
    for (x, z) in ((40, 40), (44, 44)):
        h.g.set(x, F3 + 7, z, FLESH)
        _dev(h, "vine", (x, F3 + 6, z), SOUTH, (x, F3, z), "gut_annex", "d3")
        for y in range(F3, F3 + 6):
            h.reserve((x, y, z))


def towers(h):
    """The towers' feet on deck 3, joined to the west spoke and to the ring."""
    h.carve_spans("tower_w_d3", box(17, 31, 19, 34, F3, F3 + 3), deck="d3", rib=0, kind="corridor")
    h.carve_spans("tower_se_d3", box(50, 44, 64, 48, F3, F3 + 3), deck="d3", rib=0, kind="corridor")


def coil(h, c):
    """The Coil Hall (east): Galvanic Strings along both long walls (eight seats each, the voltaic pile at the string's
    end), Lumen Dynamos down the middle (v1's wheel: an axle in the air, three walkers under it)."""
    long_ = c["cap_galvanic"] > 2 or c["cap_dynamo"] > 1
    small = h.size == "small"
    x0, x1, z0, z1 = (62, 85, 4, 43) if long_ else ((62, 77, 15, 36) if small else (62, 85, 15, 36))
    h.carve_spans("coil_hall", vault(x0, z0, x1, z1, F3, 9, 10, axis="z"), deck="d3", rib=3, flesh=40)
    h.carve_spans(None, box(57, 28, 62, 31, F3, F3 + 4), deck="d3", rib=0)
    zs0 = 6 if long_ else 17
    strings = [(x1 - 1, zs0, WEST), (63, zs0, EAST)] + ([(84, 25, WEST), (63, 25, EAST)] if long_ else [])
    for i, (x, zs, f) in enumerate(strings):
        if i >= c["galvanic"]:
            break
        sc = [[x, F3, zs + 2 * k, f] for k in range(8)]
        for s_ in sc[1:]:
            socket(h, s_[0], F3, s_[2], f)
        dx = B.DIRS[f][0]
        _dev(h, "galvanic", sc[0][:3], f, (x + 2 * dx, F3, zs + 8), "coil_hall", "d3", sc=sc,
             fp=[min(x, x + dx), F3, zs - 1, max(x, x + dx), F3 + 2, zs + 15], pile=[x, F3, zs + 17])
        socket(h, x, F3, zs + 17)
    for k, ax in enumerate(([(73, 13), (73, 33)] if long_ else [((x0 + x1) // 2, 26)])[: min(c["dynamo"], 2 if long_ else 1)]):
        axx, axz = ax
        walk3 = [[axx - 1, F3, axz], [axx, F3, axz], [axx + 1, F3, axz]]
        _dev(h, "dynamo", (axx, F3 + 3, axz), SOUTH, (axx, F3, axz - 4), "coil_hall", "d3", walk=walk3,
             fp=[axx - 3, F3, axz - 3, axx + 3, F3 + 6, axz + 3])


def looms(h, c):
    """The Loom Hall (north): Labor Looms against a wall of pipes (v1's recipe turned to face north), a belt for the
    parts to the deck's gullet; the Atelier of Hands behind dark glass at its east end; the Wrights' Studio at its west
    end (the Mind's-Eye Lathe, the crown racks)."""
    nl = c["cap_loom"]
    lxs = [13, 16, 19, 22, 25, 34, 37, 40, 43, 46][:nl]
    x0, x1, z0, z1 = 8, max(lxs) + 5, (-16 if h.size == "small" else -20), -5
    h.carve_spans("loom_hall", vault(x0, z0, x1, z1, F3, 8, 9, axis="x"), deck="d3", rib=3, flesh=50)
    h.carve_spans(None, box(28, -5, 31, 2, F3, F3 + 4), deck="d3", rib=0)
    for x in range(x0, x1 + 1):
        for y in range(F3, F3 + 7):
            h.g.set(x, y, z0, CONDUIT if x % 2 == 0 else BONE, PIPE_Y if x % 2 == 0 else 0)
    lx = lxs[: c["loom"]]
    for x in lx:
        h.g.set(x, F3, z0 + 1, CONDUIT, PIPE_X)
        _dev(h, "loom", (x, F3, z0 + 2), NORTH, (x, F3, z0 + 3), "loom_hall", "d3", fp=[x, F3 + 1, z0 + 1, x, F3 + 2, z0 + 1])
    # the parts belt along z -12 flowing west into the deck-3 gullet at (9, -36, -12)
    line = []
    for x in range(x1 - 7, 9, -1):
        h.g.set(x, F3, -12, BELT, WEST)
        line.append([x, F3, -12, WEST])
    h.g.set(9, F3, -12, GULLET)
    h.tiles[(9, F3, -12)] = {"type": "chest", "inv": [None] * 9, "owner": None, "plot": "hive"}
    h.belts2 = getattr(h, "belts2", [])
    h.belts2.append({"id": "belt_d3", "deck": "d3", "cells": line, "gullet": [9, F3, -12]})
    h.gullets.append({"id": "gullet_d3", "deck": "d3", "a": [9, F3, -12], "s": [9, F3, -11], "dock": [8, F3, -12]})
    # the Atelier of Hands (east end, behind a wall of dark glass)
    ax0 = x1 + 2
    h.carve_spans("atelier_hands", box(ax0, -16, ax0 + 4, -10, F3, F3 + 4), deck="d3", rib=2, flesh=80)
    h.carve_spans(None, box(ax0 - 1, -9, ax0, -7, F3, F3 + 3), deck="d3", rib=0)
    for z in range(-16, -10):
        for y in range(F3 + 1, F3 + 4):
            h.g.set(ax0 - 1, y, z, GLASS)
        h.g.set(ax0 - 1, F3, z, BONE)
    if c["mirrorhands"]:
      _dev(h, "mirrorhands", (ax0 + 1, F3, -13), WEST, (ax0 + 2, F3, -11), "atelier_hands", "d3",
         fp=[ax0, F3 + 1, -14, ax0, F3 + 2, -12])
    # the Wrights' Studio (west end): the Mind's-Eye Lathe facing its resin slab, the crown racks
    if not c["cap_mindseye"]:
        return
    h.carve_spans("wright_studio", box(0, -18, 6, -8, F3, F3 + 5), deck="d3", rib=2, flesh=40)
    h.carve_spans(None, box(6, -11, 8, -9, F3, F3 + 3), deck="d3", rib=0)
    for x in range(1, 4):
        for y in range(F3, F3 + 3):
            h.g.set(x, y, -18, RESIN)
    if c["mindseye"]:
      _dev(h, "mindseye", (2, F3, -15), NORTH, (3, F3, -14), "wright_studio", "d3", fp=[1, F3, -17, 3, F3 + 3, -16])
    for z in range(-17, -9, 2):
        socket(h, 6, F3, z)                     # the crown racks


def galley_well(h, c):
    """The Galley Hall (west, a hull turned inside out: two banks of oars into a central keel) and the Well Hall (the
    Twin Yokes over the aquifer, cisterns of translucent bladders along its walls)."""
    hulls = c["cap_galley"]
    z1 = 21 if hulls == 1 else 27
    small = h.size == "small"
    gx0 = -17 if small else -24
    kx0, kx1 = (-15, -6) if small else (-21, -10)
    bxs = (-14, -12, -10, -8) if small else (-20, -18, -16, -14)
    h.carve_spans("galley_hall", vault(gx0, 6, -3, z1, F3, 8, 9, axis="x"), deck="d3", rib=2, flesh=120)
    h.carve_spans(None, box(-3, 28, 2, 31, F3, F3 + 4), deck="d3", rib=0)
    h.carve_spans(None, box(-8, 21, -5, 33, F3, F3 + 4), deck="d3", rib=0)
    for hi in range(hulls):
        kz = 13 + 10 * hi
        for x in range(kx0, kx1 + 1):
            socket(h, x, F3, kz)                              # the keel (the crank's trench)
        sc = []
        for x in bxs:
            sc.append([x, F3, kz - 2, WEST])
            sc.append([x, F3, kz + 2, WEST])
        for s_ in sc[1:]:
            socket(h, s_[0], F3, s_[2], WEST)
        if hi < c["galley"]:
            _dev(h, "galley", sc[0][:3], WEST, (bxs[-1] + 2, F3, kz - 3), "galley_hall", "d3", sc=sc,
                 fp=[kx0 - 1, F3, kz - 2, kx1 + 1, F3 + 3, kz + 2], drum=[kx0 - 1, F3 + 2, kz])
    h.carve_spans("well_hall", vault(gx0, 34, -3, 34 + 6 * max(1, c["cap_yoke"]) + 3, F3, 8, 9, axis="x"), deck="d3", rib=2, flesh=40)
    px = -10 if small else -14
    h.carve_spans(None, box(-3, 40, 6, 43, F3, F3 + 4), deck="d3", rib=0)
    h.carve_spans(None, box(6, 37, 9, 43, F3, F3 + 4), deck="d3", rib=0)
    yz = (38, 44, 50)[: c["cap_yoke"]]
    for i, z in enumerate(yz):
        if i >= c["yoke"]:
            break
        for x in range(px - 5, px + 6):
            if x != px:
                socket(h, x, F3, z)                           # the trough under the beam's sweep
        _dev(h, "yoke", (px, F3, z), NORTH, (px, F3, z - 2), "well_hall", "d3", sc=[[px - 6, F3, z, EAST], [px + 6, F3, z, WEST]],
             fp=[px - 6, F3, z - 1, px + 6, F3 + 3, z + 1])


def sleep_rock(h, c):
    """The Night Ward (south-west of the south spoke: Somnarium rows of four under their canopies) and the Deep Rock
    (south-east: Lithic Cocoons on resin roots)."""
    nr = c["cap_somnarium"]
    nzr = 80 if nr > 4 else 74 if nr > 2 else 68
    nc = c["cap_cocoon"]
    nzc = 80 if nc > 4 else 70
    h.carve_spans("night_ward", vault(6, 62, 27, nzr, F3, 7, 8, axis="x"), deck="d3", rib=3, flesh=60)
    h.carve_spans("deep_rock", vault(33, 62, 54, nzc, F3, 7, 8, axis="x"), deck="d3", rib=3, flesh=30)
    h.carve_spans(None, box(26, 64, 34, 67, F3, F3 + 4), deck="d3", rib=0)
    h.carve_spans(None, box(28, 57, 31, 62, F3, F3 + 4), deck="d3", rib=0)
    rows = [r_ for r_ in [(9, 65), (18, 65), (9, 71), (18, 71), (9, 77), (18, 77)] if r_[1] + 2 <= nzr][:nr]
    for i, (x0, z) in enumerate(rows):
        if i >= c["somnarium"]:
            break
        sc = []
        for k in range(4):
            x = x0 + 2 * k
            foot_pipe(h, x, F3, z + 1, PIPE_Z)
            sc.append([x, F3, z, SOUTH])
        _dev(h, "somnarium", sc[0][:3], SOUTH, (x0 + 1, F3, z - 1), "night_ward", "d3", sc=sc, fp=[x0, F3, z, x0 + 6, F3 + 3, z + 1])
    cz = [c_ for c_ in [(37, 66), (42, 66), (47, 66), (52, 66), (37, 74), (42, 74), (47, 74)] if c_[1] + 2 <= nzc][:nc]
    for i, (x, z) in enumerate(cz):
        if i >= c["cocoon"]:
            break
        h.g.set(x, F3 - 1, z, RESIN)
        if not h.g.defined(x, F3 - 2, z):
            h.g.set(x, F3 - 2, z, DECK)
        _dev(h, "cocoon", (x, F3, z), NORTH, (x, F3, z - 1), "deep_rock", "d3", fp=[x, F3 + 1, z, x, F3 + 2, z])


def mill(h, c):
    """The Mill Hall in the north-east inner quadrant: the Endless Stair's drum (six stalls), its axle the line shaft
    rising into the column."""
    h.carve_spans("mill_hall", box(36, 12, 47, 24, F3, F3 + 6), deck="d3", rib=2, flesh=60)
    h.carve_spans(None, box(33, 21, 37, 25, F3, F3 + 4), deck="d3", rib=0)
    for x in range(39, 46):
        for z in (17, 18):
            socket(h, x, F3, z)                               # the drum (a second drum at z 21..22 in labour hives)
    for k in range(c["stepmill"]):
        dz = 4 * k
        if k:
            for x in range(39, 46):
                for z in (17 + dz, 18 + dz):
                    socket(h, x, F3, z)
        sc = [[x, F3, 16 + dz, SOUTH] for x in range(39, 45)]
        _dev(h, "stepmill", (45, F3, 17 + dz), WEST, (42, F3, 14 + (6 if k else 0)), "mill_hall", "d3", sc=sc,
             fp=[38, F3, 15 + dz, 46, F3 + 3, 19 + dz], shaft=[[38, F3 + 2, 18 + dz], [35, F3 + 2, 18 + dz]])


def quarters3(h):
    """The deck's quarters (Wrights, Drones): rest niches in the north-west inner quadrant."""
    h.carve_spans("quarters_d3", box(12, 12, 22, 21, F3, F3 + 4), deck="d3", rib=3, flesh=140)
    h.carve_spans(None, box(22, 15, 28, 18, F3, F3 + 3), deck="d3", rib=0)
    for i in range(8):
        x = 13 + 2 * (i % 4)
        z = 12 if i < 4 else 21
        _dev(h, "rest", (x, F3, z), SOUTH if z == 12 else NORTH, (x, F3, z + (1 if z == 12 else -1)), "quarters_d3", "d3")


def vigils(h):
    pairs = [(27, 12, EAST), (32, 12, WEST), (27, 48, EAST), (32, 48, WEST), (12, 27, SOUTH), (12, 32, NORTH),
             (48, 27, SOUTH), (48, 32, NORTH)]
    n = {"small": 4, "medium": 6, "large": 8}[h.size]
    for (x, z, f) in pairs[:n]:
        dx, dz = B.DIRS[f]
        h.carve_spans(None, box(min(x, x - dx), min(z, z - dz), max(x, x - dx), max(z, z - dz), F3, F3 + 2), deck="d3", rib=0)
        _dev(h, "vigil", (x - dx, F3, z - dz), f, (x, F3, z), "throat_d3", "d3", fp=[x - dx, F3, z - dz, x - dx, F3 + 2, z - dz])
