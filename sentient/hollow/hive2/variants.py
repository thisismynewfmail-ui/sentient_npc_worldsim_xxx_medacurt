"""Which factory a hive is: the layout variants (layout.md 10.5).

Two hives of one size and doctrine were once the same factory cell for cell.  A variant chooses, from a fixed table whose
every entry is proved in every size (tests/test_hive_gen2.py --variants all),

    d2, d3    which hall stands in which sector of decks 2 and 3 (east, south, west, north of the column)
    forms     which of its proved forms a hall takes: where its side rooms open, which way round they lie, an arcade...

and never touches the skeleton: the column, the stair towers, the spokes and the Long Throat stay, every hall keeps its
name, its devices, its belts and its place in the flow, so nobody who has learnt one hive is ever lost in the next - and
yet has to learn it anew.

A hall is only ever turned and moved, never mirrored (turn.py).  What a sector asks of a hall it was not drawn for - a
step along to clear the South-East Tower, side rooms where the land leaves room for them - is written here once (SHIFT,
ROOM_FOR) and holds for every variant.

variant_of(seed) is part of the save format: a hive's record holds its seed and not its variant, so the table's order,
its length and SALT never change once a hive has been founded with them.
"""
from ...core.rng import hash64

E, S, W, N = 0, 1, 2, 3                       # the sectors, clockwise: a quarter turn of a deck takes each to the next
# the hall groups by their letter in an arrangement, and the arrangement they were drawn in (E, S, W, N)
GROUPS2 = {"S": "sanguine", "R": "recovery", "W": "warm", "C": "crown"}
GROUPS3 = {"C": "coil", "N": "sleep", "G": "galley", "L": "loom"}
HOME2, HOME3 = "SRWC", "CNGL"
SALT = "hollow2:variant"
# The first plan is no hive a player can find.  A few faults of its own stand in it that no variant has (inner seal-doors one
# can walk round, a passage that stops a cell short of the next, a bed's foot over a vault's open air), and it stays byte for
# byte what it is because the suites' pins stand on it.  These seeds alone are the first plan: the pinned counts, the recorded
# plans and the tuned runs of the test suites were made with them (1234: test_hive_gen2, test_hollow_route, test_hollow_site2,
# the tours; 77: test_hive_gen2's second seed, the plan recorded in test_hollow_decks; 7: tests/data/plan_meta_small.json, the
# stand-in hive's plan; 3: the game days of test_hollow_ground).  A suite that pins the first plan's places from another seed
# adds it here
PINNED = (1234, 77, 7, 3)

# (group, sector) -> size -> (dx, dz): what a hall is moved by after its turn, in the plan's cells.  East: a hall whose
# floor comes nearer the core than x 66 ends at z 42, so that the South-East Tower's corridor (z 44..48) stays behind its
# seal-door; the Crown stands off the Long Throat, so that its own seal-door is the only way in.  The Sanguine Hall lies so
# that its spoke opens past the last orrery, the Recovery Wing so that it opens on a tree.
_ALL = ("small", "medium", "large")
SHIFT = {
    ("sanguine", E): {"medium": (0, -2), "large": (0, -8)},
    ("sanguine", W): {"medium": (0, 2), "large": (0, 8)},
    ("sanguine", N): {"medium": (-2, 0), "large": (-8, 0)},
    ("recovery", E): dict.fromkeys(_ALL, (0, -14)),
    ("crown", E): {"small": (4, 0), "medium": (3, 0), "large": (3, 0)},
    ("crown", W): {"small": (-4, 0), "medium": (-3, 0), "large": (-3, 0)},
    ("crown", S): {"medium": (0, 3), "large": (0, 3)},
    ("crown", N): {"small": (0, -4)},
    ("coil", E): {"medium": (0, -1), "large": (0, -1)},
    ("loom", E): {"medium": (2, 0), "large": (2, 0)},
    ("loom", S): {"small": (0, -2)},
    ("galley", E): dict.fromkeys(_ALL, (0, -11)),
    ("sleep", E): dict.fromkeys(_ALL, (0, -11)),
}


# the forms a hall may take beside the first plan's own (deck1, deck2, deck3, spots and common build them)
FORMS = {
    "wing": ("over",),                        # deck 1's west wing half round: the racks south of its corridor, the pens north
    "keepers": ("paddock",),                  # the Keepers' Hall behind the Paddock, not on the west strip
    "gallery": ("north",),                    # (a small hive) its one Shelf Ward gallery north of the Bell-Well
    "sanguine": ("behind", "over", "ends"),   # its side rooms behind the keepers' lane, there changed over, or at its ends
    "recovery": ("arcade",),                  # the Recovery Wing in bays under an arcade, one a tree
    "warm": ("far", "south", "north"),        # the Root Hall at the gallery's far end, or through one of its long walls
    "crown": ("over",),                       # the Cognition Vault and the Murmur alcoves changed over
    "coil": ("narrow",),                      # five cells less across: the strings closer to the wheels
    "loom": ("over",),                        # the Atelier of Hands and the Wrights' Studio changed over
    "galley": ("over",),                      # the Galley and the Well Hall changed over
    "sleep": ("over",),                       # the Night Ward and the Deep Rock changed over
}                                             # (and "meander": {deck: the diagonal its Long Throat winds on}, "quads")

# (group, sector) -> size -> the forms a place has room for (None: the first plan's); a variant that wishes another there takes
# the first of them.  What is not listed has room for all.
_BIG = ("medium", "large")
ROOM_FOR = {
    ("sanguine", N): dict.fromkeys(_BIG, ("ends",)),              # none behind the keepers' lane before the plan's edge
    ("sanguine", W): dict.fromkeys(_BIG, ("behind", "over")),     # (the West Tower stands where the Mending Hall would)
    ("warm", N): dict.fromkeys(_BIG, ("south", "north")),         # none at the gallery's far end
    ("warm", E): {"medium": ("far", "south"), "large": ("south",)},      # (the South-East Tower to its north door's side)
    ("crown", E): dict.fromkeys(_ALL, (None,)),                   # (the South-East Tower again)
    ("coil", N): dict.fromkeys(_BIG, ("narrow",)),
    ("loom", S): {"small": ("over",)},
    ("galley", E): dict.fromkeys(_ALL, (None,)),
}


class Variant:
    """One entry of the table: the two arrangements and the forms its halls take."""

    __slots__ = ("d2", "d3", "forms", "sector", "plain")

    def __init__(self, d2=HOME2, d3=HOME3, **forms):
        self.d2, self.d3, self.forms = d2, d3, forms
        self.sector = {GROUPS2[c]: i for i, c in enumerate(d2)}
        self.sector.update({GROUPS3[c]: i for i, c in enumerate(d3)})
        self.plain = d2 == HOME2 and d3 == HOME3 and not forms      # (the first plan: no turn, no shift, no form at all)

    def place(self, group, size):
        """(quarter turns, dx, dz) of a hall group in this variant."""
        if self.plain:
            return 0, 0, 0
        s = self.sector[group]
        home = HOME2.index(next(c for c, g in GROUPS2.items() if g == group)) if group in GROUPS2.values() else \
            HOME3.index(next(c for c, g in GROUPS3.items() if g == group))
        dx, dz = SHIFT.get((group, s), {}).get(size, (0, 0))
        return (s - home) & 3, dx, dz

    def form(self, key, size, default=None):
        """The form `key` takes (a hall's; "screen", "meander", "quads", "wing", "keepers", "gallery"); `default`: the first
        plan's."""
        if self.plain:
            return default
        if key == "screen":                   # where the Crown has no room to stand off the Long Throat: a choir screen
            return self.sector["crown"] == (S if size == "small" else N)
        wish = self.forms.get(key, default)
        room = ROOM_FOR.get((key, self.sector.get(key)), {}).get(size)
        return wish if room is None or wish in room else room[0]


# the inner quadrants of deck 3 (the fourth holds the West Tower): the quarter turns of the rooms that leave their own
_Q = {"mill_hall": {"NE": 0, "SE": 1, "NW": 3},
      "gut_annex": {"SE": 0, "NW": 2, "NE": 3},
      "quarters_d3": {"NW": 0, "NE": 1, "SE": 2}}
NE, NW, SW = 315, 225, 135                    # the diagonals a Long Throat may meander on (the fourth is the tower's way)


def _quads(mill, gut, quarters):
    return {r: _Q[r][q] for r, q in (("mill_hall", mill), ("gut_annex", gut), ("quarters_d3", quarters)) if _Q[r][q]}


# Every entry a composition of its own: deck 2 and deck 3 (east, south, west, north), then the forms of deck 1 (the west
# wing, the Keepers' Hall, a small hive's gallery), of deck 2, of deck 3, and the arcs of the Long Throats.
TABLE = (
    Variant(),                                # 0: the first plan, cell for cell
    # 1: east and west changed over on both decks: the Sanguine Hall and the coil lie in the west
    Variant("WRSC", "GNCL", wing="over", gallery="north", sleep="over", meander={2: NE}, quads=_quads("SE", "NE", "NW")),
    # 2: north and south changed over on both: the Cantor's dome in the south, the sleepers in the north
    Variant("SCWR", "CLGN", keepers="paddock", gallery="north", sanguine="over", crown="over", warm="north",
            recovery="arcade", coil="narrow", galley="over", meander={3: SW}, quads=_quads("NW", "SE", "NE")),
    # 3: both decks half round the column
    Variant("WCSR", "GLCN", wing="over", keepers="paddock", warm="south", sanguine="over", loom="over", coil="narrow",
            sleep="over", meander={2: NW, 3: NE}, quads=_quads("SE", "NW", "NE")),
    # 4: east and north changed over on both: the gems' hall and the coil lie in the north
    Variant("CRWS", "LNGC", gallery="north", recovery="arcade", warm="south", meander={3: NW}, quads=_quads("NE", "NW", "SE")),
    # 5: three halls of each deck moved one on round the column, recovery and sleep still in the south
    Variant("WRCS", "GNLC", wing="over", crown="over", sleep="over", loom="over", meander={2: SW}),
    # 6: deck 2's west and north changed over, all four halls of deck 3 moved
    Variant("SRCW", "GLNC", keepers="paddock", sanguine="ends", recovery="arcade", warm="north", meander={2: NW},
            quads=_quads("NW", "NE", "SE")),
    # 7: three halls of each deck moved, recovery still in the south and the Galley in the west
    Variant("CRSW", "NLGC", wing="over", keepers="paddock", gallery="north", loom="over", galley="over", meander={3: NE},
            quads=_quads("SE", "NW", "NE")),
    # 8: all four halls of deck 2 moved, over a deck 3 with its north and south changed over
    Variant("WCRS", "CLGN", keepers="paddock", gallery="north", warm="south", crown="over", recovery="arcade", loom="over",
            sleep="over", meander={2: NE, 3: NW}, quads=_quads("SE", "NE", "NW")),
    # 9: deck 2 moved on round the Sanguine Hall, over a deck 3 with its east and north changed over
    Variant("SCRW", "LNGC", wing="over", loom="over", sleep="over", galley="over", meander={3: SW},
            quads=_quads("NE", "NW", "SE")),
    # 10: all four halls of deck 2 moved, over a deck 3 with its east and west changed over
    Variant("RCSW", "GNCL", wing="over", gallery="north", recovery="arcade", sanguine="over", warm="north", coil="narrow",
            loom="over", meander={2: SW, 3: NE}, quads=_quads("NW", "SE", "NE")),
    # 11: the same three halls moved on both decks, the west as it was
    Variant("RCWS", "NLGC", keepers="paddock", gallery="north", crown="over", sleep="over", meander={3: NW},
            quads=_quads("NW", "NE", "SE")),
    # 12: deck 2 of 1 over deck 3 of 6
    Variant("WRSC", "GLNC", wing="over", keepers="paddock", warm="south", recovery="arcade", sanguine="over", crown="over",
            loom="over", sleep="over", meander={2: NW}),
    # 13: deck 2 of 2 over deck 3 of 5
    Variant("SCWR", "GNLC", keepers="paddock", gallery="north", warm="south", meander={2: NE, 3: SW},
            quads=_quads("SE", "NW", "NE")),
    # 14: deck 2 of 6 over a deck 3 half round the column
    Variant("SRCW", "GLCN", wing="over", sanguine="over", crown="over", meander={3: NW}, quads=_quads("NW", "SE", "NE")),
    # 15: deck 2 half round the column over the first plan's deck 3
    Variant("WCSR", "CNGL", keepers="paddock", crown="over", recovery="arcade", coil="narrow", sleep="over", galley="over",
            loom="over", meander={2: SW, 3: SW}, quads=_quads("NW", "NE", "SE")),
)


def variant_of(seed):
    """The variant a hive of this seed is built as (pure; a save holds the seed alone): 1 to 15, the first plan for none but
    the suites' own seeds."""
    seed = int(seed)
    return 0 if seed in PINNED else 1 + int(hash64(SALT, seed) % (len(TABLE) - 1))
