"""Deck 2 (feet -25): The Sanguine Works - blood, recovery, the Cantor, the heart (layout.md 5).

The cross plan: four spokes from the column to the Long Throat ring, the sector halls beyond it - the Sanguine Hall (east)
with the Mill Gallery, the Lower Ward and the aliens' Mending Hall, the Recovery Wing (south), the Warm Gallery and the
Root Hall (west), the Choir Crown with the Cognition Vault and the Murmur alcoves (north) - and the Inmost Heart's console
on the landing.
"""
import math

from . import common as C
from .build import (B, DECK, CONDUIT, BONE, RESIN, BELT, GULLET, NORTH, EAST, SOUTH, WEST, PIPE_X, PIPE_Y, PIPE_Z,
                    face_to)
from .grid import box, dome, vault, union

F2 = -25


def build(h):
    C.throat_ring(h, 2, F2)
    C.spokes(h, 2, F2)
    heart(h)
    towers(h)
    sanguine(h)
    recovery(h)
    warm(h)
    crown(h)


def heart(h):
    """The Inmost Heart hangs in the core between decks 2 and 3; its console stands on the deck-2 landing (east), facing
    the core."""
    d = h.dev("inmost", (35, F2, 29), WEST, (36, F2, 29), "landing_d2", 2, fp=[26, -31, 26, 33, -22, 33], hub=[30, -27, 30],
              built=h.n("inmost") > 0)
    h.consoles.append({"cell": [35, F2, 29], "dev": d["id"], "stand": [36, F2, 29]})
    h.inmost = d


def towers(h):
    """The second flights of both stair towers (deck 2 -> deck 3), stacked under the first; doorways join each tower's two
    landings on deck 2, corridors run to the west spoke and to the ring."""
    h.tower_w2 = h.switchback("stair_d2d3_w", 13, 37, F2, 6, 5, along="z", sign=1, deck_from=2, deck_to=3)
    h.carve_spans("tower_w_join_d2", box(16, 35, 16, 36, F2, F2 + 2), deck=2, rib=0, kind="corridor")
    h.carve_spans("tower_w_d2", box(13, 31, 19, 34, F2, F2 + 3), deck=2, rib=0, kind="corridor")
    h.tower_se2 = h.switchback("stair_d2d3_se", 58, 51, F2, 6, 5, along="z", sign=1, deck_from=2, deck_to=3)
    h.carve_spans("tower_se_join_d2", box(61, 49, 61, 50, F2, F2 + 2), deck=2, rib=0, kind="corridor")
    h.carve_spans("tower_se_d2", box(56, 44, 64, 48, F2, F2 + 3), deck=2, rib=0, kind="corridor")
    h.carve_spans("tower_se_link_d2", box(50, 44, 56, 47, F2, F2 + 3), deck=2, rib=0, kind="corridor")


def sanguine(h):
    """The Sanguine Hall (east): Harvest Frames over the belt (x 74) facing west, the Keepers' lane behind them, Haem
    Orreries in a row under a catwalk (feet -20) along the west wall; the Mill Gallery and the Lower Ward behind the lane;
    the aliens' Mending Hall to the north (small hives: spinnerets and bellows in the hall itself)."""
    cap_frame, cap_orrery = h.capn("frame"), h.capn("orrery")
    nslot = max(cap_frame, (cap_orrery * 4 + 2) // 3)
    x0, x1, z0, z1 = 62, 77, 8, 11 + 3 * nslot + 3
    h.carve_spans("sanguine", vault(x0, z0, x1, z1, F2, 9, 10, axis="z"), deck=2, rib=3, flesh=90)
    h.carve_spans("sanguine_link", box(57, 28, 62, 31, F2, F2 + 4), deck=2, rib=0, kind="corridor")
    # the belt along x 74 flowing south into the deck's gullet
    line = []
    for z in range(10, z1 - 1):
        h.set(74, F2, z, BELT, SOUTH)
        line.append([74, F2, z, SOUTH])
    gz = z1 - 1
    h.set(74, F2, gz, GULLET)
    h.tiles[(74, F2, gz)] = {"type": "chest", "inv": [None] * B.CONTAINER[GULLET], "owner": None, "plot": "hive"}
    h.belt_lines.append({"id": "belt_d2", "deck": 2, "cells": line, "gullet": [74, F2, gz]})
    h.gullets.append({"id": "gullet_d2", "deck": 2, "a": [74, F2, gz], "s": [73, F2, gz], "dock": [74, F2, gz + 1]})
    h.reserve((73, F2, gz), (74, F2, gz + 1))
    # the frames: alcoves between glowing feed pipes, every slot of the hall's cap (an unbuilt one an empty bay)
    fz = list(range(11, z1 - 2, 3))[:cap_frame]
    nf = h.n("frame")
    for i, z in enumerate(fz):
        h.dev("frame", (75, F2, z), WEST, (76, F2, z), "sanguine", 2, fp=[75, F2 + 1, z, 75, F2 + 3, z], built=i < nf)
        for zz in (z + 1, z + 2):
            if zz <= z1 - 2:
                for y in range(F2, F2 + 3):
                    h.set(75, y, zz, CONDUIT, PIPE_Y)
    # the orrery catwalk: a slab at -21 over x 62..66 for the hall's length, a 2-high rail along x 66, bridges over the
    # ends (x 67..70), a run up at each end (x 67..69) railed on its open side
    for x in range(62, 67):
        for z in range(z0, z1 + 1):
            h.set(x, -21, z, DECK)
    for z in range(z0 + 2, z1 - 1):
        h.rail(66, -20, z, high=2)
    for x in range(67, 71):
        for z in (z0, z0 + 1, z1 - 1, z1):
            h.set(x, -21, z, DECK)
    for z in (z0, z0 + 1, z1 - 1, z1):
        h.rail(71, -20, z, high=2)
    h.run([[(x, z0 + 2 + i) for x in range(67, 70)] for i in range(5)], -20, NORTH, carve=False)
    h.run([[(x, z1 - 2 - i) for x in range(67, 70)] for i in range(5)], -20, SOUTH, carve=False)
    for i in range(5):
        h.rail(70, -20 - i, z0 + 2 + i, high=1)
        h.rail(70, -20 - i, z1 - 2 - i, high=1)
    h.rail(66, -23, z0 + 5, high=1)               # under the slab's edge the only 2-high opening, beside the step 2 up
    h.rail(66, -23, z1 - 5, high=1)
    h.rooms["sanguine_catwalk"] = {"deck": 2, "kind": "mezzanine", "box": [62, -20, z0, 70, -18, z1]}
    # the orreries under the catwalk (their rings turn under the walkers' feet); the couch's back a socket
    small = h.size == "small"
    oz = list(range(14 if small else 12, z1 - 2, 4))[:cap_orrery]
    for i, z in enumerate(oz):
        h.dev("orrery", (64, F2, z), EAST, (65, F2, z), "sanguine", 2, fp=[62, F2 + 1, z - 1, 65, F2 + 3, z + 1],
              parts=[(63, F2, z, "hollow_socket", EAST)], built=i < h.n("orrery"))
    if small:
        # no annexes behind the lane: spinnerets against the north end wall, bellows beds along the south end
        for i, x in enumerate((64, 67)[:h.capn("spinneret")]):
            h.dev("spinneret", (x, F2, z0), SOUTH, (x, F2, z0 + 1), "sanguine", 2, fp=[x - 1, F2 + 1, z0, x + 1, F2 + 3, z0],
                  built=i < h.n("spinneret"))
        for i, x in enumerate((63, 65, 67, 69)[:h.capn("bellows")]):
            h.dev("bellows", (x, F2, z1 - 1), SOUTH, (x + 1, F2, z1 - 1), "sanguine", 2, fp=[x, F2, z1 - 1, x, F2 + 2, z1],
                  parts=[h.foot(x, F2, z1, PIPE_Z)], built=i < h.n("bellows"))
    else:
        # the Mill Gallery behind the lane: spinnerets in two facing rows
        h.carve_spans("mill_gallery", vault(79, 12, 86, 25, F2, 5, 6, axis="z"), deck=2, rib=2, flesh=60)
        h.carve_spans("mill_gallery_door", box(77, 17, 79, 19, F2, F2 + 3), deck=2, rib=0, kind="corridor")
        spots = ((80, 13), (80, 16), (80, 19), (80, 22), (85, 14), (85, 17))
        for i, (x, z) in enumerate(spots[:h.capn("spinneret")]):
            side = x == 80
            h.dev("spinneret", (x, F2, z), EAST if side else WEST, (x + (1 if side else -1), F2, z), "mill_gallery", 2,
                  fp=[x, F2 + 1, z - 1, x, F2 + 3, z + 1], built=i < h.n("spinneret"))
        # the Lower Ward behind the lane: bellows beds head to head across the aisle (heads x 81 / 84), feet over bars
        h.carve_spans("lower_ward", vault(79, 28, 86, 44, F2, 5, 6, axis="z"), deck=2, rib=2, flesh=60)
        h.carve_spans("lower_ward_door", box(77, 33, 79, 35, F2, F2 + 3), deck=2, rib=0, kind="corridor")
        beds = [(81, z, WEST) for z in range(29, 44, 2)] + [(84, z, EAST) for z in range(29, 44, 2)]
        for i, (x, z, f) in enumerate(beds[:h.capn("bellows")]):
            dx = B.DIRS[f][0]
            h.dev("bellows", (x, F2, z), f, (x, F2, z + 1), "lower_ward", 2, fp=[min(x, x + dx), F2, z, max(x, x + dx), F2 + 2, z],
                  parts=[h.foot(x + dx, F2, z, PIPE_X)], built=i < h.n("bellows"))
    # the Mending Hall north of the hall: the aliens' rest niches (deck 2's quarters)
    h.carve_spans("mending_hall", box(64, -4, 77, 5, F2, F2 + 4), deck=2, rib=3, flesh=200, kind="quarters")
    h.carve_spans("mending_door", box(68, 5, 71, 8, F2, F2 + 3), deck=2, rib=0, kind="corridor")
    for i in range(10):
        x = 65 + (i % 5) * 3
        z = -3 if i < 5 else 4
        h.dev("rest", (x, F2, z), SOUTH if z < 0 else NORTH, (x, F2, z + (1 if z < 0 else -1)), "mending_hall", 2)


def recovery(h):
    """The Recovery Wing (south): Replenishment Orchards (rings of six couches round a tree), the Mending Row of arbours in
    alcoves along the south wall, Hush Cradles hanging along the north wall."""
    small = h.size == "small"
    no = max(1, h.capn("orchard"))
    x0, x1, z0, z1 = 6, 10 + 14 * no + (0 if no == 3 else 6), 62, (72 if small else 76)
    h.carve_spans("recovery", vault(x0, z0, x1, z1, F2, 7, 8, axis="x"), deck=2, rib=4, flesh=70)
    h.carve_spans("recovery_link", box(28, 57, 31, 62, F2, F2 + 4), deck=2, rib=0, kind="corridor")
    tz = 67 if small else 69
    for i, cx in enumerate((16, 30, 44)[:h.capn("orchard")]):
        cc = (cx + 0.5, tz + 0.5)
        sc = []
        for k in range(6):
            a = math.radians(60 * k + 30)
            x = int(math.floor(cc[0] + 2.6 * math.cos(a)))
            z = int(math.floor(cc[1] + 2.6 * math.sin(a)))
            ddx, ddz = cc[0] - (x + 0.5), cc[1] - (z + 0.5)
            f = (EAST if ddx > 0 else WEST) if abs(ddx) > abs(ddz) else (SOUTH if ddz > 0 else NORTH)
            sc.append([x, F2, z, f])
        parts = [(cx, F2, tz, "hollow_socket", 0)] + [(s[0], F2, s[2], "hollow_socket", s[3]) for s in sc[1:]]
        h.dev("orchard", sc[0][:3], sc[0][3], (cx + 4, F2, tz), "recovery", 2, sc=sc, fp=[cx - 3, F2, tz - 3, cx + 3, F2 + 4, tz + 3],
              parts=parts, built=i < h.n("orchard"))
    # the Mending Row: arbour alcoves cut into the south wall (inside the wing in a small hive)
    for i, ax in enumerate([a for a in (10, 22, 36, 48) if a + 2 < x1][:h.capn("arbour")]):
        built = i < h.n("arbour")
        if small:
            h.dev("arbour", (ax, F2, 72), NORTH, (ax + 1, F2, 71), "recovery", 2, sc=[[ax, F2, 72, NORTH], [ax + 1, F2, 71, WEST]],
                  fp=[ax - 1, F2, 70, ax + 1, F2 + 3, 72], parts=[h.foot(ax, F2, 71, PIPE_Z)], built=built)
            continue
        h.carve_spans("arbour_alcove%d" % (i + 1), box(ax - 1, 77, ax + 2, 79, F2, F2 + 3), deck=2, rib=0, flesh=200,
                      kind="alcove")
        h.dev("arbour", (ax, F2, 79), NORTH, (ax + 1, F2, 77), "recovery", 2, sc=[[ax, F2, 79, NORTH], [ax + 1, F2, 78, WEST]],
              fp=[ax - 1, F2, 77, ax + 1, F2 + 3, 79], parts=[h.foot(ax, F2, 78, PIPE_Z)], built=built)
    # Hush Cradles hanging along the north wall from bone stalks (the anchor five over the floor)
    for i, x in enumerate([x_ for x_ in (9, 13, 40, 44, 48) if x_ < x1 - 1][:h.capn("cradle")]):
        h.dev("cradle", (x, F2 + 5, 63), SOUTH, (x, F2, 63), "recovery", 2, parts=[(x, F2 + 6, 63, "hollow_bone", 0)],
              built=i < h.n("cradle"))
        for y in range(F2, F2 + 5):
            h.reserve((x, y, 63))


def warm(h):
    """The Warm Gallery (west): a grove of Fever Thorns on an ember-veined resin floor; the Root Hall at its far end with
    the Root Bloom's trough-beds and two growth alcoves branching from it (a small hive: the beds at the gallery's end)."""
    h.carve_spans("warm_gallery", vault(-16, 21, -2, 38, F2, 7, 8, axis="x"), deck=2, rib=3, flesh=110)
    h.carve_spans("warm_link", box(-2, 28, 2, 31, F2, F2 + 4), deck=2, rib=0, kind="corridor")
    for x in range(-15, -2):
        for z in range(22, 38):
            if (x + z) % 5 == 0:
                h.set(x, F2 - 1, z, RESIN)
                h.set_undef(x, F2 - 2, z, DECK)
    trees = [(-12, 24), (-6, 24), (-12, 35), (-6, 35), (-9, 29), (-15, 29)][:h.capn("thorn")]
    for i, (x, z) in enumerate(trees):
        tz = z - 1 if z < 30 else z + 1
        h.dev("thorn", (x, F2, z), SOUTH if tz < z else NORTH, (x + 1, F2, z), "warm_gallery", 2,
              fp=[x - 2, F2 + 3, min(z, tz) - 1, x + 2, F2 + 6, max(z, tz) + 1], parts=[(x, F2, tz, "hollow_socket", 0)],
              built=i < h.n("thorn"))
    if h.size == "small":
        for i, (x, z, f) in enumerate(((-14, 24, EAST), (-14, 35, EAST))[:h.capn("bloom")]):
            h.dev("bloom", (x, F2, z), f, (x + 1, F2, z), "warm_gallery", 2, fp=[x - 1, F2, z, x, F2 + 3, z],
                  parts=[h.foot(x - 1, F2, z, PIPE_X)], built=i < h.n("bloom"))
        return
    rc, rr = ((-24.5, 29.5), 7.0) if h.size == "large" else ((-21.0, 29.5), 5.5)
    h.carve_spans("root_hall", dome(rc[0], rc[1], rr, F2, 6, 2), deck=2, rib=4, flesh=160, centre=rc)
    h.carve_spans("root_door", box(-18, 27, -16, 32, F2, F2 + 3), deck=2, rib=0, kind="corridor")
    bx = int(rc[0]) - 3
    beds = ((bx, 26, EAST), (bx, 33, EAST), (bx + 3, 25, NORTH), (bx + 3, 34, SOUTH))[:h.capn("bloom")]
    for i, (x, z, f) in enumerate(beds):
        built = i < h.n("bloom")
        if f == EAST:
            h.dev("bloom", (x, F2, z), f, (x + 1, F2, z), "root_hall", 2, fp=[x - 1, F2, z, x, F2 + 3, z],
                  parts=[h.foot(x - 1, F2, z, PIPE_X)], built=built)
        else:
            dz = -B.DIRS[f][1]
            h.dev("bloom", (x, F2, z), f, (x + 1, F2, z), "root_hall", 2, fp=[x, F2, min(z, z + dz), x, F2 + 3, max(z, z + dz)],
                  parts=[h.foot(x, F2, z + dz, PIPE_Z)], built=built)
    # two growth alcoves branching north and south from the dome (dedicated shells, layout.md 13.3)
    gx = int(rc[0])
    for tag, gz in (("n", int(rc[1] - rr) - 2), ("s", int(rc[1] + rr) + 2)):
        name = h.carve_spans("root_alcove_%s" % tag, box(gx - 1, min(gz, int(rc[1])), gx + 1, max(gz, int(rc[1])), F2, F2 + 3),
                             deck=2, rib=0, kind="alcove")
        sgn = -1 if gz < rc[1] else 1
        h.shell(2, name, (gx, F2, gz), face_to(0, -sgn), (gx, F2, gz - sgn),
                [[x, F2, z] for x in range(gx - 1, gx + 2) for z in (gz, gz - sgn)])


def crown(h):
    """The Choir Crown (north): a dome over the Cantor's dais, the organ's bone facade with its pipes along the north wall;
    the Cognition Vault (the Reckoning Lattice) off its west end, the Murmur alcoves off its east end."""
    small = h.size == "small"
    cc = (30.0, -5.0) if small else (30.0, -8.5)
    cb = (21, -12, 38, -2) if small else (18, -16, 41, -5)
    h.crown_box = cb
    h.carve_spans("choir_crown", union(dome(cc[0], cc[1], 8.0 if small else 11.0, F2, 7, 3), box(cb[0], cb[1], cb[2], cb[3], F2, F2 + 6)),
                  deck=2, rib=5, flesh=90, centre=cc)
    h.carve_spans("crown_link", box(28, -4, 31, 3, F2, F2 + 4), deck=2, rib=0, kind="corridor")
    ox = [x for x in range(21, 40, 3) if cb[0] <= x <= cb[2]][:h.capn("organ")]
    za, zp = cb[1] - 1, cb[1] - 2                 # the alcoves in the north wall, the pipes behind them
    for i, x in enumerate(ox):
        h.carve_spans("organ_alcove%d" % (i + 1), box(x, za, x, za, F2, F2 + 2), deck=2, rib=0, wall=BONE, kind="alcove")
        for y in range(F2, -16):
            h.set(x, y, zp, CONDUIT, PIPE_Y)
            for (qx, qz) in ((x - 1, zp), (x + 1, zp), (x, zp - 1)):
                h.set_undef(qx, y, qz, BONE)
        h.set_undef(x, -16, zp, BONE)
        for y in range(F2 + 3, -15):
            h.set_undef(x, y, za, BONE)
        h.set_undef(x, F2 - 1, zp, BONE)
        h.dev("organ", (x, F2, za), SOUTH, (x, F2, za + 1), "choir_crown", 2, built=i < h.n("organ"))
    nz = -5 if small else -8
    h.dev("nexus", (30, F2, nz), NORTH, (30, F2, nz + 1), "choir_crown", 2)
    for (x, z) in ((27, nz - 3), (33, nz - 3), (27, nz + 3), (33, nz + 3)):
        for y in range(F2, -16):
            h.set(x, y, z, BONE)
    # the Cognition Vault (west): a round room 11 across, six thrones facing in, the glyph sphere over a centre socket
    if h.capn("lattice"):
        vc = (11.0, -9.0)
        h.carve_spans("cognition_vault", dome(vc[0], vc[1], 5.5, F2, 5, 2), deck=2, rib=3, flesh=60, centre=vc)
        h.carve_spans("cognition_door", box(15, -10, cb[0], -8, F2, F2 + 3), deck=2, rib=0, kind="corridor")
        sc = []
        for k in range(6):
            a = math.radians(60 * k)
            x = int(math.floor(vc[0] + 3.1 * math.cos(a)))
            z = int(math.floor(vc[1] + 3.1 * math.sin(a)))
            ddx, ddz = vc[0] - (x + 0.5), vc[1] - (z + 0.5)
            f = (EAST if ddx > 0 else WEST) if abs(ddx) > abs(ddz) else (SOUTH if ddz > 0 else NORTH)
            sc.append([x, F2, z, f])
        parts = [(10, F2, -10, "hollow_socket", 0)] + [(s[0], F2, s[2], "hollow_socket", s[3]) for k, s in enumerate(sc) if k != 3]
        h.dev("lattice", sc[3][:3], sc[3][3], (6, F2, -9), "cognition_vault", 2, sc=sc, fp=[8, F2 + 2, -12, 13, F2 + 4, -7],
              parts=parts, built=h.n("lattice") > 0)
    # Murmur alcoves off the Crown's east end
    mx = cb[2] + 1
    for i, z in enumerate([cb[1] + 4, cb[1] + 9, cb[1]][:h.capn("murmur")]):
        h.carve_spans("murmur_alcove%d" % (i + 1), box(mx, z, mx + 2, z + 1, F2, F2 + 2), deck=2, rib=0, kind="alcove")
        h.dev("murmur", (mx + 2, F2, z), WEST, (mx, F2, z), "choir_crown", 2, fp=[mx + 1, F2, z, mx + 2, F2 + 2, z + 1],
              built=i < h.n("murmur"))

