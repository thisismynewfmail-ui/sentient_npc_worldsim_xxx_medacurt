"""Fronts with depth (generation 4): bays of framed windows between pilasters, courses and cornices, balconies, shopfronts.

windows(eng) cuts the openings - the same bays on every storey, so they stand over one another - and lets framed windows into
them; dress(eng) then builds the relief in the one block round the walls that every lot leaves free (x -1..w, z -2..d).  Nothing
here stands in a doorway or on the path to it, and what is solid at body height keeps two blocks clear before the door.
"""
from ...world import blocks as B, kit as K
from ..blueprint import PH_FURNISH, PH_OPEN, PH_ROOF, PH_WALL
from . import language as L

b = B.bid
N_, E_, S_, W_ = 0, 1, 2, 3
NEIGH = ((0, -1), (1, 0), (0, 1), (-1, 0))
LEFT = ((-1, 0), (0, -1), (1, 0), (0, 1))          # the way to a piece's left (its x = 0) by the way it faces
M = K.MAT_ID
D = K.DYE_ID
KID = B.KIT_ID
MODERN = ("meridian", "neo")


def cell(pos, line, f):
    """The wall cell at `pos` along a run whose outside is toward f, on that wall line."""
    return (pos, line) if f in (0, 2) else (line, pos)


def out(x, z, f):
    return x + NEIGH[f][0], z + NEIGH[f][1]


def free(eng, x, y, z):
    return eng.bp.get(x, y, z) in (None, 0)


def in_lot(eng, x, z):
    party = eng.spec.get("party") or ()
    return (0 if W_ in party else -1) <= x <= (eng.w - 1 if E_ in party else eng.w) and -2 <= z <= eng.d


def solid(eng, x, y, z):
    v = eng.bp.get(x, y, z)
    return bool(v) and B.SHAPE[v] == "cube" and B.OPAQUE[v] and v != b("ladder")


def before_door(eng, x, z):
    """The way to the front door: nothing solid stands there at body height."""
    return z < 0 and abs(x - eng.door_x) <= (0 if z == -1 else 1)


def put(eng, x, y, z, kind, f, v=0, force=False):
    """A piece of the kit in a free cell of the lot round the building; True when it is there."""
    if not in_lot(eng, x, z) or (not force and not free(eng, x, y, z)):
        return False
    if not eng.outside_at((x, z), y) and not force:
        return False
    d = K.BY_KIND[kind]
    if y <= eng.base + 2 and before_door(eng, x, z) and d["boxes"]:
        return False
    eng.bp.set(x, y, z, KID[kind], K.meta(f, v))
    return True


def runs(eng):
    """Every straight stretch of outside wall, storey by storey: (wing, storey, slab height, outside, line, [positions])."""
    party = set(eng.spec.get("party") or ())
    res = []
    for wg in eng.wings:
        if "roofonly" in wg.tags:
            continue
        per = wg.perimeter()
        for k in range(wg.lift, wg.lift + wg.floors):
            y0 = eng.slab_y(wg, k)
            rows = {}
            for c in per:
                if eng._opened(c, y0 + 2, wg):
                    continue
                outs = [f for f, (dx, dz) in enumerate(NEIGH) if eng.outside_at((c[0] + dx, c[1] + dz), y0 + 2)]
                if len(outs) != 1:
                    continue
                f = outs[0]
                rows.setdefault((f, c[1] if f in (0, 2) else c[0]), []).append(c[0] if f in (0, 2) else c[1])
            for (f, line), vals in sorted(rows.items()):
                if f in party and line in (0, eng.w - 1 if f == E_ else eng.d - 1):
                    continue
                vals.sort()
                cur = [vals[0]]
                for v in vals[1:] + [None]:
                    if v is not None and v == cur[-1] + 1:
                        cur.append(v)
                    else:
                        res.append((wg, k, y0, f, line, cur))
                        cur = [v]
    return res


def is_shop(eng):
    return eng.arch.public and (eng.arch.role in ("shop", "craft") or eng.kind in ("tavern", "cafe", "noodle", "arcade", "konbini", "shop"))


def bays(n, ww, pitch):
    """Where the windows of a stretch of n cells begin, centred: [start, ...] and how wide each is."""
    if ww >= n and ww >= 9:
        return [0], n
    if ww > 1 and n < 2 * pitch - (pitch - ww) and pitch < 9:        # a narrow front: more and slimmer windows, a pier between each
        ww, pitch = 1, 2 if n % 2 else 3
        if n == 6:
            ww, pitch = 2, 4
    if n < pitch:
        ww = min(ww, max(1, n - 1)) if n > 1 else 1
        return [(n - ww) // 2], ww
    count = max(1, (n + pitch - ww) // pitch)
    total = count * ww + (count - 1) * (pitch - ww)
    s = (n - total) // 2
    return [s + i * pitch for i in range(count)], ww


# ================================================================================================ openings
def windows(eng):
    """Windows let into the walls.  eng.wins: [{wing, k, y0, f, line, pos: [..], ys: [..]}], eng.shop: the shopfront's cells."""
    bp, t, form = eng.bp, eng.tier, eng.style.form
    role = eng.arch.role
    s = eng.scheme
    frame = M[s["frame"]]
    eng.wins = []
    eng.shop = []
    kind0 = form["win"][t]
    if role == "industry":
        kind0 = "window_grid" if t >= 1 else "window_boarded"
    shop = is_shop(eng)
    modern = eng.cult in MODERN and (eng.tech > 0.45 or eng.cult == "meridian")
    for (wg, k, y0, f, line, seg) in runs(eng):
        n = len(seg)
        front = f == N_ and line == 0
        ground = k == 0 and wg.lift == 0
        near_door = lambda p: front and ground and abs(p - eng.door_x) <= 1            # noqa: E731
        if ground and front and shop and n >= 3:
            _shopfront(eng, wg, y0, seg, frame, modern)
            continue
        ww, pitch = form["ww"][t], form["pitch"][t]
        ys = [y0 + 2, y0 + 3] if form["tall"][t] else [y0 + 2]
        kind = kind0
        if wg.h >= 7:
            ys = [y0 + 3, y0 + 4, y0 + 5] if role != "temple" else [y0 + 2, y0 + 3, y0 + 4, y0 + 5]
            ww, pitch = (1, 3) if role in ("temple", "civic") else (2, 4)
            if role == "temple" and t >= 1 and eng.cult not in ("neo", "ashen"):
                kind = "window_stained"
            elif role in ("civic",) and t >= 1:
                kind = "window_arch"
        elif role in ("civic", "temple") and t >= 2 and eng.cult not in MODERN:
            ww, pitch, ys = 1, 3, [y0 + 2, y0 + 3]
            kind = "window_arch" if eng.cult in ("aurelian", "iron", "sun", "elder", "stone", "hearth") else kind0
        elif role == "industry":
            ww, pitch = (3, 4) if t >= 1 else (1, 4)
            ys = [y0 + 2, y0 + 3]
        elif role == "tower" or (eng.cult == "meridian" and t >= 4):
            ww, pitch = (3, 4) if n < 14 else (4, 5)
            ys = [y0 + 1, y0 + 2, y0 + 3]
            kind = "window_wide"
        if "tower" in wg.tags and role != "tower":
            ww, pitch = 1, 3
            if k == wg.lift + wg.floors - 1:
                kind = "window_arch" if eng.cult not in ("neo", "meridian", "ashen") else kind
                ys = [y0 + 2, y0 + 3]
        if ground and f != N_ and role in ("shop", "home") and ys[0] == y0 + 1:
            ys = [y0 + 2, y0 + 3]
        starts, ww = bays(n, ww, pitch)
        for st in starts:
            pos = [seg[i] for i in range(st, st + ww) if 0 <= i < n]
            if not pos or any(near_door(p) for p in pos):
                pos = [p for p in pos if not near_door(p)]
                if len(pos) < ww or not pos:
                    continue
            cells = [cell(p, line, f) for p in pos]
            if any(_behind(eng, x, y, z, f) or not solid(eng, x, y, z) for (x, z) in cells for y in ys):
                continue
            yy = list(ys)
            balc = (k > 0 and wg.h == 3 and f == N_ and form["balc"][t] > 0 and eng.rng.random() < form["balc"][t] and yy[0] == y0 + 2 and len(yy) == 2
                    and not getattr(eng, "plain", False) and role in ("home", "shop", "civic", "craft"))
            if balc and all(solid(eng, x, y0 + 1, z) and not _behind(eng, x, y0 + 1, z, f) for (x, z) in cells):
                yy = [y0 + 1] + yy                     # a window down to the floor, to step out on the balcony by
            else:
                balc = False
            for (x, z) in cells:
                for y in yy:
                    bp.set(x, y, z, KID[kind], K.meta(f, frame))
            eng.wins.append({"wing": wg, "k": k, "y0": y0, "f": f, "line": line, "pos": pos, "ys": yy, "balcony": balc, "kind": kind})
    _transom(eng, frame)


def _behind(eng, x, y, z, f):
    """Something of the inside (the stairs' support, a slab's edge) stands right behind a wall cell."""
    v = eng.bp.get(x - NEIGH[f][0], y, z - NEIGH[f][1])
    return bool(v) and B.SOLID[v] and (B.OPAQUE[v] or B.SHAPE[v] in ("stairs",))


def _shopfront(eng, wg, y0, seg, frame, modern):
    """A shop's front: great panes between piers, a door between them."""
    bp = eng.bp
    kind = "window_wide" if modern else ("window_grid" if eng.cult in ("frost", "stone") else "window")
    if eng.cult == "neo" and eng.tier <= 2:
        kind = "window_wide" if eng.tech > 0.5 else "window_shoji"
    ys = [y0 + 1, y0 + 2, y0 + 3] if modern and eng.tier >= 1 else [y0 + 2, y0 + 3]
    if eng.tier == 0:
        ys = [y0 + 2]
        kind = "window_boarded"
    run = []
    for i, p in enumerate(seg):
        d = abs(p - eng.door_x)
        pier = d == 0 or (d == 1 and not modern) or (not modern and d > 1 and (d - 2) % 4 == 3) or (modern and d > 1 and (d - 1) % 5 == 4)
        x, z = cell(p, 0, N_)
        if pier or any(not solid(eng, x, y, z) or _behind(eng, x, y, z, N_) for y in ys):
            if run:
                eng.shop.append(run)
            run = []
            continue
        for y in ys:
            bp.set(x, y, z, KID[kind], K.meta(N_, frame))
        run.append(p)
    if run:
        eng.shop.append(run)


def _transom(eng, frame):
    """A light over the front door."""
    x, y = eng.door_x, eng.base + 3
    if eng.tier >= 1 and solid(eng, x, y, 0) and free(eng, x, y, 1):
        kind = "window_arch" if eng.cult in ("iron", "aurelian", "sun", "elder") and eng.tier >= 2 else "window_wide" if eng.cult in MODERN else "window"
        eng.bp.set(x, y, 0, KID[kind], K.meta(N_, frame))


# ================================================================================================ relief
def dress(eng):
    """The whole front, in the order things are fixed to it."""
    bp = eng.bp
    s, t, form, role = eng.scheme, eng.tier, eng.style.form, eng.arch.role
    if getattr(eng, "plain", False):
        _sign(eng, False)
        return
    bp.phase = PH_ROOF                               # (courses go up with the walls they are on)
    trim = M[s["trim"]]
    if role in ("civic", "temple") and t >= 2:
        trim = {"iron": M["limestone"], "aurelian": M["marble"], "sun": M["sandstone"], "elder": M["marble"], "stone": M["greystone"], "hearth": M["limestone"], "frost": M["greystone"]}.get(eng.cult, trim)
    eng.trim = trim
    fronts = dict.fromkeys(eng.arch.features)
    structural(eng, fronts, trim)
    oriels(eng, trim)
    balconies(eng, trim)
    openings(eng, trim)
    if role != "tower":
        orders(eng, trim, pil=(t >= form["pil"] or (role in ("civic", "temple") and t >= 2)) and eng.cult not in ("meridian", "neo", "ashen", "verdant", "frost"))
        courses(eng, trim, band=t >= form["band"], cornice=t >= form["cornice"])
    else:
        tower_fins(eng, trim)
    entrance(eng, trim)
    if is_shop(eng):
        shop_dress(eng, trim)
    else:
        _sign(eng, False)
    extras(eng, trim)
    bp.phase = PH_FURNISH


def openings(eng, trim):
    """What dresses each window: surround, sill, hood, shutters, a box of flowers."""
    s, t, form = eng.scheme, eng.tier, eng.style.form
    rng = eng.rng
    role = eng.arch.role
    shut = form["shut"][t] if role in ("home", "shop", "craft") else 0
    shut_on = s["shutter"] is not None and rng.random() < shut
    hood_on = rng.random() < form["hood"][t] or (role in ("civic", "temple") and t >= 2 and eng.cult not in MODERN)
    surround = t >= 2 and not shut_on and eng.cult not in ("meridian", "neo", "ashen", "verdant")
    taken = {(cell(p, w["line"], w["f"]), w["f"]) for w in eng.wins for p in w["pos"]}
    hv = trim if (int(eng.spec.get("seed", 1)) // 3) % 2 == trim % 2 else trim
    for w in eng.wins:
        f, y0, ys = w["f"], w["y0"], w["ys"]
        cells = [cell(p, w["line"], f) for p in w["pos"]]
        outs = [out(x, z, f) for (x, z) in cells]
        visible = f == N_ or t >= 3 or role in ("civic", "temple")        # (the back and the sides are dressed plainly)
        if surround and visible and w["kind"] != "window_boarded":
            for (x, z) in outs:
                for y in ys:
                    put(eng, x, y, z, "window_trim", f, trim)
        if hood_on and visible and w["wing"].h == 3:
            for (x, z) in outs:
                put(eng, x, ys[-1] + 1, z, "window_hood", f, hv)
        if not w["balcony"]:
            box = f == N_ and rng.random() < form["box"][t] and (w["k"] > 0 or role == "home")
            for (x, z) in outs:
                if box:
                    put(eng, x, ys[0] - 1, z, "window_box", f, D[s["flower"]])
                elif form["sill"] and (visible or t >= 2) and rng.random() < 2:
                    put(eng, x, ys[0] - 1, z, "sill", f, trim)
        if shut_on and visible and len(cells) <= 2:
            lx, lz = LEFT[f]
            order = sorted(cells, key=lambda c: c[0] * lx + c[1] * lz)
            for (x, z), kind, sg in ((order[-1], "shutter_left", 1), (order[0], "shutter_right", -1)):
                sx, sz = x + lx * sg, z + lz * sg
                if ((sx, sz), f) in taken or not all(solid(eng, sx, y, sz) for y in ys):
                    continue
                ox, oz = out(sx, sz, f)
                if ys[0] <= eng.base + 2 and before_door(eng, ox, oz):
                    continue
                for y in ys:
                    put(eng, ox, y, oz, kind, f, M[s["shutter"]])


def oriels(eng, trim):
    """Bays that stand out over the street: a storey's windows carried forward on corbels, the room going out into them."""
    bp, t, cult, role, rng = eng.bp, eng.tier, eng.cult, eng.arch.role, eng.rng
    odds = {"hearth": 0.55, "iron": 0.6, "sun": 0.5, "frost": 0.35, "verdant": 0.4, "aurelian": 0.3, "meridian": 0.35, "ashen": 0.35, "stone": 0.4, "neo": 0.5, "elder": 0.35}.get(cult, 0.3)
    if t < 1 or role not in ("home", "shop", "craft", "civic") or rng.random() > odds or eng.portico_h():
        return
    wins = [w for w in eng.wins if w["f"] == N_ and w["line"] == 0 and w["k"] > w["wing"].lift and w["wing"].h == 3 and "tower" not in w["wing"].tags]
    if not wins:
        return
    s = eng.scheme
    frame = M[s["frame"]]
    wing = wins[0]["wing"]
    wins = [w for w in wins if w["wing"] is wing]
    mids = sorted({(min(w["pos"]) + max(w["pos"])) // 2 for w in wins})
    # over the door, or one either side of it
    pick = [min(mids, key=lambda m: abs(m - eng.door_x))]
    if len(mids) >= 3 and rng.random() < 0.4:
        pick = [mids[0], mids[-1]]
    ks = sorted({w["k"] for w in wins})
    if role == "home" and len(ks) > 1 and rng.random() < 0.5:
        ks = ks[:1]
    wall = eng.p.get("wall2") or eng.p["wall"]
    post = b(s["corner"]) if s["corner"] else wall
    if not (B.OPAQUE[wall] and B.SHAPE[wall] == "cube"):
        wall = b("concrete_dark")
    floor = eng.p["floor"]
    kind = eng.style.form["win"][t]
    if kind == "window_boarded":
        kind = "window"
    for m in pick:
        half = 1
        if not all((x, 0) in wing.cells and (x, 1) in wing.cells for x in range(m - half - 1, m + half + 2)):
            continue
        done = []
        for k in ks:
            y0 = eng.slab_y(wing, k)
            span = range(m - half - 1, m + half + 2)
            if any(not free(eng, x, y, -1) or not eng.outside_at((x, -1), y) for x in span for y in range(y0, y0 + 5)) or not in_lot(eng, m, -1):
                break
            if any(_behind(eng, x, y, 0, N_) for x in range(m - half, m + half + 1) for y in (y0 + 1, y0 + 2, y0 + 3)) \
                    or any(not free(eng, x, y, 1) for x in range(m - half - 1, m + half + 2) for y in (y0 + 2, y0 + 3)):
                break
            if y0 == eng.base + 4 and any(bp.get(x, y0 - 1, -1) not in (None, 0) for x in span):
                break
            done.append(y0)
            for x in span:
                bp.set(x, y0, -1, wall)
                bp.set(x, y0 + 4, -1, wall)
                edge = x in (m - half - 1, m + half + 1)
                for y in (y0 + 1, y0 + 2, y0 + 3):
                    if edge:
                        bp.set(x, y, -1, post)
                    else:
                        bp.clear(x, y, 0)
                        if y == y0 + 1:
                            bp.set(x, y, -1, wall)
                        else:
                            bp.set(x, y, -1, KID[kind], K.meta(N_, frame))
                if not edge:
                    v = bp.get(x, y0, 1)
                    bp.set(x, y0, 0, v if v and B.SHAPE[v] == "cube" and B.SOLID[v] else floor)
        if not done:
            continue
        eng.wins = [w for w in eng.wins if not (w["f"] == N_ and w["line"] == 0 and w["wing"] is wing and w["y0"] in done and any(abs(p - m) <= half + 1 for p in w["pos"]))]
        lo, hi = done[0], done[-1]
        for x in (m - half - 1, m + half + 1):                             # what carries it
            if free(eng, x, lo - 1, -1) and solid(eng, x, lo - 1, 0):
                put(eng, x, lo - 1, -1, "corbel", N_, trim)
        for x in range(m - half - 1, m + half + 2):                       # its own little roof
            if free(eng, x, hi + 5, -1) and eng.outside_at((x, -1), hi + 5) and hi + 4 != wing.top(eng.base):
                bp.set(x, hi + 5, -1, eng.p["roof_st"], S_)
        eng.oriel = getattr(eng, "oriel", []) + [(m, half, tuple(done))]


def balconies(eng, trim):
    s, t = eng.scheme, eng.tier
    v = {"iron": M["cast_iron"], "meridian": M["steel"], "neo": M["steel"], "ashen": M["rust"], "frost": M["oak"], "verdant": M["bamboo"], "hearth": M["oak"] if t < 3 else trim,
         "sun": M["cedar"] if t < 3 else trim}.get(eng.cult, trim)
    for w in eng.wins:
        if not w["balcony"]:
            continue
        f, y0 = w["f"], w["y0"]
        lo, hi = min(w["pos"]) - 1, max(w["pos"]) + 1
        cs = [cell(p, w["line"], f) for p in range(lo, hi + 1)]
        outs = [out(x, z, f) for (x, z) in cs]
        if not all(in_lot(eng, x, z) and free(eng, x, y0, z) and free(eng, x, y0 + 1, z) and eng.outside_at((x, z), y0) for (x, z) in outs) \
                or not all((x, z) in eng.allcells for (x, z) in cs):
            w["balcony"] = False
            continue
        for (x, z) in outs:
            put(eng, x, y0, z, "balcony", f, v)
        if eng.cult in ("neo", "meridian", "iron", "hearth") and t <= 2 and eng.rng.random() < 0.3 and len(outs) >= 3:
            for (x, z) in outs[:2]:                     # the washing is out
                put(eng, x, y0 + 1, z, "washing_line", f, K.variant(eng.cult, t))
        elif t >= 1 and eng.rng.random() < 0.4:
            x, z = outs[0]
            put(eng, x, y0 + 1, z, "plant", f, K.variant(eng.cult, t))


def orders(eng, trim, pil):
    """Pilasters from the ground to the cornice, at the ends of a front and between its bays; downpipes where there are none."""
    if not pil:
        if eng.cult in ("iron", "meridian", "hearth", "neo") and eng.tier >= 1:
            _downpipe(eng)
        return
    fronts = {}
    for (wg, k, y0, f, line, seg) in runs(eng):
        fronts.setdefault((wg, f, line), []).append((k, y0, seg))
    for (wg, f, line), rows in fronts.items():
        if f != N_ and eng.arch.role not in ("civic", "temple") and eng.tier < 4:
            continue
        if "tower" in wg.tags and eng.arch.role != "tower" and wg.width <= 5:
            continue
        seg = max((r[2] for r in rows), key=len)
        wins = {p for w in eng.wins if w["wing"] is wg and w["f"] == f and w["line"] == line for p in w["pos"]}
        for r in eng.shop:
            if f == N_ and line == 0:
                wins |= set(r)
        at = {seg[0], seg[-1]} - wins
        gap = []
        for p in seg + [None]:
            if p is not None and p not in wins:
                gap.append(p)
                continue
            if len(gap) % 2 == 1 and len(gap) <= 5:
                at.add(gap[len(gap) // 2])
            gap = []
        if f == N_ and line == 0:
            at = {p for p in at if abs(p - eng.door_x) != 0}
        ylo, yhi = eng.slab_y(wg, wg.lift) + 1, wg.top(eng.base) - 1
        shut = {(x, z) for (x, y, z), v in eng.bp.blocks.items() if v[0] in (KID["shutter_left"], KID["shutter_right"])}
        for p in sorted(at):
            x, z = cell(p, line, f)
            ox, oz = out(x, z, f)
            if (ox, oz) in shut or not all(solid(eng, x, y, z) for y in range(ylo, yhi + 1)):
                continue
            if any(not free(eng, ox, y, oz) or not eng.outside_at((ox, oz), y) for y in range(ylo, yhi + 1)) or not in_lot(eng, ox, oz):
                continue
            for y in range(ylo, yhi + 1):
                put(eng, ox, y, oz, "pilaster", f, trim)


def _downpipe(eng):
    wg = eng.wings[0]
    top = wg.top(eng.base)
    for (x, f) in ((wg.x1 - 0, N_), (wg.x0, N_)):
        z = wg.z0
        ox, oz = out(x, z, f)
        if all(free(eng, ox, y, oz) and solid(eng, x, y, z) for y in range(eng.base + 1, top)) and abs(x - eng.door_x) > 2 and in_lot(eng, ox, oz):
            m = {"iron": M["cast_iron"], "meridian": M["steel"], "neo": M["dark_concrete"], "hearth": M["copper"]}.get(eng.cult, M["cast_iron"])
            for y in range(eng.base + 1, top):
                put(eng, ox, y, oz, "downpipe", f, m)
            return


def boxed(wg):
    """A house with its corners cut (massing "chamfer"): under the eaves it is square again, as cut-corner houses are."""
    n = wg.width * wg.depth - len(wg.cells)
    return 0 < n <= 4 and wg.width >= 7 and wg.depth >= 7 and all((x, z) in wg.cells for x in range(wg.x0 + 1, wg.x1) for z in range(wg.z0 + 1, wg.z1))


def square(wg):
    return {(x, z) for x in range(wg.x0, wg.x1 + 1) for z in range(wg.z0, wg.z1 + 1)}


def _course(eng, cells, y, kind, trim, out_y):
    """One course round a set of cells at height y: straight pieces, outward and inward corners."""
    side = {}
    for (x, z) in cells:
        for f, (dx, dz) in enumerate(NEIGH):
            q = (x + dx, z + dz)
            if q not in cells and eng.outside_at(q, y) and eng.outside_at(q, out_y):
                side.setdefault(q, []).append(f)               # (which way the wall behind that cell looks)
    hood = KID["window_hood"]
    for (x, z), fs in side.items():
        if eng.bp.get(x, y, z) == hood:                        # (the course runs on over a window: it is its hood)
            eng.bp.clear(x, y, z)
        if len(fs) == 1:
            put(eng, x, y, z, kind, fs[0], trim)
        elif len(fs) == 2 and (fs[0] - fs[1]) % 2:             # an inward corner: the piece's back to one wall, its left to the other
            a, b_ = fs
            for f, o in ((a, b_), (b_, a)):
                if NEIGH[(o + 2) & 3] == LEFT[f]:
                    put(eng, x, y, z, kind + "_inner", f, trim)
                    break
        else:
            put(eng, x, y, z, kind, fs[0], trim)
    for (x, z) in cells:
        for face, (a, e) in ((0, (0, 3)), (1, (0, 1)), (2, (1, 2)), (3, (2, 3))):
            pa, pe = (x + NEIGH[a][0], z + NEIGH[a][1]), (x + NEIGH[e][0], z + NEIGH[e][1])
            q = (pa[0] + NEIGH[e][0], pa[1] + NEIGH[e][1])
            if a in side.get(pa, ()) and e in side.get(pe, ()) and q not in cells and q not in side:
                put(eng, q[0], y, q[1], kind + "_corner", face, trim)


def courses(eng, trim, band, cornice):
    """String courses at the floors, a cornice at the top - round every wing, turning its corners."""
    for wg in eng.wings:
        if "roofonly" in wg.tags:
            continue
        top = wg.top(eng.base)
        levels = [(eng.slab_y(wg, k), "band") for k in range(max(1, wg.lift), wg.lift + wg.floors)] if band and wg.h == 3 else []
        roof = eng.style.roof_kind(eng, wg)
        if cornice and not (roof in ("eave",) and eng.cult != "neo") and eng.cult not in ("verdant",):
            levels.append((top, "cornice"))
        elif band:
            levels.append((top, "band"))
        for (y, kind) in levels:
            cells = wg.cells
            if y == top and boxed(wg):                     # the corners are square again up here, on a stone of their own
                cells = square(wg)
                for (x, z) in cells - wg.cells:
                    if free(eng, x, y, z) and eng.outside_at((x, z), y):
                        eng.bp.set(x, y, z, eng.p.get("wall2") or eng.p["wall"])
            _course(eng, cells, y, kind, trim, min(y + 1, top) if y != top else y)


def tower_fins(eng, trim):
    """A high building's skin: fins between its bays, a course every fourth floor, a crown of light in the rich quarters."""
    core = eng.wings[0]
    for wg in eng.wings:
        top = wg.top(eng.base)
        ylo = eng.slab_y(wg, wg.lift) + 1
        wins = {}
        for w in eng.wins:
            if w["wing"] is wg:
                wins.setdefault((w["f"], w["line"]), set()).update(w["pos"])
        for (f, line), ps in wins.items():
            lo, hi = (wg.x0, wg.x1) if f in (0, 2) else (wg.z0, wg.z1)
            for p in range(lo + 1, hi):
                if p in ps:
                    continue
                x, z = cell(p, line, f)
                ox, oz = out(x, z, f)
                if (p - 1 in ps or p + 1 in ps) and in_lot(eng, ox, oz):
                    for y in range(max(ylo, eng.base + (4 if wg is not core or f == N_ else 1)), top):
                        if eng.outside_at((ox, oz), y) and solid(eng, x, y, z):
                            put(eng, ox, y, oz, "pilaster" if eng.cult not in MODERN else "downpipe", f, trim)
        for c in wg.perimeter():
            for f, (dx, dz) in enumerate(NEIGH):
                x, z = c[0] + dx, c[1] + dz
                if eng.outside_at((x, z), top):
                    put(eng, x, top, z, "cornice", f, trim)
                    for k in range(4, wg.floors, 4):
                        put(eng, x, eng.slab_y(wg, wg.lift + k), z, "band", f, trim)


# ================================================================================================ the way in
def entrance(eng, trim):
    """The front door's surround and lamps, a mat to wipe one's feet on."""
    s, t, role, cult = eng.scheme, eng.tier, eng.arch.role, eng.cult
    x, y = eng.door_x, eng.base + 1
    shop = is_shop(eng)
    grand = t >= 2 and cult not in ("meridian", "neo", "ashen", "verdant") and not getattr(eng, "porch", False)
    if grand:
        for dx in (-1, 1):
            if solid(eng, x + dx, y, 0) and solid(eng, x + dx, y + 1, 0) and all(free(eng, x + dx, yy, -1) for yy in (y, y + 1)):
                put(eng, x + dx, y, -1, "pilaster", N_, trim)
                put(eng, x + dx, y + 1, -1, "pilaster", N_, trim)
        if not shop:
            for dx in (-1, 0, 1):
                put(eng, x + dx, y + 2, -1, "window_hood", N_, trim)
    v = K.variant(cult, t)
    lamp = "sconce"
    done = 0
    for dx in ((2, -2) if grand or shop else (1, -1)) + ((3, -3) if shop else ()):
        if done >= 2:
            break
        if solid(eng, x + dx, y + 1, 0) and free(eng, x + dx, y + 1, -1) and put(eng, x + dx, y + 1, -1, lamp, N_, v):
            done += 1
    if t >= 1 and free(eng, x, y, -1) and role in ("home", "shop") and eng.spec.get("gen", 4) >= 4 and not getattr(eng, "porch", False):
        eng.bp.set(x, y, -1, KID["mat"], K.meta(N_, v))


def _sign(eng, over_awning):
    """The lettered sign: over the door - or over the awning, on the course above it."""
    if not (eng.arch.public or eng.spec.get("name")) or eng.arch.role in ("home",):
        return
    bp, y = eng.bp, eng.base + 1
    text = eng.spec.get("name") or eng.spec.get("store") or eng.arch.label_for(eng.cult, eng.tech)
    spots = [(eng.door_x, y + 3), (eng.door_x + 1, y + 3), (eng.door_x - 1, y + 3), (eng.door_x + 2, y + 3)] if over_awning else [(eng.door_x, y + 2), (eng.door_x + 1, y + 2), (eng.door_x - 1, y + 2)]
    spots += [(eng.door_x + 2, y + 1), (eng.door_x - 2, y + 1), (eng.door_x, y + 3)]
    for (x, yy) in spots:
        v = bp.get(x, yy, -1)
        if (v in (None, 0) or (v and v in (KID["window_hood"], KID["band"], KID["cornice"]))) and bp.get(x, yy, 0) not in (None, 0) and 0 <= x < eng.w:
            if yy <= y + 1 and before_door(eng, x, -1):
                continue
            bp.set(x, yy, -1, b("sign"), N_)
            bp.tile(x, yy, -1, {"type": "sign", "text": text})
            bp.anchor("sign", x, yy, -1, text=text)
            return


def emblem(eng):
    for key in (eng.arch.id, eng.spec.get("store_id"), eng.arch.store, eng.kind):
        e = L.EMBLEM.get(key)
        if e:
            return K.TRADES.index(e)
    return K.TRADES.index("star")


def shop_dress(eng, trim):
    """What a shop hangs over the street: its awning (or lanterns, a noren, a canopy of light), its sign, its trade's emblem."""
    bp, s, t, form, cult = eng.bp, eng.scheme, eng.tier, eng.style.form, eng.cult
    y = eng.base + 3
    xs = sorted({p for r in eng.shop for p in r} | ({eng.door_x} if eng.shop else set()))
    awn = form["awn"]
    dye = D[s["dye"]]
    if t == 0:
        dye = D["patched"]
    over = False
    if xs and awn in ("awning", "canopy") and not getattr(eng, "porch", False):
        lo, hi = xs[0], xs[-1]
        rest = [x for x in range(lo, hi + 1) if free(eng, x, y, -1) and bp.get(x, y, 0) not in (None, 0)]
        if awn == "canopy" and t >= 2:
            for x in rest:
                put(eng, x, y + 1, -1, "fascia_sign", N_, dye)
            over = False
        else:
            for x in rest:
                over |= put(eng, x, y, -1, "awning", N_, dye)
    elif xs and awn == "noren":
        lo, hi = xs[0], xs[-1]
        for x in range(lo, hi + 1):
            if t >= 2 and eng.tech > 0.5:
                put(eng, x, y + 1, -1, "fascia_sign", N_, dye)
            if (x - lo) % 3 == 1 and abs(x - eng.door_x) != 0 and bp.get(x, y + 1, -1) not in (None, 0):
                put(eng, x, y, -1, "lantern_eave", N_, D["red"] if (x + t) % 2 else D["orange"])
        put(eng, eng.door_x, y, -1, "curtain", N_, D["indigo"] if t < 3 else dye)
    elif xs and awn == "lantern":
        for x in xs:
            if (x - xs[0]) % 4 == 1 and bp.get(x, y + 1, -1) not in (None, 0):
                put(eng, x, y, -1, "lantern_eave", N_, D["yellow"] if cult != "elder" else D["teal"])
    _sign(eng, over)
    # the emblem on its bracket, where the front leaves room for it
    v = emblem(eng)
    for x in (eng.door_x + 2, eng.door_x - 2, eng.door_x + 3, eng.door_x - 3, eng.door_x + 1, eng.door_x - 1):
        yy = y + 1 if over else y
        if 0 <= x < eng.w and bp.get(x, yy, 0) not in (None, 0) and B.OPAQUE[bp.get(x, yy, 0)] and (free(eng, x, yy, -1) or bp.get(x, yy, -1) in (KID["band"], KID["cornice"])):
            put(eng, x, yy, -1, "trade_sign", N_, v, force=True)
            break
    # goods stand out before the poorer shops by day, in bins and casks along the wall
    if cult not in ("meridian",) and t <= 2:
        g = GOODS_OF.get(eng.spec.get("store_id") or eng.arch.id)
        for r in eng.shop:
            for x in (r[0], r[-1]):
                if g is not None and abs(x - eng.door_x) > 1 and free(eng, x, eng.base + 1, -1) and free(eng, x, eng.base + 2, -1):
                    bp.set(x, eng.base + 1, -1, KID["goods_bin"], K.meta(N_, g))


GOODS_OF = {k: K.GOODS.index(v) for k, v in {"bakery": "bread", "greengrocer": "vegetables", "fish_market": "fish", "fishmonger": "fish", "butchery": "meat", "creamery": "cheese",
            "florist": "flowers", "seed_store": "grain", "general_store": "fruit", "trading_post": "grain", "apothecary": "herbs", "pottery": "pots", "tannery": "leather",
            "weavery": "cloth", "wool_farm": "wool", "chandlery": "candles", "supermarket": "fruit", "print_shop": "paper", "bookshop": "books", "pawnshop": "scrap", "smithy": "tools",
            "clothier": "cloth", "convenience_store": "bottles", "brewery": "bottles", "tavern": "bottles", "machine_shop": "gears", "gunsmith": "guns", "android_recycler": "limbs",
            "glassworks": "bottles", "dyeworks": "spices", "millhouse": "grain", "granary": "grain", "carpentry": "tools", "apiary": "jars"}.items()}


# ================================================================================================ porches, porticos, arcades
def structural(eng, feats, trim):
    """What stands before the front on its own feet: a portico, an arcade, a porch."""
    cult, t, role = eng.cult, eng.tier, eng.arch.role
    want = None
    room = int(eng.spec.get("apron", 2))                      # (blocks of its own ground before the front: what is wanted has to stand on it)
    if room < 1:
        return
    if "portico" in feats or (role in ("civic", "temple") and t >= 2 and cult in ("aurelian", "iron", "hearth", "elder")) or (cult == "aurelian" and role == "home" and t >= 3):
        want = "portico"
    elif "colonnade" in feats or (role == "civic" and t >= 2 and cult in ("sun", "stone")):
        want = "arcade"
    elif role == "home" and t >= 1 and cult in ("hearth", "verdant", "frost") and eng.rng.random() < 0.45:
        want = "porch"
    if want == "portico" and _portico(eng, trim, min(2, room)):
        return
    if want == "arcade" and (_arcade(eng, trim) if room > 1 else _portico(eng, trim, 1)):
        return
    if want in ("porch",) and room > 1 and _porch(eng):
        return


def _span(eng, half):
    """The stretch of front wall round the door, at most `half` either way."""
    lo = hi = eng.door_x
    while lo - 1 >= 0 and (lo - 1, 0) in eng.allcells and eng.door_x - (lo - 1) <= half:
        lo -= 1
    while hi + 1 < eng.w and (hi + 1, 0) in eng.allcells and (hi + 1) - eng.door_x <= half:
        hi += 1
    k = min(eng.door_x - lo, hi - eng.door_x)
    return eng.door_x - k, eng.door_x + k


def _wing_at_door(eng):
    for wg in eng.wings:
        if (eng.door_x, 0) in wg.cells and wg.lift == 0 and "roofonly" not in wg.tags:
            return wg
    return eng.wings[0]


def _portico(eng, trim, deep=2):
    """Columns before the door bearing an entablature and a pediment; a giant order through two storeys on the great halls.  deep: how
    many blocks before the wall it may take: with one the columns stand close against the front."""
    rows = (-1, -2)[:deep]
    at = rows[-1]
    bp, t = eng.bp, eng.tier
    x0, x1 = _span(eng, 4 if eng.w >= 15 else 3 if eng.w >= 11 else 2)
    if x1 - x0 < 4:
        return False
    wg = _wing_at_door(eng)
    h = wg.top(eng.base) if wg.h >= 7 else 4 * min(2 if t >= 2 else 1, wg.floors)
    for x in range(x0, x1 + 1):
        for z in rows:
            for y in range(1, h + 1):
                if not free(eng, x, y, z):
                    return False
    marble = b("marble_tiles") if t >= 3 else b("limestone_bricks")
    ent = {"aurelian": "marble", "elder": "marble", "iron": "limestone_bricks", "hearth": "limestone_bricks", "sun": "sandstone_bricks"}.get(eng.cult, "limestone_bricks")
    st = B.STAIRS["marble"] if ent == "marble" else B.STAIRS["limestone"]
    for x in range(x0, x1 + 1):
        for z in rows:
            bp.set(x, 0, z, marble)
    xs = [x0, x1] + [x for x in range(x0 + 2, x1 - 1, 2) if abs(x - eng.door_x) >= 1 and x1 - x >= 2]
    for x in sorted(set(xs)):
        if x == eng.door_x:
            continue
        for y in range(1, h):
            bp.set(x, y, at, KID["column"], K.meta(N_, trim))
    for x in range(x0, x1 + 1):
        for z in rows:
            bp.set(x, h, z, b(ent))
    # a low pediment: half a block's rise to each stone (facing north, a piece's left is east... its feet are named by where they stand)
    mid = (x0 + x1) // 2
    for x in range(x0, x1 + 1):
        i = min(x - x0, x1 - x)
        lvl, up = i // 2, i % 2
        for z in rows:
            for y in range(h + 1, h + 1 + lvl):
                if free(eng, x, y, z):
                    bp.set(x, y, z, b(ent))
            y = h + 1 + lvl
            if not free(eng, x, y, z):
                continue
            if x == mid and (x1 - x0) % 2 == 0:
                kind = "ped_t2" if up else "ped_t1"
            else:
                kind = ("ped_r" if x < mid + (x1 - x0) % 2 else "ped_l") + ("2" if up else "1")
            bp.set(x, y, z, KID[kind], K.meta(N_, trim))
    if eng.tier >= 3 and (x1 - x0) >= 6:
        put(eng, mid, h + 1 + (mid - x0) // 2 + 1, at, "urn_stone", N_, trim)
    eng.portico = (x0, x1, h)
    return True


def _arcade(eng, trim):
    """An arcade the width of the front, one block deep, a terrace on it."""
    bp = eng.bp
    x0, x1 = _span(eng, 12)
    if x1 - x0 < 6:
        return False
    for x in range(x0, x1 + 1):
        for y in range(1, 5):
            if not free(eng, x, y, -1) or not free(eng, x, y, -2):
                return False
    mat = {"sun": "sandstone_bricks", "stone": "stone_bricks", "aurelian": "limestone_bricks", "elder": "ancient_bricks"}.get(eng.cult, "limestone_bricks")
    for x in range(x0, x1 + 1):
        for z in (-1, -2):
            bp.set(x, 0, z, b("mosaic_tiles") if eng.cult == "sun" else b("limestone_bricks"))
    # piers every third cell, an arch of two halves between: the door under one of them
    ph = (eng.door_x - 1 - x0) % 3
    for x in range(x0, x1 + 1):
        r = (x - x0 - ph) % 3
        if r == 0 or x in (x0, x1):
            for y in (1, 2, 3):
                bp.set(x, y, -2, KID["column"] if eng.tier >= 2 else KID["post"], K.meta(N_, trim))
        elif x0 < x < x1:
            left = (x - 1 - x0 - ph) % 3 == 0 or x - 1 == x0
            bp.set(x, 3, -2, KID["arch_left"] if left else KID["arch_right"], K.meta(N_, trim))
        bp.set(x, 4, -2, b(mat))
        bp.set(x, 4, -1, b(mat))
        put(eng, x, 5, -2, "balustrade", N_, trim)
    eng.porch = True
    return True


def _porch(eng):
    """A covered porch: a floor, posts of the people's timber, a lean-to roof, something to sit on."""
    bp, t = eng.bp, eng.tier
    x0, x1 = _span(eng, 3 if eng.w >= 9 else 2)
    if x1 - x0 < 4:
        return False
    for x in range(x0, x1 + 1):
        for z in (-1, -2):
            for y in range(1, 5):
                if not free(eng, x, y, z):
                    return False
    floor = B.PLANKS["jungle"] if eng.cult == "verdant" else B.PLANKS["oak"]
    m = M["bamboo"] if eng.cult == "verdant" else M["pine"] if eng.cult == "frost" else M["oak"]
    for x in range(x0, x1 + 1):
        for z in (-1, -2):
            bp.set(x, 0, z, floor)
        bp.set(x, 4, -1, eng.p["roof"])
        bp.set(x, 4, -2, eng.p["roof_st"], S_)
    for x in {x0, x1} | ({x0 + 2, x1 - 2} if x1 - x0 >= 6 else set()):
        if abs(x - eng.door_x) <= 1:
            continue
        for y in (1, 2, 3):
            bp.set(x, y, -2, KID["post"], K.meta(N_, m))
    v = K.variant(eng.cult, t)
    side = x1 - 1 if eng.rng.random() < 0.5 else x0 + 1
    if abs(side - eng.door_x) > 1:
        bp.set(side, 1, -1, KID["rocker"] if t >= 2 and eng.rng.random() < 0.5 else KID["bench"], K.meta(N_, v))
    for x in (x0 + 1, x1 - 1):
        if free(eng, x, 3, -2) and x != eng.door_x:
            put(eng, x, 3, -2, "hanging_plant" if eng.cult == "verdant" or eng.rng.random() < 0.5 else "lantern_eave", N_, v if eng.cult == "verdant" else D["yellow"])
    eng.porch = True
    return True


def clutter(eng):
    """What stands about a house, behind it and along its sides: water butts and firewood, bins, a bicycle, pots of herbs."""
    bp, t, cult, role, rng = eng.bp, eng.tier, eng.cult, eng.arch.role, eng.rng
    v = K.variant(cult, t)
    modern = eng.tech > 0.55
    lst = {"home": ["water_butt", "crate", "sacks", "flower_tub", "plant", "bench"] if not modern else ["litter_bin", "flower_tub", "flower_tub", "plant", "bench"],
           "shop": ["crate", "cask", "crate", "sacks", "litter_bin"], "craft": ["crate", "cask", "sacks", "water_butt", "crate"], "industry": ["crate", "crate", "cask", "part_heap" if cult == "ashen" else "crate"],
           "civic": ["flower_tub", "bench", "flower_tub"], "temple": ["flower_tub", "candle_stand"]}.get(role, ["crate", "flower_tub"])
    if t <= 1 and modern:
        lst += ["bin_bags", "bin_bags", "fire_barrel"]
    if t >= 3:
        lst = ["flower_tub", "plant", "flower_tub", "urn", "bench"]
    n = 1 + (eng.w + eng.d) // 9
    spots = []
    for (x, z) in sorted(eng.allcells):
        for f in (S_, E_, W_):
            ox, oz = out(x, z, f)
            if (ox, oz) not in eng.allcells and in_lot(eng, ox, oz) and oz >= 1:
                spots.append((ox, oz, f, x, z))
    rng.shuffle(spots)
    y = eng.base + 1
    for (ox, oz, f, x, z) in spots:
        if n <= 0:
            break
        if not free(eng, ox, y, oz) or not solid(eng, x, y, z) or not eng.outside_at((ox, oz), y) or any(B.SHAPE[bp.get(ox + dx, yy, oz + dz) or 0] == "door" for dx, dz in NEIGH for yy in (y, y + 1)):
            continue
        kind = rng.choice(lst)
        d = K.BY_KIND[kind]
        if d["tall"] and not free(eng, ox, y + 1, oz):
            continue
        bp.set(ox, y, oz, KID[kind], K.meta(f, v if d["vt"] == "style" else D[eng.scheme["flower"]] if kind == "flower_tub" else rng.randrange(6)))
        n -= 1


# ================================================================================================ what makes a street a people's own
def extras(eng, trim):
    bp, t, cult, role, rng = eng.bp, eng.tier, eng.cult, eng.arch.role, eng.rng
    core = eng.wings[0]
    top = core.top(eng.base)
    y = eng.base + 1
    dye = D[eng.scheme["dye"]]
    front = [x for x in range(eng.w) if (x, 0) in eng.allcells and abs(x - eng.door_x) > 2]
    # banners down the fronts of halls
    if role in ("civic", "temple") and t >= 1 and cult not in ("meridian",) and eng.floors * core.sh >= 6:
        col = {"hearth": "red", "iron": "black", "sun": "yellow", "frost": "blue", "verdant": "green", "aurelian": "crimson", "ashen": "black", "stone": "crimson", "neo": "red", "elder": "teal"}.get(cult, "red")
        n = 0
        for x in sorted(front, key=lambda q: abs(abs(q - eng.door_x) - 4)):
            if n >= 4:
                break
            for yy in range(top - 2, eng.base + 4, -1):
                if solid(eng, x, yy, 0) and solid(eng, x, yy + 1, 0) and free(eng, x, yy, -1) and free(eng, x, yy + 1, -1) and free(eng, x, yy - 1, -1):
                    put(eng, x, yy, -1, "banner_long", N_, D[col])
                    n += 1
                    break
    if cult == "neo" and role in ("shop", "craft", "tower", "civic") or (cult == "meridian" and role in ("shop",) and t >= 1):
        # lit signs up the front: a blade of them at one end, tubes along a floor
        if eng.floors >= 2 or role == "tower":
            for x in sorted(front, key=lambda q: -abs(q - eng.door_x))[:1 if cult == "meridian" or t < 2 else 2]:
                hi = min(top - 1, eng.base + 4 + 4 * min(eng.floors - 1, 3))
                v = (int(eng.spec.get("seed", 1)) // 5 + x) % 14 + 2
                for yy in range(eng.base + 4, hi):
                    if bp.get(x, yy, 0) in (None, 0) or not (free(eng, x, yy, -1) or bp.get(x, yy, -1) in (KID["band"], KID["sill"], KID["window_hood"])):
                        break
                    put(eng, x, yy, -1, "blade_sign", N_, v, force=True)
    if cult in ("neo", "meridian") and t <= 3 and role != "temple":
        # the machines that cool the rooms, on the walls
        for w in eng.wins:
            if w["k"] >= 1 and rng.random() < (0.3 if cult == "neo" else 0.16) and not w["balcony"]:
                f = w["f"]
                p = max(w["pos"]) + 1
                x, z = cell(p, w["line"], f)
                ox, oz = out(x, z, f)
                if solid(eng, x, w["y0"] + 1, z):
                    put(eng, ox, w["y0"] + 1, oz, "vent_unit", f, M["white_paint"] if t >= 1 else M["rust"])
    if cult == "ashen":
        for _ in range(3):
            w = rng.choice(eng.wins) if eng.wins else None
            if w:
                f = w["f"]
                for p in w["pos"]:
                    ox, oz = out(*cell(p, w["line"], f), f)
                    put(eng, ox, w["ys"][-1] + 1, oz, "awning" if rng.random() < 0.5 else "string_lights", f, D["patched"])
    if cult in ("verdant",) and t >= 1:
        for (wg, k, y0, f, line, seg) in runs(eng):
            for p in seg:
                if rng.random() < 0.12:
                    ox, oz = out(*cell(p, line, f), f)
                    under = bp.get(ox, y0 + 2, oz)
                    if free(eng, ox, y0 + 3, oz) and not (under and B.TALL[under]) and in_lot(eng, ox, oz) and not before_door(eng, ox, oz) and eng.outside_at((ox, oz), y0 + 3):
                        bp.set(ox, y0 + 3, oz, b("vine"), f)
    if cult in ("sun", "aurelian") and t >= 1 and role in ("home", "shop") and rng.random() < 0.6:
        for x in (eng.door_x - 3, eng.door_x + 3):
            if 0 <= x < eng.w and free(eng, x, y, -1) and free(eng, x, y + 1, -1) and (x, 0) in eng.allcells:
                bp.set(x, y, -1, KID["urn"] if cult == "sun" else KID["plant"], K.meta(N_, K.variant(cult, t)))
