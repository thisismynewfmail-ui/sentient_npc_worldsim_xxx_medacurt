"""A hall's own frame: the same hall built in another sector of its deck (layout.md 10.5, the layout variants).

Every hall is written once, in the coordinates it has in the first plan (layout.md 4 - 6).  A layout variant (variants.py)
stands it elsewhere by giving its builder a view of the hive in place of the hive itself:

    v = h.at(k, dx, dz)        k quarter turns round the column's axis (30.0, 30.0), then dx, dz cells along x and z

Whatever the builder asks of the view - a carve, a block, a rail, a stair run, a belt, a device with its parts, slot
cells, footprint and paths - lands in the plan turned exactly as a hive is turned in the world (blueprint.rotate_xz and
rotate_meta, the stamp's own rule; for a device's fields devices.SPEC_*, the records').  Nothing is ever mirrored: a
device, its model and the way people come to it stay what they are in the first plan.  Reading goes the other way:
room_box() answers in the hall's own coordinates.

The hive itself (build.Hive2) answers the same calls untouched - h.at() without a turn or a shift is h - so a hall built
through `h` is built as it always was.
"""
from ...build.blueprint import rotate_meta
from ...world import blocks as B

LAST = 59                                     # the core's last cell: a quarter turn takes the cell (x, z) to (LAST - z, x)
# the fields of a device's spec that hold places, as devices.SPEC_CELL / SPEC_CELLS / SPEC_POINT / SPEC_MAP move them to the
# world (`sc` and `fp` apart; tests/test_hive_gen2.py keeps the two lists the same)
CELL_KEYS = ("hub", "hang", "spire", "gut", "mask_seat", "chute", "console3", "drum", "pile")
CELLS_KEYS = ("path", "walk", "shaft", "racks")
POINT_KEYS = ("wheel", "peal")
MAP_KEYS = ("gates",)


def turn_cell(x, z, k):
    """A cell after k quarter turns round the column's axis (blueprint.rotate_xz of the 60 x 60 core)."""
    k &= 3
    if k == 0:
        return x, z
    if k == 1:
        return LAST - z, x
    if k == 2:
        return LAST - x, LAST - z
    return z, LAST - x


def turn_point(x, z, k):
    """A real point after k quarter turns (a cell's centre is (x + 0.5, z + 0.5))."""
    X, Z = turn_cell(x - 0.5, z - 0.5, k)
    return X + 0.5, Z + 0.5


def turn_vec(dx, dz, k):
    k &= 3
    if k == 0:
        return dx, dz
    if k == 1:
        return -dz, dx
    if k == 2:
        return -dx, -dz
    return dz, -dx


def turn_meta(bid, meta, k):
    """A block's meta in a turned hall: the stamp's rule for a turned hive (a pipe's axis, a stair's or a belt's facing)."""
    return rotate_meta(bid, meta, k & 3)


def part_meta(name, meta, k):
    """The same for a device's part, given by its block's name (the registry may not have a kind's block yet: an anchor and
    a socket carry a facing)."""
    d = B.BY_NAME.get(name)
    if d is not None:
        return rotate_meta(d["id"], meta, k & 3)
    if name.startswith("hdev_") or name == "hollow_socket":
        return (meta & ~3) | (((meta & 3) + k) & 3)
    return meta


class Turned:
    """The hive seen from a hall's own frame: k quarter turns, then a shift (dx, dz) in the plan's cells."""

    __slots__ = ("h", "k", "dx", "dz")

    def __init__(self, h, k, dx=0, dz=0):
        self.h, self.k, self.dx, self.dz = h, k & 3, dx, dz

    # ------------------------------------------------------------------------------------------------ the frame
    def at(self, k=0, dx=0, dz=0):
        """A frame inside this one (its shift in this frame's cells)."""
        X, Z = turn_vec(dx, dz, self.k)
        return self.h.at(self.k + k, self.dx + X, self.dz + Z)

    def cell(self, x, z):
        X, Z = turn_cell(x, z, self.k)
        return X + self.dx, Z + self.dz

    def cells(self, *xz):
        return [self.cell(x, z) for (x, z) in xz]

    def shift(self):
        """The frame's shift in its own coordinates."""
        return turn_vec(self.dx, self.dz, -self.k)

    def cell3(self, c):
        """[x, y, z] of a cell, in the plan."""
        X, Z = self.cell(c[0], c[2])
        return [X, c[1], Z]

    def point(self, x, z):
        X, Z = turn_point(x, z, self.k)
        return X + self.dx, Z + self.dz

    def face(self, f):
        return (f + self.k) & 3

    def box6(self, b):
        """A box [x0, y0, z0, x1, y1, z1] in the plan, its corners in order again."""
        X0, Z0 = self.cell(b[0], b[2])
        X1, Z1 = self.cell(b[3], b[5])
        return [min(X0, X1), min(b[1], b[4]), min(Z0, Z1), max(X0, X1), max(b[1], b[4]), max(Z0, Z1)]

    def own(self, X, Z):
        """The hall's own cell of a plan's cell."""
        return turn_cell(X - self.dx, Z - self.dz, -self.k)

    def along(self, X, Z, dx):
        """The hall's own coordinate along the wall at the plan's cell (X, Z) whose normal is x (dx) or z: what its ribs
        are counted by, so they stand where they do in the first plan, between the same devices."""
        x, z = self.own(X, Z)
        return z if bool(dx) != bool(self.k & 1) else x

    # ------------------------------------------------------------------------------------------------ reading
    @property
    def size(self):
        return self.h.size

    @property
    def doctrine(self):
        return self.h.doctrine

    @property
    def strict(self):
        return self.h.strict

    def n(self, kind):
        return self.h.n(kind)

    def capn(self, kind):
        return self.h.capn(kind)

    def form(self, key, default=None):
        return self.h.form(key, default)

    def is_air(self, x, y, z):
        X, Z = self.cell(x, z)
        return self.h.is_air(X, y, Z)

    def block(self, x, y, z):
        X, Z = self.cell(x, z)
        return self.h.block(X, y, Z)

    def room_box(self, name):
        """A room's box in the hall's own coordinates."""
        b = self.h.room_box(name)
        (x0, z0), (x1, z1) = self.own(b[0], b[2]), self.own(b[3], b[5])
        return [min(x0, x1), b[1], min(z0, z1), max(x0, x1), b[4], max(z0, z1)]

    # ------------------------------------------------------------------------------------------------ writing
    def set(self, x, y, z, bid, meta=0):
        X, Z = self.cell(x, z)
        self.h.set(X, y, Z, bid, turn_meta(bid, meta, self.k))

    def set_undef(self, x, y, z, bid, meta=0):
        X, Z = self.cell(x, z)
        self.h.set_undef(X, y, Z, bid, turn_meta(bid, meta, self.k))

    def chest(self, x, y, z, bid, meta=0):
        X, Z = self.cell(x, z)
        self.h.chest(X, y, Z, bid, turn_meta(bid, meta, self.k))

    def reserve(self, *cells):
        self.h.reserve(*[tuple(self.cell3(c)) for c in cells])

    def rail(self, x, y, z, high=1):
        X, Z = self.cell(x, z)
        self.h.rail(X, y, Z, high=high)

    def run(self, cells, yt, f_up, carve=True):
        self.h.run([[self.cell(x, z) for (x, z) in row] for row in cells], yt, self.face(f_up), carve=carve)

    def door(self, x, y, z, f):
        X, Z = self.cell(x, z)
        self.h.door(X, y, Z, self.face(f))

    def carve_spans(self, name, spans, centre=None, **kw):
        return self.h.carve_spans(name, {self.cell(x, z): yy for (x, z), yy in spans.items()},
                                  centre=self.point(*centre) if centre else None, own=self, **kw)

    def room(self, name, deck, kind, bx):
        self.h.room(name, deck, kind, bx=self.box6(bx))

    def belt(self, lid, deck, cells, gullet):
        self.h.belt(lid, deck, [self.cell3(c) + [self.face(c[3])] for c in cells], self.cell3(gullet))

    def gullet_at(self, gid, deck, a, s, dock):
        self.h.gullet_at(gid, deck, self.cell3(a), self.cell3(s), self.cell3(dock))

    def console(self, cell, dev, stand):
        self.h.console(self.cell3(cell), dev, self.cell3(stand))

    def pen(self, x0, z0, x1, z1, y, door, f, surface, room):
        (X0, Z0), (X1, Z1) = self.cell(x0, z0), self.cell(x1, z1)
        self.h.pen(min(X0, X1), min(Z0, Z1), max(X0, X1), max(Z0, Z1), y, tuple(self.cell3(door)), self.face(f), surface, room)

    # ------------------------------------------------------------------------------------------------ devices
    def part(self, p):
        X, Z = self.cell(p[0], p[2])
        return (X, p[1], Z, p[3], part_meta(p[3], int(p[4]), self.k))

    def dev(self, kind, a, f, stand, room, deck, sc=None, fp=None, parts=(), built=True, **extra):
        c3 = self.cell3
        for key in CELL_KEYS:
            if extra.get(key) is not None:
                extra[key] = c3(extra[key])
        for key in CELLS_KEYS:
            if extra.get(key) is not None:
                extra[key] = [c3(c) for c in extra[key]]
        for key in POINT_KEYS:
            if extra.get(key) is not None:
                c = extra[key]
                X, Z = self.point(c[0], c[2])
                extra[key] = [X, c[1], Z] + list(c[3:])
        for key in MAP_KEYS:
            if extra.get(key) is not None:
                extra[key] = {n: c3(c) for n, c in extra[key].items()}
        return self.h.dev(kind, c3(a), self.face(f), c3(stand), room, deck,
                          sc=None if sc is None else [c3(c) + [self.face(q) for q in c[3:4]] for c in sc],
                          fp=None if fp is None else self.box6(fp), parts=[self.part(p) for p in parts], built=built, **extra)

    def foot(self, x, y, z, axis):
        """A bed's foot bar (build.Hive2.foot): the part in the hall's own coordinates, as dev() takes it."""
        self.set_undef(x, y - 2, z, B.HOLLOW_DECK)
        return (x, y - 1, z, "hollow_conduit", axis)

    def add_part(self, spec, part):
        self.h.add_part(spec, self.part(part))

    def shell(self, deck, hall, a, f, stand, cells):
        return self.h.shell(deck, hall, tuple(self.cell3(a)), self.face(f), tuple(self.cell3(stand)),
                            [self.cell3(c) for c in cells])
