"""Roofs of generation 4: the heightfield roofs of generation 3 with their stairs turned at every hip and valley, mansards that
stand up behind their cornice with a dormer over every bay, dormers in the slopes, chimneys with their pots, crestings, finials,
weathervanes, eaves turned up at the corners - and balustrades round the flat ones."""
from ...world import blocks as B, kit as K
from ..blueprint import PH_ROOF, PH_WALL
from ..structures import roofs as RF
from ..structures.massing import Wing
from . import facade as F

b = B.bid
N_, E_, S_, W_ = 0, 1, 2, 3
NEIGH = F.NEIGH
KID = B.KIT_ID
M = K.MAT_ID
D = K.DYE_ID


class Squared(Wing):
    """A cut-corner wing as its roof sees it: square (facade.boxed)."""
    __slots__ = ("real",)

    def __init__(self, wg):
        Wing.__init__(self, wg.name, F.square(wg), wg.floors, wg.h, wg.roof, wg.core, wg.tags, wg.lift)
        self.real = wg


def roofs(eng):
    groups = {}
    for wg in eng.wings:
        groups.setdefault(wg.top(eng.base), []).append(wg)
    p, style = eng.p, eng.style
    eng.surfs = []
    eng.bp.phase = PH_WALL
    for wg in eng.wings:                                   # the corner stones cut corners carry their eaves on
        if F.boxed(wg):
            top = wg.top(eng.base)
            for (x, z) in F.square(wg) - wg.cells:
                if F.free(eng, x, top, z) and eng.outside_at((x, z), top):
                    eng.bp.set(x, top, z, p.get("wall2") or p["wall"])
    eng.flat_tops = []
    for top, wings in sorted(groups.items()):
        skip = eng.taller_cells(top)
        kinds = {wg: style.roof_kind(eng, wg) for wg in wings}
        want = eng.spec.get("roof")
        if want in ("gable", "steep", "hip", "eave", "flat", "shed", "mansard", "dome", "cone"):
            for wg in wings:
                if wg.core and "roofonly" not in wg.tags:
                    kinds[wg] = want
        if not hasattr(eng, "roof_built") and eng.wings[0] in kinds:
            eng.roof_built = kinds[eng.wings[0]]
        ov = style.overhang(eng)
        rest = []
        for wg in wings:
            k = kinds[wg]
            if k == "dome" and style.dome_ok(eng, wg):
                RF.flat(eng, [wg], top, None, skip)
                apex = RF.dome(eng, wg, top, style.dome_mat(eng), finial=None, drum=2 if wg.width >= 13 else 1 if wg.width >= 9 else 0, drum_mat=p["wall"], window=None)
                if apex:
                    for (x, z) in wg.cells:                                 # (a crown of one stone rests on the course below)
                        for y in range(top + 2, apex + 2):
                            if not F.free(eng, x, y, z) and all(eng.bp.get(x + a, y + b_, z + c) in (None, 0) for a, b_, c in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0))):
                                eng.bp.phase = PH_ROOF
                                eng.bp.set(x, y - 1, z, style.dome_mat(eng))
                    cx, cz = int(round((wg.x0 + wg.x1) / 2.0)), int(round((wg.z0 + wg.z1) / 2.0))
                    _ornament(eng, cx, apex, cz, "finial" if eng.tier < 3 else "pinnacle", M["gold"] if eng.tier >= 3 else M["verdigris"])
            elif k == "spire" and wg.is_rect() and wg.width <= 9:
                y = RF.spire(eng, wg, top, p["roof"], p["roof_st"], finial=None)
                _ornament(eng, (wg.x0 + wg.x1) // 2, y, (wg.z0 + wg.z1) // 2, "vane" if eng.arch.role != "temple" else "finial", M["brass"] if eng.tier >= 2 else M["cast_iron"])
                for (x, z) in ((wg.x0, wg.z0), (wg.x1, wg.z0), (wg.x0, wg.z1), (wg.x1, wg.z1)):
                    if eng.tier >= 3 and eng.cult in ("hearth", "iron", "aurelian"):
                        pass
            else:
                rest.append(wg)
        flats = [wg for wg in rest if kinds[wg] == "flat"]
        mans = [wg for wg in rest if kinds[wg] == "mansard" and wg.width >= 6 and wg.depth >= 6]
        sloped = [wg for wg in rest if kinds[wg] != "flat" and wg not in mans]
        if flats:
            terrace = any(top < wgt.top(eng.base) and (wg.cells & wgt.cells) for wg in flats for wgt in eng.wings)
            _flat(eng, flats, top, skip, terrace)
            eng.flat_tops.append((flats, top, skip))
        if mans:
            _mansard(eng, mans, top, skip)
        if sloped:
            steep = any(kinds[wg] in ("steep",) for wg in sloped) or style.steep(eng)
            span = max(min(wg.width, wg.depth) for wg in sloped)
            if steep and span > (9 if eng.arch.role == "temple" else 8) and not eng.wings[0].h >= 7:
                steep = False                         # (a deep house's roof would stand higher than the house)
            kk = {wg: ("gable" if kinds[wg] == "steep" else ("hip" if kinds[wg] in ("spire", "mansard") else kinds[wg])) for wg in sloped}
            rise = 2 if steep else 1
            if eng.spec.get("party"):
                for wg in sloped:
                    if wg.is_rect() and wg.x0 == 0 and wg.x1 == eng.w - 1:
                        kk[wg] = "gable_x"
            sq = {}
            for i, wg in enumerate(sloped):
                if F.boxed(wg):
                    sq[wg] = sloped[i] = Squared(wg)
                    kk[sloped[i]] = kk[wg]
            surf = RF.heightfield(eng, sloped, top, kk, ov if not steep else max(ov, 1), rise, p["roof"], p["roof_st"], p.get("wall2") or p["wall"], skip, cap=None)
            _gable_lights(eng, sloped, top, surf, rise)
            eng.surfs.append((surf, top, rise, sloped, skip))
            _dormers(eng, sloped, top, surf, rise)
            _ridge(eng, sloped, top, surf, skip)
            if any(kk[wg] == "eave" for wg in sloped) or (eng.cult in ("neo", "elder") and eng.tier >= 1):
                _tips(eng, [wg for wg in sloped if kk[wg] in ("eave", "hip")], top, ov, skip)
    _party(eng)
    chimneys(eng)


def furnish_roofs(eng):
    """What stands on the flat roofs, once every roof and crown is up."""
    for (flats, top, skip) in eng.flat_tops:
        eng.style.roof_top(eng, flats, top, skip)


def _party(eng):
    """Wall to wall with a neighbour: no eave of ours reaches over his roof."""
    party = eng.spec.get("party") or ()
    if not party:
        return
    lo, hi = (0 if W_ in party else -9), (eng.w - 1 if E_ in party else eng.w + 9)
    for c in [c for c in eng.bp.blocks if not lo <= c[0] <= hi]:
        del eng.bp.blocks[c]
    eng.bp._ordered = None


def _ornament(eng, x, y, z, kind, m):
    if F.free(eng, x, y, z) and eng.bp.get(x, y - 1, z) not in (None, 0):
        eng.bp.phase = PH_ROOF
        eng.bp.set(x, y, z, KID[kind], K.meta(N_, m))


def _trim(eng):
    s = M[eng.scheme["trim"]]
    if eng.arch.role in ("civic", "temple") and eng.tier >= 2:
        s = {"iron": M["limestone"], "aurelian": M["marble"], "sun": M["sandstone"], "elder": M["marble"], "stone": M["greystone"], "hearth": M["limestone"], "frost": M["greystone"]}.get(eng.cult, s)
    return s


def _flat(eng, wings, top, skip, terrace):
    """A flat roof's edge: a parapet of the wall's own stone, a balustrade where people are rich or a terrace is walked on."""
    bp, t, cult = eng.bp, eng.tier, eng.cult
    union = set()
    for wg in wings:
        union |= F.square(wg) if F.boxed(wg) else wg.cells
    bp.phase = PH_ROOF
    trim = _trim(eng)
    carved = t >= 3 and cult in ("aurelian", "iron", "sun", "elder", "hearth") and eng.arch.role not in ("industry", "tower") and "fortified" not in eng.arch.tags
    rail = terrace and cult in ("meridian", "neo", "iron")
    par = eng.style.parapet(eng) or eng.p["wall"]
    if not B.OPAQUE[par]:
        par = B.CONCRETE["white"]
    if cult in ("frost", "verdant", "hearth") and not terrace:
        par = None
    for c in union:
        if c in skip or not F.free(eng, c[0], top + 1, c[1]):
            continue
        outs = [f for f, (dx, dz) in enumerate(NEIGH) if (c[0] + dx, c[1] + dz) not in union]
        if not outs:
            continue
        if len(outs) == 1 and (carved or rail):
            f = outs[0]
            # (the pieces stand at the back of their cell: turned to look inward, they run along its outer edge)
            bp.set(c[0], top + 1, c[1], KID["balustrade" if carved else "iron_rail"], K.meta((f + 2) & 3, trim if carved else M["steel"] if cult != "iron" else M["cast_iron"]))
        elif len(outs) >= 2 and carved:
            bp.set(c[0], top + 1, c[1], KID["stepped_plinth"], K.meta(N_, trim))
            if t >= 3:
                bp.set(c[0], top + 2, c[1], KID["urn_stone"], K.meta(N_, trim))
        elif par:
            bp.set(c[0], top + 1, c[1], par)


ROOF_WORDS = {"cafe": "CAFE", "restaurant": "DINER", "noodle_bar": "NOODLES", "bakery": "BAKERY", "hotel": "HOTEL", "inn": "INN", "cinema": "CINEMA", "arcade": "ARCADE", "nightclub": "CLUB",
              "supermarket": "MARKET", "convenience_store": "24H", "department_store": "STORE", "clinic": "CLINIC", "hospital": "HOSPITAL", "bank": "BANK", "theatre": "THEATRE", "gym": "GYM",
              "rail_station": "STATION", "coach_station": "COACHES", "android_body_shop": "BODY SHOP", "android_factory": "ANDROIDS", "android_recycler": "RECYCLED", "garage": "GARAGE",
              "bookshop": "BOOKS", "tavern": "BAR", "museum": "MUSEUM", "fire_station": "FIRE", "guard_station": "POLICE", "print_shop": "NEWS", "machine_shop": "MACHINES", "warehouse": "FREIGHT"}


def on_top(eng, flats, top, skip):
    """What people keep on a flat roof: tanks and vents and aerials, panels for the sun, washing, a garden, somewhere to sit."""
    bp, rng, t, st = eng.bp, eng.rng, eng.tier, eng.style.c
    v = K.variant(st, t)
    cells = set()
    for wg in flats:
        cells |= {c for c in wg.cells if c not in skip}
    if eng.arch.role in ("temple",) or "fortified" in eng.arch.tags:
        return
    sh = getattr(eng, "shaft", None)
    shaft = {(c[0], c[-1]) for c in list(sh.get("cells") or ()) + list(sh.get("access") or ())} if isinstance(sh, dict) else set()
    ways = {(x + dx, z + dz) for (x, z) in shaft for dx in (-1, 0, 1) for dz in (-1, 0, 1)}
    ok = lambda x, z: ((x, z) in cells and (x, z) not in ways and F.free(eng, x, top + 1, z) and F.free(eng, x, top + 2, z)      # noqa: E731
                       and bp.get(x, top, z) not in (None, 0) and B.SHAPE[bp.get(x, top, z)] == "cube")
    inner = [c for c in sorted(cells) if ok(*c) and all((c[0] + dx, c[1] + dz) in cells for dx, dz in NEIGH)]
    if not inner:
        return
    rng.shuffle(inner)
    bp.phase = PH_ROOF
    taken = set()

    def one(kind, var=None, f=None, n=1):
        d = K.BY_KIND[kind]
        for (x, z) in inner:
            if n <= 0:
                return
            if (x, z) in taken or any((x + dx, z + dz) in taken for dx, dz in NEIGH):
                continue
            taken.add((x, z))
            bp.set(x, top + 1, z, KID[kind], K.meta(rng.randrange(4) if f is None else f, (v if d["vt"] == "style" else 0) if var is None else var))
            n -= 1
    big = len(inner) // 30
    if st in ("meridian", "neo"):
        one("vent_unit", M["white_paint"] if t else M["rust"], n=1 + big)
        if eng.floors >= 2:
            one("roof_tank", n=1 if rng.random() < (0.8 if st == "neo" else 0.5) else 0)
        one("aerial", M["steel"], n=1 + (st == "neo"))
        if t >= 2 and eng.tech > 0.6:
            for (x, z) in list(inner):                                  # rows of panels, all to the sun
                if z % 3 == 1 and (x, z) not in taken and rng.random() < 0.55 and not any((x + dx, z + dz) in taken for dx, dz in ((0, 1), (0, -1))):
                    taken.add((x, z))
                    bp.set(x, top + 1, z, KID["solar_panel"], K.meta(N_, v))
        if t >= 3:
            one("tall_plant", n=2)
            one("sat_dish", n=1)
    elif st == "sun":
        one("urn", n=1 + (t >= 1))
        one("flower_tub", D[eng.scheme["flower"]], n=1 + (t >= 2))
        one("roof_tank", n=1 if t >= 2 and eng.floors >= 2 and rng.random() < 0.4 else 0)
        if t >= 1 and len(inner) >= 6:
            for (x, z) in inner:                                        # a carpet, a low table and cushions for the evening
                if all(ok(x + dx, z + dz) and (x + dx, z + dz) not in taken for dx in (-1, 0, 1) for dz in (0,)):
                    bp.set(x, top + 1, z, KID["low_table"], K.meta(N_, v))
                    bp.set(x - 1, top + 1, z, KID["floor_cushion"], K.meta(E_, v))
                    bp.set(x + 1, top + 1, z, KID["floor_cushion"], K.meta(W_, v))
                    taken.update(((x, z), (x - 1, z), (x + 1, z)))
                    break
    elif st == "ashen":
        one("aerial", M["rust"], n=1)
        one("sat_dish", n=1 if rng.random() < 0.5 else 0)
        one("roof_tank", n=1 if rng.random() < 0.6 else 0)
        one("part_heap", n=1 if rng.random() < 0.4 else 0)
        one("fire_barrel", n=1 if rng.random() < 0.3 else 0)
    elif t >= 2:
        one("flower_tub", D[eng.scheme["flower"]], n=2)
        one("urn_stone", _trim(eng), n=1)
    # its name in letters as tall as a man, along the front
    word = ROOF_WORDS.get(eng.spec.get("store_id") or eng.arch.id) or ROOF_WORDS.get(eng.arch.id)
    if word and st in ("meridian", "neo", "iron") and t >= 1:
        zs = sorted(c[1] for c in cells)
        row = [x for x in range(eng.w) if (x, zs[0]) in cells]
        n = len(word)
        if zs[0] == 0 and row and len(row) == row[-1] - row[0] + 1 and len(row) >= n:
            x0 = row[0] + (len(row) - n) // 2
            y = top + 2 if bp.get(x0, top + 1, 0) not in (None, 0) and B.SOLID[bp.get(x0, top + 1, 0)] else top + 1
            if all(F.free(eng, x0 + i, y, 0) for i in range(n)):
                for i, ch in enumerate(word):
                    if ch != " ":
                        bp.set(x0 + (n - 1 - i), y, 0, KID["letter"], K.meta(N_, K.LETTERS.index(ch)))


def _mansard(eng, wings, top, skip):
    """Slate standing up behind the cornice, breaking to a low top; a dormer over every bay below, a cresting round the top."""
    bp, p, t = eng.bp, eng.p, eng.tier
    union = set()
    for wg in wings:
        union |= F.square(wg) if F.boxed(wg) else wg.cells
    cells = {c for c in union if c not in skip}
    if not cells:
        return
    dist = {}
    party = eng.spec.get("party") or ()
    edge = lambda x, z: (x, z) not in cells and not (x < 0 and W_ in party) and not (x >= eng.w and E_ in party)      # noqa: E731
    frontier = [c for c in cells if any(edge(c[0] + dx, c[1] + dz) for dx, dz in NEIGH)]
    for c in frontier:
        dist[c] = 0
    k = 0
    while frontier:
        k += 1
        nxt = []
        for (x, z) in frontier:
            for dx, dz in NEIGH:
                n = (x + dx, z + dz)
                if n in cells and n not in dist:
                    dist[n] = k
                    nxt.append(n)
        frontier = nxt
    bp.phase = PH_ROOF
    mat, st = p["roof"], p["roof_st"]

    def inward(c, d):
        up = [f for f, (dx, dz) in enumerate(NEIGH) if dist.get((c[0] + dx, c[1] + dz), -1) == d + 1]
        if up:
            return up[0]
        low = [f for f, (dx, dz) in enumerate(NEIGH) if dist.get((c[0] + dx, c[1] + dz), -1) < d]
        return (low[0] + 2) & 3 if low else None
    for c, d in dist.items():
        x, z = c
        if d == 0:
            bp.set(x, top + 1, z, mat)
            f = inward(c, 0)
            bp.set(x, top + 2, z, *((st, f) if f is not None else (mat, 0)))
        elif d == 1:
            bp.set(x, top + 2, z, mat)
            f = inward(c, 1)
            bp.set(x, top + 3, z, *((st, f) if f is not None else (mat, 0)))
        else:
            bp.set(x, top + 3, z, mat)
    for (x, z), d in dist.items():                            # the fire wall between two houses closes the attic
        if d >= 1 and ((x == 0 and W_ in party) or (x == eng.w - 1 and E_ in party)):
            for y in range(top + 1, top + 2 + (d >= 2)):
                bp.set(x, y, z, p.get("wall2") or p["wall"])
    # a dormer over the windows of the storey below, on every side one sees
    m = _trim(eng)
    seen = set()
    for w in eng.wins:
        if w["wing"] not in wings or w["y0"] + w["wing"].sh != top:
            continue
        ps = sorted(w["pos"])
        for pos in ([ps[len(ps) // 2]] if len(ps) < 3 else [ps[0], ps[-1]]):
            x, z = F.cell(pos, w["line"], w["f"])
            if dist.get((x, z)) != 0 or (x, z) in seen:
                continue
            if sum(1 for dx, dz in NEIGH if edge(x + dx, z + dz)) != 1:
                continue
            seen.add((x, z))
            bp.set(x, top + 2, z, KID["dormer"], K.meta(w["f"], m))
    if t >= 2:
        for c, d in dist.items():
            if d == 2 and F.free(eng, c[0], top + 4, c[1]):
                low = [f for f, (dx, dz) in enumerate(NEIGH) if dist.get((c[0] + dx, c[1] + dz), -1) == 1]
                if len(low) == 1:
                    bp.set(c[0], top + 4, c[1], KID["ridge_crest"], K.meta(low[0], M["cast_iron"] if t < 4 else M["gold"]))
                elif len(low) >= 2:
                    bp.set(c[0], top + 4, c[1], KID["finial"], K.meta(N_, M["cast_iron"] if t < 4 else M["gold"]))
    eng.surfs.append(({c: top + (2 if d == 0 else 3) for c, d in dist.items()}, top, 1, wings, skip))


def _gable_lights(eng, wings, top, surf, rise):
    """A round light or a pair of panes high in a gable end."""
    kind = {"hearth": "window", "iron": "window_port", "aurelian": "window_port", "frost": "window_grid", "stone": "window_grid", "elder": "window_port"}.get(eng.cult, "window")
    if eng.arch.role == "temple" and eng.tier >= 2:
        kind = "window_port"
    fr = M[eng.scheme["frame"]]
    for wg in wings:
        if not wg.is_rect():
            continue
        for (x, z, f) in ((wg.x0, (wg.z0 + wg.z1) // 2, W_), (wg.x1, (wg.z0 + wg.z1) // 2, E_), ((wg.x0 + wg.x1) // 2, wg.z0, N_), ((wg.x0 + wg.x1) // 2, wg.z1, S_)):
            ys = surf.get((x, z))
            if ys is None or ys - top < 4 or (f in (eng.spec.get("party") or ()) and x in (0, eng.w - 1)):
                continue
            y = top + 2 + (ys - top - 3) // 2
            if F.solid(eng, x, y, z) and eng.bp.get(x, y + 1, z) not in (None, 0):
                eng.bp.phase = PH_WALL
                eng.bp.set(x, y, z, KID[kind], K.meta(f, fr))
                ox, oz = F.out(x, z, f)
                if F.free(eng, ox, y - 1, oz) and eng.tier >= 1 and F.in_lot(eng, ox, oz):
                    eng.bp.set(ox, y - 1, oz, KID["sill"], K.meta(f, _trim(eng)))


def _dormers(eng, wings, top, surf, rise):
    """Dormers in a slope toward the street and the garden, over the windows, where the roof is high enough to have rooms in it."""
    if eng.tier < 1 or eng.arch.role in ("industry", "temple") or eng.cult in ("neo", "ashen", "sun", "elder", "verdant") or not surf:
        return
    if max(surf.values()) - top < (4 if rise == 1 else 5):
        return
    bp = eng.bp
    m = M[eng.scheme["frame"]] if eng.cult in ("hearth", "frost") else _trim(eng)
    for wg in wings:
        if not wg.is_rect() or "tower" in wg.tags:
            continue
        for (f, line, inward) in ((N_, wg.z0, 1), (S_, wg.z1, -1)):
            xs = sorted({p for w in eng.wins if w["wing"] is getattr(wg, "real", wg) and w["f"] == f for p in w["pos"]})
            xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > 1]
            if len(xs) > 2:
                xs = xs[::2] if len(xs) % 2 else xs[1::3]
            for x in xs:
                z = line if rise == 2 else line + inward * (1 if (wg.x0 <= x <= wg.x1) else 0)
                y = surf.get((x, z))
                if y is None or not (wg.x0 + 2 <= x <= wg.x1 - 2):
                    continue
                v = bp.blocks.get((x, y, z))
                if not v or B.SHAPE[v[0]] != "stairs" or (v[1] & 3) != ((f + 2) & 3) or not F.free(eng, x, y + 1, z):
                    continue
                bp.phase = PH_ROOF
                bp.set(x, y, z, KID["dormer"], K.meta(f, m))


def _ridge(eng, wings, top, surf, skip):
    """What stands on a ridge: carved ends and crossed beams in the north, crestings and finials on the rich, a vane on a farm."""
    if not surf:
        return
    bp, t, cult = eng.bp, eng.tier, eng.cult
    peak = max(surf.values())
    cells = [c for c, y in surf.items() if y == peak]
    if not cells or peak - top < 2:
        return
    bp.phase = PH_ROOF
    ends = [c for c in cells if sum(1 for dx, dz in NEIGH if (c[0] + dx, c[1] + dz) in cells) <= 1]
    if len(cells) <= 3 and len(ends) > 1:
        ends = [sorted(cells)[len(cells) // 2]]
    metal = M["gold"] if t >= 4 else M["verdigris"] if cult in ("aurelian", "elder") else M["cast_iron"]
    if cult == "frost":
        for (x, z) in ends[:4]:
            _ornament(eng, x, peak + 1, z, "finial", M["pine"] if t < 4 else M["gold"])
    elif cult in ("iron", "aurelian", "elder") and t >= 3 and len(cells) >= 3:
        for (x, z) in cells:
            along_x = (x + 1, z) in cells or (x - 1, z) in cells
            if (x, z) in ends:
                _ornament(eng, x, peak + 1, z, "finial", metal)
            elif F.free(eng, x, peak + 1, z):
                bp.set(x, peak + 1, z, KID["ridge_crest"], K.meta(N_ if along_x else E_, metal))
    elif cult == "neo" and t >= 1:
        for (x, z) in ends[:2]:
            _ornament(eng, x, peak + 1, z, "finial", M["kawara"] if t < 3 else M["gold"])
    elif cult in ("hearth", "verdant") and eng.arch.role in ("home", "craft", "industry") and eng.rng.random() < 0.3 and cells:
        x, z = cells[0]
        _ornament(eng, x, peak + 1, z, "vane", M["cast_iron"])
    elif t >= 3 and ends:
        for (x, z) in ends[:2]:
            _ornament(eng, x, peak + 1, z, "finial", metal)


def _tips(eng, wings, top, ov, skip):
    m = M["kawara"] if eng.cult == "neo" else M["green_tile"]
    if eng.tier >= 4:
        m = M["gold"]
    for wg in wings:
        if not wg.is_rect():
            continue
        X0, Z0, X1, Z1 = wg.x0 - ov, wg.z0 - ov, wg.x1 + ov, wg.z1 + ov
        for (cx, cz, f) in ((X0, Z0, 0), (X1, Z0, 1), (X1, Z1, 2), (X0, Z1, 3)):
            if (cx, cz) not in skip and eng.bp.get(cx, top + 1, cz) not in (None, 0) and F.free(eng, cx, top + 2, cz):
                eng.bp.phase = PH_ROOF
                eng.bp.set(cx, top + 1, cz, eng.p["roof"])
                eng.bp.set(cx, top + 2, cz, KID["eave_tip"], K.meta(f, m))


def chimneys(eng):
    """Chimney stacks where the hearths are, with their pots: one for a cottage, a pair and a stack at each end for a terrace."""
    t, cult, role = eng.tier, eng.cult, eng.arch.role
    if role in ("temple", "tower") or cult in ("meridian", "sun", "neo", "elder") or (role == "civic" and t < 2):
        return
    core = eng.wings[0]
    if not core.is_rect() or core.width < 5 or core.h >= 7 and role != "industry":
        return
    bp = eng.bp
    top = core.top(eng.base)
    spots = [(core.x1 - 1, core.z1 - 1), (core.x0 + 1, core.z1 - 1), (core.x1 - 1, core.z0 + 2), (core.x0 + 1, core.z0 + 2)]
    n = 2 if (t >= 2 and core.width >= 9 and cult in ("iron", "hearth", "aurelian")) else 1
    taller = eng.taller_cells(top)
    brick = {"hearth": "bricks", "iron": "bricks", "frost": "cobblestone", "stone": "stone_bricks", "aurelian": "bricks", "verdant": "mossy_cobblestone", "ashen": "rusted_iron"}.get(cult, "bricks")
    pots = M["terracotta"] if cult != "ashen" else M["rust"]
    done = 0
    bp.phase = PH_ROOF
    for (x, z) in spots:
        if done >= n or (x, z) in taller:
            continue
        y1 = top
        for y in range(top + 1, top + 26):
            if not F.free(eng, x, y, z):
                y1 = y
        if any(bp.get(x, y, z) in (KID["dormer"],) for y in range(top + 1, y1 + 1)):
            continue
        for y in range(top + 1, max(y1 + 2, top + 3)):
            bp.set(x, y, z, b(brick))
        y = max(y1 + 2, top + 3)
        bp.set(x, y, z, KID["chimney_pots"], K.meta(N_, M["brick"] if brick == "bricks" else M["greystone"]) if cult != "ashen" else K.meta(N_, pots))
        eng.smoke = (x, y, z)
        done += 1


def turn_stairs(bp):
    """Turn every roof stair that meets another at a corner (blocks.stair_corner): hips and valleys are cut, not stepped."""
    bl = bp.blocks
    todo = [(c, v) for c, v in bl.items() if v[0] and B.SHAPE[v[0]] == "stairs" and v[2] == PH_ROOF]
    new = {}
    for (x, y, z), v in todo:
        q = B.stair_corner(v[1] & 3, v[1] & 4, lambda dx, dz: (bl.get((x + dx, y, z + dz)) or (0, 0, 0))[:2])
        if q:
            new[(x, y, z)] = (v[0], (v[1] & 7) | (q << 3), v[2])
    bl.update(new)
    bp._ordered = None
