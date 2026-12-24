"""Deck 1 (feet -14): The Fold - receiving, grading, holding, the Masks' craft, flight (layout.md 4).

A dense warren under the compound (it must keep land cover): the Breath Hall (the column's landing), the Flight Works under
the pad, the Atelier of Faces under the quarters with the Vault Hall as a mezzanine, the Intake Hall with the Fold station
and the Lavage lane, the vestibule at the ramp's foot, the domed Intake Hub with the Carousel and the Tally's count-room,
the domed Paddock under a light-shaft, the Catacomb (two Shelf Ward galleries joined by the Bell-Well, tiers on catwalks),
the west wing (the racks and deep pens), the two stair towers' heads.

The surface's shafts, stairs and ramp hold most of this deck where it is; a layout variant (variants.py) turns what they
leave free: the west wing half round (the racks south of its corridor, the deep pens north), a small hive's one gallery
north of the Bell-Well, the Keepers' Hall beside the Paddock (spots.keepers_hall).
"""
import math

from .. import hive_gen as V1
from . import table as T
from .build import (B, AIR, DECK, GRATE, GLASS, CONDUIT, BONE, CARAPACE, FLESH, GULLET, VAULT, NORTH, EAST, SOUTH, WEST,
                    PIPE_X, AX)
from .grid import box, dome, vault, union, disc_cells

F1 = -14


def build(h):
    breath_hall(h)
    flight_works(h)
    atelier(h)
    intake(h)
    hub_and_paddock(h)
    catacomb(h)
    west_wing(h)
    stairs_down(h)
    balcony_rails(h)
    stands(h)


def balcony_rails(h):
    """After every deck-1 carve (the west wing's corridor opens under the Bell-Well's rim): wherever a balcony meets open
    air with no floor under it (the galleries' aisles, the dome's rim, the corridor's and the spoke's mouths) a rail on
    the air side - 1 high at tier 2, 2 high at tier 3 (rule D7)."""
    for cells, fy, lev in getattr(h, "_balconies", ()):
        for (x, z) in sorted(cells):
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, z + dz)
                if q in cells:
                    continue
                if h.g.get(q[0], fy, q[1]) == AIR and h.g.get(q[0], fy + 1, q[1]) == AIR and h.g.get(q[0], fy - 1, q[1]) == AIR:
                    h.rail(q[0], fy, q[1], high=2 if lev == 2 else 1)


# ---------------------------------------------------------------------------------------------------------- the column
def breath_hall(h):
    """Deck 1's landing is the Breath Hall: the Choir Lung hangs in the core, six thrones against the ring's outer wall;
    two vine bays off the ring; the spokes to the Flight Works, the Intake Hall, the Paddock and the Bell-Well."""
    cx, cz = AX
    h.carve_spans("spoke1_n", box(28, 17, 31, 23, F1, -9), deck=1, rib=0, kind="spoke")
    h.carve_spans("spoke1_e", box(36, 28, 41, 31, F1, -9), deck=1, rib=0, kind="spoke")
    h.carve_spans("spoke1_s", box(28, 36, 31, 43, F1, -9), deck=1, rib=0, kind="spoke")
    h.carve_spans("spoke1_w", box(9, 28, 23, 31, F1, -9), deck=1, rib=0, kind="spoke")
    # the Lung: six thrones at bearings 30 + 60k against the outer wall, facing the core; throne 0 is the anchor
    sc = []
    for k in range(6):
        a = math.radians(30 + 60 * k)
        r = h.rland - 0.6
        x = int(math.floor(cx + r * math.cos(a)))
        z = int(math.floor(cz + r * math.sin(a)))
        dx, dz = cx - (x + 0.5), cz - (z + 0.5)
        f = (EAST if dx > 0 else WEST) if abs(dx) > abs(dz) else (SOUTH if dz > 0 else NORTH)
        sc.append([x, F1, z, f])
    a0 = sc[0]
    stand = [a0[0] + B.DIRS[a0[3]][0], F1, a0[2] + B.DIRS[a0[3]][1]]
    d = h.dev("lung", a0[:3], a0[3], stand, "landing_d1", 1, sc=sc, hub=[30, -9, 30], fp=[25, -12, 25, 34, -5, 34],
              parts=[(s[0], F1, s[2], "hollow_socket", s[3]) for s in sc[1:]], built=h.n("lung") > 0)
    for s in sc:                                  # every throne is a console (CONTROLS): its stand the ring cell before it
        h.consoles.append({"cell": s[:3], "dev": d["id"], "stand": [s[0] + B.DIRS[s[3]][0], F1, s[2] + B.DIRS[s[3]][1]]})
    # vine bays against the ring's diagonals (3 x 3, a flesh knot over the middle)
    for bearing in (225, 45):
        a = math.radians(bearing)
        bx = int(math.floor(cx + (h.rland + 0.8) * math.cos(a)))
        bz = int(math.floor(cz + (h.rland + 0.8) * math.sin(a)))
        h.carve_spans("vine_bay_%d" % bearing, box(bx - 1, bz - 1, bx + 1, bz + 1, F1, -9), deck=1, rib=0, ceil=FLESH,
                      kind="alcove")
        h.dev("vine", (bx, -9, bz), SOUTH, (bx, F1, bz), "landing_d1", 1)
        for y in range(F1, -9):
            h.reserve((bx, y, bz))


def flight_works(h):
    """The Flight Works under the pad: a dome, the Spark Gallery's four pedestals round the spire's foot, the spire's
    lined shaft up into the pad's underside (no opening to the sky).  The gallery's footprint is the dome's; the spire
    rises `sp` over the anchor up the shaft."""
    h.carve_spans("flight_works", dome(28.5, 12.5, 8.0, F1, 6, 3), deck=1, rib=6, flesh=40, centre=(28.5, 12.5))
    h.carve_spans("spire_shaft", box(27, 11, 29, 13, -5, -1), deck=1, rib=0, kind="shaft")
    sc = [[26, F1, 10, EAST], [30, F1, 10, WEST], [26, F1, 14, EAST], [30, F1, 14, WEST]]
    parts = [(28, F1, 12, "hollow_socket", 0)] + [(s[0], F1, s[2], "hollow_socket", s[3]) for s in sc[1:]]
    h.dev("ignition", sc[0][:3], EAST, (28, F1, 17), "flight_works", 1, sc=sc, fp=[25, F1, 9, 31, -6, 15], spire=[28, F1, 12],
          sp=-1 - F1, parts=parts, built=h.n("ignition") > 0, var="inner")


def atelier(h):
    """The Atelier of Faces under the quarters, the Vault Hall a mezzanine over its east side (feet -8), the Lexicon Well
    under the vaults' chute, the Mimic Glass booths under the mezzanine, the Masks' Stair's foot at its west door."""
    h.carve_spans("atelier", vault(46, 2, 58, 20, F1, 8, 9, axis="z"), deck=1, rib=4, flesh=120)
    h.carve_spans("atelier_door", box(45, 5, 46, 7, F1, -11), deck=1, rib=0, kind="corridor")
    # the mezzanine: a slab at -9 over x 54..58, z 2..12, a 2-high rail along x 54; its stair a walled run down the east
    # wall (x 56..58, z 13..18, solid underneath), a bone wall at x 55 beside it
    for x in range(54, 59):
        for z in range(2, 13):
            h.set(x, -9, z, DECK)
    for z in range(2, 13):
        h.rail(54, -8, z, high=2)
    h.run([[(x, 13 + i) for x in range(56, 59)] for i in range(6)], -8, NORTH, carve=False)
    for i in range(6):
        z = 13 + i
        for x in range(56, 59):
            for y in range(F1, -10 - i):
                h.set(x, y, z, BONE)
        for y in range(F1, -5):
            h.set(55, y, z, BONE)
    h.rooms["vault_hall"] = {"deck": 1, "kind": "mezzanine", "box": [55, -8, 2, 58, -6, 12]}
    # ossuaries on the mezzanine's east wall; deck 1's gullet at its north end (every deck's goods capsules unload here)
    for z in range(3, 13)[: min(T.VAULTS[h.size], 10)]:
        h.set(58, -8, z, VAULT, WEST)
        h.tiles[(58, -8, z)] = {"type": "chest", "inv": [None] * B.CONTAINER[VAULT], "owner": None, "plot": "hive"}
        h.vaults.append([58, -8, z])
        h.anchors.append({"k": "vault", "p": [58, -8, z], "s": [57, -8, z], "f": WEST, "deck": 1})
        h.reserve((57, -8, z))
    h.set(58, -8, 2, GULLET)
    h.tiles[(58, -8, 2)] = {"type": "chest", "inv": [None] * B.CONTAINER[GULLET], "owner": None, "plot": "hive"}
    h.gullet = [58, -8, 2]
    h.gullets.append({"id": "gullet_d1", "deck": 1, "a": [58, -8, 2], "s": [57, -8, 3], "dock": [57, -8, 2]})
    h.anchors.append({"k": "gullet", "p": [58, -8, 2], "s": [57, -8, 3], "f": WEST, "deck": 1})
    h.reserve((57, -8, 2), (57, -8, 3))
    # the Lexicon Well under the chute; the Mimic Glass booths under the mezzanine (glass between her and the Mask)
    for i in range(h.capn("lexicon")):
        h.dev("lexicon", (56, F1, 10), WEST, (54, F1, 10), "atelier", 1, fp=[55, F1, 10, 57, -10, 10], chute=[56, -9, 10],
              built=i < h.n("lexicon"))
    for i in range(h.capn("mimic")):
        z = 3 + 2 * i
        h.dev("mimic", (55, F1, z), EAST, (54, F1, z), "atelier", 1, fp=[55, F1, z, 57, -12, z], mask_seat=[57, F1, z],
              parts=[(56, y, z, "hollow_glass", 0) for y in range(F1, -11)], built=i < h.n("mimic"))
    # the Memory Loom, the Echo Cistern, the Skin Vat along the west wall
    for i in range(h.capn("memory")):
        h.dev("memory", (47, F1, 5 + 3 * i), EAST, (48, F1, 5 + 3 * i), "atelier", 1, built=i < h.n("memory"))
    h.dev("echo", (47, F1, 12), EAST, (48, F1, 12), "atelier", 1)
    h.dev("skinvat", (47, F1, 16), EAST, (49, F1, 16), "atelier", 1, fp=[46, F1, 15, 48, -11, 17])
    h.stand_spots = [(51, 4, "atelier"), (51, 8, "atelier"), (51, 12, "atelier"), (51, 16, "atelier"), (42, 24, "intake"),
                     (42, 28, "intake")]


def stands(h):
    """The study gallery's display stands (v1's room rule: 3 x 3 clear at body height, three clear over the plate); every
    spot's room is kept clear whether a stand is built there or not."""
    n = h.n("stand")
    for i, (x, z, room) in enumerate(h.stand_spots):
        if i < n:
            did = h._next("stand")
            h.set(x, F1, z, B.DISPLAY_STAND, 0)
            h.tiles[(x, F1, z)] = {"type": "display", "v": 1, "by": None, "t": 0.0, "occ": None, "name": None, "since": None,
                                   "cool": 0.0, "cfg": dict(h.cfg)}
            h.devices.append({"id": did, "kind": "stand", "deck": 1, "a": [x, F1, z], "f": SOUTH, "slots": 1,
                              "stand": [x, F1, z + 1], "room": room, "hall": room})
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for yy in range(F1, F1 + 4):
                    h.reserve((x + dx, yy, z + dz))


def intake(h):
    """The Intake Hall (the Fold station under the Surface Lock's shaft), the Lavage lane south along the east edge, the
    vestibule at the ramp's foot."""
    h.carve_spans("intake", vault(40, 22, 56, 33, F1, 9, 10, axis="x"), deck=1, rib=4, flesh=60)
    h.carve_spans("lavage_lane", vault(58, 24, 62, 45, F1, 6, 7, axis="z"), deck=1, rib=3)
    h.carve_spans("intake_lane_link", box(57, 24, 58, 26, F1, -10), deck=1, rib=0, kind="corridor")
    for z in range(28, 43, 2):                    # the colonnade's rib pillars (eight arches)
        for x in (59, 61):
            for y in range(F1, -8):
                h.set(x, y, z, BONE)
    if h.capn("lavage") >= 1:
        h.dev("lavage", (60, F1, 25), SOUTH, (58, F1, 25), "lavage_lane", 1, path=[[60, F1, z] for z in range(25, 45)],
              fp=[59, F1, 26, 61, -9, 44], built=h.n("lavage") >= 1, var="long")
    h.carve_spans("vestibule", box(36, 32, 41, 41, F1, -8), deck=1, rib=4, flesh=40)
    h.carve_spans("ramp_foot", box(42, 36, 43, 38, F1, -11), deck=1, rib=0, kind="landing")


def hub_and_paddock(h):
    """The Intake Hub (a dome: the Grading Carousel, six out-gates, the Tally's count-room off it) and the Paddock (a dome
    under a 2 x 2 light-shaft to the courtyard: the Drover's Ring), a window of glass between them."""
    hc = (48.5, 50.5)
    h.carve_spans("hub", dome(hc[0], hc[1], 8.0, F1, 6, 4), deck=1, rib=6, flesh=60, centre=hc)
    h.carve_spans("hub_link_n", box(46, 40, 50, 44, F1, -9), deck=1, rib=0, kind="corridor")
    h.carve_spans("hub_link_e", box(56, 45, 60, 47, F1, -10), deck=1, rib=0, kind="corridor")
    # the Carousel: the wheel's plinth (sockets) r <= 3.5, the hub axle (the anchor) in the middle, plates on the rim
    parts = [(x, F1, z, "hollow_socket", 0) for (x, z) in disc_cells(hc[0], hc[1], 3.5) if (x, z) != (48, 50)]
    rim = []
    for k in range(6):
        a = math.radians(60 * k)
        rim.append([round(hc[0] + 2.6 * math.cos(a) - 0.5, 1), F1, round(hc[1] + 2.6 * math.sin(a) - 0.5, 1), 0])
    gates = {}
    for name, ang in (("ward", 180), ("quiet", 225), ("atelier", 270), ("rest", 315), ("works", 45), ("blood", 135)):
        a = math.radians(ang)
        gates[name] = [int(math.floor(hc[0] + 6.2 * math.cos(a))), F1, int(math.floor(hc[1] + 6.2 * math.sin(a)))]
    h.dev("carousel", (48, F1, 50), NORTH, (48, F1, 45), "hub", 1, sc=rim, gates=gates, fp=[44, F1, 46, 52, -6, 54],
          wheel=[hc[0], F1, hc[1], 3.5], parts=parts, built=h.n("carousel") > 0)
    # the Tally's count-room: a high niche south of the hub
    h.carve_spans("tally_room", box(46, 58, 50, 62, F1, -6), deck=1, rib=0, flesh=200)
    h.dev("tally", (48, F1, 61), NORTH, (48, F1, 59), "tally_room", 1, fp=[47, F1, 60, 49, -7, 62], built=h.n("tally") > 0)
    # the Paddock: a dome, the light-shaft (x 29..30, z 49..50) to a walkable grate in the courtyard
    pc = (30.0, 50.0)
    h.carve_spans("paddock", dome(pc[0], pc[1], 8.0, F1, 6, 4), deck=1, rib=6, flesh=40, centre=pc)
    h.carve_spans("light_shaft", box(29, 49, 30, 50, -5, -1), deck=1, rib=0, kind="shaft")
    for x in (29, 30):
        for z in (49, 50):
            h.set(x, 0, z, GRATE)
    # the window: glass through the walls between the paddock and the hub, framed in bone
    for x in range(38, 41):
        for z in range(48, 53):
            for y in range(-12, -9):
                h.set(x, y, z, GLASS)
    for x in range(38, 41):
        for z in range(47, 54):
            for y in range(-13, -8):
                h.set_undef(x, y, z, BONE)
    # the Drover's Ring: the track r 3.5..4.5 round the shaft's foot, a ring of bars (1 high) at r 5.5..6.5 with two gates
    track = [c for c in disc_cells(pc[0], pc[1], 4.5) if math.hypot(c[0] + 0.5 - pc[0], c[1] + 0.5 - pc[1]) >= 3.5]
    for (x, z) in disc_cells(pc[0], pc[1], 6.5):
        d = math.hypot(x + 0.5 - pc[0], z + 0.5 - pc[1])
        if 5.5 <= d <= 6.5 and not (29 <= x <= 30):
            h.rail(x, F1, z, high=1)
    if h.capn("drover"):
        h.dev("drover", (30, F1, 43), SOUTH, (30, F1, 42), "paddock", 1, path=[[x, F1, z] for (x, z) in track],
              hub=[30, -7, 50], fp=[26, -9, 46, 33, -6, 53], built=h.n("drover") > 0)


def catacomb(h):
    """The Shelf Wards: the north gallery (z 0..24) and the south gallery (z 36..60), a vaulted aisle x -1..9 each, joined
    at their heads by the Bell-Well (a round well, z 24..36).  Tiers of ten niches cut two deep into both walls (two
    levels; three in a large hive) open onto fixed catwalks (2 wide + a rail cell, slabs over the floor's edge strips), a
    cross-bridge at each far end reached by a run up the aisle, a run from tier 2 to tier 3 on the west strip, and
    balconies round the well joining every strip."""
    big = h.size == "large"
    levels = 3 if big else 2
    names = ("shelf_s", "shelf_n") if h.size != "small" else ("shelf_n",) if h.form("gallery") == "north" else ("shelf_s",)
    if "shelf_n" in names:
        h.carve_spans("shelf_n", vault(-1, 0, 9, 24, F1, 8, 9, axis="z"), deck=1, rib=2, flesh=80)
    if "shelf_s" in names:
        h.carve_spans("shelf_s", vault(-1, 36, 9, 60, F1, 8, 9, axis="z"), deck=1, rib=2, flesh=80)
    wc = (4.5, 30.0)
    h.carve_spans("bell_well", union(dome(wc[0], wc[1], 6.0, F1, 9, 0), box(-1, 24, 9, 36, F1, -6)), deck=1, rib=3, flesh=80,
                  centre=wc)
    gals = {"shelf_n": (list(range(6, 25, 2)), (0, 1), "n"), "shelf_s": (list(range(36, 55, 2)), (59, 60), "s")}
    # the tiers' niches (every level, both walls), then the devices in the table's order: per level, south then north,
    # west wall then east
    rows = []
    for lev in range(levels):
        fy = F1 + 3 * lev
        for gname in names:
            nz, _bridge, end = gals[gname]
            for side, xn, f_in, xin in (("w", -3, EAST, -2), ("e", 10, WEST, 10)):
                cells = [(xn, z) for z in nz] + [(xn + 1, z) for z in nz]
                h.carve_spans("%s_%s%d" % (gname, side, lev), {(x, z): (fy, fy + 1) for (x, z) in cells}, deck=1, rib=0,
                              wall=BONE, kind="alcove")
                rows.append((gname, lev, fy, side, xn, f_in, xin, nz))
    built, want, cap = 0, h.n("shelfward"), h.capn("shelfward")
    for (gname, lev, fy, side, xn, f_in, xin, nz) in rows:
        if built >= cap:
            break
        sc = [[xin, fy, z, f_in] for z in nz]
        stand = [(-1 if side == "w" else 9), fy, sc[4][2]]
        h.dev("shelfward", sc[4][:3], f_in, stand, gname, 1, sc=sc,
              fp=[min(xn, xn + 1), fy, nz[0], max(xn, xn + 1), fy + 1, nz[-1]], tier=lev, wall=side, built=built < want,
              var="%s%d" % (side, lev))
        built += 1
    # the catwalks, bridges and runs of each gallery
    for gname in names:
        nz, bridge, end = gals[gname]
        runz = (2, 3, 4) if end == "n" else (58, 57, 56)
        for lev in range(1, levels):
            fy = F1 + 3 * lev
            ys = fy - 1
            for z in range(min(nz[0], bridge[0]), max(nz[-1], bridge[1]) + 1):
                for x in (-1, 0, 1, 7, 8, 9):
                    if lev == 2 and x in (-1, 0, 1) and z in runz:
                        continue                              # (the tier-2 -> 3 run rises here)
                    if lev == 2 and x in (-1, 0, 1) and z == (runz[-1] + (1 if end == "n" else -1)):
                        continue                              # (headroom over the run's foot)
                    h.set(x, ys, z, DECK)
                for x in (1, 7):
                    if z in bridge:
                        continue                              # (the bridge joins the strips across the aisle)
                    if not (lev == 2 and x == 1 and z in runz):
                        h.rail(x, fy, z, high=2 if lev == 2 else 1)
            for z in bridge:
                for x in range(-1, 10):
                    h.set(x, ys, z, DECK)
            zr = bridge[1] + 1 if end == "n" else bridge[0] - 1
            for x in range(2, 7):
                if lev == 1 and x in (3, 4, 5):
                    continue                                  # (the aisle run arrives here)
                h.rail(x, fy, zr, high=2 if lev == 2 else 1)
        # floor -> tier 2: a run up the aisle onto the bridge; its middle step (2 above the aisle) railed on both sides
        h.run([[(x, z) for x in range(3, 6)] for z in runz], F1 + 3, NORTH if end == "n" else SOUTH, carve=False)
        for x in (2, 6):
            h.rail(x, F1 + 2, runz[1], high=1)
        if levels == 3:
            # tier 2 -> tier 3: a run up the west strip onto the upper bridge, a rail along its open side; tier 3's edge
            # over the run's foot (3 above tier 2) railed
            h.run([[(x, z) for x in (-1, 0)] for z in runz], F1 + 6, NORTH if end == "n" else SOUTH, carve=False)
            for i, z in enumerate(runz):
                h.rail(1, F1 + 6 - i, z, high=2)
            zf = runz[-1] + (1 if end == "n" else -1)
            for x in (-1, 0):
                h.rail(x, F1 + 6, zf, high=1)
        # the gallery's grille board: a console socket in its end wall under the far bridge, its stand one cell in (a part
        # of the gallery's first tier device; the wall stays a wall without it)
        zc, zs = (-1, 0) if end == "n" else (61, 60)
        first = next((d for d in h.specs if d["kind"] == "shelfward" and d["room"] == gname), None)
        if first is not None:
            h.set_undef(4, F1, zc + (-1 if end == "n" else 1), BONE)
            h.add_part(first, (4, F1, zc, "hollow_socket", SOUTH if end == "n" else NORTH))
            h.consoles.append({"cell": [4, F1, zc], "dev": first["id"], "stand": [4, F1, zs]})
    # the well: balconies at tier 2 (and 3) round an open middle (r < 2.6), every strip joined to them
    for lev in range(1, levels):
        fy = F1 + 3 * lev
        cells = set(disc_cells(wc[0], wc[1], 6.0)) | {(x, z) for x in range(-1, 10) for z in range(24, 37)}
        for (x, z) in sorted(cells):
            d = math.hypot(x + 0.5 - wc[0], z + 0.5 - wc[1])
            if d > 2.6:
                h.set(x, fy - 1, z, DECK)
            elif d > 1.6:
                h.rail(x, fy, z, high=2)
        h._balconies = getattr(h, "_balconies", []) + [(cells, fy, lev)]
    if h.capn("carillon"):
        d = h.dev("carillon", (4, F1, 30), NORTH, (4, F1, 32), "bell_well", 1, fp=[3, -10, 29, 5, -7, 31], peal=[4.5, -8, 30.0],
                  built=h.n("carillon") > 0)
        h.consoles.append({"cell": [4, F1, 30], "dev": d["id"], "stand": [4, F1, 32]})


def west_wing(h):
    """Beyond the Catacomb (low: 6 high, beyond the skirt): the Transport Racks (v1's racks moved) and the deep pens (v1's
    under-pens moved), joined to the Bell-Well by a corridor.  A small hive's wing sits closer.  A variant turns the wing
    half round about its corridor: the racks to the south, the deep pens to the north."""
    small = h.size == "small"
    wx = -8 if small else -14
    over = h.form("wing") == "over"
    v = h.at(2, -82 if small else -94, -1) if over else h
    h.frames["racks"] = h.frames["pens_d1"] = v
    h.carve_spans("corr1_racks", box((-17 if small else -23) if over else wx, 27, -2, 31, F1, -10), deck=1, rib=0, kind="corridor")
    v.carve_spans("racks", box(-18, 8, -5, 23, F1, -9) if small else box(-26, 8, -9, 23, F1, -9), deck=1, rib=6)
    v.carve_spans("racks_link", box(wx, 24, wx + 2, 28, F1, -10), deck=1, rib=0, kind="corridor")
    v.carve_spans("pens_d1", box(-16, 33, -5, 39, F1, -11) if small else box(-23, 33, -10, 39, F1, -11), deck=1, rib=0,
                  flesh=120)
    v.carve_spans("pens_link", box(wx, 30, wx + 2, 34, F1, -10), deck=1, rib=0, kind="corridor")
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
                        v.set(x + dx, yy, z + dz, BONE)
            if not (za == 42 and x >= 12) and not (za == 55 and wx <= x + dx <= wx + 2):
                for yy in range(-14, -10):
                    v.set(x + dx, yy, zb + dz, BONE if x % 2 else CARAPACE)
            v.set(x + dx, -15, zf + dz, CONDUIT, PIPE_X)
            v.set_undef(x + dx, -16, zf + dz, DECK)
        for x in xs:
            for t in V1.TIERS:
                v.dev("berth", (x + dx, t, za + dz), f, (x + dx, -14, zs + dz), "racks", 1)
            for c in ((x, -14, zs), (x, -14, zf), (x, -13, zf), (x, -12, zf)):
                v.reserve((c[0] + dx, c[1], c[2] + dz))
    pdx, pdz = (-38 if small else -46), -16
    for (x0, door_x) in ((24, 25), (29, 30), (33, 34))[:h.n("pen_down")]:
        v.pen(x0 + pdx, 52 + pdz, x0 + 2 + pdx, 54 + pdz, -14, (door_x + pdx, -14, 51 + pdz), NORTH, False, "pens_d1")


def stairs_down(h):
    """Two stair towers' heads: the West Tower (from the west spoke by the west strip) and the South-East Tower (off the
    Hub's link to the Lavage lane) - switchbacks down to deck 2."""
    h.carve_spans("w_strip", box(13, 32, 19, 35, F1, -10), deck=1, rib=0, kind="corridor")
    h.tower_w1 = h.switchback("stair_d1d2_w", 13, 37, F1, 6, 5, along="z", sign=1, deck_from=1, deck_to=2)
    h.carve_spans("se_link_d1", box(57, 44, 60, 47, F1, -10), deck=1, rib=0, kind="corridor")
    h.tower_se1 = h.switchback("stair_d1d2_se", 58, 51, F1, 6, 5, along="z", sign=1, deck_from=1, deck_to=2)
    h.carve_spans("se_head_d1", box(58, 47, 60, 48, F1, -10), deck=1, rib=0, kind="corridor")
