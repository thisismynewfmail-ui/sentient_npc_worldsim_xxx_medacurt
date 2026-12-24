"""The veins and mains the browser draws (layout.md 10.4, 13.5): polylines of cell centres (local), never blocks - they
change no walk and no light.  A vertex in a room hangs under its ceiling (one below it where the room is tall enough), in
the column on its bearing at r = RC - 0.75, four above each deck's feet; every vertex stays out of the three cells over any
walked floor (the v2 test checks it).

In a layout variant a main rises in the column on the side its hall stands on - the first plan's bearing turned with the
hall, or the free one nearest it - and goes round the landing over the heads there, never across the open core."""
import math

from .build import AIR, AX, FEET

APART = 15                                    # degrees between two mains in a variant's column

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

    def K(bearing, feet, r=rc):
        a = math.radians(bearing)
        return [round(AX[0] + r * math.cos(a), 2), feet + 4.5, round(AX[1] + r * math.sin(a), 2)]

    plain = h.var.plain
    taken = [315]                             # (the Spine's own bearing, in every plan)

    def side(group):
        """The bearing of a hall group's spoke."""
        return 90 * h.var.sector[group]

    def riser(home, turn):
        """The bearing a main rises on: `home` in the first plan; in a variant that bearing turned with its hall (`turn`
        quarter turns), or the nearest one APART from every main placed before it."""
        if plain:
            return home
        wish = home + 90 * turn
        for d in range(0, 181, 5):
            for b in (wish + d, wish - d):
                if all(abs((b - t + 180) % 360 - 180) >= APART for t in taken):
                    taken.append(b % 360)
                    return b % 360
        return wish % 360

    def rounded(frm, to, feet):
        """(a variant) The way from the spoke or door at a bearing to a riser at another: along the landing's outer wall,
        an eighth of a turn at a time."""
        d = (to - frm + 180) % 360 - 180
        n = 0 if plain else int(math.ceil(abs(d) / 45.0)) - 1
        return [K(frm + d * (i + 1) / (n + 1), feet, h.rland - 0.8) for i in range(n)]

    tubes = []

    def add(tid, kind, pts):
        pts = [p for p in pts if p is not None]
        if len(pts) >= 2:
            tubes.append({"id": tid, "kind": kind, "pts": pts, "r": RADIUS[kind]})

    # the Spine: the Surface Lock's shaft, the Fold station, the Intake Hall's ceiling west, the east spoke, the column at
    # 315 down to the deck-2 and deck-3 docks
    add("spine", "trachea", [[54.5, -2.5, 24.5], [54.5, -8.5, 24.5], P(46, 25, F1), P(40, 29, F1), P(38, 29, F1),
                             K(315, F1), K(315, F2), K(315, F3)])

    def W(name, feet):
        """The cells a main runs through between its hall and the column (h.mains: written where the ways are cut, in
        whichever sector the variant has the hall)."""
        return [P(x, z, feet) for (x, z) in h.mains[name]]

    # the wing stations' branches: each station -> its way to the column -> the Spine
    ways = {"hub_blood": [P(48, 42, F1), P(38, 36, F1), P(38, 29, F1), K(315, F1)],
            "hub_works": [P(48, 42, F1), P(38, 36, F1), P(38, 29, F1), K(315, F1)],
            "recovery": W("recovery", F2) + rounded(side("recovery"), 315, F2) + [K(315, F2)],
            "coil": W("coil", F3) + rounded(side("coil"), 315, F3) + [K(315, F3)],
            "sanguine": W("sanguine", F2) + rounded(side("sanguine"), 315, F2) + [K(315, F2)]}
    for s in h.stations:
        if s["name"] in ways:
            add("branch_" + s["name"], "trachea", [P(s["stand"][0], s["stand"][2], s["stand"][1])] + ways[s["name"]])
    # each main's bearing in the column: the first plan's, or turned with its hall (kc...: their quarter turns)
    kc, kg, kl, ks = (h.var.place(group, h.size)[0] for group in ("coil", "galley", "crown", "sanguine"))
    kq = (h.form("quads") or {}).get("mill_hall", 0)
    b_sap, b_water = riser(180, kg), riser(160, kg)
    b_heat, b_power, b_shaft = riser(90, kc), riser(20, kc), riser(45, kq)
    b_nerve, b_speak = riser(225, kl), riser(270, kl)

    def main(tid, kind, name, feet, frm, b, *floors, via=()):
        add(tid, kind, W(name, feet) + rounded(frm, b, feet) + [K(b, feet)] + list(via) + [K(b, f) for f in floors])

    # the Ganglion's trunk: the dais -> the Crown's spoke -> the column at 225 -> every deck
    main("ganglion", "nerve", "ganglion", F2, side("crown"), b_nerve, F1, F3)
    # the line shaft: the Mill Hall's drum -> the column at 45 -> up to deck 1
    main("line_shaft", "shaft", "line_shaft", F3, 315 + 90 * kq, b_shaft, F2, F1)
    # sap: the Galley Hall -> its spoke -> the column at 180 -> every deck
    main("sap", "sap", "sap", F3, side("galley"), b_sap, F2, F1)
    # water: the Well Hall -> the ring -> the column at 160
    main("water", "water", "water", F3, side("galley"), b_water, F2)
    # heat: the Coil Hall -> its spoke -> the Heart -> every deck
    main("heat", "heat", "heat", F3, side("coil"), b_heat, F2, F1, via=[[30.5, -26.5, 30.5]])
    # conduit: the Coil Hall -> the column at 20
    main("conduit", "power", "conduit", F3, side("coil"), b_power, F2, F1)
    # speaking veins: the Crown -> its spoke -> the column -> the halls above and below
    main("speaking", "speak", "speaking", F2, side("crown"), b_speak, F1, F3)
    # optic stalks: each Vigil below ground -> its corridor's ceiling -> the column
    for d in h.devices:
        if d["kind"] == "vigil" and d["deck"]:
            s = d["stand"]
            b = math.degrees(math.atan2(s[2] + 0.5 - AX[1], s[0] + 0.5 - AX[0])) % 360
            add("optic_" + d["id"], "optic", [P(s[0], s[2], s[1]), K(b, s[1])])
    # the chute: the Vault Hall's floor down to the Lexicon's tray
    add("chute", "trachea", [[56.5, -8.5, 10.5], [56.5, -10.5, 10.5]])
    # haem: the frame row and the orreries -> the Sanguine Hall's spoke -> the Heart
    b = riser(90, ks)
    add("haem", "haem", W("haem", F2) + rounded(side("sanguine"), b, F2) + [K(b, F2), [30.5, -25.5, 30.5]])
    if "lower_ward" in h.rooms:
        # ichor: the Lower Ward's bellows -> the Mending Hall
        add("ichor", "ichor", W("ichor", F2))
    if "mill_gallery" in h.rooms:
        # plasma: the Mill Gallery's spinnerets -> the Sanguine Hall
        add("plasma", "plasma", W("plasma", F2))
    h.tubes = tubes
    return tubes
