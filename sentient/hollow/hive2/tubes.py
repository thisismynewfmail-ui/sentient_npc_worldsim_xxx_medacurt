"""The veins and mains the browser draws (layout.md 10.4, 13.5): polylines of cell centres (local), never blocks - they
change no walk and no light.  A vertex in a room hangs under its ceiling (one below it where the room is tall enough), in
the column on its bearing at r = RC - 0.75, four above each deck's feet; every vertex stays out of the three cells over any
walked floor (the v2 test checks it)."""
import math

from .build import AIR, AX, FEET

RADIUS = {"trachea": 0.45, "nerve": 0.15, "shaft": 0.25, "sap": 0.2, "water": 0.3, "heat": 0.3, "power": 0.2, "speak": 0.15,
          "optic": 0.1, "haem": 0.2, "ichor": 0.2, "plasma": 0.2}


def place(h):
    g = h.g
    F1, F2, F3 = FEET[1], FEET[2], FEET[3]
    rc = h.rcore - 0.75

    def P(x, z, feet):
        """Under the ceiling of the room over (x, feet, z): its top cell (one below it if the room is tall enough), or
        None (no room there, or one too low to keep a tube above heads)."""
        if g.get(x, feet, z) != AIR:
            return None
        y = feet
        while g.get(x, y + 1, z) == AIR:
            y += 1
        if y - 1 >= feet + 3:
            y -= 1
        if y < feet + 3:
            return None
        return [x + 0.5, y + 0.5, z + 0.5]

    def K(bearing, feet):
        a = math.radians(bearing)
        return [round(AX[0] + rc * math.cos(a), 2), feet + 4.5, round(AX[1] + rc * math.sin(a), 2)]

    tubes = []

    def add(tid, kind, pts):
        pts = [p for p in pts if p is not None]
        if len(pts) >= 2:
            tubes.append({"id": tid, "kind": kind, "pts": pts, "r": RADIUS[kind]})

    # the Spine: the Surface Lock's shaft, the Fold station, the Intake Hall's ceiling west, the east spoke, the column at
    # 315 down to the deck-2 and deck-3 docks
    add("spine", "trachea", [[54.5, -2.5, 24.5], [54.5, -8.5, 24.5], P(46, 25, F1), P(40, 29, F1), P(38, 29, F1),
                             K(315, F1), K(315, F2), K(315, F3)])
    # the wing stations' branches: each station -> its way to the column -> the Spine
    ways = {"hub_blood": [P(48, 42, F1), P(38, 36, F1), P(38, 29, F1), K(315, F1)],
            "hub_works": [P(48, 42, F1), P(38, 36, F1), P(38, 29, F1), K(315, F1)],
            "recovery": [P(29, 59, F2), P(29, 46, F2), P(29, 37, F2), K(315, F2)],
            "coil": [P(60, 29, F3), P(46, 29, F3), K(315, F3)],
            "sanguine": [P(60, 29, F2), P(46, 29, F2), K(315, F2)]}
    for s in h.stations:
        if s["name"] in ways:
            add("branch_" + s["name"], "trachea", [P(s["stand"][0], s["stand"][2], s["stand"][1])] + ways[s["name"]])
    nz = -5 if h.size == "small" else -8
    # the Ganglion's trunk: the dais -> the north spoke -> the column at 225 -> every deck
    add("ganglion", "nerve", [P(30, nz + 2, F2), P(29, -1, F2), P(29, 12, F2), K(225, F2), K(225, F1), K(225, F3)])
    # the line shaft: the Mill Hall's drum -> the column at 45 -> up to deck 1
    add("line_shaft", "shaft", [P(38, 18, F3), P(35, 23, F3), K(45, F3), K(45, F2), K(45, F1)])
    # sap: the Galley Hall -> the west spoke -> the column at 180 -> every deck
    add("sap", "sap", [P(-8, 13, F3), P(-1, 29, F3), P(12, 29, F3), K(180, F3), K(180, F2), K(180, F1)])
    # water: the Well Hall -> the ring -> the column at 160
    add("water", "water", [P(-8, 44, F3), P(0, 41, F3), P(7, 40, F3), K(160, F3), K(160, F2)])
    # heat: the Coil Hall -> the east spoke -> the Heart -> every deck
    add("heat", "heat", [P(73, 23, F3), P(60, 29, F3), P(46, 29, F3), K(90, F3), [30.5, -26.5, 30.5], K(90, F2), K(90, F1)])
    # conduit: the Coil Hall -> the column at 20
    add("conduit", "power", [P(73, 20, F3), P(46, 30, F3), K(20, F3), K(20, F2), K(20, F1)])
    # speaking veins: the Crown -> the north spoke -> the column -> the halls above and below
    add("speaking", "speak", [P(30, nz - 2, F2), P(30, 5, F2), K(270, F2), K(270, F1), K(270, F3)])
    # optic stalks: each Vigil below ground -> its corridor's ceiling -> the column
    for d in h.devices:
        if d["kind"] == "vigil" and d["deck"]:
            s = d["stand"]
            b = math.degrees(math.atan2(s[2] + 0.5 - AX[1], s[0] + 0.5 - AX[0])) % 360
            add("optic_" + d["id"], "optic", [P(s[0], s[2], s[1]), K(b, s[1])])
    # the chute: the Vault Hall's floor down to the Lexicon's tray
    add("chute", "trachea", [[56.5, -8.5, 10.5], [56.5, -10.5, 10.5]])
    # haem: the frame row and the orreries -> the east spoke -> the Heart
    sz = h.rooms["sanguine"]["box"]
    add("haem", "haem", [P(75, (sz[2] + sz[5]) // 2, F2), P(60, 29, F2), P(46, 29, F2), K(90, F2), [30.5, -25.5, 30.5]])
    if "lower_ward" in h.rooms:
        # ichor: the Lower Ward's bellows -> the Mending Hall
        add("ichor", "ichor", [P(82, 36, F2), P(78, 34, F2), P(76, 20, F2), P(70, 6, F2), P(70, 0, F2)])
    if "mill_gallery" in h.rooms:
        # plasma: the Mill Gallery's spinnerets -> the Sanguine Hall
        add("plasma", "plasma", [P(82, 18, F2), P(78, 18, F2), P(76, 18, F2)])
    h.tubes = tubes
    return tubes
