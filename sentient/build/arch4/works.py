"""The rooms where machines are made, sold, used up and taken apart (docs/generation4.md, docs/kit.md "the lines").

What the furnisher put down first - the cradle, the bins of limbs, racks and pods, the press - stays where it is: those are what the
androids' own systems use (sentient/androids/works.py).  Round it goes the rest of the place: a line down the middle of the floor
with arms over it, shells on hooks under the ceiling, tables with somebody open on them, faces on the wall that look round.  Every
piece goes through the furnisher's flood fill, or hangs over people's heads: there is always a way past.
"""
from ...world import blocks as B, kit as K

NEIGH = ((0, -1), (1, 0), (0, 1), (-1, 0))
CARGO = {c: i for i, c in enumerate(K.CARGO)}


def GOOD_(name):                                               # noqa: N802
    return K.GOODS.index(name) if name in K.GOODS else 0


LOAD = {c: i for i, c in enumerate(K.LOADS)}
# what comes down the line of an ordinary factory: (part of the archetype's id, cargo, what hangs from the rail over it)
MADE = (("brew", "bottles", None), ("distill", "bottles", None), ("bak", "loaves", None), ("mill", "parcels", None), ("weav", "cloth", None), ("textile", "cloth", None), ("cann", "tins", None),
        ("butch", "meat", "side_of_beef"), ("slaughter", "meat", "side_of_beef"), ("foundry", "ore", "engine_part"), ("smelt", "ore", "engine_part"), ("print", "books", None), ("salvage", "ore", "engine_part"),
        ("gas", None, None), ("power", None, None))


# ================================================================================================ where a line can stand
def _open(r, x, z):
    return (x, z) in r.cells and r.plan.free(x, z) and not r.get(x, r.y + 1, z) and (x, z) not in r.stairs


def _way(r, x, z):
    v = r.get(x, r.y + 1, z)
    return (x, z) in r.cells and r.plan.walk(x, z) and (not v or B.FLAT[v])


def run(r, lo, hi, wall=False, high=1):
    """A straight run of open floor with a way past it on either side (wall: along a wall, a way past it on the other):
    ([cells], facing) from the pieces' own left end to their right, or None."""
    out = []
    xs, zs = [c[0] for c in r.cells], [c[1] for c in r.cells]
    mid = ((min(xs) + max(xs)) / 2.0, (min(zs) + max(zs)) / 2.0)
    for ax in (0, 1):
        rows = {}
        for (x, z) in r.cells:
            rows.setdefault(z if ax == 0 else x, []).append(x if ax == 0 else z)
        for k, us in rows.items():
            def cell(u, s=0, k=k):
                return (u, k + s) if ax == 0 else (k + s, u)
            ok = []
            for u in sorted(us):
                c = cell(u)
                if not _open(r, *c) or any(r.get(c[0], r.y + h, c[1]) for h in range(2, high + 1)):
                    continue
                a, b = cell(u, -1), cell(u, 1)
                if wall:
                    good = (a not in r.cells and _way(r, *b)) or (b not in r.cells and _way(r, *a))
                else:
                    good = _way(r, *a) and _way(r, *b)
                if good:
                    ok.append(u)
            i = 0
            while i < len(ok):
                j = i
                while j + 1 < len(ok) and ok[j + 1] == ok[j] + 1:
                    j += 1
                n = j - i + 1
                if n >= lo:
                    m = min(n, hi)
                    s = ok[i] + (n - m) // 2
                    cells = [cell(u) for u in range(s, s + m)]
                    off = abs(k + 0.5 - (mid[1] if ax == 0 else mid[0]))
                    out.append((m * 2.0 - off * (0.0 if wall else 0.6) + r.rng.random() * 0.8, cells, ax))
                i = j + 1
    out.sort(key=lambda q: -q[0])
    before = r.plan.reach()
    for _, cells, f in out[:10]:
        if r.eng._fits(r.plan, before, cells):
            return cells, f
    return None


def _down(r, x, z, kind, f, v=None):
    r.plan.mark(x, z, "used")
    r.set(x, r.y + 1, z, kind, f, v)


def _facing(a, b):
    """The facing of a piece at a whose front looks at b."""
    d = (b[0] - a[0], b[1] - a[1])
    return NEIGH.index(d) if d in NEIGH else 0


def production(r, cargo, first=None, last=None, lo=5, hi=14, arms=True):
    """A conveyor down the room: out of one machine, under the arms, into the other.  The cells of it, or None."""
    got = run(r, lo, hi, high=2) or run(r, max(4, lo - 1), hi, wall=True, high=2)
    if got is None:
        return None
    cells, f = got
    a, b = 0, len(cells)
    if first:
        _down(r, cells[0][0], cells[0][1], first, f)
        a = 1
    if last:
        _down(r, cells[-1][0], cells[-1][1], last, f)
        b -= 1
    for c in cells[a:b]:
        _down(r, c[0], c[1], "belt", f, CARGO.get(cargo, 0))
    if arms:
        before = r.plan.reach()
        for i in range(a + 1, b - 1, 3):
            x, z = cells[i]
            sides = [(x + dx, z + dz) for dx, dz in NEIGH if (x + dx, z + dz) not in cells]
            r.rng.shuffle(sides)
            for c in sides:
                if _open(r, *c) and not r.get(c[0], r.y + 2, c[1]) and r.eng._fits(r.plan, before, [c]):
                    _down(r, c[0], c[1], "work_arm", _facing(c, (x, z)))
                    before = r.plan.reach()
                    break
    return cells


def overhead(r, kind, v, lo=4, hi=16, off=1, every=1, blank=0):
    """The longest line under the ceiling, `off` blocks from a wall: hung with v at every so many hooks."""
    best = None
    xs, zs = [c[0] for c in r.cells], [c[1] for c in r.cells]
    for ax in (0, 1):
        lim = (min(zs), max(zs)) if ax == 0 else (min(xs), max(xs))
        for k in {lim[0] + off, lim[1] - off}:
            us = [u for u in range(min(xs) if ax == 0 else min(zs), (max(xs) if ax == 0 else max(zs)) + 1)]
            i = 0
            while i < len(us):
                j = i
                while j < len(us) and ((us[j], k) if ax == 0 else (k, us[j])) in r.cells and r.ceiling_free(*((us[j], k) if ax == 0 else (k, us[j])), 3):
                    j += 1
                n = min(j - i, hi)
                if n >= lo and (best is None or n + r.rng.random() > best[0]):
                    best = (n, [((us[q], k) if ax == 0 else (k, us[q])) for q in range(i, i + n)], ax)
                i = j + 1
    if best is None:
        return 0
    for i, (x, z) in enumerate(best[1]):
        r.set(x, r.y + 3, z, kind, best[2], v if i % every == 0 else blank)
    return len(best[1])


def panel(r, kind, lo, hi, hs=(2, 3), n=1, v=None):
    """A piece of wall covered with one thing: lo to hi blocks along it, at each of the heights."""
    rows = {}
    for (x, z, f) in r.walls:
        dx, dz = NEIGH[f]
        if (x, z) in r.stairs or any(r.get(x, r.y + h, z) or not r.solid(x + dx, r.y + h, z + dz) for h in hs):
            continue
        under = r.get(x, r.y + min(hs) - 1, z)
        if under and B.TALL[under] or any(B.SHAPE[r.get(x + dx, yy, z + dz)] == "door" for yy in (r.y + 1, r.y + 2)):
            continue
        rows.setdefault((f, z if f in (0, 2) else x), []).append(x if f in (0, 2) else z)
    runs = []
    for (f, k), us in rows.items():
        us.sort()
        i = 0
        while i < len(us):
            j = i
            while j + 1 < len(us) and us[j + 1] == us[j] + 1:
                j += 1
            if j - i + 1 >= lo:
                runs.append((min(hi, j - i + 1) + r.rng.random(), f, k, us[i:j + 1]))
            i = j + 1
    runs.sort(key=lambda q: -q[0])
    done = 0
    for _, f, k, us in runs[:n]:
        m = min(hi, len(us))
        s = r.rng.randrange(len(us) - m + 1)
        for u in us[s:s + m]:
            x, z = (u, k) if f in (0, 2) else (k, u)
            for h in hs:
                r.set(x, r.y + h, z, kind, (f + 2) & 3, v)
        done += 1
    return done


def theatre(r, over=True):
    """A table with somebody on it, the engine over it, the drain beside it."""
    got = run(r, 2, 2)
    if got is None:
        return False
    cells, f = got
    for c in cells:
        _down(r, c[0], c[1], "opened_shell", f)
    if over and r.ceiling_free(cells[0][0], cells[0][1], 3):
        r.set(cells[0][0], r.y + 3, cells[0][1], "dissector", f)
    dx, dz = (0, -1) if f == 0 else (1, 0)
    for c in cells:
        x, z = c[0] + dx, c[1] + dz
        if _way(r, x, z) and not r.get(x, r.y + 1, z) and r.solid(x, r.y, z):
            r.set(x, r.y + 1, z, "floor_drain", 0)
    r.stand("drip_stand", 1)
    return True


# what stands about in the middle of a large room, piece by piece: (dx, dz, kind, facing, variant or None)
def _round(table, seat, n=4):
    return [(0, 0, table, 0, None)] + [(-dx, -dz, seat, f, None) for f, (dx, dz) in list(enumerate(NEIGH))[:n]]


CLUSTERS = {
    "sofas": [(0, 0, "low_table", 0, None), (-1, 1, "sofa", 0, None), (0, 1, "sofa", 0, None), (1, 1, "sofa", 0, None), (-1, -1, "sofa", 2, None), (0, -1, "sofa", 2, None), (1, -1, "sofa", 2, None)],
    "chairs": [(0, 0, "side_table", 0, None), (-1, 0, "armchair", 1, None), (1, 0, "armchair", 3, None)],
    "green": [(0, 0, "tall_plant", 0, None), (-1, 0, "flower_tub", 0, 6), (1, 0, "flower_tub", 0, 6)],
    "benches": [(-1, 0, "bench", 0, None), (0, 0, "bench", 0, None), (1, 0, "bench", 0, None), (-1, 1, "bench", 2, None), (0, 1, "bench", 2, None), (1, 1, "bench", 2, None)],
    "table": _round("table", "chair"), "round": _round("round_table", "chair", 4), "cloth": _round("cloth_table", "chair", 4),
    "desks": [(0, 0, "desk", 0, None), (1, 0, "desk", 0, None), (0, -1, "office_chair", 2, None), (1, -1, "office_chair", 2, None), (0, 1, "desk", 2, None), (1, 1, "desk", 2, None), (0, 2, "office_chair", 0, None),
              (1, 2, "office_chair", 0, None)],
    "shelves": [(-1, 0, "bookcase", 0, None), (0, 0, "bookcase", 0, None), (1, 0, "bookcase", 0, None), (-1, 1, "bookcase", 2, None), (0, 1, "bookcase", 2, None), (1, 1, "bookcase", 2, None)],
    "case": [(0, 0, "glass_case", 0, None), (1, 0, "glass_case", 0, None)], "figure": [(0, 0, "monument", 0, None)], "bust": [(0, 0, "bust", 0, None)],
    "crates": [(0, 0, "crate", 0, None), (1, 0, "crate", 0, None), (0, 1, "cask", 0, None)], "goods": [(0, 0, "display_shelf", 0, GOOD_("jars")), (1, 0, "display_shelf", 0, GOOD_("cloth"))],
}
ABOUT = {"lobby": ("sofas", "green", "chairs", "figure", "benches"), "waiting": ("benches", "benches", "green"), "lounge": ("sofas", "chairs", "round", "green"), "office": ("desks", "desks", "green"),
         "archive": ("shelves",), "library": ("shelves", "shelves", "table"), "lecture": ("benches",), "restaurant": ("cloth", "round", "cloth"), "bakery_shop": ("round",), "salon": ("chairs", "round"),
         "gallery": ("case", "bust", "case", "figure", "benches"), "studio": ("desks", "table"), "boardroom": ("table",), "platform": ("benches",), "market": ("goods", "crates"), "pantry": ("crates",),
         "chamber": ("sofas", "bust"), "gym": ("crates",), "lab": ("desks",), "control": ("desks",), "ballroom": ("green",), "throne": ("green",), "dormitory": ("chairs",), "chapel": ("benches",), "server": (),
         "briefing": ("table", "benches"), "android_showroom": ("green", "sofas")}


def about(r, step=5):
    """The middle of a large room lived in: groups of things a few paces apart, a way through between them everywhere."""
    names = ABOUT.get(r.name)
    if not names or r.area < 70:
        return 0
    before, done = r.plan.reach(), 0
    ox, oz = r.rng.randrange(step), r.rng.randrange(step)
    for (x, z) in sorted(r.cells):
        if x % step != ox or z % step != oz:
            continue
        for turn in r.rng.sample(range(4), 2):
            put = []
            for (dx, dz, kind, f, v) in CLUSTERS[names[(done + r.rng.randrange(2)) % len(names)]]:
                for _ in range(turn):
                    dx, dz = -dz, dx
                put.append((x + dx, z + dz, kind, (f + turn) & 3, v))
            cells = [(q[0], q[1]) for q in put]
            if not all(_open(r, *c) and not r.get(c[0], r.y + 2, c[1]) for c in cells) or not all(any(_way(r, c[0] + dx, c[1] + dz) for dx, dz in NEIGH) for c in cells):
                continue
            if any((c[0] + dx, c[1] + dz) not in r.cells for c in cells for dx, dz in NEIGH) or not r.eng._fits(r.plan, before, cells):
                continue
            for (a, c, kind, f, v) in put:
                _down(r, a, c, kind, f, v)
            before = r.plan.reach()
            done += 1
            break
    return done


def cables(r, n):
    for _ in range(n):
        c = [q for q in sorted(r.cells) if r.ceiling_free(q[0], q[1], 3)]
        if not c:
            return
        x, z = c[r.rng.randrange(len(c))]
        dx, dz = r.rng.choice(((1, 0), (0, 1)))
        for k in range(r.rng.randrange(2, 5)):
            q = (x + dx * k, z + dz * k)
            if q not in r.cells or not r.ceiling_free(q[0], q[1], 3):
                break
            r.set(q[0], r.y + 3, q[1], "cable_mass", 0)


def on_tables(r, kinds, p=0.6):
    for (x, z, bid, f) in r.tops():
        if r.rng.random() < p:
            r.set(x, r.y + 2, z, r.rng.choice(kinds), f)


# ================================================================================================ the rooms
def works(r, t, st, modern):
    """Where they are made.  It is loud, and everybody in it is very careful not to hum."""
    big = r.area >= 70
    production(r, "torsos" if r.rng.random() < 0.6 else "heads", "stamping_press", "reclaimer" if r.rng.random() < 0.4 else "stamping_press", hi=16)
    if big:
        theatre(r)
    overhead(r, "hook_line", LOAD["shell"], every=2, hi=18)
    r.stand("shell_frame", 1 + big)
    r.stand("nerve_loom", 1)
    r.stand("nerve_coil", 1 if modern else 0)
    r.stand("hand_crate", 1 + big)
    r.stand("hide_rack", 1)
    r.stand("workbench", 1)
    panel(r, "face_wall", 2, 4)
    panel(r, "mouth_wall", 1, 2)
    r.hang("limb_rail", 3, n=2)
    r.hang("tally_board", 2, n=1)
    r.hang("gauges", 2, n=1)
    r.hang("watcher", 3, n=1)
    r.hang("alarm_lamp", 3, n=1 + big)
    cables(r, 1 + r.area // 45)
    on_tables(r, ("eye_tray", "instrument_tray"))


def yard(r, t, st, modern):
    """Where they end.  What can be used again is sorted; the rest goes in at the top."""
    big = r.area >= 70
    production(r, "limbs" if r.rng.random() < 0.5 else "torsos", None, "shredder", hi=12, arms=False)
    if big:
        theatre(r, over=modern)
    r.stand("reclaimer", 1)
    overhead(r, "hook_line", LOAD["shell"], every=3, hi=14, blank=LOAD["android_arm"])
    r.stand("part_heap", 2 + big)
    r.stand("hide_rack", 1)
    r.stand("shell_frame", 1)
    r.stand("hand_crate", 1 + big)
    r.stand("husk_pod", 1 if st == "works" or r.rng.random() < 0.5 else 0)
    panel(r, "face_wall", 2, 3, n=1)
    r.hang("limb_rail", 3, n=3)
    r.hang("limb_rail", 2, n=1)
    r.hang("tally_board", 2, n=1)
    r.hang("tool_rack", 2, n=1)
    r.hang("alarm_lamp", 3, n=1)
    cables(r, 1)
    on_tables(r, ("eye_tray", "instrument_tray"))


def intake(r, t, st, modern):
    """The recycler's front: a queue, a number, and the board."""
    r.hang("tally_board", 2, n=1)
    panel(r, "face_wall", 1, 2)
    r.hang("watcher", 3, n=1)
    r.stand("part_heap", 1)
    r.stand("hand_crate", 1)
    r.stand("shell_frame", 1 if r.area >= 30 else 0)
    r.stand("rope_post", 2)
    overhead(r, "hook_line", LOAD["android_arm"], every=2, hi=10)
    on_tables(r, ("scales", "eye_tray", "newspaper"), 0.5)


def showroom(r, t, st, modern):
    """Where they are sold.  Everything smiles."""
    r.stand("turntable", 1 + (r.area >= 40) + (r.area >= 80))
    panel(r, "face_wall", 1, 2, hs=(2,))
    if r.area >= 40:
        panel(r, "mouth_wall", 1, 1, hs=(2,))
    r.hang("picture", 2, v=min(26, len(K.PICS) - 1), n=2)
    r.hang("watcher", 3, n=1)
    r.stand("tall_plant", 1)
    r.stand("rope_post", 2)
    r.hang("sconce", 2, n=2)
    on_tables(r, ("newspaper", "vase", "eye_tray"), 0.5)


def shop(r, t, st, modern):
    """A body shop: one of them in the light, one in the back."""
    r.stand("turntable", 1 if t >= 2 and r.area >= 24 else 0)
    r.stand("shell_frame", 1 if r.area >= 20 else 0)
    r.hang("limb_rail", 3, n=2)
    r.hang("tool_rack", 2, n=1)
    panel(r, "face_wall", 1, 2, hs=(2,))
    r.stand("hand_crate", 1)
    on_tables(r, ("eye_tray", "instrument_tray", "scales"), 0.6)


def house_vats(r, t, st, modern):
    """What it is for, so far as anybody has said."""
    got = run(r, 3, 6, wall=True)
    if got:
        for c in got[0]:
            _down(r, c[0], c[1], "vat", got[1])
    r.stand("pump_heart", 1)
    r.stand("nerve_loom", 1)
    r.stand("hide_rack", 1 + (r.area >= 70))
    r.stand("specimen_tube", 1 + (r.area >= 60))
    panel(r, "breathing_vent", 1, 2, hs=(2,), n=2)
    panel(r, "rib_wall", 2, 4, hs=(2, 3), n=2)
    r.hang("limb_rail", 3, n=2)
    overhead(r, "hook_line", LOAD["shell"], every=2, hi=12)
    cables(r, 2)


def house_front(r, t, st, modern):
    """Please take a number."""
    r.hang("tally_board", 2, n=1)
    r.hang("watcher", 3, n=2)
    r.hang("wall_clock", 2, n=1)
    r.stand("rope_post", 2)
    r.stand("coat_stand", 1)
    if r.name == "house_hall":
        panel(r, "mouth_wall", 1, 2, hs=(2,))
        cables(r, 1)
    if r.name == "house_chapel":
        panel(r, "face_wall", 3, 6)
        r.stand("candle_stand" if "candle_stand" in K.BY_KIND else "floor_lamp", 2)
    if r.name == "house_records":
        r.stand("filing_cabinet" if "filing_cabinet" in K.BY_KIND else "cabinet", 2)
        r.hang("light_box", 2, n=2)


def hall(r, t, st, modern):
    """A machine hall: engines, and whatever it is they make here going by."""
    aid = r.eng.arch.id
    cargo, hung = next(((c, h) for k, c, h in MADE if k in aid), ("crates" if r.rng.random() < 0.5 else "tins", "engine_part" if st in ("iron", "ashen", "stone") else None))
    if cargo and r.area >= 30:
        production(r, cargo, "stamping_press", None, hi=12, arms=modern)
    r.stand("beam_engine", 1 + (r.area > 50))
    r.stand("pressure_tank", 1 + (r.area > 40))
    r.hang("gauges", 2, n=2)
    r.hang("valve", 2, n=1)
    r.hang("vent_fan", 3, n=2)
    r.hang("alarm_lamp", 3, n=1)
    r.hang("tally_board", 2, n=1)
    if hung:
        overhead(r, "hook_line", LOAD[hung], every=2, hi=12)
    else:
        for (x, z) in sorted(r.cells):
            if r.rng.random() < 0.03 and r.ceiling_free(x, z, 3):
                r.set(x, r.y + 3, z, "chain_hook", 0, r.rng.choice((0, 7, 9, 11)))
    if modern:
        cables(r, r.area // 60)


ROOMS = {"android_works": works, "android_yard": yard, "android_intake": intake, "android_showroom": showroom, "android_shop": shop, "house_vats": house_vats, "house_intake": house_front,
         "house_hall": house_front, "house_chapel": house_front, "house_records": house_front, "machine_hall": hall}
