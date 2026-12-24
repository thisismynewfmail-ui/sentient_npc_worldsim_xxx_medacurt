"""Deck 3 (feet -36): The Engine Deck - power, motion, pressure, water, the gut, works, sleep (layout.md 6).

The cross plan as deck 2: the Palate's folds on the column's foot and the gut annex, the Coil Hall (east), the Loom Hall
with the Atelier of Hands and the Wrights' Studio (north), the Galley and Well Halls (west), the Night Ward and the Deep
Rock (south), the Mill Hall and the deck's quarters in the inner quadrants.

As on deck 2 every hall is written where the first plan has it and built through its frame; a layout variant stands it in
another sector or another inner quadrant and chooses its form: a narrower Coil Hall, the Loom Hall's side rooms changed
over, the Galley and Well Halls or the Night Ward and the Deep Rock changed over.
"""
import math

from . import common as C
from . import variants as VR
from .build import (B, CONDUIT, BONE, FLESH, RESIN, BELT, GULLET, GLASS, DECK, NORTH, EAST, SOUTH, WEST, PIPE_X, PIPE_Y,
                    PIPE_Z, AX, face_to)
from .grid import box, vault

F3 = -36


def build(h):
    C.throat_ring(h, 3, F3)
    C.spokes(h, 3, F3)
    gut(h)
    towers(h)
    coil(h)
    looms(h)
    galley_well(h)
    sleep_rock(h)
    mill(h)
    quarters3(h)


def quadrant(h, name):
    """The frame of a room of the inner quadrants (form "quads": {room: quarter turns}): each keeps its own door, to the
    column or to a spoke, whichever quadrant it stands in."""
    q = h.frames[name] = h.at((h.form("quads") or {}).get(name, 0))
    return q


def gut(h):
    """The Palate's folds on the landing against the core's rail (the gut coils in the core's bottom); two Nutrient Vines
    hang in the gut annex under the food chute."""
    for i, bearing in enumerate((90, 180, 0)[:h.capn("palate")]):
        a = math.radians(bearing)
        x = int(math.floor(AX[0] + (h.rcore + 0.6) * math.cos(a)))
        z = int(math.floor(AX[1] + (h.rcore + 0.6) * math.sin(a)))
        sx = int(math.floor(AX[0] + (h.rcore + 1.7) * math.cos(a)))
        sz = int(math.floor(AX[1] + (h.rcore + 1.7) * math.sin(a)))
        h.dev("palate", (x, F3, z), face_to(sx - x, sz - z), (sx, F3, sz), "landing_d3", 3, fp=[x, F3, z, x, F3 + 2, z],
              gut=[30, F3, 30], built=i < h.n("palate"), var=i)
    q = quadrant(h, "gut_annex")
    q.carve_spans("gut_annex", box(37, 37, 46, 46, F3, F3 + 6), deck=3, rib=3, flesh=260)
    q.carve_spans("gut_door", box(33, 33, 38, 38, F3, F3 + 4), deck=3, rib=0, kind="corridor")
    for (x, z) in ((40, 40), (44, 44)):
        q.set(x, F3 + 7, z, FLESH)
        q.dev("vine", (x, F3 + 6, z), SOUTH, (x, F3, z), "gut_annex", 3)
        for y in range(F3, F3 + 6):
            q.reserve((x, y, z))


def towers(h):
    """The towers' feet on deck 3, joined to the west spoke and to the ring."""
    h.carve_spans("tower_w_d3", box(17, 31, 19, 34, F3, F3 + 3), deck=3, rib=0, kind="corridor")
    h.carve_spans("tower_se_d3", box(50, 44, 64, 48, F3, F3 + 3), deck=3, rib=0, kind="corridor")


def coil(h):
    """The Coil Hall (first plan: east): Galvanic Strings along both long walls (eight seats each, the voltaic pile at the
    string's end), Lumen Dynamos down the middle (v1's wheel: an axle in the air, three walkers under it).  Its narrow form
    is five cells less across: the strings stand closer to the wheels."""
    v, s = h.place("coil", "coil_hall")
    long_ = h.capn("galvanic") > 2 or h.capn("dynamo") > 1
    small = h.size == "small"
    x0, x1 = 62, 77 if small else 80 if h.form("coil") == "narrow" else 85
    z0, z1 = (4, 43) if long_ else (15, 36)
    xm = (x0 + x1) // 2
    v.carve_spans("coil_hall", vault(x0, z0, x1, z1, F3, 9, 10, axis="z"), deck=3, rib=3, flesh=40)
    s.carve_spans("coil_link", box(57, 28, 62 + max(0, v.shift()[0]), 31, F3, F3 + 4), deck=3, rib=0, kind="corridor")
    h.mains["coil"] = s.cells((60, 29), (46, 29))
    h.mains["heat"] = v.cells((73, 23)) + h.mains["coil"]
    h.mains["conduit"] = v.cells((73, 20)) + s.cells((46, 30))
    zs0 = 6 if long_ else 17
    strings = [(x1 - 1, zs0, WEST), (63, zs0, EAST)] + ([(x1 - 1, 25, WEST), (63, 25, EAST)] if long_ else [])
    for i, (x, zs, f) in enumerate(strings[:h.capn("galvanic")]):
        sc = [[x, F3, zs + 2 * k, f] for k in range(8)]
        dx = B.DIRS[f][0]
        parts = [(q[0], F3, q[2], "hollow_socket", f) for q in sc[1:]] + [(x, F3, zs + 17, "hollow_socket", 0)]
        v.dev("galvanic", sc[0][:3], f, (x + 2 * dx, F3, zs + 8), "coil_hall", 3, sc=sc,
              fp=[min(x, x + dx), F3, zs - 1, max(x, x + dx), F3 + 2, zs + 15], pile=[x, F3, zs + 17], parts=parts,
              built=i < h.n("galvanic"))
    axles = [(xm, 13), (xm, 33)] if long_ else [(xm, 26)]
    for k, (axx, axz) in enumerate(axles[:h.capn("dynamo")]):
        walk3 = [[axx - 1, F3, axz], [axx, F3, axz], [axx + 1, F3, axz]]
        v.dev("dynamo", (axx, F3 + 3, axz), SOUTH, (axx, F3, axz - 4), "coil_hall", 3, walk=walk3,
              fp=[axx - 3, F3, axz - 3, axx + 3, F3 + 6, axz + 3], built=k < h.n("dynamo"))


def looms(h):
    """The Loom Hall (first plan: north): Labor Looms against a wall of pipes (v1's recipe turned to face north), a belt for
    the parts to the deck's gullet; the Atelier of Hands behind dark glass at its east end; the Wrights' Studio at its west
    end (the Mind's-Eye Lathe and the crown racks) - or the two changed over, each turned half round."""
    v, s = h.place("loom", "loom_hall")
    nl = h.capn("loom")
    lxs = [13, 16, 19, 22, 25, 34, 37, 40, 43, 46][:nl]
    x0, x1, z0, z1 = 8, max(lxs) + 5, (-16 if h.size == "small" else -20), -5
    v.carve_spans("loom_hall", vault(x0, z0, x1, z1, F3, 8, 9, axis="x"), deck=3, rib=3, flesh=50)
    s.carve_spans("loom_link", box(28, -5 + v.shift()[1], 31, 2, F3, F3 + 4), deck=3, rib=0, kind="corridor")
    for x in range(x0, x1 + 1):
        for y in range(F3, F3 + 7):
            v.set(x, y, z0, CONDUIT if x % 2 == 0 else BONE, PIPE_Y if x % 2 == 0 else 0)
    for i, x in enumerate(lxs):
        v.dev("loom", (x, F3, z0 + 2), NORTH, (x, F3, z0 + 3), "loom_hall", 3, fp=[x, F3 + 1, z0 + 1, x, F3 + 2, z0 + 1],
              parts=[(x, F3, z0 + 1, "hollow_conduit", PIPE_X)], built=i < h.n("loom"))
    # the parts belt along z -12 flowing west into the deck-3 gullet
    line = []
    for x in range(x1 - 7, 9, -1):
        v.set(x, F3, -12, BELT, WEST)
        line.append([x, F3, -12, WEST])
    v.chest(9, F3, -12, GULLET)
    v.belt("belt_d3", 3, line, [9, F3, -12])
    v.gullet_at("gullet_d3", 3, [9, F3, -12], [9, F3, -11], [8, F3, -12])
    # the two end rooms in their own frames (changed over: the hall's x to x1 + 8 - x, their rows kept off the belt's)
    over = h.form("loom") == "over"
    hands, studio = (v.at(2, x1 - 51, -81), v.at(2, x1 - 51, -83)) if over else (v, v)
    h.frames["atelier_hands"], h.frames["wright_studio"] = hands, studio
    # the Atelier of Hands (east end, behind a wall of dark glass on a bone sill)
    ax0 = x1 + 2
    hands.carve_spans("atelier_hands", box(ax0, -16, ax0 + 4, -10, F3, F3 + 4), deck=3, rib=2, flesh=80)
    hands.carve_spans("atelier_hands_door", box(ax0 - 1, -9, ax0, -7, F3, F3 + 3), deck=3, rib=0, kind="corridor")
    for z in range(-16, -10):
        for y in range(F3 + 1, F3 + 4):
            hands.set(ax0 - 1, y, z, GLASS)
        hands.set(ax0 - 1, F3, z, BONE)
    if h.capn("mirrorhands"):
        hands.dev("mirrorhands", (ax0 + 1, F3, -13), WEST, (ax0 + 2, F3, -11), "atelier_hands", 3,
                  fp=[ax0, F3 + 1, -14, ax0, F3 + 2, -12], built=h.n("mirrorhands") > 0)
    # the Wrights' Studio (west end): the Mind's-Eye Lathe facing its pale resin slab, the crown racks
    if not h.capn("mindseye"):
        return
    studio.carve_spans("wright_studio", box(0, -18, 6, -8, F3, F3 + 5), deck=3, rib=2, flesh=40)
    studio.carve_spans("wright_door", box(6, -11, 8, -9, F3, F3 + 3), deck=3, rib=0, kind="corridor")
    for x in range(1, 4):
        for y in range(F3, F3 + 3):
            studio.set(x, y, -18, RESIN)
    studio.dev("mindseye", (2, F3, -15), NORTH, (3, F3, -14), "wright_studio", 3, fp=[1, F3, -17, 3, F3 + 3, -16],
               parts=[(6, F3, z, "hollow_socket", WEST) for z in range(-17, -9, 2)], racks=[[6, F3, z] for z in range(-17, -9, 2)],
               built=h.n("mindseye") > 0)


def galley_well(h):
    """The Galley Hall (first plan: west: a hull turned inside out, two banks of benches round a central keel) and the Well
    Hall (the Twin Yokes over the aquifer, cisterns of bladders along its walls), side by side in one sector with a cross
    corridor between them."""
    v, s = h.place("galley")
    hulls = h.capn("galley")
    z1 = 21 if hulls == 1 else 27
    small = h.size == "small"
    gx0 = -17 if small else -24
    kx0, kx1 = (-15, -6) if small else (-21, -10)
    bxs = (-14, -12, -10, -8) if small else (-20, -18, -16, -14)
    cy = h.capn("yoke")
    zw = 34 + 6 * max(1, cy) + 3
    over = h.form("galley") == "over"             # (changed over: each turned half round into the other's place)
    gal, well = (v.at(2, gx0 - 62, 1), v.at(2, gx0 - 62, 1)) if over else (v, v)
    h.frames["galley_hall"], h.frames["well_hall"] = gal, well
    gal.carve_spans("galley_hall", vault(gx0, 6, -3, z1, F3, 8, 9, axis="x"), deck=3, rib=2, flesh=120)
    ways = galley_ways(h, v, s, z1, zw, over)
    for name, fr, bx in ways[:2]:
        fr.carve_spans(name, box(*bx, F3, F3 + 4), deck=3, rib=0, kind="corridor")
    for hi in range(hulls):
        kz = 13 + 10 * hi
        sc = []
        for x in bxs:
            sc.append([x, F3, kz - 2, WEST])
            sc.append([x, F3, kz + 2, WEST])
        parts = [(x, F3, kz, "hollow_socket", 0) for x in range(kx0, kx1 + 1)]
        parts += [(q[0], F3, q[2], "hollow_socket", WEST) for q in sc[1:]]
        gal.dev("galley", sc[0][:3], WEST, (bxs[-1] + 2, F3, kz - 3), "galley_hall", 3, sc=sc,
                fp=[kx0 - 1, F3, kz - 2, kx1 + 1, F3 + 3, kz + 2], drum=[kx0 - 1, F3 + 2, kz], parts=parts,
                built=hi < h.n("galley"), var=hi)
    well.carve_spans("well_hall", vault(gx0, 34, -3, zw, F3, 8, 9, axis="x"), deck=3, rib=2, flesh=40)
    px = -10 if small else -14
    for name, fr, bx in ways[2:]:
        fr.carve_spans(name, box(*bx, F3, F3 + 4), deck=3, rib=0, kind="corridor")
    for i, z in enumerate((38, 44, 50)[:cy]):
        parts = [(x, F3, z, "hollow_socket", 0) for x in range(px - 5, px + 6) if x != px]
        well.dev("yoke", (px, F3, z), NORTH, (px, F3, z - 2), "well_hall", 3, sc=[[px - 6, F3, z, EAST], [px + 6, F3, z, WEST]],
                 fp=[px - 6, F3, z - 1, px + 6, F3 + 3, z + 1], parts=parts, built=i < h.n("yoke"))


def galley_ways(h, v, s, z1, zw, over):
    """The corridors of the Galley and Well Halls, [(name, frame, (x0, z0, x1, z1))]: the spoke's link, the cross corridor
    between the two halls, the Well Hall's own way to the Long Throat; and the cells the sap and water mains run through.
    (In the first plan the spoke's link stops a cell short of the cross corridor: every variant joins them.)"""
    gal, well = h.frames["galley_hall"], h.frames["well_hall"]
    # (changed over, a hall's far end is the one beside the column: its main begins there, clear of the rail loop within)
    m = gal.room_box("galley_hall")[0] if over else -8
    h.mains["sap"] = gal.cells((m, 13)) + s.cells((-1, 29), (12, 29))
    h.mains["water"] = well.cells((-8, 44)) + s.cells((0, 41), (7, 40))
    link, cross = (-3 if h.var.plain else -8, 28, 2, 31), (-8, 21, -5, 33)
    if h.var.plain:
        return [("galley_link", s, link), ("galley_well_link", v, cross), ("well_link", s, (-3, 40, 6, 43)),
                ("well_ring_link", s, (6, 37, 9, 43))]
    if h.var.sector["galley"] == VR.E:
        # (both halls stand north of the spoke's middle, clear of the South-East Tower: the spoke opens into the Galley
        # Hall's side, the Well Hall's way runs straight to the ring)
        door, bearing = (0, 49), 338
        ways = [("galley_link", s, (-3, 28, 2, 31)), ("galley_well_link", v, cross), ("well_link", s, (-3, 48, 5, 51)),
                ("well_ring_link", s, (6, 48, 9, 51))]
    elif over:
        door, bearing, wa = (0, 18), 197, max(16, 60 - zw)
        ways = [("galley_link", s, link), ("galley_well_link", v, (-8, 26, -5, 60 - z1)), ("well_link", s, (-3, wa, 6, 19)),
                ("well_ring_link", s, (6, 16, 9, 22))]
    else:
        door, bearing = (0, 41), 163
        ways = [("galley_link", s, link), ("galley_well_link", v, cross), ("well_link", s, (-3, 40, 6, 43)),
                ("well_ring_link", s, (6, 37, 9, 43))]
    # (the water main: out by the Well Hall's own way, along the Long Throat, down the spoke)
    h.mains["water"] = well.cells((m, min(44, zw - 3))) + s.cells(door) + [C.ring_cell(h, 3, bearing)] + s.cells((13, 30))
    return ways


def sleep_rock(h):
    """The Night Ward (Somnarium rows of four under their canopies) and the Deep Rock (Lithic Cocoons on resin roots),
    side by side in one sector (first plan: south), joined to each other and to its spoke."""
    v, s = h.place("sleep")
    nr, nc = h.capn("somnarium"), h.capn("cocoon")
    nzr = 80 if nr > 4 else 74 if nr > 2 else 68
    nzc = 80 if nc > 4 else 70
    night, rock = (v.at(0, 27, 0), v.at(0, -27, 0)) if h.form("sleep") == "over" else (v, v)
    h.frames["night_ward"], h.frames["deep_rock"] = night, rock
    night.carve_spans("night_ward", vault(6, 62, 27, nzr, F3, 7, 8, axis="x"), deck=3, rib=3, flesh=60)
    rock.carve_spans("deep_rock", vault(33, 62, 54, nzc, F3, 7, 8, axis="x"), deck=3, rib=3, flesh=30)
    v.carve_spans("ward_rock_link", box(26, 64, 34, 67, F3, F3 + 4), deck=3, rib=0, kind="corridor")
    s.carve_spans("night_link", box(28, 57, 31, 62, F3, F3 + 4), deck=3, rib=0, kind="corridor")
    rows = [r for r in ((9, 65), (18, 65), (9, 71), (18, 71), (9, 77), (18, 77)) if r[1] + 2 <= nzr][:nr]
    for i, (x0, z) in enumerate(rows):
        sc = [[x0 + 2 * k, F3, z, SOUTH] for k in range(4)]
        parts = [night.foot(x0 + 2 * k, F3, z + 1, PIPE_Z) for k in range(4)]
        night.dev("somnarium", sc[0][:3], SOUTH, (x0 + 1, F3, z - 1), "night_ward", 3, sc=sc,
                  fp=[x0, F3, z, x0 + 6, F3 + 3, z + 1], parts=parts, built=i < h.n("somnarium"))
    spots = [c for c in ((37, 66), (42, 66), (47, 66), (52, 66), (37, 74), (42, 74), (47, 74)) if c[1] + 2 <= nzc][:nc]
    for i, (x, z) in enumerate(spots):
        rock.set_undef(x, F3 - 2, z, DECK)
        rock.dev("cocoon", (x, F3, z), NORTH, (x, F3, z - 1), "deep_rock", 3, fp=[x, F3 + 1, z, x, F3 + 2, z],
                 parts=[(x, F3 - 1, z, "hollow_resin", 0)], built=i < h.n("cocoon"))


def mill(h):
    """The Mill Hall in an inner quadrant (first plan: north-east): the Endless Stair's drum (six stalls), its axle the
    line shaft rising into the column (a second drum in a labour hive)."""
    q = quadrant(h, "mill_hall")
    q.carve_spans("mill_hall", box(36, 12, 47, 24, F3, F3 + 6), deck=3, rib=2, flesh=60)
    q.carve_spans("mill_door", box(33, 21, 37, 25, F3, F3 + 4), deck=3, rib=0, kind="corridor")
    h.mains["line_shaft"] = q.cells((38, 18), (35, 23))
    for k in range(h.capn("stepmill")):
        dz = 4 * k
        parts = [(x, F3, z, "hollow_socket", 0) for x in range(39, 46) for z in (17 + dz, 18 + dz) if (x, z) != (45, 17 + dz)]
        sc = [[x, F3, 16 + dz, SOUTH] for x in range(39, 45)]
        q.dev("stepmill", (45, F3, 17 + dz), WEST, (42, F3, 24 if k else 14), "mill_hall", 3, sc=sc,
              fp=[38, F3, 15 + dz, 46, F3 + 3, 19 + dz], shaft=[[38, F3 + 2, 18 + dz], [35, F3 + 2, 18 + dz]], parts=parts,
              built=k < h.n("stepmill"), var=k)


def quarters3(h):
    """The deck's quarters (Wrights, Drones): rest niches in an inner quadrant (first plan: north-west)."""
    q = quadrant(h, "quarters_d3")
    q.carve_spans("quarters_d3", box(12, 12, 22, 21, F3, F3 + 4), deck=3, rib=3, flesh=140, kind="quarters")
    q.carve_spans("quarters_d3_door", box(22, 15, 28, 18, F3, F3 + 3), deck=3, rib=0, kind="corridor")
    for i in range(8):
        x = 13 + 2 * (i % 4)
        z = 12 if i < 4 else 21
        q.dev("rest", (x, F3, z), SOUTH if z == 12 else NORTH, (x, F3, z + (1 if z == 12 else -1)), "quarters_d3", 3)
